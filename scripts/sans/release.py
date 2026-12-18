"""Traject(Sans) 릴리스 파이프라인: 태그 파싱, 입력 점검(fail-closed), 스테이징과 검증, 저장소 일치 확인, Sans 전용 패키징.

  python scripts/sans/release.py --tag sans-v1.4.0 --source-dir <릴리스 스테이징 트리> --out-dir <출력>
  python scripts/sans/release.py --version 1.4.0 ...      (태그 없이 버전 지정)
  python scripts/sans/release.py --tag sans-v1.5.0 --check-compat-tags [--out-dir <출력>]

태그 정책(1.5.0부터)
  sans-vX.Y.Z 태그로 발행하고, 같은 커밋에 vX.Y.Z 호환 태그를 함께 붙입니다. jsDelivr의 @latest와 semver 범위는 v* 태그만
  해석하므로 호환 태그가 없으면 CDN이 v1.4.0에 멈춥니다. v* 호환 태그는 어떤 워크플로도 실행하지 않습니다.
  --check-compat-tags는 두 태그가 모두 있고 같은 커밋을 가리키는지 확인하며, 어긋나면 exit 1로 차단합니다.
  --out-dir 없이 주면 태그 확인만 하고 끝냅니다. v1.1.0~v1.4.0 기존 태그는 그대로 둡니다.

순서
  1. 태그(sans-v*)에서 버전을 읽습니다. 형식이 다르면 차단합니다.
  2. 입력 트리(--source-dir 또는 TRAJECT_SANS_SOURCE_DIR)를 점검합니다. 없거나 필수 파일이 빠지면 exit 1로 차단합니다.
  3. 입력에서 Sans 허용 경로만 스테이징하고 메타데이터(name 1, 2, 3, 5, 16, 17, head.fontRevision, CSS 참조)를 검증합니다.
  4. 스테이징 결과가 태그 커밋의 저장소 트리와 바이트 단위로 같은지 확인합니다(같지 않으면 sync.py로 먼저 반영하고 커밋해야 합니다).
  5. 저장소 트리를 다시 검증하고 Sans 경로만 TrajectSans-v<버전>.zip으로 묶습니다(mono/ 0건 확인).
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sans_lib as S  # noqa: E402

C = S.C


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--tag")
    g.add_argument("--version")
    ap.add_argument("--source-dir", default=os.environ.get("TRAJECT_SANS_SOURCE_DIR", ""))
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--repo", default=str(C.REPO))
    ap.add_argument("--check-compat-tags", action="store_true",
                    help="sans-vX.Y.Z와 vX.Y.Z 호환 태그가 같은 커밋인지 확인(1.5.0 이상은 둘 다 필수)")
    a = ap.parse_args(argv)
    version = C.version_from_tag(a.tag, S.TAG_PREFIX) if a.tag else a.version
    C.parse_version(version)
    repo = Path(a.repo)
    if a.check_compat_tags:
        ct = S.check_compat_tags(version, repo)
        for e in ct["errors"]:
            print("오류:", e)
        if not ct["ok"]:
            raise C.FailClosed("태그 정책 위반: sans-v 발행 태그와 v 호환 태그는 같은 커밋이어야 합니다")
        print(f"태그 정책 통과: {ct['release_tag']}, {ct['compat_tag']} -> {(ct['release_commit'] or ct['compat_commit'] or '-')[:12]}")
        if not a.out_dir:
            return
    if not a.out_dir:
        ap.error("--out-dir가 필요합니다(--check-compat-tags만 실행할 때는 생략 가능)")
    out = Path(a.out_dir)
    report = {"typeface": "Traject", "version": version, "font_version": C.font_version(version),
              "tags": S.compat_tags(version)}
    src = S.require_inputs(a.source_dir or None)
    report["stage"] = S.stage(src, out / "work/sans-tree")
    report["verify_input"] = S.verify_tree(out / "work/sans-tree", version)
    if not report["verify_input"]["ok"]:
        C.dump_json(out / "sans-release.json", report)
        raise C.FailClosed("입력 검증 실패: " + "; ".join(report["verify_input"]["errors"][:10]))
    report["compare_repo"] = S.compare_with_repo(out / "work/sans-tree", repo)
    if not report["compare_repo"]["ok"]:
        C.dump_json(out / "sans-release.json", report)
        raise C.FailClosed("입력 트리와 저장소 트리가 다릅니다(sync.py 반영과 커밋 필요)")
    report["verify_repo"] = S.verify_tree(repo, version, require_changelog=True)
    if not report["verify_repo"]["ok"]:
        C.dump_json(out / "sans-release.json", report)
        raise C.FailClosed("저장소 트리 검증 실패: " + "; ".join(report["verify_repo"]["errors"][:10]))
    summ = S.package(repo, version, out / "dist")
    report["package"] = summ
    C.dump_json(out / "sans-release.json", report)
    print(f"Traject {version}: {summ['file']} {summ['bytes']:,}바이트, 파일 {summ['files']}개, Mono 항목 0건")
    print(local_release_steps(version, out / "dist"))


def local_release_steps(version: str, dist: Path) -> str:
    """로컬 빌드 배포 모드의 다음 단계 안내(실행하지 않고 출력만 한다)."""
    plan = S.compat_tags(version)
    rt, ct = plan["release_tag"], plan["compat_tag"]
    if not plan["compat_required"]:
        return (f"\n{version}은 기존 {ct} 태그로 이미 발행한 버전입니다. 검증과 패키징 재현만 확인했으며, "
                f"새 태그와 릴리스는 만들지 않습니다.")
    lines = ["", "다음 단계(로컬 빌드 배포 모드, 직접 확인 후 실행):",
             f"  git tag -a {rt} -m 'Traject {version}' <커밋>",
             f"  git tag -a {ct} -m 'Traject {version} (jsDelivr 호환)' <같은 커밋>",
             f"  python scripts/sans/release.py --tag {rt} --check-compat-tags",
             f"  git push --atomic origin {rt} {ct}"]
    lines.append(f"  python scripts/common/changelog.py CHANGELOG.md {version} > <노트 파일>")
    lines.append(f"  gh release create {rt} --verify-tag --title 'Traject v{version}' --notes-file <노트 파일> --latest \\")
    lines.append(f"    {dist}/TrajectSans-v{version}.zip {dist}/TrajectVariable.ttf {dist}/SHA256SUMS.txt")
    return "\n".join(lines)


if __name__ == "__main__":
    main()
