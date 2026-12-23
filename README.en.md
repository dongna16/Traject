[한국어](./README.md) | **English**

# Traject

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/header-dark.svg">
  <img width="100%" alt="Traject" src="./docs/images/header-light.svg">
</picture>

[![npm](https://img.shields.io/npm/v/traject-font)](https://www.npmjs.com/package/traject-font)

Traject is the official typeface of JECT, a non-profit IT community.

The family encompasses all 11,172 modern Hangul syllables alongside Latin letters, figures, and symbols (13,971 characters and 14,808 glyphs in total), distributed as both a single variable font and six static weights ranging from `300 (Light)` to `800 (ExtraBold)`.

This repository hosts Traject and its monospaced companion, Traject Mono.

| Typeface | Version | Use | Download |
|---|---|---|---|
| Traject | `v1.8.0` | Body text, UI, and brand graphics (variable Hangul and Latin sans-serif, weights 300–800) | [Latest release](https://github.com/dongna16/Traject/releases/latest), [jsDelivr CDN](https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-lite.css), [npm](https://www.npmjs.com/package/traject-font) |
| Traject Mono | `mono-v1.0.0` | Code editors and terminals (monospaced, one Hangul syllable spans two Latin cells, Regular, Medium, and Bold) | [Release](https://github.com/dongna16/Traject/releases/tag/mono-v1.0.0), repository [`mono/fonts/`](./mono/fonts/) |

This document covers Traject. See [`mono/README.md`](./mono/README.md) (in Korean) for Traject Mono's files, installation, editor settings, and license.

## Download

[Download the latest release](https://github.com/dongna16/Traject/releases/latest)

| Path | Contents |
|---|---|
| `fonts/TrajectVariable.ttf` | Single variable font (weights 300–800, 11.6MB, listed as `Traject Variable` in desktop font menus) |
| `fonts/static/Traject-*.ttf` | Six static TTFs (`Light`, `Regular`, `Medium`, `SemiBold`, `Bold`, `ExtraBold`) |
| `web/` | WOFF2 web fonts and CSS (`Lite`, full variable, dynamic subset, six static weights, CLS-reducing fallback) |

## Preview

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/preview-dark.svg">
  <img width="100%" alt="Traject preview" src="./docs/images/preview-light.svg">
</picture>

## Background and design

JECT created Traject to unite its brand identity and digital products under one cohesive typographic voice. Built on effortless legibility for body text and UI alongside balanced Hangul and Latin rhythm, Traject introduces restrained structural details that give JECT an unmistakable character.

Traject is an open-source derivative redesigned under the SIL Open Font License 1.1 from two proven foundations: [Asta Sans](https://github.com/42dot/Asta-Sans) for Hangul and [Inter 4.1](https://github.com/rsms/inter) for Latin. Outlines, kerning, and OpenType layout features are systematically refined through an automated Python build pipeline.

- **Hangul**: Preserves the crisp horizontal top ticks and circular `ㅇ` counters of the six original Asta Sans masters, while refining stroke flow, terminals, and syllable proportions across the `ㅅ`, `ㅈ`, `ㅊ`, `ㄱ`, and `ㅋ` consonant series.
- **Latin and figures**: Unifies terminal angles across `C`, `c`, `e`, `s`, `S`, `J`, `Q`, `l`, `j`, figures `2`, `3`, `5`, `6`, `9`, and symbols `?`, `$`, while calibrating Hangul and Latin optical scale, figure kerning, and sign-matched tabular figures (`tnum`) for digital reading.
- **Korean and symbol typesetting**: Features contextual alternates (`calt`) that align hyphens, parentheses, colons, slashes (`/`), asterisks (`*`), up-down arrows (`↕`), infinity signs (`∞`), and list markers (such as `- [ ] 한글`) to the optical center of Hangul, alongside mention kerning after `@` before Hangul. Also includes proportioned corner brackets (`「 」`, `『 』`) and angle brackets (`〈 〉`, `《 》`), vertically centered fullwidth punctuation, scale-unified circled characters (`①`–`⑳`, `⓪`, `Ⓐ`–`Ⓩ`, `ⓐ`–`ⓩ`) and geometric shapes, optically centered straight and double arrows, a shortened vertical bar (`|`) that stays clear across adjacent lines, and keyboard and UI symbols that stay crisp at small sizes (`⌘`, `⎋`, `⌫`, `⏎`, `▸`, `☑`, `⌖`, and more).

For the complete OpenType feature reference and typesetting guidelines, see [Features](./docs/features.md) (in Korean).

## Web fonts

Traject provides four web font bundles (a single-file `Lite` variable font, a full variable WOFF2, a `unicode-range` dynamic subset, and six static WOFF2 weights), accompanied by a metric-matched fallback stylesheet that minimizes Cumulative Layout Shift (CLS).

**`Lite` is recommended** for most websites and web applications. Packing the 2,350 common Hangul syllables, 53 compatibility jamo, 473 Latin characters, and 464 essential Korean, keyboard, and UI symbols (including shortcut keys `⌘`, `⌥`, `⇧`, `⌃`, `⎋`, `⌫`, `⏎`), 3,340 characters in total, into a single 704KB file ensures Hangul contextual alignment (`calt`) and kerning work seamlessly without chunk boundaries. Load it directly via the `jsDelivr` CDN:

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-lite.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-fallback.css">
```

Traject is also available on npm as [`traject-font`](https://www.npmjs.com/package/traject-font). Use either the CDN or the npm package, not both.

```sh
pnpm add traject-font
```

```js
import 'traject-font/lite.css';
import 'traject-font/fallback.css';
```

Either way, apply the font as follows.

```css
body {
  font-family: 'Traject', 'Traject Fallback', 'Traject Fallback Malgun', -apple-system, BlinkMacSystemFont, sans-serif;
  font-synthesis-style: none;
}
```

| Bundle | Path | Size | Highlights |
|---|---|---|---|
| **`Lite` (recommended)** | `web/TrajectVariable-Lite.woff2` | 704KB | 2,350 common Hangul syllables, jamo, Latin, and core symbols (3,340 chars) in one variable file, full `calt` support |
| Full variable | `web/TrajectVariable.woff2` | 2.34MB | All 13,971 characters including complete 11,172 Hangul syllables, full `calt` support |
| Dynamic subset | `web/dynamic-subset/TrajectVariable.subset.*.woff2` (59 chunks) | 12–215KB per chunk | On-demand loading of only the character chunks used on the page (13,971 chars, 3.92MB total) |
| Six static weights | `web/static/Traject-*.woff2` | 522–558KB per weight | Ideal for single-weight pages or environments without variable font support |

Bundle selection criteria, `package.json` integration, Next.js (`next/font/local`) setup, JDS migration, and desktop installation are covered in [Usage](./docs/usage.md) (in Korean).

## Font information

#### Design and production
Kim Dongyoung

#### Hangul source
[Asta Sans](https://github.com/42dot/Asta-Sans), Copyright 2024 The Asta Sans Project Authors

#### Latin source
[Inter](https://github.com/rsms/inter) (v4.1), Copyright (c) 2016 The Inter Project Authors

#### Character support
Hangul (all 11,172 modern syllables), Latin, figures, Korean punctuation, essential symbols (13,971 characters, 14,808 glyphs)

## License

Traject is distributed under the [SIL Open Font License 1.1](./LICENSE). Individuals and organizations are free to use, modify, and redistribute the fonts, including for commercial projects. The font files themselves may not be sold standalone or relicensed, and any modified or redistributed versions must retain the upstream copyright notices alongside the `LICENSE` file.

Traject Mono is distributed under its own [`mono/LICENSE`](./mono/LICENSE) because its upstream sources differ.
