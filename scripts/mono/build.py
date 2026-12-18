"""Traject Mono 재현 빌드: 고정된 입력(scripts/mono/build-inputs.json)을 확인한 뒤 작업 공간의 파일럿 파이프라인을 출력 경로만 바꿔 실행합니다.

  python scripts/mono/build.py --source-dir <비공개 작업 공간 루트> --out-dir <출력>

- 입력(--source-dir 또는 TRAJECT_MONO_SOURCE_DIR)이 없거나, 고정 목록의 파이프라인 모듈과 입력 파일 중 하나라도 없거나
  SHA-256이 다르거나, Python과 fontTools 등 도구 버전이 다르면 exit 1로 차단합니다.
- 빌드 중 작업 공간 안 파일 쓰기, 삭제, 이름 변경은 audit hook으로 막습니다(원본 보호).
- 출력: <출력>/fonts/TrajectMonoPilot-{Regular,Bold}.ttf, <출력>/logs/pilot-build.json, <출력>/mono-build.json

--trace-inputs <파일>은 빌드 중 실제로 읽은 작업 공간 파일 전체와 SHA-256을 기록합니다(build-inputs.json 갱신용).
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
    ap.add_argument("--trace-inputs", default=None)
    ap.add_argument("--source-date-epoch", default=None,
                    help="head.created와 modified 고정(초, Unix epoch). 생략하면 build-inputs.json의 값을 사용")
    a = ap.parse_args(argv)
    sde = a.source_date_epoch
    if sde is None and Path(a.inputs).is_file():
        sde = str(C.load_json(a.inputs).get("source_date_epoch") or "") or None
    if sde:
        os.environ["SOURCE_DATE_EPOCH"] = str(int(sde))
    if a.trace_inputs:
        src = Path(a.source_dir).resolve() if a.source_dir else None
        if src is None or not (src / M.ENTRY).is_file():
            raise C.FailClosed("추적 모드에도 작업 공간과 빌드 진입점이 필요합니다")
    else:
        src = M.require_inputs(a.source_dir or None, Path(a.inputs), a.allow_toolchain_drift)
    rep = M.run_pilot_build(src, Path(a.out_dir), trace=bool(a.trace_inputs))
    if a.trace_inputs:
        files = {r: C.sha256_file(src / r) for r in rep["inputs_read"]}
        C.dump_json(Path(a.trace_inputs), {"entry": M.ENTRY, "toolchain": M.toolchain(), "files": files})
        rep["inputs_read"] = len(files)
    C.dump_json(Path(a.out_dir) / "mono-build.json", rep)
    if rep["blocked_writes"]:
        raise C.FailClosed(f"작업 공간 쓰기 시도 {len(rep['blocked_writes'])}건")
    print("Mono 재현 빌드:", ", ".join(f"{s} {h[:12]}" for s, h in rep["sha256"].items()))


if __name__ == "__main__":
    main()
