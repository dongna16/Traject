"""Traject(Sans) 셰이핑 회귀 검사.

공개 폰트를 HarfBuzz로 실제 셰이핑해 기준값(tests/golden/sans-shaping.json)과 비교합니다.
  1) 표본 문자열 셰이핑: 글리프 이름, 전진폭, 위치 이동(가변본 300, 400, 700, 800, Lite, 정적 Regular와 Bold, 기능 켜기와 끄기)
  2) 한글 NFD 조합: 완성형 11,172자(Lite는 수록 2,350자)를 NFD로 풀어 셰이핑하면 완성형과 같은 글리프 하나가 되는지(기준값 없이 항상 0건이어야 함)
  3) 테이블 지문: 윤곽(glyf, gvar), cmap, 폭(hmtx), 레이아웃(GSUB, GPOS)의 SHA-256. 글자 모양을 바꾸지 않는 판에서는 바뀌면 안 됩니다

사용:
  python scripts/sans/regress.py            # 기준값과 비교(차이가 있으면 exit 1)
  python scripts/sans/regress.py --write    # 의도한 변경 뒤 기준값 갱신(커밋 전에 차이를 검토)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
GOLDEN = REPO / "tests/golden/sans-shaping.json"

# 젝트 실사용 문자열과 Traject가 보장하는 조판 기능 표본
CORPUS = [
    "JECT 5기 모집이 시작되었습니다.",
    "지원서는 12월 31일(수) 23:59까지 제출해 주세요.",
    "@김동영 님이 「디자인 시스템 v2」 문서에 댓글을 남겼습니다.",
    "가-나 (젝트) [공지] 오전:오후 «젝트» 기획/디자인 온/오프 정렬↕순서 무한∞루프",
    "단축키 ⌘K ⌥⇧⌃ ⎋ ⌫ ⏎ ▸ ☑ ⌖ ⌁ ⌯ ⌀",
    "참가비 15,000원 · 정원 120명 · 잔여 7석",
    "회원가입 → 이메일 인증 → 프로필 작성",
    "AVATAR Type, WAVE; To Yo Vo P. 1/2 3/4",
    "The quick brown fox jumps over the lazy dog 0123456789",
    "Tiếng Việt: Ấ Ầ Ẩ Ẫ Ậ Ắ Ằ Ẳ Ẵ Ặ Ế Ề Ể Ễ Ệ Ố Ồ Ổ Ỗ Ộ",
    "① ② ③ Ⓐ ⓐ ◎ ◐ ◑ ⊙ ▣ ◈ ⊕ ⊗ ™ ℠",
    "「낫표」 『겹낫표』 〈화살괄호〉 《겹화살괄호》",
    "똠양꿍 햏 뷁 쀍 똠방각하",
]
FEATURES = {
    "default": {},
    "tnum": {"tnum": True},
    "ss05": {"ss05": True},
    "calt-off": {"calt": False},
    "kern-off": {"kern": False},
}
FONTS = [
    ("variable", "fonts/TrajectVariable.ttf", [300, 400, 700, 800]),
    ("lite", "web/TrajectVariable-Lite.woff2", [400]),
    ("static-regular", "fonts/static/Traject-Regular.ttf", [None]),
    ("static-bold", "fonts/static/Traject-Bold.ttf", [None]),
]
FINGERPRINT_TABLES = ["glyf", "gvar", "cmap", "hmtx", "GSUB", "GPOS"]


def _hb():
    try:
        import uharfbuzz as hb
    except ImportError:
        sys.exit("uharfbuzz가 필요합니다(pip install uharfbuzz)")
    return hb


def _font_bytes(path: Path) -> bytes:
    data = path.read_bytes()
    if data[:4] == b"wOF2":
        import io
        from fontTools.ttLib import TTFont
        buf = io.BytesIO()
        f = TTFont(io.BytesIO(data))
        f.flavor = None
        f.save(buf)
        data = buf.getvalue()
    return data


def _load(path: Path):
    hb = _hb()
    from fontTools.ttLib import TTFont
    data = _font_bytes(path)
    font = hb.Font(hb.Face(data))
    tt = TTFont(path)
    names = tt.getGlyphOrder()
    return font, tt, names


def _shape(font, names, text, wght, feats):
    hb = _hb()
    if wght is not None:
        font.set_variations({"wght": wght})
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, feats)
    return [f"{names[i.codepoint]}@{p.x_advance}" + (f"+{p.x_offset},{p.y_offset}" if p.x_offset or p.y_offset else "")
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


def _fingerprint(tt) -> dict:
    return {t: hashlib.sha256(tt.getTableData(t)).hexdigest()[:16] for t in FINGERPRINT_TABLES if t in tt}


def _nfd_failures(font, tt, names) -> list[str]:
    cmap = tt.getBestCmap()
    bad = []
    for c in range(0xAC00, 0xD7A4):
        if c not in cmap:
            continue
        got = _shape(font, names, unicodedata.normalize("NFD", chr(c)), None, {})
        if len(got) != 1 or got[0].split("@")[0] != cmap[c]:
            bad.append(f"U+{c:04X}")
    return bad


def collect() -> dict:
    out = {"fonts": {}}
    for key, rel, weights in FONTS:
        font, tt, names = _load(REPO / rel)
        entry = {"file": rel, "fingerprint": _fingerprint(tt), "shaping": {}}
        for w in weights:
            for fname, feats in FEATURES.items():
                k = f"{w or 'static'}/{fname}"
                entry["shaping"][k] = [" ".join(_shape(font, names, s, w, feats)) for s in CORPUS]
        if weights[0] is not None:
            font.set_variations({"wght": 400})
        entry["nfd_failures"] = _nfd_failures(font, tt, names)
        out["fonts"][key] = entry
    return out


def compare(cur: dict, gold: dict) -> list[str]:
    errs = []
    for key, c in cur["fonts"].items():
        if c["nfd_failures"]:
            errs.append(f"{key}: NFD 한글 조합 실패 {len(c['nfd_failures'])}자 {c['nfd_failures'][:5]}")
        g = gold["fonts"].get(key)
        if g is None:
            errs.append(f"{key}: 기준값 없음(--write로 생성)")
            continue
        for t, h in c["fingerprint"].items():
            if g["fingerprint"].get(t) != h:
                errs.append(f"{key}: {t} 테이블이 기준값과 다름")
        for k, lines in c["shaping"].items():
            for i, (a, b) in enumerate(zip(lines, g["shaping"].get(k, []))):
                if a != b:
                    errs.append(f"{key} {k}: 표본 {i + 1} {CORPUS[i][:24]!r} 셰이핑이 기준값과 다름")
    return errs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="현재 폰트로 기준값을 다시 씁니다")
    a = ap.parse_args(argv)
    cur = collect()
    if a.write:
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text(json.dumps(cur, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"기준값 갱신: {GOLDEN.relative_to(REPO)}")
        nfd = {k: len(v["nfd_failures"]) for k, v in cur["fonts"].items()}
        print(f"NFD 조합 실패: {nfd}")
        return 1 if any(nfd.values()) else 0
    if not GOLDEN.is_file():
        print("기준값 파일이 없습니다. --write로 먼저 생성하세요", file=sys.stderr)
        return 1
    errs = compare(cur, json.loads(GOLDEN.read_text(encoding="utf-8")))
    n = sum(len(v["shaping"]) * len(CORPUS) for v in cur["fonts"].values())
    if errs:
        print(f"셰이핑 회귀 {len(errs)}건(표본 {n}건 검사)", file=sys.stderr)
        for e in errs[:40]:
            print("  " + e, file=sys.stderr)
        return 1
    print(f"셰이핑 회귀 0건: 표본 {n}건, 테이블 지문 {sum(len(v['fingerprint']) for v in cur['fonts'].values())}개, NFD 조합 실패 0자")
    return 0


if __name__ == "__main__":
    sys.exit(main())
