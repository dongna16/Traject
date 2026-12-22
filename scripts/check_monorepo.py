"""Traject 단일 저장소 경계와 회귀 검증(Sans와 Mono를 한 번에).

  python scripts/check_monorepo.py [--base-ref <git ref>] [--sans-frozen-ref <git ref>] [--simulate-sync] [--json <출력>]

검사 항목
  1. 경로 경계: 추적 파일이 Sans, Mono, 공용 도구 영역 중 정확히 한 곳에 속하는지, Mono 파일이 mono/ 밖에 없고 Sans 파일이 mono/ 안에 없는지
  2. Sans 메타데이터: 루트 package.json 버전과 폰트 내부 버전, name, head.fontRevision, 고정 파일명, CSS 참조, LICENSE
  3. Mono 메타데이터: mono/manifest.json 해시, name, head.fontRevision, post.isFixedPitch, 폭 {0, 550, 1100}, mono/LICENSE
  4. 패키지 분리: 루트 package.json에 mono 경로 없음, mono/package.json은 별도 이름과 private
  5. LICENSE 분리: 루트는 Traject 고지 3줄과 표준 SIL OFL 1.1, mono/는 원천별 고지 6줄과 같은 전문
  6. 워크플로 격리: release-sans.yml은 sans-v*만, release-mono.yml은 mono-v*만, v* 태그는 어떤 워크플로도 시작하지 않음
     자동 발행 opt-in 분리: verify 작업은 비밀 없이 비발행 검증만, publish 작업은 vars.TRAJECT_*_AUTO_RELEASE == 'true'일 때만
     실행하고 입력 미확보 시 exit 1(fail-closed), Mono는 --latest=false, 발행 판정표 검사
  6-1. 태그 정책: 기존 v1.1.0~v1.4.0 유지, sans-vX.Y.Z와 vX.Y.Z 호환 태그 같은 커밋, Mono 커밋에 v* 단독 태그 없음
  7. 문서: 두 CHANGELOG의 현재 버전 항목, 한영 README 상단 표와 동영 확정 원칙(공식 서체, 릴리스 노트 섹션 없음),
     Mono 릴리스 링크(mono-v<버전>) 정합성과 태그 존재, 과거 버전 링크의 태그 존재, mono/ 문서가 ZIP 밖 상대 경로를 가리키지 않는지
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
import release_gate  # noqa: E402,F401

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
    ck.add("mono/LICENSE: 원천별 고지 6줄(Traject Mono, Traject, Asta Sans, Geist, Inter, Iosevka)", mh == M.LICENSE_LINES, mh)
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


RELEASE_WORKFLOWS = (("release-sans.yml", "sans-v", "sans", "TRAJECT_SANS_AUTO_RELEASE"),
                     ("release-mono.yml", "mono-v", "mono", "TRAJECT_MONO_AUTO_RELEASE"))
TAG_PROBE = ["v1.1.0", "v1.4.0", "v1.5.0", "v2.0.0", "sans-v1.5.0", "mono-v0.1.0", "mono-v1.0.0"]


def workflow_tag_hits(d: dict, tags) -> list[str]:
    """GitHub 규칙대로 push 이벤트가 이 태그들에서 워크플로를 시작하는지 흉내 낸다.
    push에 branches만 있고 tags가 없으면 태그 푸시로는 시작하지 않는다."""
    push = (d.get("on") or {}).get("push") if isinstance(d.get("on"), dict) else None
    if push is None:
        return []
    push = push or {}
    pats = push.get("tags")
    if pats is None:
        return [] if ("branches" in push or "branches-ignore" in push) else list(tags)
    return [t for t in tags if any(glob_match(p, t) for p in pats)]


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
    v_hits = {n: workflow_tag_hits(d, [t for t in TAG_PROBE if t.startswith("v")]) for n, d in parsed.items()}
    ck.add("v* 태그(기존 v1.1.0~v1.4.0, 호환 태그 v1.5.0 등)는 어떤 워크플로도 시작하지 않음",
           not any(v_hits.values()), v_hits)
    for n, prefix, typeface, var in RELEASE_WORKFLOWS:
        d, text = parsed[n], files[n].read_text(encoding="utf-8")
        tags = d["on"]["push"]["tags"]
        hits = workflow_tag_hits(d, TAG_PROBE)
        ck.add(f"{n} 트리거는 {prefix}* 태그만", tags == [f"{prefix}*"] and hits == [t for t in TAG_PROBE if t.startswith(prefix)]
               and "branches" not in d["on"]["push"], {"tags": tags, "matches": hits})
        inputs = (d["on"].get("workflow_dispatch") or {}).get("inputs", {})
        mode = inputs.get("mode", {})
        ck.add(f"{n} 수동 실행 mode 입력(verify-only 기본, publish)",
               mode.get("type") == "choice" and mode.get("options") == ["verify-only", "publish"]
               and mode.get("default") == "verify-only" and "tag" in inputs, mode)
        jobs = d["jobs"]
        ck.add(f"{n} 작업은 verify와 publish 두 개", set(jobs) == {"verify", "publish"}, sorted(jobs))
        if set(jobs) != {"verify", "publish"}:
            continue
        vj, pj = jobs["verify"], jobs["publish"]
        vsteps, psteps = vj["steps"], pj["steps"]
        vruns = "\n".join(s.get("run", "") for s in vsteps)
        pruns = "\n".join(s.get("run", "") for s in psteps)
        vtext = yaml_dump(vj)
        ck.add(f"{n} 최상위 권한 contents: read, verify 읽기, publish만 contents: write",
               d.get("permissions") == {"contents": "read"} and vj.get("permissions") == {"contents": "read"}
               and pj.get("permissions") == {"contents": "write"},
               {"top": d.get("permissions"), "verify": vj.get("permissions"), "publish": pj.get("permissions")})
        gate = [s for s in vsteps if s.get("id") == "gate"]
        genv = gate[0].get("env", {}) if gate else {}
        ck.add(f"{n} verify: opt-in 게이트(vars.{var})와 버전 정합성, 정적 메타데이터, 경계 검사",
               bool(gate) and genv.get("AUTO_RELEASE") == f"${{{{ vars.{var} }}}}"
               and f"release_gate.py --typeface {typeface}" in vruns and "--github-output \"$GITHUB_OUTPUT\"" in vruns
               and "--summary \"$GITHUB_STEP_SUMMARY\"" in vruns and "scripts/check_monorepo.py" in vruns
               and f"scripts/{typeface}/verify.py" in vruns
               and vj.get("outputs", {}).get("publish") == "${{ steps.gate.outputs.publish }}", genv)
        ck.add(f"{n} verify: 비밀 참조, 입력 내려받기, 발행 명령 없음(비발행 검증만)",
               "secrets." not in vtext and "gh release" not in vtext and "INPUT_URL" not in vtext and "curl" not in vtext)
        ck.add(f"{n} publish: verify 통과와 opt-in 판정 시에만 실행",
               pj.get("needs") == "verify" and str(pj.get("if", "")).replace(" ", "") == "needs.verify.outputs.publish=='true'",
               {"needs": pj.get("needs"), "if": pj.get("if")})
        confirm = [s for s in psteps if s.get("name") == "Confirm opt-in"]
        ck.add(f"{n} publish: 첫 단계에서 opt-in 재확인('true'가 아니면 exit 1)",
               bool(confirm) and psteps[0] is confirm[0]
               and confirm[0].get("env", {}).get("AUTO_RELEASE") == f"${{{{ vars.{var} }}}}"
               and '"${AUTO_RELEASE:-}" != "true"' in confirm[0].get("run", "") and "exit 1" in confirm[0].get("run", ""))
        fetch = "\n".join(s.get("run", "") for s in psteps if "fail-closed" in s.get("name", ""))
        ck.add(f"{n} publish: 입력 미확보 차단(비밀 없거나 SHA-256 불일치면 exit 1)",
               "exit 1" in fetch and "INPUT_URL" in fetch and "INPUT_SHA256" in fetch and "sha256sum -c" in fetch
               and f"scripts/{typeface}/release.py" in pruns)
        other = "mono" if typeface == "sans" else "sans"
        ck.add(f"{n}는 다른 서체 스크립트를 호출하지 않음", f"scripts/{other}/" not in vruns + pruns)
        publish = "\n".join(s.get("run", "") for s in psteps if s.get("name") == "Publish GitHub release")
        isolation = "\n".join(s.get("run", "") for s in psteps if s.get("name") == "Check archive isolation")
        if typeface == "sans":
            ok = ("TrajectSans-v$ver.zip" in publish and "--latest" in publish and "--latest=false" not in publish
                  and "TrajectMono" not in publish and "mono/" not in publish and "TrajectMono" in isolation)
            ck.add(f"{n} 아카이브 패턴 TrajectSans-v<ver>.zip, 최신 릴리스 지정, Mono 에셋 없음", ok)
        else:
            ok = ("TrajectMono-v$ver.zip" in publish and "--latest=false" in publish and "--prerelease" in publish
                  and "TrajectVariable" not in publish and "TrajectSans" not in publish and "TrajectVariable" in isolation)
            ck.add(f"{n} 아카이브 패턴 TrajectMono-v<ver>.zip, --latest=false, 0.x 프리릴리스, Sans 에셋 없음", ok)
        ck.add(f"{n} 사용자 입력을 run에 직접 보간하지 않음",
               "${{ github.event.inputs" not in vruns + pruns and "${{ inputs." not in vruns + pruns and "${{ vars." not in vruns + pruns)
        gh_text = text.count("gh release create")
        ck.add(f"{n} 발행 명령은 publish 작업에 한 번만", gh_text == 1 and "gh release create" in publish)
    v = parsed["verify-monorepo.yml"]
    ck.add("verify-monorepo.yml은 태그 발행 없이 읽기 권한만, 브랜치 푸시와 PR에서만 실행",
           v.get("permissions") == {"contents": "read"} and "gh release" not in files["verify-monorepo.yml"].read_text()
           and "tags" not in (v["on"].get("push") or {}))
    check_gate_matrix(ck)


def yaml_dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)


def check_gate_matrix(ck: Checks):
    """release_gate.decide 판정표: 기본 비발행 통과, opt-in 활성 시 발행, publish 요청은 opt-in 없으면 차단."""
    import release_gate as G

    cases = [
        ("push", "", None, (False, False)),
        ("push", "", "", (False, False)),
        ("push", "", "false", (False, False)),
        ("push", "", "True", (False, False)),
        ("push", "", "1", (False, False)),
        ("push", "", "yes", (False, False)),
        ("push", "", "true", (True, False)),
        ("workflow_dispatch", "", None, (False, False)),
        ("workflow_dispatch", "verify-only", "true", (False, False)),
        ("workflow_dispatch", "publish", None, (False, True)),
        ("workflow_dispatch", "publish", "false", (False, True)),
        ("workflow_dispatch", "publish", "true", (True, False)),
        ("workflow_dispatch", "release", "true", (False, True)),
        ("schedule", "", "true", (False, True)),
    ]
    bad = []
    for ev, mode, var, want in cases:
        dct = G.decide(ev, mode, var)
        if (dct["publish"], dct["blocked"]) != want:
            bad.append({"event": ev, "mode": mode, "var": var, "got": (dct["publish"], dct["blocked"]), "want": want})
    ck.add(f"발행 판정표 {len(cases)}건(기본 비발행 통과, 'true'만 opt-in, publish 요청은 opt-in 없으면 차단)", not bad, bad)


def check_tags(ck: Checks):
    """로컬에 있는 태그 기준 정책 확인: 기존 v1.1.0~v1.4.0 유지, sans-vX와 vX는 같은 커밋, Mono 커밋에 v* 단독 태그 없음."""
    names = [x for x in C.git("tag", "-l").splitlines() if x]
    commit = {n: S.tag_commit(n) for n in names}
    missing_legacy = [t for t in ("v1.1.0", "v1.2.0", "v1.3.0", "v1.4.0") if t not in commit]
    sans_bad = []
    for n in names:
        if n.startswith(S.TAG_PREFIX):
            ver = n[len(S.TAG_PREFIX):]
            rep = S.check_compat_tags(ver) if C.SEMVER.match(ver) else {"ok": False, "errors": ["형식 오류"]}
            if not rep["ok"]:
                sans_bad.append({n: rep["errors"]})
    mono_bad = []
    for n in names:
        if n.startswith(M.TAG_PREFIX):
            shared = [x for x in names if x.startswith("v") and commit[x] == commit[n]
                      and f"{S.TAG_PREFIX}{x[1:]}" not in names]
            if shared or n[len(M.TAG_PREFIX):].startswith("v"):
                mono_bad.append({n: shared})
    ck.add("기존 v1.1.0~v1.4.0 태그 존재(로컬에 태그가 있을 때)", not names or not missing_legacy, missing_legacy)
    ck.add("sans-vX.Y.Z와 vX.Y.Z 호환 태그는 같은 커밋(1.5.0 이상은 둘 다 필수)", not sans_bad, sans_bad)
    ck.add("Mono 태그 커밋에 v* 단독 태그 없음", not mono_bad, mono_bad)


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
    docs = {"README.md": ko, "README.en.md": en,
            "mono/README.md": (REPO / "mono/README.md").read_text(encoding="utf-8"),
            "mono/CHANGELOG.md": (REPO / "mono/CHANGELOG.md").read_text(encoding="utf-8")}
    tags = [x for x in C.git("tag", "-l").splitlines() if x]
    errs = mono_release_link_errors(docs, mono_version, tags)
    ck.add(f"Mono 릴리스 링크 정합성(mono-v{mono_version}, 한영 README 표, mono/README, mono/CHANGELOG, 과거 링크의 태그)", not errs, errs)
    outside = [f"{n}: {m}" for n in ("mono/README.md", "mono/CHANGELOG.md") for m in re.findall(r"\]\((\.\./[^)\s]*)\)", docs[n])]
    ck.add("mono/ 문서의 상대 링크가 ZIP 밖을 가리키지 않음", not outside, outside)
    ck.add(f"링크된 Mono 태그 mono-v{mono_version}가 존재하거나 다음 발행 대상(기존 Mono 태그보다 높은 버전)",
           not tags or mono_tag_ok(tags, mono_version), f"mono-v{mono_version} 태그 없음")
    ch = (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    sr = (REPO / "scripts/README.md").read_text(encoding="utf-8")
    mch = (REPO / "mono/CHANGELOG.md").read_text(encoding="utf-8")
    ck.add("태그 정책 문서화(sans-vX.Y.Z와 같은 커밋 vX.Y.Z 호환 태그, Mono는 v* 없음)",
           all(s in ch for s in ("`sans-vX.Y.Z`", "`vX.Y.Z` 호환 태그", "`@latest`", "`v*` 태그를 붙이지 않습니다"))
           and all(s in sr for s in ("`sans-vX.Y.Z`", "`vX.Y.Z` 호환 태그", "--check-compat-tags"))
           and "`v*` 태그는 붙이지 않습니다" in mch)
    ck.add("발행 방식 문서화(로컬 빌드 배포 기본, Actions 자동 발행 opt-in, fail-closed)",
           all(s in sr for s in ("로컬 빌드 배포 모드", "TRAJECT_SANS_AUTO_RELEASE", "TRAJECT_MONO_AUTO_RELEASE", "verify-only", "fail-closed")))
    sans_cdn = f"@v{json.loads((REPO / 'package.json').read_text(encoding='utf-8'))['version']}/web/traject-lite.css"
    ck.add(f"Sans 다운로드와 CDN 링크가 현재 버전({sans_cdn})을 가리킴", "releases/latest" in ko and sans_cdn in ko
           and "releases/latest" in en and sans_cdn in en)


def mono_tag_ok(tags: list[str], version: str) -> bool:
    """태그는 병합된 커밋에 붙이므로, 병합 전에는 기존 Mono 태그보다 높은 버전만 태그 없이 허용한다."""
    released = [C.parse_version(t[len(M.TAG_PREFIX):]) for t in tags if re.fullmatch(r"mono-v\d+\.\d+\.\d+", t)]
    return f"{M.TAG_PREFIX}{version}" in tags or all(C.parse_version(version) > v for v in released)


def mono_release_link_errors(docs: dict, version: str, tags: list[str] | None = None) -> list[str]:
    """Mono 릴리스 링크가 현재 Mono 버전 태그를 정확히 가리키는지, 변경 기록의 과거 버전 링크에 태그가 있는지 확인한다
    (문제 목록, 빈 목록이면 통과). 태그가 하나도 없는 얕은 복제본에서는 태그 존재 확인을 건너뛴다."""
    url = f"https://github.com/dongna16/Traject/releases/tag/mono-v{version}"
    errs = []
    for name, text in docs.items():
        if name == "mono/CHANGELOG.md":   # 이전 판의 참조 링크(버전과 태그가 일치하는 줄)는 유지한다
            for old in re.findall(r"(?m)^\[(\d+\.\d+\.\d+)\]: https://github\.com/dongna16/Traject/releases/tag/mono-v\1$", text):
                if tags and old != version and f"{M.TAG_PREFIX}{old}" not in tags:
                    errs.append(f"{name}: 태그가 없는 릴리스 링크 mono-v{old}")
            text = re.sub(r"(?m)^\[(\d+\.\d+\.\d+)\]: https://github\.com/dongna16/Traject/releases/tag/mono-v\1$", "", text)
        for found in re.findall(r"https?://github\.com/[^)\s]*/releases/tag/mono-v[^)\s]*", text):
            if found != url:
                errs.append(f"{name}: 다른 Mono 릴리스 링크 {found}")
        if re.search(r"미공개|Unreleased|발행 예정|planned as", text):
            errs.append(f"{name}: 미공개 표기가 남아 있습니다")
    pre = version.startswith("0.")   # 0.x는 사전 릴리스, 1.0.0부터는 정식 릴리스
    kind = "사전 릴리스" if pre else "정식 릴리스"
    want = {
        "README.md": f"| Traject Mono | `mono-v{version}`" + (" (사전 릴리스)" if pre else "") + " |",
        "README.en.md": f"| Traject Mono | `mono-v{version}`" + (" (pre-release)" if pre else "") + " |",
    }
    links = {
        "README.md": f"[{kind}]({url})",
        "README.en.md": f"[{'Pre-release' if pre else 'Release'}]({url})",
        "mono/README.md": f"| 상태 | {kind}([`mono-v{version}`]({url})) |",
        "mono/CHANGELOG.md": f"[{version}]: {url}",
    }
    for name, s in list(want.items()) + list(links.items()):
        if s not in docs.get(name, ""):
            errs.append(f"{name}: 기대 문구 없음 {s}")
    if f"[GitHub Releases (`mono-v{version}`)]({url})" not in docs.get("mono/README.md", ""):
        errs.append("mono/README.md: 다운로드 경로에 릴리스 링크 없음")
    return errs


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
        (stage / "mono/TrajectMono-Regular.ttf").write_bytes(b"x")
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
    check_tags(ck)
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
