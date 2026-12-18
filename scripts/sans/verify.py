"""Traject(Sans) 검증 단계: 저장소 루트(기본) 또는 지정 트리의 Sans 메타데이터, 고정 파일명, CSS 참조, LICENSE를 검증합니다.

  python scripts/sans/verify.py --version 1.4.0 [--tree <트리>] [--compare-source <스테이징 트리>] [--json <출력>]

--compare-source를 주면 입력 트리와 저장소 트리의 Sans 동기화 경로가 바이트 단위로 같은지도 확인합니다.
하나라도 어긋나면 exit 1입니다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sans_lib as S  # noqa: E402

C = S.C


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", required=True)
    ap.add_argument("--tree", default=str(C.REPO))
    ap.add_argument("--compare-source", default=None)
    ap.add_argument("--require-changelog", action="store_true")
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    rep = S.verify_tree(Path(a.tree), a.version, require_changelog=a.require_changelog)
    if a.compare_source:
        S.require_inputs(a.compare_source)
        rep["compare_source"] = S.compare_with_repo(Path(a.compare_source), Path(a.tree))
        if not rep["compare_source"]["ok"]:
            rep["errors"].append("입력 트리와 저장소 트리 불일치")
            rep["ok"] = False
    if a.json:
        C.dump_json(Path(a.json), rep)
    for e in rep["errors"]:
        print("오류:", e)
    print(f"Sans 검증 {'통과' if rep['ok'] else '실패'} (버전 {a.version}, 폰트 {len(rep['fonts'])}개)")
    if not rep["ok"]:
        raise C.FailClosed("Sans 검증 실패")


if __name__ == "__main__":
    main()
