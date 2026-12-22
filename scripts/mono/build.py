"""Traject Mono 재현 빌드: 고정한 0.700 TTF(scripts/mono/build-inputs.json)를 확인한 뒤 이름과 판 번호를 바꿉니다.

  python scripts/mono/build.py --source-dir <비공개 작업 공간 루트> --out-dir <출력>

- 입력(--source-dir 또는 TRAJECT_MONO_SOURCE_DIR)이 없거나, 고정 목록의 파일이 없거나 SHA-256이 다르거나, Python과
  fontTools 등 도구 버전이 다르면 exit 1로 차단합니다. 입력 작업 공간에는 쓰지 않습니다.
- 출력: <출력>/fonts/TrajectMono-{Regular,Medium,Bold}.ttf, <출력>/mono-build.json
- 0.700 TTF 자체는 비공개 작업 공간의 보존 묶음에서 다시 만듭니다.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monolib_release as M  # noqa: E402

C = M.C


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source-dir", default=os.environ.get("TRAJECT_MONO_SOURCE_DIR", ""))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--inputs", default=str(M.BUILD_INPUTS))
    ap.add_argument("--allow-toolchain-drift", action="store_true", help="도구 버전 차이를 허용(진단용, 발행에는 사용 금지)")
    a = ap.parse_args(argv)
    src = M.require_inputs(a.source_dir or None, Path(a.inputs), a.allow_toolchain_drift)
    rep = M.run_build(src, Path(a.out_dir), Path(a.inputs))
    C.dump_json(Path(a.out_dir) / "mono-build.json", rep)
    print("Mono 재현 빌드:", ", ".join(f"{s} {h[:12]}" for s, h in rep["sha256"].items()))


if __name__ == "__main__":
    main()
