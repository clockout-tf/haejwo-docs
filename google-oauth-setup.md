# Google OAuth 테스트·스테이징 연결

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.1 |
| 갱신일 | 2026-11-30 |
| 책임 | Google OAuth 설정·동의 및 환경 연결 절차 |
| 기준 | [ADR-001 Google OAuth 및 인증 방식](adr/ADR-001.md), [기술 스택 v1.13](tech-stack.md) |
| 상태 | 현행 설계 기준 |

---

## 1. 기존 Google OAuth JSON 사용 (권장: 런타임 파일)

Google Cloud Console에서 받은 **웹 애플리케이션용** OAuth JSON을 백엔드 루트의 아래 위치에만 보관한다. 이 파일은 전달 ZIP이나 Git에 넣지 않는다.

```text
backend/
  .local/
    google-oauth.json
```

호스트 직접 실행 시 소유자 전용 권한으로 제한한다. 컨테이너 실행 시 UID 10001에 필요한 읽기 권한만 안전하게 부여하고 실제 mount에서 확인한다. 이미 준비된 파일을 덮어쓰지 않는다. `.local/`, `.env.*`, Google `client_secret*.json`, `secrets/`는 양쪽 Git·Docker 빌드 컨텍스트 제외 규칙에 포함한다. `.env.example`만 Git에서 예외로 허용한다.

**Docker(실제 스테이징의 JSON 대안)**: 기존 실제 스테이징 Compose를 기준으로 `compose.google-secrets.yaml`을 추가한다. 기본 파일 경로는 백엔드 루트 상대 경로 `.local/google-oauth.json`이며 필요 시 `GOOGLE_OAUTH_JSON_PATH`로 지정한다. 다음 예시의 `compose.staging.yaml`은 인프라 담당자가 제공한 실제 스테이징 구성 파일명으로 바꾼다.

```sh
# backend/에서 실행. 실제 스테이징 설정이 준비된 경우에만.
docker compose -f compose.staging.yaml -f compose.google-secrets.yaml config --quiet
# 구성·권한 승인 후 아래 명령으로 실제 서비스에 적용.
docker compose -f compose.staging.yaml -f compose.google-secrets.yaml up -d
```

Compose secret은 `/run/secrets/google_oauth_client`에 읽기 전용으로 연결된다. `GOOGLE_OAUTH_CLIENT_FILE`은 그 컨테이너 내부 경로다. Config가 시작할 때 JSON의 `web.client_id` 및 `web.client_secret`을 읽는다. 실제 값은 Dockerfile, build arg, 브라우저, 소스 코드에 넣지 않는다. 기존 ID/SECRET 환경변수 값은 비우거나 제거한다.

파일 방식과 직접 환경변수 방식의 중복 설정, 파일 누락/형식 오류 및 `APP_ENV=test` 또는 `USE_TEST_ADAPTERS=true`에서의 파일 사용은 시작 오류로 처리한다. 실제 Google 권한, KMS, 스테이징 HTTPS 및 OAuth 검증은 별도이다.

**호스트에서 직접 실행**: 비밀 파일을 사용하려면 백엔드 `.env` 또는 프로세스 환경변수에 아래 설정을 둔다. Docker 컨테이너에서는 호스트 경로가 아닌 Compose가 지정하는 `/run/secrets/google_oauth_client`를 사용한다.

```dotenv
GOOGLE_OAUTH_CLIENT_FILE=.local/google-oauth.json
GOOGLE_CLIENT_ID=
GOOGLE_CLIENT_SECRET=
ORIGIN=https://<스테이징-공개-도메인>
COOKIE_SECURE=true
USE_TEST_ADAPTERS=false
APP_ENV=production
```

기존 직접 환경변수 주입 방식도 그대로 지원한다. 그 방식을 선택하면 `GOOGLE_OAUTH_CLIENT_FILE`은 비우고 `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`을 서버 비밀 관리 체계에서 주입한다. JSON의 `installed` 형식(데스크톱 클라이언트)이나 서비스 계정 JSON은 웹 로그인용으로 사용할 수 없다. 파일 원문·비밀을 공유하거나 로그로 출력하지 않는다.

`ORIGIN`은 브라우저가 접근하는 단일 HTTPS Gateway 출처(마지막 슬래시 없음)다. Google OAuth 클라이언트에 아래 정확한 승인된 리디렉션 URI를 등록한다.

```text
https://<스테이징-공개-도메인>/api/v1/auth/google/callback
```

동의 화면의 테스트 사용자와 Drive/Gmail API 활성화 여부를 확인한다. JSON의 `redirect_uris`를 사용하여 출처를 결정하지 않고 설정의 `ORIGIN`으로 콜백 URI를 생성한다. 서버가 필요한 목적별 권한만 요청하는 기존 정책은 변경하지 않았다.

