# Traject Mono 변경 기록

Traject Mono(코드 편집기와 터미널용 고정폭 서체)의 버전별 변경 사항입니다. 버전은 `major.minor.patch` 형식이며 `mono/package.json`, `mono/manifest.json`, 폰트 내부 버전(`Version 0.200` 등), Git 태그(`mono-v*`)를 함께 갱신합니다. `0.x`는 파일럿 단계이며 GitHub에서는 프리릴리스로, `1.0.0`부터는 정식 릴리스로 발행합니다. 최신 릴리스 지정과 jsDelivr `@latest`를 Traject(Sans)에 남겨 두기 위해 `v*` 태그는 붙이지 않습니다.

Traject(Sans)의 변경 사항은 저장소 루트의 [`CHANGELOG.md`](https://github.com/dongna16/Traject/blob/main/CHANGELOG.md)에 별도로 기록합니다.

## [1.0.0]

- 첫 정식판입니다. `0.8.0`과 비교해 글자 모양, 폭, 문자 매핑, 기능, 세로 지표는 동일합니다.
- 판 번호를 `Version 1.000`으로 올렸습니다.
- 글꼴의 저작권 고지(`name` ID 0)를 644자에서 429자로 줄였습니다. 원천별 저작권자, 연도, 주소는 그대로이며 `LICENSE`의 고지는 바꾸지 않았습니다.
- 웹폰트를 받기 전의 한글 대체 글꼴 보정(Apple SD Gothic Neo, 맑은 고딕)을 CSS에 추가했습니다.
- `1.x` 동안 유지할 호환 약속을 README에 적었습니다.
- `mono-v1.0.0` 태그의 정식 릴리스로 발행합니다(최신 릴리스 지정은 Traject에 유지).

## [0.8.0]

- 이름에서 `Pilot`을 뺐습니다. 패밀리 `Traject Mono`, PostScript `TrajectMono-{Regular,Medium,Bold}`, 파일 `TrajectMono-{Regular,Medium,Bold}.ttf`, 판 번호 `Version 0.800`입니다. `Traject Mono Pilot`과는 별도의 글꼴이므로 앱의 글꼴 설정을 바꿔야 합니다.
- `Medium`(500) 굵기를 추가해 세 굵기를 제공합니다.
- 문자 매핑이 12,419자에서 12,797자로, 글리프가 12,684개에서 13,050개로 늘었습니다. 삭제한 문자는 없습니다.
- 그리스 대문자, 점자 256자, 터미널 도구에서 쓰는 도형, 별표, 체크 상자, `❯`를 추가했습니다.
- `‰`, `⌫`, `⌦`를 작은 크기에서 더 잘 구분되도록 다시 그렸고, 가로 화살표의 세로 위치를 조정했습니다.
- 소문자 `l`의 기본 모양을 바꿨습니다. 이전 모양은 `ss03`으로 사용할 수 있습니다.
- 밑줄의 위치와 두께를 조정했습니다.
- 전체 WOFF2 세 개, CSS(`web/traject-mono.css`), 대체 글꼴 폭과 줄 높이 보정을 추가했습니다.
- `name` 표에 설명과 URL을 추가하고, 저작권 고지에 Iosevka를 추가했습니다.
- `0.7.0`과 비교하면 글자 모양, 폭, 문자 매핑, 기능, 세로 지표는 동일합니다.
- `mono-v0.8.0` 태그의 사전 릴리스로 배포합니다(최신 릴리스 지정은 Traject에 유지).

## [0.2.0] - 2026-12-20 (Pilot)

- 정적 `Regular`(400)와 `Bold`(700) 구성, 파일 이름 `TrajectMonoPilot-{Regular,Bold}.ttf`, 패밀리 이름 `Traject Mono Pilot`은 그대로입니다. 폰트 내부 버전은 `Version 0.200`(`head.fontRevision` 0.200)입니다.
- 글리프는 12,525개에서 12,684개로, 문자 매핑은 12,260자에서 12,419자로 늘었습니다. 삭제한 문자는 없습니다.
- 전각 영숫자와 기호 92자를 추가해 `U+FF01~FF5E`, `U+FFE0~FFE6` 101자를 모두 2칸으로 표시합니다.
- 현대 첫가끝 자모 67자와 `ccmp` 조합을 추가해, macOS 파일 이름처럼 분해된(NFD) 한글을 완성형 11,172자로 표시합니다.
- 상자선과 블록 문자의 세로 범위를 늘려 Terminal.app에서 줄 사이가 끊기던 문제를 고쳤습니다.
- 가로 화살표 6자(`←`, `→`, `↔`, `⇐`, `⇒`, `⇔`)의 세로 위치를 Traject(Sans)의 화살표 축에 맞춰 내렸습니다.
- 칸 밖으로 나가던 일부 라틴 글자, `&&`가 붙어 보이던 간격, 가운뎃점(U+00B7)의 높이를 조정했습니다.
- 한글 크기와 완성형 11,172자의 윤곽, 550과 1100의 폭 체계는 0.1.0과 동일합니다.
- 기호는 자주 사용하는 코딩 기호, 기술 기호, 상자선이 중심입니다. KS X 1001 기호 영역 987자 가운데 530자는 이 판에 수록하지 않았습니다.
- macOS 환경에서 검증했습니다. Windows DirectWrite와 ClearType의 1x 렌더링은 아직 검증하지 않았습니다.
- `mono-v0.2.0` 태그의 사전 릴리스로 공개합니다(최신 릴리스 지정은 Traject에 유지).

## [0.1.0] - 2026-12-18 (Pilot)

- 첫 파일럿 빌드입니다. 패밀리 이름은 `Traject Mono Pilot`, 스타일은 `Regular`(400)와 `Bold`(700) 두 가지이며 폰트 내부 버전은 `Version 0.100`(`head.fontRevision` 0.100)입니다.
- 한글 1자가 라틴 2자와 정확히 동일한 폭을 차지합니다. 모든 글리프의 전진폭은 0(결합 부호), 550(1칸), 1100(2칸) 세 가지뿐이며 `post.isFixedPitch`는 1입니다.
- 라틴, 숫자, 구두점, 박스 그리기, 기호 대부분은 Geist Mono를 기반으로 550폭에 맞춰 재설계했고, 작은 크기 식별성을 높인 기술 기호 191자, `₩`, `‰`를 보완했습니다.
- 한글은 Traject 1.3의 완성형 11,172자, 호환 자모 51자, 아래아(`ㆍ`), 한글 채움(U+3164)을 1.093배로 확대해 2칸 가운데에 배치했습니다.
- 커닝과 칸 수를 바꾸는 합자는 넣지 않았고, 힌팅 없이(`gasp` 0x000F) 배포합니다.
- `mono-v0.1.0` 태그의 사전 릴리스로 공개했습니다(최신 릴리스 지정은 Traject에 유지).

[1.0.0]: https://github.com/dongna16/Traject/releases/tag/mono-v1.0.0
[0.8.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.8.0
[0.2.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.2.0
[0.1.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.1.0
