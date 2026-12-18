"""Traject 단일 저장소 경계와 회귀 검증(Sans와 Mono를 한 번에).

  python scripts/check_monorepo.py [--base-ref <git ref>] [--sans-frozen-ref <git ref>] [--simulate-sync] [--json <출력>]

검사 항목
  1. 경로 경계: 추적 파일이 Sans, Mono, 공용 도구 영역 중 정확히 한 곳에 속하는지, Mono 파일이 mono/ 밖에 없고 Sans 파일이 mono/ 안에 없는지
  2. Sans 메타데이터: 루트 package.json 버전과 폰트 내부 버전, name, head.fontRevision, 고정 파일명, CSS 참조, LICENSE
  3. Mono 메타데이터: mono/manifest.json 해시, name, head.fontRevision, post.isFixedPitch, 폭 {0, 550, 1100}, mono/LICENSE
  4. 패키지 분리: 루트 package.json에 mono 경로 없음, mono/package.json은 별도 이름과 private
  5. LICENSE 분리: 루트는 Traject 고지 3줄과 표준 SIL OFL 1.1, mono/는 원천별 고지 5줄과 같은 전문
  6. 워크플로 격리: release-sans.yml은 sans-v*만, release-mono.yml은 mono-v*만, 입력 미확보 차단, Mono는 --latest=false
  7. 문서: 두 CHANGELOG의 현재 버전 항목, 한영 README 상단 표와 동영 확정 원칙(공식 서체, 릴리스 노트 섹션 없음, 미공개 표기)
  8. --base-ref: 기준 대비 Sans 자산이 바뀌었으면 루트 package.json 버전도, mono/fonts가 바뀌었으면 mono 버전도 바뀌었는지
  9. --sans-frozen-ref: 기준 커밋과 Sans 경로(fonts, web, docs, package.json, LICENSE) 전 파일 SHA-256이 같은지
 10. --simulate-sync: 임시 복제본에서 Sans 경로 범위 동기화를 리허설하고 mono/와 .github/ 보존을 SHA-256으로 확인
하나라도 실패하면 exit 1입니다.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "common"))
sys.path.insert(0, str(HERE / "sans"))
sys.path.insert(0, str(HERE / "mono"))
import traject_common as C  # noqa: E402
import sans_lib as S  # noqa: E402
import monolib_release as M  # noqa: E402

REPO = C.REPO
SHARED_TOOLING = [".github/", "scripts/", "tests/", ".gitignore"]
SANS_ZONE = C.SANS_SYNC_PATHS + ["README.md", "README.en.md"]
SANS_FROZEN_PATHS = ["fonts/", "web/", "docs/features.md", "docs/usage.md", "docs/images/", "package.json", "LICENSE"]
ROOT_LICENSE_HEAD = [
    "Copyright (c) 2026 Kim Dongyoung (Traject).",
    "Copyright 2024 The Asta Sans Project Authors (https://github.com/42dot/Asta-Sans).",
    "Copyright (c) 2016 The Inter Project Authors (https://github.com/rsms/inter)",
]
OFL_SPLIT = "-----------------------------------------------------------"


class Checks:
    def __init__(self):
        self.results = []

    def add(self, name, ok, detail=None):
        self.results.append({"check": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if (detail and not ok) else ""))

    @property
    def ok(self):
        return all(r["ok"] for r in self.results)


def tracked(ref="HEAD"):
    return C.git_ls_tree(ref)


def check_zones(ck: Checks, files):
    unknown, both = [], []
    for f in files:
        zones = [z for z, paths in (("sans", SANS_ZONE), ("mono", ["mono/"]), ("shared", SHARED_TOOLING)) if C.in_paths(f, paths)]
        if not zones:
            unknown.append(f)
        elif len(zones) > 1:
            both.append(f)
    ck.add("경로 영역 분류(모든 추적 파일이 Sans, Mono, 공용 도구 중 한 곳)", not unknown and not both,
           {"unknown": unknown, "multiple": both})
    mono_out = [f for f in files if "TrajectMono" in f and not f.startswith("mono/")]
    ck.add("Mono 파일이 mono/ 밖에 없음", not mono_out, mono_out)
    sans_in = [f for f in files if f.startswith("mono/") and C.forbidden_members([f.rsplit("/", 1)[-1]], C.SANS_FORBIDDEN_IN_MONO)]
    ck.add("Sans 파일이 mono/ 안에 없음", not sans_in, sans_in)


def check_packages(ck: Checks):
    root = json.loads((REPO / "package.json").read_text())
    mono = json.loads((REPO / "mono/package.json").read_text())
    leak = [x for x in root.get("files", []) if "mono" in str(x)] + [k for k in root.get("exports", {}) if "mono" in k]
    ck.add("루트 package.json에 mono 경로 없음", not leak, leak)
    ck.add("mono/package.json 분리(다른 이름, private, OFL-1.1)",
           mono.get("name") != root.get("name") and mono.get("private") is True and mono.get("license") == "OFL-1.1",
           {"root": root.get("name"), "mono": mono.get("name"), "private": mono.get("private")})


def check_licenses(ck: Checks):
    root = (REPO / "LICENSE").read_text(encoding="utf-8")
    mono = (REPO / "mono/LICENSE").read_text(encoding="utf-8")
    rh = root.split("\n\n", 1)[0].splitlines()
    mh = mono.split("\n\n", 1)[0].splitlines()
    ck.add("루트 LICENSE: Traject 고지 3줄(김동영, Asta Sans, Inter)", rh == ROOT_LICENSE_HEAD, rh)
    ck.add("루트 LICENSE: Mono 원천(Geist, Traject Mono) 미포함", "Geist" not in root and "Traject Mono" not in root)
    ck.add("mono/LICENSE: 원천별 고지 5줄(Traject Mono Pilot, Traject, Asta Sans, Geist, Inter)", mh == M.LICENSE_LINES, mh)
    ck.add("두 LICENSE의 SIL OFL 1.1 전문 동일", root.split(OFL_SPLIT, 1)[1] == mono.split(OFL_SPLIT, 1)[1])
    body = root.split(OFL_SPLIT, 1)[1]
    std = ("SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007" in body and "PREAMBLE" in body
           and "DISCLAIMER" in body and "This Font Software is licensed under the SIL Open Font License, Version 1.1." in root)
    ck.add("SIL OFL 1.1 표준 형식(GitHub OFL-1.1 인식 형식 유지)", std)


def load_yaml(path):
    try:
        import yaml
    except ImportError:
        return None
    d = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if "on" not in d and True in d:      # YAML 1.1은 on을 True로 읽는다
        d["on"] = d.pop(True)
    return d


def glob_match(pattern: str, tag: str) -> bool:
    return fnmatch.fnmatchcase(tag, pattern)


def check_workflows(ck: Checks):
    wf = REPO / ".github/workflows"
    files = {p.name: p for p in sorted(wf.glob("*.yml"))}
    ck.add("워크플로 3종 존재", {"release-sans.yml", "release-mono.yml", "verify-monorepo.yml"} <= set(files), sorted(files))
    parsed = {}
    for n, p in files.items():
        d = load_yaml(p)
        if d is None:
            ck.add(f"{n} YAML 파싱", False, "PyYAML 없음(pip install pyyaml)")
            return
        parsed[n] = d
        ck.add(f"{n} YAML 파싱", isinstance(d, dict) and "jobs" in d)
    probe = ["v1.1.0", "v1.4.0", "v2.0.0", "sans-v1.5.0", "mono-v0.1.0", "mono-v1.0.0"]
    for n, prefix in (("release-sans.yml", "sans-v"), ("release-mono.yml", "mono-v")):
        d, text = parsed[n], files[n].read_text(encoding="utf-8")
        tags = d["on"]["push"]["tags"]
        hits = [t for t in probe if any(glob_match(p, t) for p in tags)]
        ck.add(f"{n} 트리거는 {prefix}* 태그만", tags == [f"{prefix}*"] and all(t.startswith(prefix) for t in hits)
               and "branches" not in d["on"]["push"], {"tags": tags, "matches": hits})
        steps = [s for j in d["jobs"].values() for s in j["steps"]]
        runs = "\n".join(s.get("run", "") for s in steps)
        ck.add(f"{n} 입력 미확보 차단(비밀 없으면 exit 1)",
               "exit 1" in runs and "INPUT_URL" in runs and "INPUT_SHA256" in runs and "sha256sum -c" in runs)
        other = "mono" if prefix == "sans-v" else "sans"
        ck.add(f"{n}는 다른 서체 스크립트를 호출하지 않음", f"scripts/{other}/" not in runs)
        publish = "\n".join(s.get("run", "") for s in steps if s.get("name") == "Publish GitHub release")
        isolation = "\n".join(s.get("run", "") for s in steps if s.get("name") == "Check archive isolation")
        if prefix == "sans-v":
            ok = ("TrajectSans-v$ver.zip" in publish and "--latest" in publish and "--latest=false" not in publish
                  and "TrajectMono" not in publish and "mono/" not in publish and "TrajectMono" in isolation)
            ck.add(f"{n} 아카이브 패턴 TrajectSans-v<ver>.zip, 최신 릴리스 지정, Mono 에셋 없음", ok)
        else:
            ok = ("TrajectMono-v$ver.zip" in publish and "--latest=false" in publish and "--prerelease" in publish
                  and "TrajectVariable" not in publish and "TrajectSans" not in publish and "TrajectVariable" in isolation)
            ck.add(f"{n} 아카이브 패턴 TrajectMono-v<ver>.zip, --latest=false, 0.x 프리릴리스, Sans 에셋 없음", ok)
        ck.add(f"{n} 권한은 contents: write만", d.get("permissions") == {"contents": "write"}, d.get("permissions"))
        ck.add(f"{n} 사용자 입력을 run에 직접 보간하지 않음", "${{ github.event.inputs" not in runs and "${{ inputs." not in runs)
    v = parsed["verify-monorepo.yml"]
    ck.add("verify-monorepo.yml은 태그 발행 없이 읽기 권한만",
           v.get("permissions") == {"contents": "read"} and "gh release" not in files["verify-monorepo.yml"].read_text())


def check_docs(ck: Checks, sans_version, mono_version):
    ck.add(f"CHANGELOG.md에 Sans {sans_version} 항목",
           re.search(rf"^##\s+\[?v?{re.escape(sans_version)}\]?", (REPO / "CHANGELOG.md").read_text(encoding="utf-8"), re.M) is not None)
    ck.add(f"mono/CHANGELOG.md에 Mono {mono_version} 항목",
           re.search(rf"^##\s+\[?v?{re.escape(mono_version)}\]?", (REPO / "mono/CHANGELOG.md").read_text(encoding="utf-8"), re.M) is not None)
    ko = (REPO / "README.md").read_text(encoding="utf-8")
    en = (REPO / "README.en.md").read_text(encoding="utf-8")
    ck.add("README.md: 공식 서체 표기와 상단 비교 표", "공식 서체" in ko and "| 서체 | 버전 | 용도 | 다운로드 |" in ko
           and ko.index("| 서체 | 버전 | 용도 | 다운로드 |") < ko.index("## 다운로드"))
    ck.add("README.en.md: official typeface 표기와 상단 비교 표", "official typeface" in en and "| Typeface | Version | Use | Download |" in en
           and en.index("| Typeface | Version | Use | Download |") < en.index("## Download"))
    no_notes = not re.search(r"^##+\s.*(달라진 점|What's new|Changelog|변경 기록)", ko + "\n" + en, re.M | re.I)
    ck.add("README 본문에 버전별 릴리스 노트 섹션 없음", no_notes)
    dead = re.findall(r"releases/tag/mono-v[0-9.]+", ko + en)
    ck.add("미공개 Mono 릴리스로 가는 링크 없음(미공개 표기)", (not dead) and "미공개(`mono-v0.1.0` 발행 예정)" in ko
           and "Unreleased (planned as `mono-v0.1.0`)" in en, dead)
    ck.add("Sans 기존 다운로드와 CDN 링크 유지", "releases/latest" in ko and "@v1.4.0/web/traject-lite.css" in ko
           and "releases/latest" in en and "@v1.4.0/web/traject-lite.css" in en)


def check_base(ck: Checks, base_ref):
    changed = [x for x in C.git("diff", "--name-only", f"{base_ref}...HEAD").splitlines() if x]
    sans_assets = [f for f in changed if C.in_paths(f, C.SANS_ASSET_PATHS)]
    mono_fonts = [f for f in changed if f.startswith("mono/fonts/")]
    base_pkg = subprocess.run(["git", "show", f"{base_ref}:package.json"], cwd=REPO, capture_output=True, text=True)
    base_ver = json.loads(base_pkg.stdout).get("version") if base_pkg.returncode == 0 else None
    head_ver = json.loads((REPO / "package.json").read_text())["version"]
    ck.add("Sans 자산 변경 시 루트 package.json 버전 갱신", not sans_assets or base_ver != head_ver,
           {"changed": sans_assets[:10], "base": base_ver, "head": head_ver})
    bm = subprocess.run(["git", "show", f"{base_ref}:mono/package.json"], cwd=REPO, capture_output=True, text=True)
    base_mver = json.loads(bm.stdout).get("version") if bm.returncode == 0 else None
    head_mver = json.loads((REPO / "mono/package.json").read_text())["version"]
    ck.add("Mono 폰트 변경 시 mono 버전 갱신", not mono_fonts or base_mver != head_mver or base_mver is None,
           {"changed": mono_fonts, "base": base_mver, "head": head_mver})
    return changed


def check_frozen(ck: Checks, ref):
    base_files = [f for f in C.git_ls_tree(ref) if C.in_paths(f, SANS_FROZEN_PATHS)]
    head_files = C.list_files(REPO, SANS_FROZEN_PATHS)
    mism = []
    for f in base_files:
        p = REPO / f
        if not p.is_file() or C.git_blob_sha256(ref, f) != C.sha256_file(p):
            mism.append(f)
    extra = sorted(set(head_files) - set(base_files))
    ck.add(f"Sans 경로 {len(base_files)}파일 SHA-256이 {ref[:12]}와 동일", not mism and not extra, {"mismatch": mism, "extra": extra})
    return {"files": len(base_files), "mismatch": mism, "extra": extra}


def simulate_sync(ck: Checks):
    """임시 복제본에서 (1) 기존 전체 미러 방식과 (2) 새 경로 범위 동기화를 리허설한다."""
    tmp = Path(tempfile.mkdtemp(prefix="traject-sync-rehearsal-"))
    try:
        clone = tmp / "repo"
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(REPO), str(clone)], check=True)
        subprocess.run(["git", "-C", str(clone), "checkout", "-q", C.git("rev-parse", "HEAD").strip()], check=True)
        protected = [f for f in C.git_ls_tree("HEAD", cwd=clone) if C.in_paths(f, ["mono/", ".github/", "scripts/", "tests/"])]
        before = C.hash_tree(clone, protected)
        # 가짜 Sans 스테이징: 현재 Sans 경로 + 교체 1, 추가 1, 삭제 1(다이나믹 서브셋 마지막 조각)
        stage = tmp / "stage"
        for r in C.list_files(clone, C.SANS_SYNC_PATHS) + ["README.md", "README.en.md"]:
            d = stage / r
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(clone / r, d)
        (stage / "CHANGELOG.md").unlink(missing_ok=True)
        css = stage / "web/traject-fallback.css"
        css.write_text(css.read_text(encoding="utf-8") + "\n/* rehearsal */\n", encoding="utf-8")
        (stage / "docs/images/rehearsal-new.svg").write_text("<svg xmlns='http://www.w3.org/2000/svg'/>\n")
        chunks = sorted((stage / "web/dynamic-subset").glob("*.woff2"))
        chunks[-1].unlink()
        # (1) 기존 방식(전체 미러) 위험 재현: rsync --delete로 스테이징을 저장소에 그대로 덮으면 mono/와 .github/가 지워진다
        mirror = tmp / "mirror"
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(clone), str(mirror)], check=True)
        rs = subprocess.run(["rsync", "-a", "--delete", "--exclude", ".git", f"{stage}/", f"{mirror}/"], capture_output=True)
        mirror_lost = [f for f in protected if not (mirror / f).exists()] if rs.returncode == 0 else None
        # (2) 새 방식: 경로 범위 동기화
        r = subprocess.run([sys.executable, str(clone / "scripts/sans/sync.py"), "--source-dir", str(stage), "--repo", str(clone),
                            "--json", str(tmp / "sync.json")], capture_output=True, text=True)
        rep = json.loads((tmp / "sync.json").read_text()) if (tmp / "sync.json").exists() else {}
        after = C.hash_tree(clone, [f for f in protected if (clone / f).is_file()])
        lost = sorted(set(before) - set(after))
        changed = sorted(f for f in after if before[f] != after[f])
        git_changed = rep.get("after", {}).get("git_changed", [])
        expect = {"web/traject-fallback.css", "docs/images/rehearsal-new.svg", chunks[-1].relative_to(stage).as_posix()}
        ok = (r.returncode == 0 and not lost and not changed and set(git_changed) == expect
              and (clone / "CHANGELOG.md").is_file() and (clone / "README.md").read_bytes() == (REPO / "README.md").read_bytes())
        detail = {"returncode": r.returncode, "stderr": r.stderr[-500:], "protected_files": len(protected),
                  "protected_deleted": lost, "protected_changed": changed, "git_changed": git_changed,
                  "old_mirror_deleted_protected": len(mirror_lost) if mirror_lost is not None else "rsync 없음",
                  "old_mirror_deleted_mono": len([f for f in (mirror_lost or []) if f.startswith("mono/")])}
        ck.add("경로 범위 동기화 리허설: mono/, .github/, scripts/, tests/ 무손상, 변경은 허용 경로 3건만", ok, detail)
        # (3) 경계 밖 쓰기 시도는 차단되는지(입력에 mono/가 섞이면 fail-closed)
        (stage / "mono").mkdir(exist_ok=True)
        (stage / "mono/TrajectMonoPilot-Regular.ttf").write_bytes(b"x")
        r2 = subprocess.run([sys.executable, str(clone / "scripts/sans/sync.py"), "--source-dir", str(stage), "--repo", str(clone),
                             "--dry-run"], capture_output=True, text=True)
        ck.add("Sans 입력에 Mono 파일이 섞이면 동기화 차단(exit 1)", r2.returncode == 1, r2.stderr[-300:])
        return detail
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-ref", default=None)
    ap.add_argument("--sans-frozen-ref", default=None)
    ap.add_argument("--simulate-sync", action="store_true")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    ck = Checks()
    out = {}
    files = tracked("HEAD") if C.git("status", "--porcelain").strip() == "" else sorted(
        set(C.git("ls-files").splitlines()) | set(C.git("ls-files", "--others", "--exclude-standard").splitlines()))
    check_zones(ck, files)
    sans_version = json.loads((REPO / "package.json").read_text())["version"]
    sv = S.verify_tree(REPO, sans_version, require_changelog=True)
    out["sans_verify"] = sv
    ck.add(f"Sans 메타데이터 검증(버전 {sans_version}, 폰트 {len(sv['fonts'])}개, CSS 참조 {sv['css']['url_refs']}개)", sv["ok"], sv["errors"])
    mv = M.verify_package_dir(REPO / "mono")
    out["mono_verify"] = mv
    ck.add(f"Mono 메타데이터 검증(버전 {mv['version']}, 폰트 {len(mv['fonts'])}개)", mv["ok"], mv["errors"])
    check_packages(ck)
    check_licenses(ck)
    check_workflows(ck)
    check_docs(ck, sans_version, mv["version"])
    if a.base_ref:
        out["changed_vs_base"] = check_base(ck, a.base_ref)
    if a.sans_frozen_ref:
        out["sans_frozen"] = check_frozen(ck, a.sans_frozen_ref)
    if a.simulate_sync:
        out["sync_rehearsal"] = simulate_sync(ck)
    out["checks"] = ck.results
    out["ok"] = ck.ok
    if a.json:
        C.dump_json(Path(a.json), out)
    print(f"\n검사 {len(ck.results)}건 중 통과 {sum(r['ok'] for r in ck.results)}건, 실패 {sum(not r['ok'] for r in ck.results)}건")
    if not ck.ok:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
