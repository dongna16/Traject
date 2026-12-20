# Traject Mono 변경 기록

Traject Mono(코드 편집기와 터미널용 고정폭 서체)의 버전별 변경 사항입니다. 버전은 `major.minor.patch` 형식이며 `mono/package.json`, `mono/manifest.json`, 폰트 내부 버전(`Version 0.200` 등), Git 태그(`mono-v*`)를 함께 갱신합니다. `0.x`는 파일럿 단계이며 GitHub에서는 프리릴리스로 발행합니다. 최신 릴리스 지정과 jsDelivr `@latest`를 Traject(Sans)에 남겨 두기 위해 `v*` 태그는 붙이지 않습니다.

Traject(Sans)의 변경 사항은 저장소 루트의 [`CHANGELOG.md`](../CHANGELOG.md)에 별도로 기록합니다.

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

[0.2.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.2.0
[0.1.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.1.0
