"""Traject 단일 저장소 회귀 테스트(Sans와 Mono 경계, fail-closed 차단, 아카이브 격리, 경로 범위 동기화 리허설).

  python -m unittest discover -s tests -v

비공개 빌드 입력이 없는 환경(GitHub 러너 등)에서도 통과하도록 구성했습니다. 아래 환경 변수가 있으면 실제 릴리스
파이프라인 통합 테스트도 실행합니다.
  TRAJECT_SANS_SOURCE_DIR   Sans 릴리스 스테이징 트리(예: build/traject-1.4/github-release)
  TRAJECT_MONO_SOURCE_DIR   Mono 비공개 작업 공간 루트(scripts/mono/build-inputs.json 기준)
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "common"))
sys.path.insert(0, str(SCRIPTS / "sans"))
sys.path.insert(0, str(SCRIPTS / "mono"))

import traject_common as C  # noqa: E402

PY = sys.executable
CLEAN_ENV = {k: v for k, v in os.environ.items() if k not in ("TRAJECT_SANS_SOURCE_DIR", "TRAJECT_MONO_SOURCE_DIR")}
CLEAN_ENV["PYTHONDONTWRITEBYTECODE"] = "1"


def run(*args, env=None):
    return subprocess.run([PY, *map(str, args)], cwd=REPO, capture_output=True, text=True, env=env or CLEAN_ENV)


class Versioning(unittest.TestCase):
    def test_font_version_mapping(self):
        self.assertEqual(C.font_version("1.4.0"), "1.400")
        self.assertEqual(C.font_version("1.4.1"), "1.401")
        self.assertEqual(C.font_version("0.1.0"), "0.100")

    def test_tag_prefixes(self):
        self.assertEqual(C.version_from_tag("sans-v1.5.0", "sans-v"), "1.5.0")
        self.assertEqual(C.version_from_tag("refs/tags/mono-v0.1.0", "mono-v"), "0.1.0")
        with self.assertRaises(SystemExit):
            C.version_from_tag("v1.4.0", "sans-v")
        with self.assertRaises(SystemExit):
            C.version_from_tag("mono-v0.1.0", "sans-v")


class FailClosed(unittest.TestCase):
    """입력이 확보되지 않으면 두 서체 모두 빌드와 릴리스가 exit 1로 차단되어야 한다."""

    def assertBlocked(self, r):
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("[fail-closed]", r.stderr)

    def test_sans_build_without_input(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertBlocked(run("scripts/sans/build.py", "--version", "1.4.0", "--out-dir", out))
            self.assertBlocked(run("scripts/sans/build.py", "--version", "1.4.0", "--out-dir", out, "--source-dir", Path(out) / "nope"))
            empty = Path(out) / "empty"
            empty.mkdir()
            self.assertBlocked(run("scripts/sans/build.py", "--version", "1.4.0", "--out-dir", Path(out) / "o", "--source-dir", empty))
            self.assertFalse((Path(out) / "o" / "sans-tree").exists())

    def test_sans_release_without_input(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertBlocked(run("scripts/sans/release.py", "--tag", "sans-v1.4.0", "--out-dir", out))
            self.assertFalse((Path(out) / "dist").exists())

    def test_sans_release_rejects_foreign_tag(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertBlocked(run("scripts/sans/release.py", "--tag", "mono-v0.1.0", "--out-dir", out))
            self.assertBlocked(run("scripts/sans/release.py", "--tag", "v1.4.0", "--out-dir", out))

    def test_sans_partial_input_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            (src / "fonts").mkdir(parents=True)
            (src / "fonts/TrajectVariable.ttf").write_bytes((REPO / "fonts/TrajectVariable.ttf").read_bytes()[:64])
            r = run("scripts/sans/build.py", "--version", "1.4.0", "--out-dir", Path(tmp) / "o", "--source-dir", src)
            self.assertBlocked(r)
            self.assertIn("필수 입력 없음", r.stderr)

    def test_mono_build_without_input(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertBlocked(run("scripts/mono/build.py", "--out-dir", out))
            empty = Path(out) / "empty"
            empty.mkdir()
            self.assertBlocked(run("scripts/mono/build.py", "--out-dir", Path(out) / "o", "--source-dir", empty))
            self.assertFalse((Path(out) / "o" / "fonts").exists())

    def test_mono_release_without_input(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertBlocked(run("scripts/mono/release.py", "--tag", "mono-v0.1.0", "--out-dir", out))
            self.assertFalse((Path(out) / "dist").exists())

    def test_mono_release_rejects_version_mismatch(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/mono/release.py", "--tag", "mono-v0.2.0", "--out-dir", out)
            self.assertBlocked(r)
            self.assertBlocked(run("scripts/mono/release.py", "--tag", "sans-v1.4.0", "--out-dir", out))

    def test_mono_tampered_input_blocked(self):
        """입력 고정 목록의 파일이 하나라도 다르면 차단(진입점만 있고 나머지가 없거나 내용이 다른 작업 공간)."""
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            entry = src / "scripts/traject_mono/pilot_build.py"
            entry.parent.mkdir(parents=True)
            entry.write_text("raise SystemExit('must not run')\n")
            r = run("scripts/mono/build.py", "--out-dir", src / "out", "--source-dir", src)
            self.assertBlocked(r)
            self.assertIn("입력 SHA-256 불일치: scripts/traject_mono/pilot_build.py", r.stderr)


class Isolation(unittest.TestCase):
    """저장소 트리에서 두 아카이브를 만들고 서로의 파일이 0건인지 확인한다."""

    def test_sans_archive_has_no_mono(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/sans/package.py", "--version", "1.4.0", "--out-dir", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            z = Path(out) / "TrajectSans-v1.4.0.zip"
            names = zipfile.ZipFile(z).namelist()
            self.assertFalse([n for n in names if "/mono/" in n or "TrajectMono" in n])
            self.assertIn("TrajectSans-v1.4.0/fonts/TrajectVariable.ttf", names)
            self.assertIn("TrajectSans-v1.4.0/CHANGELOG.md", names)
            self.assertEqual(sorted(p.name for p in Path(out).iterdir() if p.suffix != ".json"),
                             ["SHA256SUMS.txt", "TrajectSans-v1.4.0.zip", "TrajectVariable.ttf"])

    def test_mono_archive_has_no_sans(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/mono/package.py", "--version", "0.1.0", "--out-dir", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            names = zipfile.ZipFile(Path(out) / "TrajectMono-v0.1.0.zip").namelist()
            self.assertEqual(sorted(n for n in names if not n.endswith("/")), [
                "TrajectMono-v0.1.0/CHANGELOG.md", "TrajectMono-v0.1.0/LICENSE", "TrajectMono-v0.1.0/README.md",
                "TrajectMono-v0.1.0/fonts/TrajectMonoPilot-Bold.ttf", "TrajectMono-v0.1.0/fonts/TrajectMonoPilot-Regular.ttf"])
            self.assertFalse(C.forbidden_members(names, C.SANS_FORBIDDEN_IN_MONO))

    def test_package_refuses_wrong_version(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(run("scripts/sans/package.py", "--version", "1.5.0", "--out-dir", out).returncode, 1)
            self.assertEqual(run("scripts/mono/package.py", "--version", "0.2.0", "--out-dir", out).returncode, 1)
            self.assertFalse(list(Path(out).glob("*.zip")))


class Boundaries(unittest.TestCase):
    def test_check_monorepo(self):
        r = run("scripts/check_monorepo.py")
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-2000:])

    def test_sync_rehearsal_preserves_mono_and_github(self):
        import check_monorepo as K

        if C.git("status", "--porcelain").strip():
            self.skipTest("작업 트리에 커밋되지 않은 변경이 있어 HEAD 복제 리허설을 건너뜁니다")
        ck = K.Checks()
        detail = K.simulate_sync(ck)
        self.assertTrue(ck.ok, ck.results)
        self.assertEqual(detail["protected_deleted"], [])
        self.assertEqual(detail["protected_changed"], [])


@unittest.skipUnless(os.environ.get("TRAJECT_SANS_SOURCE_DIR"), "TRAJECT_SANS_SOURCE_DIR 없음(비공개 입력 필요)")
class SansReleaseIntegration(unittest.TestCase):
    def test_release(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/sans/release.py", "--version", C.load_json(REPO / "package.json")["version"], "--out-dir", out,
                    env=dict(os.environ))
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])


@unittest.skipUnless(os.environ.get("TRAJECT_MONO_SOURCE_DIR"), "TRAJECT_MONO_SOURCE_DIR 없음(비공개 입력 필요)")
class MonoReleaseIntegration(unittest.TestCase):
    def test_release(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/mono/release.py", "--version", C.load_json(REPO / "mono/manifest.json")["version"], "--out-dir", out,
                    env=dict(os.environ))
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
