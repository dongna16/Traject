**한국어** | [English](./README.en.md)

# Traject

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/header-dark.svg">
  <img width="100%" alt="Traject" src="./docs/images/header-light.svg">
</picture>

Traject는 비영리 IT 커뮤니티 젝트(JECT)의 전용 서체입니다. 젝트는 IT 인재들의 협업과 성장을 통해 IT 생태계의 선순환을 만들고, 그 가치를 미래로 전해 보내고자 합니다. 'Traject'는 젝트가 앞으로 나아가는 궤적을 그려내겠다는 의미의 이름입니다.

완성형 한글 11,172자와 라틴 문자, 숫자, 기호를 아울러 총 14,693자(14,782글리프)를 수록했으며, `300 (Light)`부터 `800 (ExtraBold)`까지 6가지 정적 굵기와 단일 가변 폰트로 제공합니다.

## 다운로드

[최신 버전 다운로드](https://github.com/dongna16/Traject/releases/latest)

| 경로 | 구성 |
|---|---|
| `fonts/Traject_1.1.ttf` | 단일 가변 폰트(굵기 300~800) |
| `fonts/static/` | 정적 TTF 6굵기(Light, Regular, Medium, SemiBold, Bold, ExtraBold) |
| `web/` | 웹폰트 WOFF2와 CSS(`Lite`, 전체 가변, 다이나믹 서브셋, 정적 6굵기, 제로 CLS 폴백) |

## 미리보기

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/images/preview-dark.svg">
  <img width="100%" alt="Traject 미리보기" src="./docs/images/preview-light.svg">
</picture>

## 배경과 설계

젝트는 브랜드 경험과 프로덕트 전반을 하나의 일관된 시각 언어로 구축하기 위해 전용 서체를 설계했습니다. 본문과 UI에 바로 사용할 수 있는 편안한 가독성과 한영 조판 균형을 바탕으로, 절제된 조형 디테일을 더해 젝트만의 인상을 만들었습니다.

Traject는 검증된 두 오픈소스 서체를 기반으로 SIL Open Font License 1.1에 따라 재설계한 파생 서체입니다. [Asta Sans](https://github.com/42dot/Asta-Sans)의 한글과 [Inter 4.1](https://github.com/rsms/inter)의 라틴 문자를 결합하고, Python 자동화 파이프라인으로 윤곽, 커닝, OpenType 기능을 정밀하게 다듬었습니다.

- **한글**: Asta Sans 6마스터 원본의 단정한 가로꼭지와 둥근 `ㅇ`을 보존하면서, `ㅅ`, `ㅈ`, `ㅊ`, `ㄱ` 계열 다리 획의 흐름과 끝맺음을 또렷하게 정돈했습니다.
- **라틴과 숫자**: 영문 `C`, `c`, `e`, `s`, `S`, `J`, `Q`, `l`, `j`와 숫자 `2`, `3`, `5`, `6`, `9`, 기호 `?`, `$`의 획 끝을 일관된 각도로 통일했으며, 디지털 화면의 본문 호흡에 맞춰 한영 크기 비례와 숫자 커닝을 고르게 조율했습니다.
- **한국어 조판**: 한글 사이의 하이픈, 괄호, 콜론을 한글 시각 중심에 맞추는 문맥 정렬(`calt`), 비례와 여백을 다듬은 낫표(`「 」`, `『 』`)와 화살괄호(`〈 〉`, `《 》`), 수직 정렬을 보정한 8방향 직선 화살표를 지원합니다.

전체 OpenType 기능 목록과 조판 가이드는 [기능 안내](./docs/features.md)에서 확인할 수 있습니다.

## 1.1에서 달라진 점

Traject 1.1은 한글 11,172자의 윤곽은 그대로 보존하면서, 실제 UI와 본문 조판에서 체감되는 굵기 흐름과 주요 기호의 시인성을 집중적으로 개선했습니다.

- **고른 굵기 단계**: 중간 굵기인 500, 600, 700의 간격을 균등하게 재배분했습니다. 300부터 800까지 한 단계씩 굵어질 때마다 한글 세로획 두께가 +50, +24.5, +24.5, +24.5, +24.5단위씩 일정하게 늘어나, 1.0에서 700과 800 사이에 집중되었던 급격한 두께 차이를 해소했습니다. 양 끝과 본문 기준이 되는 300, 400, 800은 1.0과 동일합니다.
- **선명해진 원화 기호(`₩`)**: 가로줄을 두 줄에서 한 줄로 단순화해 작은 UI 텍스트에서도 획이 뭉치지 않습니다. 16px 크기 기준 가장 좁은 내부 여백이 1.39px에서 2.81px로 두 배 이상 넓어졌으며, 글자 폭은 1.0과 동일해 기존 금액 레이아웃이 흔들리지 않습니다.
- **일관된 기호와 영문 마감**: 물음표(`?`) 상단 갈고리 끝을 12°, 달러(`$`) 하단 끝을 23.9°로 다듬고 대문자 `Q`에 12° 직선 꼬리를 적용해 `J`, `S`, 숫자의 끝처리 각도와 조형 문법을 하나로 맞췄습니다.
- **여유로운 문장부호 여백**: 낫표(`「 」`, `『 』`)와 화살괄호(`〈 〉`, `《 》`)의 굵기별 좌우 여백을 재산출해 글자와 기호가 과하게 붙지 않도록 조정했으며, `@`의 좌우 여백을 보강해 `hello@ject.kr` 같은 이메일 표기의 가독성을 높였습니다.

변경 항목별 세부 실측 수치는 [기능 안내](./docs/features.md#11-변경-사항)에 정리되어 있습니다.

## 웹폰트

서비스 환경에 맞춰 선택할 수 있도록 `Lite` 단일 가변 파일, 전체 가변 WOFF2, `unicode-range` 기반 다이나믹 서브셋, 정적 6굵기 WOFF2를 제공하며, 글꼴 로딩 전후의 화면 밀림을 방지하는 제로 CLS 폴백 CSS를 함께 구성했습니다.

대부분의 웹사이트와 프로덕트에는 **`Lite` 구성**을 권장합니다. 상용 한글 2,350자와 라틴 문자, 한국어 핵심 기호를 670KB 단일 파일에 담아 조각 분리 없이 한글 문맥 정렬(`calt`)과 커닝이 온전히 동작하며, `jsDelivr` CDN으로 즉시 불러와 사용할 수 있습니다.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.1.0/web/traject-lite.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.1.0/web/traject-fallback.css">
```

```css
body {
  font-family: 'Traject', 'Traject Fallback', 'Traject Fallback Malgun', -apple-system, BlinkMacSystemFont, sans-serif;
}
```

| 구성 | 파일 경로 | 용량 | 특징 |
|---|---|---|---|
| **`Lite` (권장)** | `web/Traject_1.1-Lite.woff2` | 670KB | 상용 한글 2,350자 + 라틴 + 핵심 기호 단일 가변 파일, `calt` 완전 동작 |
| 전체 가변 | `web/Traject_1.1.woff2` | 2.30MB | 완성형 한글 11,172자 전체 수록, `calt` 완전 동작 |
| 다이나믹 서브셋 | `web/dynamic-subset/` (59조각) | 조각당 12~214KB | 화면에 사용된 글자 조각만 분할 다운로드 |
| 정적 6굵기 | `web/static/` | 굵기당 519~547KB | 가변 폰트 미지원 환경이나 단일 굵기 사용에 적합 |

네 가지 구성의 선택 기준, `package.json` 패키지 연동, Next.js(`next/font/local`) 적용, JDS 전환 및 로컬 설치 방법은 [사용 안내](./docs/usage.md)에서 자세히 다룹니다.

## 서체 정보

#### 디자인과 제작
김동영 (Kim Dongyoung)

#### 한글 원천
[Asta Sans](https://github.com/42dot/Asta-Sans), Copyright 2024 The Asta Sans Project Authors

#### 라틴 원천
[Inter](https://github.com/rsms/inter) (v4.1), Copyright (c) 2016 The Inter Project Authors

#### 지원 범위
완성형 한글 11,172자, 라틴 문자, 숫자, 한국어 문장부호, 주요 기호(총 14,693자, 14,782글리프)

## 라이선스

Traject는 [SIL Open Font License 1.1](./LICENSE)에 따라 배포됩니다. 개인과 기업 모두 상업적 목적을 포함해 자유롭게 사용, 수정, 재배포할 수 있습니다. 다만 폰트 파일 자체를 단독으로 유료 판매하거나 다른 라이선스로 변경할 수 없으며, 수정하거나 재배포할 때는 원저작권 고지와 `LICENSE` 파일을 반드시 유지해야 합니다.
