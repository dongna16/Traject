"""Traject Mono 패키징: mono/를 먼저 검증한 뒤 Mono 파일만 TrajectMono-v<버전>.zip으로 묶습니다.

  python scripts/mono/package.py --version 0.8.0 --out-dir <출력>

ZIP 구성: TrajectMono-v<버전>/ 아래 fonts/(TTF 3종), web/(WOFF2 3종과 CSS), LICENSE, README.md, CHANGELOG.md,
manifest.json, SHA256SUMS.txt. ZIP 옆에 TTF 3종과 SHA256SUMS.txt를 둡니다. Sans 파일은 절대 넣지 않습니다.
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
    ap.add_argument("--version", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--mono-dir", default=str(M.MONO))
    a = ap.parse_args(argv)
    rep = M.verify_package_dir(Path(a.mono_dir), a.version)
    if not rep["ok"]:
        raise C.FailClosed("패키징 전 Mono 검증 실패: " + "; ".join(rep["errors"][:10]))
    summ = M.package(Path(a.mono_dir), a.version, Path(a.out_dir))
    C.dump_json(Path(a.out_dir) / "mono-package.json", summ)
    print(f"{summ['file']} {summ['bytes']:,}바이트, 파일 {summ['files']}개, Sans 항목 {len(summ['sans_members'])}건")


if __name__ == "__main__":
    main()
