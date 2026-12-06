# 1. 서비스 요구사항 정의서

## 1. 서비스 개요

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| 기본 제공 보고 업무 | 주간보고서(개인), 정기보고서(제출), 회의록, 지출결의서 |
| 사용 AI 모델 | OpenAI Responses API·Structured Outputs (`gpt-5.4-mini` 기본 모델, `gpt-6-luna` 승인 후 전환 목표), faster-whisper `large-v3-turbo` (CPU INT8) |
| 기술 스택 | Next.js, React, TypeScript, FastAPI, SQLAlchemy, Celery, PostgreSQL, Redis, Elasticsearch, AWS S3·KMS·IAM |
| 보고서 전달 채널 | Gmail(승인 PDF 및 허용 첨부), 서비스 내 승인본 열람 및 수신 확인. 웹·Slack·Discord는 리마인드 채널로 사용. |

## 2. 업무 시나리오

**① 현재 업무 방식과 문제점**

실무자는 회의 녹음이나 업무 문서를 직접 찾아 보고서를 작성하고, 검토를 요청한 뒤 승인된 보고서를 지정 수신자에게 전달한다. 자료 탐색, 반복적인 문서 작성, 내용 중복·누락 확인 및 후속 업무 확인에 부담이 발생한다.

**② 자동화 후 업무 흐름**

`업무 시작·예약 → 녹음·자동 수집·직접 입력 → 전체 입력 준비 → AI 보고서 생성·검수 → 작성자 수정 → 독립 검토·승인 → 승인본 전달 → 결과 확인·후속 증빙`

1. 사용자는 업무를 시작하거나 정기 보고 일정을 설정하고 녹음, 자동 수집, 직접 입력 중 하나 이상을 선택한다.
2. 허용된 자료의 본문 추출과 음성 전사를 진행한다. 선택한 입력이 모두 준비되고 유효 입력이 하나 이상 존재하면 AI가 초안을 생성하고 최초 검수를 수행한다.
3. 작성자는 초안과 검수 결과를 확인하고 수정한 뒤 정식 버전을 확정해 독립 검토자에게 검토를 요청한다.
4. 독립 검토자가 승인하면 시스템이 승인된 PDF와 허용 첨부를 지정 수신자에게 Gmail로 전달한다. 별도 동의한 외부 폴더에 승인본을 저장할 수 있다.
5. 전달 접수 결과, 수신 확인 및 후속 증빙을 확인하고, 미완료 요청에는 종료 조건이 충족될 때까지 리마인드를 제공한다.

| 보고서 정보 | 내용 |
| --- | --- |
| 보고서명 | 작성자에게 허용된 목록에서 선택한 양식의 이름. 기본 제공 4종 외의 공용 양식도 선택할 수 있고, 기존 회차는 시작 시 선택한 버전을 유지한다. |
| 작성 주기 | 매일·매주·매월 예약 또는 업무별 즉시 실행 |
| 입력 문서 유형 | 업무 기록, 회의 녹음·전사, Google Docs 내보내기, DOCX, 텍스트 PDF, TXT |
| 검토 담당자 | 업무별로 지정된 독립 검토자 1명 |
| 수신자 | 작성자가 지정한 수신자 및 참조자 |

## 3. 보고서 양식

| 보고서 항목 | 설명 | 작성 방식 | 필수 여부 |
| --- | --- | --- | --- |
| 업무 요약 | 보고 기간의 진행 내용과 원문·전사 근거 | AI 생성·작성자 수정 | |
| 결정 사항 | 결정 내용 및 근거 | AI 추출·사람 확인 | |
| 후속 업무 | 담당자·기한·조치 및 증빙 조건 | AI 후보 생성·사람 확정 | |
| 확인 필요 | 불확실한 사실·충돌·근거 부족 후보 및 입력 실패 | AI 검수·사람 확인 | |

**보고서 양식 예시 화면 또는 샘플 보고서**