## 2. 가상 계정 환경과 실제 연동 환경 구분

기존 `compose.yaml`과 `scripts/run_integrated.sh`는 `APP_ENV=test`, `USE_TEST_ADAPTERS=true`, 테스트 DB/Redis/ES 및 가상 계정으로 실행한다. `.env`에 OAuth 자격증명만 추가해도 기본 Compose가 실제 연동 환경으로 바뀌지는 않는다. 실제 스테이징은 별도 인프라 설정에서 API·Worker·Beat에 동일한 필요한 환경변수를 주입한다.

`compose.google-secrets.yaml`은 실제 스테이징용 Compose 위에 병합하는 secret 오버레이이며, 가상 계정용 `compose.yaml`과 병합하지 않는다. 기존 운영·스테이징 Compose에는 api/worker/worker-long/worker-control/beat의 실제 image 또는 build와 command가 정의되어 있어야 한다. 독립적인 운영 인프라 Compose를 제공하는 파일은 아니다.

스테이징에는 실제 PostgreSQL/Redis/ES, S3와 KMS 키 및 IAM, 강한 세션 비밀, 승인 양식 등이 필요하다. 선정 모델 사용 시 필요한 설정도 검증한다. [인프라·보안 연동 계약](system-architecture.md)을 참고한다. 이전 코드 스냅샷에서 `.env.example` 복구가 필요한 것으로 기록되었다. 현재 저장소 상태와 실행 경로는 코드 저장소에서 확인한다.

운영 DB와 실제 업무 자료를 사용하지 않는 격리된 계정·버킷·DB에서 먼저 검사한다.

## 3. 알림 자산

Slack·Discord 마스코트의 공개 HTTPS 자산 설정은 [시스템 구조의 증빙 및 리마인드](system-architecture.md#25-증빙-및-리마인드-df-05)을 따른다.

## 4. 확인할 것

Google 로그인 시작 및 콜백, 세션 쿠키, `/api/v1/me`, 필요 권한의 동의 및 회수, 실제 Drive/Gmail, 외부 마스코트 접근을 확인한다. 개발/스테이징 UX 수정만으로 보안 검증 또는 Gate A/B 통과를 의미하지 않는다. 기존 `/privacy`는 운영 연락처·처리자 등 확정이 필요한 정책 초안이다. 실제 운영 공개·실사용 전 별도 승인을 완료한다.

## 5. 현재 운영 Compose 및 브라우저 결합 계약

`backend/compose.production.yaml`은 JSON 오버레이와 달리 개별 Google ID·secret 파일을 `/run/secrets`로 공급하는 예시다. 실제 운영 구성은 개별 파일 방식 또는 JSON 방식 중 하나만 선택한다. 운영 설정의 비밀 디렉터리·필수 파일명은 Compose 원본을 확인하고 관리자 승인 후 마련한다. 해당 오버레이를 운영 Compose에 무조건 병합하지 않는다.

실제 스테이징에서 OAuth 최초 브라우저 결합·일회성 state·만료·재사용 거절 및 설정 누락 오류를 검증한다. 쿠키 이름·수명·Redis 저장·HTTP 오류 계약은 [API 1절](api.md#1-공통-통신-계약)이 기준이다. 이 안내서는 인증 계약을 별도로 정의하지 않는다. 이전 코드의 보안 회귀 테스트는 실환경에서 재실행해야 한다.

## 서비스 관리자와 팀 권한

Google OAuth는 신원 확인 및 외부 연동 동의만 담당한다. Google Workspace 도메인·회사·직급·이메일로 서비스 관리자나 팀 관리자 권한을 자동 부여하지 않는다. 서버의 `service_operator_grants` 및 기존 팀 멤버십에서 별도로 확인한다. 운영 권한 부여·회수는 배포 운영 절차이며 웹 OAuth 흐름에 관리자 승격 단계를 추가하지 않는다.

`/privacy`, `/terms`, `/support`, `/status`의 정책·연락처·공지 내용은 실제 운영 책임자 승인 후 게시한다. 관련 시험은 AT-37~42 및 기존 OAuth 인수 조건에 연결한다.


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.1 | 2026-11-30 | 고정 파일명·운영 권한 분리와 ADR 참조 정리 |
| 1.0 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |

## 운영 로그인 분리

운영 콘솔은 사내 호스트와 전용 Google OAuth 클라이언트를 사용한다. 신원 확인 후 기존 계정의 활성 운영 권한을 검사하고 회원과 별도의 쿠키·OAuth state·세션을 발급한다. 운영 로그인은 회원의 Drive·Gmail 자격증명을 변경하지 않는다. 운영용 Gmail 발송 자격증명은 로그인에 사용하는 신원 확인과 구분한다. 실제 호스트와 클라이언트 값은 배포 환경에서 설정한다. [ADR-024](adr/ADR-024.md)
