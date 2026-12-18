"""Traject(Sans) 빌드 단계: 비공개 파이프라인의 릴리스 스테이징 트리를 입력으로 받아 Sans 허용 경로만 스테이징하고 검증합니다.

  python scripts/sans/build.py --source-dir <릴리스 스테이징 트리> --version 1.4.0 --out-dir <출력>

입력(--source-dir 또는 TRAJECT_SANS_SOURCE_DIR)이 없거나 필수 파일이 빠지면 exit 1로 발행을 차단합니다.
출력: <출력>/sans-tree/(fonts, web, docs, package.json, LICENSE), <출력>/sans-build.json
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
    ap.add_argument("--source-dir", default=os.environ.get("TRAJECT_SANS_SOURCE_DIR", ""))
    ap.add_argument("--version", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    C.parse_version(a.version)
    src = S.require_inputs(a.source_dir or None)
    out = Path(a.out_dir)
    staged = S.stage(src, out / "sans-tree")
    rep = S.verify_tree(out / "sans-tree", a.version)
    C.dump_json(out / "sans-build.json", {"stage": staged, "verify": rep})
    print(f"Sans 스테이징 {staged['files']}파일, 검증 오류 {len(rep['errors'])}건")
    if not rep["ok"]:
        raise C.FailClosed("Sans 빌드 산출물 검증 실패: " + "; ".join(rep["errors"][:10]))


if __name__ == "__main__":
    main()
