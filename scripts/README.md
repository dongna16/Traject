# 빌드, 검증, 릴리스 스크립트

이 저장소는 Traject(Sans)와 Traject Mono를 함께 관리하며, 두 서체의 스크립트와 릴리스를 서로 분리합니다. 경로 경계는 `scripts/common/traject_common.py` 한 곳에서 정의합니다.

| 구분 | 경로 | 태그 | 아카이브 |
| --- | --- | --- | --- |
| Traject(Sans) | 루트 `fonts/`, `web/`, `docs/`, `package.json`, `LICENSE`, `CHANGELOG.md` | `sans-v*`와 같은 커밋의 `v*` 호환 태그(기존 `v1.1.0`~`v1.4.0` 유지) | `TrajectSans-v<버전>.zip`, `TrajectVariable.ttf` |
| Traject Mono | `mono/` | `mono-v*`(`v*` 태그 없음) | `TrajectMono-v<버전>.zip`, `TrajectMonoPilot-*.ttf` |
| 공용 도구 | `scripts/`, `tests/`, `.github/` | | |

필요한 도구는 Python 3.14, `fonttools`, `brotli`, `pyyaml`입니다. Mono 재현 빌드에는 `scripts/mono/build-inputs.json`에 고정한 도구 버전(`fonttools`, `skia-pathops`, `numpy`, `uharfbuzz`)이 추가로 필요합니다.

## 스크립트

| 스크립트 | 역할 |
| --- | --- |
| `scripts/sans/build.py` | 비공개 파이프라인의 릴리스 스테이징 트리를 입력으로 받아 Sans 허용 경로만 스테이징하고 검증합니다. 입력이 없으면 exit 1입니다. |
| `scripts/sans/verify.py` | Sans 메타데이터(`name`, `head.fontRevision`), 고정 파일명, CSS 참조, `LICENSE`를 검증합니다. |
| `scripts/sans/package.py` | 검증을 통과한 Sans 파일만 `TrajectSans-v<버전>.zip`으로 묶습니다. |
| `scripts/sans/sync.py` | 경로 범위 동기화입니다. Sans 허용 경로만 갱신하고 `mono/`, `.github/`, `scripts/`, `tests/`, README는 절대 바꾸지 않습니다. |
| `scripts/sans/regress.py` | 공개 폰트를 HarfBuzz로 셰이핑해 기준값(`tests/golden/sans-shaping.json`)과 비교합니다. 표본 문자열 13개의 글리프와 위치(가변 300, 400, 700, 800, Lite, 정적 Regular와 Bold, 기능 5조건), 윤곽, cmap, 폭, 레이아웃 테이블 지문, 완성형 한글 NFD 조합을 검사합니다. 의도한 변경이면 `--write`로 기준값을 갱신하고 차이를 커밋에 함께 남깁니다. |
| `scripts/sans/release.py` | 태그 파싱, 입력 점검, 스테이징, 저장소 일치 확인, 패키징을 한 번에 실행합니다. `--check-compat-tags`는 `sans-vX.Y.Z`와 `vX.Y.Z` 호환 태그가 같은 커밋인지 확인합니다. |
| `scripts/mono/build.py` | `build-inputs.json`의 입력 26개(파이프라인 모듈과 원천 TTF)와 도구 버전을 확인한 뒤 Mono를 재현 빌드합니다. 작업 공간 쓰기는 차단합니다. |
| `scripts/mono/verify.py` | Mono 메타데이터, 고정폭(`post.isFixedPitch` 1, 폭 0, 550, 1100), `manifest.json` 해시, `mono/LICENSE`를 검증합니다. |
| `scripts/mono/package.py` | 검증을 통과한 Mono 파일만 `TrajectMono-v<버전>.zip`으로 묶습니다. |
| `scripts/mono/release.py` | 태그 파싱, 입력 점검, 재현 빌드와 저장소 폰트 비교, 패키징을 한 번에 실행합니다. |
| `scripts/check_monorepo.py` | 경로 경계, 두 서체 메타데이터, `LICENSE` 분리, 워크플로 격리, 문서 원칙을 한 번에 검사합니다. |
| `scripts/common/changelog.py` | CHANGELOG에서 한 버전 항목만 뽑아 릴리스 노트로 사용합니다. |
| `scripts/common/release_gate.py` | 릴리스 워크플로에서 태그와 버전 정합성을 확인하고, 자동 발행 opt-in 여부에 따라 발행 단계 실행을 판정합니다. |

