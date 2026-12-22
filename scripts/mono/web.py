"""Traject Mono 웹 배포 파일: 전체 WOFF2 세 개와 CSS를 만듭니다. 같은 TTF와 도구 버전이면 바이트까지 같습니다.

  python scripts/mono/web.py [--mono-dir mono] [--out-dir <출력, 기본 mono/web>]

대체 글꼴 보정값(FALLBACKS)은 Traject Mono의 1칸 폭 0.55em, 세로 지표 1005, -295, 0과 각 글꼴의 1칸 폭에서 계산합니다.
한글은 size-adjust = 1.1 / 대체 글꼴 한글 1자 폭이며 unicode-range로 한글에만 적용합니다.
size-adjust = 0.55 / 대체 글꼴 1칸 폭, ascent-override = 1.005 / size-adjust, descent-override = 0.295 / size-adjust.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont

MONO = Path(__file__).resolve().parents[2] / "mono"
STYLES = {"Regular": 400, "Medium": 500, "Bold": 700}
CELL, ASCENT, DESCENT = 0.55, 1.005, 0.295
# 패밀리 접미사: (1칸 폭(em), Regular local() 이름, Bold local() 이름)
FALLBACKS = {
    "Menlo": (1233 / 2048, ("Menlo Regular", "Menlo-Regular"), ("Menlo Bold", "Menlo-Bold")),
    "Consolas": (1126 / 2048, ("Consolas",), ("Consolas Bold", "Consolas-Bold")),
    "Courier": (1229 / 2048, ("Courier New", "CourierNewPSMT"), ("Courier New Bold", "CourierNewPS-BoldMT")),
}


# 웹폰트를 받기 전의 한글. 시스템 한글 글꼴의 폭을 Traject Mono의 2칸(1.1em)에 맞춥니다. unicode-range로 한글에만 적용합니다.
# 패밀리 접미사: (한글 1자 폭(em), Regular, Medium, Bold의 local() 이름)
# Apple SD Gothic Neo의 0.865em은 글꼴 파일 값이고, 맑은 고딕의 1.0em은 Windows Server의 Chrome과 Edge에서 잰 값입니다.
KOREAN_RANGE = "U+1100-11FF, U+3130-318F, U+A960-A97F, U+AC00-D7A3, U+D7B0-D7FF"
KOREAN = {
    "Apple SD Gothic Neo": (0.865, ("Apple SD Gothic Neo Regular", "AppleSDGothicNeo-Regular"),
                            ("Apple SD Gothic Neo Medium", "AppleSDGothicNeo-Medium"),
                            ("Apple SD Gothic Neo Bold", "AppleSDGothicNeo-Bold")),
    "Malgun Gothic": (1.0, ("Malgun Gothic", "MalgunGothic"), ("Malgun Gothic", "MalgunGothic"),
                      ("Malgun Gothic Bold", "MalgunGothicBold")),
}


def korean_css() -> list[str]:
    out = ["/* 웹폰트를 받기 전의 한글 대체 글꼴. 한글 2칸 폭과 줄 높이를 Traject Mono에 맞춥니다. */", ""]
    for name, (width, *faces) in KOREAN.items():
        adjust = 2 * CELL / width
        for weight, locals_ in zip(("100 449", "450 599", "600 900"), faces):
            out += ["@font-face {", f"  font-family: 'Traject Mono Fallback {name}';", "  font-style: normal;",
                    f"  font-weight: {weight};", f"  src: {', '.join(f'local({chr(39)}{n}{chr(39)})' for n in locals_)};",
                    f"  unicode-range: {KOREAN_RANGE};", f"  size-adjust: {adjust * 100:.2f}%;",
                    f"  ascent-override: {ASCENT / adjust * 100:.2f}%;", f"  descent-override: {DESCENT / adjust * 100:.2f}%;",
                    "  line-gap-override: 0%;", "}", ""]
    return out


def css() -> str:
    out = ["/* Traject Mono. SIL Open Font License 1.1, ../LICENSE */", ""]
    for style, weight in STYLES.items():
        out += ["@font-face {", "  font-family: 'Traject Mono';", "  font-style: normal;", f"  font-weight: {weight};",
                "  font-display: swap;", f"  src: url('./woff2/TrajectMono-{style}.woff2') format('woff2');", "}", ""]
    out += ["/* 웹폰트를 받기 전에 쓰는 대체 글꼴. 영문 1칸 폭과 줄 높이를 Traject Mono에 맞춥니다. */", ""]
    for name, (cell, regular, bold) in FALLBACKS.items():
        adjust = CELL / cell
        for weight, locals_ in (("100 599", regular), ("600 900", bold)):
            out += ["@font-face {", f"  font-family: 'Traject Mono Fallback {name}';", "  font-style: normal;",
                    f"  font-weight: {weight};", f"  src: {', '.join(f'local({chr(39)}{n}{chr(39)})' for n in locals_)};",
                    f"  size-adjust: {adjust * 100:.2f}%;", f"  ascent-override: {ASCENT / adjust * 100:.2f}%;",
                    f"  descent-override: {DESCENT / adjust * 100:.2f}%;", "  line-gap-override: 0%;", "}", ""]
    out += korean_css()
    stack = ", ".join(["'Traject Mono'"] + [f"'Traject Mono Fallback {n}'" for n in [*FALLBACKS, *KOREAN]] + ["monospace"])
    out += [":root {", f"  --traject-mono: {stack};", "}", ""]
    return "\n".join(out)


def build(mono_dir: Path, out_dir: Path) -> list[Path]:
    (out_dir / "woff2").mkdir(parents=True, exist_ok=True)
    made = []
    for style in STYLES:
        f = TTFont(mono_dir / "fonts" / f"TrajectMono-{style}.ttf", recalcTimestamp=False)
        f.flavor = "woff2"
        dst = out_dir / "woff2" / f"TrajectMono-{style}.woff2"
        f.save(dst)
        made.append(dst)
    dst = out_dir / "traject-mono.css"
    dst.write_text(css(), encoding="utf-8")
    return made + [dst]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mono-dir", default=str(MONO))
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args(argv)
    for p in build(Path(a.mono_dir), Path(a.out_dir or Path(a.mono_dir) / "web")):
        print(p)


if __name__ == "__main__":
    main()
