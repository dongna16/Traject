"""Traject Mono 릴리스 파이프라인: 태그 파싱, 입력 점검(fail-closed), 재현 빌드, 저장소 폰트 일치 확인, Mono 전용 패키징.

  python scripts/mono/release.py --tag mono-v0.1.0 --source-dir <비공개 작업 공간 루트> --out-dir <출력>

순서
  1. 태그(mono-v*)에서 버전을 읽고 mono/manifest.json, mono/package.json 버전과 같은지 확인합니다.
  2. 재현 빌드 입력(scripts/mono/build-inputs.json의 파이프라인 모듈과 입력 파일 SHA-256, 도구 버전)을 점검합니다.
     없거나 다르면 exit 1로 차단합니다.
  3. 별도 프로세스로 재현 빌드를 실행하고(작업 공간 쓰기 금지), 결과가 mono/fonts와 같은지 확인합니다
     (바이트 일치, 또는 head 생성/수정 시각과 checkSumAdjustment만 다름).
  4. mono/를 검증하고 Mono 파일만 TrajectMono-v<버전>.zip으로 묶습니다(Sans 0건 확인).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monolib_release as M  # noqa: E402

C = M.C


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--tag")
    g.add_argument("--version")
    ap.add_argument("--source-dir", default=os.environ.get("TRAJECT_MONO_SOURCE_DIR", ""))
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--mono-dir", default=str(M.MONO))
    a = ap.parse_args(argv)
    version = C.version_from_tag(a.tag, M.TAG_PREFIX) if a.tag else a.version
    C.parse_version(version)
    out, mono = Path(a.out_dir), Path(a.mono_dir)
    manifest = M.load_manifest(mono)
    if manifest["version"] != version:
        raise C.FailClosed(f"태그 버전 {version}과 mono/manifest.json 버전 {manifest['version']}이 다릅니다")
    src = M.require_inputs(a.source_dir or None)
    report = {"typeface": "Traject Mono", "version": version, "inputs": "ok"}
    build_dir = out / "work/rebuild"
    r = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parent / "build.py"),
                        "--source-dir", str(src), "--out-dir", str(build_dir)])
    if r.returncode != 0:
        raise C.FailClosed(f"Mono 재현 빌드 실패(exit {r.returncode})")
    report["compare_build"] = M.compare_builds(build_dir / "fonts", mono / "fonts")
    if not report["compare_build"]["ok"]:
        C.dump_json(out / "mono-release.json", report)
        raise C.FailClosed("재현 빌드 결과가 mono/fonts와 다릅니다")
    report["verify"] = M.verify_package_dir(mono, version)
    if not report["verify"]["ok"]:
        C.dump_json(out / "mono-release.json", report)
        raise C.FailClosed("mono/ 검증 실패: " + "; ".join(report["verify"]["errors"][:10]))
    report["package"] = M.package(mono, version, out / "dist")
    C.dump_json(out / "mono-release.json", report)
    p = report["package"]
    print(f"Traject Mono {version}: {p['file']} {p['bytes']:,}바이트, 파일 {p['files']}개, Sans 항목 0건")


if __name__ == "__main__":
    main()