## 태그 정책

- 기존 `v1.1.0`~`v1.4.0` 태그, jsDelivr 경로(`@v1.4.0` 등), 최신 릴리스 링크(`releases/latest`)는 바꾸지 않습니다.
- Traject(Sans) `1.5.0`부터는 `sans-vX.Y.Z` 태그로 발행하고, 같은 커밋에 `vX.Y.Z` 호환 태그를 함께 붙입니다. jsDelivr의 `@latest`와 버전 범위 지정(`@1` 등)은 `v*` 태그만 인식하므로, 호환 태그가 없으면 CDN이 `v1.4.0`에 머무릅니다.
- `v*` 호환 태그는 어떤 워크플로도 실행하지 않습니다. `release-sans.yml`은 `sans-v*`, `release-mono.yml`은 `mono-v*` 태그만 처리하며, `verify-monorepo.yml`은 브랜치 푸시와 PR에서만 실행됩니다.
- Traject Mono는 `mono-vX.Y.Z` 태그만 사용하고 `v*` 태그를 붙이지 않습니다. 릴리스는 항상 최신 릴리스 지정 없이(`--latest=false`) 발행하며, `0.x`는 프리릴리스로 발행합니다.
- `python scripts/check_monorepo.py`는 로컬 태그를 기준으로 `sans-vX.Y.Z`와 `vX.Y.Z` 태그의 커밋이 일치하는지, Mono 태그 커밋에 `v*` 단독 태그가 없는지 확인합니다.

## 발행 방식: 로컬 빌드 배포(기본)와 Actions 자동 발행(opt-in)

초기에는 로컬에서 빌드하고 검증한 파일을 직접 발행합니다. GitHub Actions 자동 발행은 저장소 변수로 명시적으로 켜기 전까지는 실행되지 않도록 분리되어 있습니다.

| 상태 | 저장소 변수 | 태그 푸시 시 워크플로 동작 |
| --- | --- | --- |
| 로컬 빌드 배포 모드(기본) | 해당 서체 변수(`TRAJECT_SANS_AUTO_RELEASE` 또는 `TRAJECT_MONO_AUTO_RELEASE`)가 없거나 `true`가 아님 | 태그와 버전 정합성, 정적 메타데이터, 저장소 경계만 검증하고 통과합니다. 발행 단계는 건너뛰므로 로컬 발행과 겹치지 않고, 입력 비밀이 없어도 실패로 남지 않습니다. |
| 자동 발행(opt-in) | 해당 서체 변수가 정확히 `true` | 비발행 검증 후 발행 작업을 실행합니다. 입력 비밀(`TRAJECT_*_INPUT_URL`과 `TRAJECT_*_INPUT_SHA256`)이 없거나, SHA-256이 일치하지 않거나, 빌드나 검증이 실패하면 발행을 차단합니다(fail-closed). |

수동 실행(`workflow_dispatch`)은 `mode`를 받습니다. `verify-only`(기본)는 비발행 검증만 하고, `publish`는 opt-in이 켜져 있을 때만 발행하며 꺼져 있으면 실행을 실패로 끝내 발행을 막습니다. 판정 규칙은 `scripts/common/release_gate.py`에 있습니다.

## Traject(Sans) 릴리스 순서

