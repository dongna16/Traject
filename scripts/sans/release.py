"""Traject(Sans) 릴리스 파이프라인: 태그 파싱, 입력 점검(fail-closed), 스테이징과 검증, 저장소 일치 확인, Sans 전용 패키징.

  python scripts/sans/release.py --tag sans-v1.4.0 --source-dir <릴리스 스테이징 트리> --out-dir <출력>
  python scripts/sans/release.py --version 1.4.0 ...      (태그 없이 버전 지정)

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
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--repo", default=str(C.REPO))
    a = ap.parse_args(argv)
    version = C.version_from_tag(a.tag, S.TAG_PREFIX) if a.tag else a.version
    C.parse_version(version)
    out, repo = Path(a.out_dir), Path(a.repo)
    report = {"typeface": "Traject", "version": version, "font_version": C.font_version(version)}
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


if __name__ == "__main__":
    main()
