"""Traject 단일 저장소 회귀 테스트(Sans와 Mono 경계, fail-closed 차단, 아카이브 격리, 경로 범위 동기화 리허설,
자동 발행 opt-in 게이트, 워크플로 트리거와 태그 정책).

  python -m unittest discover -s tests -v

비공개 빌드 입력이 없는 환경(GitHub 러너 등)에서도 통과하도록 구성했습니다. 아래 환경 변수가 있으면 실제 릴리스
파이프라인 통합 테스트도 실행합니다.
  TRAJECT_SANS_SOURCE_DIR   Sans 릴리스 스테이징 트리(예: <path/to/workspace>/release-staging)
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


MONO_V = C.load_json(REPO / "mono/manifest.json")["version"]
MONO_TAG = f"mono-v{MONO_V}"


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
            self.assertBlocked(run("scripts/mono/release.py", "--tag", MONO_TAG, "--out-dir", out))
            self.assertFalse((Path(out) / "dist").exists())

    def test_mono_release_rejects_version_mismatch(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/mono/release.py", "--tag", "mono-v9.9.9", "--out-dir", out)
            self.assertBlocked(r)
            self.assertBlocked(run("scripts/mono/release.py", "--tag", "sans-v1.4.0", "--out-dir", out))

    def test_mono_tampered_input_blocked(self):
        """입력 고정 목록의 파일이 하나라도 다르면 차단(일부만 있거나 내용이 다른 작업 공간)."""
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            entry = src / "build/traject-mono/pilot-0.7/fonts/TrajectMonoPilot-Regular.ttf"
            entry.parent.mkdir(parents=True)
            entry.write_bytes(b"x")
            r = run("scripts/mono/build.py", "--out-dir", src / "out", "--source-dir", src)
            self.assertBlocked(r)
            self.assertIn("입력 SHA-256 불일치: build/traject-mono/pilot-0.7/fonts/TrajectMonoPilot-Regular.ttf", r.stderr)


class Isolation(unittest.TestCase):
    """저장소 트리에서 두 아카이브를 만들고 서로의 파일이 0건인지 확인한다."""

    def test_sans_archive_has_no_mono(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/sans/package.py", "--version", "1.8.0", "--out-dir", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            z = Path(out) / "TrajectSans-v1.8.0.zip"
            names = zipfile.ZipFile(z).namelist()
            self.assertFalse([n for n in names if "/mono/" in n or "TrajectMono" in n])
            self.assertIn("TrajectSans-v1.8.0/fonts/TrajectVariable.ttf", names)
            self.assertIn("TrajectSans-v1.8.0/CHANGELOG.md", names)
            self.assertEqual(sorted(p.name for p in Path(out).iterdir() if p.suffix != ".json"),
                             ["SHA256SUMS.txt", "TrajectSans-v1.8.0.zip", "TrajectVariable.ttf"])

    def test_mono_archive_has_no_sans(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/mono/package.py", "--version", MONO_V, "--out-dir", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            names = zipfile.ZipFile(Path(out) / f"TrajectMono-v{MONO_V}.zip").namelist()
            styles = ("Bold", "Medium", "Regular")
            want = ["CHANGELOG.md", "LICENSE", "README.md", "SHA256SUMS.txt", "manifest.json", "web/traject-mono.css"]
            want += [f"fonts/TrajectMono-{s}.ttf" for s in styles] + [f"web/woff2/TrajectMono-{s}.woff2" for s in styles]
            self.assertEqual(sorted(n for n in names if not n.endswith("/")), sorted(f"TrajectMono-v{MONO_V}/{n}" for n in want))
            self.assertFalse(C.forbidden_members(names, C.SANS_FORBIDDEN_IN_MONO))

    def test_package_refuses_wrong_version(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(run("scripts/sans/package.py", "--version", "1.9.0", "--out-dir", out).returncode, 1)
            self.assertEqual(run("scripts/mono/package.py", "--version", "9.9.9", "--out-dir", out).returncode, 1)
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


class ReleaseGate(unittest.TestCase):
    """자동 발행은 vars.TRAJECT_*_AUTO_RELEASE == 'true'일 때만, 기본은 비발행 검증 통과(로컬 빌드 배포 모드)."""

    def gate(self, *args):
        with tempfile.TemporaryDirectory() as tmp:
            out, summ = Path(tmp) / "out", Path(tmp) / "summary"
            r = run("scripts/common/release_gate.py", *args, "--github-output", out, "--summary", summ)
            outputs = dict(x.split("=", 1) for x in out.read_text().splitlines()) if out.exists() else {}
            return r, outputs, summ.read_text(encoding="utf-8") if summ.exists() else ""

    def test_decide_matrix(self):
        import release_gate as G

        for var in (None, "", "false", "True", "TRUE", "1", "yes", "on"):
            d = G.decide("push", "", var)
            self.assertEqual((d["publish"], d["blocked"]), (False, False), var)
            d = G.decide("workflow_dispatch", "publish", var)
            self.assertEqual((d["publish"], d["blocked"]), (False, True), var)
        self.assertEqual(G.decide("push", "", "true")["publish"], True)
        self.assertEqual(G.decide("push", "", " true ")["publish"], True)
        self.assertEqual(G.decide("workflow_dispatch", "", "true")["publish"], False)
        self.assertEqual(G.decide("workflow_dispatch", "verify-only", "true")["publish"], False)
        self.assertEqual(G.decide("workflow_dispatch", "publish", "true")["publish"], True)
        self.assertTrue(G.decide("workflow_dispatch", "release", "true")["blocked"])
        self.assertTrue(G.decide("push", "publish", "true")["blocked"])
        self.assertTrue(G.decide("schedule", "", "true")["blocked"])

    def test_sans_push_default_is_non_publish_green(self):
        r, o, s = self.gate("--typeface", "sans", "--tag", "sans-v1.8.0", "--event", "push", "--auto-release", "")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(o, {"publish": "false", "version": "1.8.0"})
        self.assertIn("로컬 빌드 배포 모드로 발행 단계를 건너뜁니다", s)
        self.assertIn("::notice", r.stdout)

    def test_mono_push_default_is_non_publish_green(self):
        r, o, s = self.gate("--typeface", "mono", "--tag", MONO_TAG, "--event", "push")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(o, {"publish": "false", "version": MONO_V})
        self.assertIn("로컬 빌드 배포 모드", s)

    def test_opt_in_enables_publish(self):
        for tf, tag in (("sans", "sans-v1.8.0"), ("mono", MONO_TAG)):
            r, o, _ = self.gate("--typeface", tf, "--tag", tag, "--event", "push", "--auto-release", "true")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(o["publish"], "true")
            r, o, _ = self.gate("--typeface", tf, "--tag", tag, "--event", "workflow_dispatch", "--mode", "publish",
                                "--auto-release", "true")
            self.assertEqual((r.returncode, o["publish"]), (0, "true"))

    def test_dispatch_publish_without_opt_in_blocked(self):
        for tf, tag in (("sans", "sans-v1.8.0"), ("mono", MONO_TAG)):
            r, o, s = self.gate("--typeface", tf, "--tag", tag, "--event", "workflow_dispatch", "--mode", "publish")
            self.assertEqual(r.returncode, 1)
            self.assertIn("[fail-closed]", r.stderr)
            self.assertEqual(o["publish"], "false")
            self.assertIn("차단", s)
            r, o, _ = self.gate("--typeface", tf, "--tag", tag, "--event", "workflow_dispatch", "--mode", "verify-only",
                                "--auto-release", "true")
            self.assertEqual((r.returncode, o["publish"]), (0, "false"))

    def test_version_consistency_blocks(self):
        bad = [("sans", "sans-v1.9.0"), ("sans", "v1.4.0"), ("sans", "v1.5.0"), ("sans", "mono-v0.1.0"),
               ("mono", "mono-v9.9.9"), ("mono", "v0.1.0"), ("mono", "sans-v1.4.0"), ("sans", "sans-v1.4")]
        for tf, tag in bad:
            r, o, _ = self.gate("--typeface", tf, "--tag", tag, "--event", "push", "--auto-release", "true")
            self.assertEqual(r.returncode, 1, (tf, tag))
            self.assertEqual(o.get("publish"), "false", (tf, tag))


def load_workflow(name):
    try:
        import yaml
    except ImportError:
        return None
    d = yaml.safe_load((REPO / ".github/workflows" / name).read_text(encoding="utf-8"))
    if "on" not in d and True in d:
        d["on"] = d.pop(True)
    return d


def bash_step(name, step_name, job, env, cwd=REPO):
    d = load_workflow(name)
    step = next(s for s in d["jobs"][job]["steps"] if s.get("name") == step_name)
    full = {k: v for k, v in CLEAN_ENV.items() if not k.startswith("GITHUB_")}
    full["PATH"] = str(Path(PY).parent) + os.pathsep + full.get("PATH", "")
    full.update(env)
    return subprocess.run(["bash", "-c", step["run"]], cwd=cwd, capture_output=True, text=True, env=full)


@unittest.skipUnless(load_workflow("release-sans.yml") is not None, "PyYAML 없음")
class Workflows(unittest.TestCase):
    """워크플로 YAML을 실제로 읽어 트리거와 opt-in 분리, fail-closed 단계를 확인한다."""

    WF = ("release-sans.yml", "release-mono.yml", "verify-monorepo.yml")

    def test_v_tags_start_no_workflow(self):
        import check_monorepo as K

        probe = ["v1.1.0", "v1.4.0", "v1.5.0", "v2.0.0", "sans-v1.8.0", "mono-v0.1.0"]
        hits = {n: K.workflow_tag_hits(load_workflow(n), probe) for n in self.WF}
        self.assertEqual(hits, {"release-sans.yml": ["sans-v1.8.0"], "release-mono.yml": ["mono-v0.1.0"],
                                "verify-monorepo.yml": []})

    def test_publish_job_is_gated(self):
        for n, var in (("release-sans.yml", "TRAJECT_SANS_AUTO_RELEASE"), ("release-mono.yml", "TRAJECT_MONO_AUTO_RELEASE")):
            d = load_workflow(n)
            v, p = d["jobs"]["verify"], d["jobs"]["publish"]
            self.assertEqual(p["needs"], "verify")
            self.assertEqual(p["if"], "needs.verify.outputs.publish == 'true'")
            self.assertEqual(p["permissions"], {"contents": "write"})
            self.assertEqual(v["permissions"], {"contents": "read"})
            self.assertEqual(d["permissions"], {"contents": "read"})
            vt = str(v)
            self.assertNotIn("secrets.", vt)
            self.assertNotIn("gh release", vt)
            self.assertIn(f"vars.{var}", str(next(s for s in v["steps"] if s.get("id") == "gate")["env"]))

    def test_verify_gate_step_default_green(self):
        for n, tag in (("release-sans.yml", "sans-v1.8.0"), ("release-mono.yml", MONO_TAG)):
            with tempfile.TemporaryDirectory() as tmp:
                out, summ = Path(tmp) / "o", Path(tmp) / "s"
                r = bash_step(n, "Release gate (opt-in and version consistency)", "verify",
                              {"TAG": tag, "EVENT": "push", "MODE": "", "AUTO_RELEASE": "",
                               "GITHUB_OUTPUT": str(out), "GITHUB_STEP_SUMMARY": str(summ)})
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertIn("publish=false", out.read_text())
                self.assertIn("로컬 빌드 배포 모드", summ.read_text(encoding="utf-8"))

    def test_publish_confirm_and_input_fail_closed(self):
        for n, tag in (("release-sans.yml", "sans-v1.8.0"), ("release-mono.yml", MONO_TAG)):
            with tempfile.TemporaryDirectory() as tmp:
                r = bash_step(n, "Confirm opt-in", "publish", {"TAG": tag, "AUTO_RELEASE": ""})
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("::error::", r.stdout)
                r = bash_step(n, "Confirm opt-in", "publish", {"TAG": tag, "AUTO_RELEASE": "True"})
                self.assertEqual(r.returncode, 1, r.stdout)
                r = bash_step(n, "Confirm opt-in", "publish", {"TAG": tag, "AUTO_RELEASE": "true"})
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                genv = Path(tmp) / "env"
                step = next(s["name"] for s in load_workflow(n)["jobs"]["publish"]["steps"] if "fail-closed" in s.get("name", ""))
                for url, sha in (("", ""), ("https://example.invalid/x.tar.gz", ""), ("", "0" * 64)):
                    r = bash_step(n, step, "publish", {"INPUT_URL": url, "INPUT_SHA256": sha, "RUNNER_TEMP": tmp,
                                                       "GITHUB_ENV": str(genv)})
                    self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                    self.assertIn("발행을 차단합니다", r.stdout)
                self.assertFalse(genv.exists())


class MonoReleaseLinks(unittest.TestCase):
    """공개 후 문서의 Mono 릴리스 링크가 현재 버전 태그만 가리키고, 과거 링크에는 태그가 있는지 확인한다."""

    def docs(self):
        return {n: (REPO / n).read_text(encoding="utf-8") for n in ("README.md", "README.en.md", "mono/README.md", "mono/CHANGELOG.md")}

    def test_current_docs_pass(self):
        import check_monorepo as K

        v = C.load_json(REPO / "mono/manifest.json")["version"]
        self.assertEqual(K.mono_release_link_errors(self.docs(), v), [])

    def test_wrong_or_unreleased_links_fail(self):
        import check_monorepo as K

        v = C.load_json(REPO / "mono/manifest.json")["version"]
        good = self.docs()
        bad = dict(good, **{"README.md": good["README.md"].replace(f"mono-v{v})", "mono-v9.9.9)", 1)})
        self.assertTrue(K.mono_release_link_errors(bad, v))
        bad = dict(good, **{"mono/README.md": good["mono/README.md"] + "\n미공개\n"})
        self.assertTrue(K.mono_release_link_errors(bad, v))
        bad = dict(good, **{"mono/CHANGELOG.md": good["mono/CHANGELOG.md"].replace(f"[{v}]: ", "[x]: ")})
        self.assertTrue(K.mono_release_link_errors(bad, v))
        self.assertTrue(K.mono_release_link_errors(good, "9.9.9"))
        tags = ["mono-v0.1.0", "mono-v0.2.0", "mono-v0.8.0"]
        self.assertEqual(K.mono_release_link_errors(good, v, tags), [])
        ghost = "[0.9.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.9.0"
        bad = dict(good, **{"mono/CHANGELOG.md": good["mono/CHANGELOG.md"] + f"\n{ghost}\n"})
        self.assertIn("mono/CHANGELOG.md: 태그가 없는 릴리스 링크 mono-v0.9.0", K.mono_release_link_errors(bad, v, tags))
        self.assertTrue(K.mono_tag_ok(["mono-v0.1.0"], "0.2.0"))
        self.assertFalse(K.mono_tag_ok(["mono-v0.1.0", "mono-v0.3.0"], "0.2.0"))


class CompatTags(unittest.TestCase):
    """1.5.0부터 sans-vX.Y.Z와 vX.Y.Z 호환 태그가 같은 커밋이어야 한다."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        g = lambda *a: subprocess.run(["git", *a], cwd=self.repo, check=True, capture_output=True)  # noqa: E731
        self.g = g
        g("init", "-q")
        for i in (1, 2):
            (self.repo / "f.txt").write_text(str(i))
            g("add", "f.txt")
            g("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", f"c{i}")

    def tearDown(self):
        self.tmp.cleanup()

    def tag(self, name, ref="HEAD"):
        self.g("-c", "user.name=t", "-c", "user.email=t@example.invalid", "tag", "-a", name, "-m", name, ref)

    def check(self, version):
        import sans_lib as S

        return S.check_compat_tags(version, self.repo)

    def cli(self, tag):
        return run("scripts/sans/release.py", "--tag", tag, "--check-compat-tags", "--repo", self.repo)

    def test_same_commit_passes(self):
        self.tag("sans-v1.5.0")
        self.tag("v1.5.0")
        self.assertTrue(self.check("1.5.0")["ok"])
        r = self.cli("sans-v1.5.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("태그 정책 통과", r.stdout)

    def test_missing_compat_tag_blocked(self):
        self.tag("sans-v1.5.0")
        rep = self.check("1.5.0")
        self.assertFalse(rep["ok"])
        self.assertTrue(any("호환 태그가 없습니다" in e for e in rep["errors"]))
        self.assertEqual(self.cli("sans-v1.5.0").returncode, 1)

    def test_different_commit_blocked(self):
        self.tag("sans-v1.5.0")
        self.tag("v1.5.0", "HEAD~1")
        self.assertFalse(self.check("1.5.0")["ok"])
        self.assertEqual(self.cli("sans-v1.5.0").returncode, 1)

    def test_legacy_versions_need_only_v_tag(self):
        self.tag("v1.4.0")
        self.assertTrue(self.check("1.4.0")["ok"])
        import sans_lib as S

        self.assertFalse(S.compat_tags("1.4.0")["compat_required"])
        self.assertTrue(S.compat_tags("1.5.0")["compat_required"])
        self.assertTrue(S.compat_tags("2.0.0")["compat_required"])


@unittest.skipUnless(os.environ.get("TRAJECT_SANS_SOURCE_DIR"), "TRAJECT_SANS_SOURCE_DIR 없음(비공개 입력 필요)")
class SansReleaseIntegration(unittest.TestCase):
    def test_release(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/sans/release.py", "--version", C.load_json(REPO / "package.json")["version"], "--out-dir", out,
                    env=dict(os.environ))
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])


@unittest.skipUnless(os.environ.get("TRAJECT_MONO_SOURCE_DIR"), "TRAJECT_MONO_SOURCE_DIR 없음(비공개 입력 필요)")
@unittest.skipUnless(C.load_json(REPO / "scripts/mono/build-inputs.json")["version"] == MONO_V, "재현 빌드 입력이 현재 Mono 버전용이 아님")
class MonoReleaseIntegration(unittest.TestCase):
    def test_release(self):
        with tempfile.TemporaryDirectory() as out:
            r = run("scripts/mono/release.py", "--version", C.load_json(REPO / "mono/manifest.json")["version"], "--out-dir", out,
                    env=dict(os.environ))
            self.assertEqual(r.returncode, 0, r.stderr[-2000:])


if __name__ == "__main__":
    unittest.main()