양식별 MD 작성 기준·DOCX 원본과 반복 행 매핑은 [기능 명세 §2](../feature-specification.md#2-반복-보고-업무와-양식)를 따른다. 주간 비고는 작성자가 입력하고 지출결의서 금액은 서버가 증빙 값으로 계산한다.


## 4. 사용자 역할 및 권한

| 역할 | 주요 행위 | 문서 조회 범위 | 보고서 승인 | 수신자 지정·변경 |
| --- | --- | --- | --- | --- |
| 작성자 | 업무 시작, 자료 확보, 보고서 수정·복원, 검토 요청 | 본인 및 허용 자료 | 자기 승인 불가 | 미승인본의 허용 범위 내 지정 |
| 독립 검토자 | 배정된 정식본·근거·출력 확인, 승인·반려 | 배정 업무의 허용 근거 | 가능 | 최종 구성 검증·승인 |
| 수신·참조자 | 승인본 열람 및 본인 수신 확인 | 본인에게 허용된 승인본·첨부 | 불가 | 불가 |
| 후속 업무 담당자 | 배정된 증빙 제출 | 배정 업무의 허용 자료 | 불가(별도 검토 역할 제외) | 불가 |
| 독립 증빙 검토자 | 배정된 증빙 판정 | 배정 증빙의 허용 범위 | 불가(별도 검토 역할 제외) | 불가 |
| 팀 관리자 | 배정 팀의 단어집·알림·부재 관리 | 별도 업무 권한 필요 | 자동 권한 없음 | 자동 권한 없음 |
| 서비스 관리자 | 팀·소속·AI 및 저장량 집계 관리 | 개인 원문·보고서 접근 불가 | 불가 | 불가 |

※ 접근 통제 기준은 [기능 명세 §3.2](https://github.com/clockout-tf/haejwo-docs/blob/main/feature-specification.md) 및 [API 명세](https://github.com/clockout-tf/haejwo-docs/blob/main/api.md)를 따른다.

## 5. 보고서 상태 흐름

| 상태 | 설명 | 다음 상태 | 전환 가능 역할 |
| --- | --- | --- | --- |
| `collecting` | 선택 입력 자료 확보 중 | `generating` / `blocked` | 시스템 |
| `generating` | AI 초안 생성 중 | `checking` / `blocked` | 시스템 |
| `checking` | 최초 AI 검수 중 | `editing` / `review_pending` / `blocked` | 시스템 |
| `editing` | 작성자가 보고서를 수정하는 단계 | `review_pending` | 작성자 |
| `review_pending` | 독립 검토 대기 | `approved` / `editing` | 독립 검토자(승인·반려), 작성자(새 정식 버전 확정) |
| `approved` | 해당 작성 실행의 승인 확정 | 별도 전달·저장 Job 실행 | 시스템 |
| `blocked` | 실패 단계 해결 대기 | 원인 해결 후 해당 단계 재개 | 작성자·시스템(허용 조건에 따름) |
| 전달 메시지 `pending` / `sending` | 승인본 발송 대기·처리 중 | `accepted` / `failed` / `unknown` / `retry_wait` / `blocked` / `cancelled` | 시스템 |
| 전달 메시지 `accepted` | Gmail의 발송 접수 확인 | 별도 수신 확인·후속 증빙 | 시스템·수신자 |

※ 승인되지 않은 보고서는 전달할 수 없도록 서버에서 검증한다. 작성 실행, 검토 요청, 전달 메시지 및 Job의 상태는 독립 관리한다. Gmail 발송 접수는 실제 수신함 도착·열람을 의미하지 않는다. 상세 전이는 [상태 전이도](https://github.com/clockout-tf/haejwo-docs/blob/main/state-machine.md)를 따른다.

## 6. MVP 범위

| 구분 | 기능 | 우선순위 | 비고 |
| --- | --- | --- | --- |
| 포함 | 원클릭 업무 실행·자동 수집·직접 입력·정기 보고 | 필수 | Drive·승인 PC 폴더 및 직접 업로드 |
| 포함 | 맥락 기반 음성 인식 및 녹음 복구 | 필수 | 팀 단어집, 읽기 전용 전사 |
| 포함 | AI 요약·보고서 생성 및 최초 검수 | 필수 | 전체 선택 입력 준비 후 구조화 JSON 생성 |
| 포함 | 보고서 수정·독립 승인·전달 | 필수 | PDF 및 Gmail, 선택적 외부 저장 |
| 포함 | 증빙 기반 능동형 리마인드 | 필수 | 웹·Slack·Discord, 규칙 및 독립 판정 |
| 포함 | 권한·버전·보존·백업·복구·온보딩·운영 관리 | 필수 | 개인 소유, 승인 전 활성 업무 1개, 독립 운영 권한 |
| 제외 | 팀/회사 소유·소유권 이전·자동 이관·공동 편집·다단계 결재 | — | 개인 소유 및 독립 검토자 1명 유지 |
| 제외 | 화자 식별·전사 편집·AI 부분/전체 재생성·스캔 PDF OCR 사용자 기능 | — | 후속 확장 |
| 제외 | 추가 전달/출력 형식, 이메일·휴대폰·스마트워치 리마인드, AI 증빙 분석 및 증빙 원본 업로드 | — | MVP의 외부 효과 및 데이터 범위 제한 |

## 7. 서비스 구조 및 데이터 모델

**서비스 구조도**

```mermaid
flowchart LR
    U[브라우저] --> G[Gateway]
    G --> FE[Next.js]
    G --> API[FastAPI]
    API --> DB[(PostgreSQL)]
    API --> R[(Redis)]
    B[Celery Beat] --> R
    R --> W[Celery Worker]
    W --> DB
    API --> S[(S3)]
    W --> S
    API --> ES[(Elasticsearch)]
    W --> ES
    W --> AI[OpenAI]
    W --> GG[Drive / Gmail]
    W --> N[Slack / Discord]
    API --> O[Google OAuth / OIDC]
```

[시스템 구조도](https://github.com/clockout-tf/haejwo-docs/blob/main/system-architecture.md)

**ERD**

```mermaid
erDiagram
    users ||--o{ documents : owns
    documents ||--o{ document_versions : versions
    users ||--o{ reports : owns
    workflows ||--o| reports : contains
    reports ||--o{ report_revisions : versions
    report_revisions ||--o| approvals : approves
    approvals ||--o{ delivery_messages : sends
```

| 주요 테이블 | 설명 | 주요 컬럼 |
| --- | --- | --- |
| `documents` | 원본 문서 | `id`, `owner_id`, `source_id`, `title`, `latest_version_id`, `created_at`, `expires_at` |
| `reports` | 보고서와 최신 유효 버전 참조 | `id`, `workflow_id`, `owner_id`, `latest_revision_id`, `state_version` |
| `report_revisions` | 정식 보고서 버전 | `id`, `report_id`, `version_no`, `body`, `source_refs`, `delivery_config`, `expires_at` |
| `approvals` | 독립 승인 기록 | `id`, `review_request_id`, `revision_id`, `reviewer_id`, `approved_at`, `snapshot`, `snapshot_sha256` |
| `delivery_messages` | 대상별 전달 이력 | `id`, `approval_id`, `status`, `provider_message_id`, `accepted_at`, `error_code` |

[전체 ERD](https://github.com/clockout-tf/haejwo-docs/blob/main/erd.md)

## 8. 합반 연계 요구사항

| 구분 | 요구사항 | 확정 주차 | 담당 |
| --- | --- | --- | --- |
| 인프라 | Docker 이미지, 환경 변수·실행 설정, OpenAPI 및 `/api/v1/health`를 제공하고 AWS CPU Kubernetes 배포와 자원·Ingress 설정에 연계한다. (BL-037/038) | | 풀스택·인프라 |
| 인프라 | OpenTelemetry 및 요청·Job 상관 정보를 제공하고 Prometheus·Grafana·Alertmanager와 연계한다. (BL-039) | | 풀스택·인프라 |
| 인프라 | 외부 API, TLS, 런타임 Secret, S3·KMS·IAM 및 안전한 백업·복구·삭제를 연계한다. (BL-038/039) | | 풀스택·인프라·보안 |
| 보안 | 업무별 접근 통제, 자기 승인 금지, 승인본 고정 및 수신자별 공개 범위를 서버에서 검증한다. (AT-11/12/23, BL-034/040) | | 풀스택·보안 |
| 보안 | 가상 테스트 계정·자료를 사용하여 입력·출력·전달 통제, 필수 공격 유형, 취약점 개선 및 동일 시나리오 재검증을 연계한다. (BL-040/041) | | 풀스택·보안·인프라 |

## 9. 주요 확인 사항

해줘는 개인 소유 업무와 독립 검토자 1명을 기준으로 하며, 원본·승인본·첨부의 접근 권한을 분리한다. 승인 시 보고서 버전과 전달 구성을 고정하고, 승인 이후 발송·외부 저장·후속 증빙을 독립적으로 처리한다. MVP는 PDF 출력 및 Gmail 전달, 웹·Slack·Discord 리마인드로 범위를 제한한다.

---

# 2. 서비스 코드 저장소 (README 양식)

## 1. 저장소 정보

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| 저장소 URL | [haejwo-fe](https://github.com/clockout-tf/haejwo-fe) · [haejwo-be](https://github.com/clockout-tf/haejwo-be) |
| 주요 브랜치 | `dev`(개발) / `main`(운영) — BE 브랜치 기준 |
| 팀원 및 담당 | FE: UI·브라우저·타입 / BE: API·도메인·DB·Job·외부 연동 |

## 2. 서비스 소개

해줘는 회의 녹음이나 업무 자료에서 보고서를 자동 생성·검수하고, 작성자가 수정한 보고서를 독립 검토자가 승인하면 지정 수신자에게 전달하는 업무 자동화 서비스다. 정기 보고와 증빙 기반 리마인드, 버전 관리 및 백업·복구를 제공한다.

## 3. 기술 스택 및 디렉터리 구조

| 구분 | 사용 기술 |
| --- | --- |
| 백엔드 | CPython 3.14.10, uv, FastAPI, SQLAlchemy, Alembic, Celery |
| 프론트엔드 | Node.js 26.13.1, npm 12.2.3, Next.js, React, TypeScript, Tailwind CSS, Axios, TanStack Query, Zustand |
| 데이터베이스 | PostgreSQL 18.7, Redis 8.2.11, Elasticsearch 9.5.7 (로컬 통합 구성), AWS S3 |
| AI 모델 | OpenAI `gpt-5.4-mini` 기본 모델, faster-whisper `large-v3-turbo` |

```text
frontend/                       # haejwo-fe를 배치하는 예시
├── app/                        # Next.js 페이지·레이아웃
├── src/features/               # 업무별 화면·로직
├── src/shared/                 # API, 공통 UI, 브라우저 및 설정
│   └── api/generated/          # OpenAPI 생성 타입
└── scripts/run_integrated.sh   # 기존 통합 실행 진입점
backend/                        # haejwo-be를 배치하는 예시
├── app/main.py                 # FastAPI 진입점
├── app/modules/                # 도메인 및 업무 처리
├── app/platform/               # DB·큐·저장소·관측
├── app/workers/                # 작업 실행 진입점
└── app/core/                   # 설정·공통 오류
```
## 4. 실행 방법

**① 사전 준비**

- Docker Engine 및 Docker Compose를 설치한다.
- FE·BE 저장소를 각 README에 정의된 경로에 배치하고 고정 런타임과 잠금 파일을 사용한다.
- 기본 통합 실행은 테스트 DB·Redis·Elasticsearch와 가상 계정을 사용한다. 실제 자격증명이나 업무 자료는 넣지 않는다.

**② 환경 변수**

| 변수명 | 설명 | 예시 값 |
| --- | --- | --- |
| `APP_ENV` | 실행 환경 | `test` (가상 환경), `production` (실환경) |
| `USE_TEST_ADAPTERS` | 모의 외부 어댑터 사용 | `true` (가상 환경), `false` (실환경) |
| `ORIGIN` | 브라우저 접근 출처 | `https://staging.example.test` (실환경 예시) |
| `COOKIE_SECURE` | HTTPS 세션 쿠키 사용 | `true` (실환경) |
| `GOOGLE_OAUTH_CLIENT_FILE` | Google 웹 OAuth JSON 경로 | `.local/google-oauth.json` 또는 `/run/secrets/google_oauth_client` |
| `GOOGLE_CLIENT_ID` | 파일 주입 방식의 대안으로 사용하는 Google OAuth Client ID | |
| `GOOGLE_CLIENT_SECRET` | 파일 주입 방식의 대안으로 사용하는 Google OAuth Secret | |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP 수집기 주소 | |

※ 실제 Secret은 저장소에 포함하지 않고 `.env.example`에는 예시 값만 기재한다. 실제 OAuth 구성은 [Google OAuth 설정](https://github.com/clockout-tf/haejwo-docs/blob/main/google-oauth-setup.md)을 따른다.

**③ 설치 및 실행**

```sh
# frontend 저장소에서 실행
sh scripts/run_integrated.sh
```

**④ 실행 확인**

```sh
HAEJWO_BASE_URL="https://staging.example.test"
curl -fsS "$HAEJWO_BASE_URL/api/v1/health"
```

정상 응답 예시(HTTP 200):

```json
{
  "data": {"status": "ok"},
  "request_id": "66666666-6666-4666-8666-666666666666",
  "server_time": "2026-12-01T01:00:00Z"
}
```

## 5. 서비스 사용 방법

`로그인 → 업무 시작·자료 입력 → AI 자동 생성 → 보고서 검토·수정 → 독립 승인 → 자동 전달 → 전달 결과 확인`

| 기능 | 사용 방법 | 화면 |
| --- | --- | --- |
| 문서 업로드 | 녹음·자동 수집·직접 입력을 선택한다. Google Docs 내보내기, DOCX, 텍스트 PDF, TXT를 지원한다. 파일당 50 MB, 보고서당 입력 자료 20개를 초기 상한으로 적용한다. | |
| 보고서 생성 요청 | 양식과 입력 자료를 지정하고 모든 선택 입력이 준비되면 자동 생성·검수 상태를 확인한다. | |
| 보고서 검토·승인 | 초안과 허용 근거를 확인하여 수정·정식 확정하고 독립 검토자에게 승인 또는 반려를 요청한다. | |
| 보고서 전달 | 승인된 PDF와 지정 수신자·채널을 기준으로 자동 전달하고 발송 접수·실패·불명확 결과를 확인한다. | |

- [ ] 역할에 맞는 화면이 표시되고, 승인되지 않은 보고서는 전달되지 않습니다.
- 테스트 계정:

## 6. 테스트 실행 방법

```sh

```

테스트 범위: 정상 업무 처리, 권한 오류, 승인 상태 오류, 동시성, Job 복구, 버전 및 데이터 보존, 외부 연동, 브라우저 E2E. 테스트 도구는 pytest, Vitest, Playwright, Ruff, Biome을 사용한다.

## 7. 합반 연계 정보

| 항목 | 내용 |
| --- | --- |
| API 명세서 위치 | Swagger UI (§3), 공유용 [OpenAPI](https://github.com/clockout-tf/haejwo-docs/blob/main/openapi.yaml) |
| 서비스 포트 | |
| 상태 확인 경로 | `/api/v1/health` |
| 테스트 계정·데이터 | 가상 계정·가상/비식별 자료·팀 내부 테스트 수신자 |

---

# 3. API 명세서

## 1. API 개요

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| Base URL | `/api/v1` |
| 인증 방식 | Google OAuth 2.0·OIDC, 서버 세션 쿠키, Origin·CSRF 검증 |
| 명세서 링크 | Swagger UI: |
| 문서 버전 | |
