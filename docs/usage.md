# 사용 안내

Traject 1.8을 데스크톱 운영체제, 디자인 도구, 웹 프로덕트에 적용하는 방법을 안내합니다. 모든 웹 스타일시트는 `font-family: 'Traject'`(가변 구성은 `'Traject Variable'`도 함께 선언), `font-style: normal`, `font-display: swap`으로 선언되어 있으며, 글꼴 포맷은 현대 브라우저 표준인 `format('woff2')` 단일 형식만 사용합니다. 이탤릭 별도 파일은 제공하지 않으므로 브라우저가 글자를 임의로 기울여 합성하지 않도록 CSS에서 `font-synthesis-style: none` 설정을 권장합니다.

## 1. 컴퓨터에 설치

| 환경 | 설치 방법 |
|---|---|
| macOS | `fonts/TrajectVariable.ttf` 가변 폰트(11,638,248바이트, 약 11.6MB) 하나 또는 `fonts/static/`의 정적 TTF 6개(`Traject-Light.ttf`~`Traject-ExtraBold.ttf`, 2,970,104~2,997,512바이트)를 더블 클릭한 뒤 서체 관리자(Font Book)에서 설치를 누릅니다. |
| Windows | TTF 파일을 마우스 오른쪽 버튼으로 누르고 '모든 사용자용으로 설치'를 선택합니다. 정적 6굵기 TTF는 OpenType 사양에 맞춰 `OS/2.fsSelection` 스타일 플래그(Bold 외 5종 `0x00C0`, Bold `0x00A0`)가 정규화되어 있습니다. |
| Figma 데스크톱 앱 | 운영체제에 서체를 설치한 뒤 Figma를 다시 실행하면 서체 목록에 정적 TTF는 `Traject`, 가변 TTF는 `Traject Variable`로 표시됩니다. 가변 TTF를 설치하면 굵기 슬라이더로 300~800 구간을 자유롭게 조절할 수 있으며, 타입 세부 설정 패널에서 문체 세트(`ss02`~`ss08`)와 문자 변형(`cv01`, `cv06`, `cv07`, `cv08`, `cv10`, `cv12`, `cv14`) 14개 기능의 정식 라벨을 확인할 수 있습니다. |
| Figma 브라우저 | Figma 글꼴 설치 도우미(Font installer)를 설치한 뒤 운영체제에 설치된 로컬 서체를 불러와 사용합니다. |

1.5부터 가변 TTF는 데스크톱 서체 목록에 `Traject Variable`로, 정적 TTF는 `Traject`로 표시되어 두 방식을 한 시스템에 함께 설치해도 이름이 겹치지 않습니다. 웹 스타일시트의 `font-family: 'Traject'`는 `@font-face`에서 정하므로 그대로 사용합니다. 이전 버전을 설치한 적이 있다면(특히 가변과 정적 이름이 분리되기 전인 1.4 이하) 기존 파일을 먼저 삭제한 뒤 새 파일을 설치합니다.

1.5부터 Windows 데스크톱 앱에서 베트남어 이중 부호(`Ấ`, `Ầ` 등)와 일부 확장 라틴 글자의 윗부분이 잘리지 않도록 `OS/2` 테이블의 `usWinAscent`와 `usWinDescent`를 모든 글리프 범위(2214 / 666, UPM 2048)로 넓혔습니다. 웹과 macOS가 줄 높이 계산에 사용하는 typo 지표(1950 / -494 / 0)는 그대로이므로 웹페이지의 줄 높이는 1.4와 동일합니다. 다만 win 지표로 줄 간격을 계산하는 일부 Windows 데스크톱 앱에서는 기본 줄 간격이 이전보다 넓게 표시될 수 있습니다. 웹에서 `overflow: hidden`과 `line-height: normal`을 함께 지정한 상자(버튼, 입력창 등)는 베트남어 대문자 이중 부호의 윗부분을 가릴 수 있으므로, 이런 문자가 들어갈 수 있는 곳에는 `line-height`를 1.3 이상으로 지정하거나 위아래 여백을 둡니다.

## 2. 웹폰트 구성 선택

