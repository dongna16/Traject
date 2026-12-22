# Traject Mono 1.0.0

Traject Mono는 젝트(JECT)의 공식 서체 Traject와 함께 사용하는 고정폭 공식 서체입니다. 코드 편집기와 터미널에서 한글 1자가 영문 2자와 동일한 폭을 차지합니다.

`1.0.0`은 첫 정식판입니다. 글자 모양과 폭은 `0.8.0`과 동일합니다.

| 항목 | 내용 |
| --- | --- |
| 상태 | 정식 릴리스([`mono-v1.0.0`](https://github.com/dongna16/Traject/releases/tag/mono-v1.0.0)) |
| 다운로드 경로 | [GitHub Releases (`mono-v1.0.0`)](https://github.com/dongna16/Traject/releases/tag/mono-v1.0.0), 저장소 [`mono/fonts/`](./fonts/) 폴더 |
| 패밀리 이름 | `Traject Mono` (`Regular` 400, `Medium` 500, `Bold` 700) |
| 폰트 내부 버전 | `Version 1.000` |
| 라이선스 | SIL Open Font License 1.1 ([`LICENSE`](./LICENSE)) |
| 변경 기록 | [`CHANGELOG.md`](./CHANGELOG.md) |

## 파일 구성

| 경로 | 용도 |
| --- | --- |
| `fonts/TrajectMono-Regular.ttf`, `TrajectMono-Medium.ttf`, `TrajectMono-Bold.ttf` | 컴퓨터에 설치해 사용하는 글꼴 |
| `web/traject-mono.css`, `web/woff2/` | 웹 페이지에 사용하는 CSS와 전체 WOFF2 |
| `LICENSE` | 원천별 저작권 고지와 SIL Open Font License 1.1 전문 |
| `manifest.json`, `SHA256SUMS.txt` | 버전과 파일별 SHA-256 |

## 설치

ZIP을 푼 뒤 `fonts/` 폴더의 TTF 세 개를 설치합니다. 설치한 뒤에는 편집기와 터미널을 완전히 종료하고 다시 실행합니다.

- macOS: TTF 세 개를 선택해 열고 서체 관리자(Font Book)에서 '설치'를 누릅니다.
- Windows: TTF 세 개를 선택한 뒤 오른쪽 클릭 메뉴에서 '설치'를 선택합니다.
- Linux: `~/.local/share/fonts/` 폴더에 TTF 세 개를 복사한 뒤 `fc-cache -fv`를 실행합니다.

파일이 온전한지 확인하려면 ZIP을 푼 폴더에서 `shasum -a 256 -c SHA256SUMS.txt`를 실행합니다.

## Traject Mono Pilot에서 옮기기

`0.7` 이하의 `Traject Mono Pilot`과는 이름이 다른 별도의 글꼴이므로 자동으로 교체되지 않습니다.

1. 위 방법으로 `Traject Mono`를 설치합니다.
2. 편집기와 터미널의 글꼴 설정에서 `Traject Mono Pilot`을 `Traject Mono`로 바꿉니다. `Traject Mono Pilot Medium`을 지정했다면 `Traject Mono Medium`으로 바꿉니다.
3. 앱을 다시 실행해 새 글꼴이 적용된 것을 확인합니다.
4. `TrajectMonoPilot-*.ttf`를 서체 관리자(macOS)나 설정의 글꼴 화면(Windows)에서 따로 제거합니다.
5. Windows에서는 제거한 직후에도 브라우저 등이 이전 글꼴을 계속 표시할 수 있습니다. 로그아웃하거나 다시 시작하면 반영됩니다.

## 편집기와 터미널 설정

VS Code `settings.json` 예시입니다.

```json
{
  "editor.fontFamily": "'Traject Mono', monospace",
  "editor.fontSize": 14,
  "editor.fontLigatures": false,
  "terminal.integrated.fontFamily": "'Traject Mono'"
}
```

Ghostty 설정 예시입니다.

```ini
font-family = Traject Mono
font-size = 14
```

iTerm2에서는 'Unicode version 9+ widths'는 켜고 'Ambiguous characters are double-width'는 해제합니다.

## 선택 기능: `ss03`과 `ss11`

두 기능 모두 기본으로 꺼져 있습니다.

| 기능 | 내용 |
| --- | --- |
| `ss03` | 소문자 `l`을 이전 모양으로 표시합니다. |
| `ss11` | 코드 기호 합자를 켭니다. 합쳐져도 전진폭은 그대로입니다. 커서 위치와 선택 표시는 앱에 따라 다를 수 있습니다. |

`ss11`을 켜면 `=>`, `!=`, `->` 등은 하나의 모양으로 합쳐집니다. `::`, `||`, `&&`는 합쳐지지 않습니다.

| 환경 | 설정 |
| --- | --- |
| VS Code | `"editor.fontLigatures": "'ss11'"` 또는 `"'ss03'"`, 둘 다 켤 때는 `"'ss03', 'ss11'"` |
| Ghostty | `font-feature = ss11` |
| CSS | `font-feature-settings: "ss11" 1;` |

VS Code의 위 설정은 편집기에만 적용됩니다. 통합 터미널에서도 사용하려면 `"terminal.integrated.fontLigatures.enabled": true`, `"terminal.integrated.fontLigatures.featureSettings": "'ss11'"`, `"terminal.integrated.gpuAcceleration": "off"`를 함께 지정합니다(macOS의 VS Code 1.141.0에서 확인). GPU 가속을 끄면 터미널 출력이 느려질 수 있습니다.

## 웹에서 사용

`web/` 폴더를 구조 그대로 서비스에 복사하고 CSS를 연결합니다. CSS는 같은 폴더의 `woff2/`를 상대 경로로 읽습니다.

```html
<link rel="stylesheet" href="/fonts/traject-mono/traject-mono.css">
<style>
  code, pre, kbd { font-family: var(--traject-mono); font-synthesis: none; }
</style>
```

- `font-display: swap`을 사용합니다. 웹폰트를 받기 전에는 Menlo, Consolas, Courier New 가운데 있는 글꼴을 영문 1칸 폭과 줄 높이를 맞춰 표시합니다.
- 웹폰트를 받기 전의 한글은 Apple SD Gothic Neo(127.17%)나 맑은 고딕(110%)을 2칸 폭에 맞춰 표시합니다. 폭을 맞추기 위해 글자를 키우므로 Apple SD Gothic Neo의 한글은 잠깐 더 크게 보입니다. 이 보정은 `var(--traject-mono)`를 사용할 때 적용됩니다. 한글 대체 글꼴은 Windows Server 2022와 2025의 Chrome, Edge에서 확인했습니다. 일반 Windows 11, Windows Terminal, Linux, 실제 Safari와 Firefox는 확인하지 않았습니다.
- 한글 전체를 담은 WOFF2는 굵기마다 약 460KB입니다. 글자를 덜어낸 Lite 파일은 제공하지 않습니다.

## 호환 약속

아래는 `1.0.0`부터 적용하며 `1.x` 동안 유지합니다.

- 수록한 문자의 전진폭(0, 550, 1100)과 1000 em, 수직 지표(1005, -295, 0), 정적 굵기 400, 500, 700을 유지합니다.
- 패밀리 이름, PostScript 이름, 파일명, 웹 경로, 태그 형식 `mono-vX.Y.Z`를 유지합니다.
- 기본 자형과 `ss` 번호의 뜻을 유지하고, 수록한 문자를 빼지 않습니다.
- 패치는 이름 표의 메타데이터, 문서, 패키지 구성 파일, CSS의 대체 글꼴 보정값만 바꿉니다. 글자 모양 수정, 문자 추가, 합자 추가는 마이너입니다. 위 항목의 변경, 기존 합자의 삭제와 기본 활성화는 메이저입니다.
- 합자는 전진폭 유지까지만 약속합니다. 커서 위치는 앱에 따라 다릅니다.

모든 앱에서의 동작은 약속하지 않습니다. 확인한 환경은 아래 지원 범위에 적습니다.

## 지원 범위

| 항목 | 값 |
| --- | --- |
| 굵기 | 정적 400, 500, 700 |
| 수록 범위 | 굵기마다 13,050글리프, 12,797자 매핑 |
| 전진폭 | 0(결합 부호), 550(1칸), 1100(2칸) |
| 한글 | 완성형 11,172자, 호환 자모, 현대 첫가끝 자모. 분해된(NFD) 한글은 완성형으로 합쳐 표시 |
| 라틴과 기호 | 라틴, 숫자, 구두점, 그리스 대문자, 상자선, 블록, 점자 256자, 터미널 도구에서 쓰는 도형과 별표 |
| 수직 지표 | ascender 1005, descender -295, lineGap 0 |
| 힌팅 | 없음 |

`1.0.0`은 macOS의 Chrome과 Windows Server 2022, 2025의 Chrome, Edge, GDI에서 확인했습니다. macOS의 VS Code와 Terminal.app은 글자 모양과 배치 표가 동일한 `0.8.0`에서 확인했습니다. 그 밖의 앱과 운영체제는 확인하지 않았습니다.

## 알려진 한계

- 두 자리 원숫자 `⑩~⑳`은 터미널의 폭 계산에 맞춰 1칸에 표시하므로 작은 크기에서 서로 구분하기 어렵습니다.
- `‰`, `⌫`, `⌦`처럼 점과 가는 획이 모인 기호는 1x 화면의 작은 크기에서 뭉쳐 보입니다. `⌫⌦`를 공백 없이 쓰면 두 모양이 맞닿아 보입니다.
- 4종 묶음(Regular, Bold 등)만 인식하는 Windows GDI 앱에서는 Medium이 `Traject Mono Medium`이라는 별도 패밀리로 보입니다.
- Windows 확인은 Server판에서 했습니다. 일반 데스크톱 Windows, Windows Terminal, 콘솔은 확인하지 않았습니다.
- 기울임꼴 파일은 없습니다. 앱이 기울임을 지정하면 합성 기울임이 적용될 수 있습니다.
- 터미널이 Unicode 6 폭 규칙을 쓰거나 모호 폭 문자를 2칸으로 설정하면 일부 기호의 칸이 어긋납니다.
- 글자 조합을 하지 않는 터미널에서는 분해된(NFD) 한글의 획이 겹쳐 보일 수 있습니다. 홀로 쓴 결합 자모는 다음 글자와 겹칠 수 있습니다.
- macOS용 VS Code 편집기의 기본 줄 높이에서는 상자선 세로획 사이에 약 1px 틈이 남을 수 있습니다.

## 라이선스와 출처

SIL Open Font License 1.1로 배포합니다. 재배포할 때는 [`LICENSE`](./LICENSE)를 함께 포함해야 합니다. 저장소 루트의 `LICENSE`는 Traject(Sans) 전용입니다.

- 한글: Traject(Asta Sans 기반), Copyright (c) 2026 Kim Dongyoung, Copyright 2024 The Asta Sans Project Authors
- 라틴, 숫자, 구두점, 상자선, 기호 대부분: [Geist Mono](https://github.com/vercel/geist-font) 기반 재설계, Copyright 2026 The Geist Project Authors
- 일부 기호: Traject(Inter 기반) 윤곽, Copyright (c) 2016 The Inter Project Authors
- 일부 별표와 `❯`: [Iosevka](https://github.com/be5invis/Iosevka) 기반, Copyright (c) 2015-2026, Renzhi Li

디자인과 제작: 김동영 (Kim Dongyoung)
