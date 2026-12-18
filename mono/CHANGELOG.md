# Traject Mono 변경 기록

Traject Mono(코드 편집기와 터미널용 고정폭 서체)의 버전별 변경 사항입니다. 버전은 `major.minor.patch` 형식이며 `mono/package.json`, `mono/manifest.json`, 폰트 내부 버전(`Version 0.100` 등), Git 태그(`mono-v*`)를 함께 갱신합니다. `0.x`는 파일럿 단계이며 GitHub에서는 프리릴리스로 발행합니다. 최신 릴리스 지정과 jsDelivr `@latest`를 Traject(Sans)에 남겨 두기 위해 `v*` 태그는 붙이지 않습니다.

Traject(Sans)의 변경 사항은 저장소 루트의 [`CHANGELOG.md`](../CHANGELOG.md)에 별도로 기록합니다.

## [0.1.0] - 2026-12-18 (Pilot)

- 첫 파일럿 빌드입니다. 패밀리 이름은 `Traject Mono Pilot`, 스타일은 `Regular`(400)와 `Bold`(700) 두 가지이며 폰트 내부 버전은 `Version 0.100`(`head.fontRevision` 0.100)입니다.
- 한글 1자가 라틴 2자와 정확히 동일한 폭을 차지합니다. 모든 글리프의 전진폭은 0(결합 부호), 550(1칸), 1100(2칸) 세 가지뿐이며 `post.isFixedPitch`는 1입니다.
- 라틴, 숫자, 구두점, 박스 그리기, 기호 대부분은 Geist Mono를 기반으로 550폭에 맞춰 재설계했고, 작은 크기 식별성을 높인 기술 기호 191자, `₩`, `‰`를 보완했습니다.
- 한글은 Traject 1.3의 완성형 11,172자, 호환 자모 51자, 아래아(`ㆍ`), 한글 채움(U+3164)을 1.093배로 확대해 2칸 가운데에 배치했습니다.
- 커닝과 칸 수를 바꾸는 합자는 넣지 않았고, 힌팅 없이(`gasp` 0x000F) 배포합니다.
- `mono-v0.1.0` 태그의 사전 릴리스로 공개했습니다(최신 릴리스 지정은 Traject에 유지).

[0.1.0]: https://github.com/dongna16/Traject/releases/tag/mono-v0.1.0