네 가지 웹폰트 구성 중 프로젝트 성격에 맞는 하나만 연결합니다. 가변 구성 CSS 3종(`traject.css`, `traject-lite.css`, `traject-dynamic-subset.css`)은 `font-family: 'Traject'`와 `'Traject Variable'`을 모두 지원합니다. 두 이름은 같은 글꼴 파일을 사용하므로 어느 쪽을 지정해도 결과와 내려받는 양이 같습니다. 정적 글꼴 CSS(`traject-static.css`)는 `'Traject'`만 지원합니다. 모든 구성이 동일한 `'Traject'` 패밀리명을 선언하므로 둘 이상을 함께 불러오면 브라우저가 어느 파일을 우선 적용할지 보장할 수 없습니다(아래 용량 단위는 1KB = 1,000바이트, 1MB = 1,000,000바이트 기준).

| 구성 | CSS 경로 | 글꼴 파일과 실측 크기 | 권장 환경 |
|---|---|---|---|
| **`Lite` (권장)** | `web/traject-lite.css` | `web/TrajectVariable-Lite.woff2` 703,544바이트(704KB), 가변 300~800, 3,340자 | 일반적인 웹사이트와 프로덕트 전반. 상용 한글 2,350자(KS X 1001), 한글 호환 자모 53자, 라틴 473자, 한국어 핵심 기호, 키보드 기호(`⌘`, `⌥`, `⇧`, `⌃`, `⎋`, `⌫`, `⏎` 등), UI 기호 464자를 단일 파일에 담아 대표 한글 문맥 `calt` 10종(하이픈, 괄호, 콜론, 빗금 `/`, 겹화살괄호 `« »`, 위아래 화살표 `↕`, 무한대 `∞` 등)과 멘션 커닝이 끊김 없이 동작합니다. |
| 전체 가변 | `web/traject.css` | `web/TrajectVariable.woff2` 2,338,220바이트(2.34MB), 가변 300~800, 13,971자(14,808글리프) | 사용자 입력 게시글처럼 빈도가 낮은 한글(예: `똠`, `햏`)이 포함될 수 있으면서 모든 문자 조합에서 `calt`와 커닝이 필요한 서비스. |
| 다이나믹 서브셋 | `web/traject-dynamic-subset.css`(108,940바이트, 108.9KB) | 59조각(`web/dynamic-subset/TrajectVariable.subset.00.woff2`~`58.woff2`), 합계 3,920,536바이트(3.92MB), 13,971자. 화면에 실제로 사용된 문자가 속한 조각만 분할 다운로드합니다. | 문자 노출 범위가 넓은 콘텐츠 중심 사이트에서 `calt`보다 초기 네트워크 전송량 최소화가 우선인 경우. |
| 정적 6굵기 | `web/traject-static.css` | `web/static/Traject-{Light, Regular, Medium, SemiBold, Bold, ExtraBold}.woff2`, 522,388~557,820바이트(굵기당 522~558KB) | 가변 폰트를 지원하지 않는 레거시 환경이거나 한두 가지 고정 굵기만 제한적으로 사용하는 화면. |

### 다이나믹 서브셋 조각 구성

| 파일 번호 | 조각 | 문자 수 | 크기 |
|---|---|---|---|
| `00` | `latin` | 285자 | 121,040바이트(121KB) |
| `01` | `korean-symbols` (원화 기호, 낫표, 화살괄호, 전각 문장부호, 화살표, 원문자, 작은 삼각형과 확인란 등 한국어 핵심 기호) | 115자 | 27,152바이트(27KB) |
| `02` | `hangul-jamo` (한글 호환 자모) | 53자 | 12,404바이트(12KB) |
| `03` | `latin-ext-greek-cyrillic` | 1,488자 | 214,772바이트(215KB) |
| `04` | `symbols-rare` | 858자 | 194,848바이트(195KB) |
| `05`~`28` | `hangul-ks-01`~`24` (상용 한글 2,350자, 사용 빈도 순 100자 단위) | 조각당 100자(마지막 조각 50자) | 조각당 23,716~44,964바이트(24~45KB), 합계 853,404바이트(853KB) |
| `29`~`58` | `hangul-ext-01`~`30` (나머지 완성형 한글 8,822자, 300자 단위) | 조각당 300자(마지막 조각 122자) | 조각당 54,652~101,732바이트(55~102KB), 합계 2,496,916바이트(2.50MB) |

