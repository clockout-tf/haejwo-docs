# Google OAuth 설정 및 연동 검증

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.3 |
| 갱신일 | 2026-12-24 |
| 책임 | 회원 앱과 운영 콘솔의 Google 인증, 추가 권한 동의 및 환경 설정 |
| 기준 | [ADR-001](adr/ADR-001.md) · [ADR-024](adr/ADR-024.md) · [ADR-034](adr/ADR-034.md) · [ADR-040](adr/ADR-040.md) · [기술 스택 v1.19](tech-stack.md) · [API 계약](api.md) |

회원 앱과 운영 콘솔에는 서로 다른 Google 웹 애플리케이션 클라이언트를 사용한다. 회원 앱은 로그인과 선택한 외부 서비스 권한을 요청한다. 운영 콘솔은 신원만 확인한다.

## 1. 실행 환경 선택

| 목적 | BE 구성 파일 | APP_ENV | USE_TEST_ADAPTERS | 연동 범위 |
|---|---|---|---|---|
| 가상 계정 시험 | [compose.yaml](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/compose.yaml) | `test` | `true` | 테스트 어댑터 |
| 개발 | [compose.development.yaml](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/compose.development.yaml) | `development` | `false` | AWS 없이 실제 외부 서비스 연결 |
| 통합 검증 | [compose.integration.yaml](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/compose.integration.yaml) | `development` | `false` | 실제 외부 서비스와 AWS 연결 |
| 운영 | [compose.production.yaml](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/compose.production.yaml) | `production` | `false` | 회원 API와 운영자 API 분리 |

