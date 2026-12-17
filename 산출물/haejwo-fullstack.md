# 해줘 풀스택 산출물

2026-12-17 기준 · [요구사항](#1-서비스-요구사항-정의서) · [실행 및 시험](#2-서비스-코드-저장소-readme-양식) · [API](#3-api-명세서)

설계 기준은 docs, 로컬 실행 기준은 [FE 통합 스크립트](https://github.com/clockout-tf/haejwo-fe/blob/HEAD/scripts/run_integrated.sh)와 [BE README](https://github.com/clockout-tf/haejwo-be#readme)다.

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

아래는 회의록 예시에 적용한 조건이다. 실제 필수 항목은 선택한 양식 버전의 정의를 따른다.

| 보고서 항목 | 설명 | 작성 방식 | 필수 여부 |
| --- | --- | --- | --- |
| 업무 요약 | 보고 기간의 진행 내용과 원문·전사 근거 | AI 생성·작성자 수정 | 예시 필수 |
| 결정 사항 | 결정 내용 및 근거 | AI 추출·사람 확인 | 결정이 있을 때 |
| 후속 업무 | 담당자·기한·조치 및 증빙 조건 | AI 후보 생성·사람 확정 | 조치가 있을 때 |
| 확인 필요 | 불확실한 사실·충돌·근거 부족 후보 및 입력 실패 | AI 검수·사람 확인 | 미해결 항목이 있을 때 |

**보고서 양식 예시 화면 또는 샘플 보고서**
> **회의록 예시 · 가상 자료 · 2026-12-16**
>
> 업무 요약 — 배송 지연 문의 12건 중 9건을 처리했다. 근거는 상담 집계표 2행이다.
>
> 결정 사항 — 남은 3건은 고객별로 도착 예정일을 안내한다. 근거는 회의 전사 03분 12초다.
>
> 후속 업무 — 담당자 A가 12월 17일 16시까지 안내하고 발송 기록을 제출한다.
>
> 확인 필요 — 한 건은 운송장과 집계표의 예정일이 다르다. 담당자가 확인할 때까지 날짜를 확정하지 않는다.

양식별 MD 작성 기준·DOCX 원본과 반복 행 매핑은 [기능 명세 §2](https://github.com/clockout-tf/haejwo-docs/blob/main/feature-specification.md#2-반복-보고-업무와-양식)를 따른다. 주간 비고는 작성자가 입력하고 지출결의서 금액은 서버가 증빙 값으로 계산한다.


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
| 제외 | 팀 소유·소유권 이전·자동 이관·공동 편집·다단계 결재 | — | 회사 소유 업무의 담당자 재배정은 별도 지원 |
| 제외 | 화자 식별·전사 편집·AI 부분/전체 재생성·스캔 PDF OCR 사용자 기능 | — | 후속 확장 |
| 제외 | 추가 전달/출력 형식, 이메일·휴대폰·스마트워치 리마인드, AI 증빙 분석 및 증빙 원본 업로드 | — | MVP의 외부 효과 및 데이터 범위 제한 |

## 7. 서비스 구조 및 데이터 모델

**서비스 구조도**

```mermaid
flowchart LR
    U[브라우저] --> G[Gateway]
    G --> FE[Next.js 사용자 앱]
    G --> OP[Next.js 운영자 앱]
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

**개인 업무 중심 ERD**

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
| 인프라 | Docker 이미지, 환경 변수·실행 설정, OpenAPI 및 `/api/v1/health`를 제공하고 AWS CPU Kubernetes 배포와 자원·Ingress 설정에 연계한다. (BL-037/038) | 합의 기록 미확인 | 풀스택·인프라 |
| 인프라 | OpenTelemetry 및 요청·Job 상관 정보를 제공하고 Prometheus·Grafana·Alertmanager와 연계한다. (BL-039) | 합의 기록 미확인 | 풀스택·인프라 |
| 인프라 | 외부 API, TLS, 런타임 Secret, S3·KMS·IAM 및 안전한 백업·복구·삭제를 연계한다. (BL-038/039) | 합의 기록 미확인 | 풀스택·인프라·보안 |
| 보안 | 업무별 접근 통제, 자기 승인 금지, 승인본 고정 및 수신자별 공개 범위를 서버에서 검증한다. (AT-11/12/23, BL-034/040) | 합의 기록 미확인 | 풀스택·보안 |
| 보안 | 가상 테스트 계정·자료를 사용하여 입력·출력·전달 통제, 필수 공격 유형, 취약점 개선 및 동일 시나리오 재검증을 연계한다. (BL-040/041) | 합의 기록 미확인 | 풀스택·보안·인프라 |

## 9. 주요 확인 사항

개인 업무는 작성자와 독립 검토자 1명을 기준으로 한다. 회사 업무는 회사가 소유하며 실행 담당자 변경 후에도 회사 자료와 승인본을 보존한다. 담당자 재배정과 소유권 이전을 구분한다. [소유권 계약](https://github.com/clockout-tf/haejwo-docs/blob/main/reporting-ownership.md)을 따른다.

기밀 등급은 [상세 기능](https://github.com/clockout-tf/haejwo-docs/blob/main/feature-specification.md)에 따라 판정한다. 서비스 운영자는 L3 본문과 보호값을 열람할 수 없다. 승인 시 버전과 전달 구성을 고정한다. 발송·외부 저장·후속 증빙은 각각 결과를 확인한다.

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
├── apps/user/                  # 사용자·회사·팀 관리자 앱
├── apps/operator/              # 운영자 전용 앱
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
| `GOOGLE_CLIENT_ID` | 파일 주입 방식의 대안으로 사용하는 Google OAuth Client ID | example.apps.googleusercontent.com |
| `GOOGLE_CLIENT_SECRET` | 파일 주입 방식의 대안으로 사용하는 Google OAuth Secret | 비밀 저장소에서 주입 |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTLP 수집기 주소 | http://otel-collector:4317 (예시) |

※ 실제 Secret은 저장소에 포함하지 않고 `.env.example`에는 예시 값만 기재한다. 실제 OAuth 구성은 [Google OAuth 설정](https://github.com/clockout-tf/haejwo-docs/blob/main/google-oauth-setup.md)을 따른다.

**③ 설치 및 실행**

```sh
# frontend 저장소에서 실행
sh scripts/run_integrated.sh
```

**④ 실행 확인**

```sh
HAEJWO_BASE_URL="http://localhost:3000"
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
| 문서 업로드 | 녹음·자동 수집·직접 입력을 선택한다. Google Docs 내보내기, DOCX, 텍스트 PDF, TXT를 지원한다. 파일당 50 MB, 보고서당 입력 자료 20개를 초기 상한으로 적용한다. | 업무 시작 → 자료 선택 |
| 보고서 생성 요청 | 양식과 입력 자료를 지정하고 모든 선택 입력이 준비되면 자동 생성·검수 상태를 확인한다. | 작성 진행 상태 |
| 보고서 검토·승인 | 초안과 허용 근거를 확인하여 수정·정식 확정하고 독립 검토자에게 승인 또는 반려를 요청한다. | 작성자 편집 → 검토자 검토 상세 |
| 보고서 전달 | 승인된 PDF와 지정 수신자·채널을 기준으로 자동 전달하고 발송 접수·실패·불명확 결과를 확인한다. | 승인본 → 전달 이력 |

시험 절차 — 가상 계정 메뉴에서 작성자 A와 독립 검토자 B를 서로 다른 브라우저 프로필로 열고 수신자 C를 지정한다. 화면 열은 기능 위치를 설명한다. 실제 캡처는 포함하지 않았다.

| 시험 | 조작 | 통과 기준 |
|---|---|---|
| 입력 실패 | 선택 자료 중 하나의 추출을 실패시킨다 | 누락된 채 자동 생성하지 않고 실패 원인을 표시한다 |
| 자기 승인 | A가 본인 보고서 승인을 시도한다 | 서버가 거절하며 전달 이력이 생기지 않는다 |
| 반려 | B가 반려한 뒤 A가 수정하고 새 버전을 확정한다 | 이전 요청으로 승인할 수 없다 |
| 정상 승인 | B가 최신본을 승인한다 | 고정된 승인본과 지정 수신자별 전달 결과가 연결된다 |
| 수신 확인 | C가 승인본을 열고 수신 확인한다 | 발송 접수와 본인 확인을 별도로 조회한다 |

위 표는 인수 기준이다. 실행 결과는 대상 커밋과 CI 링크로 별도 기록한다.


## 6. 테스트 실행 방법

```sh
# 동일 상위 경로에 frontend와 backend를 둔 뒤 frontend 루트에서 실행
set -e
node scripts/verify-app-isolation.mjs
for app in user operator; do
  (cd "apps/$app" && npm ci && npm run verify:deps && npm run check && npm run typecheck && npm run test && npm run build)
done
(cd ../backend && python3 scripts/run_isolated_tests.py)
sh scripts/run_isolated_e2e.sh --isolated
```

테스트 범위: 정상 업무 처리, 권한 오류, 승인 상태 오류, 동시성, Job 복구, 버전 및 데이터 보존, 외부 연동, 브라우저 E2E. 테스트 도구는 pytest, Vitest, Playwright, Ruff, Biome을 사용한다.

## 7. 합반 연계 정보

| 항목 | 내용 |
| --- | --- |
| API 명세서 위치 | 로컬 Swagger UI (제3부), 공유용 [OpenAPI](https://github.com/clockout-tf/haejwo-docs/blob/main/openapi.yaml) |
| 서비스 포트 | 통합 사용자 3000 · 운영자 3150 · BE 8000 / 운영자 단독 개발 3151 |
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
| 명세서 링크 | [로컬 Swagger UI](http://localhost:8000/docs) · [공유 계약](https://github.com/clockout-tf/haejwo-docs/blob/main/openapi.yaml) · [상세 설명](https://github.com/clockout-tf/haejwo-docs/blob/main/api.md) |
| 문서 버전 | OpenAPI 3.1.0 · 계약 1.15.1 · 2026-12-17 대조 |

## 2. 승인과 전달 예시

1. 배정된 검토자가 `GET /review-requests/{review_id}`로 검토 대상과 고정 구성을 확인한다.
2. 세션과 허용 Origin을 유지하고 `X-CSRF-Token`, `Idempotency-Key`를 포함해 아래 요청을 전송한다. 값은 예시이며 실제 검토한 버전과 해시를 사용한다.
3. 201 응답에서 승인 ID를 얻어 `GET /approvals/{approval_id}/delivery`로 발송 결과를 확인한다. 발송 결과가 불명확하면 중복 발송 전에 기존 이력을 확인한다.

```http
POST /api/v1/review-requests/{review_id}/approve HTTP/1.1
Content-Type: application/json
X-CSRF-Token: <세션 토큰>
Idempotency-Key: <요청 키>

{
  "expected_revision_id": "11111111-1111-4111-8111-111111111111",
  "expected_config_digest": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
}
```

계정이 바뀌면 세션을 확인한다. 권한 거절 시 배정과 접근 범위를 확인한다. 미확정 편집이 있으면 작성자가 확정하거나 취소할 때까지 기다린다. 버전이나 출력이 다르면 최신본을 다시 검토한다. 장애 문의에는 요청 ID와 발생 시각을 기록하고 원문과 토큰은 제외한다.

## 3. 전체 API 목록

경로 182개 · 작업 204개. 공통 접두사는 `/api/v1`이다. 본문과 성공 응답은 대표 스키마를 표시한다. 쿼리·헤더·세부 오류는 OpenAPI에서 경로와 메서드로 확인한다. 구현 및 배포 여부는 실행 환경에서 별도 확인한다.

### 기타

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| GET /me/nickname | getMyNickname | 계약 참조 | — | 200 Nickname | 401, 404 |
| PUT /me/nickname | updateMyNickname | 계약 참조 | NicknameInput | 200 Nickname | 401, 403, 409, 422 |
| GET /reviewers/lookup | lookupReviewer | 계약 참조 | — | 200 ReviewerLookup | 401, 404, 409, 422, 429, 503 |
| GET /templates/mine | listMyTemplates | 계약 참조 | — | 200 TemplateList | 401, 422 |
| POST /templates/mine | createMyTemplate | 계약 참조 | TemplateUpload | 200 PersonalTemplate | 401, 413, 404, 409, 422 |
| POST /templates/mine/{template_id}/versions | createMyTemplateVersion | 계약 참조 | TemplateUpload | 200 PersonalTemplate | 400, 401, 403, 404, 409, 413, 422, 503 |
| PATCH /templates/mine/{template_id} | setMyTemplateEnabled | 계약 참조 | TemplateEnabled | 200 PersonalTemplate | 401, 404, 409, 422 |
| POST /support/tickets | createSupportTicket | 계약 참조 | SupportInput | 200 SupportTicket | 401, 403, 404, 409, 413, 422 |
| GET /support/tickets | listSupportTickets | 계약 참조 | — | 200 SupportList | 401, 422 |
| GET /support/tickets/{ticket_id} | getSupportTicket | 계약 참조 | — | 200 SupportTicket | 401, 404, 409, 422 |
| GET /ops/support/tickets | listOpsSupportTickets | 계약 참조 | — | 200 SupportList | 401, 403, 404, 409, 422 |
| GET /ops/support/tickets/{ticket_id} | getOpsSupportTicket | 계약 참조 | — | 200 OpsSupportTicket | 401, 403, 404, 409, 422 |
| POST /ops/support/tickets/{ticket_id}/replies | createOpsSupportReply | 계약 참조 | SupportReplyInput | 200 SupportReply | 401, 503, 403, 404, 409, 422 |
| POST /ops/auth/google/start | startOpsGoogleLogin | 계약 참조 | — | 200 Redirect | 401, 404, 409, 422 |
| GET /ops/auth/google/callback | completeOpsGoogleLogin | 계약 참조 | — | 303 — | — |
| POST /ops/auth/logout | logoutOps | 계약 참조 | — | 200 Empty | 401, 403 |
| GET /template-registrations | listTemplateRegistrations | 계약 참조 | — | 200 TemplateRegistrationList | 401, 403, 404, 422, 500, 503 |
| POST /template-registrations | createTemplateRegistration | 계약 참조 | RegistrationCreate | 201 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /template-registrations/{registration_id} | getTemplateRegistration | 계약 참조 | — | 200 Registration | 401, 403, 404, 422, 500, 503 |
| PATCH /template-registrations/{registration_id} | updateTemplateRegistration | 계약 참조 | RegistrationUpdate | 200 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /template-registrations/{registration_id}/analyze | retryTemplateAnalysis | 계약 참조 | ExpectedRevision | 202 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /template-registrations/{registration_id}/validate | validateTemplateRegistration | 계약 참조 | RegistrationValidate | 202 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /template-registrations/{registration_id}/cancel | cancelTemplateRegistration | 계약 참조 | ExpectedRevision | 200 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /template-registrations/{registration_id}/activate | activateTemplateRegistration | 계약 참조 | RegistrationActivate | 201 TemplateVersionSummary | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /reports/{report_id}/finalize | finalizePersonalReport | 계약 참조 | PersonalFinalizeInput | 201 PersonalFinalization | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /templates/from-revision | forkTemplateFromRevision | 계약 참조 | RevisionForkInput | 201 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /companies/mine | listMyCompanies | 계약 참조 | — | 200 MyCompanyList | 401, 403, 404, 422, 500, 503 |
| GET /ops/companies | listOpsCompanies | 계약 참조 | — | 200 CompanyList | 401, 403, 404, 422, 500, 503 |
| POST /ops/companies | createOpsCompany | 계약 참조 | CompanyCreate | 201 Company | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /ops/companies/{company_id}/members | listOpsCompanyMembers | 계약 참조 | — | 200 CompanyMemberList | 401, 403, 404, 422, 500, 503 |
| PUT /ops/companies/{company_id}/members/{user_id} | setOpsCompanyMembership | 계약 참조 | CompanyMembershipSet | 200 CompanyMember | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /ops/companies/{company_id}/recover-admin | recoverCompanyAdmin | 계약 참조 | CompanyMemberRecovery | 200 Company | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /ops/companies/{company_id}/retire-preview | previewOpsCompanyRetirement | 계약 참조 | ExpectedRevision | 200 CompanyRetirePreview | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /ops/companies/{company_id}/retire | retireOpsCompany | 계약 참조 | CompanyRetireConfirm | 202 CompanyPurge | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /ops/companies/{company_id}/purge/{purge_id} | getCompanyPurge | 계약 참조 | — | 200 CompanyPurge | 401, 403, 404, 422, 500, 503 |
| GET /admin/companies/{company_id}/members | listCompanyMembers | 계약 참조 | — | 200 CompanyMemberList | 401, 403, 404, 422, 500, 503 |
| POST /admin/companies/{company_id}/members/lookup | lookupCompanyMember | 계약 참조 | CompanyLookupInput | 200 CompanyLookupResult | 401, 403, 404, 409, 413, 422, 500, 503, 429 |
| PUT /admin/companies/{company_id}/members/{user_id} | setCompanyMembership | 계약 참조 | CompanyMembershipSet | 200 CompanyMember | 401, 403, 404, 409, 413, 422, 500, 503 |
| PATCH /admin/companies/{company_id} | renameCompany | 계약 참조 | CompanyRename | 200 Company | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /admin/companies/{company_id}/teams | listCompanyTeams | 계약 참조 | — | 200 CompanyTeamList | 401, 403, 404, 422, 500, 503 |
| POST /admin/companies/{company_id}/teams | createCompanyTeam | 계약 참조 | CompanyTeamCreate | 201 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/teams/attach | attachCompanyTeam | 계약 참조 | CompanyTeamAttach | 200 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| PUT /admin/companies/{company_id}/teams/{org_id}/members/{user_id} | setCompanyTeamMembership | 계약 참조 | TeamMembershipSet | 200 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/teams/{org_id}/retire | retireCompanyTeam | 계약 참조 | CompanyTeamRetire | 200 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /admin/companies/{company_id}/work-summary | getCompanyWorkSummary | 계약 참조 | — | 200 CompanyWorkSummary | 401, 403, 404, 422, 500, 503 |
| GET /admin/companies/{company_id}/workflows | listCompanyWorkflows | 계약 참조 | — | 200 CompanyWorkItemList | 401, 403, 404, 422, 500, 503 |
| GET /admin/companies/{company_id}/usage | getCompanyUsage | 계약 참조 | — | 200 CompanyUsage | 401, 403, 404, 422, 500, 503 |
| GET /ops/companies/{company_id}/usage | getOpsCompanyUsage | 계약 참조 | — | 200 CompanyUsage | 401, 403, 404, 422, 500, 503 |
| GET /companies/{company_id}/assets | listCompanyAssets | 계약 참조 | — | 200 CompanyAssetList | 401, 403, 404, 422, 500, 503 |
| POST /admin/companies/{company_id}/documents | importCompanyDocument | 계약 참조 | CompanyDocumentImport | 201 CompanyDocumentResult | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/documents/copy | copyDocumentToCompany | 계약 참조 | CompanyCopyInput | 201 CompanyDocumentResult | 401, 403, 404, 409, 413, 422, 500, 503 |
| GET /admin/companies/{company_id}/grants | listCompanyGrants | 계약 참조 | — | 200 CompanyGrantList | 401, 403, 404, 422, 500, 503 |
| PUT /admin/companies/{company_id}/grants | setCompanyGrant | 계약 참조 | CompanyGrantSet | 200 CompanyGrant | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/workflows/{workflow_id}/reassign | reassignCompanyWorkflow | 계약 참조 | ReassignInput | 200 CompanyWorkItem | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/schedules/{schedule_id}/reassign | reassignCompanySchedule | 계약 참조 | CompanyScheduleReassign | 200 CompanyScheduleSummary | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/assets/delete-preview | previewCompanyAssetDelete | 계약 참조 | CompanyAssetRef | 200 CompanyAssetDeletePreview | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /admin/companies/{company_id}/assets/delete | deleteCompanyAsset | 계약 참조 | CompanyAssetDeleteConfirm | 202 CompanyAssetDeletion | 401, 403, 404, 409, 413, 422, 500, 503 |
| PATCH /admin/companies/{company_id}/templates/{template_id} | setCompanyTemplateEnabled | 계약 참조 | TemplateVersionEnable | 200 TemplateVersionSummary | 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /backups/import-v2 | importOwnerBackup | 계약 참조 | OwnerBackupImport | 201 OwnerBackupResult | 401, 403, 404, 409, 413, 422, 500, 503 |

### 인증·설정

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| POST /auth/google/start | Google 로그인 시작 | 공개 | LoginStart | 200 Redirect | 400, 422, 500, 413, 503 |
| GET /auth/google/callback | Google 로그인 완료 | 공개 | — | 303 — | 400, 403, 422, 500, 502, 503, 504 |
| POST /auth/logout | 로그아웃 | 가입자 | Empty | 200 — | 400, 401, 403, 422, 500, 413 |
| GET /me | 현재 계정 조회 | 가입자 | — | 200 User | 401, 403, 500 |
| GET /integrations | 외부 연동 목록 조회 | 본인 | — | 200 IntegrationList | 400, 401, 403, 422, 500 |
| POST /integrations/{integration_id}/disconnect | 외부 연동 해제 | 소유자 | DisconnectInput | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /settings | 개인 설정 조회 | 본인 | — | 200 — | 401, 403, 500 |
| PATCH /settings | 개인 설정 변경 | 본인 | SettingsPatch | 200 — | 400, 401, 403, 409, 422, 500, 413 |
| PUT /settings/guide-progress | 가이드 진행 저장 | 본인 | GuideProgress | 200 GuideProgress | 400, 401, 403, 409, 422, 500, 413 |
| GET /settings/absences | 부재 기간 목록 조회 | 본인 | — | 200 AbsenceList | 400, 401, 403, 422, 500 |
| POST /settings/absences | 부재 기간 등록 | 본인 | AbsenceInput | 201 Absence | 400, 401, 403, 409, 422, 500, 413 |
| PATCH /settings/absences/{absence_id} | 부재 기간 변경 | 본인 | AbsenceInput | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| DELETE /settings/absences/{absence_id} | 부재 기간 삭제 | 본인 | — | 200 — | 400, 401, 403, 404, 409, 422, 500 |
| GET /sources | 입력·저장 위치 조회 | 본인 | — | 200 SourceList | 400, 401, 403, 422, 500 |
| POST /sources | 입력·저장 위치 등록 | 본인 | SourceInput | 201 Source | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /sources/{source_id}/disconnect | 입력·저장 위치 해제 | 소유자 | DisconnectInput | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /channels | 알림 목적지 조회 | 본인 | — | 200 ChannelList | 400, 401, 403, 422, 500 |
| POST /channels | 알림 목적지 연결 | 본인 | ChannelInput | 201 Channel | 400, 401, 403, 404, 409, 422, 429, 500, 502, 503, 504, 413 |
| DELETE /channels/{channel_id} | 알림 목적지 해제 | 본인 | — | 200 — | 400, 401, 403, 404, 409, 422, 500 |
| GET /templates/{template_id} | 보고서 양식 조회 | 가입자 | — | 200 Template | 400, 401, 403, 404, 422, 500 |
| POST /integrations/channel/start | 외부 알림 채널 인증 시작 | 본인 | ChannelConnectionInput | 200 — | 400, 401, 403, 409, 422, 429, 500, 502, 503, 504, 413 |
| POST /integrations/channel/complete | 외부 알림 채널 인증 완료 | 본인 | ChannelConnectionCallback | 200 — | 400, 401, 403, 409, 422, 429, 500, 502, 503, 504, 413 |

### 업무·예약

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| GET /dashboard | 통합 메인 조회 | 가입자 | — | 200 Dashboard | 401, 403, 500 |
| GET /workflows | 업무 전체 이력 조회 | 본인/허용 역할 | — | 200 WorkflowList | 400, 401, 403, 422, 500 |
| POST /workflows | 즉시 작성 업무 시작 | 작성자 | StartInput | 201 StartResult | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /workflows/{workflow_id} | 업무 상세 조회 | 허용 역할 | — | 200 Workflow | 400, 401, 403, 404, 422, 500 |
| GET /workflows/{workflow_id}/runs | 업무별 작성 실행 이력 조회 | 허용 역할 | — | 200 RunList | 400, 401, 403, 404, 422, 500 |
| GET /runs/{run_id} | 작성 실행 상태 조회 | 허용 역할 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| POST /runs/{run_id}/resume | 회사 업무 명시 재개 | 계약 참조 | ResumeRunInput | 200 — | 400, 401, 403, 404, 409, 413, 422, 500 |
| POST /runs/{run_id}/end | 미승인 작성 실행 종료 | 작성자 | Empty | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /runs/{run_id}/jobs | 작성 실행의 서버 작업 조회 | 작성자/허용 역할 | — | 200 JobList | 400, 401, 403, 404, 422, 500 |
| GET /jobs/{job_id} | 서버 작업 상태 조회 | 허용 역할 | — | 200 Job | 400, 401, 403, 404, 422, 500 |
| POST /jobs/{job_id}/retry | 실패 작업 재시도 | 해당 작업 해결 권한 | RetryInput | 202 — | 400, 401, 403, 404, 409, 422, 500, 503, 413 |
| GET /schedules | 정기 보고 일정 조회 | 본인 | — | 200 ScheduleList | 400, 401, 403, 422, 500 |
| POST /schedules | 정기 보고 일정 등록 | 본인 | ScheduleInput | 201 Schedule | 400, 401, 403, 404, 409, 422, 500, 413 |
| PATCH /schedules/{schedule_id} | 정기 보고 일정 변경 | 소유자 | SchedulePatch | 200 Schedule | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /schedules/{schedule_id}/occurrences | 예약 실행 회차 조회 | 소유자 | — | 200 OccurrenceList | 400, 401, 403, 404, 422, 500 |
| POST /occurrences/{occurrence_id}/cancel | 미실행 회차 취소 | 소유자 | Empty | 200 Occurrence | 400, 401, 403, 404, 409, 422, 500, 413 |

### 자료·음성·PC

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| POST /uploads | 파일 업로드 용량 예약 | 가입자 | UploadInput | 201 Upload | 400, 401, 403, 404, 409, 413, 422, 500 |
| PUT /uploads/{upload_id}/content | 예약 파일 바이트 전송 | 예약 소유자 | string | 200 Upload | 400, 401, 403, 404, 409, 413, 422, 500 |
| DELETE /uploads/{upload_id} | 미사용 업로드 예약 해제 | 예약 소유자 | — | 200 — | 400, 401, 403, 404, 409, 422, 500 |
| GET /runs/{run_id}/inputs | 선택 입력 자료 상태 조회 | 작성자/허용 검토자 | — | 200 InputList | 400, 401, 403, 404, 422, 500 |
| POST /runs/{run_id}/inputs | 실제 입력 대상 등록 | 작성자 | InputSelection | 201 InputItem | 400, 401, 403, 404, 409, 413, 422, 500 |
| POST /inputs/{input_id}/upload | 업로드 파일을 입력에 연결 | 작성자 | UploadLink | 202 InputItem | 400, 401, 403, 404, 409, 413, 422, 500 |
| POST /inputs/{input_id}/actions | 입력 재확보 또는 제외 | 작성자 | InputAction | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /runs/{run_id}/input-selection/complete | 입력 선택 종료 | 작성자 | SelectionClosed | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /documents | 원본 문서 검색·조회 | 허용 역할 | — | 200 DocumentList | 400, 401, 403, 422, 500 |
| PATCH /documents/{document_id}/tracking | 중요 원본 변경 추적 설정 | 작성자 | TrackInput | 200 Document | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /documents/{document_id}/versions | 원본 버전 목록 조회 | 허용 역할 | — | 200 DocumentVersionList | 400, 401, 403, 404, 422, 500 |
| GET /documents/{document_id}/diff | 원본 버전 비교 | 허용 역할 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| POST /documents/{document_id}/restore | 과거 원본 내부 복원 | 작성자 | RestoreInput | 201 DocumentVersion | 400, 401, 403, 404, 409, 413, 422, 500 |
| GET /files/{file_ref_id} | 허용된 파일 다운로드 | 허용 역할 | — | 200 string | 400, 401, 403, 404, 409, 422, 500 |
| POST /devices/heartbeat | 등록 기기 활성 신호 | 본인 기기 | DeviceInput | 200 Device | 400, 401, 403, 404, 422, 500, 413 |
| GET /devices/{device_id}/commands | PC 파일 요청 조회 | 본인 기기 | — | 200 PcCommandList | 400, 401, 403, 404, 422, 500 |
| POST /pc-commands/{command_id}/claim | PC 파일 조작 실행권 확보 | 본인 기기 | PcClaim | 200 PcClaimResult | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /pc-commands/{command_id}/result | PC 파일 조작 결과 제출 | 본인 기기 | PcResult | 200 PcCommand | 400, 401, 403, 404, 409, 413, 422, 500 |
| POST /runs/{run_id}/recordings | 녹음 시작 등록 | 작성자 | RecordingInput | 201 Recording | 400, 401, 403, 404, 409, 413, 422, 500 |
| PUT /recordings/{recording_id}/chunks/{seq} | 녹음 조각 전송 | 작성자 | ChunkInput | 200 — | 400, 401, 403, 404, 409, 413, 422, 500 |
| GET /recordings/{recording_id} | 녹음 수신 상태 조회 | 작성자 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| POST /recordings/{recording_id}/finish | 녹음 종료 및 전사 등록 | 작성자 | FinishRecording | 202 Recording | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /recordings/{recording_id}/interrupt | 녹음 중단 기록 | 작성자 | Empty | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /transcripts/{transcript_id} | 읽기 전용 전사 조회 | 권한 있는 작성자/검토자 | — | 200 Transcript | 400, 401, 403, 404, 422, 500 |
| POST /inputs/{input_id}/failure | 실제 입력 실패 기록 | 작성자 | InputFailure | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |

### 보고서·검토

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| GET /reports/{report_id} | 보고서 정보 조회 | 작성자/배정 검토자 | — | 200 Report | 400, 401, 403, 404, 422, 500 |
| GET /reports/{report_id}/revisions | 보고서 정식 버전 목록 | 허용 역할 | — | 200 RevisionList | 400, 401, 403, 404, 422, 500 |
| GET /report-revisions/{revision_id} | 정식 보고서 버전 조회 | 허용 역할 | — | 200 Revision | 400, 401, 403, 404, 422, 500 |
| GET /reports/{report_id}/diff | 보고서 버전 비교 | 허용 역할 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| POST /reports/{report_id}/restore | 보고서 내부 복원 | 작성자 | RestoreInput | 201 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /reports/{report_id}/edits | 보고서 편집 시작 | 작성자 | EditStart | 201 EditSession | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /edits/{edit_id} | 편집 상태·임시 내용 조회 | 작성자 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| PUT /edits/{edit_id}/draft | 편집 임시 저장 | 작성자 | DraftInput | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /edits/{edit_id}/heartbeat | 편집 중 신호 갱신 | 작성자 | EditHeartbeat | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /edits/{edit_id}/commit | 편집 내용 정식 확정 | 작성자 | DraftCommit | 201 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /edits/{edit_id}/choice | 승인 선행 후 작성자 선택 | 작성자 | EditChoice | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /edits/{edit_id}/cancel | 임시 편집 취소 | 작성자 | DraftCommit | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /report-revisions/{revision_id}/checks | AI 검수 결과 조회 | 권한 있는 작성자/검토자 | — | 200 CheckList | 400, 401, 403, 404, 409, 422, 500 |
| POST /reports/{report_id}/rechecks | 필요 항목 AI 재검수 | 작성자 | CheckInput | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /report-revisions/{revision_id}/outputs | 승인용 출력물 준비 | 작성자 | OutputRequest | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /report-revisions/{revision_id}/outputs | 대상별 출력물 조회 | 작성자/배정 검토자 | — | 200 OutputList | 400, 401, 403, 404, 422, 500 |
| PUT /reports/{report_id}/reviewer | 독립 보고서 검토자 배정 | 작성자 | ReviewerInput | 200 ReviewerAssignment | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /reports/{report_id}/review-requests | 고정 출력물 검토 요청 | 작성자 | ReviewCreate | 201 ReviewSummary | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /review-requests | 검토 요청 목록 조회 | 배정 검토자/작성자 | — | 200 ReviewList | 400, 401, 403, 422, 500 |
| GET /review-requests/{review_id} | 검토 상세·판정 이력 조회 | 배정 검토자/작성자 | — | 200 ReviewDetail | 400, 401, 403, 404, 422, 500 |
| POST /review-requests/{review_id}/approve | 보고서 승인 | 독립 검토자 | ReviewApprove | 201 Approval | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /review-requests/{review_id}/reject | 보고서 반려 | 독립 검토자 | ReviewReject | 200 ReviewSummary | 400, 401, 403, 404, 409, 422, 500, 413 |

### 전달·증빙·알림

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| GET /reports/{report_id}/approvals | 승인 이력 조회 | 작성자/허용 검토자 | — | 200 ApprovalList | 400, 401, 403, 404, 422, 500 |
| GET /approvals/{approval_id}/delivery | 승인본 전달·저장 결과 조회 | 작성자/허용 검토자 | — | 200 DeliverySummary | 400, 401, 403, 404, 422, 500 |
| POST /jobs/{job_id}/reconcile | 불명확한 외부 결과 대조 | 해당 작업 해결 권한 | UnknownResolution | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /received-reports | 수신 보고서 목록 조회 | 가입 당시 전달 대상 | — | 200 ReceivedList | 400, 401, 403, 422, 500 |
| GET /received-reports/{recipient_id} | 수신 보고서 열람 | 해당 수신자 | — | 200 ReceivedReport | 400, 401, 403, 404, 422, 500 |
| POST /received-reports/{recipient_id}/view | 서비스 열람 기록 | 해당 수신자 | Empty | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /received-reports/{recipient_id}/confirm | 전달 건 수신 확인 | 해당 수신자 | Empty | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /evidence-tasks | 배정 증빙 목록 조회 | 담당자/독립 판정자 | — | 200 EvidenceList | 400, 401, 403, 422, 500 |
| GET /evidence-tasks/{task_id} | 증빙 조건·상태 조회 | 허용 역할 | — | 200 EvidenceTask | 400, 401, 403, 404, 422, 500 |
| GET /evidence-tasks/{task_id}/submissions | 증빙 제출 기록 조회 | 허용 역할 | — | 200 EvidenceSubmissionList | 400, 401, 403, 404, 422, 500 |
| POST /evidence-tasks/{task_id}/submissions | 링크·설명·값 증빙 제출 | 배정 담당자 | EvidenceSubmit | 201 EvidenceSubmission | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /evidence-tasks/{task_id}/decisions | 독립 증빙 판정 | 독립 증빙 판정자 | EvidenceJudge | 201 EvidenceDecision | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /requests | 사용자 요청 목록 조회 | 본인 | — | 200 RequestList | 400, 401, 403, 422, 500 |
| GET /requests/{request_id} | 요청 상세·완료 조건 조회 | 본인 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| GET /confirmations | 본인 확인 기록 조회 | 본인 | — | 200 — | 400, 401, 403, 422, 500 |
| POST /confirmations/{confirmation_id}/correction-requests | 확인 기록 정정 요청 | 본인 | CorrectionInput | 202 CorrectionRequest | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /requests/{request_id}/acknowledge | 일반 알림 명시 확인 | 본인 대상 사용자 | Empty | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /workflows/{workflow_id}/notification-preferences | 본인 업무별 알림 간격 조회 | 업무 접근 권한 있는 본인 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| PATCH /workflows/{workflow_id}/notification-preferences | 본인 업무별 알림 간격 변경 | 업무 접근 권한 있는 본인 | WorkflowNotificationPreferencePatch | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |

### 관리자

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| POST /admin/organizations/{org_id}/members/lookup | 팀 관리자의 정확한 이메일 가입자 조회 | 계약 참조 | TeamMemberLookupInput | 200 TeamMemberLookupResponse | 401, 403, 404, 413, 422, 429, 500, 503 |
| PUT /admin/organizations/{org_id}/members/{user_id} | 팀 관리자의 일반 멤버 등록 | 계약 참조 | TeamMemberAddInput | 200 TeamMemberLookupResponse | 401, 403, 404, 409, 413, 422, 500 |
| GET /admin/organizations/{org_id}/members | 팀 관리 대상 구성원 조회 | 해당 팀의 활성 팀 관리자. 활성 팀원의 표시 이름과 전체 알림 제외 상태만 반환한다. | — | 200 AdminTeamMemberList | 400, 401, 404, 422, 500 |
| GET /admin/organizations/{org_id}/users/{user_id}/absences | 팀 구성원 부재 기간 조회 | 해당 팀의 활성 팀 관리자. 현재 팀에 속한 활성 사용자의 부재 기간만 반환하며 사유와 의료 정보는 수집하지 않는다. | — | 200 AbsenceList | 400, 401, 404, 422, 500 |
| GET /admin/organizations/{org_id}/confirmations | 조직 확인 현황 조회 | 팀 관리자 | — | 200 — | 400, 401, 403, 404, 422, 500 |
| POST /admin/organizations/{org_id}/alert-exclusions | 사용자 전체 알림 제외 설정 | 팀 관리자 | AdminExclude | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| PATCH /admin/organizations/{org_id}/users/{user_id}/absences/{absence_id} | 조직 사용자 부재 정정 | 팀 관리자 | AbsenceInput | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /admin/organizations/{org_id}/confirmations/{confirmation_id}/decisions | 관리자 확인 기록 정정 | 팀 관리자 | CorrectionDecision | 200 Confirmation | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /admin/organizations/{org_id}/dictionaries | 팀 단어집 목록 조회 | 팀 관리자 | — | 200 DictionaryList | 400, 401, 403, 404, 422, 500 |
| POST /admin/organizations/{org_id}/dictionaries | 팀 단어집 등록 | 팀 관리자 | DictionaryInput | 201 Dictionary | 400, 401, 403, 404, 409, 422, 500, 413 |
| PUT /admin/organizations/{org_id}/dictionaries/{dictionary_id} | 팀 단어집 변경 | 팀 관리자 | DictionaryInput | 200 Dictionary | 400, 401, 403, 404, 409, 422, 500, 413 |

### 백업·삭제

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| POST /report-revisions/{revision_id}/backups | 복구용 백업 준비 | 작성자 | Empty | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /report-revisions/{revision_id}/backups | 복구용 백업 목록 조회 | 작성자 | — | 200 BackupList | 400, 401, 403, 404, 422, 500 |
| GET /backups/{backup_id} | 복구용 백업 상세 조회 | 권한 있는 소유자 | — | 200 BackupPackage | 400, 401, 403, 404, 422, 500 |
| POST /backups/imports | 외부 백업 재등록 | 작성자 | BackupImport | 200 BackupImportResult | 400, 401, 403, 404, 409, 413, 422, 500, 503 |
| POST /backup-checks | 외부 백업 확인 작업 등록 | 작성자 | BackupCheckInput | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /report-revisions/{revision_id}/backup-checks | 외부 백업 확인 결과 조회 | 작성자 | — | 200 BackupCheckList | 400, 401, 403, 404, 422, 500 |
| POST /requests/{request_id}/acknowledge-deletion | 예정 삭제 확인 | 본인 | Empty | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /deletions/preview | 삭제 영향 범위 조회 | 소유자 | DeletePreviewInput | 200 DeleteImpact | 400, 401, 403, 404, 409, 422, 500, 413 |
| POST /deletions/{deletion_id}/confirm | 삭제 최종 확인 | 소유자 | DeleteConfirm | 202 — | 400, 401, 403, 404, 409, 422, 500, 413 |
| GET /deletions/{deletion_id} | 삭제 작업 상태 조회 | 허용 소유자 | — | 200 Deletion | 400, 401, 403, 404, 422, 500 |
| POST /deletions/{deletion_id}/teams/{org_id}/backup | 팀 백업 다운로드 | 탈퇴 미리보기에 포함된 마지막 팀 관리자 | TeamBackupExport | 200 string | 401, 403, 404, 409, 413, 422, 500 |
| POST /report-revisions/{revision_id}/backup-preservation | 버전별 PDF 단독 보존 선택 | 소유 작성자 | BackupPreservationInput | 200 — | 400, 401, 403, 404, 409, 422, 500, 413 |

### 공통 상태

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| GET /sync | 서버 최신 상태 동기화 | 가입자 | — | 200 SyncState | 401, 403, 500 |
| GET /events | 서버 상태 변경 이벤트 수신 | 가입자 | — | 200 string | 400, 401, 403, 422, 429, 500, 503 |
| GET /health | 서비스 최소 상태 확인 | 공개 최소 상태 | — | 200 Health | 500, 503 |

### 서비스 운영 관리

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| GET /ops/teams | 팀 목록 조회 | 활성 세션과 독립 서비스 관리자 grant. UC-07-02, AT-38. 활성/제거 팀의 이름·상태·구성원 수·관리자 수·revision만 제공. 커서 기본 20, 최대 100. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다. | — | 200 OpsTeamList | 401, 403, 422, 500 |
| POST /ops/teams | 팀 등록 | 활성 세션과 독립 서비스 관리자 grant. UC-07-03, AT-38. 초기 관리자 UUID의 활성 가입·자기 권한 변경 금지 확인. 팀과 첫 관리자 소속을 같은 TX에서 생성. 이름은 중복 허용; 식별은 UUID. 멱등키 재사용은 현재 권한 재검사 후 동일 결과. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다. | OpsTeamCreate | 201 OpsTeam | 400, 401, 403, 409, 413, 422, 500, 404 |
| POST /ops/teams/{org_id}/retire | 팀 제거 | 활성 세션과 독립 서비스 관리자 grant. UC-07-03, AT-38/39. expected_revision과 active 상태를 검사한다. 팀을 retired로 변경하고 모든 소속/팀 권한을 해제하며 영향 사용자 state_version을 증가시킨다. 기본 90일 보존으로 purge_due_at을 설정하고 team_purge_tasks를 등록한다. 기존 개인 업무·독립 공유·승인 권한은 유지한다. 동일 키 재시도는 기존 확정 결과, 새 키로 이미 제거된 팀은 409다. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다. | OpsTeamRetire | 200 OpsTeam | 400, 401, 403, 409, 413, 422, 500, 404 |
| PUT /ops/teams/{org_id}/members/{user_id} | 팀 구성원·팀 관리자 변경 | 활성 세션과 독립 서비스 관리자 grant. UC-07-03, AT-38/39. 활성 팀, 활성 가입자, expected_revision/expected_state, 자기 소속 변경 금지. 일반 소속 변경으로 마지막 활성 관리자를 제거하거나 강등할 수 없다. 성공 시 팀 revision 및 대상 state_version 증가; no-op은 revision 유지. 사용자 전역 목록은 미제공. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다. | OpsMembershipSet | 200 OpsTeam | 400, 401, 403, 404, 409, 413, 422, 500 |
| GET /ops/teams/{org_id}/members | 팀 구성원·소속 조회 | 활성 세션과 독립 서비스 관리자 grant. UC-07-02, AT-38. 선택한 팀의 기존 소속만 페이지로 반환한다. 각 항목은 user_id와 상태(inactive/member/admin)를 포함한다. absent는 소속 행이 없어 목록에 나오지 않는다. 응답은 no-store. members_read로 감사하며 감사 이벤트에 이메일·본문을 저장하지 않는다. | — | 200 OpsTeamMembers | 401, 403, 404, 422, 500 |
| POST /ops/users/lookup | 정확한 이메일로 가입 사용자 조회 | 활성 세션과 독립 서비스 관리자 grant. UC-07-02, AT-38. 이메일은 대소문자를 구분하지 않고 완전 일치로 조회하며 전체 목록·부분 검색은 제공하지 않는다. 같은 이메일의 활성 계정이 여러 개면 계정을 임의로 선택하지 않고 422 VALIDATION_ERROR와 중복 안내를 반환한다. 요청 본문은 애플리케이션·접근 로그에 남기지 않고 감사 이벤트에도 이메일을 기록하지 않는다. org_id가 있으면 해당 팀의 현재 소속 상태를 반환한다. user_lookup으로 감사한다. | OpsUserLookup | 200 OpsUserLookupResult | 400, 401, 403, 404, 413, 422, 500 |
| GET /ops/users/{user_id}/ai-usage | 개인별 AI 사용량 조회 | 계약 참조 | — | 200 OpsUserAiUsage | 401, 403, 404, 422, 500 |
| GET /ops/usage | 서비스·개인 저장량 및 팀 필터 조회 | 계약 참조 | — | 200 OpsUsage | 401, 403, 422, 500, 404 |

### 보안·분류

| 요청 | 기능 | 권한 | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|
| POST /documents/{document_id}/classification/preview | 문서 등급 변경 영향 미리보기 | 계약 참조 | ClassificationPreviewInput | 200 ClassificationPreview | 401, 403, 404, 409, 422 |
| PUT /sources/{source_id}/classification-defaults/{scope_type}/{scope_id} | 자동 수집 출처의 범위별 기본 등급 변경 | 계약 참조 | SourceClassificationDefaultInput | 200 SourceClassificationDefault | 401, 403, 404, 409, 422 |
| POST /documents/{document_id}/classification/requests | 문서 등급 변경 요청 | 계약 참조 | ClassificationRequestInput | 201 ClassificationRequest | 401, 403, 404, 409, 422 |
| POST /reports/{report_id}/classification/preview | 보고서 등급 상향 영향 미리보기 | 계약 참조 | ClassificationPreviewInput | 200 ClassificationPreview | 401, 403, 404, 409, 422 |
| POST /reports/{report_id}/classification/requests | 보고서 등급 상향 요청 | 계약 참조 | ClassificationRequestInput | 201 ClassificationRequest | 401, 403, 404, 409, 422 |
| GET /classification-requests | 등급 변경 요청 목록 | 계약 참조 | — | 200 ClassificationRequestList | 401, 403, 422 |
| POST /classification-requests/{request_id}/decision | 등급 변경 승인 또는 반려 | 계약 참조 | ClassificationDecisionInput | 200 ClassificationRequest | 401, 403, 404, 409, 422 |
