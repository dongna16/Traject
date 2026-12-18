"""Traject(Sans) 빌드 입력 점검, 스테이징, 검증, 패키징 공용 함수.

Sans 바이너리와 웹폰트는 비공개 작업 공간의 파이프라인(UFO 원천 -> 가변 TTF -> 정적 6굵기, WOFF2, 서브셋, CSS)이
만든 릴리스 스테이징 트리(예: <path/to/workspace>/release-staging)를 입력으로 받습니다. 이 저장소 스크립트는
(1) 입력이 모두 있는지 확인하고 없으면 차단(fail-closed), (2) 허용 경로만 스테이징, (3) 메타데이터와 경로를 검증,
(4) Sans 파일만 묶은 TrajectSans-v<버전>.zip을 만듭니다. mono/ 파일은 어떤 단계에서도 읽거나 묶지 않습니다.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import traject_common as C  # noqa: E402

FAMILY = "Traject"
FAMILY_VARIABLE = "Traject Variable"  # 1.5.0부터 가변본은 데스크톱 이름을 정적본과 분리한다
PACKAGE_NAME = "traject-font"
TAG_PREFIX = "sans-v"
LEGACY_TAG_PREFIX = "v"  # v1.1.0~v1.4.0(이력 보존용, 새 발행에는 sans-v* 사용)
# 태그 정책: 1.5.0부터 Sans 릴리스는 sans-vX.Y.Z 태그로 발행하고, 같은 커밋에 vX.Y.Z 호환 태그를 함께 붙인다.
# jsDelivr의 @latest와 semver 범위(@1, @1.5 등)는 v* 태그만 해석하므로, 호환 태그가 없으면 CDN이 v1.4.0에 멈춘다.
# v* 호환 태그는 어떤 워크플로도 실행하지 않는다(release-sans.yml은 sans-v*, release-mono.yml은 mono-v*만 받음).
COMPAT_TAG_PREFIX = "v"
COMPAT_REQUIRED_FROM = (1, 5, 0)

REQUIRED_INPUTS = (
    ["fonts/TrajectVariable.ttf"]
    + [f"fonts/static/Traject-{s}.ttf" for s in C.SANS_STATIC_STYLES]
    + ["web/TrajectVariable.woff2", "web/TrajectVariable-Lite.woff2"]
    + [f"web/static/Traject-{s}.woff2" for s in C.SANS_STATIC_STYLES]
    + ["web/traject.css", "web/traject-lite.css", "web/traject-static.css", "web/traject-dynamic-subset.css",
       "web/traject-fallback.css"]
    + ["docs/features.md", "docs/usage.md", "package.json", "LICENSE"]
)
REQUIRED_GLOBS = {"web/dynamic-subset/": "TrajectVariable.subset.*.woff2", "docs/images/": "*.svg"}
CSS_URL = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")
LICENSE_HEAD = "Copyright (c) 2026 Kim Dongyoung (Traject)."


def check_inputs(source: Path | None) -> list[str]:
    """빌드 입력 점검. 문제 목록을 돌려준다(빈 목록이면 통과)."""
    if source is None or str(source).strip() == "":
        return ["Sans 빌드 입력 경로가 지정되지 않았습니다(--source-dir 또는 TRAJECT_SANS_SOURCE_DIR)"]
    source = Path(source)
    if not source.is_dir():
        return [f"Sans 빌드 입력 경로가 없습니다: {source}"]
    problems = [f"필수 입력 없음: {r}" for r in REQUIRED_INPUTS if not (source / r).is_file()]
    for d, pat in REQUIRED_GLOBS.items():
        if not list((source / d).glob(pat)):
            problems.append(f"필수 입력 없음: {d}{pat}")
    mono_like = [p.relative_to(source).as_posix() for p in source.rglob("TrajectMono*")]
    if mono_like:
        problems.append(f"Sans 입력에 Mono 파일이 섞여 있습니다: {mono_like[:5]}")
    return problems


def require_inputs(source) -> Path:
    problems = check_inputs(source)
    if problems:
        raise C.FailClosed("Sans 발행 차단: " + "; ".join(problems))
    return Path(source)


def stage(source: Path, out_tree: Path) -> dict:
    """입력 트리에서 Sans 동기화 허용 경로만 out_tree로 복사한다(없던 경로는 만들지 않음)."""
    source = require_inputs(source)
    if out_tree.exists():
        shutil.rmtree(out_tree)
    rels = C.list_files(source, C.SANS_SYNC_PATHS)
    for r in rels:
        dst = out_tree / r
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / r, dst)
    outside = [p.relative_to(source).as_posix() for p in source.rglob("*")
               if p.is_file() and not C.is_junk(p.relative_to(source).as_posix())
               and not C.in_paths(p.relative_to(source).as_posix(), C.SANS_SYNC_PATHS)]
    return {"source": str(source), "files": len(rels), "hashes": C.hash_tree(out_tree, rels),
            "ignored_outside_sync_paths": sorted(outside)}


def css_refs(tree: Path) -> dict[str, list[str]]:
    out = {}
    for css in sorted((tree / "web").glob("*.css")):
        refs = CSS_URL.findall(css.read_text(encoding="utf-8"))
        out[css.relative_to(tree).as_posix()] = refs
    return out


def verify_tree(tree: Path, version: str, require_changelog: bool = False) -> dict:
    """Sans 트리(스테이징 결과 또는 저장소 루트)의 메타데이터, 고정 파일명, CSS 참조, LICENSE를 검증한다."""
    tree = Path(tree)
    fv = C.font_version(version)
    errors, report = [], {"version": version, "font_version": fv, "fonts": {}}

    missing = [r for r in REQUIRED_INPUTS if not (tree / r).is_file()]
    if missing:
        errors.append(f"필수 파일 없음: {missing}")

    pj_path = tree / "package.json"
    if pj_path.is_file():
        pj = json.loads(pj_path.read_text())
        report["package.json"] = {k: pj.get(k) for k in ("name", "version", "license")}
        if pj.get("name") != PACKAGE_NAME:
            errors.append(f"package.json name {pj.get('name')!r} != {PACKAGE_NAME!r}")
        if pj.get("version") != version:
            errors.append(f"package.json version {pj.get('version')!r} != {version!r}")
        if pj.get("license") != "OFL-1.1":
            errors.append("package.json license != OFL-1.1")
        files = pj.get("files", [])
        if any(str(x).startswith("mono") for x in files) or any("mono" in k for k in pj.get("exports", {})):
            errors.append("루트 package.json에 mono 경로가 들어 있습니다")

    def check_font(rel, family, style, weight=None, typo=None, variable=False):
        p = tree / rel
        if not p.is_file():
            return
        m = C.font_meta(p)
        report["fonts"][rel] = m
        n = m["names"]
        exp = {1: family, 2: style, 5: f"Version {fv}"}
        if typo:
            exp.update({16: typo[0], 17: typo[1]})
        for i, v in exp.items():
            if n.get(i) != v:
                errors.append(f"{rel}: name {i} {n.get(i)!r} != {v!r}")
        if not (n.get(3) or "").startswith(f"{fv};"):
            errors.append(f"{rel}: name 3 {n.get(3)!r}가 {fv};로 시작하지 않습니다")
        if not (n.get(0) or "").startswith(LICENSE_HEAD):
            errors.append(f"{rel}: name 0 저작권 첫 줄 불일치")
        if "Mono" in " ".join(str(v) for v in n.values() if v):
            errors.append(f"{rel}: Sans 폰트 name에 Mono 표기가 있습니다")
        if abs(m["fontRevision"] - float(fv)) > 0.0005:
            errors.append(f"{rel}: head.fontRevision {m['fontRevision']} != {fv}")
        if m["isFixedPitch"] != 0:
            errors.append(f"{rel}: post.isFixedPitch != 0")
        if weight is not None and m["usWeightClass"] != weight:
            errors.append(f"{rel}: usWeightClass {m['usWeightClass']} != {weight}")
        if variable and not m["variable"]:
            errors.append(f"{rel}: fvar 없음(가변 폰트 아님)")

    check_font("fonts/TrajectVariable.ttf", FAMILY_VARIABLE, "Regular", variable=True)
    check_font("web/TrajectVariable.woff2", FAMILY_VARIABLE, "Regular", variable=True)
    check_font("web/TrajectVariable-Lite.woff2", FAMILY_VARIABLE, "Regular", variable=True)
    for s in C.SANS_STATIC_STYLES:
        ribbi = s in ("Regular", "Bold")
        fam = FAMILY if ribbi else f"{FAMILY} {s}"
        sub = "Bold" if s == "Bold" else "Regular"
        typo = None if ribbi else (FAMILY, s)
        for rel in (f"fonts/static/Traject-{s}.ttf", f"web/static/Traject-{s}.woff2"):
            check_font(rel, fam, sub, weight=C.SANS_STATIC_WEIGHTS[s], typo=typo)
    chunks = sorted((tree / "web/dynamic-subset").glob("*.woff2"))
    report["dynamic_subset_chunks"] = len(chunks)
    for p in chunks[:1] + chunks[-1:]:
        check_font(p.relative_to(tree).as_posix(), FAMILY_VARIABLE, "Regular", variable=True)

    # CSS 참조 해석
    refs = css_refs(tree)
    unresolved = []
    total = 0
    for css, urls in refs.items():
        for u in urls:
            total += 1
            if u.startswith(("http:", "https:", "data:")):
                unresolved.append(f"{css}: 외부 URL {u}")
                continue
            target = (tree / css).parent / u
            if not target.resolve().is_file():
                unresolved.append(f"{css}: {u}")
    report["css"] = {"files": len(refs), "url_refs": total, "unresolved": unresolved}
    errors += [f"CSS 참조 해석 실패: {x}" for x in unresolved]
    for css in refs:
        text = (tree / css).read_text(encoding="utf-8")
        if "font-family: 'Traject'" not in text and css != "web/traject-fallback.css":
            errors.append(f"{css}: font-family 'Traject' 선언 없음")

    # 버전이 들어간 구 파일명 금지(1.4부터 고정 파일명)
    legacy = [p.relative_to(tree).as_posix() for p in list((tree / "fonts").rglob("*")) + list((tree / "web").rglob("*"))
              if p.is_file() and re.search(r"Traject_\d", p.name)]
    if legacy:
        errors.append(f"버전이 붙은 구 파일명: {legacy[:5]}")
    mono_like = [p.relative_to(tree).as_posix() for d in ("fonts", "web", "docs") for p in (tree / d).rglob("TrajectMono*")]
    if mono_like:
        errors.append(f"Sans 경로에 Mono 파일: {mono_like}")

    lic = tree / "LICENSE"
    if lic.is_file():
        t = lic.read_text(encoding="utf-8")
        report["LICENSE"] = {"sha256": C.sha256_file(lic), "first_line": t.splitlines()[0]}
        if not t.startswith(LICENSE_HEAD):
            errors.append("LICENSE 첫 줄이 Traject 저작권 고지가 아닙니다")
        if "SIL OPEN FONT LICENSE Version 1.1" not in t:
            errors.append("LICENSE에 SIL OFL 1.1 전문이 없습니다")
        if "Geist" in t or "Traject Mono" in t:
            errors.append("루트 LICENSE에 Mono 원천 고지가 섞였습니다(mono/LICENSE로 분리해야 함)")

    ch = tree / "CHANGELOG.md"
    if ch.is_file():
        has = re.search(rf"^##\s+\[?v?{re.escape(version)}\]?", ch.read_text(encoding="utf-8"), re.M) is not None
        report["CHANGELOG.md"] = {"has_version_entry": has}
        if not has:
            errors.append(f"CHANGELOG.md에 {version} 항목이 없습니다")
    elif require_changelog:
        errors.append("CHANGELOG.md 없음")

    report["errors"] = errors
    report["ok"] = not errors
    return report


def compare_with_repo(staged: Path, repo: Path) -> dict:
    """스테이징 결과가 저장소 작업 트리(태그 커밋)와 바이트 단위로 같은지 비교한다(입력에 있는 파일 기준, 양방향)."""
    s_files = set(C.list_files(staged, C.SANS_SYNC_PATHS))
    r_files = set(C.list_files(repo, C.SANS_SYNC_PATHS))
    # 입력에 없는 파일(CHANGELOG.md 등 저장소 전용 문서)은 저장소 쪽만 있어도 허용한다
    repo_only_allowed = {"CHANGELOG.md"}
    mism = [r for r in sorted(s_files & r_files) if C.sha256_file(staged / r) != C.sha256_file(repo / r)]
    only_staged = sorted(s_files - r_files)
    only_repo = sorted(x for x in r_files - s_files if x not in repo_only_allowed)
    return {"compared": len(s_files & r_files), "mismatch": mism, "only_in_input": only_staged, "only_in_repo": only_repo,
            "ok": not (mism or only_staged or only_repo)}


def package(repo: Path, version: str, out_dir: Path) -> dict:
    """저장소 트리의 Sans 경로만 TrajectSans-v<버전>.zip으로 묶고 가변 TTF와 SHA256SUMS를 함께 둔다."""
    repo, out_dir = Path(repo), Path(out_dir)
    rels = C.list_files(repo, C.SANS_ARCHIVE_PATHS)
    bad = [r for r in rels if C.in_paths(r, ["mono/"]) or "TrajectMono" in r]
    if bad:
        raise C.FailClosed(f"Sans 아카이브 후보에 Mono 파일: {bad}")
    root = f"TrajectSans-v{version}"
    zpath = out_dir / f"{root}.zip"
    summ = C.write_zip(zpath, root, repo, rels)
    forbidden = C.forbidden_members(summ["members"], C.MONO_FORBIDDEN_IN_SANS)
    if forbidden:
        zpath.unlink()
        raise C.FailClosed(f"Sans 아카이브에 Mono 항목: {forbidden}")
    vf = out_dir / "TrajectVariable.ttf"
    shutil.copyfile(repo / "fonts/TrajectVariable.ttf", vf)
    assets = [zpath, vf]
    sums = "".join(f"{C.sha256_file(a)}  {a.name}\n" for a in assets)
    (out_dir / "SHA256SUMS.txt").write_text(sums)
    summ["assets"] = [a.name for a in assets] + ["SHA256SUMS.txt"]
    summ["mono_members"] = forbidden
    return summ


def compat_tags(version: str) -> dict:
    """버전별 태그 계획: 발행 태그(sans-v), 호환 태그(v), 호환 태그 필수 여부(1.5.0 이상)."""
    v = C.parse_version(version)
    return {"release_tag": f"{TAG_PREFIX}{version}", "compat_tag": f"{COMPAT_TAG_PREFIX}{version}",
            "compat_required": v >= COMPAT_REQUIRED_FROM}


def tag_commit(tag: str, repo: Path = C.REPO) -> str | None:
    r = C.git("rev-parse", "-q", "--verify", f"refs/tags/{tag}^{{commit}}", cwd=repo, check=False).strip()
    return r or None


def check_compat_tags(version: str, repo: Path = C.REPO) -> dict:
    """sans-vX.Y.Z와 vX.Y.Z가 같은 커밋을 가리키는지 확인한다(1.5.0 이상은 둘 다 필수)."""
    plan = compat_tags(version)
    rel, compat = tag_commit(plan["release_tag"], repo), tag_commit(plan["compat_tag"], repo)
    errors = []
    if plan["compat_required"]:
        if rel is None:
            errors.append(f"{plan['release_tag']} 태그가 없습니다")
        if compat is None:
            errors.append(f"{plan['compat_tag']} 호환 태그가 없습니다(jsDelivr @latest와 semver 범위 해석에 필요)")
    if rel and compat and rel != compat:
        errors.append(f"{plan['release_tag']}({rel[:12]})와 {plan['compat_tag']}({compat[:12]})가 서로 다른 커밋입니다")
    return {**plan, "release_commit": rel, "compat_commit": compat, "errors": errors, "ok": not errors}
