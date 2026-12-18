[한국어](./README.md) | **English**

# Traject

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/header-dark.svg">
  <img width="100%" alt="Traject" src="./docs/images/header-light.svg">
</picture>

Traject is the official typeface of JECT, a non-profit IT community.

The family encompasses all 11,172 modern Hangul syllables alongside Latin letters, figures, and symbols (14,693 characters and 14,783 glyphs in total), distributed as both a single variable font and six static weights ranging from `300 (Light)` to `800 (ExtraBold)`.

## Download

[Download the latest release](https://github.com/dongna16/Traject/releases/latest)

| Path | Contents |
|---|---|
| `fonts/Traject_1.3.ttf` | Single variable font (weights 300–800, 11.6MB) |
| `fonts/static/` | Six static TTFs (Light, Regular, Medium, SemiBold, Bold, ExtraBold) |
| `web/` | WOFF2 web fonts and CSS (`Lite`, full variable, dynamic subset, six static weights, zero-CLS fallback) |

## Preview

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/preview-dark.svg">
  <img width="100%" alt="Traject preview" src="./docs/images/preview-light.svg">
</picture>

## Background and design

JECT created Traject to unite its brand identity and digital products under one cohesive typographic voice. Built on effortless legibility for body text and UI alongside balanced Hangul and Latin rhythm, Traject introduces restrained structural details that give JECT an unmistakable character.

Traject is an open-source derivative redesigned under the SIL Open Font License 1.1 from two proven foundations: [Asta Sans](https://github.com/42dot/Asta-Sans) for Hangul and [Inter 4.1](https://github.com/rsms/inter) for Latin. Outlines, kerning, and OpenType layout features are systematically refined through an automated Python build pipeline.

- **Hangul**: Preserves the crisp horizontal top ticks and circular `ㅇ` counters of the six original Asta Sans masters, while refining stroke flow and terminals across the `ㅅ`, `ㅈ`, `ㅊ`, and `ㄱ` consonant series.
- **Latin and figures**: Unifies terminal angles across `C`, `c`, `e`, `s`, `S`, `J`, `Q`, `l`, `j`, figures `2`, `3`, `5`, `6`, `9`, and symbols `?`, `$`, while calibrating Hangul and Latin optical scale, figure kerning, and sign-matched tabular figures (`tnum`) for digital reading.
- **Korean and symbol typesetting**: Features contextual alternates (`calt`) that vertically center hyphens, parentheses, colons, and slashes (`/`) between Hangul syllables, paired with newly proportioned corner brackets (`「 」`, `『 』`) and angle brackets (`〈 〉`, `《 》`), vertically centered fullwidth punctuation, scale-unified circled characters (`①`–`⑳`, `⓪`, `Ⓐ`–`Ⓩ`, `ⓐ`–`ⓩ`) and geometric shapes, and optically centered eight-way straight arrows.

For the complete OpenType feature reference and typesetting guidelines, see [Features](./docs/features.md) (in Korean).

## Web fonts

Traject provides four web font bundles (a single-file `Lite` variable font, a full variable WOFF2, a `unicode-range` dynamic subset, and six static WOFF2 weights), accompanied by a metric-matched fallback stylesheet for zero Cumulative Layout Shift (CLS).

**`Lite` is recommended** for most websites and web applications. Packing the 2,350 common Hangul syllables, 53 compatibility jamo, 473 Latin characters, and 409 essential Korean symbols (including UI shortcut keys `⌘`, `⌥`, `⇧`, `⌃`), 3,285 characters in total, into a single 696KB file ensures Hangul contextual alignment (`calt`) and kerning work seamlessly without chunk boundaries. Load it directly via the `jsDelivr` CDN:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.3.0/web/traject-lite.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.3.0/web/traject-fallback.css">
```

```css
body {
  font-family: 'Traject', 'Traject Fallback', 'Traject Fallback Malgun', -apple-system, BlinkMacSystemFont, sans-serif;
}
```

| Bundle | Path | Size | Highlights |
|---|---|---|---|
| **`Lite` (recommended)** | `web/Traject_1.3-Lite.woff2` | 696KB | 2,350 common Hangul syllables, jamo, Latin, and core symbols (3,285 chars) in one variable file, full `calt` support |
| Full variable | `web/Traject_1.3.woff2` | 2.34MB | All 14,693 characters including complete 11,172 Hangul syllables, full `calt` support |
| Dynamic subset | `web/dynamic-subset/` (59 chunks) | 13–215KB per chunk | On-demand loading of only the character chunks used on the page (13,948 chars, 3.95MB total) |
| Six static weights | `web/static/` | 522–554KB per weight | Ideal for single-weight pages or environments without variable font support |

Bundle selection criteria, `package.json` integration, Next.js (`next/font/local`) setup, JDS migration, and desktop installation are covered in [Usage](./docs/usage.md) (in Korean).

## Font information

#### Design and production
Kim Dongyoung

#### Hangul source
[Asta Sans](https://github.com/42dot/Asta-Sans), Copyright 2024 The Asta Sans Project Authors

#### Latin source
[Inter](https://github.com/rsms/inter) (v4.1), Copyright (c) 2016 The Inter Project Authors

#### Character support
Hangul (all 11,172 modern syllables), Latin, figures, Korean punctuation, essential symbols (14,693 characters, 14,783 glyphs)

## License

Traject is distributed under the [SIL Open Font License 1.1](./LICENSE). Individuals and organizations are free to use, modify, and redistribute the fonts, including for commercial projects. The font files themselves may not be sold standalone or relicensed, and any modified or redistributed versions must retain the upstream copyright notices alongside the `LICENSE` file.