- 웹 환경에서 사용하지 않는 사용자 정의 영역(PUA) 문자 745자는 서브셋 조각에서 제외했으며, 나머지 13,971자는 중복 없이 정확히 한 조각에만 배치했습니다.
- 모든 조각에는 가변 굵기 축(300~800)과 해당 조각의 문자가 참조하는 OpenType 레이아웃 기능 및 기능 라벨이 포함되어 있습니다. 다만 커닝과 문맥 정렬(`calt`)은 단일 글꼴 조각 내부에서만 작동하므로, 한글과 괄호, 하이픈, 콜론, 빗금(`/`), 별표(`*`), 위아래 화살표(`↕`), 무한대(`∞`)처럼 서로 다른 조각에 나뉘어 담긴 문자 사이에서는 문맥 정렬이 적용되지 않습니다. 한글 문맥 정렬이 중요한 일반 웹사이트와 프로덕트 화면에는 `Lite`(`web/TrajectVariable-Lite.woff2`)를, 희귀 한글까지 모든 문자에서 문맥 정렬이 필요한 화면에는 전체 가변 WOFF2(`web/TrajectVariable.woff2`)를 권장합니다.

### 자체 호스팅 연결 예시

```html
<!-- 패키지의 web/ 폴더를 정적 에셋 경로에 그대로 복사한 경우 -->
<link rel="preload" href="/fonts/traject/web/TrajectVariable-Lite.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/fonts/traject/web/traject-lite.css">
<link rel="stylesheet" href="/fonts/traject/web/traject-fallback.css">
```

스타일시트 내부의 글꼴 경로는 각 CSS 파일 위치를 기준으로 한 상대 경로(`./TrajectVariable-Lite.woff2`)로 작성되어 있으므로 `web/` 디렉터리 구조를 그대로 유지해 배포합니다.

## 3. CLS 저감 폴백 CSS

`web/traject-fallback.css`는 웹폰트를 내려받기 전에 먼저 렌더링되는 운영체제 기본 한글 서체의 크기와 세로 지표를 보정해 Traject와 동일한 줄 높이와 글줄 길이를 맞추는 스타일시트입니다. 글꼴 교체가 일어나는 순간 텍스트 블록이 밀리는 현상(Cumulative Layout Shift, CLS)을 최소화합니다.

```css
body {
  font-family: 'Traject', 'Traject Fallback', 'Traject Fallback Malgun', sans-serif;
  font-synthesis-style: none;
}
```

| 폴백 패밀리명 | 보정 대상 시스템 서체 | `size-adjust` | `ascent-override` | `descent-override` | `line-gap-override` |
|---|---|---|---|---|---|
| `'Traject Fallback'` | macOS와 iOS의 Apple SD Gothic Neo | 101.32% | 93.98% | 23.81% | 0% |
| `'Traject Fallback Malgun'` | Windows의 맑은 고딕(굵기 599 이하) | 88.76% | 107.28% | 27.18% | 0% |
| `'Traject Fallback Malgun'` | Windows의 맑은 고딕 Bold(굵기 600 이상) | 87.89% | 108.33% | 27.44% | 0% |

- **산출 기준**: Traject 1.8의 세로 지표(UPM 2048, typo 어센더 1950, 디센더 -494, 줄 간격 0)와 한영 혼용 표본 문장 224자의 HarfBuzz 전진폭 합계(커닝 활성화, 굵기 400 기준)를 바탕으로 계산했습니다.
  - `size-adjust` = Traject 표본 전진폭 합 / 폴백 서체 표본 전진폭 합
  - `ascent-override` = 1950 / 2048 / `size-adjust`
  - `descent-override` = 494 / 2048 / `size-adjust`
- Apple SD Gothic Neo는 macOS 시스템 서체에서 직접 실측해 산출했습니다. 보정 후 줄 상자 높이는 Traject와 동일한 1.1934em이며, 한글 단일 음절 폭 오차는 약 0.72%입니다.
- 맑은 고딕은 Windows Server 2022와 2025의 Chrome과 Edge에서 실측했습니다(한영 혼용 표본 10문장, 브라우저 글자 폭 측정). 맑은 고딕은 Traject보다 글자 폭이 약 12.7% 넓어 `size-adjust`로 줄이고, 굵기 600 이상에는 맑은 고딕 Bold 기준 값을 별도 `@font-face`로 적용합니다. 실측 조건(카드 10개, 웹폰트 1.5초 지연)에서 글꼴 교체 전후 CLS는 1.4의 잠정값 100% 대비 0.0066에서 0.0007로 줄었으며, 네 가지 환경에서 동일한 값이 나왔습니다.
- `local()`로 지정된 시스템 서체가 설치되어 있지 않은 운영체제에서는 브라우저가 해당 `@font-face`를 자동으로 건너뛰고 다음 폴백 서체로 넘어갑니다.

