"""Traject Mono 빌드 입력 점검, 재현 빌드, 검증, 패키징 공용 함수.

1.0.0은 확정한 0.700 TTF 세 개(비공개 작업 공간)의 이름과 판 번호만 scripts/mono/rename.py로 바꿔 만듭니다. 0.700 입력의
경로와 SHA-256, 도구 버전은 scripts/mono/build-inputs.json에 고정해 두었고, 하나라도 없거나 다르면 빌드와 발행을 차단합니다.
웹 파일(WOFF2, CSS)은 scripts/mono/web.py가 TTF에서 만듭니다.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
sys.path.insert(1, str(Path(__file__).resolve().parent))
import traject_common as C  # noqa: E402

TAG_PREFIX = "mono-v"
MONO = C.REPO / "mono"
MANIFEST = MONO / "manifest.json"
BUILD_INPUTS = Path(__file__).resolve().parent / "build-inputs.json"
PS = "TrajectMono"
FAMILY = "Traject Mono"
ALLOWED_WIDTHS = {0, 550, 1100}
LICENSE_LINES = [
    "Copyright (c) 2026 Kim Dongyoung (Traject Mono).",
    "Copyright (c) 2026 Kim Dongyoung (Traject).",
    "Copyright 2024 The Asta Sans Project Authors (https://github.com/42dot/Asta-Sans).",
    "Copyright 2026 The Geist Project Authors (https://github.com/vercel/geist-font).",
    "Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter)",
    "Copyright (c) 2015-2026, Renzhi Li (aka. Belleve Invis) (https://github.com/be5invis/Iosevka)",
]


def load_manifest(mono_dir: Path = MONO) -> dict:
    return C.load_json(mono_dir / "manifest.json")


def toolchain() -> dict:
    from importlib import metadata

    out = {"python": f"{sys.version_info.major}.{sys.version_info.minor}"}
    for pkg in ("fonttools", "brotli"):
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            out[pkg] = None
    return out


def check_inputs(source, inputs_path: Path = BUILD_INPUTS, allow_toolchain_drift: bool = False) -> list[str]:
    """재현 빌드 입력 점검. 문제 목록(빈 목록이면 통과)."""
    if source is None or str(source).strip() == "":
        return ["Mono 빌드 입력 경로가 지정되지 않았습니다(--source-dir 또는 TRAJECT_MONO_SOURCE_DIR)"]
    source = Path(source)
    if not source.is_dir():
        return [f"Mono 빌드 입력 경로가 없습니다: {source}"]
    if not Path(inputs_path).is_file():
        return [f"입력 고정 목록이 없습니다: {inputs_path}"]
    spec = C.load_json(inputs_path)
    problems = []
    for rel, exp in spec["files"].items():
        p = source / rel
        if not p.is_file():
            problems.append(f"필수 입력 없음: {rel}")
        elif C.sha256_file(p) != exp:
            problems.append(f"입력 SHA-256 불일치: {rel}")
    if not allow_toolchain_drift:
        have = toolchain()
        for k, v in spec.get("toolchain", {}).items():
            if have.get(k) != v:
                problems.append(f"도구 버전 불일치: {k} {have.get(k)} != {v}")
    return problems


def require_inputs(source, inputs_path: Path = BUILD_INPUTS, allow_toolchain_drift: bool = False) -> Path:
    problems = check_inputs(source, inputs_path, allow_toolchain_drift)
    problems.sort(key=lambda x: 0 if ("불일치" in x or "경로" in x) else 1)   # 변조와 도구 차이를 먼저 보고
    if problems:
        more = f" 외 {len(problems) - 8}건" if len(problems) > 8 else ""
        raise C.FailClosed("Mono 발행 차단: " + "; ".join(problems[:8]) + more)
    return Path(source).resolve()


# ---------------------------------------------------------------------------------------------------------------------
# 재현 빌드


def run_build(source: Path, out_dir: Path, inputs_path: Path = BUILD_INPUTS) -> dict:
    """고정한 0.700 TTF의 이름과 판 번호를 바꿔 <out_dir>/fonts에 쓴다. 입력 작업 공간에는 쓰지 않는다."""
    import rename

    source, out_dir = Path(source).resolve(), Path(out_dir).resolve()
    if source == out_dir or source in out_dir.parents:
        raise C.FailClosed("출력 경로가 입력 작업 공간 안에 있습니다")
    base = source / C.load_json(inputs_path)["base"]
    sha = rename.build(base, out_dir / "fonts")
    return {"source": str(source), "out_dir": str(out_dir), "sha256": sha, "toolchain": toolchain()}


# ---------------------------------------------------------------------------------------------------------------------
# 검증


def verify_fonts(fonts_dir: Path, manifest: dict, check_hashes: bool = True) -> dict:
    exp = manifest["expected"]
    errors, rep = [], {"fonts": {}}
    for style, spec in exp["styles"].items():
        p = Path(fonts_dir) / Path(spec["file"]).name
        if not p.is_file():
            errors.append(f"Mono 폰트 없음: {p.name}")
            continue
        m = C.font_meta(p)
        widths = C.advance_width_set(p)
        m["advance_width_set"] = sorted(widths)
        rep["fonts"][p.name] = m
        n = m["names"]
        want = {1: spec["family"], 2: spec["subfamily"], 4: spec["fullname"], 5: exp["version_string"], 6: spec["postscript"]}
        if spec["family"] != exp["family"]:
            want.update({16: exp["family"], 17: style})
        for i, v in want.items():
            if n.get(i) != v:
                errors.append(f"{p.name}: name {i} {n.get(i)!r} != {v!r}")
        if not (n.get(3) or "").startswith(exp["font_version"] + ";"):
            errors.append(f"{p.name}: name 3 {n.get(3)!r}")
        if abs(m["fontRevision"] - float(exp["font_version"])) > 0.0005:
            errors.append(f"{p.name}: head.fontRevision {m['fontRevision']} != {exp['font_version']}")
        if m["isFixedPitch"] != exp["isFixedPitch"]:
            errors.append(f"{p.name}: post.isFixedPitch {m['isFixedPitch']} != {exp['isFixedPitch']}")
        if m["usWeightClass"] != spec["usWeightClass"]:
            errors.append(f"{p.name}: usWeightClass {m['usWeightClass']}")
        if m["unitsPerEm"] != exp["unitsPerEm"]:
            errors.append(f"{p.name}: unitsPerEm {m['unitsPerEm']}")
        if widths != set(exp["advanceWidths"]):
            errors.append(f"{p.name}: advanceWidth 집합 {sorted(widths)} != {exp['advanceWidths']}")
        if m["variable"]:
            errors.append(f"{p.name}: 가변 폰트가 아니어야 합니다")
        if check_hashes:
            fe = manifest["files"].get(f"fonts/{p.name}")
            if fe is None or fe["sha256"] != C.sha256_file(p) or fe["bytes"] != p.stat().st_size:
                errors.append(f"{p.name}: manifest.json의 SHA-256 또는 크기와 다릅니다")
    rep["errors"] = errors
    rep["ok"] = not errors
    return rep


def verify_package_dir(mono_dir: Path = MONO, version: str | None = None) -> dict:
    """mono/ 전체(폰트, LICENSE, package.json, CHANGELOG, manifest)를 검증한다."""
    mono_dir = Path(mono_dir)
    errors = []
    manifest = load_manifest(mono_dir)
    v = version or manifest["version"]
    rep = {"version": v}
    if manifest["version"] != v:
        errors.append(f"manifest.json version {manifest['version']} != {v}")
    if manifest["expected"]["font_version"] != C.font_version(v):
        errors.append(f"manifest font_version {manifest['expected']['font_version']} != {C.font_version(v)}")
    pj = C.load_json(mono_dir / "package.json") if (mono_dir / "package.json").is_file() else {}
    rep["package.json"] = {k: pj.get(k) for k in ("name", "version", "license", "private")}
    if pj.get("version") != v:
        errors.append(f"mono/package.json version {pj.get('version')} != {v}")
    if pj.get("license") != "OFL-1.1":
        errors.append("mono/package.json license != OFL-1.1")
    lic = mono_dir / "LICENSE"
    if not lic.is_file():
        errors.append("mono/LICENSE 없음")
    else:
        t = lic.read_text(encoding="utf-8")
        head = t.split("\n\n", 1)[0].splitlines()
        rep["LICENSE"] = {"sha256": C.sha256_file(lic), "copyright_lines": head}
        if head != LICENSE_LINES:
            errors.append("mono/LICENSE 저작권 고지 6줄이 기대값과 다릅니다")
        root_lic = (C.REPO / "LICENSE").read_text(encoding="utf-8")
        if t.split("-----------------------------------------------------------", 1)[1] != \
                root_lic.split("-----------------------------------------------------------", 1)[1]:
            errors.append("mono/LICENSE의 SIL OFL 1.1 전문이 루트 LICENSE 전문과 다릅니다")
        mf = manifest["files"].get("LICENSE")
        if mf and mf["sha256"] != C.sha256_file(lic):
            errors.append("mono/LICENSE SHA-256이 manifest.json과 다릅니다")
    ch = mono_dir / "CHANGELOG.md"
    if not ch.is_file() or not re.search(rf"^##\s+\[?v?{re.escape(v)}\]?", ch.read_text(encoding="utf-8"), re.M):
        errors.append(f"mono/CHANGELOG.md에 {v} 항목이 없습니다")
    sans_like = [p.relative_to(mono_dir).as_posix() for p in mono_dir.rglob("*")
                 if p.is_file() and C.forbidden_members([p.name], C.SANS_FORBIDDEN_IN_MONO)]
    if sans_like:
        errors.append(f"mono/에 Sans 파일: {sans_like}")
    errors += verify_files(mono_dir, manifest)
    fr = verify_fonts(mono_dir / "fonts", manifest)
    rep["fonts"] = fr["fonts"]
    errors += fr["errors"]
    extra = sorted(p.name for p in (mono_dir / "fonts").iterdir() if p.is_file()) if (mono_dir / "fonts").is_dir() else []
    want = sorted(Path(s["file"]).name for s in manifest["expected"]["styles"].values())
    if extra != want:
        errors.append(f"mono/fonts 파일 목록 {extra} != {want}")
    rep["errors"] = errors
    rep["ok"] = not errors
    return rep


def woff2_content(path: Path):
    """WOFF2의 압축을 푼 내용(글꼴 표, 메타데이터). 압축 방식의 차이는 포함하지 않는다."""
    from fontTools.ttLib import TTFont

    f = TTFont(path)
    meta = f.reader.flavorData
    return (f.flavor, f.sfntVersion, {t: f.reader[t] for t in f.reader.keys()},
            meta.metaData, meta.privData)


def verify_files(mono_dir: Path, manifest: dict) -> list[str]:
    """manifest.json과 SHA256SUMS.txt의 해시, TTF에서 다시 만든 WOFF2와 CSS의 일치를 확인한다."""
    import web

    errors = []
    for rel, fe in manifest["files"].items():
        p = mono_dir / rel
        if not p.is_file() or p.stat().st_size != fe["bytes"] or C.sha256_file(p) != fe["sha256"]:
            errors.append(f"manifest.json과 다른 파일: {rel}")
    sums = mono_dir / "SHA256SUMS.txt"
    if not sums.is_file() or sums.read_text(encoding="utf-8") != sha256sums(mono_dir, manifest):
        errors.append("SHA256SUMS.txt가 파일과 다릅니다")
    with tempfile.TemporaryDirectory() as tmp:
        try:
            for p in web.build(mono_dir, Path(tmp)):
                rel = p.relative_to(tmp).as_posix()
                have = mono_dir / "web" / rel
                # WOFF2의 Brotli 압축 바이트는 운영체제와 CPU에 따라 다를 수 있어 압축을 푼 표를 비교합니다.
                # 커밋된 파일의 바이트는 위의 manifest.json 해시가 고정합니다.
                same = have.is_file() and (woff2_content(have) == woff2_content(p) if p.suffix == ".woff2"
                                           else have.read_bytes() == p.read_bytes())
                if not same:
                    errors.append(f"web/{rel}이 TTF에서 다시 만든 결과와 다릅니다")
        except (OSError, ImportError) as e:
            errors.append(f"웹 파일 재생성 실패: {e}")
    return errors


def sha256sums(mono_dir: Path, manifest: dict) -> str:
    rels = sorted([*manifest["files"], "manifest.json"])
    return "".join(f"{C.sha256_file(mono_dir / r)}  {r}\n" for r in rels)


def compare_builds(rebuilt_dir: Path, committed_dir: Path) -> dict:
    """재현 빌드 결과와 저장소 폰트를 비교한다. 바이트 일치 여부와, 다르면 head 생성/수정 시각과 checkSumAdjustment를 뺀
    모든 테이블, 글리프 윤곽, 폭, name, cmap 일치 여부를 기록한다."""
    from fontTools.ttLib import TTFont

    out = {}
    for s in C.MONO_STYLES:
        name = f"{PS}-{s}.ttf"
        a, b = Path(rebuilt_dir) / name, Path(committed_dir) / name
        r = {"rebuilt_sha256": C.sha256_file(a), "committed_sha256": C.sha256_file(b), "rebuilt_bytes": a.stat().st_size,
             "committed_bytes": b.stat().st_size}
        r["byte_identical"] = r["rebuilt_sha256"] == r["committed_sha256"]
        fa, fb = TTFont(a), TTFont(b)
        ta, tb = sorted(fa.reader.keys()), sorted(fb.reader.keys())
        r["tables_equal_set"] = ta == tb
        diff_tables = []
        for t in sorted(set(ta) & set(tb)):
            if t == "head":
                ha, hb = fa["head"], fb["head"]
                keys = [k for k in vars(ha) if k not in ("created", "modified", "checkSumAdjustment") and not k.startswith("_")]
                if any(getattr(ha, k, None) != getattr(hb, k, None) for k in keys):
                    diff_tables.append("head")
                r["head_created"] = [ha.created, hb.created]
                r["head_modified"] = [ha.modified, hb.modified]
                continue
            raw_a = fa.reader[t] if t in fa.reader.tables else None
            raw_b = fb.reader[t] if t in fb.reader.tables else None
            if raw_a is None or raw_a != raw_b:
                diff_tables.append(t)
        r["differing_tables_excluding_head_timestamps"] = diff_tables
        ga, gb = fa.getGlyphOrder(), fb.getGlyphOrder()
        r["glyph_order_equal"] = ga == gb
        r["glyphs"] = [len(ga), len(gb)]
        if "glyf" in diff_tables and ga == gb:
            r["glyph_outline_diffs"] = sum(1 for g in ga if fa["glyf"][g].compile(fa["glyf"]) != fb["glyf"][g].compile(fb["glyf"]))
        r["hmtx_equal"] = fa["hmtx"].metrics == fb["hmtx"].metrics
        r["cmap_equal"] = fa.getBestCmap() == fb.getBestCmap()
        r["name_equal"] = {(n.nameID, n.platformID, n.platEncID, n.langID, n.toUnicode()) for n in fa["name"].names} == \
                          {(n.nameID, n.platformID, n.platEncID, n.langID, n.toUnicode()) for n in fb["name"].names}
        r["equivalent"] = r["byte_identical"] or (r["tables_equal_set"] and not diff_tables and r["glyph_order_equal"])
        out[name] = r
    out["ok"] = all(v["equivalent"] for k, v in out.items() if k != "ok")
    return out


# ---------------------------------------------------------------------------------------------------------------------
# 패키징

def package(mono_dir: Path, version: str, out_dir: Path) -> dict:
    mono_dir, out_dir = Path(mono_dir), Path(out_dir)
    repo = mono_dir.parent
    rels = C.list_files(repo, C.MONO_ARCHIVE_PATHS)
    bad = [r for r in rels if not r.startswith("mono/")]
    if bad:
        raise C.FailClosed(f"Mono 아카이브 후보에 mono/ 밖 파일: {bad}")
    root = f"TrajectMono-v{version}"
    zpath = out_dir / f"{root}.zip"
    summ = C.write_zip(zpath, root, repo, rels, arc_map=lambda r: r[len("mono/"):])
    forbidden = C.forbidden_members(summ["members"], C.SANS_FORBIDDEN_IN_MONO)
    if forbidden:
        zpath.unlink()
        raise C.FailClosed(f"Mono 아카이브에 Sans 항목: {forbidden}")
    assets = [zpath]
    for s in C.MONO_STYLES:
        dst = out_dir / f"{PS}-{s}.ttf"
        shutil.copyfile(mono_dir / "fonts" / dst.name, dst)
        assets.append(dst)
    (out_dir / "SHA256SUMS.txt").write_text("".join(f"{C.sha256_file(a)}  {a.name}\n" for a in assets))
    summ["assets"] = [a.name for a in assets] + ["SHA256SUMS.txt"]
    summ["sans_members"] = forbidden
    return summ


def manifest_files(mono_dir: Path) -> list[str]:
    return ([f"fonts/{PS}-{s}.ttf" for s in C.MONO_STYLES] + [f"web/woff2/{PS}-{s}.woff2" for s in C.MONO_STYLES]
            + ["web/traject-mono.css", "LICENSE", "README.md", "CHANGELOG.md"])


def manifest_from(mono_dir: Path, version: str, status: str = "stable") -> dict:
    """mono/manifest.json 생성(현재 파일의 실측값으로)."""
    mono_dir = Path(mono_dir)
    fv = C.font_version(version)
    styles = {}
    for s in C.MONO_STYLES:
        medium = s == "Medium"
        styles[s] = {"file": f"fonts/{PS}-{s}.ttf", "family": f"{FAMILY} Medium" if medium else FAMILY,
                     "subfamily": "Regular" if medium else s, "fullname": f"{FAMILY} {s}", "postscript": f"{PS}-{s}",
                     "usWeightClass": C.MONO_STATIC_WEIGHTS[s]}
    files = {rel: {"bytes": (mono_dir / rel).stat().st_size, "sha256": C.sha256_file(mono_dir / rel)}
             for rel in manifest_files(mono_dir)}
    return {
        "name": FAMILY,
        "version": version,
        "status": status,
        "tag": f"{TAG_PREFIX}{version}",
        "license": "OFL-1.1",
        "expected": {
            "family": FAMILY,
            "version_string": f"Version {fv}",
            "font_version": fv,
            "isFixedPitch": 1,
            "unitsPerEm": 1000,
            "advanceWidths": sorted(ALLOWED_WIDTHS),
            "styles": styles,
        },
        "files": files,
    }


def write_manifest(mono_dir: Path, version: str) -> None:
    """manifest.json과 SHA256SUMS.txt를 다시 쓴다."""
    mono_dir = Path(mono_dir)
    write_json(mono_dir / "manifest.json", manifest_from(mono_dir, version))
    (mono_dir / "SHA256SUMS.txt").write_text(sha256sums(mono_dir, load_manifest(mono_dir)), encoding="utf-8")


def write_json(path: Path, obj) -> None:
    Path(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")
