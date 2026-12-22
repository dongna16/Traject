"""Traject Mono 검증: mono/ 폰트 메타데이터(name 1, 2, 3, 4, 5, 6, head.fontRevision, post.isFixedPitch, 폭 {0, 550, 1100}),
manifest.json과 SHA256SUMS.txt 해시, WOFF2와 CSS 재생성 일치,
mono/LICENSE(원천별 저작권 6줄과 SIL OFL 1.1 전문), package.json, CHANGELOG를 확인합니다.

  python scripts/mono/verify.py [--version 1.0.0] [--compare-build <재현 빌드 fonts 폴더>] [--json <출력>]

--compare-build를 주면 재현 빌드 결과가 저장소 폰트와 같은지(바이트, 또는 head 생성/수정 시각만 다른지) 확인합니다.
하나라도 어긋나면 exit 1입니다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monolib_release as M  # noqa: E402

C = M.C


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default=None)
    ap.add_argument("--mono-dir", default=str(M.MONO))
    ap.add_argument("--compare-build", default=None)
    ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    rep = M.verify_package_dir(Path(a.mono_dir), a.version)
    if a.compare_build:
        rep["compare_build"] = M.compare_builds(Path(a.compare_build), Path(a.mono_dir) / "fonts")
        if not rep["compare_build"]["ok"]:
            rep["errors"].append("재현 빌드 결과가 저장소 폰트와 다릅니다")
            rep["ok"] = False
    if a.json:
        C.dump_json(Path(a.json), rep)
    for e in rep["errors"]:
        print("오류:", e)
    print(f"Mono 검증 {'통과' if rep['ok'] else '실패'} (버전 {rep['version']}, 폰트 {len(rep['fonts'])}개)")
    if not rep["ok"]:
        raise C.FailClosed("Mono 검증 실패")


if __name__ == "__main__":
    main()