## 4. jsDelivr CDN

별도의 파일 호스팅 없이 GitHub 릴리스 태그 `v1.8.0` 기준의 웹폰트 스타일시트를 CDN으로 즉시 연결할 수 있습니다. 태그 버전을 명시해 고정하면 추후 새 버전이 배포되더라도 운영 중인 화면에 예기치 않은 변화가 생기지 않습니다. `v1.4.0`부터 글꼴 파일 이름에 버전 번호를 넣지 않으므로(`TrajectVariable.ttf`, `TrajectVariable.woff2`, `TrajectVariable-Lite.woff2`, `TrajectVariable.subset.*.woff2`, `Traject-{굵기}.ttf`, `Traject-{굵기}.woff2`), 이후 마이너나 패치 버전으로 업데이트할 때는 CDN 주소의 태그만 변경하면 되며 자체 호스팅 경로와 `preload` 주소는 수정 없이 그대로 유지됩니다.

```html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-lite.css">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-fallback.css">
```

다른 웹폰트 구성을 사용할 때는 스타일시트 URL만 교체합니다.

| 구성 | CDN 스타일시트 URL |
|---|---|
| 전체 가변 | `https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject.css` |
| 다이나믹 서브셋 | `https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-dynamic-subset.css` |
| 정적 6굵기 | `https://cdn.jsdelivr.net/gh/dongna16/Traject@v1.8.0/web/traject-static.css` |

## 5. package.json 연동

저장소 루트가 곧 npm 호환 패키지 루트이며, 패키지 이름은 `traject-font`, 버전은 `1.8.0`입니다. GitHub 저장소와 릴리스 태그를 지정해 의존성으로 설치할 수 있습니다.

```sh
npm install github:dongna16/Traject#v1.8.0
```

설치 후 `package.json`의 `exports` 경로 매핑을 통해 원하는 CSS와 글꼴 바이너리를 바로 불러옵니다.

| import 경로 | 매핑되는 실제 파일 |
|---|---|
| `traject-font` | `web/traject-lite.css` |
| `traject-font/lite.css` | `web/traject-lite.css` |
| `traject-font/variable.css` | `web/traject.css` |
| `traject-font/static.css` | `web/traject-static.css` |
| `traject-font/dynamic-subset.css` | `web/traject-dynamic-subset.css` |
| `traject-font/fallback.css` | `web/traject-fallback.css` |
| `traject-font/web/*.woff2`, `traject-font/web/static/*.woff2`, `traject-font/web/dynamic-subset/*.woff2` | 각 구성별 WOFF2 파일 |
| `traject-font/fonts/TrajectVariable.ttf`, `traject-font/fonts/static/*.ttf` | 데스크톱용 TTF 파일 |

```ts
// 애플리케이션 진입점(Vite, webpack 등 CSS import를 지원하는 번들러 환경)
import 'traject-font';            // 기본값: Lite 구성
import 'traject-font/fallback.css';
```

## 6. Next.js (`next/font/local`)

Next.js의 `next/font/local`을 사용하면 빌드 시점에 글꼴 에셋을 자체 호스팅 경로로 번들링하고 `preload` 태그를 자동으로 주입합니다. `web/TrajectVariable-Lite.woff2` 파일을 애플리케이션 소스 폴더 내부로 복사해 연결하는 구성을 권장합니다.

```tsx
// app/fonts.ts
import localFont from 'next/font/local';

export const traject = localFont({
  src: './fonts/TrajectVariable-Lite.woff2', // web/TrajectVariable-Lite.woff2를 app/fonts/로 복사
  weight: '300 800',
  style: 'normal',
  display: 'swap',
  variable: '--font-traject',
  adjustFontFallback: false, // 한글 폴백 보정은 traject-fallback.css를 직접 사용
  fallback: ['Traject Fallback', 'Traject Fallback Malgun', 'sans-serif'],
});
```

```tsx
// app/layout.tsx
import 'traject-font/fallback.css';
import { traject } from './fonts';

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko" className={traject.variable}>
      <body>{children}</body>
    </html>
  );
}
```

```css
/* app/globals.css */
body {
  font-family: var(--font-traject);
  font-synthesis-style: none;
}
```

