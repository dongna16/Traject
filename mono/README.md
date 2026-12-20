# Traject Mono (Pilot) 0.2.0

Traject Mono는 젝트(JECT) 공식 서체 Traject와 짝을 이루는 고정폭 서체입니다. 코드 편집기와 터미널에서 한글 1자가 영문 2자와 정확히 동일한 폭을 차지하도록 설계했습니다.

현재 버전은 실사용 검토를 위한 **파일럿(`0.2.0`)**이며 정식 배포본이 아닙니다. 패밀리 이름도 정식판과 구분되도록 `Traject Mono Pilot`을 사용합니다.

| 항목 | 내용 |
| --- | --- |
| 상태 | 파일럿 사전 릴리스([`mono-v0.2.0`](https://github.com/dongna16/Traject/releases/tag/mono-v0.2.0)) |
| 다운로드 경로 | [GitHub Releases (`mono-v0.2.0`)](https://github.com/dongna16/Traject/releases/tag/mono-v0.2.0), 저장소 [`mono/fonts/`](./fonts/) 폴더 |
| 패밀리 이름 | `Traject Mono Pilot` (`Regular` 400, `Bold` 700) |
| 폰트 내부 버전 | `Version 0.200` (`head.fontRevision` 0.200) |
| 라이선스 | SIL Open Font License 1.1 ([`mono/LICENSE`](./LICENSE)) |
| 변경 기록 | [`mono/CHANGELOG.md`](./CHANGELOG.md) |

## 파일 구성

| 파일 | 굵기 | 용도 |
| --- | --- | --- |
| `fonts/TrajectMonoPilot-Regular.ttf` | 400 | 본문 코드와 터미널 |
| `fonts/TrajectMonoPilot-Bold.ttf` | 700 | 강조와 굵은 글씨 |
| `LICENSE` | | Traject Mono 원천별 저작권 고지와 SIL Open Font License 1.1 전문 |
| `manifest.json` | | 버전, 파일별 SHA-256, 기대 메타데이터(검증 스크립트가 사용) |

두 글꼴 파일은 하나의 패밀리(`Traject Mono Pilot`)로 묶여 있어 편집기와 터미널에서 굵게(bold) 스타일을 지정하면 Bold 파일이 자동으로 연결됩니다.

## 설치

이전 판이 설치되어 있으면 새 파일로 교체한 뒤 사용 중인 편집기와 터미널을 다시 시작합니다.

- macOS: `fonts/` 폴더의 두 TTF 파일을 열어 서체 관리자(Font Book)에서 '설치'를 누릅니다.
- Windows: 두 TTF 파일을 선택한 뒤 오른쪽 클릭 메뉴에서 '설치'를 선택합니다.
- Linux: `~/.local/share/fonts/` 폴더에 두 TTF 파일을 복사한 뒤 `fc-cache -fv`를 실행합니다.

## 편집기와 터미널 설정

VS Code의 `settings.json` 설정 예시는 다음과 같습니다.

```json
{
  "editor.fontFamily": "'Traject Mono Pilot', monospace",
  "editor.fontSize": 14,
  "editor.fontLigatures": false,
  "terminal.integrated.fontFamily": "'Traject Mono Pilot'"
}
```

Ghostty 설정 파일 예시는 다음과 같습니다.

```ini
font-family = Traject Mono Pilot
font-size = 14
```

iTerm2에서는 Settings 메뉴의 Profiles 탭 안에 있는 Text 항목에서 글꼴을 `Traject Mono Pilot`으로 선택합니다. 한글과 기호 칸 폭이 정확히 맞도록 'Unicode version 9+ widths'는 켜고, 'Ambiguous characters are double-width'는 해제합니다.

## 사양

| 항목 | 값 |
| --- | --- |
| UPM | 1000 |
| 수록 범위 | 굵기마다 12,684글리프, 12,419자 매핑 |
| 전진폭 | 0(결합 부호), 550(1칸), 1100(2칸) 세 가지만 사용, `post.isFixedPitch` 1 |
| 1칸 폭 | 550(영문, 숫자, 구두점, 기호 대부분) |
| 2칸 폭 | 1100(완성형 한글, 호환 자모, 전각 영숫자와 부호 등) |
| 한글 | 완성형 11,172자, 호환 자모 51자, 아래아(`ㆍ`, U+318D), 한글 채움(U+3164), 현대 첫가끝 자모 67자 |
| 라틴과 기호 | Geist Mono 기반 재설계(550폭), 작은 크기 식별성을 높인 기술 기호 191자, 고정폭에 맞춰 보정한 `₩`와 `‰` |
| 한글 배율 | Traject 1.3 한글을 1.093배로 확대해 2칸 가운데에 배치 |
| 커닝과 합자 | 커닝과 코드 기호 합자 없음. 분해된(NFD) 한글을 완성형으로 합치는 `ccmp`만 적용 |
| 전각 영숫자 | `U+FF01~FF5E`, `U+FFE0~FFE6` 101자 |
| 힌팅 | 없음(무힌팅, `gasp` 0x000F) |
| 수직 메트릭 | ascender 1005, descender -295, lineGap 0 |

## 알려진 한계

- 굵기와 기울임꼴: Regular(400)와 Bold(700) 두 굵기만 제공하며 기울임꼴(Italic) 파일은 포함하지 않습니다. 테마에서 주석이나 키워드에 기울임꼴을 지정하면 편집기나 터미널이 합성 기울임을 적용할 수 있습니다.
- 기호 수록 범위: 굵기마다 12,684글리프, 12,419자를 매핑하며 자주 사용하는 코딩 기호, 기술 기호, 상자선이 중심입니다. KS X 1001 기호 영역 987자 가운데 530자는 Pilot 0.2에 수록하지 않았고 시스템 대체 글꼴로 표시됩니다.
- Windows 미검증: 모든 화면 검증은 macOS 환경 기준입니다. Windows DirectWrite와 ClearType의 1x 렌더링은 아직 검증하지 않았습니다.
- 첫가끝 자모: 현대 한글 자모(초성 19자, 중성 21자, 종성 27자)만 수록했고 옛 자모는 없습니다. 글자 조합(셰이핑)을 하지 않는 일부 터미널에서는 분해된(NFD) 한글의 칸 수는 맞지만 획이 겹쳐 보입니다. 홀로 입력한 중성과 종성은 앞 글자와 겹칩니다.
- 작은 기호: `⌫`, `⌦`는 세로로 길어 보이고, `‰`는 700의 작은 크기에서 속공간이 뭉칠 수 있습니다.
- 상자선: macOS용 VS Code 편집기의 기본 줄 높이에서는 세로선 사이에 약 1px 틈이 남습니다. 통합 터미널과 Terminal.app에서는 이어지는 것을 확인했습니다.
- 모호 폭 문자: `※`, `★`, `℃` 같은 동아시아 모호 폭 문자는 기본 `wcwidth` 규칙에 맞춰 1칸(550)으로 설계했습니다.
- 저해상도 화면: 힌팅이 없어 Windows 저해상도 GDI 화면에서는 획이 흐리게 보일 수 있습니다.
- 메타데이터 URL: 폰트 `name` 테이블의 제조사와 디자이너 URL(`nameID` 11, 12)은 파일럿에 수록하지 않았습니다.

## 라이선스와 출처

SIL Open Font License 1.1로 배포되며, 원천별 저작권 고지와 전문은 [`mono/LICENSE`](./LICENSE)에 수록되어 있습니다. 저장소 루트의 `LICENSE`는 Traject(Sans) 전용이므로 Traject Mono를 재배포할 때는 `mono/LICENSE`를 함께 포함해야 합니다.

- 한글: Traject 1.3(Asta Sans 기반), Copyright (c) 2026 Kim Dongyoung, Copyright 2024 The Asta Sans Project Authors
- 라틴, 숫자, 구두점, 박스 그리기, 기호 대부분: [Geist Mono](https://github.com/vercel/geist-font) 기반 재설계, Copyright 2026 The Geist Project Authors
- 일부 기호: Traject(Inter 기반) 윤곽과 시각 비례 보정, Copyright (c) 2016 The Inter Project Authors

디자인과 제작: 김동영 (Kim Dongyoung)

## 향후 계획

- 각 편집기와 터미널에 실제로 설치해 칸 폭과 렌더링을 확인한 뒤 파일럿 피드백을 반영합니다.
- 정식판에서는 패밀리 이름을 `Traject Mono`로 정리하고 `nameID` 11, 12를 추가하는 방안을 검토합니다.
- 버전은 `mono/package.json`, `mono/manifest.json`, 폰트 내부 버전, `mono-v*` 태그를 함께 갱신하며, Traject(Sans) 릴리스와 독립적으로 발행합니다.