1. 비공개 작업 공간에서 새 버전을 빌드해 릴리스 스테이징 트리를 만듭니다.
2. 경로 범위 동기화로 저장소에 반영합니다(전체 미러 복사는 사용하지 않습니다).

   ```sh
   python scripts/sans/sync.py --source-dir <스테이징 트리> --dry-run
   python scripts/sans/sync.py --source-dir <스테이징 트리> --json /tmp/sans-sync.json
   ```

3. `python scripts/sans/regress.py`로 셰이핑 회귀를 확인합니다. 글자 모양을 바꾸지 않는 판(메타데이터, 문서, 패치 버전)에서는 0건이어야 하며, 의도한 변경이 있으면 `--write`로 기준값을 갱신하고 차이를 검토합니다. 그다음 `CHANGELOG.md`에 새 버전 항목을 추가하고 `python scripts/check_monorepo.py`로 확인한 뒤 커밋합니다. 폰트가 바뀐 푸시와 PR에서는 `fontbakery.yml`이 FontBakery 보고서를 아티팩트로 남깁니다(보고 전용).
4. `python scripts/sans/release.py --version X.Y.Z --source-dir <스테이징 트리> --out-dir <출력>`으로 검증과 패키징을 확인합니다. 끝나면 다음 단계 명령을 출력합니다(실행은 하지 않습니다).
5. 같은 커밋에 `sans-vX.Y.Z`와 `vX.Y.Z` 주석 태그를 만들고 `python scripts/sans/release.py --tag sans-vX.Y.Z --check-compat-tags`로 확인한 뒤 두 태그를 `git push --atomic origin sans-vX.Y.Z vX.Y.Z`로 함께 푸시합니다.
6. 로컬 빌드 배포 모드에서는 `gh release create sans-vX.Y.Z --verify-tag --latest`로 `TrajectSans-vX.Y.Z.zip`, `TrajectVariable.ttf`, `SHA256SUMS.txt`를 직접 발행합니다. 이때 `release-sans.yml`은 비발행 검증만 실행합니다. 자동 발행을 켠 경우에는 태그 푸시만으로 `release-sans.yml`이 입력 점검, 검증, 패키징, 발행을 실행합니다.

## Traject Mono 릴리스 순서

`build-inputs.json`의 재현 빌드는 현재 `0.1.0`만 만듭니다. `0.2.0`은 비공개 작업 공간에서 단계별로 만든 TTF를 그대로 게시했으므로 `release.py`는 버전 불일치로 차단됩니다. 이 판은 2번 대신 `python scripts/mono/verify.py --version 0.2.0`과 `python scripts/mono/package.py --version 0.2.0 --out-dir <출력>`으로 검증하고 패키징하며, 자동 발행은 사용하지 않습니다.

1. 비공개 작업 공간에서 새 버전을 빌드하고 `mono/fonts/`, `mono/manifest.json`, `mono/package.json`, `mono/CHANGELOG.md`, `scripts/mono/build-inputs.json`을 함께 갱신합니다.
2. `python scripts/mono/release.py --version X.Y.Z --source-dir <작업 공간 루트> --out-dir /tmp/mono-release`로 재현 빌드와 패키징을 확인합니다.
3. `mono-vX.Y.Z` 주석 태그를 푸시합니다(`v*` 태그는 붙이지 않습니다).
4. 로컬 빌드 배포 모드에서는 `gh release create mono-vX.Y.Z --verify-tag --latest=false`(`0.x`일 때는 `--prerelease` 추가)로 `TrajectMono-vX.Y.Z.zip`, `TrajectMonoPilot-*.ttf`, `SHA256SUMS.txt`를 직접 발행합니다. 이때 `release-mono.yml`은 비발행 검증만 실행합니다. 자동 발행을 켠 경우에는 태그 푸시만으로 `release-mono.yml`이 재현 빌드와 발행을 실행하며, 최신 릴리스는 항상 Traject(Sans)에 남도록 `--latest=false`로 발행합니다.