- `next/font/local`은 고유 해시가 포함된 내부 패밀리명을 생성하므로, CSS에서 `'Traject'`라는 문자열을 직접 적지 않고 `var(--font-traject)` CSS 변수 또는 `traject.className`을 통해 적용합니다.
- Next.js의 `adjustFontFallback` 기본값은 영문 서체(Arial, Times New Roman) 지표를 기준으로 동작하므로 한글 서체에는 적합하지 않습니다. 해당 옵션을 `false`로 끄고 한글 실측 기반의 `traject-fallback.css`를 함께 불러옵니다.

## 7. JDS와 젝트 프로덕트 전환

`JECT-Study/JECT-Design-System`(JDS) 기반 웹 프로덕트의 기본 서체를 Traject 1.8로 마이그레이션할 때의 적용 절차입니다.

### 7.1 글꼴 연결

JDS 스타일시트는 타이포그래피 토큰에 글꼴 패밀리명만 선언하고 실제 `@font-face` 에셋은 내장하지 않으므로, 각 프로덕트 애플리케이션에서 글꼴 스타일시트를 연결합니다(`@jects/jds` 0.8.0 기준).

1. 애플리케이션 진입점에서 기존 글꼴 스타일시트를 제거하고 `traject-font`(또는 `traject-lite.css`)와 `traject-font/fallback.css`를 한 번 불러옵니다.
2. 제목, 레이블, 본문 타이포그래피 토큰의 글꼴 스택을 `'Traject', 'Traject Fallback', 'Traject Fallback Malgun', sans-serif`로 교체합니다. JDS 패키지 자체의 글꼴 토큰이 업데이트되기 전까지는 프로덕트의 전역 CSS에서 해당 변수를 동일한 글꼴 목록으로 재정의해 적용할 수 있습니다.
3. 코드 블록과 인라인 코드에 지정된 고정폭(monospace) 글꼴 토큰은 변경하지 않고 그대로 유지합니다.
4. Traject 1.8의 세로 지표는 기존 JDS 기본 서체와 동일한 typo 1950 / -494 / 0(UPM 2048) 규격이므로, 기존 `line-height` 토큰을 수정 없이 그대로 사용해도 컴포넌트 높이와 줄 간격이 동일하게 유지됩니다.

### 7.2 굵기 대응표

기존과 동일한 숫자의 굵기 값을 그대로 지정하면 Traject의 획이 기존 대비 반 단계가량 가볍게 보입니다. 기존 화면의 시각적 농도와 세로획 두께를 맞추어야 할 때는 아래 실측 대응표의 가변 굵기 값을 참조합니다. 아래 수치는 500, 600, 700 중간 단계 재배분이 반영된 Traject 1.8 굵기 축 기준이며, 400~600은 세로획 두께가 정확히 일치하는 값이고 700은 축 상한에서의 근삿값입니다.

| 기존 Pretendard 굵기 | Pretendard 한글 세로획(단위, UPM 2048 기준) | 대응하는 Traject 1.8 굵기(한글 / 라틴) |
|---|---|---|
| 400 | 158.0 | 396 / 397 (동일 두께) |
| 500 | 191.6 | 528 / 530 (동일 두께) |
| 600 | 225.2 | 677 / 681 (동일 두께) |
| 700 | 258.8 | 800 / 800 (상한 근삿값) |
| 800 | 292.3 | 대응 굵기 없음(Traject 최대 800) |

- 기존 UI와 시각적 무게감을 맞추는 것이 우선인 화면에는 표의 보정 굵기 값을 사용하고, 표준 CSS 굵기 단계(400, 500, 600, 700)와의 정합성이 중요한 화면에는 기존 숫자를 그대로 매핑합니다.
- 기존 400, 500, 600은 각각 Traject 1.8의 `396 / 397`, `528 / 530`, `677 / 681`에서 한글과 라틴 세로획 두께가 정확히 일치합니다. 반면 기존 700(한글 258.8, 라틴 297.7)은 Traject 800 상한(한글 258.0, 라틴 296.0)을 소폭 초과하므로 `800 / 800`은 축 상한에 맞춘 가장 가까운 근삿값이며, 기존 800(한글 292.3, 라틴 338.3)은 최대 굵기인 800을 넘어 대응하는 두께가 없습니다.
- Traject 800(ExtraBold)은 24px 이상의 제목에만 사용하는 것을 권장합니다. 16px 이하의 작은 한글 UI 레이블에서는 복잡한 받침의 내부 여백이 좁아질 수 있으므로 600이나 700 사용을 권장합니다.

### 7.3 전환 점검 목록

