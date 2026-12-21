# 해줘 풀스택 산출물

2026-12-21 기준 · [요구사항](#1-서비스-요구사항-정의서) · [실행 및 시험](#2-서비스-코드-저장소-readme-양식) · [API](#3-api-명세서)

# 1. 서비스 요구사항 정의서

[BE dev · 89a394d](https://github.com/clockout-tf/haejwo-be/tree/89a394d4045f8c1079738f19fe4c941f638f6215)와 [FE dev · c200d93](https://github.com/clockout-tf/haejwo-fe/tree/c200d9377b79328fea320128ad479f2e60ee73a5)의 코드 기준이다. 외부 서비스 연동과 운영 배포 결과는 별도 시험으로 확인한다.

## 1. 서비스 개요

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| 기본 제공 보고 업무 | 주간보고서(개인), 정기보고서(제출), 회의록, 지출결의서 |
| AI 기본 설정 | 생성·검수는 OpenAI `gpt-5.4-mini`, 음성 전사는 faster-whisper `large-v3-turbo`를 사용한다. 실제 호출 여부는 실행 환경에 따른다. |
| 기술 스택 | Next.js, React, TypeScript, FastAPI, SQLAlchemy, Celery, PostgreSQL, Redis, Elasticsearch, AWS S3·KMS·IAM |
| 보고서 전달 채널 | Gmail(승인 PDF 및 허용 첨부), 서비스 내 승인본 열람 및 수신 확인. 웹·Slack·Discord는 리마인드 채널로 사용. |

## 2. 업무 시나리오

작성자는 자료를 찾고 내용을 정리한 뒤 검토와 전달 결과를 확인한다. 해줘는 자료 수집, 초안 작성, 검수와 미완료 요청 알림을 자동화한다.

### 시작과 완료 조건

```mermaid
flowchart TD
    A[즉시 시작 또는 예약 시각 도래] --> B[입력 목록 확정 및 자료 준비]
    B --> C[초안 생성 및 검수]
    C --> D{완료 방식}
    D -->|개인 보고서로 완료| E[작성자가 개인본 확정]
    D -->|독립 검토| F[정식 버전 검토 요청]
    F --> G{검토 결과}
    G -->|반려| H[작성자가 수정 후 새 버전 확정]
    H --> F
    G -->|승인| I[승인본과 전달 대상 고정]
    I --> J[전달 및 저장 결과 확인]
    E --> K[종료]
    J --> K
```

1. 작성자는 개인·팀·회사 업무를 선택한다. 즉시 시작 화면에서 회사 업무 또는 `flow_v2` 양식은 직접 입력으로 제한된다. 그 외에는 화면에서 허용하는 녹음·자동 수집·직접 입력을 선택한다.
2. 자동 수집 시 입력 폴더와 보고 기간을 지정한다. 제목 검색어(`title_query`)는 수집할 파일의 제목을 필터링한다. 보고서 제목과 별개다. 입력 역할별 조건이 있으면 해당 조건을 적용한다.
3. 시스템은 문서 본문을 추출하고 녹음을 전사한다. 작성자는 실패한 입력을 다시 준비하거나 제외한다. 선택 목록이 확정되고 남은 입력이 모두 준비되어야 한다. 유효한 자료는 하나 이상 필요하다.
4. 시스템은 입력과 양식에 따라 초안을 생성하고 검수한다. 작성자는 수정이 필요한 항목을 확인한다. 독립 검토 경로에서는 배정된 검토자가 정식 버전을 승인하거나 반려한다.
5. 승인 후 시스템은 허용된 대상에게 PDF와 공개 가능한 첨부를 전달한다. 외부 저장을 설정한 경우 저장 결과를 별도로 기록한다. 수신 확인과 후속 증빙은 승인 이후에도 각 요청의 종료 조건에 따라 관리한다.

**개인 완료 조건** — 개인 업무에서 `flow_v2` 양식을 선택하면 ‘개인 보고서로 완료’를 설정할 수 있다. 이 경로는 독립 승인과 승인본 발송을 생략한다. 팀·회사 업무에는 적용할 수 없다.

| 보고서 정보 | 내용 |
| --- | --- |
| 보고서명 | 작성자에게 허용된 목록에서 선택한 양식의 이름. 기본 제공 4종 외의 공용 양식도 선택할 수 있고, 기존 회차는 시작 시 선택한 버전을 유지한다. |
| 작성 주기 | 매일·매주·매월 예약 또는 업무별 즉시 실행 |
| 입력 문서 유형 | 업무 기록, 회의 녹음·전사, Google Docs 내보내기, DOCX, 텍스트 PDF, TXT |
| 검토 담당자 | 독립 검토 경로에서 지정한 검토자 1명 |
| 수신자 | 승인본을 전달할 때 작성자가 지정한 수신자 및 참조자 |

## 3. 보고서 양식

기본 양식은 주간보고서 v3, 정기보고서·회의록·지출결의서 v2다. 회원은 새 양식 등록을 요청할 수 있다. 기존 회차는 시작할 때 선택한 양식 버전을 유지한다.

`flow_v2` 양식에 계산 규칙이 있으면 서버는 입력 자료, 보고 기간과 계산 범위를 사용한다. 계산값의 근거에는 규칙 버전과 입력 버전을 기록한다. 필수 항목과 수정 가능 범위는 양식 정의를 따른다.

다음은 회의록의 작성 예시다.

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

[기본 양식 원본과 작성 기준](https://github.com/clockout-tf/haejwo-be/tree/89a394d4045f8c1079738f19fe4c941f638f6215/docs/approved_report_templates/)

## 4. 사용자 역할 및 권한

| 역할 | 주요 행위 | 문서 조회 범위 | 보고서 승인 | 수신자 지정·변경 |
| --- | --- | --- | --- | --- |
| 작성자 | 업무 시작, 자료 확보, 보고서 수정·복원, 검토 요청 | 본인 및 허용 자료 | 개인본 확정 가능, 자기 승인 금지 | 미승인본의 허용 범위 내 지정 |
| 독립 검토자 | 배정된 정식본·근거·출력 확인, 승인·반려 | 배정 업무의 허용 근거 | 가능 | 최종 구성 검증·승인 |
| 수신·참조자 | 승인본 열람 및 본인 수신 확인 | 본인에게 허용된 승인본·첨부 | 불가 | 불가 |
| 후속 업무 담당자 | 배정된 증빙 제출 | 배정 업무의 허용 자료 | 불가(별도 검토 역할 제외) | 불가 |
| 독립 증빙 검토자 | 배정된 증빙 판정 | 배정 증빙의 허용 범위 | 불가(별도 검토 역할 제외) | 불가 |
| 팀 관리자 | 배정 팀의 단어집·알림·부재 관리 | 별도 업무 권한 필요 | 자동 권한 없음 | 자동 권한 없음 |
| 회사 업무 담당자 | 배정된 업무 실행·수정 | 허용된 회사 자료와 업무 | 자기 승인 금지 | 업무 권한에 따름 |
| 서비스 관리자 | 팀·소속·AI 및 저장량 집계 관리 | 개인 원문·보고서 접근 불가 | 불가 | 불가 |

회사는 회사 업무를 소유한다. 담당자를 변경해도 업무와 승인본은 회사에 남는다. 서비스 운영 권한만으로 업무 본문을 열람할 수 없다.

## 5. 보고서 상태 흐름

| 상태 | 설명 | 다음 상태 | 처리 주체 |
| --- | --- | --- | --- |
| `waiting_slot` | 앞선 실행이 끝나기를 기다림 | 실행 가능 시 해당 단계 시작 | 시스템 |
| `collecting` | 선택 입력 자료 확보 중 | `generating` / `blocked` | 시스템 |
| `generating` | AI 초안 생성 중 | `checking` / `blocked` | 시스템 |
| `checking` | 최초 AI 검수 중 | `editing` / `review_pending` / `blocked` | 시스템 |
| `editing` | 작성자가 보고서를 수정하는 단계 | `review_pending` 또는 개인 완료 시 `finalized` | 작성자 |
| `review_pending` | 독립 검토 대기 | `approved` / `editing` | 독립 검토자(승인·반려), 작성자(새 정식 버전 확정) |
| `finalized` | 개인본 확정 | 종료 | 작성자 |
| `ended` | 실행 종료 | 해당 실행의 처리 종료 | — |
| `approved` | 해당 작성 실행의 승인 확정 | 별도 전달·저장 Job 실행 | 시스템 |
| `blocked` | 실패 단계 해결 대기 | 원인 해결 후 해당 단계 재개 | 작성자·시스템(허용 조건에 따름) |
| 전달 메시지 `pending` / `sending` | 승인본 발송 대기·처리 중 | `accepted` / `failed` / `unknown` / `retry_wait` / `blocked` / `cancelled` | 시스템 |
| 전달 메시지 `accepted` | Gmail의 발송 접수 확인 | 별도 수신 확인·후속 증빙 | 시스템·수신자 |

※ 승인되지 않은 보고서는 전달할 수 없도록 서버에서 검증한다. 작성 실행, 검토 요청, 전달 메시지 및 Job의 상태는 독립 관리한다. Gmail 발송 접수는 실제 수신함 도착·열람을 의미하지 않는다. 상세 전이는 [상태 전이도](https://github.com/clockout-tf/haejwo-docs/blob/main/state-machine.md)를 따른다.

## 6. MVP 범위

| 구분 | 기능 | 우선순위 | 비고 |
| --- | --- | --- | --- |
| 포함 | 원클릭 업무 실행·자동 수집·직접 입력·정기 보고 | 필수 | Drive·승인 PC 폴더, 직접 업로드, 허용된 회사 자료함 |
| 포함 | 맥락 기반 음성 인식 및 녹음 복구 | 필수 | 팀 단어집, 읽기 전용 전사 |
| 포함 | AI 요약·보고서 생성 및 최초 검수 | 필수 | 전체 선택 입력 준비 후 구조화 JSON 생성 |
| 포함 | 보고서 수정·개인 완료 또는 독립 승인·전달 | 필수 | PDF 및 Gmail, 선택적 외부 저장 |
| 포함 | 증빙 기반 능동형 리마인드 | 필수 | 웹·Slack·Discord, 규칙 및 독립 판정 |
| 포함 | 권한·버전·보존·백업·복구·온보딩·운영 관리 | 필수 | 개인·회사 소유 구분, 동시 실행 제한, 운영 권한 분리 |
| 제외 | 팀 소유·소유권 이전·자동 이관·공동 편집·다단계 결재 | — | 회사 소유 업무의 담당자 재배정은 별도 지원 |
| 제외 | 화자 식별·전사 편집·AI 부분/전체 재생성·스캔 PDF OCR 사용자 기능 | — | 후속 확장 |
| 제외 | 추가 전달/출력 형식, 이메일·휴대폰·스마트워치 리마인드, AI 증빙 분석 및 증빙 원본 업로드 | — | MVP의 외부 효과 및 데이터 범위 제한 |

## 7. 서비스 구조 및 데이터 모델

**서비스 구조도**

```mermaid
flowchart TD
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

| 확인 항목 | 기대 결과 |
| --- | --- |
| 개인 완료 | 개인 업무의 `flow_v2` 양식에서 개인 완료를 선택하면 `finalized`로 끝난다. 승인본 발송 이력이 생기지 않는다. |
| 반려와 재검토 | 반려된 버전은 발송하지 않는다. 작성자가 수정한 정식 버전을 다시 검토한다. |
| 자료 등급 | 파생물은 원본 중 가장 높은 등급과 단독 열람 제한을 상속한다. 단독 열람자가 서로 다르면 자료를 결합하지 않는다. |
| 외부 처리·반출 | L3 또는 등급 미확정 자료는 외부 AI 처리와 반출을 차단한다. 재평가 중에는 열람도 차단한다. |
| 전달과 후속 처리 | Gmail 접수, 서비스 내 열람, 수신 확인, 외부 저장, 증빙 판정을 구분한다. 증빙 재제출 시 최신 제출 건을 판정한다. |

[기밀 등급 규칙](https://github.com/clockout-tf/haejwo-be/blob/89a394d4045f8c1079738f19fe4c941f638f6215/app/modules/classification/domain.py) · [업무 시작 화면](https://github.com/clockout-tf/haejwo-fe/blob/c200d9377b79328fea320128ad479f2e60ee73a5/apps/user/src/features/workflow/WorkflowFeature.tsx)

---

# 2. 서비스 코드 저장소 (README 양식)

## 1. 저장소 정보

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| 저장소 URL | [haejwo-fe](https://github.com/clockout-tf/haejwo-fe) · [haejwo-be](https://github.com/clockout-tf/haejwo-be) |
| 확인 기준 | 2026-12-21 · [FE dev 76f4b2b](https://github.com/clockout-tf/haejwo-fe/tree/76f4b2ba3b17d852549b7ccc096be90c393cb8fc) · [BE dev 2dbe244](https://github.com/clockout-tf/haejwo-be/tree/2dbe244af277fda373dd9a2d36d463ffc3c8c9f4) |
| 담당 범위 | FE는 사용자 앱·운영자 앱·화면별 API 계약을 관리한다. BE는 권한·업무 규칙·데이터 저장·비동기 작업·외부 연동을 관리한다. |

## 2. 서비스 소개

해줘는 문서와 녹음에서 보고서 초안을 만들고 검수한다. 개인 업무에서 `flow_v2` 양식을 사용하면 작성자가 개인본으로 확정할 수 있다. 독립 검토 경로에서는 검토자가 승인한 버전만 전달한다. 수신 확인과 후속 증빙은 별도로 관리한다.

## 3. 기술 스택 및 디렉터리 구조

| 구분 | 사용 기술 |
| --- | --- |
| 백엔드 | CPython 3.14.10, uv 0.13.10, FastAPI, SQLAlchemy, Alembic, Celery |
| 프론트엔드 | Node.js 26.13.1, npm 12.2.3, Next.js, React, TypeScript, Tailwind CSS, Axios, TanStack Query, Zustand |
| 데이터베이스 | PostgreSQL 18.7, Redis 8.2.11, Elasticsearch. 실제 AWS 연동 환경에서는 S3·KMS를 사용한다. |
| AI 모델 | OpenAI `gpt-5.4-mini` 기본 모델, faster-whisper `large-v3-turbo` |

```text
frontend/                       # haejwo-fe를 배치하는 예시
├── apps/user/                  # 사용자·회사·팀 관리자 앱
├── apps/operator/              # 운영자 전용 앱
└── scripts/run_integrated.sh   # 가상 계정 통합 실행
backend/                        # haejwo-be를 배치하는 예시
├── app/main.py                 # FastAPI 진입점
├── app/use_cases/              # 여러 모듈을 연결하는 업무 흐름
├── app/modules/                # 도메인 및 업무 처리
├── app/platform/               # DB·큐·저장소·관측
├── app/workers/                # 작업 실행 진입점
└── app/core/                   # 설정·공통 오류
```
## 4. 실행 방법

### 4.1 가상 계정으로 통합 실행

Git, Docker Engine, Docker Compose(`up --wait` 지원), POSIX 셸과 curl을 준비한다. 새 작업 폴더에서 다음 명령을 실행한다. 이미 두 저장소가 있으면 기존 `frontend` 루트에서 마지막 명령만 실행한다.

```sh
git clone --branch dev https://github.com/clockout-tf/haejwo-be.git backend
git clone --branch dev https://github.com/clockout-tf/haejwo-fe.git frontend
cd frontend
sh scripts/run_integrated.sh
```

[통합 스크립트](https://github.com/clockout-tf/haejwo-fe/blob/76f4b2ba3b17d852549b7ccc096be90c393cb8fc/scripts/run_integrated.sh)는 BE와 두 FE 앱의 잠금 파일을 확인한다. 공용 Docker 네트워크를 준비하고 BE와 FE를 순서대로 시작한다. BE 초기화 서비스는 마이그레이션을 적용하고 초기 데이터를 넣는다. 기본 환경에는 가상 자료만 사용한다.

| 설정 | 기본값 | 적용 범위 |
| --- | --- | --- |
| `HAEJWO_BACKEND_DIR` | `../backend` | FE 루트에서 찾는 BE 경로 |
| `FRONTEND_PORT` / `OPERATOR_FRONTEND_PORT` | `3000` / `3150` | 사용자·운영자 게이트웨이 |
| `BACKEND_PORT` | `8000` | 호스트에서 접근하는 BE 포트 |
| `HAEJWO_NETWORK` | `haejwo-local-integration` | 두 Compose 프로젝트가 공유하는 네트워크 |
| `APP_ENV` / `USE_TEST_ADAPTERS` | `test` / `true` | BE 기본 Compose의 가상 계정과 외부 서비스 대역 |

### 4.2 실행 확인과 중지

통합 스크립트가 두 게이트웨이를 검사한다. 기본 포트에서 다시 확인하려면 다음 명령을 실행한다.

```sh
curl -fsS http://localhost:3000/api/v1/health
curl -fsS http://localhost:3150/api/v1/health
```

두 응답 모두 HTTP 200과 `data.status` 값 `ok`를 반환해야 한다. [사용자 앱](http://localhost:3000)에서 가상 계정 메뉴를 확인한다. [운영자 앱](http://localhost:3150)은 별도 주소로 연다. 이 검사는 외부 서비스 연결을 확인하지 않는다.

기본 구성을 중지하려면 `frontend` 루트에서 실행한다. 데이터 볼륨은 유지한다.

```sh
docker compose -p haejwo-web-local stop
(cd ../backend && docker compose -p haejwo-local stop)
```

### 4.3 FE 앱별 개발

Node.js 26.13.1과 npm 12.2.3을 사용한다. 통합 환경을 중지한 뒤 `frontend` 루트에서 각 명령을 별도 터미널로 실행한다.

```sh
(cd apps/user && npm ci && npm run dev)
(cd apps/operator && npm ci && npm run dev -- --port 3151)
```

사용자 화면만 확인할 때는 의존성 설치 후 `apps/user`에서 `npm run dev:mock`을 실행한다. 응답 정의가 없는 API는 `501 MOCK_NOT_IMPLEMENTED`를 반환한다.

### 4.4 실제 외부 연동 조건

| 대상 | 준비 사항과 제한 |
| --- | --- |
| OpenAI 생성·검수 | BE에서 `AI_ADAPTER=openai`, 모델별 컨텍스트 한도·단가, 일·월 비용 한도를 설정한다. 호스트에서 `OPENAI_API_KEY`를 주입하고 `compose.openai-env-secrets.yaml`을 기본 Compose에 추가한다. 실제 호출은 과금된다. 다른 연동은 가상 상태로 유지한다. |
| Google·Slack·Discord | [BE 연동 스크립트](https://github.com/clockout-tf/haejwo-be/blob/2dbe244af277fda373dd9a2d36d463ffc3c8c9f4/scripts/integration_environment.py)의 `local-up`은 HTTPS 3000과 API 8011을 사용하도록 설계됐다. OAuth 설정과 시험 계정이 필요하다. 이 구성은 로컬 저장소를 사용하므로 AWS 연동 검증에서 제외한다. |

[BE 개발 Compose](https://github.com/clockout-tf/haejwo-be/blob/2dbe244af277fda373dd9a2d36d463ffc3c8c9f4/compose.development.yaml#L52-L67)는 `../frontend/apps/user`에서 사용자 앱을 빌드한다. `../frontend/apps/user/scripts/gateway.mjs`를 컨테이너의 `/app/gateway.mjs`에 읽기 전용으로 연결한다.

가상 통합 환경과 실제 연동 환경은 모두 3000번 포트를 사용한다. 4.2절에 따라 가상 통합 환경을 중지하고 OAuth 설정을 확인한 뒤 `backend` 루트에서 실행한다.

```sh
uv run python scripts/integration_environment.py local-up
```

시험이 끝나면 같은 위치에서 `uv run python scripts/integration_environment.py local-down`을 실행한다. 경로 변경은 확인했다. Docker 빌드와 실제 외부 연동은 별도 검증이 필요하다.

## 5. 서비스 사용 방법

1. 사용자 앱에서 가상 작성자 A로 로그인한다. 독립 검토자 B와 수신자 C는 각각 다른 브라우저 프로필로 연다.
2. 업무와 양식을 선택한다. 회사 업무 또는 `flow_v2` 양식의 즉시 실행은 직접 입력을 사용한다. 자동 수집이 가능하면 폴더·기간·파일 제목 검색어를 지정한다.
3. 입력 목록을 확정한다. 모든 입력이 준비되면 생성·검수 결과를 확인하고 초안을 수정한다.
4. 독립 검토 경로에서는 수신자 C를 지정하고 B에게 정식 버전 검토를 요청한다. 개인 완료를 선택했다면 작성자가 개인본을 확정하고 종료한다.
5. B가 승인하면 A는 전달 이력을 확인한다. C는 승인본을 열고 수신 확인을 기록한다. 증빙 요청이 있으면 배정된 담당자가 제출한다.

| 시험 | 조작 | 통과 기준 |
|---|---|---|
| 입력 실패 | 선택 자료 중 하나의 추출을 실패시킨다 | 누락된 채 자동 생성하지 않고 실패 원인을 표시한다 |
| 자기 승인 | A가 본인 보고서 승인을 시도한다 | 서버가 거절하며 전달 이력이 생기지 않는다 |
| 반려 | B가 반려한 뒤 A가 수정하고 새 버전을 확정한다 | 이전 요청으로 승인할 수 없다 |
| 정상 승인 | B가 최신본을 승인한다 | 고정된 승인본과 지정 수신자별 전달 결과가 연결된다 |
| 수신 확인 | C가 승인본을 열고 수신 확인한다 | 발송 접수와 본인 확인을 별도로 조회한다 |

위 표는 가상 환경의 기대 결과다. 실제 Gmail 접수 여부는 외부 연동 시험에서 별도로 확인한다.

## 6. 테스트 실행 방법

각 명령 묶음은 `frontend` 루트에서 실행한다. 시험 기록에는 FE·BE 커밋, 실행 명령, 종료 코드와 실패 항목을 남긴다.

### 6.1 FE 앱 분리·검사·빌드

```sh
set -e
node scripts/verify-app-isolation.mjs
for app in user operator; do
  (cd "apps/$app" && npm ci && npm run verify:deps && npm run check && npm run typecheck && npm run test && npm run build)
done
```

앱 간 참조와 Docker 빌드 범위를 확인한 뒤 앱별 의존성, Biome, TypeScript, Vitest와 Next.js 빌드를 검사한다.

### 6.2 BE 격리 회귀

Python 3와 Docker Compose가 필요하다. 전체 회귀는 첫 번째 명령으로 실행한다. 검색 기능만 확인할 때는 두 번째 명령을 대신 실행한다.

```sh
(cd ../backend && python3 scripts/run_isolated_tests.py)
```

```sh
(cd ../backend && python3 scripts/run_isolated_tests.py --search-only)
```

### 6.3 브라우저 통합 시험

Playwright용 브라우저를 미리 설치한다. [격리 실행 스크립트](https://github.com/clockout-tf/haejwo-fe/blob/76f4b2ba3b17d852549b7ccc096be90c393cb8fc/scripts/run_isolated_e2e.sh)는 포트와 런타임 버전을 검사하고 실행마다 별도 프로젝트와 네트워크를 만든다.

격리 E2E는 운영자 포트 3152를 사용한다. 로컬 통합 환경(3150)과 운영자 단독 개발 환경(3151)을 유지한 채 다음 명령을 실행할 수 있다.

```sh
sh scripts/run_isolated_e2e.sh --isolated
```

3152를 다른 프로세스가 사용 중이면 빈 포트를 지정한다. 예를 들어 3153이 비어 있으면 다음 명령을 실행한다.

```sh
E2E_OPERATOR_FRONTEND_PORT=3153 sh scripts/run_isolated_e2e.sh --isolated
```

| `--isolated` 뒤에 추가할 옵션 | 시험 범위 |
| --- | --- |
| 생략 | 기본 사용자·운영 시나리오 |
| `--user-core` | 사용자 핵심 업무와 세션 독립성 |
| `--operator-same-browser` | 같은 브라우저에서 사용자·운영자 세션 분리 |
| `--template-registration` | 양식 등록 |
| `--company-copy` | 회사 업무 복사 |

격리 자원은 자동으로 삭제되지 않는다. 시험 후 실행 로그의 프로젝트명을 확인한다. FE는 `frontend`, BE는 `backend`에서 각각 로그에 표시된 `docker compose -p … stop` 명령으로 중지한다.

## 7. 합반 연계 정보

| 항목 | 내용 |
| --- | --- |
| API 계약 | [공유 OpenAPI](https://github.com/clockout-tf/haejwo-docs/blob/main/openapi.yaml) · [BE API 진입점](https://github.com/clockout-tf/haejwo-be/blob/2dbe244af277fda373dd9a2d36d463ffc3c8c9f4/app/main.py)에서 FastAPI 기본 Swagger UI와 OpenAPI URL을 비활성화한다. |
| 기본 통합 포트 | 사용자 3000 · 운영자 3150 · BE 8000 |
| 격리 E2E 기본 포트 | 사용자 3100 · 운영자 3152 · BE 8100 |
| 상태 확인 | 사용자·운영자 게이트웨이에서 각각 `GET /api/v1/health` 호출 |
| 시험 데이터 | 가상 계정과 비식별 자료를 사용한다. 실제 발송 시험에는 승인된 시험 수신자만 지정한다. |

FE의 API 계약을 검사하려면 `frontend`와 같은 상위 폴더에 `haejwo-docs/openapi.yaml`을 준비한다. Python 3로 실행되는 다음 검사는 생성 파일을 변경하지 않는다.

```sh
(cd apps/user && npm run api:check)
(cd apps/operator && npm run api:check)
```

---

# 3. API 명세서

## 1. API 개요

해줘 · 칼퇴추진위원회 · 2026-12-21 `dev` 기준

| 기준 | 확인 결과 |
| --- | --- |
| BE [OpenAPI 원본](https://github.com/clockout-tf/haejwo-be/blob/89a394d4045f8c1079738f19fe4c941f638f6215/docs/openapi.yaml) | OpenAPI 3.1.0 · 계약 1.23.0 · 경로 188개 · 작업 212개 |
| FE [사용자 앱](https://github.com/clockout-tf/haejwo-fe/blob/c200d9377b79328fea320128ad479f2e60ee73a5/apps/user/src/shared/api/generated/contract.ts) | 계약 1.23.0 · 작업 189개 |
| FE [운영자 앱](https://github.com/clockout-tf/haejwo-fe/blob/c200d9377b79328fea320128ad479f2e60ee73a5/apps/operator/src/shared/api/generated/contract.ts) | 계약 1.22.3 · 작업 21개 |
| 공통 경로 | `/api/v1` 뒤에 목록의 경로를 붙인다. 예를 들어 상태 확인은 `GET /api/v1/health`다. |
| [서버 경로 등록](https://github.com/clockout-tf/haejwo-be/blob/89a394d4045f8c1079738f19fe4c941f638f6215/app/main.py) | 서버는 실행 환경과 등록된 처리 함수에 따라 경로를 연다. FastAPI 기본 Swagger UI와 OpenAPI URL은 비활성화되어 있다. |

### 인증과 요청 처리

1. Google 로그인 후 [서버별 세션](https://github.com/clockout-tf/haejwo-be/blob/89a394d4045f8c1079738f19fe4c941f638f6215/app/core/surface.py)을 사용한다. 사용자 서버는 `/ops/` 경로를 제외한다. 운영자 서버는 `/ops/`, `/me`, `/health`만 허용한다.
2. 변경 요청은 허용된 Origin에서 보낸다. 해당 작업이 요구하는 `X-CSRF-Token`과 `Idempotency-Key`를 포함한다. 선택 헤더 `X-Haejwo-User`는 현재 세션과 기대 사용자 ID가 일치하는지 확인한다.
3. 일반 JSON 성공 응답에서 `data`, `request_id`, `server_time`을 확인한다. 파일 다운로드, 로그인 리디렉션과 이벤트 스트림은 해당 응답 형식을 따른다.

### BE와 FE 계약 대조

두 앱이 공유하는 `GET /me`를 한 번만 세면 FE 생성 계약에는 작업 209개가 있다. 이 작업들의 ID, HTTP 메서드, 경로와 요청·성공 응답의 대표 스키마 참조를 BE와 대조했다. 개별 필드의 호환성이나 실제 호출 성공 여부까지 검증한 결과는 아니다.

| FE 생성 계약에 없는 BE 작업 | 처리 방식 |
| --- | --- |
| `GET /ops/auth/google/callback` | Google이 운영자 로그인 결과를 반환하는 BE 경로다. 브라우저 리디렉션으로 처리한다. |
| `PUT /ops/companies/{company_id}/members/{user_id}` | 운영자 앱 생성 계약에 회사 소속 변경 작업이 없다. |
| `GET /ops/companies/{company_id}/usage` | 운영자 앱 생성 계약에 회사 사용량 조회 작업이 없다. |

## 2. 승인과 전달 예시

1. 독립 검토자는 `GET /review-requests/{review_id}`로 정식 버전과 출력물을 확인한다. `data.can_approve`가 거짓이면 `data.blocking_codes`를 확인한다.
2. `data.review.revision_id`와 `data.review.config_digest`를 각각 아래 요청의 두 필드에 넣는다. 예시 값은 실제 조회 값으로 교체한다.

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

3. 승인 응답이 HTTP 201이면 `data.id`를 승인 ID로 사용한다. `GET /approvals/{approval_id}/delivery`로 수신자별 발송 결과를 확인한다.
4. 발송 상태가 `unknown`이면 재발송 전에 기존 이력을 조회한다. `accepted`는 Gmail이 발송을 접수한 상태다. 수신자의 열람과 수신 확인은 별도로 기록한다.

검토 중 버전이나 전달 구성이 바뀌면 최신본을 다시 검토한다. 미확정 편집이 있으면 작성자가 확정하거나 취소할 때까지 기다린다. 장애 문의에는 요청 ID와 발생 시각을 남기고 원문과 토큰은 제외한다.

개인 완료 경로에서는 작성자가 `POST /reports/{report_id}/finalize`로 개인본을 확정한다. 독립 승인과 승인본 발송은 진행하지 않는다.

## 3. 전체 API 목록

메서드와 경로의 조합을 작업 1개로 센다. FE 열은 생성 계약에 포함된 앱을 표시한다. ‘없음’은 두 앱의 생성 계약에 없는 작업이다. 권한 열은 대표 접근 조건이며 서버가 대상별 권한을 추가로 검사한다. 본문과 응답은 대표 형식이다. 쿼리, 필수 헤더, 세부 오류 코드는 BE OpenAPI 원본을 따른다. 테스트 전용 라우터는 집계에서 제외한다.

### 공통 상태 · 3개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /sync` | 서버 최신 상태 동기화 | 가입자 | 사용자 | — | 200 SyncState | 401, 403, 500 |
| `GET /events` | 서버 상태 변경 이벤트 수신 | 가입자 | 사용자 | — | 200 이벤트 스트림 | 400, 401, 403, 422, 429, 500, 503 |
| `GET /health` | 서비스 최소 상태 확인 | 공개 | 사용자 | — | 200 Health | 500, 503 |

### 인증·설정 · 26개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /me/nickname` | 내 닉네임 조회 | 사용자 세션 | 사용자 | — | 200 Nickname | 401, 404 |
| `PUT /me/nickname` | 닉네임 수정 | 사용자 세션 | 사용자 | NicknameInput | 200 Nickname | 401, 403, 409, 422 |
| `GET /reviewers/lookup` | 닉네임으로 검토자 조회 | 사용자 세션 | 사용자 | — | 200 ReviewerLookup | 401, 404, 409, 422, 429, 503 |
| `GET /reviewers/search` | 검토자·담당자 검색 | 사용자 세션 | 사용자 | — | 200 객체 | 401, 404, 409, 422, 429, 503 |
| `POST /auth/google/start` | Google 로그인 시작 | 로그인 절차 | 사용자 | LoginStart | 200 Redirect | 400, 422, 500, 413, 503 |
| `GET /auth/google/callback` | Google 로그인 완료 | 로그인 절차 | 사용자 | — | 303 리디렉션 | 400, 403, 422, 500, 502, 503, 504 |
| `POST /auth/logout` | 로그아웃 | 가입자 | 사용자 | Empty | 200 Empty | 400, 401, 403, 422, 500, 413 |
| `GET /me` | 현재 계정 조회 | 각 앱 세션 | 양쪽 | — | 200 User | 401, 403, 500 |
| `GET /integrations` | 외부 연동 목록 조회 | 본인 | 사용자 | — | 200 IntegrationList | 400, 401, 403, 422, 500 |
| `POST /integrations/{integration_id}/disconnect` | 외부 연동 해제 | 소유자 | 사용자 | DisconnectInput | 202 Deletion | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /settings` | 개인 설정 조회 | 본인 | 사용자 | — | 200 Settings | 401, 403, 500 |
| `PATCH /settings` | 개인 설정 변경 | 본인 | 사용자 | SettingsPatch | 200 Settings | 400, 401, 403, 409, 422, 500, 413 |
| `PUT /settings/guide-progress` | 가이드 진행 저장 | 본인 | 사용자 | GuideProgress | 200 GuideProgress | 400, 401, 403, 409, 422, 500, 413 |
| `GET /settings/absences` | 부재 기간 목록 조회 | 본인 | 사용자 | — | 200 AbsenceList | 400, 401, 403, 422, 500 |
| `POST /settings/absences` | 부재 기간 등록 | 본인 | 사용자 | AbsenceInput | 201 Absence | 400, 401, 403, 409, 422, 500, 413 |
| `PATCH /settings/absences/{absence_id}` | 부재 기간 변경 | 본인 | 사용자 | AbsenceInput | 200 Absence | 400, 401, 403, 404, 409, 422, 500, 413 |
| `DELETE /settings/absences/{absence_id}` | 부재 기간 삭제 | 본인 | 사용자 | — | 200 Empty | 400, 401, 403, 404, 409, 422, 500 |
| `GET /sources` | 입력·저장 위치 조회 | 본인 | 사용자 | — | 200 SourceList | 400, 401, 403, 422, 500 |
| `POST /sources` | 입력·저장 위치 등록 | 본인 | 사용자 | SourceInput | 201 Source | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /sources/{source_id}/disconnect` | 입력·저장 위치 해제 | 소유자 | 사용자 | DisconnectInput | 202 Deletion | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /channels` | 알림 목적지 조회 | 본인 | 사용자 | — | 200 ChannelList | 400, 401, 403, 422, 500 |
| `POST /channels` | 알림 목적지 연결 | 본인 | 사용자 | ChannelInput | 201 Channel | 400, 401, 403, 404, 409, 422, 429, 500, 502, 503, 504, 413 |
| `DELETE /channels/{channel_id}` | 알림 목적지 해제 | 본인 | 사용자 | — | 200 Empty | 400, 401, 403, 404, 409, 422, 500 |
| `GET /templates/{template_id}` | 보고서 양식 조회 | 가입자 | 사용자 | — | 200 Template | 400, 401, 403, 404, 422, 500 |
| `POST /integrations/channel/start` | 외부 알림 채널 인증 시작 | 본인 | 사용자 | ChannelConnectionInput | 200 ChannelConnection | 400, 401, 403, 409, 422, 429, 500, 502, 503, 504, 413 |
| `POST /integrations/channel/complete` | 외부 알림 채널 인증 완료 | 본인 | 사용자 | ChannelConnectionCallback | 200 ChannelConnection | 400, 401, 403, 409, 422, 429, 500, 502, 503, 504, 413 |

### 양식 관리 · 13개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /templates/mine` | 내 양식 목록 조회 | 사용자 세션 | 사용자 | — | 200 TemplateList | 401, 422 |
| `POST /templates/mine` | 개인 양식 등록 | 사용자 세션 | 사용자 | TemplateUpload | 200 PersonalTemplate | 401, 413, 404, 409, 422 |
| `POST /templates/mine/{template_id}/versions` | 개인 양식 버전 추가 | 사용자 세션 | 사용자 | TemplateUpload | 200 PersonalTemplate | 400, 401, 403, 404, 409, 413, 422, 503 |
| `PATCH /templates/mine/{template_id}` | 개인 양식 사용 여부 변경 | 사용자 세션 | 사용자 | TemplateEnabled | 200 PersonalTemplate | 401, 404, 409, 422 |
| `GET /template-registrations` | 양식 등록 요청 목록 조회 | 사용자 세션 | 사용자 | — | 200 TemplateRegistrationList | 401, 403, 404, 422, 500, 503 |
| `POST /template-registrations` | 양식 등록 요청 생성 | 사용자 세션 | 사용자 | RegistrationCreate | 201 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| `GET /template-registrations/{registration_id}` | 양식 등록 진행 상태 조회 | 사용자 세션 | 사용자 | — | 200 Registration | 401, 403, 404, 422, 500, 503 |
| `PATCH /template-registrations/{registration_id}` | 양식 등록 내용 수정 | 사용자 세션 | 사용자 | RegistrationUpdate | 200 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /template-registrations/{registration_id}/analyze` | 양식 분석 재시도 | 사용자 세션 | 사용자 | ExpectedRevision | 202 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /template-registrations/{registration_id}/validate` | 양식 검증 | 사용자 세션 | 사용자 | RegistrationValidate | 202 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /template-registrations/{registration_id}/cancel` | 양식 등록 취소 | 사용자 세션 | 사용자 | ExpectedRevision | 200 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /template-registrations/{registration_id}/activate` | 양식 활성화 | 사용자 세션 | 사용자 | RegistrationActivate | 201 TemplateVersionSummary | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /templates/from-revision` | 보고서 버전으로 양식 만들기 | 사용자 세션 | 사용자 | RevisionForkInput | 201 Registration | 401, 403, 404, 409, 413, 422, 500, 503 |

### 업무·예약 · 16개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /dashboard` | 통합 메인 조회 | 가입자 | 사용자 | — | 200 Dashboard | 401, 403, 500 |
| `GET /workflows` | 업무 전체 이력 조회 | 본인/허용 역할 | 사용자 | — | 200 WorkflowList | 400, 401, 403, 422, 500 |
| `POST /workflows` | 즉시 작성 업무 시작 | 작성자 | 사용자 | StartInput | 201 StartResult | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /workflows/{workflow_id}` | 업무 상세 조회 | 허용 역할 | 사용자 | — | 200 Workflow | 400, 401, 403, 404, 422, 500 |
| `GET /workflows/{workflow_id}/runs` | 업무별 작성 실행 이력 조회 | 허용 역할 | 사용자 | — | 200 RunList | 400, 401, 403, 404, 422, 500 |
| `GET /runs/{run_id}` | 작성 실행 상태 조회 | 허용 역할 | 사용자 | — | 200 Run | 400, 401, 403, 404, 422, 500 |
| `POST /runs/{run_id}/resume` | 회사 업무 명시 재개 | 사용자 세션 | 사용자 | ResumeRunInput | 200 Run | 400, 401, 403, 404, 409, 413, 422, 500 |
| `POST /runs/{run_id}/end` | 미승인 작성 실행 종료 | 작성자 | 사용자 | Empty | 200 Run | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /runs/{run_id}/jobs` | 작성 실행의 서버 작업 조회 | 작성자/허용 역할 | 사용자 | — | 200 JobList | 400, 401, 403, 404, 422, 500 |
| `GET /jobs/{job_id}` | 서버 작업 상태 조회 | 허용 역할 | 사용자 | — | 200 Job | 400, 401, 403, 404, 422, 500 |
| `POST /jobs/{job_id}/retry` | 실패 작업 재시도 | 해당 작업 해결 권한 | 사용자 | RetryInput | 202 Job | 400, 401, 403, 404, 409, 422, 500, 503, 413 |
| `GET /schedules` | 정기 보고 일정 조회 | 본인 | 사용자 | — | 200 ScheduleList | 400, 401, 403, 422, 500 |
| `POST /schedules` | 정기 보고 일정 등록 | 본인 | 사용자 | ScheduleInput | 201 Schedule | 400, 401, 403, 404, 409, 422, 500, 413 |
| `PATCH /schedules/{schedule_id}` | 정기 보고 일정 변경 | 소유자 | 사용자 | SchedulePatch | 200 Schedule | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /schedules/{schedule_id}/occurrences` | 예약 실행 회차 조회 | 소유자 | 사용자 | — | 200 OccurrenceList | 400, 401, 403, 404, 422, 500 |
| `POST /occurrences/{occurrence_id}/cancel` | 미실행 회차 취소 | 소유자 | 사용자 | Empty | 200 Occurrence | 400, 401, 403, 404, 409, 422, 500, 413 |

### 자료·음성·PC · 29개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `POST /uploads` | 파일 업로드 용량 예약 | 가입자 | 사용자 | UploadInput | 201 Upload | 400, 401, 403, 404, 409, 413, 422, 500 |
| `PUT /uploads/{upload_id}/content` | 예약 파일 바이트 전송 | 예약 소유자 | 사용자 | 파일 | 200 Upload | 400, 401, 403, 404, 409, 413, 422, 500 |
| `DELETE /uploads/{upload_id}` | 미사용 업로드 예약 해제 | 예약 소유자 | 사용자 | — | 200 Empty | 400, 401, 403, 404, 409, 422, 500 |
| `GET /runs/{run_id}/inputs` | 선택 입력 자료 상태 조회 | 작성자/허용 검토자 | 사용자 | — | 200 InputList | 400, 401, 403, 404, 422, 500 |
| `POST /runs/{run_id}/inputs` | 실제 입력 대상 등록 | 작성자 | 사용자 | InputSelection | 201 InputItem | 400, 401, 403, 404, 409, 413, 422, 500 |
| `PATCH /runs/{run_id}/inputs/role-selection` | 기존 입력의 역할 선택 교체 | 현재 업무 쓰기 권한자 | 사용자 | InputRoleSelection | 200 InputRoleSelectionResult | 400, 401, 403, 404, 409, 413, 422, 500 |
| `POST /inputs/{input_id}/upload` | 업로드 파일을 입력에 연결 | 작성자 | 사용자 | UploadLink | 202 InputItem | 400, 401, 403, 404, 409, 413, 422, 500 |
| `POST /inputs/{input_id}/actions` | 입력 재확보 또는 제외 | 작성자 | 사용자 | InputAction | 200 InputItem | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /runs/{run_id}/input-selection/complete` | 입력 선택 종료 | 작성자 | 사용자 | SelectionClosed | 200 Run | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /documents` | 원본 문서 검색·조회 | 허용 역할 | 사용자 | — | 200 DocumentList | 400, 401, 403, 422, 500 |
| `PATCH /documents/{document_id}/tracking` | 중요 원본 변경 추적 설정 | 작성자 | 사용자 | TrackInput | 200 Document | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /documents/{document_id}/versions` | 원본 버전 목록 조회 | 허용 역할 | 사용자 | — | 200 DocumentVersionList | 400, 401, 403, 404, 422, 500 |
| `GET /documents/{document_id}/diff` | 원본 버전 비교 | 허용 역할 | 사용자 | — | 200 VersionDiff | 400, 401, 403, 404, 422, 500 |
| `POST /documents/{document_id}/restore` | 과거 원본 내부 복원 | 작성자 | 사용자 | RestoreInput | 201 DocumentVersion | 400, 401, 403, 404, 409, 413, 422, 500 |
| `GET /files/{file_ref_id}` | 허용된 파일 다운로드 | 허용 역할 | 사용자 | — | 200 파일 | 400, 401, 403, 404, 409, 422, 500 |
| `POST /devices/heartbeat` | 등록 기기 활성 신호 | 본인 기기 | 사용자 | DeviceInput | 200 Device | 400, 401, 403, 404, 422, 500, 413 |
| `GET /devices/{device_id}/commands` | PC 파일 요청 조회 | 본인 기기 | 사용자 | — | 200 PcCommandList | 400, 401, 403, 404, 422, 500 |
| `POST /pc-commands/{command_id}/claim` | PC 파일 조작 실행권 확보 | 본인 기기 | 사용자 | PcClaim | 200 PcClaimResult | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /pc-commands/{command_id}/result` | PC 파일 조작 결과 제출 | 본인 기기 | 사용자 | PcResult | 200 PcCommand | 400, 401, 403, 404, 409, 413, 422, 500 |
| `POST /runs/{run_id}/recordings` | 녹음 시작 등록 | 작성자 | 사용자 | RecordingInput | 201 Recording | 400, 401, 403, 404, 409, 413, 422, 500 |
| `PUT /recordings/{recording_id}/chunks/{seq}` | 녹음 조각 전송 | 작성자 | 사용자 | ChunkInput | 200 Recording | 400, 401, 403, 404, 409, 413, 422, 500 |
| `GET /recordings/{recording_id}` | 녹음 수신 상태 조회 | 작성자 | 사용자 | — | 200 Recording | 400, 401, 403, 404, 422, 500 |
| `POST /recordings/{recording_id}/finish` | 녹음 종료 및 전사 등록 | 작성자 | 사용자 | FinishRecording | 202 Recording | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /recordings/{recording_id}/interrupt` | 녹음 중단 기록 | 작성자 | 사용자 | Empty | 200 Recording | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /transcripts/{transcript_id}` | 읽기 전용 전사 조회 | 권한 있는 작성자/검토자 | 사용자 | — | 200 Transcript | 400, 401, 403, 404, 422, 500 |
| `POST /inputs/{input_id}/failure` | 실제 입력 실패 기록 | 작성자 | 사용자 | InputFailure | 200 InputItem | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /companies/{company_id}/pc-input-sources` | 회사별 개인 PC 입력 출처 목록 조회 | 대상별 권한 | 사용자 | — | 200 CompanyPcInputSourceList | 401, 403, 404, 422, 500 |
| `POST /companies/{company_id}/pc-input-sources` | 개인 PC 입력 출처를 회사에 지정 | 대상별 권한 | 사용자 | CompanyPcInputSourceDesignationInput | 201 CompanyPcInputSource | 401, 403, 404, 409, 422, 500 |
| `POST /companies/{company_id}/pc-input-sources/{designation_id}/revoke` | 회사별 개인 PC 입력 출처 지정 철회 | 대상별 권한 | 사용자 | CompanyPcInputSourceRevokeInput | 200 CompanyPcInputSource | 401, 403, 404, 409, 422 |

### 보고서·검토 · 24개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /reports/{report_id}` | 보고서 정보 조회 | 작성자/배정 검토자 | 사용자 | — | 200 Report | 400, 401, 403, 404, 422, 500 |
| `GET /reports/{report_id}/revisions` | 보고서 정식 버전 목록 | 허용 역할 | 사용자 | — | 200 RevisionList | 400, 401, 403, 404, 422, 500 |
| `GET /report-revisions/{revision_id}` | 정식 보고서 버전 조회 | 허용 역할 | 사용자 | — | 200 Revision | 400, 401, 403, 404, 422, 500 |
| `GET /reports/{report_id}/diff` | 보고서 버전 비교 | 허용 역할 | 사용자 | — | 200 VersionDiff | 400, 401, 403, 404, 422, 500 |
| `POST /reports/{report_id}/restore` | 보고서 내부 복원 | 작성자 | 사용자 | RestoreInput | 201 Revision | 400, 401, 403, 404, 409, 422, 500, 413, 503 |
| `POST /reports/{report_id}/edits` | 보고서 편집 시작 | 작성자 | 사용자 | EditStart | 201 EditSession | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /edits/{edit_id}` | 편집 상태·임시 내용 조회 | 작성자 | 사용자 | — | 200 EditSession | 400, 401, 403, 404, 422, 500 |
| `PUT /edits/{edit_id}/draft` | 편집 임시 저장 | 작성자 | 사용자 | DraftInput | 200 EditSession | 400, 401, 403, 404, 409, 422, 500, 413, 503 |
| `POST /edits/{edit_id}/heartbeat` | 편집 중 신호 갱신 | 작성자 | 사용자 | EditHeartbeat | 200 EditSession | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /edits/{edit_id}/commit` | 편집 내용 정식 확정 | 작성자 | 사용자 | DraftCommit | 201 Revision | 400, 401, 403, 404, 409, 422, 500, 413, 503 |
| `POST /edits/{edit_id}/choice` | 승인 선행 후 작성자 선택 | 작성자 | 사용자 | EditChoice | 200 EditSession | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /edits/{edit_id}/cancel` | 임시 편집 취소 | 작성자 | 사용자 | DraftCommit | 200 EditSession | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /report-revisions/{revision_id}/checks` | AI 검수 결과 조회 | 권한 있는 작성자/검토자 | 사용자 | — | 200 CheckList | 400, 401, 403, 404, 409, 422, 500 |
| `POST /reports/{report_id}/rechecks` | 필요 항목 AI 재검수 | 작성자 | 사용자 | CheckInput | 202 JobRef | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /report-revisions/{revision_id}/outputs` | 승인용 출력물 준비 | 작성자 | 사용자 | OutputRequest | 202 JobRef | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /report-revisions/{revision_id}/outputs` | 대상별 출력물 조회 | 작성자/배정 검토자 | 사용자 | — | 200 OutputList | 400, 401, 403, 404, 422, 500 |
| `PUT /reports/{report_id}/reviewer` | 독립 보고서 검토자 배정 | 작성자 | 사용자 | ReviewerInput | 200 ReviewerAssignment | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /reports/{report_id}/review-requests` | 고정 출력물 검토 요청 | 작성자 | 사용자 | ReviewCreate | 201 ReviewSummary | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /review-requests` | 검토 요청 목록 조회 | 배정 검토자/작성자 | 사용자 | — | 200 ReviewList | 400, 401, 403, 422, 500 |
| `GET /review-requests/{review_id}` | 검토 상세·판정 이력 조회 | 배정 검토자/작성자 | 사용자 | — | 200 ReviewDetail | 400, 401, 403, 404, 422, 500, 503 |
| `POST /review-requests/{review_id}/sensitive-warning-acknowledgements` | 현재 Revision의 민감 WARN 확인 | 현재 배정된 독립 검토자 | 사용자 | SensitiveWarningAcknowledgementInput | 201 SensitiveWarningAcknowledgement | 400, 401, 403, 404, 409, 422, 500, 503 |
| `POST /review-requests/{review_id}/approve` | 보고서 승인 | 독립 검토자 | 사용자 | ReviewApprove | 201 Approval | 400, 401, 403, 404, 409, 422, 500, 413, 503 |
| `POST /review-requests/{review_id}/reject` | 보고서 반려 | 독립 검토자 | 사용자 | ReviewReject | 200 ReviewSummary | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /reports/{report_id}/finalize` | 개인 보고서 확정 | 개인 소유자 | 사용자 | PersonalFinalizeInput | 201 PersonalFinalization | 401, 403, 404, 409, 413, 422, 500, 503 |

### 전달·증빙·알림 · 19개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /reports/{report_id}/approvals` | 승인 이력 조회 | 작성자/허용 검토자 | 사용자 | — | 200 ApprovalList | 400, 401, 403, 404, 422, 500 |
| `GET /approvals/{approval_id}/delivery` | 승인본 전달·저장 결과 조회 | 작성자/허용 검토자 | 사용자 | — | 200 DeliverySummary | 400, 401, 403, 404, 422, 500 |
| `POST /jobs/{job_id}/reconcile` | 불명확한 외부 결과 대조 | 해당 작업 해결 권한 | 사용자 | UnknownResolution | 202 Job | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /received-reports` | 수신 보고서 목록 조회 | 가입 당시 전달 대상 | 사용자 | — | 200 ReceivedList | 400, 401, 403, 422, 500 |
| `GET /received-reports/{recipient_id}` | 수신 보고서 열람 | 해당 수신자 | 사용자 | — | 200 ReceivedReport | 400, 401, 403, 404, 422, 500 |
| `POST /received-reports/{recipient_id}/view` | 서비스 열람 기록 | 해당 수신자 | 사용자 | Empty | 200 Receipt | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /received-reports/{recipient_id}/confirm` | 전달 건 수신 확인 | 해당 수신자 | 사용자 | Empty | 200 Receipt | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /evidence-tasks` | 배정 증빙 목록 조회 | 담당자/독립 판정자 | 사용자 | — | 200 EvidenceList | 400, 401, 403, 422, 500 |
| `GET /evidence-tasks/{task_id}` | 증빙 조건·상태 조회 | 허용 역할 | 사용자 | — | 200 EvidenceTask | 400, 401, 403, 404, 422, 500 |
| `GET /evidence-tasks/{task_id}/submissions` | 증빙 제출 기록 조회 | 허용 역할 | 사용자 | — | 200 EvidenceSubmissionList | 400, 401, 403, 404, 422, 500 |
| `POST /evidence-tasks/{task_id}/submissions` | 링크·설명·값 증빙 제출 | 배정 담당자 | 사용자 | EvidenceSubmit | 201 EvidenceSubmission | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /evidence-tasks/{task_id}/decisions` | 독립 증빙 판정 | 독립 증빙 판정자 | 사용자 | EvidenceJudge | 201 EvidenceDecision | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /requests` | 사용자 요청 목록 조회 | 본인 | 사용자 | — | 200 RequestList | 400, 401, 403, 422, 500 |
| `GET /requests/{request_id}` | 요청 상세·완료 조건 조회 | 본인 | 사용자 | — | 200 Request | 400, 401, 403, 404, 422, 500 |
| `GET /confirmations` | 본인 확인 기록 조회 | 본인 | 사용자 | — | 200 ConfirmationList | 400, 401, 403, 422, 500 |
| `POST /confirmations/{confirmation_id}/correction-requests` | 확인 기록 정정 요청 | 본인 | 사용자 | CorrectionInput | 202 CorrectionRequest | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /requests/{request_id}/acknowledge` | 일반 알림 명시 확인 | 본인 대상 사용자 | 사용자 | Empty | 200 Confirmation | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /workflows/{workflow_id}/notification-preferences` | 본인 업무별 알림 간격 조회 | 업무 접근 권한 있는 본인 | 사용자 | — | 200 WorkflowNotificationPreference | 400, 401, 403, 404, 422, 500 |
| `PATCH /workflows/{workflow_id}/notification-preferences` | 본인 업무별 알림 간격 변경 | 업무 접근 권한 있는 본인 | 사용자 | WorkflowNotificationPreferencePatch | 200 WorkflowNotificationPreference | 400, 401, 403, 404, 409, 422, 500, 413 |

### 문의 · 3개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `POST /support/tickets` | 문의 등록 | 사용자 세션 | 사용자 | SupportInput | 200 SupportTicket | 401, 403, 404, 409, 413, 422 |
| `GET /support/tickets` | 내 문의 목록 조회 | 사용자 세션 | 사용자 | — | 200 SupportList | 401, 422 |
| `GET /support/tickets/{ticket_id}` | 내 문의 상세 조회 | 사용자 세션 | 사용자 | — | 200 SupportTicket | 401, 404, 409, 422 |

### 회사·구성원·자료 · 23개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /companies/mine` | 내 소속 회사 조회 | 사용자 세션 | 사용자 | — | 200 MyCompanyList | 401, 403, 404, 422, 500, 503 |
| `GET /admin/companies/{company_id}/members` | 회사 구성원 조회 | 회사 관리자 | 사용자 | — | 200 CompanyMemberList | 401, 403, 404, 422, 500, 503 |
| `POST /admin/companies/{company_id}/members/lookup` | 회사 구성원 검색 | 회사 관리자 | 사용자 | CompanyLookupInput | 200 CompanyLookupResult | 401, 403, 404, 409, 413, 422, 500, 503, 429 |
| `PUT /admin/companies/{company_id}/members/{user_id}` | 회사 구성원 소속 변경 | 회사 관리자 | 사용자 | CompanyMembershipSet | 200 CompanyMember | 401, 403, 404, 409, 413, 422, 500, 503 |
| `PATCH /admin/companies/{company_id}` | 회사명 변경 | 회사 관리자 | 사용자 | CompanyRename | 200 Company | 401, 403, 404, 409, 413, 422, 500, 503 |
| `GET /admin/companies/{company_id}/teams` | 회사 팀 목록 조회 | 회사 관리자 | 사용자 | — | 200 CompanyTeamList | 401, 403, 404, 422, 500, 503 |
| `POST /admin/companies/{company_id}/teams` | 회사 팀 생성 | 회사 관리자 | 사용자 | CompanyTeamCreate | 201 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/teams/attach` | 기존 팀 연결 | 회사 관리자 | 사용자 | CompanyTeamAttach | 200 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| `PUT /admin/companies/{company_id}/teams/{org_id}/members/{user_id}` | 회사 팀 소속 변경 | 회사 관리자 | 사용자 | TeamMembershipSet | 200 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/teams/{org_id}/retire` | 회사 팀 종료 | 회사 관리자 | 사용자 | CompanyTeamRetire | 200 CompanyTeam | 401, 403, 404, 409, 413, 422, 500, 503 |
| `GET /admin/companies/{company_id}/work-summary` | 회사 업무 요약 조회 | 회사 관리자 | 사용자 | — | 200 CompanyWorkSummary | 401, 403, 404, 422, 500, 503 |
| `GET /admin/companies/{company_id}/workflows` | 회사 업무 목록 조회 | 회사 관리자 | 사용자 | — | 200 CompanyWorkItemList | 401, 403, 404, 422, 500, 503 |
| `GET /admin/companies/{company_id}/usage` | 회사 사용량 조회 | 회사 관리자 | 사용자 | — | 200 CompanyUsage | 401, 403, 404, 422, 500, 503 |
| `GET /companies/{company_id}/assets` | 회사 자료 목록 조회 | 권한 있는 회사 구성원 | 사용자 | — | 200 CompanyAssetList | 401, 403, 404, 422, 500, 503 |
| `POST /admin/companies/{company_id}/documents` | 회사 문서 등록 | 회사 관리자 | 사용자 | CompanyDocumentImport | 201 CompanyDocumentResult | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/documents/copy` | 개인 문서를 회사로 복사 | 회사 관리자 | 사용자 | CompanyCopyInput | 201 CompanyDocumentResult | 401, 403, 404, 409, 413, 422, 500, 503 |
| `GET /admin/companies/{company_id}/grants` | 회사 자료 권한 조회 | 회사 관리자 | 사용자 | — | 200 CompanyGrantList | 401, 403, 404, 422, 500, 503 |
| `PUT /admin/companies/{company_id}/grants` | 회사 자료 권한 변경 | 회사 관리자 | 사용자 | CompanyGrantSet | 200 CompanyGrant | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/workflows/{workflow_id}/reassign` | 회사 업무 담당자 변경 | 회사 관리자 | 사용자 | ReassignInput | 200 CompanyWorkItem | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/schedules/{schedule_id}/reassign` | 회사 예약 담당자 변경 | 회사 관리자 | 사용자 | CompanyScheduleReassign | 200 CompanyScheduleSummary | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/assets/delete-preview` | 회사 자료 삭제 영향 확인 | 회사 관리자 | 사용자 | CompanyAssetRef | 200 CompanyAssetDeletePreview | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /admin/companies/{company_id}/assets/delete` | 회사 자료 삭제 | 회사 관리자 | 사용자 | CompanyAssetDeleteConfirm | 202 CompanyAssetDeletion | 401, 403, 404, 409, 413, 422, 500, 503 |
| `PATCH /admin/companies/{company_id}/templates/{template_id}` | 회사 양식 사용 여부 변경 | 회사 관리자 | 사용자 | TemplateVersionEnable | 200 TemplateVersionSummary | 401, 403, 404, 409, 413, 422, 500, 503 |

### 관리자 · 11개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `POST /admin/organizations/{org_id}/members/lookup` | 팀 관리자의 정확한 이메일 가입자 조회 | 팀 관리자 | 사용자 | TeamMemberLookupInput | 200 TeamMemberLookupResult | 401, 403, 404, 413, 422, 429, 500, 503 |
| `PUT /admin/organizations/{org_id}/members/{user_id}` | 팀 관리자의 일반 멤버 등록 | 팀 관리자 | 사용자 | TeamMemberAddInput | 200 TeamMemberLookupResult | 401, 403, 404, 409, 413, 422, 500 |
| `GET /admin/organizations/{org_id}/members` | 팀 관리 대상 구성원 조회 | 해당 팀의 활성 팀 관리자. 활성 팀원의 표시 이름과 전체 알림 제외 상태만 반환한다. | 사용자 | — | 200 AdminTeamMemberList | 400, 401, 404, 422, 500 |
| `GET /admin/organizations/{org_id}/users/{user_id}/absences` | 팀 구성원 부재 기간 조회 | 해당 팀의 활성 팀 관리자. 현재 팀에 속한 활성 사용자의 부재 기간만 반환하며 사유와 의료 정보는 수집하지 않는다. | 사용자 | — | 200 AbsenceList | 400, 401, 404, 422, 500 |
| `GET /admin/organizations/{org_id}/confirmations` | 조직 확인 현황 조회 | 팀 관리자 | 사용자 | — | 200 ConfirmationList | 400, 401, 403, 404, 422, 500 |
| `POST /admin/organizations/{org_id}/alert-exclusions` | 사용자 전체 알림 제외 설정 | 팀 관리자 | 사용자 | AdminExclude | 200 Empty | 400, 401, 403, 404, 409, 422, 500, 413 |
| `PATCH /admin/organizations/{org_id}/users/{user_id}/absences/{absence_id}` | 조직 사용자 부재 정정 | 팀 관리자 | 사용자 | AbsenceInput | 200 Absence | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /admin/organizations/{org_id}/confirmations/{confirmation_id}/decisions` | 관리자 확인 기록 정정 | 팀 관리자 | 사용자 | CorrectionDecision | 200 Confirmation | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /admin/organizations/{org_id}/dictionaries` | 팀 단어집 목록 조회 | 팀 관리자 | 사용자 | — | 200 DictionaryList | 400, 401, 403, 404, 422, 500 |
| `POST /admin/organizations/{org_id}/dictionaries` | 팀 단어집 등록 | 팀 관리자 | 사용자 | DictionaryInput | 201 Dictionary | 400, 401, 403, 404, 409, 422, 500, 413 |
| `PUT /admin/organizations/{org_id}/dictionaries/{dictionary_id}` | 팀 단어집 변경 | 팀 관리자 | 사용자 | DictionaryInput | 200 Dictionary | 400, 401, 403, 404, 409, 422, 500, 413 |

### 보안·분류 · 9개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `POST /documents/{document_id}/classification/preview` | 문서 등급 변경 영향 미리보기 | 대상별 권한 | 사용자 | ClassificationPreviewInput | 200 ClassificationPreview | 401, 403, 404, 409, 422 |
| `PUT /sources/{source_id}/classification-defaults/{scope_type}/{scope_id}` | 자동 수집 출처의 범위별 기본 등급 변경 | 대상별 권한 | 사용자 | SourceClassificationDefaultInput | 200 SourceClassificationDefault | 401, 403, 404, 409, 422 |
| `GET /companies/{company_id}/pc-input-sources/{designation_id}/classification-default` | 회사별 PC 입력 출처 기밀 기본값 조회 | 대상별 권한 | 사용자 | — | 200 CompanyPcInputSource | 401, 403, 404 |
| `PUT /companies/{company_id}/pc-input-sources/{designation_id}/classification-default` | 회사별 PC 입력 출처 기밀 기본값 변경 | 대상별 권한 | 사용자 | CompanyPcInputSourceDefaultInput | 200 CompanyPcInputSource | 401, 403, 404, 409, 422 |
| `POST /documents/{document_id}/classification/requests` | 문서 등급 변경 요청 | 대상별 권한 | 사용자 | ClassificationRequestInput | 201 ClassificationRequest | 401, 403, 404, 409, 422 |
| `POST /reports/{report_id}/classification/preview` | 보고서 등급 상향 영향 미리보기 | 대상별 권한 | 사용자 | ClassificationPreviewInput | 200 ClassificationPreview | 401, 403, 404, 409, 422 |
| `POST /reports/{report_id}/classification/requests` | 보고서 등급 변경 요청 | 대상별 권한 | 사용자 | ClassificationRequestInput | 201 ClassificationRequest | 401, 403, 404, 409, 422 |
| `GET /classification-requests` | 등급 변경 요청 목록 | 대상별 권한 | 사용자 | — | 200 ClassificationRequestList | 401, 403, 422 |
| `POST /classification-requests/{request_id}/decision` | 등급 변경 승인 또는 반려 | 대상별 권한 | 사용자 | ClassificationDecisionInput | 200 ClassificationRequest | 401, 403, 404, 409, 422 |

### 백업·삭제 · 13개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `POST /report-revisions/{revision_id}/backups` | 복구용 백업 준비 | 작성자 | 사용자 | Empty | 202 JobRef | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /report-revisions/{revision_id}/backups` | 복구용 백업 목록 조회 | 작성자 | 사용자 | — | 200 BackupList | 400, 401, 403, 404, 422, 500 |
| `GET /backups/{backup_id}` | 복구용 백업 상세 조회 | 권한 있는 소유자 | 사용자 | — | 200 BackupPackage | 400, 401, 403, 404, 422, 500 |
| `POST /backups/imports` | 외부 백업 재등록 | 작성자 | 사용자 | BackupImport | 200 BackupImportResult | 400, 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /backup-checks` | 외부 백업 확인 작업 등록 | 작성자 | 사용자 | BackupCheckInput | 202 JobRef | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /report-revisions/{revision_id}/backup-checks` | 외부 백업 확인 결과 조회 | 작성자 | 사용자 | — | 200 BackupCheckList | 400, 401, 403, 404, 422, 500 |
| `POST /requests/{request_id}/acknowledge-deletion` | 예정 삭제 확인 | 본인 | 사용자 | Empty | 200 Request | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /deletions/preview` | 삭제 영향 범위 조회 | 소유자 | 사용자 | DeletePreviewInput | 200 DeleteImpact | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /deletions/{deletion_id}/confirm` | 삭제 최종 확인 | 소유자 | 사용자 | DeleteConfirm | 202 Deletion | 400, 401, 403, 404, 409, 422, 500, 413 |
| `GET /deletions/{deletion_id}` | 삭제 작업 상태 조회 | 허용 소유자 | 사용자 | — | 200 Deletion | 400, 401, 403, 404, 422, 500 |
| `POST /deletions/{deletion_id}/teams/{org_id}/backup` | 팀 백업 다운로드 | 탈퇴 미리보기에 포함된 마지막 팀 관리자 | 사용자 | TeamBackupExport | 200 파일 | 401, 403, 404, 409, 413, 422, 500 |
| `POST /report-revisions/{revision_id}/backup-preservation` | 버전별 PDF 단독 보존 선택 | 소유 작성자 | 사용자 | BackupPreservationInput | 200 BackupPreservationChoice | 400, 401, 403, 404, 409, 422, 500, 413 |
| `POST /backups/import-v2` | 소유자 백업 가져오기 | 사용자 세션 | 사용자 | OwnerBackupImport | 201 OwnerBackupResult | 401, 403, 404, 409, 413, 422, 500, 503 |

### 서비스 운영자 · 23개

| 요청 | 기능 | 권한 | FE | 본문 | 성공 응답 | 오류 |
|---|---|---|---|---|---|---|
| `GET /ops/support/tickets` | 운영자 문의 목록 조회 | 서비스 운영자 | 운영자 | — | 200 SupportList | 401, 403, 404, 409, 422 |
| `GET /ops/support/tickets/{ticket_id}` | 운영자 문의 상세 조회 | 서비스 운영자 | 운영자 | — | 200 OpsSupportTicket | 401, 403, 404, 409, 422 |
| `POST /ops/support/tickets/{ticket_id}/replies` | 문의 답변 등록 | 서비스 운영자 | 운영자 | SupportReplyInput | 200 SupportReply | 401, 503, 403, 404, 409, 422 |
| `POST /ops/auth/google/start` | 운영자 Google 로그인 시작 | 로그인 절차 | 운영자 | — | 200 Redirect | 401, 404, 409, 422 |
| `GET /ops/auth/google/callback` | 운영자 Google 로그인 콜백 | 로그인 절차 | 없음 | — | 303 리디렉션 | — |
| `POST /ops/auth/logout` | 운영자 로그아웃 | 운영자 세션 | 운영자 | — | 200 Empty | 401, 403 |
| `GET /ops/teams` | 팀 목록 조회 | 서비스 운영자 | 운영자 | — | 200 OpsTeamList | 401, 403, 422, 500 |
| `POST /ops/teams` | 팀 등록 | 서비스 운영자 | 운영자 | OpsTeamCreate | 201 OpsTeam | 400, 401, 403, 409, 413, 422, 500, 404 |
| `POST /ops/teams/{org_id}/retire` | 팀 제거 | 서비스 운영자 | 운영자 | OpsTeamRetire | 200 OpsTeam | 400, 401, 403, 409, 413, 422, 500, 404 |
| `PUT /ops/teams/{org_id}/members/{user_id}` | 팀 구성원·팀 관리자 변경 | 서비스 운영자 | 운영자 | OpsMembershipSet | 200 OpsTeam | 400, 401, 403, 404, 409, 413, 422, 500 |
| `GET /ops/teams/{org_id}/members` | 팀 구성원·소속 조회 | 서비스 운영자 | 운영자 | — | 200 OpsTeamMembers | 401, 403, 404, 422, 500 |
| `POST /ops/users/lookup` | 정확한 이메일로 가입 사용자 조회 | 서비스 운영자 | 운영자 | OpsUserLookup | 200 OpsUserLookupResult | 400, 401, 403, 404, 413, 422, 500 |
| `GET /ops/users/{user_id}/ai-usage` | 개인별 AI 사용량 조회 | 서비스 운영자 | 운영자 | — | 200 OpsUserAiUsage | 401, 403, 404, 422, 500 |
| `GET /ops/usage` | 서비스·개인 저장량 및 팀 필터 조회 | 서비스 운영자 | 운영자 | — | 200 OpsUsage | 401, 403, 422, 500, 404 |
| `GET /ops/companies` | 회사 목록 조회 | 서비스 운영자 | 운영자 | — | 200 CompanyList | 401, 403, 404, 422, 500, 503 |
| `POST /ops/companies` | 회사 등록 | 서비스 운영자 | 운영자 | CompanyCreate | 201 Company | 401, 403, 404, 409, 413, 422, 500, 503 |
| `GET /ops/companies/{company_id}/members` | 회사 구성원 목록 조회 | 서비스 운영자 | 운영자 | — | 200 CompanyMemberList | 401, 403, 404, 422, 500, 503 |
| `PUT /ops/companies/{company_id}/members/{user_id}` | 회사 소속 변경 | 서비스 운영자 | 없음 | CompanyMembershipSet | 200 CompanyMember | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /ops/companies/{company_id}/recover-admin` | 회사 관리자 복구 | 서비스 운영자 | 운영자 | CompanyMemberRecovery | 200 Company | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /ops/companies/{company_id}/retire-preview` | 회사 종료 영향 확인 | 서비스 운영자 | 운영자 | ExpectedRevision | 200 CompanyRetirePreview | 401, 403, 404, 409, 413, 422, 500, 503 |
| `POST /ops/companies/{company_id}/retire` | 회사 종료 처리 | 서비스 운영자 | 운영자 | CompanyRetireConfirm | 202 CompanyPurge | 401, 403, 404, 409, 413, 422, 500, 503 |
| `GET /ops/companies/{company_id}/purge/{purge_id}` | 회사 데이터 정리 상태 조회 | 서비스 운영자 | 운영자 | — | 200 CompanyPurge | 401, 403, 404, 422, 500, 503 |
| `GET /ops/companies/{company_id}/usage` | 운영자 회사 사용량 조회 | 서비스 운영자 | 없음 | — | 200 CompanyUsage | 401, 403, 404, 422, 500, 503 |

