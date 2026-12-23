**한국어** | [English](./README.en.md)

# Traject

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/header-dark.svg">
  <img width="100%" alt="Traject" src="./docs/images/header-light.svg">
</picture>

[![npm](https://img.shields.io/npm/v/traject-font)](https://www.npmjs.com/package/traject-font)

Traject는 비영리 IT 커뮤니티 젝트(JECT)의 공식 서체입니다.

완성형 한글 11,172자, 라틴 문자, 숫자, 기호를 아울러 총 13,971자(14,808글리프)를 수록했으며, `300 (Light)`부터 `800 (ExtraBold)`까지 6가지 정적 굵기와 단일 가변 폰트로 제공합니다.

이 저장소는 Traject와 고정폭 서체 Traject Mono를 함께 관리합니다.

| 서체 | 버전 | 용도 | 다운로드 |
|---|---|---|---|
| Traject | `v1.8.0` | 본문, UI, 브랜드 그래픽(한글과 라틴 가변 산세리프, 굵기 300~800) | [최신 버전](https://github.com/dongna16/Traject/releases/latest), [jsDelivr CDN](https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-lite.css), [npm](https://www.npmjs.com/package/traject-font) |
| Traject Mono | `mono-v1.0.0` | 코드 편집기와 터미널(한글 1자가 영문 2자 폭인 고정폭, Regular, Medium, Bold) | [정식 릴리스](https://github.com/dongna16/Traject/releases/tag/mono-v1.0.0), 저장소 [`mono/fonts/`](./mono/fonts/) |

이 문서는 Traject를 안내합니다. Traject Mono의 구성, 설치, 편집기 설정, 라이선스는 [`mono/README.md`](./mono/README.md)에서 확인할 수 있습니다.

## 다운로드

[최신 버전 다운로드](https://github.com/dongna16/Traject/releases/latest)

| 경로 | 구성 |
|---|---|
| `fonts/TrajectVariable.ttf` | 단일 가변 폰트(굵기 300~800, 11.6MB, 데스크톱 서체 목록 이름 `Traject Variable`) |
| `fonts/static/Traject-*.ttf` | 정적 TTF 6굵기(`Light`, `Regular`, `Medium`, `SemiBold`, `Bold`, `ExtraBold`) |
| `web/` | 웹폰트 WOFF2와 CSS(`Lite`, 전체 가변, 다이나믹 서브셋, 정적 6굵기, CLS 저감 폴백) |

## 미리보기

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/preview-dark.svg">
  <img width="100%" alt="Traject 미리보기" src="./docs/images/preview-light.svg">
</picture>

## 배경과 설계

젝트는 브랜드 경험과 프로덕트 전반을 하나의 일관된 시각 언어로 구축하기 위해 공식 서체를 설계했습니다. 본문과 UI에 바로 사용할 수 있는 편안한 가독성과 한영 조판 균형을 바탕으로, 절제된 조형 디테일을 담아 젝트만의 인상을 완성했습니다.

Traject는 검증된 두 오픈소스 서체를 기반으로 SIL Open Font License 1.1에 따라 재설계한 파생 서체입니다. [Asta Sans](https://github.com/42dot/Asta-Sans)의 한글과 [Inter 4.1](https://github.com/rsms/inter)의 라틴 문자를 결합하고, Python 자동화 파이프라인으로 윤곽, 커닝, OpenType 기능을 정밀하게 다듬었습니다.

- **한글**: Asta Sans 6마스터 원본의 단정한 가로꼭지와 둥근 `ㅇ`을 보존하면서, `ㅅ`, `ㅈ`, `ㅊ`, `ㄱ`, `ㅋ` 계열 획의 흐름과 음절 속 자소 비례를 또렷하게 정돈했습니다.
- **라틴과 숫자**: 영문 `C`, `c`, `e`, `s`, `S`, `J`, `Q`, `l`, `j`, 숫자 `2`, `3`, `5`, `6`, `9`, 기호 `?`, `$`의 획 끝을 일관된 각도로 통일했으며, 디지털 화면의 본문 호흡에 맞춰 한영 크기 비례, 숫자 커닝, 고정폭 숫자(`tnum`)의 부호 폭을 고르게 조율했습니다.
- **한국어와 기호 조판**: 한글 문맥의 하이픈, 괄호, 콜론, 빗금(`/`), 별표(`*`), 위아래 화살표(`↕`), 무한대(`∞`), 목록 표기(`- [ ] 한글` 등)를 한글 시각 중심에 맞추는 문맥 정렬(`calt`)과 `@` 뒤 한글 멘션 간격 보정을 지원합니다. 비례와 여백을 다듬은 낫표(`「 」`, `『 』`)와 화살괄호(`〈 〉`, `《 》`), 세로 중심을 정렬한 전각 부호, 크기와 비례를 통일한 원문자(`①`~`⑳`, `⓪`, `Ⓐ`~`Ⓩ`, `ⓐ`~`ⓩ`)와 기하 도형, 수직 정렬을 보정한 직선과 이중 화살표, 줄 사이에서 맞닿지 않는 세로 막대(`|`), 작은 크기에서도 또렷한 키보드와 UI 기호(`⌘`, `⎋`, `⌫`, `⏎`, `▸`, `☑`, `⌖` 등)를 함께 수록했습니다.

전체 OpenType 기능 목록과 조판 가이드는 [기능 안내](./docs/features.md)에서 확인할 수 있습니다.

## 웹폰트

서비스 환경에 맞춰 선택할 수 있도록 `Lite` 단일 가변 파일, 전체 가변 WOFF2, `unicode-range` 기반 다이나믹 서브셋, 정적 6굵기 WOFF2를 제공하며, 글꼴 로딩 전후의 화면 밀림을 줄이는 폴백 CSS를 함께 구성했습니다.

대부분의 웹사이트와 프로덕트에는 **`Lite` 구성**을 권장합니다. 상용 한글 2,350자, 호환 자모 53자, 라틴 문자 473자, 한국어 핵심 기호, 키보드 기호, UI 기호 464자(단축키 `⌘`, `⌥`, `⇧`, `⌃`, `⎋`, `⌫`, `⏎` 포함)까지 총 3,340자를 704KB 단일 파일에 담아 조각 분리 없이 한글 문맥 정렬(`calt`)과 커닝이 온전히 동작하며, `jsDelivr` CDN으로 즉시 불러와 사용할 수 있습니다.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-lite.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-fallback.css">
```

npm 패키지 [`traject-font`](https://www.npmjs.com/package/traject-font)로도 설치할 수 있습니다. CDN과 npm 중 하나만 사용합니다.

```sh
pnpm add traject-font
```

```js
import 'traject-font/lite.css';
import 'traject-font/fallback.css';
```

어느 방법이든 글꼴은 다음과 같이 지정합니다.

```css
body {
  font-family: 'Traject', 'Traject Fallback', 'Traject Fallback Malgun', -apple-system, BlinkMacSystemFont, sans-serif;
  font-synthesis-style: none;
}
```

| 구성 | 파일 경로 | 용량 | 특징 |
|---|---|---|---|
| **`Lite` (권장)** | `web/TrajectVariable-Lite.woff2` | 704KB | 상용 한글 2,350자, 호환 자모, 라틴, 핵심 기호(총 3,340자) 단일 가변 파일, `calt` 완전 동작 |
| 전체 가변 | `web/TrajectVariable.woff2` | 2.34MB | 완성형 한글 11,172자 포함 전체 13,971자 수록, `calt` 완전 동작 |
| 다이나믹 서브셋 | `web/dynamic-subset/TrajectVariable.subset.*.woff2` (59조각) | 조각당 12~215KB | 화면에 사용된 글자 조각만 분할 다운로드(총 13,971자, 합계 3.92MB) |
| 정적 6굵기 | `web/static/Traject-*.woff2` | 굵기당 522~558KB | 가변 폰트 미지원 환경이나 단일 굵기 사용에 적합 |

네 가지 구성의 선택 기준, `package.json` 패키지 연동, Next.js(`next/font/local`) 적용, JDS 전환, 로컬 설치 방법은 [사용 안내](./docs/usage.md)에서 자세히 다룹니다.

## 서체 정보

#### 디자인과 제작
김동영 (Kim Dongyoung)

#### 한글 원천
[Asta Sans](https://github.com/42dot/Asta-Sans), Copyright 2024 The Asta Sans Project Authors

#### 라틴 원천
[Inter](https://github.com/rsms/inter) (v4.1), Copyright (c) 2016 The Inter Project Authors

#### 지원 범위
완성형 한글 11,172자, 라틴 문자, 숫자, 한국어 문장부호, 주요 기호(총 13,971자, 14,808글리프)

## 라이선스

Traject는 [SIL Open Font License 1.1](./LICENSE)에 따라 배포됩니다. 개인과 기업 모두 상업적 목적을 포함해 자유롭게 사용, 수정, 재배포할 수 있습니다. 다만 폰트 파일 자체를 단독으로 유료 판매하거나 다른 라이선스로 변경할 수 없으며, 수정하거나 재배포할 때는 원저작권 고지와 `LICENSE` 파일을 반드시 유지해야 합니다.

Traject Mono는 원천 서체가 달라 별도의 [`mono/LICENSE`](./mono/LICENSE)를 따릅니다.