FE 저장소의 [scripts/run_integrated.sh](https://github.com/clockout-tf/haejwo-fe/blob/2d7d5393a0189f1cad87bec2cf9fa823dc5b1731/scripts/run_integrated.sh)는 기본 Compose로 가상 계정 환경을 실행한다. 이 환경에는 실제 Google 인증 정보를 넣지 않는다.

개발과 통합 검증에서는 `INTEGRATION_ORIGIN`에 브라우저로 접속할 HTTPS 출처를 설정한다. 운영 자료와 분리된 시험 계정, DB, 저장소를 사용한다. 별도 스테이징 구성에는 `APP_ENV=staging`을 적용한다. 실제 연동 환경에서는 `COOKIE_SECURE=true`로 설정한다.

## 2. 앱별 클라이언트와 콜백 등록

1. Google Cloud Console에서 회원 앱과 운영 콘솔에 각각 웹 애플리케이션 클라이언트를 준비한다.
2. 시험에 사용할 계정이 동의 화면의 테스트 사용자에 포함되는지 확인한다. 회원 앱에서 사용할 Drive와 Gmail API를 활성화한다.
3. 아래 예시의 도메인을 실제 호스트로 바꾼다. 각 클라이언트에 해당 콜백 URI를 등록한다.

| 설정 | 회원 앱 | 운영 콘솔 |
|---|---|---|
| `API_SURFACE` | `member` (기본값) | `operator` |
| `ORIGIN` | `https://member.example.com` | `https://ops.example.com` |
| `MEMBER_ORIGIN` | 설정하지 않음 | `https://member.example.com` |
| 로그인 시작 | `POST /api/v1/auth/google/start` | `POST /api/v1/ops/auth/google/start` |
| 승인된 리디렉션 URI | `https://member.example.com/api/v1/auth/google/callback` | `https://ops.example.com/api/v1/ops/auth/google/callback` |
| 운영 세션 쿠키 | `haejwo_session` | `__Host-haejwo_ops` |
| Redis 상태 키 접두사 | `oauth:` | `operator-oauth:` |

서버는 [앱 구분과 출처 설정](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/app/core/config.py)을 사용해 콜백 URI를 생성한다. JSON의 `redirect_uris`에서 출처를 선택하지 않는다. 스테이징과 운영에서는 서로 다른 HTTPS 호스트를 사용한다. `ORIGIN`에서 경로, 마지막 슬래시, 쿼리와 프래그먼트를 제외한다.

## 3. 인증 정보 주입

서비스마다 한 가지 방식을 선택한다. 비밀값은 서버 실행 시에만 제공한다. Git, 전달 ZIP, Docker 빌드 컨텍스트, 브라우저 코드와 로그에서 제외한다.

### 3.1 개별 비밀 파일

개발과 통합 검증에서는 `INTEGRATION_SECRETS_DIR` 아래에 `google_client_id`와 `google_client_secret`을 둔다. 운영 Compose에는 다음 변수를 설정한다. 파일 변수에는 호스트의 파일 경로를 지정한다.

| 용도 | 회원 서비스 | 운영자 서비스 |
|---|---|---|
| 공개 출처 | `HAEJWO_ORIGIN` | `HAEJWO_OPERATOR_ORIGIN` |
| 클라이언트 ID 파일 | `HAEJWO_GOOGLE_CLIENT_ID_FILE` | `HAEJWO_OPERATOR_GOOGLE_CLIENT_ID_FILE` |
| 클라이언트 비밀 파일 | `HAEJWO_GOOGLE_CLIENT_SECRET_FILE` | `HAEJWO_OPERATOR_GOOGLE_CLIENT_SECRET_FILE` |
| 세션 비밀 파일 | `HAEJWO_SESSION_SECRET_FILE` | `HAEJWO_OPERATOR_SESSION_SECRET_FILE` |

운영 Compose는 `operator-api`의 `MEMBER_ORIGIN`에 `HAEJWO_ORIGIN`을 전달한다. 각 컨테이너는 자신의 `/run/secrets`에서 `google_client_id`, `google_client_secret`, `session_secret`을 읽는다.

### 3.2 웹 OAuth JSON

호스트에서 직접 실행할 때는 BE 루트의 `.local/google-oauth.json`에 웹 클라이언트 파일을 보관하고 `GOOGLE_OAUTH_CLIENT_FILE=.local/google-oauth.json`을 설정한다. 파일은 소유자만 읽도록 제한한다. 서버는 시작할 때 `web.client_id`와 `web.client_secret`을 읽는다. 데스크톱용 `installed` JSON과 서비스 계정 키는 사용할 수 없다.

별도 스테이징 구성에서 [compose.google-secrets.yaml](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/compose.google-secrets.yaml)을 사용할 때는 다음 사항을 확인한다.

- 호스트 파일의 기본 경로는 `.local/google-oauth.json`이다. 경로를 변경하려면 `GOOGLE_OAUTH_JSON_PATH`를 지정한다.
- 컨테이너에서 `GOOGLE_OAUTH_CLIENT_FILE`은 `/run/secrets/google_oauth_client`를 가리킨다. 실행 사용자에게 읽기 권한이 있는지 확인한다.
- 오버레이는 `api`, `worker`, `worker-long`, `worker-control`, `beat`에 적용된다. 운영자 API와 STT Worker는 해당 목록에 없다. 필요한 설정은 배포 구성에서 별도로 확인한다.
- 기본 테스트 Compose나 개별 Google 비밀 파일을 이미 주입하는 구성에 이 오버레이를 중복 적용하지 않는다.

### 3.3 서버 환경변수

서버의 비밀 관리 체계에서 `GOOGLE_CLIENT_ID`와 `GOOGLE_CLIENT_SECRET`을 함께 주입한다. `GOOGLE_OAUTH_CLIENT_FILE`은 비워 둔다.

JSON 파일과 ID·비밀값을 함께 지정하거나 파일을 읽거나 해석할 수 없으면 서버 시작에 실패한다. `APP_ENV=test` 또는 `USE_TEST_ADAPTERS=true`에서도 JSON 파일을 사용할 수 없다. DB, Redis, 검색, 저장소와 키 관리 설정은 [시스템 구조](system-architecture.md)와 해당 Compose 파일을 따른다.

## 4. 로그인과 추가 동의

회원은 [로그인 화면](https://github.com/clockout-tf/haejwo-fe/blob/2d7d5393a0189f1cad87bec2cf9fa823dc5b1731/apps/user/src/features/auth/AuthFeature.tsx)의 **추가 연결 권한 선택**에서 필요한 항목을 고른다. 기본 선택은 `identity`다. 로그인 후에는 [마이페이지](https://github.com/clockout-tf/haejwo-fe/blob/2d7d5393a0189f1cad87bec2cf9fa823dc5b1731/apps/user/src/features/settings/SettingsFeature.tsx)에서 권한별로 연결하거나 다시 승인할 수 있다.

| 요청 키 | Google 범위 | 용도 |
|---|---|---|
| `identity` | `openid email profile` | 신원 확인 |
| `drive_read` | `https://www.googleapis.com/auth/drive.readonly` | Drive 자료 조회·수집 |
| `drive_write` | `https://www.googleapis.com/auth/drive.file` | 승인본과 백업 저장 |
| `gmail_send` | `https://www.googleapis.com/auth/gmail.send` | 보고서 이메일 발송 |

| 요청 설정 | 회원 앱 | 운영 콘솔 |
|---|---|---|
| `access_type` | `offline` | `online` |
| `include_granted_scopes` | `true` | `false` |
| `prompt` | `consent` | `select_account` |
| `return_to` | 앱 내부 경로 | `/` |

운영 콘솔은 `requested_scopes`에 `identity`만 허용한다. 서버는 Google 계정 식별자로 기존 활성 회원을 찾고 `service_operator_grants`의 활성 운영 권한을 검사한다. 운영 로그인은 계정을 생성하거나 회원의 Drive·Gmail 인증 정보를 변경하지 않는다. 고객 지원용 Gmail 발송 자격증명은 별도로 관리한다.

Google 도메인, 이메일, 회사 또는 직급으로 운영자나 팀 관리자 권한을 자동 부여하지 않는다. 팀 권한은 팀 멤버십에서 확인한다.

## 5. 연결 확인과 오류 진단

1. 앱별 로그인 시작 요청과 콜백 주소를 확인한다. 콜백이 일치하지 않으면 클라이언트가 속한 앱, `ORIGIN`, 등록한 URI를 대조한다.
2. [인증 처리](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/app/modules/auth/oauth.py)에서 PKCE S256과 브라우저 결합을 확인한다. 서버는 Redis에 상태를 600초 동안 저장하고 한 번만 소비한다. 만료·재사용 또는 브라우저 불일치로 `OAUTH_STATE_INVALID`가 발생하면 같은 브라우저에서 로그인을 다시 시작한다.
3. 서버는 ID 토큰의 서명, 발급자, 대상 클라이언트, 만료 시각과 `nonce`를 검증한다. 로그인 후 [앱별 세션 쿠키](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/app/core/surface.py)를 확인한다. 회원 앱에서는 `GET /api/v1/me`로 로그인 계정을 확인한다.
4. 회원 앱에서 `OAUTH_SCOPE_REQUIRED`가 발생하면 해당 기능에 필요한 [권한](https://github.com/clockout-tf/haejwo-be/blob/557c2f131a97e28549d34d3503431730d0ac2512/app/modules/auth/service.py)을 다시 승인한다. 운영 로그인에서 `ACCESS_DENIED`가 발생하면 기존 계정의 활성 상태와 운영 권한을 확인한다.

## 6. 확인된 연동 결과

| 항목 | 확인 범위 | 근거 |
|---|---|---|
| 회원 로그인 | 실제 Google 계정 로그인 | [BE #251](https://github.com/clockout-tf/haejwo-be/issues/251#issuecomment-7859305694) |
| Drive 입력 | 실제 폴더에서 자료 수집 | [AT-01 · BE #130](https://github.com/clockout-tf/haejwo-be/issues/130#issuecomment-7472008515) |
| Drive 저장 | PDF 저장·재조회·삭제 | [BE #311](https://github.com/clockout-tf/haejwo-be/issues/311#issuecomment-7859306538) |
| Gmail 전달 | 발송 접수와 첨부 PDF 수신·열람 | [AT-13 · 발송](https://github.com/clockout-tf/haejwo-be/issues/130#issuecomment-7472008515) · [수신](https://github.com/clockout-tf/haejwo-be/issues/251#issuecomment-7859305694) |
| 앱 격리 | 두 앱의 독립 빌드와 실행 | [AT-22 · FE CI](https://github.com/clockout-tf/haejwo-fe/actions/runs/50724527830) |

[상세 기능 명세서 13절](feature-specification.md#13-인수-기준-및-검증-계획)의 AT-14는 Drive 백업 무결성, AT-37은 운영 권한 회수 후 조회 취소와 캐시 제거를 다룬다. 위 결과로 운영자의 실제 Google 로그인, 모든 권한 철회 시나리오 또는 Google 공개 운영 심사 통과를 판정하지 않는다.

공개 정책과 연락처는 운영 책임자의 승인을 확인한 뒤 게시한다. Slack·Discord 알림 자산은 [시스템 구조](system-architecture.md)에서 관리한다.

## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.3 | 2026-12-24 | 기술 스택 참조 갱신 |
| 1.2 | 2026-12-21 | 회원·운영자 OAuth 분리, 환경별 비밀 주입, 추가 동의와 실제 검증 근거 반영 |
| 1.1 | 2026-11-30 | 고정 파일명·운영 권한 분리와 ADR 참조 정리 |
| 1.0 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |
