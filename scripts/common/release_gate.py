"""릴리스 워크플로의 발행 여부 판정과 태그, 버전 정합성 검사(Sans와 Mono 공용, 비밀 불필요).

  python scripts/common/release_gate.py --typeface sans --tag sans-v1.5.0 --event push \
      [--mode verify-only|publish] [--auto-release <저장소 변수 값>] [--github-output <파일>] [--summary <파일>]

자동 발행은 명시적 opt-in입니다. 저장소 변수 TRAJECT_SANS_AUTO_RELEASE(Sans) 또는 TRAJECT_MONO_AUTO_RELEASE(Mono)가
정확히 'true'일 때만 발행 단계로 넘어갑니다. 그 밖의 값(미설정, 'True', '1', 'yes' 등)은 모두 비활성으로 봅니다.

판정 규칙
  - 태그 푸시(push): opt-in이 활성이면 발행, 비활성이면 비발행 검증만 하고 통과합니다(로컬 빌드 배포 모드).
  - 수동 실행(workflow_dispatch) mode=verify-only(기본): 항상 비발행 검증만 합니다.
  - 수동 실행 mode=publish: opt-in이 활성일 때만 발행하고, 비활성이면 발행을 차단합니다(exit 1).
  - 그 밖의 이벤트나 mode 값: 차단합니다(exit 1).

정합성 검사
  - Sans: 태그가 sans-vX.Y.Z 형식이고 루트 package.json 버전과 같으며 CHANGELOG.md에 X.Y.Z 항목이 있는지
  - Mono: 태그가 mono-vX.Y.Z 형식이고 mono/package.json, mono/manifest.json 버전과 같으며 mono/CHANGELOG.md에 항목이 있는지
v* 태그(v1.4.0, v1.5.0 등)는 어느 서체에서도 받지 않습니다. v*는 jsDelivr 호환 전용 태그이며 발행을 시작하지 않습니다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import traject_common as C  # noqa: E402

TYPEFACES = {
    "sans": {
        "label": "Traject(Sans)",
        "prefix": "sans-v",
        "var": "TRAJECT_SANS_AUTO_RELEASE",
        "versions": ["package.json"],
        "changelog": "CHANGELOG.md",
    },
    "mono": {
        "label": "Traject Mono",
        "prefix": "mono-v",
        "var": "TRAJECT_MONO_AUTO_RELEASE",
        "versions": ["mono/package.json", "mono/manifest.json"],
        "changelog": "mono/CHANGELOG.md",
    },
}
MODES = ("verify-only", "publish")
EVENTS = ("push", "workflow_dispatch")


def opted_in(value) -> bool:
    """저장소 변수 값이 정확히 'true'일 때만 opt-in으로 본다(앞뒤 공백만 허용)."""
    return isinstance(value, str) and value.strip() == "true"


def decide(event: str, mode: str | None, auto_release) -> dict:
    """발행 여부를 판정한다. blocked가 True면 워크플로는 exit 1로 멈춰야 한다."""
    on = opted_in(auto_release)
    mode = (mode or "").strip() or None
    if event == "push":
        if mode is not None:
            return {"publish": False, "blocked": True, "opt_in": on, "mode": mode,
                    "reason": "태그 푸시에는 mode를 지정할 수 없습니다"}
        if on:
            return {"publish": True, "blocked": False, "opt_in": True, "mode": "auto",
                    "reason": "자동 발행 opt-in 활성 상태이므로 발행 단계를 실행합니다(입력 비밀이 없으면 fail-closed로 차단)"}
        return {"publish": False, "blocked": False, "opt_in": False, "mode": "auto",
                "reason": "자동 발행 opt-in 비활성 상태이므로 로컬 빌드 배포 모드로 발행 단계를 건너뜁니다"}
    if event == "workflow_dispatch":
        mode = mode or "verify-only"
        if mode == "verify-only":
            return {"publish": False, "blocked": False, "opt_in": on, "mode": mode,
                    "reason": "verify-only 모드이므로 비발행 검증만 실행하고 발행 단계를 건너뜁니다"}
        if mode == "publish":
            if on:
                return {"publish": True, "blocked": False, "opt_in": True, "mode": mode,
                        "reason": "publish 모드이며 자동 발행 opt-in 활성 상태이므로 발행 단계를 실행합니다"}
            return {"publish": False, "blocked": True, "opt_in": False, "mode": mode,
                    "reason": "publish 모드를 요청했지만 자동 발행 opt-in이 비활성이라 발행을 차단합니다"
                              "(로컬 빌드 배포 모드를 사용하거나 저장소 변수를 'true'로 설정해야 합니다)"}
        return {"publish": False, "blocked": True, "opt_in": on, "mode": mode,
                "reason": f"알 수 없는 mode {mode!r}입니다(verify-only 또는 publish)"}
    return {"publish": False, "blocked": True, "opt_in": on, "mode": mode,
            "reason": f"지원하지 않는 이벤트 {event!r}입니다"}


def consistency(typeface: str, tag: str, repo: Path = C.REPO) -> dict:
    """태그 형식과 버전 정합성. errors가 비어 있으면 통과."""
    t = TYPEFACES[typeface]
    errors, versions = [], {}
    tag = tag.strip()
    if tag.startswith("refs/tags/"):
        tag = tag[len("refs/tags/"):]
    m = re.fullmatch(re.escape(t["prefix"]) + r"(\d+\.\d+\.\d+)", tag)
    version = m.group(1) if m else None
    if not version:
        errors.append(f"태그 {tag!r}가 {t['prefix']}X.Y.Z 형식이 아닙니다")
    for rel in t["versions"]:
        p = repo / rel
        v = json.loads(p.read_text(encoding="utf-8")).get("version") if p.is_file() else None
        versions[rel] = v
        if version and v != version:
            errors.append(f"{rel} 버전 {v}이 태그 버전 {version}과 다릅니다")
    ch = repo / t["changelog"]
    has_entry = bool(version) and ch.is_file() and re.search(
        rf"^##\s+\[?v?{re.escape(version)}\]?", ch.read_text(encoding="utf-8"), re.M) is not None
    if version and not has_entry:
        errors.append(f"{t['changelog']}에 {version} 항목이 없습니다")
    return {"typeface": typeface, "tag": tag, "version": version, "versions": versions,
            "changelog_entry": has_entry, "errors": errors, "ok": not errors}


def summary_markdown(typeface: str, cons: dict, dec: dict) -> str:
    t = TYPEFACES[typeface]
    rows = [
        ("서체", t["label"]),
        ("태그", f"`{cons['tag']}`"),
        ("버전 정합성", "통과" if cons["ok"] else "실패: " + "; ".join(cons["errors"])),
        (f"자동 발행 opt-in(`vars.{t['var']}`)", "활성('true')" if dec["opt_in"] else "비활성"),
        ("모드", f"`{dec['mode']}`"),
        ("발행 단계", "실행" if dec["publish"] else ("차단" if dec["blocked"] else "건너뜀")),
    ]
    lines = [f"## {t['label']} 릴리스 게이트", "", "| 항목 | 값 |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in rows]
    lines += ["", dec["reason"] + "."]
    if not dec["publish"] and not dec["blocked"]:
        lines += ["", "비발행 검증(태그와 버전 정합성, 정적 메타데이터, 저장소 경계)만 실행했습니다. "
                      "발행은 로컬 빌드 배포 절차(`scripts/README.md`)를 따릅니다."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--typeface", required=True, choices=sorted(TYPEFACES))
    ap.add_argument("--tag", required=True)
    ap.add_argument("--event", required=True)
    ap.add_argument("--mode", default="")
    ap.add_argument("--auto-release", default="")
    ap.add_argument("--repo", default=str(C.REPO))
    ap.add_argument("--github-output", default=None)
    ap.add_argument("--summary", default=None)
    a = ap.parse_args(argv)
    cons = consistency(a.typeface, a.tag, Path(a.repo))
    dec = decide(a.event, a.mode, a.auto_release)
    md = summary_markdown(a.typeface, cons, dec)
    print(md)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as f:
            f.write(md)
    publish = cons["ok"] and dec["publish"] and not dec["blocked"]
    if a.github_output:
        with open(a.github_output, "a", encoding="utf-8") as f:
            f.write(f"publish={'true' if publish else 'false'}\n")
            f.write(f"version={cons['version'] or ''}\n")
    if not cons["ok"]:
        raise C.FailClosed("태그와 버전 정합성 실패: " + "; ".join(cons["errors"]))
    if dec["blocked"]:
        raise C.FailClosed(dec["reason"])
    if not publish:
        print(f"::notice title={TYPEFACES[a.typeface]['label']} 발행 건너뜀::{dec['reason']}")


if __name__ == "__main__":
    main()
