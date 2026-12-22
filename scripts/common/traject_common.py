"""Traject 저장소 공용 도구: 경로 경계, 해시, 폰트 메타데이터, 결정적 ZIP, fail-closed 종료.

이 저장소는 두 서체를 함께 관리합니다.
- Traject(Sans): 루트의 fonts/, web/, docs/ 등 기존 경로(태그 v1.1.0~v1.4.0, 이후 sans-v*)
- Traject Mono: mono/ 아래(태그 mono-v*)

경로 경계는 이 파일 하나에서만 정의하고, Sans와 Mono 스크립트, 경계 검사, 테스트가 모두 이 정의를 가져다 사용합니다.
표준 라이브러리와 fontTools만 사용합니다.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

# ---------------------------------------------------------------------------------------------------------------------
# 경로 경계

# Sans 릴리스 동기화가 갱신할 수 있는 경로. 디렉터리는 끝에 '/'를 붙인다(그 안에서만 추가, 교체, 삭제 허용).
SANS_SYNC_PATHS = [
    "fonts/",
    "web/",
    "docs/images/",
    "docs/features.md",
    "docs/usage.md",
    "package.json",
    "LICENSE",
    "CHANGELOG.md",
]

# Sans 배포 아카이브에 넣는 경로(동기화 경로 + 한영 README)
SANS_ARCHIVE_PATHS = SANS_SYNC_PATHS + ["README.md", "README.en.md"]

# Sans 자산 중 바이너리와 웹폰트(버전이 바뀌면 함께 바뀌는 파일)
SANS_ASSET_PATHS = ["fonts/", "web/"]

# Mono 배포 경로
MONO_ROOT = "mono/"
MONO_ARCHIVE_PATHS = ["mono/fonts/", "mono/web/", "mono/LICENSE", "mono/README.md", "mono/CHANGELOG.md",
                      "mono/manifest.json", "mono/SHA256SUMS.txt"]

# 어떤 서체의 릴리스 동기화도 절대 건드리지 않는 경로
PROTECTED_SHARED = [
    "mono/",
    ".github/",
    "scripts/",
    "tests/",
    "README.md",
    "README.en.md",
    ".gitignore",
]

# Sans 아카이브 안에 있으면 안 되는 이름 패턴, Mono 아카이브 안에 있으면 안 되는 이름 패턴
SANS_FORBIDDEN_IN_MONO = ["TrajectVariable*", "Traject-*.ttf", "Traject-*.woff2", "traject.css", "traject-lite.css",
                          "traject-static.css", "traject-fallback.css", "traject-dynamic-subset.css", "dynamic-subset/*"]
MONO_FORBIDDEN_IN_SANS = ["TrajectMono*", "traject-mono*", "mono/*", "*/mono/*"]

JUNK_NAMES = {".DS_Store", "__MACOSX", "__pycache__", ".git", "Thumbs.db"}
ZIP_DATE = (2026, 12, 18, 0, 0, 0)

SANS_STATIC_STYLES = ["Light", "Regular", "Medium", "SemiBold", "Bold", "ExtraBold"]
SANS_STATIC_WEIGHTS = {"Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700, "ExtraBold": 800}
MONO_STYLES = ["Regular", "Medium", "Bold"]
MONO_STATIC_WEIGHTS = {"Regular": 400, "Medium": 500, "Bold": 700}


class FailClosed(SystemExit):
    """입력이나 검증이 확보되지 않았을 때 발행을 막는 종료(exit 1)."""

    def __init__(self, msg: str):
        print(f"[fail-closed] {msg}", file=sys.stderr, flush=True)
        super().__init__(1)


def in_paths(rel: str, paths) -> bool:
    rel = rel.replace("\\", "/")
    for p in paths:
        if p.endswith("/"):
            if rel.startswith(p):
                return True
        elif rel == p:
            return True
    return False


def is_junk(rel: str) -> bool:
    parts = rel.replace("\\", "/").split("/")
    return any(part in JUNK_NAMES or part.startswith("._") for part in parts)


def list_files(root: Path, paths) -> list[str]:
    """root 아래에서 paths 경계에 속하는 일반 파일의 상대 경로(정렬, 잡파일 제외)."""
    out = []
    for p in paths:
        q = root / p.rstrip("/")
        if p.endswith("/"):
            if q.is_dir():
                for f in q.rglob("*"):
                    rel = f.relative_to(root).as_posix()
                    if f.is_file() and not is_junk(rel):
                        out.append(rel)
        elif q.is_file():
            out.append(p)
    return sorted(set(out))


# ---------------------------------------------------------------------------------------------------------------------
# 해시와 git

def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_tree(root: Path, rels) -> dict[str, str]:
    return {r: sha256_file(root / r) for r in rels}


def git(*args, cwd=REPO, check=True) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def git_blob_sha256(ref: str, rel: str, cwd=REPO) -> str | None:
    r = subprocess.run(["git", "show", f"{ref}:{rel}"], cwd=cwd, capture_output=True)
    if r.returncode != 0:
        return None
    return sha256_bytes(r.stdout)


def git_ls_tree(ref: str, cwd=REPO) -> list[str]:
    return [x for x in git("ls-tree", "-r", "--name-only", ref, cwd=cwd).splitlines() if x]


# ---------------------------------------------------------------------------------------------------------------------
# 버전

SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


def parse_version(v: str) -> tuple[int, int, int]:
    m = SEMVER.match(v.strip())
    if not m:
        raise FailClosed(f"버전 형식이 major.minor.patch가 아닙니다: {v!r}")
    return tuple(int(x) for x in m.groups())


def font_version(v: str) -> str:
    """패키지 버전을 폰트 내부 버전으로: 1.4.0 -> '1.400', 1.4.1 -> '1.401', 0.1.0 -> '0.100'."""
    major, minor, patch = parse_version(v)
    if patch > 99:
        raise FailClosed(f"patch 번호는 0~99만 지원합니다: {v}")
    return f"{major}.{minor}{patch:02d}"


def version_from_tag(tag: str, prefix: str) -> str:
    """'sans-v1.4.0' -> '1.4.0'. 접두사가 다르면 차단한다."""
    tag = tag.strip()
    if tag.startswith("refs/tags/"):
        tag = tag[len("refs/tags/"):]
    if not tag.startswith(prefix):
        raise FailClosed(f"태그 {tag!r}가 {prefix!r}로 시작하지 않습니다")
    v = tag[len(prefix):]
    parse_version(v)
    return v


# ---------------------------------------------------------------------------------------------------------------------
# 폰트 메타데이터

NAME_IDS = [0, 1, 2, 3, 4, 5, 6, 11, 12, 13, 14, 16, 17]


def font_meta(path) -> dict:
    from fontTools.ttLib import TTFont

    f = TTFont(path, lazy=True)
    nm = f["name"]
    names = {}
    for i in NAME_IDS:
        rec = nm.getName(i, 3, 1, 0x409)
        names[i] = rec.toUnicode() if rec else None
    widths = sorted({adv for adv, _ in f["hmtx"].metrics.values()})
    os2 = f["OS/2"]
    meta = {
        "names": names,
        "fontRevision": round(float(f["head"].fontRevision), 3),
        "unitsPerEm": f["head"].unitsPerEm,
        "macStyle": f["head"].macStyle,
        "isFixedPitch": f["post"].isFixedPitch,
        "usWeightClass": os2.usWeightClass,
        "usWidthClass": os2.usWidthClass,
        "fsSelection": f"0x{os2.fsSelection:04X}",
        "fsType": os2.fsType,
        "achVendID": os2.achVendID,
        "xAvgCharWidth": os2.xAvgCharWidth,
        "panose_bProportion": os2.panose.bProportion,
        "glyphs": len(f.getGlyphOrder()),
        "cmap": len(f.getBestCmap()),
        "advance_widths": widths if len(widths) <= 8 else f"{len(widths)} distinct ({widths[0]}..{widths[-1]})",
        "variable": "fvar" in f,
    }
    if "fvar" in f:
        meta["axes"] = {a.axisTag: [a.minValue, a.defaultValue, a.maxValue] for a in f["fvar"].axes}
    return meta


def advance_width_set(path) -> set[int]:
    from fontTools.ttLib import TTFont

    return {adv for adv, _ in TTFont(path, lazy=True)["hmtx"].metrics.values()}


# ---------------------------------------------------------------------------------------------------------------------
# 결정적 ZIP

def write_zip(out_zip: Path, root_name: str, src_root: Path, rels, arc_map=None) -> dict:
    """src_root 기준 상대 경로 rels를 root_name/ 아래에 결정적으로 묶는다(날짜 고정, 권한 고정, 정렬).
    arc_map이 있으면 상대 경로를 보관 경로로 바꾼다(예: mono/fonts/x.ttf -> fonts/x.ttf)."""
    rels = sorted(rels)
    arcs = {}
    for r in rels:
        a = arc_map(r) if arc_map else r
        arcs[r] = a
    dirs = set()
    for a in arcs.values():
        parts = a.split("/")[:-1]
        for i in range(1, len(parts) + 1):
            dirs.add("/".join(parts[:i]))
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    tmp = out_zip.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        zi = zipfile.ZipInfo(root_name + "/", ZIP_DATE)
        zi.external_attr = (0o40755 << 16) | 0x10
        z.writestr(zi, b"")
        entries = sorted([(d + "/", None) for d in dirs] + [(a, r) for r, a in arcs.items()])
        for arc, r in entries:
            if r is None:
                zi = zipfile.ZipInfo(f"{root_name}/{arc}", ZIP_DATE)
                zi.external_attr = (0o40755 << 16) | 0x10
                z.writestr(zi, b"")
            else:
                zi = zipfile.ZipInfo(f"{root_name}/{arc}", ZIP_DATE)
                zi.external_attr = 0o100644 << 16
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, (src_root / r).read_bytes(), compresslevel=9)
    tmp.replace(out_zip)
    return zip_summary(out_zip)


def zip_summary(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        files = {n: sha256_bytes(z.read(n)) for n in names if not n.endswith("/")}
    return {"file": path.name, "bytes": path.stat().st_size, "sha256": sha256_file(path), "entries": len(names),
            "files": len(files), "dirs": len(names) - len(files), "members": files}


def forbidden_members(names, patterns) -> list[str]:
    bad = []
    for n in names:
        base = n.rsplit("/", 1)[-1]
        for pat in patterns:
            if fnmatch.fnmatch(base, pat) or fnmatch.fnmatch(n, pat):
                bad.append(n)
                break
    return bad


def dump_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1, sort_keys=False, default=str) + "\n")


def load_json(path):
    return json.loads(Path(path).read_text())
