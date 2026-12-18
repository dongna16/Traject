"""Traject(Sans) 패키징 단계: 저장소 트리를 먼저 검증한 뒤 Sans 경로만 TrajectSans-v<버전>.zip으로 묶습니다.

  python scripts/sans/package.py --version 1.4.0 --out-dir <출력> [--repo <저장소 루트>]

출력: TrajectSans-v<버전>.zip, TrajectVariable.ttf, SHA256SUMS.txt. mono/와 TrajectMono* 파일은 절대 넣지 않습니다.
검증이 실패하면 아무것도 만들지 않고 exit 1입니다.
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
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--repo", default=str(C.REPO))
    a = ap.parse_args(argv)
    rep = S.verify_tree(Path(a.repo), a.version, require_changelog=True)
    if not rep["ok"]:
        raise C.FailClosed("패키징 전 Sans 검증 실패: " + "; ".join(rep["errors"][:10]))
    summ = S.package(Path(a.repo), a.version, Path(a.out_dir))
    C.dump_json(Path(a.out_dir) / "sans-package.json", {k: v for k, v in summ.items()})
    print(f"{summ['file']} {summ['bytes']:,}바이트, 파일 {summ['files']}개, Mono 항목 {len(summ['mono_members'])}건")


if __name__ == "__main__":
    main()