- 한글과 함께 조판하는 괄호, 하이픈, 콜론, 빗금(`/`), 별표(`*`), 위아래 화살표(`↕`), 무한대(`∞`), 멘션 기호(`@`)는 분리하지 않고 동일한 텍스트 노드 안에 배치합니다. 기호만 별도의 `span` 태그로 감싸면 앞뒤 한글 문맥을 인식하지 못해 문맥 정렬(`calt`)과 멘션 커닝이 해제됩니다([기능 안내](./features.md#calt-동작과-한계) 참고).
- 데이터 테이블, 금액, 증감률, 타이머처럼 자릿수 정렬이 필요한 숫자 요소에는 `font-feature-settings: 'tnum' 1`을 선언합니다. 고정폭 숫자 모드에서는 더하기(`+`)와 하이픈(`-`)도 동일한 폭(굵기 400 기준 1290단위)으로 정렬되어 `+12.5%`와 `-3.0%`처럼 양수와 음수가 섞인 표의 세로 열이 어긋나지 않습니다.
- 이탤릭 별도 파일은 제공하지 않으므로 전역 스타일에 `font-synthesis-style: none`을 지정해 브라우저의 임의 기울임 합성을 방지합니다.
- 다이나믹 서브셋 구성을 선택한 화면에서는 `(젝트)`, `기획/디자인`, `오전:오후`, `정렬↕순서`, `무한∞루프` 같은 한글 문맥 기호 표기를 점검하고, 조각 분리로 인해 문맥 정렬이 적용되지 않는다면 `Lite` 또는 전체 가변 구성으로 전환합니다.
- 마이그레이션 완료 후 Windows와 Android 실제 기기의 1배율(1x) 디스플레이 환경에서 12~16px 본문과 레이블의 렌더링 품질을 최종 확인합니다.

## 8. 마크다운과 코드 표기

메모 앱이나 마크다운 편집기에서 `**강조**`, `- 목록`, `- [ ] 할 일`처럼 마크다운 기호와 한글을 함께 입력하면 별표, 하이픈, 대괄호가 한글 시각 중심에 맞춰 정렬됩니다. `a * b`, `foo*bar`, `2026-12-20`, `https://` 같은 소문자 코드, 날짜, 주소 표기는 원래 높이를 유지합니다. 세부 적용 조건과 한계는 [기능 안내](./features.md#calt-동작과-한계)에서 확인할 수 있습니다.

`calt`에는 `->`, `=>`, `-->`처럼 연속 입력한 기호를 하나의 화살표로 묶어 주는 합자도 포함되어 있습니다. 기호를 입력한 형태 그대로 표시해야 할 때는 다음 순서에 따라 적용합니다.

1. 코드 블록이나 개발 환경에서는 코딩 전용 고정폭 서체인 Traject Mono(또는 사용 중인 모노스페이스 서체) 사용을 우선 권장합니다.
2. 불가피하게 Traject 본문 안에서 `-->` 같은 표기를 그대로 표시해야 할 때만 해당 요소에 `font-feature-settings: 'calt' 0;`을 지정해 합자를 해제합니다. 이때 동일한 요소 안의 한글 문맥 정렬도 함께 해제되므로 필요한 구간에만 좁혀 적용합니다.

```css
code, pre, kbd { font-family: 'Traject Mono', ui-monospace, monospace; }
.raw-symbols   { font-feature-settings: 'calt' 0; }
```

### 밑줄과 취소선

글꼴 내부의 밑줄 지표는 한글 받침이나 밑줄 문자(`_`)와 겹치지 않도록 위치 -300, 두께 139(UPM 2048 기준)로 설계했으며, 취소선 두께도 본문 획에 맞춰 139로 지정했습니다. 메모 앱과 문서 편집기처럼 글꼴 지표를 따르는 환경에서는 별도 설정 없이 바로 적용됩니다. 웹 브라우저는 기본적으로 자체 계산한 밑줄 위치를 사용하므로, 글꼴에 설계된 위치와 두께를 그대로 적용하려면 CSS에서 `from-font`를 선언합니다.

```css
a {
  text-underline-position: from-font;
  text-decoration-thickness: from-font;
}
```

Windows Chrome과 Edge의 기본 `<u>` 태그(`text-underline-position: auto`)는 글꼴에 기록된 밑줄 위치(`-300`) 대신 브라우저 기본 위치를 사용해 밑줄 문자(`_`)가 선과 맞닿을 수 있습니다. `snake_case` 링크 등에서 밑줄 분리가 필요하면 CSS에 `text-underline-position: from-font;`를 지정합니다.
