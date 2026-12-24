# 해줘 API 계약

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.40 |
| 갱신일 | 2026-12-24 |
| 책임 | HTTP 요청·응답·권한·오류 계약; 기계 계약은 OpenAPI |
| 기준 | [기능 요구사항 v3.30](feature-specification.md), [유스케이스 v2.24](use-cases.md), [시스템 구조도 v2.36](system-architecture.md), [OpenAPI 1.25.1](openapi.yaml), [기술 스택](tech-stack.md), ADR-003~005, [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md), [ADR-029](adr/ADR-029.md), [AGENTS.md](AGENTS.md) |
| 상태 | 현행 설계 기준 |

---

**목차**

- [1. 공통 통신 계약](#1-공통-통신-계약)
- [2. 공통 오류와 상태 전달](#2-공통-오류와-상태-전달)
- [3. 기능별 API 계약](#3-기능별-api-계약)
  - [3.1 인증·설정](#31-인증설정)
  - [3.2 업무·예약](#32-업무예약)
  - [3.3 자료·음성·PC](#33-자료음성pc)
  - [3.4 보고서·검토](#34-보고서검토)
  - [3.5 전달·증빙·알림](#35-전달증빙알림)
  - [3.6 팀 관리자](#36-팀-관리자)
  - [3.7 백업·삭제](#37-백업삭제)
  - [3.8 공통 상태](#38-공통-상태)
  - [3.9 서비스 운영 관리](#39-서비스-운영-관리)
  - [3.10 문서 기밀 등급](#310-문서-기밀-등급)
- [4. 데이터 계약](#4-데이터-계약)
  - [4.1 공통 응답·인증·설정](#41-공통-응답인증설정)
  - [4.2 업무·일정·요청](#42-업무일정요청)
  - [4.3 입력 자료·원본·녹음·PC](#43-입력-자료원본녹음pc)
  - [4.4 보고서·편집·검토](#44-보고서편집검토)
  - [4.5 전달·외부 저장·증빙](#45-전달외부-저장증빙)
  - [4.6 사용자 확인·관리자](#46-사용자-확인관리자)
  - [4.7 백업·삭제·공통 상태](#47-백업삭제공통-상태)
  - [4.8 목록 조회 및 추가 입력](#48-목록-조회-및-추가-입력)
  - [4.9 추가 계약 구조](#49-추가-계약-구조)
  - [4.10 서비스 운영 데이터 계약](#410-서비스-운영-데이터-계약)
  - [4.11 출력 레이아웃 간격](#411-출력-레이아웃-간격)
- [5. 주요 요청 예시와 구현 경계](#5-주요-요청-예시와-구현-경계)
- [6. 상세 설계 및 검증 범위](#6-상세-설계-및-검증-범위)
- [7. OpenAPI 읽는 법과 용어](#7-openapi-읽는-법과-용어)
- [8. 전체 API 색인](#8-전체-api-색인)

## 신규 기능 계약

변경 요청은 기존 세션·Origin·CSRF와 멱등성 규칙을 적용한다. 응답은 기존 `data`, `request_id`, `server_time` 봉투를 사용한다.

- `GET /me/nickname`은 `{nickname: string|null}`을 반환한다. `PUT /me/nickname`은 `{nickname: string}`을 받아 같은 형태로 반환한다. 금지어·형식 위반은 422, 중복은 409다.
- `GET /reviewers/lookup?nickname=...`은 활성 사용자의 닉네임과 정확히 일치하는 `{user_id, nickname}`을 반환한다. 소속자는 같은 회사에서만, 미소속자는 전체에서 조회한다. 본인 또는 미존재는 404, 검색자 닉네임 미설정은 409 `INVALID_STATE`다.
- `GET /reviewers/search`는 `nickname`(필수, 2~30자), `role`(기본값 `reviewer`), `report_id`, `company_id`, `org_id`를 받는다. 회사 소속자는 같은 회사의 활성 사용자 닉네임을 부분 검색한다. 같은 팀을 우선하고 그 안에서 정확한 일치를 우선해 최대 10명을 반환한다. 미소속자는 전체에서 정확한 일치만 조회한다. report_id가 있으면 해당 업무의 소속을 우선한다. reviewer는 본인을 제외하며 회사 보고서를 지정하면 최신 버전의 작성 참여자도 제외한다. followup_assignee는 report_id가 필수이며 본인과 작성 참여자도 포함한다.
- adminLookupMember, lookupCompanyMember, lookupReviewer, searchReviewers 네 API는 인증 계정 UUID별로 최근 60초 10회, 최근 24시간 100회를 합산 적용한다. 한도 초과 시 대상 검색 전에 429 REQUEST_RATE_LIMIT과 Retry-After를 반환한다. Redis 제한 저장소 장애 시 503 LOOKUP_ADMISSION_UNAVAILABLE을 반환한다.
- 개인 양식 목록과 등록·버전 등록·상태 변경 응답은 기존 Template의 다섯 필드와 필수 boolean `enabled`를 반환한다. 원본 접근이 불가능한 버전은 다시 활성화할 수 없다.
- `GET /templates/mine`, `POST /templates/mine`, `POST /templates/mine/{template_id}/versions`, `PATCH /templates/mine/{template_id}`는 본인 양식만 관리한다. 등록은 multipart 메타데이터·markdown·docx를 사용하고 검증 후 활성화한다. PATCH는 enabled를 변경한다.
- 문의는 최초 등록부터 90일이며 답변으로 기한을 연장하지 않는다. 만료된 문의는 사용자·운영자 목록에서 제외하고 상세 조회는 404 `RESOURCE_NOT_FOUND`를 반환한다. 로그인 사용자의 문의는 `POST /support/tickets`, `GET /support/tickets`, `GET /support/tickets/{ticket_id}`를 사용한다. 운영자의 문의 목록·상세와 답변은 운영 서버의 `GET /ops/support/tickets`, `GET /ops/support/tickets/{ticket_id}`, `POST /ops/support/tickets/{ticket_id}/replies`를 사용한다.
- 개인 양식 등록은 저장 공간 한도 초과 시 413 `STORAGE_QUOTA_EXCEEDED`를 반환한다. 닉네임 변경은 CSRF 검증 실패 시 403 `CSRF_INVALID`를 반환한다.
- 운영 문의 목록·상세·답변은 권한이 없으면 403 `ACCESS_DENIED`를 반환하며, 답변 등록은 연동 서비스 이용 불가 시 503 `INTEGRATION_UNAVAILABLE`을 반환한다.
- 개인 양식 등록과 운영 문의 목록·상세·답변, 닉네임 변경은 인증이 없으면 401 `AUTH_REQUIRED`를 반환한다. 개인 양식 등록은 내용이 유효하지 않으면 422 `INVALID_CONTENT`를 반환한다.
- 운영 문의 상세와 답변은 입력 검증 실패 시 422 `VALIDATION_ERROR`를 반환한다. 답변 대상을 찾을 수 없으면 404 `RESOURCE_NOT_FOUND`를 반환한다.
- 닉네임 변경은 멱등성 충돌이나 허용되지 않은 상태에서 각각 409 `IDEMPOTENCY_CONFLICT`, `INVALID_STATE`를 반환하고, 입력 검증 실패 시 422 `VALIDATION_ERROR`를 반환한다.
- 운영 서버의 `/ops/auth/google/start`, `/ops/auth/google/callback`, `/ops/auth/logout`은 회원 세션과 분리된 운영 로그인을 처리한다. `GET /ops/auth/google/callback`은 로그인 처리 후 303과 `Location` 헤더로 운영 화면에 리다이렉트하며, 인증 성공 시 운영 세션 쿠키를 설정한다.

닉네임은 공백 제거·NFC 및 영문 소문자 비교를 적용한다. 예약어와 욕설을 서버에서 차단하며 `system`, `admin`, `씨발`을 포함한다. 예약어는 정규화 후 전체 일치, 욕설은 포함 여부로 검사한다. 운영 관리 목록은 신규 등록과 변경에 적용한다.

## 1. 공통 통신 계약

브라우저는 동일 출처 `/api/v1`을 Axios로 호출하고 SSE는 EventSource로 수신한다. [OpenAPI](openapi.yaml)가 HTTP 경로·스키마의 기계 판독 기준이다. 회원 앱은 `apps/user/src/shared/api/generated/`, 운영 앱은 `apps/operator/src/shared/api/generated/`에 각각 생성한다. 각 앱의 `scripts/openapi-source.json`에서 원본 리비전과 SHA-256을 확인한다. FE `38b45dd1`의 두 앱은 BE `docs/openapi.yaml` 1.23.0을 사용한다. SHA-256은 `0e7f4c724b1656b6b028672ac425396ed757893a7ff3d6b3ea1a26f9ae69b8cc`다. 운영 앱의 생성 범위는 21개 작업이며 `getOpsCompanyUsage`와 `setOpsCompanyMembership`은 제외한다. 계약 변경 시 두 앱의 생성 결과를 각각 검증한다([ADR-031](adr/ADR-031.md)).

`openapi.yaml` 1.25.1은 현행 HTTP 계약이다. 보고서 등록·구조화 본문·회사 소유권의 상세 계약은 [상세 기능 §15](feature-specification.md#15-보고서회사-소유권-확장-계약), [보고서 인터페이스](reporting-interfaces.md), [보고서·회사 소유권](reporting-ownership.md)을 따른다. 개인 전용 자료의 서버 판정과 owner 확인 결과를 `owner_confirmed`로 구분하고 독립 승인 요청·결정 및 감사 계약을 명시했다. ClassificationRequest 응답의 필수 `can_decide`는 현재 호출자·요청 상태·독립 승인 범위와 회사 PC 미확정 문서의 회사 관리자/등급 관리 권한을 서버가 판정한 UI 힌트이며, 결정 시 서버가 권한을 다시 확인한다. 복구용 백업은 서비스 관리 비공개·암호화 S3의 임시 객체를 사용할 수 있고 최종 확정 전에 원본·파생 정책과 권한을 다시 확인한다. 보고서 검토 상세는 현재 Revision의 안전한 WARN 요약·확인 상태·`can_acknowledge`를 제공하며 배정 검토자의 확인은 승인과 별개다. 미확인 WARN 전달은 같은 Job으로 대기하고 일반 Dispatcher가 현재 정책을 재검사한 뒤 재개한다. VUL-01 보호 값 차단(422)과 검사 모듈 장애(503)도 구분한다. 회사 AI 호출의 정책 차단·provider 설정 누락·회사 예산 설정 누락·잔액 부족 오류 역시 구분한다. 회사 전체 사용량은 기존 `getCompanyUsage`와 `getOpsCompanyUsage` 계약을 사용한다. 새 `approver_user_id` 필드는 추가하지 않는다. 팀·회사·공유·혼합 자료, 입력 상속, 권한·외부 전달·보안 검사는 기존 정책을 유지한다. 앱별 생성 계약은 해당 앱이 사용하는 BE 작업과 스키마를 기준으로 대조한다.

회사 작업은 서버가 현재 회사 상태·활성 소속·자원 권한·담당자를 검사한다. PoC 기능 활성화 환경 변수를 별도 권한 조건으로 사용하지 않는다. 개인 완료는 `private_finalize`, 사내 독립 승인은 `independent_review`로 구분하고, 개인 완료로 승인·발송 이력을 만들지 않는다. 상세 요청·응답은 OpenAPI의 `Registration`, `TemplateDefinition`, `BoundDocument`, `Company` 계열을 기준으로 확인한다.

| 계약 | 기준 |
|---|---|
| 인증 | 같은 도메인의 `haejwo_session` 서버 세션 쿠키(HttpOnly, Secure, SameSite=Lax 설계안). OAuth state·PKCE·OIDC 검증 및 서버 토큰 교환. 쿠키·토큰 원문은 JSON/로그에 없음. |
| 계정 탭 경계 | 보호 경로의 선택 헤더 `X-Haejwo-User`는 탭이 처음 인증한 사용자 UUID이다. 쿠키 인증이 우선이며 헤더 불일치 시 외부 검증/변경 전에 401 `SESSION_EXPIRED`를 반환한다. 헤더 자체는 인증 수단이 아니다. |
| 변경 요청 | 경로/쿼리 검증 후 인증된 변경 요청은 본문 읽기 전에 세션·선택 계정(`X-Haejwo-User`)·Origin 및 `X-CSRF-Token`을 검사한다. 외부 I/O 전 및 DB 확정 시 재검사한다. CSRF 값은 로그인 후 인증된 GET `/me` 응답 헤더로 제공한다. 세션 교체 시 재발급. OAuth callback은 state로 보호. |
| 멱등성 | 변경 명령에 `Idempotency-Key`(1~128자). 같은 사용자/동작/키와 동일 요청은 기존 결과; 다른 내용은 409. 권한과 기한 재검사. 조회, OAuth 진입, 로그아웃·heartbeat는 제외. chunk는 seq+hash도 검사. |
| 버전·경합 | `expected_revision_id`, `expected_draft_version`, 설정/일정 버전 등을 별도 비교. 단순 최신 상태 덮어쓰기 금지. 충돌은 현재 허용된 상태/버전만 반환. |
| 응답 | 성공 `{data,request_id,server_time,state_version?}`. 201 생성, 202 접수/Job 등록(완료 아님), 200 조회/변경 결과, 303 OAuth 리다이렉트. 오류 `{error:{code,message,request_id,origin,stage,resolution_owner,retryable,external_result,details?}}`. 바이너리·SSE는 예외. |
| 조회 | 목록 `items,next_cursor`; 커서 불투명, 제한 범위 기본 20/최대100 설계안. 접근 권한과 만료 재검사. 민감 응답 `Cache-Control: no-store`. |
| 이름·형식 | 복수 리소스/kebab-case URL, JSON snake_case, 상태 lower_snake_case, 오류 UPPER_SNAKE_CASE. UUID, UTC RFC3339, IANA 시간대. 금액/날짜/보고서 본문은 임의 정규화하지 않는다. |
| 오류 | Axios는 공통 오류 표시·인증 정리만 담당한다. 외부 업무 재시도는 Worker의 DB Job 정책으로 처리하며 브라우저가 자동 중복 호출하지 않는다. |

사용자 역할은 업무별로 검사한다. 타인의 자원 존재를 노출하지 않는 404를 사용하고, 자신의 자원에서 금지된 행위는 403을 사용한다. 공개 페이지 `/privacy`는 Next.js 정적/서버 페이지이며 인증 API가 필요 없다. Google 동의 화면과 홈페이지에 링크를 제공한다. 회원 탈퇴 후 API 인증을 재활성화하지 않는다.

**요청 본문 보호 계약** (`app/main.py`, OpenAPI `x-request-body-policy`)

| 형식 | 상한 | 실패 처리 |
|---|---:|---|
| JSON | 2,000,000 bytes | 413 `FILE_SIZE_LIMIT` |
| octet-stream | 50,000,000 bytes | 413 `FILE_SIZE_LIMIT` |
| multipart 전체 | 51,000,000 bytes | 413 `FILE_SIZE_LIMIT` |
| multipart 개별 파일 | 50,000,000 bytes | 413 `FILE_SIZE_LIMIT` |
| multipart 개수 | 파일 최대 1개, 일반 필드 최대 20개 | 파서 제한/형식 오류는 400 `VALIDATION_ERROR`; 필드·스키마 오류는 422 |

본문 길이 헤더만 신뢰하지 않고 스트림 누적 크기를 검사한다. 업무별 파일 개수·용량·녹음·저장 한도와 별개이며 임의 잘라내기·자동 재호출은 금지한다. 보호된 변경은 유효 세션과 CSRF/Origin 검사 전 본문을 읽지 않는다(경로/쿼리 검증은 앞설 수 있음). 로그인 시작은 공개이지만 JSON 한도를 적용한다. 사용자에게 요청 크기/입력 범위 조정 또는 안전한 파일 경로를 안내한다. 외부 Ingress 자체 오류는 API 계약의 JSON 오류로 보장하지 않는다.

**인증 초기 계약**

| 설정 | 초기값 및 처리 |
|---|---|
| 세션 | 절대 유효 24시간, 마지막 검증된 사용자 활동 후 2시간. 발급 시 `sessions.last_activity_at` 기록. 회수·유휴·절대 만료 중 하나라도 충족하면 접근 차단. |
| 인증 요청 | state·nonce·PKCE verifier 및 최초 브라우저 쿠키의 SHA-256을 Redis에 600초 저장한다. callback에서 브라우저 결합을 먼저 검증하고 GETDEL로 원자적 일회 소비한 다음 코드 교환·OIDC 발급자/대상/만료/nonce/서명·검증 이메일/고유 subject를 확인한다. |
| 세션 값 | CSPRNG 32바이트 이상, DB는 해시만 저장. 쿠키 HttpOnly·Secure·SameSite=Lax, Path=/ 및 Domain 미지정. 로그인 성공·계정 전환 시 이전 세션 회수 및 재발급. |
| 활동 갱신 | 인증된 사용자 조작과 사용자가 시작한 녹음·업로드의 실제 진행만. SSE/상태 polling·자동 Job으로 유휴 시간 연장 금지. |
| 변경 요청 | 세션 결합 CSRF 값·Origin 확인. `/me`에서 CSRF 헤더를 재발급 가능. OAuth callback은 별도 state 검증. |

비테스트 OAuth 결합 쿠키는 `__Host-haejwo_oauth` (Secure, HttpOnly, SameSite=Lax, Path=/, Domain 미지정, Max-Age=600); 테스트 전용 이름은 `haejwo_test_oauth`이며 설정된 테스트 쿠키 정책만 사용한다. 값은 최초 브라우저가 보관하며 JSON/로그에 내보내지 않는다. 로그인 시작 시 기존 형식에 맞는 쿠키를 재사용하거나 CSPRNG 값을 발급한다.

콜백은 불일치/만료/재사용이면 `OAUTH_STATE_INVALID` 400, 일치할 때만 state를 소비한다. 시작 시 Google client ID 미설정은 `INTEGRATION_UNAVAILABLE` 503이다. 운영 환경은 [Google OAuth 설정](google-oauth-setup.md) 및 [시스템 구조](system-architecture.md) 참조.

| 기능 | OAuth 범위 |
|---|---|
| 로그인 식별 | `openid`, `email`, `profile` |
| Drive 읽기 | `https://www.googleapis.com/auth/drive.readonly` + 등록·승인 폴더 내부의 서버 인가 |
| Drive 외부 저장 | `https://www.googleapis.com/auth/drive.file` 우선. 앱이 실제로 쓸 수 있는 대상만 사용. |
| Gmail 발송 | `https://www.googleapis.com/auth/gmail.send`. 메일 읽기 권한 추가 금지. |

- 연결 권한은 목적별로 검사하고 필요한 범위만 요청한다. OAuth 토큰은 서버에서 암호화해 저장하고 KMS/IAM 권한을 분리한다. 환경 변수·쿠키·인증 코드·토큰 원문을 JSON/로그에 넣지 않는다. 실제 키 배포·회전·IAM과 운영 비밀 관리는 ARCH-04/05 담당 팀과 검증한다.
- 로그아웃·탈퇴·계정 전환은 세션을 회수하고 SSE를 닫고 계정별 Query/Zustand/민감 임시 상태를 정리한다. SSE는 세션 유효성을 주기 검사하고 무효 시 종료한다. 만료 또는 권한 회수 후 신규 처리 금지, 외부 시작 작업은 상태 전이 6~7절의 결과 대조를 따른다.
- 유효한 독립 이력에서 삭제된 선택 FK는 응답의 해당 식별자를 null로 반환할 수 있다(4절). 만료 대상·최소 관계 행은 응답하지 않으며 참조 상실로 무효화된 활성 요청/PC 명령은 신규 실행 가능한 목록에 넣지 않는다. 신규 등록·배정·승인 입력의 필수값은 그대로 유지한다. 원본 버전·출력·백업의 유효 이력은 접근할 수 없는 파일 참조를 null로 표시한다. 실제 다운로드·복원·검토·발송은 필요한 모든 참조가 유효할 때만 가능하다. ReceivedReport의 승인 PDF 자체가 접근 불가한 경우에는 해당 전달본의 조회를 차단하며 다른 파일로 대체하지 않는다.

### 요청 상한 2차 검토

기존 업무 API 수(124)는 요청량 상한이 아니다. 운영 API 8개는 최소 범위다. 50 MB 단일 파일·51 MB multipart는 업무 파일 상한과 일치하므로 유지한다. 한 보고서 20개·2 GiB/사용자 저장 제한은 전송 1회의 크기와 구분한다. JSON 2 MB는 보고서 편집·구조화 본문을 고려한 업무 경로 초기값으로 유지하되 실제 p95 및 메모리 사용량으로 확인한다. 신규 운영 명령은 작은 필드만 필요하므로 16 KiB로 제한한다. 목록 기본 20/최대 100, AI 조회 최대 31일/최근 90일, 저장량은 현재치로 제한한다. 무제한 전체 목록·다운로드는 없다.

기존 AI 64k 입력/8k 출력, Job당 USD 0.30 및 사용자 동시 호출 1개는 현재 초기값 유지. 첨부 ADR-004의 단가 기준 미캐시 최대 1회 mini $0.084, Luna $0.0104이며 3회 각각 $0.252/$0.0312이다. 0.30은 Job 단위(생성·검수 각각)로 전체 보고서 비용 상한이 아니다. 모델 사용량 및 제공자 과금은 실제 값으로 확정하며 가격·컨텍스트 미확인 시 호출 금지. 현재 구현은 UTF-8 바이트 수+스키마/지시문+4096으로 보수 추정하므로 긴 한국어 자료의 과도 차단 여부를 검증한다. 회사별 일간·월간 AI 예산은 운영 설정으로 두며 금액과 SLO는 운영 확정이 필요하다. 팀·직원별 비용 집계는 하지 않는다. [ADR-016](adr/ADR-016.md), [ADR-029](adr/ADR-029.md), Docs #16 및 [backlog BL-044](backlog.md#bl-044) 참조.

## 2. 공통 오류와 상태 전달

### 고객 문의를 통한 팀 생성 신청

회원은 기존 고객 문의 본문에 팀 생성 요청과 희망 팀 이름을 작성한다. 서비스 관리자는 팀 생성 신청을 처리할 때 운영 문의 상세에 `purpose=team_creation`을 지정해 `requester_id`로 문의 작성자의 UUID를 확인하고, 활성 가입자인 작성자를 초기 관리자로 지정해 기존 `POST /ops/teams`로 팀을 등록한다. 등록 결과는 기존 문의 답변으로 알린다. `requester_id`는 활성 운영 권한과 팀 생성 목적을 확인한 요청에서만 제공한다. 일반 문의 목록·상세 및 사용자 응답에는 포함하지 않는다. 이 조회도 운영 감사와 기존 보존·접근 차단을 적용한다. 문의 상태만으로 팀 생성 성공을 판단하지 않는다.

### 허용되지 않은 HTTP 메서드

등록된 API 경로에 해당 경로에서 지원하지 않는 HTTP 메서드를 요청하면 `405 METHOD_NOT_ALLOWED`와 공통 `ErrorResponse`를 반환한다. `Allow` 응답 헤더에는 해당 경로에서 허용하는 HTTP 메서드를 표시한다. 경로 자체가 없거나 해당 서버에 등록되지 않은 경로는 기존 404 규칙을 따른다. 라우팅 단계의 405이므로 개별 작업의 정상 호출 응답 목록과 구분한다.

`405`의 `resolution_owner`는 `undetermined`다. 동일 경로에 여러 메서드가 등록된 경우 허용된 모든 메서드를 `Allow`에 포함한다. 회원·운영 서버에서 각각 등록하지 않은 경로는 404로 처리한다.


오류 코드는 원인을 식별하고, 발생 위치(`origin`)와 해결 담당(`resolution_owner`)을 별도로 전달한다. HTTP 상태 코드만으로 발생 위치나 해결 담당을 판단하지 않는다. 발생 위치는 책임을 비난하는 표시가 아니다. 예를 들어 서버가 409를 반환했더라도 사용자가 선택해야 해결되는 경우가 있다.

| 필드 | 값과 의미 |
|---|---|
| `code` | 아래 표의 오류 식별 코드. 기존 영문 코드를 유지한다. |
| `message` | 사용자에게 표시할 한국어 원인과 안내. 외부 SDK 원문·비밀 제외. |
| `request_id` | 서버가 발급한 문의·추적용 요청 식별자. |
| `origin` | - `client`: 브라우저·클라이언트 요청 조건<br>- `backend`: FastAPI·Worker 등 서버 처리<br>- `external_service`: 외부 제공자<br>- `network`: 연결 문제<br>- `undetermined`: 확인된 근거로 발생 위치를 확정할 수 없음 |
| `resolution_owner` | - `user`: 사용자 조작·선택·권한 승인<br>- `frontend`: 프런트엔드 프로그램의 상태 조회·연결 처리<br>- `backend`: 서버의 안전한 복구·검사<br>- `external_service`: 외부 제공자 측 해결<br>- `operator`: 운영 담당자 확인<br>- `undetermined`: 해결 주체를 확정할 수 없음 |
| `retryable` | 실패한 동작을 안전하게 다시 실행할 수 있는지 여부. 브라우저의 자동 재호출 지시가 아니다. |
| `Retry-After` | 응답 헤더. SSE 입장 거절 429에서 재요청까지 기다릴 정수 초를 전달한다. 브라우저 EventSource는 응답 상태·헤더를 JavaScript에 노출하지 않으므로 자동 재연결을 닫고 REST 동기화 후 클라이언트의 제어된 재시도 정책을 적용한다. |
| `stage` | 인증·설정·예약·자료 확보·업로드·추출·녹음·전사·생성·검수·편집·검토·발송·저장·증빙·알림·백업·삭제·기타 처리 단계. |
| `external_result` | - `not_applicable`: 외부 효과와 무관<br>- `not_started`: 호출 전<br>- `accepted`: 외부 접수 확인<br>- `confirmed_failure`: 미접수 확정<br>- `unknown`: 외부 효과 불명확 |
| `resolution_role` | 사용자 해결 담당의 구체 역할(작성자·검토자·수신자·계정 소유자 등). 해당하지 않으면 생략/null. |
| `details` | 선택적 세부 정보. 허용 자원 식별자·최신 상태·필드 오류만. |

아래 표에서 발생 위치와 해결 담당은 실제 확인한 조건에 따라 선택한다. 불충분하면 undetermined를 사용한다. 비동기 Job과 입력 실패에도 같은 Error 계약을 저장·응답한다. stage와 external_result를 기록하며 외부 결과 불명확을 확정 실패로 간주하지 않는다. 사용자/운영자 조치·제공자 대조·안전한 재시도를 구분한다.

| 오류 코드·의미 | HTTP | 발생 위치 → 해결 담당 | 처리 방법 |
|---|---:|---|---|
| `AUTH_REQUIRED`<br>로그인 필요 | 401 | - 발생: `client`<br>- 해결: `user` | 로그인 후 다시 요청한다. |
| `SESSION_EXPIRED`<br>로그인 세션 만료 | 401 | - 발생: `client`<br>- 해결: `user` | 다시 로그인한다. 계정 캐시와 SSE 연결을 정리한다. |
| `ACCESS_DENIED`<br>접근 권한 부족 | 403 | - 발생: `backend`<br>- 해결: `user` | 허용된 권한으로만 접근한다. 자동 재시도하지 않는다. |
| `SELF_APPROVAL`<br>자기 보고서 승인 금지 | 403 | - 발생: `backend`<br>- 해결: `user` | 독립 검토자가 승인한다. |
| `CLASSIFICATION_DENIED`<br>현재 등급 또는 대상 경계 정책이 허용하지 않는 동작 | 403 | - 발생: `backend`<br>- 해결: `user` / `operator` | 허용된 수신자·처리 경로를 선택한다. 정책 미확인은 자동 재시도하지 않는다. |
| `CLASSIFICATION_CONFLICT`<br>기대 정책 버전 불일치·중복 또는 종료된 등급 요청 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 영향 미리보기와 요청 상태를 다시 확인한다. |
| `SENSITIVE_DATA_BLOCKED`<br>VUL-01 보호 값 탐지 | 422 | - 발생: `backend`<br>- 해결: `user` | 해당 작업을 차단한다. 안내에는 종류만 넣고 원문 값을 넣지 않는다. 원문을 고친 뒤 다시 요청한다. 자동 재시도하지 않는다. |
| `SENSITIVE_CHECK_UNAVAILABLE`<br>VUL-01 검사 모듈 장애 | 503 | - 발생: `backend`<br>- 해결: `operator` | 해당 작업을 차단한다(fail-closed). 운영자가 검사 모듈을 복구한 뒤 다시 요청한다. 자동 재시도하지 않는다. |
| `SENSITIVE_WARNING_ACK_REQUIRED`<br>현재 Revision의 WARN 확인 누락·무효 | 409 | - 발생: `backend`<br>- 해결: 현재 배정 검토자 | 전달 작업을 기존 상태로 보류하고 외부 호출을 하지 않는다. 같은 Revision·경고 집합에 대해 배정 검토자가 확인한 뒤 정상 Dispatcher가 재검사한다. 확인 요청 자체는 발송·재시도를 시작하지 않는다. |
| `SELF_EVIDENCE_JUDGMENT`<br>자기 증빙 판정 금지 | 403 | - 발생: `backend`<br>- 해결: `user` | 독립 증빙 검토자가 판정한다. |
| `RESOURCE_NOT_FOUND`<br>조회할 수 없는 자원 | 404 | - 발생: `backend`<br>- 해결: `user` | 접근 가능한 목록을 다시 조회한다. 타인의 자원 존재를 노출하지 않는다. |
| `RESOURCE_EXPIRED`<br>보존 기간 만료 | 404 | - 발생: `backend`<br>- 해결: `user` | 허용된 백업·복원 경로를 안내한다. 만료 자료는 제공하지 않는다. 비인가 사용자에게 만료 여부도 노출하지 않는다. |
| `ACTIVE_SLOT_BUSY`<br>활성 업무 슬롯 사용 중 또는 앞선 대기 업무 존재 | 409 | - 발생: `backend`<br>- 해결: `user` | 실제 슬롯/대기 사유를 확인한다. 실행 가능한 상태에서 다시 요청하며 즉시 업무는 자동 대기 등록하지 않는다. |
| `REVISION_CONFLICT`<br>예상 정식 버전 불일치 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 정식 버전을 다시 조회하고 변경 내용을 확인한다. |
| `DRAFT_VERSION_CONFLICT`<br>예상 임시 편집 버전 불일치 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 임시 저장본을 조회한다. 다른 탭의 변경을 덮어쓰지 않는다. |
| `NO_CHANGES`<br>확정할 변경 내용 없음 | 409 | - 발생: `backend`<br>- 해결: `user` | 정식 버전을 추가하지 않는다. |
| `UNCOMMITTED_CHANGES`<br>미확정 변경 존재 | 409 | - 발생: `backend`<br>- 해결: `user` | 검토자에게 수정 중 상태를 알리고 작성자가 변경을 확정·취소할 때까지 신규 승인을 차단한다. |
| `APPROVAL_ALREADY_DECIDED`<br>이미 처리된 검토 요청 | 409 | - 발생: `backend`<br>- 해결: `frontend` | 검토 목록과 최신 상태를 갱신한다. |
| `EDIT_CHOICE_REQUIRED`<br>승인 선행 후 작성자 선택 필요 | 409 | - 발생: `backend`<br>- 해결: `user` | 계속 작성 또는 중단을 선택한다. |
| `EDIT_WAITING_SLOT`<br>새 버전의 활성 슬롯 확보 대기 | 409 | - 발생: `backend`<br>- 해결: `backend` | 슬롯이 확보되면 허용된 작업을 재개한다. 사용자에게 대기 상태를 표시한다. |
| `IDEMPOTENCY_CONFLICT`<br>같은 중복 방지 키에 다른 요청 | 409 | - 발생: `client`<br>- 해결: `frontend` | 현재 요청 의도를 확인하고 새 요청에 새 키를 사용한다. 기존 요청을 덮어쓰지 않는다. |
| `ATTACHMENT_UNAVAILABLE`<br>승인용 첨부 미확보·검증 실패 | 409 | - 발생: `backend` / `external_service`<br>- 해결: `user` | 실제 바이트·권한·해시를 재확보하고 확인한다. |
| `APPROVAL_OUTPUT_MISMATCH`<br>승인 대상 출력 구성 불일치 | 409 | - 발생: `backend`<br>- 해결: `user` | 현재 정식 버전의 전달 구성 및 출력본을 다시 확인한다. |
| `RESULT_UNKNOWN`<br>외부 처리 결과 불명확 | 409 | - 발생: `external_service` / `network` / `backend` / `undetermined`<br>- 해결: `backend` / `operator` | 접수 여부를 확인한다. 자동 재발송하지 않는다. |
| `JOB_NOT_RETRYABLE`<br>작업을 안전하게 다시 실행할 수 없음 | 409 | - 발생: `backend`<br>- 해결: `backend` | 성공·취소 또는 불명확 상태를 재조회한다. 무조건 반복하지 않는다. |
| `PC_OFFLINE`<br>PC 브라우저 미접속 | 409 | - 발생: `client` / `network`<br>- 해결: `user` | 등록 기기에 접속한다. 해당 선택 입력이 유효해지거나 명시 제외될 때까지 생성 대기한다. |
| `PC_REAUTH_REQUIRED`<br>PC 폴더 재승인 필요 | 409 | - 발생: `client`<br>- 해결: `user` | 브라우저에서 직접 권한을 다시 승인한다. |
| `PC_PERMISSION_REVOKED`<br>PC 폴더 접근 권한 회수 | 409 | - 발생: `client`<br>- 해결: `user` | 유효한 권한 또는 다른 자료를 확보한다. |
| `SOURCE_ACCESS_FAILED`<br>선택 자료 접근 실패 | 403, 422 | - 발생: `client` / `external_service` / `backend` / `network`<br>- 해결: `user` / `backend` | 실패 자료와 안전한 원인을 표시한다. 확인된 권한 오류는 자동 재시도하지 않는다.  회사 PC 출처 지정(designateCompanyPcInputSource)에는 403도 적용한다. |
| `SOURCE_COLLECTION_FAILED`<br>선택 자료 수집 실패 | 422 | - 발생: `external_service` / `backend` / `client` / `network` / `undetermined`<br>- 해결: `backend` / `user` | 실패한 자료만 안전하게 재확보하거나 제외한다. |
| `UPLOAD_FAILED`<br>선택 파일 업로드 실패 | 422 | - 발생: `client` / `network` / `backend` / `undetermined`<br>- 해결: `frontend` / `backend` / `user` | 전송 결과·용량 예약을 확인한 후 실패 자료만 복구한다. |
| `EXTRACTION_FAILED`<br>자료 본문 추출 실패 | 422 | - 발생: `backend` / `client`<br>- 해결: `backend` / `user` | 손상·암호화·빈 본문·처리 오류를 구분해 안내한다. |
| `ALL_INPUTS_INVALID`<br>유효 입력 없음 | 422 | - 발생: `backend`<br>- 해결: `user` | 유효한 문서 본문 또는 전사를 확보한다. AI 추정 및 검색 0건과 구분한다. |
| `UNSUPPORTED_FORMAT`<br>지원하지 않는 입력 형식 | 422 | - 발생: `client`<br>- 해결: `user` | 지원 형식으로 제공한다. 스캔 PDF OCR은 후속 확장이다. |
| `INVALID_CONTENT`<br>유효하지 않은 파일 내용 | 422 | - 발생: `client`<br>- 해결: `user` | 손상·암호화·빈 본문 등을 확인해 다시 제공한다. |
| `FILE_SIZE_LIMIT`<br>파일 또는 요청 본문 크기 한도 초과 | 413 | - 발생: `client`<br>- 해결: `user` | 요청 형식별 크기 한도에 맞춰 입력/파일을 조정한다. |
| `STORAGE_QUOTA_EXCEEDED`<br>사용자 저장 용량 초과 | 413 | - 발생: `backend`<br>- 해결: `user` | 사용량과 용량 예약 상태를 확인한다. |
| `FILE_COUNT_LIMIT`<br>보고서 입력 파일 개수 초과 | 413 | - 발생: `backend`<br>- 해결: `user` | 포함할 자료 수를 조정한다. |
| `RECORDING_LIMIT`<br>녹음 시간·저장 한도 도달 | 413 | - 발생: `client` / `backend`<br>- 해결: `user` / `frontend` | 녹음을 안전하게 중단하고 저장된 구간을 보존한다. |
| `PROVIDER_RATE_LIMIT`<br>외부 서비스 또는 앱 발송 한도 도달 | 429 | - 발생: `external_service` / `backend`<br>- 해결: `backend` | 안전한 작업에 한해 Retry-After와 기존 재시도 상한을 적용한다. |
| `REQUEST_RATE_LIMIT`<br>인증 계정의 사용자 검색 또는 SSE 요청 횟수 한도 초과 | 429 | - 발생: `backend`<br>- 해결: `frontend` | 검색은 `Retry-After` 이후 다시 시도한다. SSE는 `Retry-After` 동안 재연결을 멈추고 필요하면 인증된 `GET /sync`를 호출한다. |
| `SSE_CONNECTION_LIMIT`<br>인증 계정의 동시 SSE 연결 한도 초과 | 429 | - 발생: `backend`<br>- 해결: `frontend` | 현재 가장 먼저 만료되는 lease까지의 `Retry-After` 정수 초 동안 재연결을 멈춘다. 동기화가 필요하면 인증된 `GET /sync`를 호출한다. |
| `BACKUP_INVALID`<br>복구용 백업 검증 실패 | 422 | - 발생: `backend` / `client`<br>- 해결: `user` | 권한·필수 구성·서명·해시를 다시 확인한다. |
| `BACKUP_CONFLICT`<br>백업 버전 식별자·번호 충돌 | 409 | - 발생: `backend`<br>- 해결: `user` | 가져온 내용과 기존 내용을 비교해 선택한다. |
| `DELETE_IMPACT_CHANGED`<br>삭제 영향 범위 변경 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 영향 범위를 다시 조회하고 최종 확인한다. |
| `VALIDATION_ERROR`<br>요청 형식·필드 검증 실패 | 400 / 422 | - 발생: `client`<br>- 해결: `frontend` / `user` | 구문 또는 필드 오류를 수정한다. 업무 처리를 반복하지 않는다. |
| `INTERNAL_ERROR`<br>해줘 서버 내부 오류 | 500 | - 발생: `backend`<br>- 해결: `backend` / `operator` | 요청 식별자로 조사한다. 외부 효과 확인 없이 자동 반복하지 않는다. |
| `INTEGRATION_UNAVAILABLE`<br>외부 연동 오류·일시 사용 불가·응답 시간 초과 | 502 / 503 / 504 | - 발생: `external_service` / `backend` / `network` / `undetermined`<br>- 해결: `backend` / `external_service` / `operator` | 확정 일시 실패만 안전 재시도한다. 결과가 불명확하면 RESULT_UNKNOWN으로 처리한다. |

| `INVALID_STATE`<br>현재 상태에서는 요청한 변경을 실행할 수 없음 | 409 | - 발생: `backend`<br>- 해결: `user` / `frontend` | 최신 상태를 다시 조회하고 허용된 행동만 한다. |
| `CSRF_INVALID`<br>변경 요청의 Origin 또는 세션 결합 CSRF 값 불일치 | 403 | - 발생: `client` / `backend`<br>- 해결: `frontend` | 세션과 CSRF 값을 확인한다. 실패 변경을 자동 반복하지 않는다. |
| `OAUTH_STATE_INVALID`<br>인증 상태·nonce·코드 검증 실패 또는 유효 기간 초과 | 400 | - 발생: `client` / `external_service` / `backend`<br>- 해결: `user` | 기존 인증 요청을 폐기하고 새로운 인증 흐름을 시작한다. |
| `OAUTH_SCOPE_REQUIRED`<br>선택한 기능에 필요한 OAuth 권한 미승인·회수 | 403 | - 발생: `external_service` / `backend`<br>- 해결: `user` | 필요 권한만 다시 승인한다. 자동 재시도하지 않는다. |
| `SETTINGS_VERSION_CONFLICT`<br>예상 설정 버전과 최신 설정 버전 불일치 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 설정과 변경 내용을 비교한다. |
| `SCHEDULE_VERSION_CONFLICT`<br>예상 일정 버전 불일치 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 일정과 변경 범위를 확인한다. |
| `DICTIONARY_VERSION_CONFLICT`<br>예상 단어집 버전 불일치 | 409 | - 발생: `backend`<br>- 해결: `user` | 최신 단어집을 확인한다. |
| `REQUIRED_FIELDS_UNCONFIRMED`<br>양식·실제 후속 업무의 승인 필수 확정값 미확정 | 422 | - 발생: `backend`<br>- 해결: `user` | 작성자가 필수값을 확정한다. AI 추정만으로 확정하지 않는다. |
| `PC_COMMAND_CONFLICT`<br>PC 명령의 기기·실행권·세대 번호·결과 상태 불일치 | 409 | - 발생: `backend`<br>- 해결: `frontend` / `user` | 명령과 실제 결과를 재조회한다. 오래된 실행 결과를 다시 반영하지 않는다. |
| `SERVICE_UNAVAILABLE`<br>서비스 최소 상태 확인 실패 또는 일시 사용 불가 | 503 | - 발생: `backend`<br>- 해결: `operator` | 최소 상태만 안내한다. 내부 환경 정보를 노출하지 않는다. |
| `SSE_ADMISSION_UNAVAILABLE`<br>SSE 입장 제한 저장소를 사용할 수 없음 | 503 | - 발생: `backend`<br>- 해결: `operator` | SSE 연결을 시작하지 않는다. 연결을 닫고 `GET /sync`로 최신 상태를 조회한다. 내부 저장소 정보는 노출하지 않는다. |
| `LOOKUP_ADMISSION_UNAVAILABLE`<br>사용자 조회 제한 저장소를 사용할 수 없음 | 503 | - 발생: `backend`<br>- 해결: `operator` | 가입자 검색을 실행하지 않고 제한 저장소 복구 후 다시 시도한다. 내부 저장소 정보는 노출하지 않는다. |
| `AI_INPUT_LIMIT`<br>허용 모델 컨텍스트 또는 64k 입력·8k 출력 한도 초과 | 422 | - 발생: `backend`<br>- 해결: `user` / `operator` | 자료 전체 준비 및 근거 보존 조건을 유지하며 입력 범위 조정 또는 운영 확인. |
| `AI_COST_LIMIT`<br>동일 생성·검수 작업의 예약·실제 비용이 USD 0.30 초과 예상 | 409 | - 발생: `backend`<br>- 해결: `user` / `operator` | 입력 범위 조정 또는 운영 확인. 사용량 미확인 비용은 0으로 간주하지 않는다. |
| `AI_PROVIDER_CONFIG_UNAVAILABLE`<br>검증된 모델 지원 한도 또는 단가 설정 없음 | 503 | - 발생: `backend`<br>- 해결: `operator` | 호출 보류 후 검증된 설정으로 복구한다. |
| `AI_POLICY_BLOCKED`<br>현재 분류·외부 전송·업무 정책이 AI 호출을 금지 | 403 | - 발생: `backend`<br>- 해결: `user` / `operator` | 금지된 입력을 제거하거나 정책을 확인한다. 정책 우회 재시도는 하지 않는다. |
| `COMPANY_AI_BUDGET_EXCEEDED`<br>회사 UTC 일간 또는 월간 공용 예산 잔액 부족 | 409 | - 발생: `backend`<br>- 해결: `operator` | 호출을 반복하지 않는다. 새 기간 또는 운영 설정 변경 후 잔액을 다시 확인한다. |
| `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`<br>회사별 일간·월간 한도 설정 누락 | 503 | - 발생: `backend`<br>- 해결: `operator` | 검증된 회사 한도 설정을 복구하기 전 호출하지 않는다. |
| `JOB_TIMEOUT`<br>작업 종류별 실행 시도 제한 시간 초과 | 504 | - 발생: `backend` / `external_service` / `undetermined`<br>- 해결: `backend` / `operator` | 외부 효과 미시작/확정 실패일 때만 안전 재시도. 불명확이면 대조한다. |

`AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`은 주로 저장된 Job 오류다. 위 HTTP 번호는 동기 처리에서 동일 원인이 직접 확인되는 경우의 분류이며 개별 API의 오류 계약을 우선한다. 정책 차단, provider 설정 누락, 회사 한도 설정 누락, 회사 예산 초과를 같은 원인으로 합치지 않는다. `RESOURCE_EXPIRED`는 기존 접근 권한이 확인된 경우만 구별한다.

예: 서버에 미확정 변경이 있어 승인을 차단한 경우(`409`). 작성자의 선택으로 해결하며 검토자의 승인 요청은 자동 반복하지 않는다.

```json
{
  "error": {
    "code": "UNCOMMITTED_CHANGES",
    "message": "작성자가 수정 중입니다. 변경 사항이 확정될 때까지 기다려 주세요.",
    "request_id": "11111111-1111-4111-8111-111111111111",
    "origin": "backend",
    "resolution_owner": "user",
    "resolution_role": "author",
    "stage": "review",
    "external_result": "not_applicable",
    "retryable": false
  }
}
```

SSE `/events`는 로그인 쿠키로 인증하고 서버가 확인한 사용자 UUID를 제한 키로 사용한다. Redis에서 사용자별 동시 연결은 모든 FastAPI 인스턴스를 합쳐 최대 3개, 연결 입장 요청은 분당 10개·최대 burst 5개로 제한한다. 인증된 입장 요청은 연결 슬롯이 가득 차 거절되는 경우에도 가용 토큰 하나를 사용한다. 연결 lease는 TTL 60초이며 15초마다 갱신하고, 연결 종료 시 해제한다. 프로세스 종료 시 lease는 TTL 만료로 회수한다. 연결은 최대 30분 후 종료하며 ASGI 송신이 30초 이상 정체되면 종료한다. 15초 heartbeat는 변경 이벤트가 없는 연결도 유지하므로 조용한 상태 자체는 정체로 보지 않는다.

연결 슬롯 획득과 입장 token bucket 차감은 Redis에서 원자적으로 처리한다. 제한 초과 시 스트림 시작 전에 `SSE_CONNECTION_LIMIT` 또는 `REQUEST_RATE_LIMIT` 429와 정수 초 `Retry-After`를 반환한다. 요청 빈도 제한은 `/events` 입장에 적용하고 `GET /sync`는 요청 횟수 제한을 적용하지 않는 복구 경로로 유지한다. token bucket 거절은 다음 token까지의 초, 연결 상한 거절은 현재 가장 먼저 만료되는 lease까지 남은 초(TTL 최대 60초)를 기준으로 `Retry-After`를 계산한다. Redis 입장 제한 기능을 사용할 수 없으면 `SSE_ADMISSION_UNAVAILABLE` 503으로 시작을 거부한다. EventSource는 응답 상태와 헤더를 JavaScript에 제공하지 않는다. 프런트엔드는 `error` 발생 시 EventSource를 닫고 인증된 `GET /sync`로 최신 상태를 조회한다. `/sync`가 401이면 로그아웃 상태로 정리하고 재연결을 중단한다. 인증이 유효하면 제한된 exponential backoff와 jitter로 재연결을 제어한다. 응답 상태·헤더를 읽을 수 있는 클라이언트는 `Retry-After`를 따른다. 여러 FastAPI 인스턴스는 PostgreSQL의 사용자별 `state_version`을 확인한다. 영구 이벤트 보관·별도 Outbox는 만들지 않는다.

```text
id: 42
event: state_changed
data: {"state_version":42,"areas":["all"],"server_time":"2026-11-28T08:30:00Z"}

: heartbeat
```

- 연결 직후 및 재연결 시 `GET /sync`로 최신 상태를 얻는다. Last-Event-ID는 유실 복구를 보장하는 이력 조회 키가 아니다. 새 번호가 도착하면 해당 사용자의 Query를 무효화하고 재조회한다. 상태 번호만 저장하므로 영역은 all을 사용해 누락을 막는다.
- 중복/낮은 번호의 이벤트나 지연 REST 응답으로 화면 상태를 역행시키지 않는다. `/sync`의 시각을 기준으로 탭 복귀 시 경고 간격을 재계산한다. 동일 계정 탭 간 BroadcastChannel은 상태 번호·대표 탭 정보만 공유한다.
- SSE는 DB 상태 번호를 2초마다 확인하고 15초마다 연결 유지 신호를 보낸다. 대표권은 IndexedDB 계정·기기별 레코드에서 6초 유효, 2초 갱신, 1초 획득 검사로 관리한다(상태 전이 10절). 숨김·종료·로그아웃·대표권 확인 실패 시 소리를 즉시 정지한다. 서버 캐시와 UI는 계정별 분리한다.

## 3. 기능별 API 계약

기본 경로는 `/api/v1`이다. 기능명은 OpenAPI의 `summary`, 식별자는 `operationId`와 일치한다. 각 계약의 입력·정상 응답 이름은 4절 스키마로 연결된다. 권한 및 UC 참조는 기존 계약을 따른다.

공통 오류 형식과 해결 담당은 2절을 따른다. 각 API의 HTTP 오류는 해당 작업에 연결된 코드만 사용한다. OpenAPI `x-error-codes`는 HTTP 상태별 오류 코드, `x-ui-error-action`은 해당 화면 처리 기준이다. `x-stored-job-error-codes`는 접수 이후 상태·오류 조회에서 반환할 수 있는 대표 오류이며 HTTP 오류 목록에 더하지 않는다. 공통 Job 오류 전체는 2절과 상태 전이 6~7절을 따른다.

정상 접수(202)나 Job 실패 조회(200)는 HTTP 실패와 다르다. Gateway 자체의 502/503/504 등 서비스 밖 전송 오류는 Axios가 연결 오류로 처리하며 업무 효과를 추정하지 않는다.

### 3.1 인증·설정

| 기능 | 메서드·경로 |
|---|---|
| [Google 로그인 시작](#op-startGoogleLogin) | `POST /auth/google/start` |
| [Google 로그인 완료](#op-completeGoogleLogin) | `GET /auth/google/callback` |
| [로그아웃](#op-logout) | `POST /auth/logout` |
| [현재 계정 조회](#op-getMe) | `GET /me` |
| [외부 연동 목록 조회](#op-listIntegrations) | `GET /integrations` |
| [외부 연동 해제](#op-disconnectIntegration) | `POST /integrations/{integration_id}/disconnect` |
| [개인 설정 조회](#op-getSettings) | `GET /settings` |
| [개인 설정 변경](#op-updateSettings) | `PATCH /settings` |
| [가이드 진행 저장](#op-saveGuideProgress) | `PUT /settings/guide-progress` |
| [부재 기간 목록 조회](#op-listAbsences) | `GET /settings/absences` |
| [부재 기간 등록](#op-createAbsence) | `POST /settings/absences` |
| [부재 기간 변경](#op-updateAbsence) | `PATCH /settings/absences/{absence_id}` |
| [부재 기간 삭제](#op-removeAbsence) | `DELETE /settings/absences/{absence_id}` |
| [입력·저장 위치 조회](#op-listSources) | `GET /sources` |
| [입력·저장 위치 등록](#op-registerSource) | `POST /sources` |
| [입력·저장 위치 해제](#op-disconnectSource) | `POST /sources/{source_id}/disconnect` |
| [알림 목적지 조회](#op-listChannels) | `GET /channels` |
| [알림 목적지 연결](#op-connectChannel) | `POST /channels` |
| [알림 목적지 해제](#op-disconnectChannel) | `DELETE /channels/{channel_id}` |
| [보고서 양식 조회](#op-getTemplate) | `GET /templates/{template_id}` |
| [외부 알림 채널 인증 시작](#op-startChannelConnection) | `POST /integrations/channel/start` |
| [외부 알림 채널 인증 완료](#op-completeChannelConnection) | `POST /integrations/channel/complete` |

<a id="op-startGoogleLogin"></a>
#### Google 로그인 시작

`POST /auth/google/start` · `startGoogleLogin`

- 권한·추적: 공개 · UC-00-01/10
- 입력 → 정상 응답: [`LoginStart`](#schema-LoginStart) → 200 [`Redirect`](#schema-Redirect)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `INTEGRATION_UNAVAILABLE` |

- 화면: 허용된 동의 범위와 이동 주소를 다시 확인한다.

- 허용 return_to만 사용. state/nonce/PKCE 및 브라우저 결합 쿠키 해시를 Redis에 600초 저장. 응답의 Set-Cookie로 결합 쿠키 설정. client ID 미설정은 503.
- 필요한 동의 범위만 요청.

<a id="op-completeGoogleLogin"></a>
#### Google 로그인 완료

`GET /auth/google/callback` · `completeGoogleLogin`

- 권한·추적: 공개 · UC-00-01/10
- 입력 → 정상 응답: `-` → 303 `redirect`

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `OAUTH_STATE_INVALID`<br>- `VALIDATION_ERROR` |
| 403 | - `OAUTH_SCOPE_REQUIRED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 502 | - `INTEGRATION_UNAVAILABLE` |
| 503 | - `INTEGRATION_UNAVAILABLE` |
| 504 | - `INTEGRATION_UNAVAILABLE` |

- 화면: `oauth=cancelled` 리다이렉트는 로그인 취소 안내를 표시하고 재시도를 제공한다. `OAUTH_STATE_INVALID`은 새 인증 요청을 시작한다.

- query: `code?:str state:str error?:str`
- 최초 브라우저 쿠키 해시 및 state 검증 후 Redis GETDEL 일회 소비, 서버 토큰 교환·OIDC 검사 후 HttpOnly 세션 쿠키 발급 및 허용 페이지 이동.
- Google이 `error=access_denied`를 반환하면 최초 브라우저 바인딩을 검증하고 state를 한 번 소비한 뒤, 저장된 허용 화면에 `oauth=cancelled`를 붙여 303 이동한다. 취소에서는 세션 쿠키를 발급하지 않으며 최초 로그인과 추가 권한 동의에 같은 규칙을 적용한다.
- state·브라우저 바인딩 불일치, 만료·재사용은 취소로 처리하지 않고 400 `OAUTH_STATE_INVALID`를 반환한다. 다른 OAuth 오류도 사용자 취소로 오인하지 않는다.

<a id="op-logout"></a>
#### 로그아웃

`POST /auth/logout` · `logout`

- 권한·추적: 가입자 · UC-00-01
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Empty`](#schema-Empty)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 계정 캐시와 SSE를 정리한다. 만료 시 이미 로그아웃된 화면으로 이동한다.

- 세션 폐기, 브라우저 캐시/SSE 정리.
- 외부 업무 데이터 삭제와 구분.

<a id="op-getMe"></a>
#### 현재 계정 조회

`GET /me` · `getMe`

- 권한·추적: 가입자 · UC-00-01
- 입력 → 정상 응답: `-` → 200 [`User`](#schema-User)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 인증 상태와 허용 역할을 갱신한다.

- 현재 로그인 계정·관리 범위 표시.
- 업무 역할을 계정 role로 고정하지 않는다. `is_service_admin`은 독립 운영 권한이다.

<a id="op-listIntegrations"></a>
#### 외부 연동 목록 조회

`GET /integrations` · `listIntegrations`

- 권한·추적: 본인 · UC-00-01/09/10
- 입력 → 정상 응답: `-` → 200 [`IntegrationList`](#schema-IntegrationList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 연동 범위 목록을 다시 조회한다.

- query: `cursor?:str limit?:int`
- 연동 범위·상태만 조회, 자격증명 비노출.

<a id="op-disconnectIntegration"></a>
#### 외부 연동 해제

`POST /integrations/{integration_id}/disconnect` · `disconnectIntegration`

- 권한·추적: 소유자 · UC-06-07
- 입력 → 정상 응답: [`DisconnectInput`](#schema-DisconnectInput) → 202 [`Deletion`](#schema-Deletion)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `DELETE_IMPACT_CHANGED`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 해제 상태와 선택한 삭제 영향 범위를 확인한다.

- 연결 차단·토큰 폐기, 선택 삭제는 영향 확인 필수.

<a id="op-getSettings"></a>
#### 개인 설정 조회

`GET /settings` · `getSettings`

- 권한·추적: 본인 · UC-00-03~09, UC-06-05
- 입력 → 정상 응답: `-` → 200 [`Settings`](#schema-Settings)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 설정을 다시 조회한다.

- 현재 기본값과 버전 표시 설정 조회.

<a id="op-updateSettings"></a>
#### 개인 설정 변경

`PATCH /settings` · `updateSettings`

- 권한·추적: 본인 · UC-00-03~08, UC-04-04, UC-06-05
- 입력 → 정상 응답: [`SettingsPatch`](#schema-SettingsPatch) → 200 [`Settings`](#schema-Settings)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `SETTINGS_VERSION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 설정을 읽고 사용자 변경을 다시 비교한다.

- 설정 버전 검사.
- 이미 시작한 업무에 반영하지 않는다.
- 표시 방식은 새 Revision 아님.

<a id="op-saveGuideProgress"></a>
#### 가이드 진행 저장

`PUT /settings/guide-progress` · `saveGuideProgress`

- 권한·추적: 본인 · UC-00-02
- 입력 → 정상 응답: [`GuideProgress`](#schema-GuideProgress) → 200 [`GuideProgress`](#schema-GuideProgress)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 가이드 위치를 조회하고 진행만 다시 저장한다.

- 1~5 단계 및 진행 저장.
- 체험은 실제 API 부수효과 없이 분리.

<a id="op-listAbsences"></a>
#### 부재 기간 목록 조회

`GET /settings/absences` · `listAbsences`

- 권한·추적: 본인 · UC-00-03/05-11
- 입력 → 정상 응답: `-` → 200 [`AbsenceList`](#schema-AbsenceList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 부재 기간 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 부재 기간 조회.

<a id="op-createAbsence"></a>
#### 부재 기간 등록

`POST /settings/absences` · `createAbsence`

- 권한·추적: 본인 · UC-00-03/05-11
- 입력 → 정상 응답: [`AbsenceInput`](#schema-AbsenceInput) → 201 [`Absence`](#schema-Absence)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효한 시간대와 시작·종료 시각을 확인한다.

- 시간대 및 구간 검증.
- 마감/보존 변화 없음.

<a id="op-updateAbsence"></a>
#### 부재 기간 변경

`PATCH /settings/absences/{absence_id}` · `updateAbsence`

- 권한·추적: 본인 · UC-00-03/05-11
- 입력 → 정상 응답: [`AbsenceInput`](#schema-AbsenceInput) → 200 [`Absence`](#schema-Absence)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 부재 기간과 변경 구간을 확인한다.

- 소급 변경 이력 및 집계 갱신.

<a id="op-removeAbsence"></a>
#### 부재 기간 삭제

`DELETE /settings/absences/{absence_id}` · `removeAbsence`

- 권한·추적: 본인 · UC-00-03/05-11
- 입력 → 정상 응답: `-` → 200 [`Empty`](#schema-Empty)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 부재 목록을 갱신한다.

- 설정 해제 후 유효 요청에 확인 기회 제공.

<a id="op-listSources"></a>
#### 입력·저장 위치 조회

`GET /sources` · `listSources`

- 권한·추적: 본인 · UC-00-04/06
- 입력 → 정상 응답: `-` → 200 [`SourceList`](#schema-SourceList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 등록된 자료·저장 위치를 갱신한다.

- query: `cursor?:str limit?:int`
- 입력/저장 소스 별도 조회.

<a id="op-registerSource"></a>
#### 입력·저장 위치 등록

`POST /sources` · `registerSource`

- 권한·추적: 본인 · UC-00-04/06
- 입력 → 정상 응답: [`SourceInput`](#schema-SourceInput) → 201 [`Source`](#schema-Source)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `OAUTH_SCOPE_REQUIRED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `PC_PERMISSION_REVOKED`<br>- `PC_REAUTH_REQUIRED` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용 폴더·실제 권한과 재동의 필요 여부를 안내한다.

- 읽기/쓰기 권한 분리.
- PC에는 핸들 식별자만 사용.

<a id="op-disconnectSource"></a>
#### 입력·저장 위치 해제

`POST /sources/{source_id}/disconnect` · `disconnectSource`

- 권한·추적: 소유자 · UC-06-07
- 입력 → 정상 응답: [`DisconnectInput`](#schema-DisconnectInput) → 202 [`Deletion`](#schema-Deletion)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `DELETE_IMPACT_CHANGED`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 연결과 삭제 선택을 확인한다.

- PC 핸들 정리, 신규 탐색 중단.
- 기존 자료 삭제 선택.

<a id="op-listChannels"></a>
#### 알림 목적지 조회

`GET /channels` · `listChannels`

- 권한·추적: 본인 · UC-00-08/09
- 입력 → 정상 응답: `-` → 200 [`ChannelList`](#schema-ChannelList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용된 채널 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 허용 목적지 목록.

<a id="op-connectChannel"></a>
#### 알림 목적지 연결

`POST /channels` · `connectChannel`

- 권한·추적: 본인 · UC-00-09
- 입력 → 정상 응답: [`ChannelInput`](#schema-ChannelInput) → 201 [`Channel`](#schema-Channel)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `OAUTH_SCOPE_REQUIRED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 429 | - `PROVIDER_RATE_LIMIT` |
| 500 | - `INTERNAL_ERROR` |
| 502 | - `INTEGRATION_UNAVAILABLE` |
| 503 | - `INTEGRATION_UNAVAILABLE` |
| 504 | - `INTEGRATION_UNAVAILABLE` |

- 화면: 실제 목적지·인증을 확인하고 검증되지 않은 채널을 활성화하지 않는다.

- 인증·목적지 검증 후 연결.
- 미검증 채널 비활성.

<a id="op-disconnectChannel"></a>
#### 알림 목적지 해제

`DELETE /channels/{channel_id}` · `disconnectChannel`

- 권한·추적: 본인 · UC-00-09
- 입력 → 정상 응답: `-` → 200 [`Empty`](#schema-Empty)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 연결 상태를 확인하고 남은 예약을 다시 조회한다.

- 이후 해당 채널 예약 차단.

<a id="op-getTemplate"></a>
#### 보고서 양식 조회

`GET /templates/{template_id}` · `getTemplate`

- 권한·추적: 가입자 · UC-00-05/01-01
- 입력 → 정상 응답: `-` → 200 [`Template`](#schema-Template)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용된 양식 목록과 선택을 확인한다.

- 요청자가 접근할 수 있는 버전의 항목·형식을 반환한다. 소유 범위 밖의 ID는 없는 ID와 동일하게 404 `RESOURCE_NOT_FOUND`로 처리한다. 응답은 기존 `Template` 5개 필드만 사용한다. S3 키·객체 URL·자격증명·내부 DOCX 매핑은 공개하지 않는다. 공용 양식은 운영 스크립트로 등록한다. 개인 양식 등록·관리 API는 [BE #134](https://github.com/clockout-tf/haejwo-be/issues/134)에서 별도 계약을 추가한다.
- 필수 입력 자료 설정 없음.

<a id="op-startChannelConnection"></a>
#### 외부 알림 채널 인증 시작

`POST /integrations/channel/start` · `startChannelConnection`

- 권한·추적: 본인 · UC-00-09
- 입력 → 정상 응답: [`ChannelConnectionInput`](#schema-ChannelConnectionInput) → 200 [`ChannelConnection`](#schema-ChannelConnection)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 429 | - `PROVIDER_RATE_LIMIT` |
| 500 | - `INTERNAL_ERROR` |
| 502 | - `INTEGRATION_UNAVAILABLE` |
| 503 | - `INTEGRATION_UNAVAILABLE` |
| 504 | - `INTEGRATION_UNAVAILABLE` |

- 화면: 지원되는 제공자 인증과 연결 상태를 확인한다.

- 제공자 인증 시작 또는 허용 자격증명 검증. Slack·Discord 자격증명이 올바르지 않으면 422 `SOURCE_ACCESS_FAILED`를 반환한다.
- 정확한 인증 방식은 제공자 계약 및 구현 검증에서 확정.
- 비밀은 암호화 저장.

<a id="op-completeChannelConnection"></a>
#### 외부 알림 채널 인증 완료

`POST /integrations/channel/complete` · `completeChannelConnection`

- 권한·추적: 본인 · UC-00-09
- 입력 → 정상 응답: [`ChannelConnectionCallback`](#schema-ChannelConnectionCallback) → 200 [`ChannelConnection`](#schema-ChannelConnection)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `OAUTH_STATE_INVALID`<br>- `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `OAUTH_SCOPE_REQUIRED` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 429 | - `PROVIDER_RATE_LIMIT` |
| 500 | - `INTERNAL_ERROR` |
| 502 | - `INTEGRATION_UNAVAILABLE` |
| 503 | - `INTEGRATION_UNAVAILABLE` |
| 504 | - `INTEGRATION_UNAVAILABLE` |

- 화면: 일회용 인증 상태와 실제 채널 권한을 검증한다.

- 인증이 필요한 채널은 state/code 검증 후 서버에서 교환 및 연결 상태 저장. Slack 인증 교환 실패 시 422 `SOURCE_ACCESS_FAILED`를 반환한다.

### 3.2 업무·예약

| 기능 | 메서드·경로 |
|---|---|
| [통합 메인 조회](#op-getDashboard) | `GET /dashboard` |
| [업무 전체 이력 조회](#op-listWorkflows) | `GET /workflows` |
| [즉시 작성 업무 시작](#op-startWorkflow) | `POST /workflows` |
| [업무 상세 조회](#op-getWorkflow) | `GET /workflows/{workflow_id}` |
| [업무별 작성 실행 이력 조회](#op-listRuns) | `GET /workflows/{workflow_id}/runs` |
| [작성 실행 상태 조회](#op-getRun) | `GET /runs/{run_id}` |
| [미승인 작성 실행 종료](#op-endRun) | `POST /runs/{run_id}/end` |
| [작성 실행의 서버 작업 조회](#op-listRunJobs) | `GET /runs/{run_id}/jobs` |
| [서버 작업 상태 조회](#op-getJob) | `GET /jobs/{job_id}` |
| [실패 작업 재시도](#op-retryJob) | `POST /jobs/{job_id}/retry` |
| [정기 보고 일정 조회](#op-listSchedules) | `GET /schedules` |
| [정기 보고 일정 등록](#op-createSchedule) | `POST /schedules` |
| [정기 보고 일정 변경](#op-updateSchedule) | `PATCH /schedules/{schedule_id}` |
| [예약 실행 회차 조회](#op-listOccurrences) | `GET /schedules/{schedule_id}/occurrences` |
| [미실행 회차 취소](#op-cancelOccurrence) | `POST /occurrences/{occurrence_id}/cancel` |

<a id="op-getDashboard"></a>
#### 통합 메인 조회

`GET /dashboard` · `getDashboard`

- 권한·추적: 가입자 · UC-01-01/05, UC-04-11, UC-05-05
- 입력 → 정상 응답: `-` → 200 [`Dashboard`](#schema-Dashboard)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 계정의 네 영역을 갱신한다.

- 통합 메인 4개 영역. `templates`는 요청자가 선택할 수 있는 활성 버전 목록이다. 기본 4종 외에 등록된 공용 양식도 같은 목록에 표시한다.
- 본인 활성 run과 배정 검토 독립.

<a id="op-listWorkflows"></a>
#### 업무 전체 이력 조회

`GET /workflows` · `listWorkflows`

- 권한·추적: 본인/허용 역할 · UC-01-05
- 입력 → 정상 응답: `-` → 200 [`WorkflowList`](#schema-WorkflowList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용 업무 이력 및 커서를 갱신한다.

- 쿼리 매개변수는 `cursor`, `limit`, `projection`이며 모두 선택 사항이다.
- `GET /workflows?projection=history`는 열람 가능한 보고서에만 `history_summary`를 포함한다. 열람 권한이 없으면 해당 필드를 생략한다.
- `projection`은 `history`만 허용한다. 생략하면 기존 목록 형식을 유지하며 요약을 반환하지 않는다.

<a id="op-startWorkflow"></a>
#### 즉시 작성 업무 시작

`POST /workflows` · `startWorkflow`

- 권한·추적: 작성자 · UC-01-01/07
- 입력 → 정상 응답: [`StartInput`](#schema-StartInput) → 201 [`StartResult`](#schema-StartResult)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `ACTIVE_SLOT_BUSY`<br>- `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 활성 업무·앞선 대기 업무를 안내한다. 자동 대기 등록하지 않는다.
- 저장된 처리 오류 예: `SOURCE_COLLECTION_FAILED`, `SOURCE_ACCESS_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `EXTRACTION_FAILED`, `ALL_INPUTS_INVALID`, `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`. HTTP 오류와 구분한다.

- 실행 키·슬롯·기존 대기 순서를 검사하고 설정 고정·입력 시작.
- 실행 불가 시 409, 자동 대기 등록 없음.

<a id="op-getWorkflow"></a>
#### 업무 상세 조회

`GET /workflows/{workflow_id}` · `getWorkflow`

- 권한·추적: 허용 역할 · UC-01-05
- 입력 → 정상 응답: `-` → 200 [`Workflow`](#schema-Workflow)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 권한 유효 업무를 다시 조회한다.

- 권한 있는 업무 요약.

<a id="op-listRuns"></a>
#### 업무별 작성 실행 이력 조회

`GET /workflows/{workflow_id}/runs` · `listRuns`

- 권한·추적: 허용 역할 · UC-01-05
- 입력 → 정상 응답: `-` → 200 [`RunList`](#schema-RunList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효 작성 실행 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 최초·후속 버전 작성 이력.

<a id="op-getRun"></a>
#### 작성 실행 상태 조회

`GET /runs/{run_id}` · `getRun`

- 권한·추적: 허용 역할 · UC-01-05
- 입력 → 정상 응답: `-` → 200 [`Run`](#schema-Run)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 단계·오류·슬롯을 갱신한다.
- 저장된 처리 오류 예: `SOURCE_COLLECTION_FAILED`, `SOURCE_ACCESS_FAILED`, `UPLOAD_FAILED`, `EXTRACTION_FAILED`, `ALL_INPUTS_INVALID`, `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`. HTTP 오류와 구분한다.

- 단계 및 슬롯/오류 조회.

<a id="op-endRun"></a>
#### 미승인 작성 실행 종료

`POST /runs/{run_id}/end` · `endRun`

- 권한·추적: 작성자 · UC-01-06
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Run`](#schema-Run)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 미승인 실행만 종료할 수 있는지 확인한다.

- 해당 미승인 작업 종료, 이미 승인된 발송 유지.

<a id="op-listRunJobs"></a>
#### 작성 실행의 서버 작업 조회

`GET /runs/{run_id}/jobs` · `listRunJobs`

- 권한·추적: 작성자/허용 역할 · UC-01-05/12, UC-03-03
- 입력 → 정상 응답: `-` → 200 [`JobList`](#schema-JobList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 단계별 Job 상태를 갱신한다.
- 저장된 처리 오류 예: `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`, `RESULT_UNKNOWN`, `PROVIDER_RATE_LIMIT`, `INTEGRATION_UNAVAILABLE`, `SOURCE_ACCESS_FAILED`, `SOURCE_COLLECTION_FAILED`, `EXTRACTION_FAILED`, `UPLOAD_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `PC_PERMISSION_REVOKED`, `ATTACHMENT_UNAVAILABLE`, `INTERNAL_ERROR`, `RESOURCE_EXPIRED`. HTTP 오류와 구분한다.

- query: `cursor?:str limit?:int`
- 단계별 상태·실패 지점 조회.
- 내부 비밀 비노출.

<a id="op-getJob"></a>
#### 서버 작업 상태 조회

`GET /jobs/{job_id}` · `getJob`

- 권한·추적: 허용 역할 · UC-01-05/12, UC-03-03
- 입력 → 정상 응답: `-` → 200 [`Job`](#schema-Job)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: Job의 저장된 오류·결과 확인 수준을 표시한다.
- 저장된 처리 오류 예: `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`, `RESULT_UNKNOWN`, `PROVIDER_RATE_LIMIT`, `INTEGRATION_UNAVAILABLE`, `SOURCE_ACCESS_FAILED`, `SOURCE_COLLECTION_FAILED`, `EXTRACTION_FAILED`, `UPLOAD_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `PC_PERMISSION_REVOKED`, `ATTACHMENT_UNAVAILABLE`, `INTERNAL_ERROR`, `RESOURCE_EXPIRED`. HTTP 오류와 구분한다.

- 해당 작업의 기준 상태 조회.

<a id="op-retryJob"></a>
#### 실패 작업 재시도

`POST /jobs/{job_id}/retry` · `retryJob`

- 권한·추적: 해당 작업 해결 권한 · UC-01-12, UC-02-05, UC-03-03, UC-04-19
- 입력 → 정상 응답: [`RetryInput`](#schema-RetryInput) → 202 [`Job`](#schema-Job)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `AI_COST_LIMIT`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `JOB_NOT_RETRYABLE`<br>- `RESULT_UNKNOWN` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `AI_PROVIDER_CONFIG_UNAVAILABLE` |

- 화면: 실패 단계와 재실행 가능 근거를 확인한다. 불명확이면 결과 대조 화면으로 이동한다.
- 저장된 처리 오류 예: `RESULT_UNKNOWN`, `JOB_TIMEOUT`, `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`. HTTP 오류와 구분한다.

- 실패 단계만 안전 복구. unknown은 거절, 성공 반복 금지.

<a id="op-listSchedules"></a>
#### 정기 보고 일정 조회

`GET /schedules` · `listSchedules`

- 권한·추적: 본인 · UC-01-02
- 입력 → 정상 응답: `-` → 200 [`ScheduleList`](#schema-ScheduleList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 일정 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 정기 보고 일정 목록.

<a id="op-createSchedule"></a>
#### 정기 보고 일정 등록

`POST /schedules` · `createSchedule`

- 권한·추적: 본인 · UC-01-02/03
- 입력 → 정상 응답: [`ScheduleInput`](#schema-ScheduleInput) → 201 [`Schedule`](#schema-Schedule)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현지 시간대와 예약 규칙을 확인한다.

- 시간대·일정·보고기간 규칙 저장.

<a id="op-updateSchedule"></a>
#### 정기 보고 일정 변경

`PATCH /schedules/{schedule_id}` · `updateSchedule`

- 권한·추적: 소유자 · UC-01-02
- 입력 → 정상 응답: [`SchedulePatch`](#schema-SchedulePatch) → 200 [`Schedule`](#schema-Schedule)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `SCHEDULE_VERSION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 일정 버전과 변경 범위를 비교한다.

- 일정 버전 검사 및 이후 회차 적용. 양식 변경 시 사용자가 미실행 회차 적용 여부를 선택한다. 동의한 scheduled·queued 회차는 양식만 변경하며 시작된 회차는 제외한다. 시작과 경합하면 잠금 아래 상태를 재검사한다.

<a id="op-listOccurrences"></a>
#### 예약 실행 회차 조회

`GET /schedules/{schedule_id}/occurrences` · `listOccurrences`

- 권한·추적: 소유자 · UC-01-03/04
- 입력 → 정상 응답: `-` → 200 [`OccurrenceList`](#schema-OccurrenceList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 예정·대기·시작 상태를 다시 조회한다.

- query: `cursor?:str limit?:int`
- 예정·대기·시작·취소 구분.

<a id="op-cancelOccurrence"></a>
#### 미실행 회차 취소

`POST /occurrences/{occurrence_id}/cancel` · `cancelOccurrence`

- 권한·추적: 소유자 · UC-01-04
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Occurrence`](#schema-Occurrence)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 이미 시작된 회차는 취소하지 않고 현재 실행 상태를 안내한다.

- 미실행 회차만 취소.

### 3.3 자료·음성·PC

| 기능 | 메서드·경로 |
|---|---|
| [파일 업로드 용량 예약](#op-reserveUpload) | `POST /uploads` |
| [예약 파일 바이트 전송](#op-uploadContent) | `PUT /uploads/{upload_id}/content` |
| [미사용 업로드 예약 해제](#op-releaseUpload) | `DELETE /uploads/{upload_id}` |
| [선택 입력 자료 상태 조회](#op-listInputs) | `GET /runs/{run_id}/inputs` |
| [실제 입력 대상 등록](#op-selectInput) | `POST /runs/{run_id}/inputs` |
| [회사별 개인 PC 입력 출처 목록](#op-listCompanyPcInputSources) | `GET /companies/{company_id}/pc-input-sources` |
| [개인 PC 입력 출처 회사 지정](#op-designateCompanyPcInputSource) | `POST /companies/{company_id}/pc-input-sources` |
| [개인 PC 입력 출처 지정 철회](#op-revokeCompanyPcInputSource) | `POST /companies/{company_id}/pc-input-sources/{designation_id}/revoke` |
| [회사 PC 출처 기밀 기본값 조회·변경](#op-getCompanyPcInputSourceClassificationDefault) | `GET/PUT /companies/{company_id}/pc-input-sources/{designation_id}/classification-default` |
| [기존 입력의 역할 선택 교체](#op-replaceInputRoleSelection) | `PATCH /runs/{run_id}/inputs/role-selection` |
| [업로드 파일을 입력에 연결](#op-attachInputUpload) | `POST /inputs/{input_id}/upload` |
| [입력 재확보 또는 제외](#op-resolveInput) | `POST /inputs/{input_id}/actions` |
| [입력 선택 종료](#op-completeInputSelection) | `POST /runs/{run_id}/input-selection/complete` |
| [원본 문서 검색·조회](#op-listDocuments) | `GET /documents` |
| [중요 원본 변경 추적 설정](#op-setTracking) | `PATCH /documents/{document_id}/tracking` |
| [원본 버전 목록 조회](#op-listDocumentVersions) | `GET /documents/{document_id}/versions` |
| [원본 버전 비교](#op-diffDocument) | `GET /documents/{document_id}/diff` |
| [과거 원본 내부 복원](#op-restoreDocument) | `POST /documents/{document_id}/restore` |
| [허용된 파일 다운로드](#op-downloadFile) | `GET /files/{file_ref_id}` |
| [등록 기기 활성 신호](#op-heartbeatDevice) | `POST /devices/heartbeat` |
| [PC 파일 요청 조회](#op-listPcCommands) | `GET /devices/{device_id}/commands` |
| [PC 파일 조작 실행권 확보](#op-claimPcCommand) | `POST /pc-commands/{command_id}/claim` |
| [PC 파일 조작 결과 제출](#op-submitPcResult) | `POST /pc-commands/{command_id}/result` |
| [녹음 시작 등록](#op-startRecording) | `POST /runs/{run_id}/recordings` |
| [녹음 조각 전송](#op-putAudioChunk) | `PUT /recordings/{recording_id}/chunks/{seq}` |
| [녹음 수신 상태 조회](#op-getRecording) | `GET /recordings/{recording_id}` |
| [녹음 종료 및 전사 등록](#op-finishRecording) | `POST /recordings/{recording_id}/finish` |
| [녹음 중단 기록](#op-interruptRecording) | `POST /recordings/{recording_id}/interrupt` |
| [읽기 전용 전사 조회](#op-getTranscript) | `GET /transcripts/{transcript_id}` |
| [실제 입력 실패 기록](#op-reportInputFailure) | `POST /inputs/{input_id}/failure` |

<a id="op-reserveUpload"></a>
#### 파일 업로드 용량 예약

`POST /uploads` · `reserveUpload`

- 권한·추적: 가입자 · UC-01-09, UC-06-02
- 입력 → 정상 응답: [`UploadInput`](#schema-UploadInput) → 201 [`Upload`](#schema-Upload)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_COUNT_LIMIT`<br>- `FILE_SIZE_LIMIT`<br>- `STORAGE_QUOTA_EXCEEDED` |
| 422 | - `UNSUPPORTED_FORMAT`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 용량·선택 대상·지원 형식 및 유효 예약을 확인한다.

- 입력·백업·PC 결과 용량 예약, 증빙 전용 업로드 금지.

<a id="op-uploadContent"></a>
#### 예약 파일 바이트 전송

`PUT /uploads/{upload_id}/content` · `uploadContent`

- 권한·추적: 예약 소유자 · UC-01-09, UC-06-02
- 입력 → 정상 응답: `binary` → 200 [`Upload`](#schema-Upload)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT`<br>- `STORAGE_QUOTA_EXCEEDED` |
| 422 | - `INVALID_CONTENT`<br>- `UPLOAD_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실제 크기·해시·예약을 확인한다. 업로드 상태를 재조회한 후 실패 구간만 복구한다.

- 실제 바이트·SHA256 검사, staged.
- 원본과 업로드 성공 구분.

<a id="op-releaseUpload"></a>
#### 미사용 업로드 예약 해제

`DELETE /uploads/{upload_id}` · `releaseUpload`

- 권한·추적: 예약 소유자 · UC-01-09/12
- 입력 → 정상 응답: `-` → 200 [`Empty`](#schema-Empty)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 이미 소비된 예약인지 확인하고 성공 참조를 삭제하지 않는다.

- 미사용 예약 해제 및 staged 객체 정리.

<a id="op-listInputs"></a>
#### 선택 입력 자료 상태 조회

`GET /runs/{run_id}/inputs` · `listInputs`

- 권한·추적: 작성자/허용 검토자 · UC-01-10/12
- 입력 → 정상 응답: `-` → 200 [`InputList`](#schema-InputList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실패 대상과 저장된 오류를 표시한다.
- 저장된 처리 오류 예: `SOURCE_COLLECTION_FAILED`, `SOURCE_ACCESS_FAILED`, `UPLOAD_FAILED`, `EXTRACTION_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `PC_PERMISSION_REVOKED`. HTTP 오류와 구분한다.

- query: `cursor?:str limit?:int`
- 선택·확보 실패·유효 입력 상태와 오류 표시.

<a id="op-selectInput"></a>
#### 실제 입력 대상 등록

`POST /runs/{run_id}/inputs` · `selectInput`

- 권한·추적: 작성자 · UC-01-08/09
- 입력 → 정상 응답: [`InputSelection`](#schema-InputSelection) → 201 [`InputItem`](#schema-InputItem)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `OAUTH_SCOPE_REQUIRED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_COUNT_LIMIT`<br>- `FILE_SIZE_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 자료의 선택 범위·출처·허용 접근을 확인한다.
- 저장된 처리 오류 예: `SOURCE_COLLECTION_FAILED`, `SOURCE_ACCESS_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `EXTRACTION_FAILED`. HTTP 오류와 구분한다.

- 선택 자료 식별 정보를 등록.
- 생성 전 변경 시 선택 확정 재검사.

<a id="op-replaceInputRoleSelection"></a>
#### 기존 입력의 역할 선택 교체

`PATCH /runs/{run_id}/inputs/role-selection` · `replaceInputRoleSelection`

- 권한·추적: 현재 Run 쓰기 권한자 · UC-01-08/10/12, UC-03-01. 개인/독립 팀 Run은 owner, 회사 Run은 현재 활성 권한이 있는 assignee만 변경할 수 있다.
- 입력 → 정상 응답: [`InputRoleSelection`](#schema-InputRoleSelection) → 200 [`InputRoleSelectionResult`](#schema-InputRoleSelectionResult)
- 역할 멤버십 교체: `input_ids`는 해당 역할의 전체 희망 집합이다. 지정한 기존 같은 Run의 InputItem만 연결하고, 목록에서 빠진 기존 항목은 `role_id`만 해제한다. 입력 행·원본·근거·출처·owner·권한은 삭제하거나 새로 만들지 않는다. 빈 목록은 역할 연결만 해제하며 필수 역할은 계속 보완 대기한다. 선택 역할의 부재만으로 진행을 막지 않는다.
- 경합·상태: `expected_state_version`이 현재 Run과 다르면 전체 요청을 `409 INVALID_STATE`로 거절한다. Run 및 영향받는 입력을 안정된 ID 순서로 잠그고, 현재 쓰기 권한·회사 assignee·source 권한·입력 digest·동일 Run 소속·제외 여부·고정 역할 정의를 재검사한다. 전체 교체는 전부 적용하거나 전혀 적용하지 않는다. 실제 변경은 `state_version`을 한 번 올리고, 같은 집합 재요청은 no-op으로 버전을 올리지 않는다.
- 재개 범위: 비종료 `collecting` 또는 `blocked`/`input_collection` 해결 대기에서 생성 입력 snapshot·생성 Job 등록 전에만 변경할 수 있다. 이미 선택을 닫았거나 확정한 회차는 두 시각만 초기화해 선택 보완 상태로 되돌린다. 저장된 후보 행은 유지하며 새 탐색을 예약하지 않는다. 변경 뒤 `completeInputSelection`을 명시 호출해 준비를 다시 검사한다. 진행 중 수집이 없으면 기존 후보를 재사용한다.
- 데이터셋: declarative·domain 모두 역할당 파일을 최대 하나 지정하며, 허용 형식, schema, 필수 열, 키·시간 열과 중복 정책을 검증한다. 서로 다른 역할에는 각각 파일을 지정할 수 있다. 자동 후보가 모호하면 사용자 선택 전까지 입력 준비를 차단한다. 검증은 변경 전에 수행하고 결과를 commit 직전에 재확인한다.
- 공통 생성 준비: 수동·자동·예약 흐름은 동일한 서버 준비 게이트를 사용한다. 모든 필수 역할과 유효 입력 최소 1개가 준비된 뒤에만 snapshot/생성 Job을 등록한다. 역할 누락·자동 후보 모호·미검증 데이터셋은 `blocked_stage=input_collection` 해결 대기로 남고 생성·계산·AI 호출을 하지 않는다. 역할 없는 양식의 기존 전체 비제외 입력 준비 조건은 유지한다. 권한과 분류 정책은 수집 후 및 snapshot 직전에 재검사한다.
- SHA-256: Run 전체 원본 바이트 해시가 같은 입력은 계산에서 한 번만 집계하되 각 Item·source·owner·권한·근거 참조는 보존한다. 저장량은 기존 논리 파일 참조별 계산을 유지한다.

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_COUNT_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: Run 상태 버전, 현재 역할 입력 목록, 필수/선택 역할의 준비와 schema/key 검증 결과를 갱신한다. 서로 다른 Run의 ID나 접근할 수 없는 자료는 반환하지 않는다.

<a id="op-attachInputUpload"></a>
#### 업로드 파일을 입력에 연결

`POST /inputs/{input_id}/upload` · `attachInputUpload`

- 권한·추적: 작성자 · UC-01-09/12
- 입력 → 정상 응답: [`UploadLink`](#schema-UploadLink) → 202 [`InputItem`](#schema-InputItem)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_COUNT_LIMIT`<br>- `STORAGE_QUOTA_EXCEEDED`<br>- `FILE_SIZE_LIMIT` |
| 422 | - `INVALID_CONTENT`<br>- `UPLOAD_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효 staged 예약과 실제 해시를 확인한다.
- 저장된 처리 오류 예: `EXTRACTION_FAILED`, `JOB_TIMEOUT`. HTTP 오류와 구분한다.

- 선택 자료의 staged upload 소비.
- 실제 확보 실패는 해당 input에 기록.

<a id="op-resolveInput"></a>
#### 입력 재확보 또는 제외

`POST /inputs/{input_id}/actions` · `resolveInput`

- 권한·추적: 작성자 · UC-01-10/12
- 입력 → 정상 응답: [`InputAction`](#schema-InputAction) → 200 [`InputItem`](#schema-InputItem)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `OAUTH_SCOPE_REQUIRED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SOURCE_ACCESS_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실패 자료 재확보 또는 명시 제외. 생성 성공 후 범위 변경 불가.
- 저장된 처리 오류 예: `SOURCE_COLLECTION_FAILED`, `SOURCE_ACCESS_FAILED`, `EXTRACTION_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`. HTTP 오류와 구분한다.

- 실패 단계 재확보 또는 작성자 명시 제외.
- 변경 범위 전체 준비 후 자동 생성.

<a id="op-completeInputSelection"></a>
#### 입력 선택 종료

`POST /runs/{run_id}/input-selection/complete` · `completeInputSelection`

- 권한·추적: 현재 Run 쓰기 권한자 · UC-01-07~09, UC-03-01. 개인/독립 팀 Run은 owner, 회사 Run은 현재 활성 권한이 있는 assignee다.
- 입력 → 정상 응답: [`SelectionClosed`](#schema-SelectionClosed) → 200 [`Run`](#schema-Run)
- 두 제외 목록을 합쳐 선택 완료와 같은 트랜잭션에 저장한다. 목록을 생략하면 기존 선택을 유지한다.

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `ALL_INPUTS_INVALID`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 선택 종료 여부 및 모든 선택 자료·전사 준비 상태를 표시한다.
- 저장된 처리 오류 예: `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`, `INTEGRATION_UNAVAILABLE`. HTTP 오류와 구분한다.

- 최초 선택 종료 또는 역할 보완 뒤 명시 완료를 기록한다. 선택이 재개된 경우 저장된 후보를 재사용하고 진행 중 수집이 없으면 새 탐색을 예약하지 않는다. 준비 게이트는 수동·자동·예약 실행이 공유한다. 역할 정의 양식은 모든 필수 역할에 유효 입력과 Run 전체 유효 입력 1개 이상이 필요하다. 같은 역할에는 파일을 최대 하나 연결하며 고정 형식·schema·key를 검증한다. 필수 역할 누락, 모호한 자동 후보 또는 미검증 데이터셋이면 Run을 `blocked_stage=input_collection`으로 보존하고 `input_ready=false`로 응답한다. 생성 입력 snapshot·Job·계산·AI 호출은 등록하지 않는다. 선택 역할의 부재·실패·제외만으로 다른 준비된 필수 역할의 진행을 막지 않는다. 조건 충족 시 Run 잠금 아래 현재 권한·source와 입력 상태를 다시 검사하고 생성 Job을 한 번 등록한다. 역할이 없는 기존 양식은 비제외 전체 선택 입력의 확보·추출·전사가 완료되어야 한다.

<a id="op-listDocuments"></a>
#### 원본 문서 검색·조회

`GET /documents` · `listDocuments`

- 권한·추적: 허용 역할 · UC-01-10/11
- 입력 → 정상 응답: `-` → 200 [`DocumentList`](#schema-DocumentList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용 원본 검색 결과를 갱신한다.

- query: `q?:str cursor?:str limit?:int`
- 각 목록 항목은 `Document`의 추적 정보를 반환한다. 소유자 화면은 추적을 끄면 ‘추적 꺼짐’, 켜면 ‘추적 켜짐’, 제한 사유가 있으면 ‘추적 제한’과 해당 사유를 표시한다. 추적을 켠 경우 마지막 성공 시각 또는 ‘원문 확인 기록 없음’을 함께 표시한다. 조회 시 DB에서 접근 권한을 다시 확인한다. 공유받은 문서의 추적 제한 사유와 성공 시각은 모두 `null`이다.

<a id="op-setTracking"></a>
#### 중요 원본 변경 추적 설정

`PATCH /documents/{document_id}/tracking` · `setTracking`

- 권한·추적: 작성자 · UC-00-07, UC-01-11
- 입력 → 정상 응답: [`TrackInput`](#schema-TrackInput) → 200 [`Document`](#schema-Document)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 원본 추적 설정과 원본 접근 상태를 확인한다.

- 요청 본문에는 `tracked`만 보낸다. 응답은 목록 항목과 같은 추적 정보를 담는다. 설정을 바꾸는 것만으로 마지막 검사 성공 시각이 갱신되지는 않는다.

<a id="op-listDocumentVersions"></a>
#### 원본 버전 목록 조회

`GET /documents/{document_id}/versions` · `listDocumentVersions`

- 권한·추적: 허용 역할 · UC-04-05
- 입력 → 정상 응답: `-` → 200 [`DocumentVersionList`](#schema-DocumentVersionList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효 원본 버전과 권한을 다시 조회한다.

- query: `cursor?:str limit?:int`
- 원본 버전 조회.

<a id="op-diffDocument"></a>
#### 원본 버전 비교

`GET /documents/{document_id}/diff` · `diffDocument`

- 권한·추적: 허용 역할 · UC-04-05
- 입력 → 정상 응답: `-` → 200 [`VersionDiff`](#schema-VersionDiff)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효한 두 버전으로 비교 대상을 다시 선택한다.

- query: `left_id:uuid right_id:uuid`
- 두 버전 권한 검사, 추출 실패는 메타 비교.

<a id="op-restoreDocument"></a>
#### 과거 원본 내부 복원

`POST /documents/{document_id}/restore` · `restoreDocument`

- 권한·추적: 작성자 · UC-04-06
- 입력 → 정상 응답: [`RestoreInput`](#schema-RestoreInput) → 201 [`DocumentVersion`](#schema-DocumentVersion)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `REVISION_CONFLICT`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `STORAGE_QUOTA_EXCEEDED`<br>- `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용 원본 버전 및 저장 한도를 확인한다.

- 서버 내부 새 원본 버전.
- 외부 덮어쓰기 금지.

<a id="op-downloadFile"></a>
#### 허용된 파일 다운로드

`GET /files/{file_ref_id}` · `downloadFile`

- 권한·추적: 허용 역할 · UC-02-04, UC-04-20, UC-06-01
- 입력 → 정상 응답: `-` → 200 `binary`

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `INVALID_STATE` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 파일 참조·권한·보존 상태를 확인하고 만료 파일 접근을 차단한다.

- 논리 참조별 권한·만료·삭제 확인 후 파일 스트리밍.
- 해시/저장 키 직접 조회 없음.

<a id="op-heartbeatDevice"></a>
#### 등록 기기 활성 신호

`POST /devices/heartbeat` · `heartbeatDevice`

- 권한·추적: 본인 기기 · UC-00-04/06, UC-01-08
- 입력 → 정상 응답: [`DeviceInput`](#schema-DeviceInput) → 200 [`Device`](#schema-Device)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 계정 기기 연결을 갱신한다.

- 활성 기기 갱신, 핸들 권한은 실제 조작 시 별도 확인.

<a id="op-listPcCommands"></a>
#### PC 파일 요청 조회

`GET /devices/{device_id}/commands` · `listPcCommands`

- 권한·추적: 본인 기기 · UC-01-08/11, UC-04-17, UC-06-03
- 입력 → 정상 응답: `-` → 200 [`PcCommandList`](#schema-PcCommandList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 기기의 실행 가능한 명령을 다시 조회한다.

- query: `cursor?:str limit?:int`
- 해당 기기의 미처리 PC 요청만.

<a id="op-claimPcCommand"></a>
#### PC 파일 조작 실행권 확보

`POST /pc-commands/{command_id}/claim` · `claimPcCommand`

- 권한·추적: 본인 기기 · UC-01-08, UC-04-17
- 입력 → 정상 응답: [`PcClaim`](#schema-PcClaim) → 200 [`PcClaimResult`](#schema-PcClaimResult)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `PC_COMMAND_CONFLICT`<br>- `PC_OFFLINE`<br>- `PC_PERMISSION_REVOKED`<br>- `PC_REAUTH_REQUIRED` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 기기 연결·실제 권한을 확인하고 같은 명령을 중복 조작하지 않는다.

- 중복 조작 방지용 실행권.
- 현재 기기/요청 조건 확인.

<a id="op-submitPcResult"></a>
#### PC 파일 조작 결과 제출

`POST /pc-commands/{command_id}/result` · `submitPcResult`

- 권한·추적: 본인 기기 · UC-01-08/11, UC-04-17, UC-06-03
- 입력 → 정상 응답: [`PcResult`](#schema-PcResult) → 200 [`PcCommand`](#schema-PcCommand)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `PC_COMMAND_CONFLICT` |
| 413 | - `STORAGE_QUOTA_EXCEEDED`<br>- `FILE_SIZE_LIMIT` |
| 422 | - `INVALID_CONTENT`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실행권과 실제 처리 결과를 대조한다. 오래된 실행권 결과는 적용하지 않는다.

- 권한/재승인/미접속/결과 불명확 구분.
- 실제 결과만 기록.

<a id="op-startRecording"></a>
#### 녹음 시작 등록

`POST /runs/{run_id}/recordings` · `startRecording`

- 권한·추적: 작성자 · UC-02-01
- 입력 → 정상 응답: [`RecordingInput`](#schema-RecordingInput) → 201 [`Recording`](#schema-Recording)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `RECORDING_LIMIT`<br>- `STORAGE_QUOTA_EXCEEDED`<br>- `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 지원·마이크 권한·저장량·현재 녹음 상태를 검사한다.

- 사용자가 녹음 시작 조작.
- 실제 장치 권한은 브라우저.

<a id="op-putAudioChunk"></a>
#### 녹음 조각 전송

`PUT /recordings/{recording_id}/chunks/{seq}` · `putAudioChunk`

- 권한·추적: 작성자 · UC-02-01/03
- 입력 → 정상 응답: `multipart:ChunkInput` → 200 [`Recording`](#schema-Recording)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT`<br>- `RECORDING_LIMIT`<br>- `STORAGE_QUOTA_EXCEEDED` |
| 422 | - `INVALID_CONTENT`<br>- `UPLOAD_FAILED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 누락 순번과 해시를 대조하고 저장된 조각은 중복 저장하지 않는다.

- 5초 조각, ID·순서·해시·용량 검사.
- 동일 조각 재전송 멱등.

<a id="op-getRecording"></a>
#### 녹음 수신 상태 조회

`GET /recordings/{recording_id}` · `getRecording`

- 권한·추적: 작성자 · UC-02-03/05
- 입력 → 정상 응답: `-` → 200 [`Recording`](#schema-Recording)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 서버 저장 조각과 누락 구간을 확인한다.
- 저장된 처리 오류 예: `JOB_TIMEOUT`, `INVALID_CONTENT`, `INTERNAL_ERROR`. HTTP 오류와 구분한다.

- 서버 수신 순서/누락 범위 조회.

<a id="op-finishRecording"></a>
#### 녹음 종료 및 전사 등록

`POST /recordings/{recording_id}/finish` · `finishRecording`

- 권한·추적: 작성자 · UC-02-01~03
- 입력 → 정상 응답: [`FinishRecording`](#schema-FinishRecording) → 202 [`Recording`](#schema-Recording)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `INVALID_CONTENT`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 저장된 유효 구간과 전사 Job 상태를 확인한다.
- 저장된 처리 오류 예: `JOB_TIMEOUT`, `INVALID_CONTENT`, `INTERNAL_ERROR`. HTTP 오류와 구분한다.

- 저장된 구간 확정, 누락 표시, 전사 Job 등록.

<a id="op-interruptRecording"></a>
#### 녹음 중단 기록

`POST /recordings/{recording_id}/interrupt` · `interruptRecording`

- 권한·추적: 작성자 · UC-02-03/05
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Recording`](#schema-Recording)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 기존 녹음의 상태와 저장 구간을 확인한다.

- 단절/중단 안내 및 저장 구간 유지.

<a id="op-getTranscript"></a>
#### 읽기 전용 전사 조회

`GET /transcripts/{transcript_id}` · `getTranscript`

- 권한·추적: 권한 있는 작성자/검토자 · UC-02-02/04
- 입력 → 정상 응답: `-` → 200 [`Transcript`](#schema-Transcript)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 읽기 전용 전사 및 발화 시간 구간을 표시한다.

- 원문/자동 보정/발화 시간 읽기 전용.
- 수정 API 없음.

<a id="op-reportInputFailure"></a>
#### 실제 입력 실패 기록

`POST /inputs/{input_id}/failure` · `reportInputFailure`

- 권한·추적: 작성자 · UC-01-09/12
- 입력 → 정상 응답: [`InputFailure`](#schema-InputFailure) → 200 [`InputItem`](#schema-InputItem)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실제로 선택한 자료와 오류 발생 조건을 확인한다.
- 저장된 처리 오류 예: `SOURCE_COLLECTION_FAILED`, `SOURCE_ACCESS_FAILED`, `UPLOAD_FAILED`, `EXTRACTION_FAILED`. HTTP 오류와 구분한다.

- 실제 선택 자료의 확보 실패와 원인을 기록.
- 다른 유효 자료가 있어도 자동 누락 금지.

### 3.4 보고서·검토

출력 DTO의 `BoundDocument.print_layout.charts[*].legend_inset_pt`는 composition-bar 범례의 좌우 여백(pt)이다. 값은 0~32pt이며, 생략하면 0을 사용한다. 렌더링 후 범례 너비는 32pt 이상이어야 한다. 필드와 값 범위는 OpenAPI의 `PrintLayout`을 기준으로 한다.

| 기능 | 메서드·경로 |
|---|---|
| [보고서 정보 조회](#op-getReport) | `GET /reports/{report_id}` |
| [보고서 정식 버전 목록](#op-listReportRevisions) | `GET /reports/{report_id}/revisions` |
| [정식 보고서 버전 조회](#op-getRevision) | `GET /report-revisions/{revision_id}` |
| [보고서 버전 비교](#op-diffReport) | `GET /reports/{report_id}/diff` |
| [보고서 내부 복원](#op-restoreReport) | `POST /reports/{report_id}/restore` |
| [보고서 편집 시작](#op-startEdit) | `POST /reports/{report_id}/edits` |
| [편집 상태·임시 내용 조회](#op-getEdit) | `GET /edits/{edit_id}` |
| [편집 임시 저장](#op-saveDraft) | `PUT /edits/{edit_id}/draft` |
| [편집 중 신호 갱신](#op-heartbeatEdit) | `POST /edits/{edit_id}/heartbeat` |
| [편집 내용 정식 확정](#op-commitEdit) | `POST /edits/{edit_id}/commit` |
| [승인 선행 후 작성자 선택](#op-chooseAfterApproval) | `POST /edits/{edit_id}/choice` |
| [임시 편집 취소](#op-cancelEdit) | `POST /edits/{edit_id}/cancel` |
| [AI 검수 결과 조회](#op-listChecks) | `GET /report-revisions/{revision_id}/checks` |
| [필요 항목 AI 재검수](#op-requestRecheck) | `POST /reports/{report_id}/rechecks` |
| [승인용 출력물 준비](#op-prepareOutputs) | `POST /report-revisions/{revision_id}/outputs` |
| [대상별 출력물 조회](#op-listOutputs) | `GET /report-revisions/{revision_id}/outputs` |
| [독립 보고서 검토자 배정](#op-setReviewer) | `PUT /reports/{report_id}/reviewer` |
| [고정 출력물 검토 요청](#op-requestReview) | `POST /reports/{report_id}/review-requests` |
| [검토 요청 목록 조회](#op-listReviewRequests) | `GET /review-requests` |
| [검토 상세·판정 이력 조회](#op-getReview) | `GET /review-requests/{review_id}` |
| [민감 경고 확인](#op-acknowledgeSensitiveWarnings) | `POST /review-requests/{review_id}/sensitive-warning-acknowledgements` |
| [보고서 승인](#op-approveReport) | `POST /review-requests/{review_id}/approve` |
| [보고서 반려](#op-rejectReport) | `POST /review-requests/{review_id}/reject` |

<a id="op-getReport"></a>
#### 보고서 정보 조회

`GET /reports/{report_id}` · `getReport`

`audience=nicknames`를 요청하면 개인 보고서 소유자 또는 현재 배정된 회사 보고서 작성자에게 현재 전달 대상의 `recipient_nicknames`를 반환한다. 다른 조회자이거나 현재 버전 또는 표시할 대상이 없으면 빈 배열을 반환한다. 생략 시 이 필드는 제공하지 않는다.

- 권한·추적: 작성자/배정 검토자 · UC-04-03/05
- 입력 → 정상 응답: `-` → 200 [`Report`](#schema-Report)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신본 없음과 접근 불가를 구분한다.

- 최신본 없음은 null.
- 검토자는 허용된 자료만.

<a id="op-listReportRevisions"></a>
#### 보고서 정식 버전 목록

`GET /reports/{report_id}/revisions` · `listReportRevisions`

- 권한·추적: 허용 역할 · UC-04-05
- 입력 → 정상 응답: `-` → 200 [`RevisionList`](#schema-RevisionList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효 버전 이력을 갱신한다.

- query: `cursor?:str limit?:int`
- 권한·보존 유효 버전만.

<a id="op-getRevision"></a>
#### 정식 보고서 버전 조회

`GET /report-revisions/{revision_id}` · `getRevision`

- 권한·추적: 허용 역할 · UC-04-03/05, UC-03-02
- 입력 → 정상 응답: `-` → 200 [`Revision`](#schema-Revision)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 허용 버전과 근거 참조를 다시 조회한다.

- 근거 권한에 따라 참조 필터, 실제 제목과 표시 구분.

<a id="op-diffReport"></a>
#### 보고서 버전 비교

`GET /reports/{report_id}/diff` · `diffReport`

- 권한·추적: 허용 역할 · UC-04-05
- 입력 → 정상 응답: `-` → 200 [`VersionDiff`](#schema-VersionDiff)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효한 두 버전으로 비교 대상을 다시 선택한다.

- query: `left_id:uuid right_id:uuid`
- 안정 항목 ID 기반 비교.

<a id="op-restoreReport"></a>
#### 보고서 내부 복원

`POST /reports/{report_id}/restore` · `restoreReport`

- 권한·추적: 작성자 · UC-04-06
- 입력 → 정상 응답: [`RestoreInput`](#schema-RestoreInput) → 201 [`Revision`](#schema-Revision)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `ACTIVE_SLOT_BUSY`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SENSITIVE_DATA_BLOCKED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SENSITIVE_CHECK_UNAVAILABLE` |

- 화면: 슬롯 및 예상 버전 확인 후 새 버전을 복원한다.

- 슬롯 확보와 예상 최신 버전 검사 후 새 정식 버전.
- 재승인.
- VUL-01: 되살릴 버전을 새 버전으로 저장하기 전에 같은 검사를 한다. 고위험 보호 값은 422 `SENSITIVE_DATA_BLOCKED`, 검사 모듈 장애는 503 `SENSITIVE_CHECK_UNAVAILABLE`.

<a id="op-startEdit"></a>
#### 보고서 편집 시작

`POST /reports/{report_id}/edits` · `startEdit`

- 권한·추적: 작성자 · UC-04-04/11/13
- 입력 → 정상 응답: [`EditStart`](#schema-EditStart) → 201 [`EditSession`](#schema-EditSession)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `ACTIVE_SLOT_BUSY`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 정식 버전·승인 선행 선택 상태를 확인한다.

- 예상 Revision·관찰한 검토/승인 ID로 경합 구분.
- 승인 선행이면 awaiting_choice.

<a id="op-getEdit"></a>
#### 편집 상태·임시 내용 조회

`GET /edits/{edit_id}` · `getEdit`

- 권한·추적: 작성자 · UC-04-04
- 입력 → 정상 응답: `-` → 200 [`EditSession`](#schema-EditSession)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 편집 상태·미확정 변경 및 작성자 선택을 갱신한다.

- 임시 내용과 신호/작성자 선택 상태 조회.

<a id="op-saveDraft"></a>
#### 편집 임시 저장

`PUT /edits/{edit_id}/draft` · `saveDraft`

- 권한·추적: 작성자 · UC-04-04
- 입력 → 정상 응답: [`DraftInput`](#schema-DraftInput) → 200 [`EditSession`](#schema-EditSession)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `DRAFT_VERSION_CONFLICT`<br>- `EDIT_CHOICE_REQUIRED`<br>- `EDIT_WAITING_SLOT`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SENSITIVE_DATA_BLOCKED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SENSITIVE_CHECK_UNAVAILABLE` |

- 화면: 임시 저장 충돌 비교 또는 승인 선행 선택으로 이동한다.

- 5초 임시 저장, expected_draft_version 검사.
- 미확정 변경 유지.
- VUL-01: 저장 전에 제목·본문(흐름형은 작성 글·후속 업무)을 검사한다. 고위험 보호 값이 있으면 저장하지 않고 422 `SENSITIVE_DATA_BLOCKED`(임시 저장 버전 유지), 전화번호·이메일·상세 주소는 마스킹해 저장한다. 검사 모듈 장애는 503 `SENSITIVE_CHECK_UNAVAILABLE`. 둘 다 자동 재시도하지 않는다.

<a id="op-heartbeatEdit"></a>
#### 편집 중 신호 갱신

`POST /edits/{edit_id}/heartbeat` · `heartbeatEdit`

- 권한·추적: 작성자 · UC-04-04/11
- 입력 → 정상 응답: [`EditHeartbeat`](#schema-EditHeartbeat) → 200 [`EditSession`](#schema-EditSession)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `EDIT_CHOICE_REQUIRED`<br>- `EDIT_WAITING_SLOT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 편집 신호와 최신 상태를 갱신하고 종료된 편집을 되살리지 않는다.

- 10초 갱신, 30초 만료. dirty 자동 폐기 없음.

<a id="op-commitEdit"></a>
#### 편집 내용 정식 확정

`POST /edits/{edit_id}/commit` · `commitEdit`

- 권한·추적: 작성자 · UC-04-04
- 입력 → 정상 응답: [`DraftCommit`](#schema-DraftCommit) → 201 [`Revision`](#schema-Revision)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `DRAFT_VERSION_CONFLICT`<br>- `EDIT_CHOICE_REQUIRED`<br>- `EDIT_WAITING_SLOT`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `NO_CHANGES`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `SENSITIVE_DATA_BLOCKED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SENSITIVE_CHECK_UNAVAILABLE` |

- 화면: 최신 임시 변경과 예상 버전을 확인해 확정한다.

- 실제 내용/구성 변경 시 새 Revision.
- 변경 없으면 409 NO_CHANGES.
- 단순 표시 변경은 settings에서.
- VUL-01: 새 버전 저장 전에 제목·본문을 검사한다. 고위험 보호 값은 422 `SENSITIVE_DATA_BLOCKED`, 그 외 등급은 마스킹, 검사 모듈 장애는 503 `SENSITIVE_CHECK_UNAVAILABLE`.

<a id="op-chooseAfterApproval"></a>
#### 승인 선행 후 작성자 선택

`POST /edits/{edit_id}/choice` · `chooseAfterApproval`

- 권한·추적: 작성자 · UC-04-04, UC-01-05/06
- 입력 → 정상 응답: [`EditChoice`](#schema-EditChoice) → 200 [`EditSession`](#schema-EditSession)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 계속·중단 선택과 슬롯 대기 결과를 조회한다.

- 계속: 슬롯 확보/대기.
- 중단: 해당 수정만 종료.
- 기존 발송 유지.

<a id="op-cancelEdit"></a>
#### 임시 편집 취소

`POST /edits/{edit_id}/cancel` · `cancelEdit`

- 권한·추적: 작성자 · UC-04-04
- 입력 → 정상 응답: [`DraftCommit`](#schema-DraftCommit) → 200 [`EditSession`](#schema-EditSession)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 취소 대상 수정만 종료하고 기존 승인본을 유지한다.

- 해당 임시 편집 명시 취소.
- 승인/발송 이력 불변.

<a id="op-listChecks"></a>
#### AI 검수 결과 조회

`GET /report-revisions/{revision_id}/checks` · `listChecks`

- 권한·추적: 권한 있는 작성자/검토자 · UC-04-01/02/03
- 입력 → 정상 응답: `-` → 200 [`CheckList`](#schema-CheckList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `REVISION_CONFLICT`<br>- `DRAFT_VERSION_CONFLICT`<br>- `INVALID_STATE`<br>- `EDIT_CHOICE_REQUIRED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최초 검수와 재검수 상태·오류를 조회한다.
- 저장된 처리 오류 예: `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`, `PROVIDER_RATE_LIMIT`, `INTEGRATION_UNAVAILABLE`. HTTP 오류와 구분한다.

- query: `cursor?:str limit?:int`
- 최초 검수와 재검수 결과.

<a id="op-requestRecheck"></a>
#### 필요 항목 AI 재검수

`POST /reports/{report_id}/rechecks` · `requestRecheck`

- 권한·추적: 작성자 · UC-04-02
- 입력 → 정상 응답: [`CheckInput`](#schema-CheckInput) → 202 [`JobRef`](#schema-JobRef)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `EDIT_CHOICE_REQUIRED`<br>- `EDIT_WAITING_SLOT`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실패 검수 또는 필요한 항목만 확인한다. 생성 반복 금지.
- 저장된 처리 오류 예: `AI_INPUT_LIMIT`, `AI_COST_LIMIT`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `AI_POLICY_BLOCKED`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `JOB_TIMEOUT`, `PROVIDER_RATE_LIMIT`, `INTEGRATION_UNAVAILABLE`. HTTP 오류와 구분한다.

- 필요 항목 재검수만.
- 생성 성공 결과 재생성 금지.

<a id="op-prepareOutputs"></a>
#### 승인용 출력물 준비

`POST /report-revisions/{revision_id}/outputs` · `prepareOutputs`

- 권한·추적: 작성자 · UC-04-08/09/15
- 입력 → 정상 응답: [`OutputRequest`](#schema-OutputRequest) → 202 [`JobRef`](#schema-JobRef)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `ATTACHMENT_UNAVAILABLE`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 버전과 공개 대상·실제 첨부를 확인한다.
- 저장된 처리 오류 예: `ATTACHMENT_UNAVAILABLE`, `JOB_TIMEOUT`, `INTERNAL_ERROR`. HTTP 오류와 구분한다.

- 고정 구성에 맞는 PDF/첨부 준비.
- 작성자 표시·대상 범위 검사.

<a id="op-listOutputs"></a>
#### 대상별 출력물 조회

`GET /report-revisions/{revision_id}/outputs` · `listOutputs`

- 권한·추적: 작성자/배정 검토자 · UC-04-09/15
- 입력 → 정상 응답: `-` → 200 [`OutputList`](#schema-OutputList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 버전에 유효한 출력만 조회한다.

- query: `cursor?:str limit?:int`
- 권한 범위 내 미리보기 참조.

<a id="op-setReviewer"></a>
#### 독립 보고서 검토자 배정

`PUT /reports/{report_id}/reviewer` · `setReviewer`

- 권한·추적: 작성자 · UC-04-07
- 입력 → 정상 응답: [`ReviewerInput`](#schema-ReviewerInput) → 200 [`ReviewerAssignment`](#schema-ReviewerAssignment)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `APPROVAL_ALREADY_DECIDED`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 독립 가입 검토자와 배정 상태를 확인한다.

- 독립 검토자 배정·재배정 및 이전 권한 회수.
- 배정 자체가 검토 요청 생성은 아니다.

<a id="op-requestReview"></a>
#### 고정 출력물 검토 요청

`POST /reports/{report_id}/review-requests` · `requestReview`

- 권한·추적: 작성자 · UC-04-10
- 입력 → 정상 응답: [`ReviewCreate`](#schema-ReviewCreate) → 201 [`ReviewSummary`](#schema-ReviewSummary)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `APPROVAL_OUTPUT_MISMATCH`<br>- `ATTACHMENT_UNAVAILABLE`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT`<br>- `UNCOMMITTED_CHANGES` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `INVALID_CONTENT`<br>- `REQUIRED_FIELDS_UNCONFIRMED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 버전·실제 고정 출력·확정 필수값을 확인한다.

- 최신 버전의 실제 PDF·첨부·출력 ID·구성 해시 고정.

<a id="op-listReviewRequests"></a>
#### 검토 요청 목록 조회

`GET /review-requests` · `listReviewRequests`

- 권한·추적: 배정 검토자/작성자 · UC-04-11
- 입력 → 정상 응답: `-` → 200 [`ReviewList`](#schema-ReviewList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 배정 범위·상태 필터로 검토 목록을 갱신한다.

- query: `scope?:enum(assigned/owned) status?:str cursor?:str limit?:int`
- 필터 assigned/owned, pending 기본.

<a id="op-getReview"></a>
#### 검토 상세·판정 이력 조회

`GET /review-requests/{review_id}` · `getReview`

- 권한·추적: 배정 검토자/작성자 · UC-04-11
- 입력 → 정상 응답: `-` → 200 [`ReviewDetail`](#schema-ReviewDetail)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SENSITIVE_CHECK_UNAVAILABLE` |

- 화면: 현재 검토 결정, 고정 출력 상태, 정식 버전의 안전 경고와 `sensitive_warning_acknowledgement`를 다시 조회한다. 안전 경고는 AI 검수 성공 여부와 무관하게 현재 정식 버전을 기준으로 제공된다. 검사 모듈이 결과를 만들지 못하면 503으로 차단한다.

- 고정 출력과 결정 사유·항목·판정자·시각 조회.
- 권한·최신 승인 차단 이유.
- 안전 경고에는 종류·건수·규칙 버전만 포함하며 원문 값, 발췌, 메시지, source reference와 민감 문맥을 반환하지 않는다.

<a id="op-acknowledgeSensitiveWarnings"></a>
#### 민감 경고 확인

`POST /review-requests/{review_id}/sensitive-warning-acknowledgements` · `acknowledgeSensitiveWarnings`

- 권한·추적: 현재 배정된 독립 검토자 · UC-04-11/13/16~19
- 입력 → 정상 응답: [`SensitiveWarningAcknowledgementInput`](#schema-SensitiveWarningAcknowledgementInput) → 201 [`SensitiveWarningAcknowledgement`](#schema-SensitiveWarningAcknowledgement)
- `Idempotency-Key`와 CSRF 검증을 적용한다.

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 422 | - `SENSITIVE_DATA_BLOCKED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SENSITIVE_CHECK_UNAVAILABLE` |

- 확인은 보고서 전체 Revision 하나에 적용한다. 요청한 Revision과 서버 계산 `warning_set_digest`가 현재 값과 다르면 409 `REVISION_CONFLICT`다. Digest는 경고 종류·건수와 규칙 버전을 포함하며 기록은 현재 검토 요청·Revision·배정 검토자에 묶는다.
- 검토자는 승인 전 또는 승인 후 첫 전달 전까지 확인할 수 있다. 확인은 승인과 별개이며 승인·외부 호출·Job 등록·재시도를 수행하지 않는다. 전송 권한, 기밀 정책, 현재 접근 권한을 확장하지 않는다.
- 배정 변경, 검토 권한 회수, Revision·경고 집합·규칙 버전 변경은 기존 확인을 무효화한다. `can_acknowledge=true`는 상태가 `required`이고 호출자가 현재 배정 검토자이며 열람 권한·미전달 상태가 유효하고 BLOCK이 없을 때만 반환한다. `not_required`·`acknowledged`에서는 `false`다. 변경 API는 실행 시 모든 조건을 재검사한다.
- 동일 `Idempotency-Key`와 동일 요청은 기존 확인 결과를 반환하고, 같은 키의 다른 본문은 409 `IDEMPOTENCY_CONFLICT`다. 확인 API가 저장한 결과는 기존 접근 권한 재검사를 거친다.
- 미확인 WARN은 전달 결과의 기존 `Message`/`StorageTask`에 `blocked`와 `error_code=SENSITIVE_WARNING_ACK_REQUIRED`로 저장된다. 오류 카탈로그의 409 의미 코드이며 `GET /approvals/{approval_id}/delivery` 자체는 기존처럼 200으로 상태를 반환한다.
- BLOCK은 422 `SENSITIVE_DATA_BLOCKED`, 검사 모듈 장애는 fail-closed 503 `SENSITIVE_CHECK_UNAVAILABLE`이다. WARN 확인은 기존 BLOCK·MASK·등급별 이메일/Drive 제한을 완화하지 않는다.

<a id="op-approveReport"></a>
#### 보고서 승인

`POST /review-requests/{review_id}/approve` · `approveReport`

- 권한·추적: 독립 검토자 · UC-04-13/14
- 입력 → 정상 응답: [`ReviewApprove`](#schema-ReviewApprove) → 201 [`Approval`](#schema-Approval)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `SELF_APPROVAL` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `APPROVAL_ALREADY_DECIDED`<br>- `APPROVAL_OUTPUT_MISMATCH`<br>- `ATTACHMENT_UNAVAILABLE`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT`<br>- `UNCOMMITTED_CHANGES` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `INVALID_CONTENT`<br>- `REQUIRED_FIELDS_UNCONFIRMED`<br>- `SENSITIVE_DATA_BLOCKED`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SENSITIVE_CHECK_UNAVAILABLE` |

- 화면: 미확정 변경은 작성자의 확정/취소 대기, 버전·출력 불일치는 최신 조회로 해결한다.
- 저장된 처리 오류 예: `RESULT_UNKNOWN`, `SENSITIVE_WARNING_ACK_REQUIRED`, `PROVIDER_RATE_LIMIT`, `INTEGRATION_UNAVAILABLE`, `ATTACHMENT_UNAVAILABLE`, `JOB_TIMEOUT`. HTTP 오류와 구분한다. WARN 확인 누락은 외부 호출 전 같은 작업을 `blocked`로 보류한다.

- 최신·dirty·권한·필수 확정 데이터·고정 출력 검증.
- 승인/Job/슬롯 동일 트랜잭션.
- VUL-01: 승인 전에 승인 대상 버전의 제목·본문을 검사한다. 검사 기능 전에 저장된 버전에 고위험 보호 값이 남아 있으면 422 `SENSITIVE_DATA_BLOCKED`, 검사 모듈 장애는 503 `SENSITIVE_CHECK_UNAVAILABLE`.

<a id="op-rejectReport"></a>
#### 보고서 반려

`POST /review-requests/{review_id}/reject` · `rejectReport`

- 권한·추적: 독립 검토자 · UC-04-12
- 입력 → 정상 응답: [`ReviewReject`](#schema-ReviewReject) → 200 [`ReviewSummary`](#schema-ReviewSummary)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `SELF_APPROVAL` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `APPROVAL_ALREADY_DECIDED`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `REVISION_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실제 반려 항목·사유와 최신 검토 상태를 확인한다.

- 예상 정식 버전·반려 사유·실제 항목 ID 필수.
- 결정 이력 저장.

### 3.5 전달·증빙·알림

| 기능 | 메서드·경로 |
|---|---|
| [승인 이력 조회](#op-listApprovals) | `GET /reports/{report_id}/approvals` |
| [승인본 전달·저장 결과 조회](#op-getDelivery) | `GET /approvals/{approval_id}/delivery` |
| [불명확한 외부 결과 대조](#op-reconcileUnknown) | `POST /jobs/{job_id}/reconcile` |
| [수신 보고서 목록 조회](#op-listReceivedReports) | `GET /received-reports` |
| [수신 보고서 열람](#op-getReceivedReport) | `GET /received-reports/{recipient_id}` |
| [서비스 열람 기록](#op-recordReceiptView) | `POST /received-reports/{recipient_id}/view` |
| [전달 건 수신 확인](#op-confirmReceipt) | `POST /received-reports/{recipient_id}/confirm` |
| [배정 증빙 목록 조회](#op-listEvidence) | `GET /evidence-tasks` |
| [증빙 조건·상태 조회](#op-getEvidence) | `GET /evidence-tasks/{task_id}` |
| [증빙 제출 기록 조회](#op-listEvidenceSubmissions) | `GET /evidence-tasks/{task_id}/submissions` |
| [링크·설명·값 증빙 제출](#op-submitEvidence) | `POST /evidence-tasks/{task_id}/submissions` |
| [독립 증빙 판정](#op-judgeEvidence) | `POST /evidence-tasks/{task_id}/decisions` |
| [사용자 요청 목록 조회](#op-listRequests) | `GET /requests` |
| [요청 상세·완료 조건 조회](#op-getRequest) | `GET /requests/{request_id}` |
| [본인 확인 기록 조회](#op-listConfirmations) | `GET /confirmations` |
| [확인 기록 정정 요청](#op-requestCorrection) | `POST /confirmations/{confirmation_id}/correction-requests` |
| [일반 알림 명시 확인](#op-acknowledgeRequest) | `POST /requests/{request_id}/acknowledge` |
| [본인 업무별 알림 간격 조회](#op-getWorkflowNotificationPreference) | `GET /workflows/{workflow_id}/notification-preferences` |
| [본인 업무별 알림 간격 변경](#op-updateWorkflowNotificationPreference) | `PATCH /workflows/{workflow_id}/notification-preferences` |

<a id="op-listApprovals"></a>
#### 승인 이력 조회

`GET /reports/{report_id}/approvals` · `listApprovals`

- 권한·추적: 작성자/허용 검토자 · UC-04-13/18
- 입력 → 정상 응답: `-` → 200 [`ApprovalList`](#schema-ApprovalList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 접근 가능한 승인 이력을 조회한다.

- query: `cursor?:str limit?:int`
- 승인 이력.
- 새 버전과 독립.

<a id="op-getDelivery"></a>
#### 승인본 전달·저장 결과 조회

`GET /approvals/{approval_id}/delivery` · `getDelivery`

- 권한·추적: 작성자/허용 검토자 · UC-04-16~19
- 입력 → 정상 응답: `-` → 200 [`DeliverySummary`](#schema-DeliverySummary)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 접수 성공·실패·불명확과 저장 상태를 독립 표시한다.
- 저장된 처리 오류 예: `RESULT_UNKNOWN`, `SENSITIVE_WARNING_ACK_REQUIRED`, `PROVIDER_RATE_LIMIT`, `INTEGRATION_UNAVAILABLE`, `JOB_TIMEOUT`, `ATTACHMENT_UNAVAILABLE`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`. HTTP 오류와 구분한다. WARN 확인 누락 코드는 저장 작업의 409 의미 오류이며, 이 조회 API는 계속 200으로 상태를 반환한다. 확인이 끝나면 일반 Dispatcher가 같은 작업을 재검사하고 재개한다.

- 메시지별 접수·실패·불명확과 핵심 대상 접수 기반 증빙 활성화 분리.

<a id="op-reconcileUnknown"></a>
#### 불명확한 외부 결과 대조

`POST /jobs/{job_id}/reconcile` · `reconcileUnknown`

- 권한·추적: 해당 작업 해결 권한 · UC-04-19, UC-05-07
- 입력 → 정상 응답: [`UnknownResolution`](#schema-UnknownResolution) → 202 [`Job`](#schema-Job)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE`<br>- `JOB_NOT_RETRYABLE`<br>- `RESULT_UNKNOWN` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 대조 근거와 최신 결과만 표시하며 근거 없이 재발송하지 않는다.
- 저장된 처리 오류 예: `RESULT_UNKNOWN`, `INTEGRATION_UNAVAILABLE`, `PROVIDER_RATE_LIMIT`, `JOB_TIMEOUT`. HTTP 오류와 구분한다.

- 외부 결과 불명확 확인.
- 증거 없이 접수/미접수 확정 금지; 자동 재발송 없음.

<a id="op-listReceivedReports"></a>
#### 수신 보고서 목록 조회

`GET /received-reports` · `listReceivedReports`

- 권한·추적: 가입 당시 전달 대상 · UC-04-20
- 입력 → 정상 응답: `-` → 200 [`ReceivedList`](#schema-ReceivedList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 가입 당시 접수된 전달본만 갱신한다.

- query: `cursor?:str limit?:int`
- 본인에게 가입 당시 접수된 승인본만.

<a id="op-getReceivedReport"></a>
#### 수신 보고서 열람

`GET /received-reports/{recipient_id}` · `getReceivedReport`

- 권한·추적: 해당 수신자 · UC-04-20
- 입력 → 정상 응답: `-` → 200 [`ReceivedReport`](#schema-ReceivedReport)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효 승인 보고서와 허용 첨부를 별도 확인한다.

- 승인 보고서와 허용 첨부 분리, 삭제 원본 우회 금지.
- 조회만으로 확인 아님.

<a id="op-recordReceiptView"></a>
#### 서비스 열람 기록

`POST /received-reports/{recipient_id}/view` · `recordReceiptView`

- 권한·추적: 해당 수신자 · UC-04-20
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Receipt`](#schema-Receipt)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 서비스 열람 기록과 명시 확인을 구분한다.

- 실제 서비스 열람 기록, 명시 수신 확인과 별개.

<a id="op-confirmReceipt"></a>
#### 전달 건 수신 확인

`POST /received-reports/{recipient_id}/confirm` · `confirmReceipt`

- 권한·추적: 해당 수신자 · UC-04-21
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Receipt`](#schema-Receipt)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 본인에게 전달된 접수 건과 명시 확인 상태를 조회한다.

- 본인 전달 건 명시 확인 및 요청 종료.

<a id="op-listEvidence"></a>
#### 배정 증빙 목록 조회

`GET /evidence-tasks` · `listEvidence`

- 권한·추적: 담당자/독립 판정자 · UC-05-01/04
- 입력 → 정상 응답: `-` → 200 [`EvidenceList`](#schema-EvidenceList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 본인 담당 증빙·판정 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 본인에게 배정된 증빙/판정 대상.

<a id="op-getEvidence"></a>
#### 증빙 조건·상태 조회

`GET /evidence-tasks/{task_id}` · `getEvidence`

- 권한·추적: 허용 역할 · UC-05-01/04
- 입력 → 정상 응답: `-` → 200 [`EvidenceTask`](#schema-EvidenceTask)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 승인 버전의 증빙 상태와 조건을 조회한다.

- 승인 버전·조건·기한·판정 상태.

<a id="op-listEvidenceSubmissions"></a>
#### 증빙 제출 기록 조회

`GET /evidence-tasks/{task_id}/submissions` · `listEvidenceSubmissions`

- 권한·추적: 허용 역할 · UC-05-02/04
- 입력 → 정상 응답: `-` → 200 [`EvidenceSubmissionList`](#schema-EvidenceSubmissionList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 권한 있는 제출 기록을 갱신한다.

- query: `cursor?:str limit?:int`
- 권한 유효 제출자료만.

<a id="op-submitEvidence"></a>
#### 링크·설명·값 증빙 제출

`POST /evidence-tasks/{task_id}/submissions` · `submitEvidence`

- 권한·추적: 배정 담당자 · UC-05-02/03
- 입력 → 정상 응답: [`EvidenceSubmit`](#schema-EvidenceSubmit) → 201 [`EvidenceSubmission`](#schema-EvidenceSubmission)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 해당 증빙의 지정 값·링크·설명을 검증하고 상태를 표시한다.
- 저장된 처리 오류 예: `JOB_TIMEOUT`, `INTERNAL_ERROR`. HTTP 오류와 구분한다.

- 배정 담당자 링크·설명·정의된 값 제출.
- 파일 업로드/다운로드 없음.
- 규칙 검증.

<a id="op-judgeEvidence"></a>
#### 독립 증빙 판정

`POST /evidence-tasks/{task_id}/decisions` · `judgeEvidence`

- 권한·추적: 독립 증빙 판정자 · UC-05-04
- 입력 → 정상 응답: [`EvidenceJudge`](#schema-EvidenceJudge) → 201 [`EvidenceDecision`](#schema-EvidenceDecision)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `SELF_EVIDENCE_JUDGMENT` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 독립 판정자와 판정 근거 및 현재 상태를 확인한다.

- 독립 가입 판정자만 판정.
- 제출 또는 시스템 기록 근거, 자기 판정 금지.

<a id="op-listRequests"></a>
#### 사용자 요청 목록 조회

`GET /requests` · `listRequests`

- 권한·추적: 본인 · UC-05-05/08
- 입력 → 정상 응답: `-` → 200 [`RequestList`](#schema-RequestList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 본인 요청과 완료 상태를 갱신한다.

- query: `status?:str cursor?:str limit?:int`
- 미완료 요청과 현재 상태.

<a id="op-getRequest"></a>
#### 요청 상세·완료 조건 조회

`GET /requests/{request_id}` · `getRequest`

- 권한·추적: 본인 · UC-05-05
- 입력 → 정상 응답: `-` → 200 [`Request`](#schema-Request)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 해당 요청의 실제 완료 조건과 이동 경로를 표시한다.

- 완료 조건과 이동할 액션 표시.
- 일반적인 임의 완료 API 없음.

<a id="op-listConfirmations"></a>
#### 본인 확인 기록 조회

`GET /confirmations` · `listConfirmations`

- 권한·추적: 본인 · UC-05-09
- 입력 → 정상 응답: `-` → 200 [`ConfirmationList`](#schema-ConfirmationList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 본인의 확인·제외 기록을 다시 조회한다.

- query: `cursor?:str limit?:int`
- 자신의 확인/예외 기록.

<a id="op-requestCorrection"></a>
#### 확인 기록 정정 요청

`POST /confirmations/{confirmation_id}/correction-requests` · `requestCorrection`

- 권한·추적: 본인 · UC-05-09
- 입력 → 정상 응답: [`CorrectionInput`](#schema-CorrectionInput) → 202 [`CorrectionRequest`](#schema-CorrectionRequest)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 정정 대상 기록과 제출 상태를 확인한다.

- 정정 요청 등록.
- 자동 평가 변경 없음.

<a id="op-acknowledgeRequest"></a>
#### 일반 알림 명시 확인

`POST /requests/{request_id}/acknowledge` · `acknowledgeRequest`

- 권한·추적: 본인 대상 사용자 · UC-05-05/06/09
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Confirmation`](#schema-Confirmation)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 해당 요청의 명시 확인을 기록하고 완료 조건은 별도 유지한다.

- 진행 중인 요청을 처음 확인하면 확인 시각을 기록하고 요청은 진행 중으로 유지한다. 이미 확인한 요청은 기존 확인 결과를 반환하며 확인 시각을 변경하지 않는다.
- 확인하지 않은 채 종료된 요청에 처음 확인하면 409 `INVALID_STATE`를 반환하고 확인 기록을 변경하지 않는다. 확인과 종료가 동시에 처리되면 먼저 확정된 결과를 따른다.
- 이미 성공한 동일 요청의 재전송은 기존 결과를 반환한다. 삭제됐거나 접근 권한이 없는 요청은 기존 접근 차단 정책을 따른다.
- 일반 명시 확인만 기록하며 실제 요청 완료와 별도 수신 확인은 변경하지 않는다.

<a id="op-getWorkflowNotificationPreference"></a>
#### 본인 업무별 알림 간격 조회

`GET /workflows/{workflow_id}/notification-preferences` · `getWorkflowNotificationPreference`

- 권한·추적: 업무 접근 권한 있는 본인 · UC-00-08, UC-05-07
- 입력 → 정상 응답: `-` → 200 [`WorkflowNotificationPreference`](#schema-WorkflowNotificationPreference)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 본인 업무별 간격과 기본값을 확인한다.

- 본인 업무별 알림 간격 및 개인 기본값 조회.

<a id="op-updateWorkflowNotificationPreference"></a>
#### 본인 업무별 알림 간격 변경

`PATCH /workflows/{workflow_id}/notification-preferences` · `updateWorkflowNotificationPreference`

- 권한·추적: 업무 접근 권한 있는 본인 · UC-00-08, UC-05-07
- 입력 → 정상 응답: [`WorkflowNotificationPreferencePatch`](#schema-WorkflowNotificationPreferencePatch) → 200 [`WorkflowNotificationPreference`](#schema-WorkflowNotificationPreference)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 본인 간격 범위 및 기본값 복귀를 확인한다.

- 본인의 업무별 간격만 변경. null이면 개인 기본값으로 복귀.

### 3.6 팀 관리자

| 기능 | 메서드·경로 |
|---|---|
| [팀 관리자의 가입자 조회와 팀원 등록](#op-adminAddTeamMember) | `POST /admin/organizations/{org_id}/members/lookup`, `PUT /admin/organizations/{org_id}/members/{user_id}` |
| [팀 관리 대상 구성원 조회](#op-adminListTeamMembers) | `GET /admin/organizations/{org_id}/members` |
| [팀 구성원 부재 기간 조회](#op-adminListTeamAbsences) | `GET /admin/organizations/{org_id}/users/{user_id}/absences` |
| [팀 확인 현황 조회](#op-adminConfirmations) | `GET /admin/organizations/{org_id}/confirmations` |
| [사용자 전체 알림 제외 설정](#op-adminExclude) | `POST /admin/organizations/{org_id}/alert-exclusions` |
| [조직 사용자 부재 정정](#op-adminCorrectAbsence) | `PATCH /admin/organizations/{org_id}/users/{user_id}/absences/{absence_id}` |
| [관리자 확인 기록 정정](#op-adminCorrectConfirmation) | `POST /admin/organizations/{org_id}/confirmations/{confirmation_id}/decisions` |
| [팀 단어집 목록 조회](#op-listDictionaries) | `GET /admin/organizations/{org_id}/dictionaries` |
| [팀 단어집 등록](#op-createDictionary) | `POST /admin/organizations/{org_id}/dictionaries` |
| [팀 단어집 변경](#op-updateDictionary) | `PUT /admin/organizations/{org_id}/dictionaries/{dictionary_id}` |

<a id="op-adminAddTeamMember"></a>
#### 팀 관리자의 가입자 조회와 팀원 등록

`POST /admin/organizations/{org_id}/members/lookup`은 해당 팀의 활성 관리자가 `{email}`을 본문으로 전달해 활성 가입자와 현재 팀 소속을 정확히 조회한다. 이메일 대소문자는 구분하지 않는다. 미가입은 `user_id=null`, 동일 이메일 활성 계정 중복은 UUID 없이 422를 반환한다. 요청 본문·이메일은 로그에 남기지 않는다. 성공 응답은 `{user_id, membership_state, team_revision}`을 반환한다. adminLookupMember, lookupCompanyMember, lookupReviewer, searchReviewers 네 API는 인증 계정 UUID별로 최근 60초 10회, 최근 24시간 100회를 합산 적용한다. 한도 초과 시 대상 검색 전에 429 REQUEST_RATE_LIMIT과 Retry-After를 반환한다. Redis 제한 저장소 장애 시 503 LOOKUP_ADMISSION_UNAVAILABLE을 반환한다.

`PUT /admin/organizations/{org_id}/members/{user_id}`는 `{expected_revision, expected_state}`와 기존 멱등 키를 받아 `absent` 또는 `inactive`인 활성 가입자를 `member`로 등록한다. 이미 `member`인 경우 같은 상태의 no-op이며 `admin`인 경우 관리자 소속을 변경하지 않고 거절한다. 성공 응답은 `{user_id, membership_state, team_revision}`이다. 두 요청은 회원 세션·Origin·CSRF와 해당 팀의 활성 관리자 권한을 검사한다. 변경 확정 전 팀·소속·계정 권한과 기대 revision·상태를 재검사하며 동시 변경은 409로 반환한다. 타 팀·권한 회수·대상 없음은 기존 팀 관리 경계의 404를 따른다. 이 기능은 팀 관리자 지정·강등·제거를 제공하지 않는다. 서비스 관리자는 기존 운영 API를 사용한다. 등록 확정 시 동일 이메일의 활성 계정이 중복되면 422 `VALIDATION_ERROR`를 반환하며 계정 UUID를 노출하지 않는다.

두 API의 공통 오류는 401 `AUTH_REQUIRED`·`SESSION_EXPIRED`, 403 `CSRF_INVALID`, 404 `RESOURCE_NOT_FOUND`, 413 `FILE_SIZE_LIMIT`, 422 `VALIDATION_ERROR`, 500 `INTERNAL_ERROR`다. 팀원 등록은 409 `INVALID_STATE`·`IDEMPOTENCY_CONFLICT`도 반환한다.

<a id="op-adminListTeamMembers"></a>
#### 팀 관리 대상 구성원 조회

`GET /admin/organizations/{org_id}/members` · `adminListTeamMembers`

- 권한·추적: 해당 팀의 활성 팀 관리자 · UC-05-11
- 정상 응답: 200 `AdminTeamMemberList`, 항목은 `user_id`, `display_name`, `all_alerts_excluded`를 포함한다. 관리 대상 활성 구성원 항목에는 선택 필드 `email`도 제공할 수 있다.
- query: `cursor?:str limit?:int`. 탈퇴 중이거나 팀에서 제외된 사용자는 반환하지 않는다.
- 유효하지 않은 팀 관리 권한은 404 `RESOURCE_NOT_FOUND`, 비인증은 401, 잘못된 입력은 400/422로 처리한다.

<a id="op-adminListTeamAbsences"></a>
#### 팀 구성원 부재 기간 조회

`GET /admin/organizations/{org_id}/users/{user_id}/absences` · `adminListTeamAbsences`

- 권한·추적: 해당 팀의 활성 팀 관리자 · UC-05-11
- 정상 응답: 200 [`AbsenceList`](#schema-AbsenceList). 현재 팀에 속한 활성 사용자의 부재 기간만 반환한다.
- query: `cursor?:str limit?:int`. 부재 사유나 의료 정보는 수집·반환하지 않는다.
- 권한이나 대상 소속이 유효하지 않으면 404 `RESOURCE_NOT_FOUND`, 비인증은 401, 잘못된 입력은 400/422로 처리한다.

<a id="op-adminConfirmations"></a>
#### 팀 확인 현황 조회

`GET /admin/organizations/{org_id}/confirmations` · `adminConfirmations`

- 권한·추적: 팀 관리자 · UC-05-10/12
- 입력 → 정상 응답: `-` → 200 [`ConfirmationList`](#schema-ConfirmationList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 배정 팀의 확인 기록만 다시 조회한다.

- query: `classification?:str cursor?:str limit?:int`
- 배정 팀 범위 조회·필터, 요청+사용자 집계.

<a id="op-adminExclude"></a>
#### 사용자 전체 알림 제외 설정

`POST /admin/organizations/{org_id}/alert-exclusions` · `adminExclude`

- 권한·추적: 팀 관리자 · UC-05-11
- 입력 → 정상 응답: [`AdminExclude`](#schema-AdminExclude) → 200 [`Empty`](#schema-Empty)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 배정 팀·대상 사용자 및 현재 제외 상태를 확인한다.

- 모든 채널 알림/평가 제외.
- Gmail/업무/기한 독립.

<a id="op-adminCorrectAbsence"></a>
#### 조직 사용자 부재 정정

`PATCH /admin/organizations/{org_id}/users/{user_id}/absences/{absence_id}` · `adminCorrectAbsence`

- 권한·추적: 팀 관리자 · UC-05-11
- 입력 → 정상 응답: [`AbsenceInput`](#schema-AbsenceInput) → 200 [`Absence`](#schema-Absence)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 정정 대상 구간·배정 팀을 확인한다.

- 팀 범위 부재 정정 및 재집계.

<a id="op-adminCorrectConfirmation"></a>
#### 관리자 확인 기록 정정

`POST /admin/organizations/{org_id}/confirmations/{confirmation_id}/decisions` · `adminCorrectConfirmation`

- 권한·추적: 팀 관리자 · UC-05-12
- 입력 → 정상 응답: [`CorrectionDecision`](#schema-CorrectionDecision) → 200 [`Confirmation`](#schema-Confirmation)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 실제 기록의 정정 사유와 현재 상태를 확인한다.

- 근거와 정정 이력, 자동 점수/감점 없음.

<a id="op-listDictionaries"></a>
#### 팀 단어집 목록 조회

`GET /admin/organizations/{org_id}/dictionaries` · `listDictionaries`

- 권한·추적: 팀 관리자 · UC-05-13
- 입력 → 정상 응답: `-` → 200 [`DictionaryList`](#schema-DictionaryList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 팀별 단어집 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 팀 범위 단어집.

<a id="op-createDictionary"></a>
#### 팀 단어집 등록

`POST /admin/organizations/{org_id}/dictionaries` · `createDictionary`

- 권한·추적: 팀 관리자 · UC-05-13
- 입력 → 정상 응답: [`DictionaryInput`](#schema-DictionaryInput) → 201 [`Dictionary`](#schema-Dictionary)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 버전 및 유효한 용어 정의를 검사한다.

- 단어집 버전 등록.

<a id="op-updateDictionary"></a>
#### 팀 단어집 변경

`PUT /admin/organizations/{org_id}/dictionaries/{dictionary_id}` · `updateDictionary`

- 권한·추적: 팀 관리자 · UC-05-13
- 입력 → 정상 응답: [`DictionaryInput`](#schema-DictionaryInput) → 200 [`Dictionary`](#schema-Dictionary)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `DICTIONARY_VERSION_CONFLICT`<br>- `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 단어집 버전을 조회하고 변경을 비교한다.

- 예상 버전 검사, 변경·비활성·배포는 새 버전, 과거 전사 불변.

<a id="op-listCompanyMembers"></a>
#### 회사 구성원 목록 조회

`GET /admin/companies/{company_id}/members` · `listCompanyMembers`

- 활성 회사 관리자는 해당 회사의 구성원만 조회할 수 있다.
- `limit`은 1~1000 사이의 정수이며 기본값은 20이다. 이 범위는 이 경로에만 적용한다. 공통 `QueryLimit`은 1~100, 기본값 20을 유지한다.
- 200 응답의 `data`는 `CompanyMemberList`다. `items`는 최대 1000개다. 다음 페이지는 `next_cursor`를 `cursor`로 전달해 조회한다. 값이 `null`이면 마지막 페이지다.
- 유효하지 않은 커서 또는 범위를 벗어난 `limit`에는 422 `VALIDATION_ERROR`를 반환한다.

### 3.7 백업·삭제

| 기능 | 메서드·경로 |
|---|---|
| [복구용 백업 준비](#op-prepareBackup) | `POST /report-revisions/{revision_id}/backups` |
| [복구용 백업 상세 조회](#op-getBackup) | `GET /backups/{backup_id}` |
| [외부 백업 재등록](#op-importBackup) | `POST /backups/imports` |
| [외부 백업 확인 작업 등록](#op-checkBackup) | `POST /backup-checks` |
| [외부 백업 확인 결과 조회](#op-listBackupChecks) | `GET /report-revisions/{revision_id}/backup-checks` |
| [예정 삭제 확인](#op-acknowledgeDeletion) | `POST /requests/{request_id}/acknowledge-deletion` |
| [삭제 영향 범위 조회](#op-previewDeletion) | `POST /deletions/preview` |
| [삭제 최종 확인](#op-confirmDeletion) | `POST /deletions/{deletion_id}/confirm` |
| [삭제 작업 상태 조회](#op-getDeletion) | `GET /deletions/{deletion_id}` |
| [팀 백업 다운로드](#op-exportTeamBackup) | `POST /deletions/{deletion_id}/teams/{org_id}/backup` |
| [복구용 백업 목록 조회](#op-listBackups) | `GET /report-revisions/{revision_id}/backups` |
| [버전별 PDF 단독 보존 선택](#op-choosePdfOnlyPreservation) | `POST /report-revisions/{revision_id}/backup-preservation` |

<a id="op-prepareBackup"></a>
#### 복구용 백업 준비

`POST /report-revisions/{revision_id}/backups` · `prepareBackup`

- 권한·추적: 작성자 · UC-06-01
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 202 [`JobRef`](#schema-JobRef)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효한 정식 버전과 준비 작업 상태를 확인한다.
- 저장된 처리 오류 예: `JOB_TIMEOUT`, `INTERNAL_ERROR`, `ATTACHMENT_UNAVAILABLE`. HTTP 오류와 구분한다.

- PDF·복구 JSON·서명 manifest 준비.
- 준비 작업은 시작 시 현재 권한·기밀 정책을 검사한다. 서비스 관리 비공개·암호화 S3의 임시 객체는 외부 저장이 아니며 사용자 직접 접근·다운로드·공유 URL을 제공하지 않는다. 최종 패키지와 `file_refs` 확정 직전에 원본·상속 원본·파생 자료의 최신 정책 버전과 접근 권한을 다시 확인한다. 불일치·회수 시 확정을 중단하고 임시 객체 삭제를 예약한다.
- 재검증과 DB 참조 확정은 정책 변경·권한 회수와 공통 잠금으로 직렬화한다. 잠금은 S3·KMS 호출 밖에서만 유지한다. 삭제 실패는 `pending_object_deletions` 예약을 유지해 재처리한다. 외부 Drive·다운로드·이메일·전달에는 기존 기밀 정책을 그대로 적용한다. 허용된 내부 S3 임시 저장을 이유로 백업을 거부하거나 실패 처리하지 않는다.

<a id="op-getBackup"></a>
#### 복구용 백업 상세 조회

`GET /backups/{backup_id}` · `getBackup`

- 권한·추적: 권한 있는 소유자 · UC-06-01
- 입력 → 정상 응답: `-` → 200 [`BackupPackage`](#schema-BackupPackage)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 필요 구성과 각 파일의 접근 가능 여부를 확인한다.

- 세 구성의 다운로드 참조.
- 각 파일은 /files로 권한 확인.

<a id="op-importBackup"></a>
#### 외부 백업 재등록

`POST /backups/imports` · `importBackup`

- 권한·추적: 작성자 · UC-06-02
- 입력 → 정상 응답: [`BackupImport`](#schema-BackupImport) → 200 [`BackupImportResult`](#schema-BackupImportResult)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `BACKUP_CONFLICT`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `STORAGE_QUOTA_EXCEEDED`<br>- `FILE_SIZE_LIMIT` |
| 422 | - `BACKUP_INVALID`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `INTEGRATION_UNAVAILABLE` |

- 화면: 서명·해시·권한·충돌을 확인하고 명시 선택을 받는다.

- 서명·해시·권한·UUID 검사, 충돌 선택.
- 승인/발송 권한 복구 없음.
- 외부 서명 검증은 DB 쓰기 트랜잭션 밖에서 수행하며, 확정 전 현재 세션·소유권·업로드 기한 및 검증한 예약 상태를 재확인한다. 검증 서비스 장애는 503으로 응답하며 업로드를 소비하지 않는다. 동일 요청키의 재호출은 현재 권한을 확인한 뒤 참조 결과만 재사용한다.

<a id="op-checkBackup"></a>
#### 외부 백업 확인 작업 등록

`POST /backup-checks` · `checkBackup`

- 권한·추적: 작성자 · UC-06-03
- 입력 → 정상 응답: [`BackupCheckInput`](#schema-BackupCheckInput) → 202 [`JobRef`](#schema-JobRef)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID`<br>- `OAUTH_SCOPE_REQUIRED` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 대상 외부 위치·권한과 검사 작업 상태를 확인한다.
- 저장된 처리 오류 예: `SOURCE_ACCESS_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `RESULT_UNKNOWN`, `JOB_TIMEOUT`, `INTEGRATION_UNAVAILABLE`. HTTP 오류와 구분한다.

- 외부 PDF/JSON/manifest·해시·무결성 확인 작업.

<a id="op-listBackupChecks"></a>
#### 외부 백업 확인 결과 조회

`GET /report-revisions/{revision_id}/backup-checks` · `listBackupChecks`

- 권한·추적: 작성자 · UC-06-03
- 입력 → 정상 응답: `-` → 200 [`BackupCheckList`](#schema-BackupCheckList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: PDF 보존과 복구 가능 상태를 분리해 조회한다.
- 저장된 처리 오류 예: `SOURCE_ACCESS_FAILED`, `PC_OFFLINE`, `PC_REAUTH_REQUIRED`, `RESULT_UNKNOWN`, `JOB_TIMEOUT`, `INTEGRATION_UNAVAILABLE`. HTTP 오류와 구분한다.

- query: `cursor?:str limit?:int`
- PDF 보존/복구용 구성·무결성·복원 가능 및 버전별 선택 구분.

<a id="op-acknowledgeDeletion"></a>
#### 예정 삭제 확인

`POST /requests/{request_id}/acknowledge-deletion` · `acknowledgeDeletion`

- 권한·추적: 본인 · UC-06-04
- 입력 → 정상 응답: [`Empty`](#schema-Empty) → 200 [`Request`](#schema-Request)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 해당 버전 예정 삭제 요청인지 확인한다. 즉시 삭제하지 않는다.

- 해당 종류·버전의 예정 삭제 확인 처리.
- 즉시 삭제 아님.
- 일반 확인과 별개.

<a id="op-previewDeletion"></a>
#### 삭제 영향 범위 조회

`POST /deletions/preview` · `previewDeletion`

- 권한·추적: 소유자 · UC-06-06~08
- 입력 → 정상 응답: [`DeletePreviewInput`](#schema-DeletePreviewInput) → 200 [`DeleteImpact`](#schema-DeleteImpact)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 현재 대상 및 실제 영향 범위를 확인한다.

- 삭제 영향·범위·최종 확인용 digest.
- 조회만으로 삭제하지 않음.

<a id="op-confirmDeletion"></a>
#### 삭제 최종 확인

`POST /deletions/{deletion_id}/confirm` · `confirmDeletion`

- 권한·추적: 소유자 · UC-06-06~08
- 입력 → 정상 응답: [`DeleteConfirm`](#schema-DeleteConfirm) → 202 [`Deletion`](#schema-Deletion)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `DELETE_IMPACT_CHANGED`<br>- `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 최신 영향 digest를 재조회해 사용자의 확인을 받는다.
- 저장된 처리 오류 예: `JOB_TIMEOUT`, `INTERNAL_ERROR`. HTTP 오류와 구분한다.

- digest 및 변경 범위 재검사, 접근 차단·정리 작업 등록.
- 탈퇴 시 세션 차단.

<a id="op-getDeletion"></a>
#### 삭제 작업 상태 조회

`GET /deletions/{deletion_id}` · `getDeletion`

- 권한·추적: 허용 소유자 · UC-06-06~09
- 입력 → 정상 응답: `-` → 200 [`Deletion`](#schema-Deletion)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 삭제 상태를 조회한다. 탈퇴된 세션은 복원하지 않는다.
- 저장된 처리 오류 예: `JOB_TIMEOUT`, `INTERNAL_ERROR`. HTTP 오류와 구분한다.

- 삭제 정리 상태.
- 탈퇴 후 세션 재활성화하지 않는다.

회원 탈퇴 미리보기의 `last_admin_teams`에는 탈퇴자가 마지막 관리자인 팀만 포함한다. 해당 팀이 있으면 확정 요청에 팀별 백업 선택·삭제 시점·기대 revision을 넣는다. 서버는 digest와 팀 revision, 마지막 관리자 여부를 다시 검사하고, 변경이 있으면 409로 새 미리보기를 요구한다.

<a id="op-exportTeamBackup"></a>
#### 팀 백업 다운로드

`POST /deletions/{deletion_id}/teams/{org_id}/backup` · `exportTeamBackup`

- 권한·추적: 탈퇴 미리보기에 포함된 해당 팀의 마지막 관리자 · UC-06-08, AT-20/33
- 탈퇴 확정 전만 호출할 수 있다. 서버는 계정·마지막 관리자 권한, 삭제 영향 digest, 팀 revision을 다시 검사한다.
- 본문: [`TeamBackupExport`](#schema-TeamBackupExport)
- 성공 응답: 200 `application/zip`, `Content-Disposition: attachment`, `Cache-Control: no-store`
- 팀 정보·관리 설정·단어집·허용된 팀별 집계만 포함한다. 다른 구성원의 개인 업무·자료·보고서와 업무 권한은 포함하지 않는다. 서버는 장기 백업 사본을 보관하지 않는다.
- 백업 생성 실패는 탈퇴를 막지 않는다. 사용자는 `backup_choice=skip`으로 계속할 수 있다.

| HTTP | 원인 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED`, `CSRF_INVALID` |
| 404 | `RESOURCE_NOT_FOUND` |
| 409 | `DELETE_IMPACT_CHANGED`, `INVALID_STATE` |
| 413 | `FILE_SIZE_LIMIT` |
| 422 | `VALIDATION_ERROR` |
| 500 | `INTERNAL_ERROR` |

<a id="op-listBackups"></a>
#### 복구용 백업 목록 조회

`GET /report-revisions/{revision_id}/backups` · `listBackups`

- 권한·추적: 작성자 · UC-06-01
- 입력 → 정상 응답: `-` → 200 [`BackupList`](#schema-BackupList)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 422 | - `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 유효 백업 패키지 목록을 갱신한다.

- query: `cursor?:str limit?:int`
- 권한 유효한 백업 패키지 조회.

<a id="op-choosePdfOnlyPreservation"></a>
#### 버전별 PDF 단독 보존 선택

`POST /report-revisions/{revision_id}/backup-preservation` · `choosePdfOnlyPreservation`

- 권한·추적: 소유 작성자 · UC-06-03/04
- 입력 → 정상 응답: [`BackupPreservationInput`](#schema-BackupPreservationInput) → 200 [`BackupPreservationChoice`](#schema-BackupPreservationChoice)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED`<br>- `CSRF_INVALID` |
| 404 | - `RESOURCE_EXPIRED`<br>- `RESOURCE_NOT_FOUND` |
| 409 | - `IDEMPOTENCY_CONFLICT`<br>- `INVALID_STATE` |
| 413 | - `FILE_SIZE_LIMIT` |
| 422 | - `BACKUP_INVALID`<br>- `VALIDATION_ERROR` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 검증된 PDF와 해당 버전의 보존 선택을 확인한다.

- 검증 PDF 단독 보존 선택.
- 해당 버전 복구 경고 종료.
- 즉시 삭제나 기한 연장 없음.

### 3.8 공통 상태

| 기능 | 메서드·경로 |
|---|---|
| [서버 최신 상태 동기화](#op-getSync) | `GET /sync` |
| [서버 상태 변경 이벤트 수신](#op-streamEvents) | `GET /events` |
| [서비스 최소 상태 확인](#op-getHealth) | `GET /health` |

<a id="op-getSync"></a>
#### 서버 최신 상태 동기화

`GET /sync` · `getSync`

- 권한·추적: 가입자 · UC-01-05, UC-05-05/08
- 입력 → 정상 응답: `-` → 200 [`SyncState`](#schema-SyncState)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 500 | - `INTERNAL_ERROR` |

- 화면: 서버 기준 상태와 시각을 재조회한다.

- 일관된 기준 상태·서버 시각.
- 재접속/탭 복귀 시 호출.

<a id="op-streamEvents"></a>
#### 서버 상태 변경 이벤트 수신

`GET /events` · `streamEvents`

- 권한·추적: 가입자 · UC-01-05, UC-04-04/11, UC-05-07/08
- 입력 → 정상 응답: `-` → 200 `sse`

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 400 | - `VALIDATION_ERROR` |
| 401 | - `AUTH_REQUIRED`<br>- `SESSION_EXPIRED` |
| 403 | - `ACCESS_DENIED` |
| 422 | - `VALIDATION_ERROR` |
| 429 | - `REQUEST_RATE_LIMIT`<br>- `SSE_CONNECTION_LIMIT` |
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SSE_ADMISSION_UNAVAILABLE` |

- 429에는 정수 초 `Retry-After`가 포함된다. EventSource에서 상태·헤더를 읽을 수 없으므로 `error` 시 연결을 닫고 `GET /sync`로 확인한다. 401이면 로그아웃 처리 후 중단하고, 인증이 유효하면 제한된 exponential backoff와 jitter로 재연결한다. 응답 상태·헤더를 읽을 수 있는 클라이언트는 `Retry-After`를 따른다. 503도 연결을 닫고 `GET /sync`로 최신 상태를 확인한다.

- EventSource 갱신 신호.
- 개인정보/본문 없는 state_version만.

<a id="op-getHealth"></a>
#### 서비스 최소 상태 확인

`GET /health` · `getHealth`

- 권한·추적: 공개 최소 상태 · AT-22
- 입력 → 정상 응답: `-` → 200 [`Health`](#schema-Health)

**HTTP 오류와 화면 처리**

| HTTP | 원인 코드 |
|---|---|
| 500 | - `INTERNAL_ERROR` |
| 503 | - `SERVICE_UNAVAILABLE` |

- 화면: 공개 최소 상태만 표시하고 내부 정보를 노출하지 않는다.

- 상태 확인.
- 설정·DB 상세·비밀 비노출.

### 3.9 서비스 운영 관리

`/ops/*`는 기존 팀 관리자 `/admin/organizations/*`와 별개이며 사내 운영 API 진입점에서만 등록한다. 회원 API에서는 운영 경로를 제공하지 않는다. 운영자는 별도 Google 클라이언트로 인증하고 회원과 분리된 세션을 사용한다. `GET /me`의 `is_service_admin`은 화면 표시용 힌트이며 서버 인가를 대체하지 않는다. 독립 운영 세션·grant를 요청과 확정 시 검사한다. 일반 사용자·팀 관리자는 403, 미인증은 401. 모든 운영 응답은 `Cache-Control: no-store`.

`service_operator_grants`는 문서 열람 grant가 아니다. 운영 API는 문서 존재·등급·변경 감사 메타데이터와 명시된 허용 집계만 제공하며, L3를 포함한 문서·보고서의 제목·본문·원본 파일·전사·보호 값을 조회하지 않는다. 운영 세션으로 본문에 접근하는 break-glass 경로도 제공하지 않는다. 업무 본문은 일반 인증·기존 자원 권한·최신 분류 정책을 모두 통과한 요청만 반환한다.

조회 결과는 안전한 집계/팀 메타데이터로 제한한다. 변경은 Origin/CSRF·멱등 키·기대 revision을 검사하고 감사와 같은 TX에서 확정한다. 감사 실패는 500 및 결과 미공개/롤백. 운영 권한 부여·회수는 배포 운영자의 제한된 절차로만 실행한다. 팀 소속 등록에 필요한 UUID는 등록 요청자가 제공하며 실제 가입 계정 및 활성 상태를 검증한다. 이메일/Google 도메인 자동 매칭으로 관리자 권한을 부여하지 않는다. 

개인 AI 사용량과 저장량 화면은 최초 진입, 화면의 새로고침 버튼, 브라우저 페이지 새로고침 시 조회 요청을 보낸다. 조회에 필요한 사용자·팀·기간이 준비된 후 요청한다. 대상·기간 변경은 다음 새로고침 요청에 적용하며 주기적 자동 조회는 하지 않는다. 각 조회 요청은 DB의 집계 결과와 기준 시각 `as_of`를 반환한다.

운영 JSON 변경 본문은 최대 16,384 bytes. 기존 업무 경로의 본문 상한과 오류 코드는 유지한다. 팀 제거는 소속·권한을 즉시 해제하고 기본 90일 안에 팀 데이터 삭제를 예약한다. 개인 자료 삭제·탈퇴·승인은 별도 처리한다. Job/외부 연동/개인 삭제 상세, 전역 사용자 목록·부분 검색, 운영 감사 조회, 강제 업무 처리 API는 제공하지 않는다. 제거된 팀은 `purge_due_at`까지 허용된 팀 메타데이터·집계를 조회할 수 있고, 삭제 완료 후 목록에서 빠진다.

| 기능 | 메서드·경로 | 정상 응답 |
|---|---|---|
| [팀 목록 조회](#op-listOpsTeams) | `GET /ops/teams` | 200 [`OpsTeamList`](#schema-OpsTeamList) |
| [팀 구성원·소속 조회](#op-listOpsTeamMembers) | `GET /ops/teams/{org_id}/members` | 200 [`OpsTeamMembers`](#schema-OpsTeamMembers) |
| [가입 사용자 조회](#op-lookupOpsUser) | `POST /ops/users/lookup` | 200 [`OpsUserLookupResult`](#schema-OpsUserLookupResult) |
| [팀 등록](#op-createOpsTeam) | `POST /ops/teams` | 201 [`OpsTeam`](#schema-OpsTeam) |
| [팀 제거](#op-retireOpsTeam) | `POST /ops/teams/{org_id}/retire` | 200 [`OpsTeam`](#schema-OpsTeam) |
| [팀 구성원·팀 관리자 변경](#op-setOpsMembership) | `PUT /ops/teams/{org_id}/members/{user_id}` | 200 [`OpsTeam`](#schema-OpsTeam) |
| [개인별 AI 사용량 조회](#op-getOpsUserAiUsage) | `GET /ops/users/{user_id}/ai-usage` | 200 [`OpsUserAiUsage`](#schema-OpsUserAiUsage) |
| [회사 전체 AI 사용량 조회 — 회사 관리자](#op-getCompanyUsage) | `GET /admin/companies/{company_id}/usage` | 200 [`CompanyUsage`](#schema-CompanyUsage) |
| [회사 전체 AI 사용량 조회 — 운영자](#op-getOpsCompanyUsage) | `GET /ops/companies/{company_id}/usage` | 200 [`CompanyUsage`](#schema-CompanyUsage) |
| [서비스·개인 저장량 및 팀 필터 조회](#op-getOpsUsage) | `GET /ops/usage` | 200 [`OpsUsage`](#schema-OpsUsage) |

<a id="op-listOpsTeams"></a>
#### 팀 목록 조회

`GET /ops/teams` · `listOpsTeams`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-02, AT-38. 활성/제거 팀의 이름·상태·구성원 수·관리자 수·revision만 제공. 커서 기본 20, 최대 100. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다.

- 입력: `X-Haejwo-User` (header, 선택), `cursor` (query, 선택), `limit` (query, 선택)
- 응답: 200 [`OpsTeamList`](#schema-OpsTeamList)

| HTTP | 오류 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED` |
| 500 | `INTERNAL_ERROR` |
| 422 | `VALIDATION_ERROR` |


<a id="op-listOpsTeamMembers"></a>
#### 팀 구성원·소속 조회

`GET /ops/teams/{org_id}/members` · `listOpsTeamMembers`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-02, AT-38. 선택한 팀의 기존 소속만 반환한다. 각 항목에 사용자 UUID와 현재 소속 상태(`inactive`, `member`, `admin`)를 포함한다. 이메일은 이 목록에 포함하지 않는다. 존재하지 않는 소속(`absent`)은 항목으로 만들지 않는다. 팀 revision으로 후속 변경의 기대 상태를 확인한다. `members_read`로 감사한다.

- 입력: `X-Haejwo-User` (header, 선택), `org_id` (path, 필수), `cursor` (query, 선택), `limit` (query, 선택)
- 응답: 200 [`OpsTeamMembers`](#schema-OpsTeamMembers)
- 응답은 `Cache-Control: no-store`이며 최대 100개를 페이지로 반환한다.

| HTTP | 오류 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED` |
| 404 | `RESOURCE_NOT_FOUND` |
| 422 | `VALIDATION_ERROR` |
| 500 | `INTERNAL_ERROR` |


<a id="op-lookupOpsUser"></a>
#### 가입 사용자 조회

`POST /ops/users/lookup` · `lookupOpsUser`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-02, AT-38. 전체 사용자 목록이나 부분 검색은 제공하지 않는다. 정확한 이메일만 조회하고, 요청 본문은 애플리케이션·접근 로그에 남기지 않는다. 선택적으로 `org_id`를 보내면 해당 팀의 현재 소속 상태를 반환한다. 조회 결과는 `user_lookup`으로 감사하며 이메일은 감사 이벤트에 기록하지 않는다.

이메일을 대소문자 구분 없이 완전 일치로 비교한다. 같은 이메일을 가진 활성 계정이 여러 개면 임의의 계정을 선택하지 않는다. `422 VALIDATION_ERROR`와 중복 안내를 반환하며 계정 UUID나 이메일은 오류 응답에 포함하지 않는다.

- 입력: `X-Haejwo-User` (header, 선택), `X-CSRF-Token` (header, 필수)
- 본문: [`OpsUserLookup`](#schema-OpsUserLookup) · 최대 16 KiB
- 응답: 200 [`OpsUserLookupResult`](#schema-OpsUserLookupResult)
- 응답은 `Cache-Control: no-store`다. `user_id=null`이면 가입 계정이 없다. `org_id`가 주어지고 계정이 있으면 `membership.state`는 `absent`, `inactive`, `member`, `admin` 중 하나다.

| HTTP | 오류 코드 |
|---|---|
| 400 | `VALIDATION_ERROR` |
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED`, `CSRF_INVALID` |
| 413 | `FILE_SIZE_LIMIT` |
| 422 | `VALIDATION_ERROR` |
| 500 | `INTERNAL_ERROR` |


<a id="op-createOpsTeam"></a>
#### 팀 등록

`POST /ops/teams` · `createOpsTeam`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-03, AT-38. 초기 관리자 UUID의 활성 가입·자기 권한 변경 금지 확인. 팀과 첫 관리자 소속을 같은 TX에서 생성. 이름은 중복 허용; 식별은 UUID. 멱등키 재사용은 현재 권한 재검사 후 동일 결과. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다.

- 입력: `X-Haejwo-User` (header, 선택), `X-CSRF-Token` (header, 필수), `Idempotency-Key` (header, 필수)
- 본문: [`OpsTeamCreate`](#schema-OpsTeamCreate) · 최대 16 KiB
- 응답: 201 [`OpsTeam`](#schema-OpsTeam)

| HTTP | 오류 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED`, `CSRF_INVALID` |
| 500 | `INTERNAL_ERROR` |
| 400 | `VALIDATION_ERROR` |
| 409 | `IDEMPOTENCY_CONFLICT`, `INVALID_STATE` |
| 413 | `FILE_SIZE_LIMIT` |
| 422 | `VALIDATION_ERROR` |
| 404 | `RESOURCE_NOT_FOUND` |


<a id="op-retireOpsTeam"></a>
#### 팀 제거

`POST /ops/teams/{org_id}/retire` · `retireOpsTeam`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-03, AT-38/39. expected_revision과 active 상태 검사. 팀을 retired로 바꾸고 모든 소속·팀 권한을 해제하며 영향 사용자 state_version을 증가시킨다. 기본 보존 90일로 `purge_due_at`을 설정하고 `team_purge_tasks`를 등록한다. 개인 업무·독립 공유·승인 권한은 유지한다. 같은 키는 기존 결과를 반환하고 다른 키의 중복 제거는 409다. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다.

- 입력: `X-Haejwo-User` (header, 선택), `X-CSRF-Token` (header, 필수), `Idempotency-Key` (header, 필수), `org_id` (path, 필수)
- 본문: [`OpsTeamRetire`](#schema-OpsTeamRetire) · 최대 16 KiB
- 응답: 200 [`OpsTeam`](#schema-OpsTeam)

| HTTP | 오류 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED`, `CSRF_INVALID` |
| 500 | `INTERNAL_ERROR` |
| 400 | `VALIDATION_ERROR` |
| 409 | `IDEMPOTENCY_CONFLICT`, `INVALID_STATE` |
| 413 | `FILE_SIZE_LIMIT` |
| 422 | `VALIDATION_ERROR` |
| 404 | `RESOURCE_NOT_FOUND` |


<a id="op-setOpsMembership"></a>
#### 팀 구성원·팀 관리자 변경

`PUT /ops/teams/{org_id}/members/{user_id}` · `setOpsMembership`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-03, AT-38/39. 활성 팀, 활성 가입자, expected_revision/expected_state, 자기 소속 변경 금지, 마지막 관리자 보호. 일반 변경으로 마지막 활성 관리자를 제거하거나 강등할 수 없다. 성공 시 팀 revision과 대상 state_version을 증가시키며 no-op은 revision을 유지한다. 사용자 전역 목록은 제공하지 않는다. 조회·변경·거절을 감사하며 감사 실패 시 응답/변경을 차단한다.

- 입력: `X-Haejwo-User` (header, 선택), `X-CSRF-Token` (header, 필수), `Idempotency-Key` (header, 필수), `org_id` (path, 필수), `user_id` (path, 필수)
- 본문: [`OpsMembershipSet`](#schema-OpsMembershipSet) · 최대 16 KiB
- 응답: 200 [`OpsTeam`](#schema-OpsTeam)

| HTTP | 오류 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED`, `CSRF_INVALID` |
| 500 | `INTERNAL_ERROR` |
| 422 | `VALIDATION_ERROR` |
| 400 | `VALIDATION_ERROR` |
| 409 | `IDEMPOTENCY_CONFLICT`, `INVALID_STATE` |
| 413 | `FILE_SIZE_LIMIT` |
| 404 | `RESOURCE_NOT_FOUND` |


<a id="op-getOpsUsage"></a>
#### 서비스·개인 저장량 및 팀 필터 조회

`GET /ops/usage` · `getOpsUsage`

활성 세션과 독립 서비스 관리자 권한을 검사한다. `scope=service`는 서비스 전체의 논리 사용량과 물리 S3 사용량을 구분한다. `scope=user`는 `user_id`가 필요하며 해당 개인의 논리 사용량을 반환한다. `scope=team`은 `org_id`가 필요하며 현재 해당 팀에 소속된 개인 사용량을 단일 팀 소속과 다중 팀 소속으로 나누어 반환한다. 다른 범위의 식별자나 누락된 식별자는 422다. 존재하지 않거나 비활성인 사용자·팀은 404다.

논리 사용량은 유효한 개인별 파일 참조와 예약을 DB 읽기 시점 `as_of`에서 집계한다. 팀 필터는 팀 소유량이 아니다. 다중 소속 사용자는 여러 팀 필터에 나타날 수 있으므로 팀별 수치를 서로 더하지 않는다. 개인별 파일 사용량 합계는 S3 물리 사용량과 같다고 보장하지 않는다. 물리 사용량은 S3에서 확인된 값과 별도 기준 시각을 제공한다. 확인할 수 없는 경우 `status=unavailable`, `bytes=null`, `as_of=null`을 반환한다. 조회와 거절을 감사하고 감사 실패 시 응답을 차단한다.

- 입력: `X-Haejwo-User` (선택), `scope` (`service`, `user`, `team`; 필수), `user_id` 또는 `org_id` (scope에 따라 필수)
- 응답: 200 [`OpsUsage`](#schema-OpsUsage), `Cache-Control: no-store`
- 오류: 401 `AUTH_REQUIRED`, `SESSION_EXPIRED`; 403 `ACCESS_DENIED`; 404 `RESOURCE_NOT_FOUND`; 422 `VALIDATION_ERROR`; 500 `INTERNAL_ERROR`.

<a id="op-getOpsUserAiUsage"></a>
#### 개인별 AI 사용량 조회

`GET /ops/users/{user_id}/ai-usage` · `getOpsUserAiUsage`

권한: 활성 세션과 독립 서비스 관리자 grant. UC-07-04, AT-40. 선택한 활성 사용자의 AI 시도만 소유자 기준으로 집계한다. 팀 소속·변경·삭제는 귀속에 영향을 주지 않으며 팀별 합계는 제공하지 않는다. 존재하지 않거나 비활성인 사용자는 404다. UTC `[period_start,period_end)`, 시작 < 종료, 최대 31일, 종료 시각은 `as_of` 이내, 시작 시각은 `as_of` 기준 최근 90일 이내다. 확인된 토큰·비용과 미정산 예약 비용·사용량 미확인 건수를 구분한다. 조회·거절을 `usage_read`로 감사하고 감사 실패 시 응답하지 않는다. 원문·이름·이메일·전역 사용자 목록은 반환하지 않는다. 비용은 마이크로 USD 정수이며 화면에는 `값 / 1,000,000` 달러로 표시한다. 원화 환산은 하지 않는다.

- 입력: `X-Haejwo-User` (header, 선택), `user_id` (path, 필수), `period_start` (query, 필수), `period_end` (query, 필수)
- 응답: 200 [`OpsUserAiUsage`](#schema-OpsUserAiUsage), `Cache-Control: no-store`
- 사용자는 기존 팀 소속 목록의 ID 또는 정확한 이메일 조회 결과의 ID로 지정한다. 이 API는 사용자 검색 기능을 추가하지 않는다.
- 조회 기간에 개인 소유자를 복구할 수 없는 유효한 과거 AI 시도(`confirmed`, `reserved`, `unknown`)가 하나라도 있으면 해당 기간을 조회한 모든 사용자에게 `coverage=partial`을 반환한다. 해당 시도를 특정 사용자에게 추측해 배분하지 않는다. 화면은 부분 집계임을 알리고 확인된 항목만 합산한다. 그런 시도가 없으면 `coverage=complete`다. `unknown_attempt_count`는 선택한 사용자의 소유자가 확인된 시도만 센다.

| HTTP | 오류 코드 |
|---|---|
| 401 | `AUTH_REQUIRED`, `SESSION_EXPIRED` |
| 403 | `ACCESS_DENIED` |
| 404 | `RESOURCE_NOT_FOUND` |
| 422 | `VALIDATION_ERROR` |
| 500 | `INTERNAL_ERROR` |

응답 예시의 `250000` 마이크로 USD는 0.25달러다. 예약 비용은 확인 비용에 더하지 않는다.

```json
{
  "data": {
    "user_id": "11111111-1111-4111-8111-111111111111",
    "period_start": "2026-11-01T00:00:00Z",
    "period_end": "2026-12-01T00:00:00Z",
    "as_of": "2026-12-01T01:00:00Z",
    "coverage": "complete",
    "ai": {
      "confirmed_input_tokens": 1000,
      "confirmed_output_tokens": 500,
      "confirmed_cost_microusd": 250000,
      "reserved_cost_microusd": 50000,
      "unknown_attempt_count": 1
    }
  },
  "request_id": "22222222-2222-4222-8222-222222222222",
  "server_time": "2026-12-01T01:00:00Z"
}
```

<a id="op-getCompanyUsage"></a>
#### 회사 전체 AI 사용량 조회 — 회사 관리자

`GET /admin/companies/{company_id}/usage` · `getCompanyUsage`

활성 회사 관리자에게 해당 회사가 owner인 자원의 집계만 반환한다. `start_at`과 `end_at`은 UTC 조회 범위다. `CompanyUsage.ai`는 회사 owner 비용의 확인된 입력·출력 토큰과 실비, 예약 비용, unknown 시도 수 및 coverage를 구분한다. 회사별 결과만 제공하며 팀별·직원별 비용 상세나 배분은 제공하지 않는다. 이 API는 예산 한도값이나 개인 업무 사용량을 노출하지 않는다.

- 입력: `company_id` (path), `start_at`·`end_at` (UTC query)
- 응답: 200 [`CompanyUsage`](#schema-CompanyUsage), `Cache-Control: no-store`
- 오류: 401 `AUTH_REQUIRED`/`SESSION_EXPIRED`; 403 `ACCESS_DENIED`; 404 `RESOURCE_NOT_FOUND`; 422 `VALIDATION_ERROR`; 500 `INTERNAL_ERROR`; 503 `INTEGRATION_UNAVAILABLE`.

<a id="op-getOpsCompanyUsage"></a>
#### 회사 전체 AI 사용량 조회 — 서비스 운영자

`GET /ops/companies/{company_id}/usage` · `getOpsCompanyUsage`

독립 서비스 운영 세션과 운영 grant를 검사한다. 회사 메타데이터와 같은 회사 전체 집계만 반환하며 업무 본문·원문·승인 권한은 부여하지 않는다. 직원·팀 단위 비용 조회는 제공하지 않는다. 운영 조회와 거절은 기존 감사 경계를 따른다.

- 입력: `company_id` (path), `start_at`·`end_at` (UTC query)
- 응답: 200 [`CompanyUsage`](#schema-CompanyUsage), `Cache-Control: no-store`
- 오류: 401 `AUTH_REQUIRED`/`SESSION_EXPIRED`; 403 `ACCESS_DENIED`; 404 `RESOURCE_NOT_FOUND`; 422 `VALIDATION_ERROR`; 500 `INTERNAL_ERROR`; 503 `INTEGRATION_UNAVAILABLE`.

회사 한도와 검증 단가는 일간·월간 운영 설정이다. 실제 호출마다 확정 실비·예약·unknown을 반영해 한도를 예약·정산하며, 한도 금액 자체는 이 조회 응답에 포함하지 않는다. 입력에서 확인할 수 없는 과거 소유자는 추측해 회사에 배분하지 않고 `coverage=partial`로 표시한다.

<a id="schema-CompanyUsage"></a>
#### `CompanyUsage` 응답

| 필드 | 타입 | 의미 |
|---|---|---|
| `company_id` | UUID | 집계 대상 회사 |
| `as_of` | date-time | 집계 기준 시각 |
| `storage` | object | `used_bytes`, `reserved_bytes`, `quota_bytes`의 회사 저장량 집계 |
| `ai.start_at`, `ai.end_at` | date-time | AI 집계 기간 |
| `ai.confirmed_input_tokens`, `ai.confirmed_output_tokens` | integer | 확인된 실제 토큰 |
| `ai.confirmed_cost_microusd` | integer | 확인된 실제 비용(마이크로 USD) |
| `ai.reserved_cost_microusd` | integer | 미정산 예약 비용(마이크로 USD) |
| `ai.unknown_attempt_count` | integer | 결과 대조가 필요한 시도 수 |
| `ai.coverage` | `complete` / `partial` | 회사 owner 귀속 정보의 집계 완전성 |

모든 객체는 정의된 필드만 허용한다. company usage는 회사 전체 합계이며 직원·팀 비용을 역산할 식별자를 포함하지 않는다.

## 3.10 문서 기밀 등급

기밀 등급 API는 기존 세션·CSRF·Origin·멱등성 규칙을 적용한다. 요청자는 자신의 요청과 결과를 보고, 독립 승인자는 지정된 관리 범위의 대기 요청을 본다. 회사 PC 미확정 문서는 해당 회사의 활성 관리자 또는 기존 등급 관리 권한자도 회사 범위의 대기 요청을 볼 수 있으며, 목록은 분류 요청 메타데이터만 반환한다. 권한 없는 자원은 기존 404 비노출 계약을 유지한다. 미리보기는 서버가 `change_mode=owner_confirmation | independent_review | unavailable`을 계산해 반환한다. 개인 전용 owner는 `owner_confirmation=true`를 명시해 본인 확인하고, 대기 없이 `owner_confirmed`로 완료한다. 팀 가입만으로 이 경로가 달라지지 않는다. context 판정 실패, 공유, 팀·회사·혼합 입력은 개인 전용이 아니며 기존 독립 승인 경로를 따른다. 공유 개인 자료는 기존 자원에 고정된 독립 검토 배정과 현재 열람 권한이 모두 유효한 경우만 기존 승인자를 재사용하고, 열람 grant만으로 지정자를 추측하지 않는다. 후보가 없으면 `unavailable`이며 하향할 수 없다.

| 경로 | 계약 |
|---|---|
| POST /inputs/{input_id}/upload | direct 입력은 UploadLink.initial_classification(L1/L2/L3)을 지정해 즉시 적용한다. 녹음 시작도 RecordingInput.initial_classification을 필수 지정한다. 자동 수집·PC 확보는 생략하고 source와 소유 경계별 기본값을 사용한다. |
| POST /documents/{document_id}/classification/preview | target_classification, owner_only_read, 선택적 sole_viewer_user_id, expected_policy_version을 받는다. `change_mode`와 허용 범위의 영향 보고서 수·접근 상실 사용자 수, 현재/예상 정책 버전을 반환한다. |
| PUT /sources/{source_id}/classification-defaults/{scope_type}/{scope_id} | classification_default(L1/L2/L3 또는 null), expected_policy_version을 받는다. scope_type은 personal/company/organization이다. 해당 경계의 owner·등급 관리자가 설정하며 새 수집물에만 적용한다. null·미설정은 미확정 L2로 취급한다. Idempotency-Key 필수. |
| GET /companies/{company_id}/pc-input-sources/{designation_id}/classification-default | 활성 회사 admin/등급 관리자, 해당 회사 업무의 현재 권한을 가진 활성 구성원, 지정 source owner인 활성 회사 구성원이 회사 default와 version을 조회한다. 응답은 별칭·불투명 designation ID·가용성·default·두 version만 포함하고 no-store다. owner는 read-only다. |
| PUT /companies/{company_id}/pc-input-sources/{designation_id}/classification-default | 활성 회사 admin 또는 기존 회사 등급 관리자만 `classification_default`와 `expected_policy_version`을 보낸다. 멱등 키 필수. 변경과 추가 전용 감사 기록은 원자적이며 새 수집에만 적용된다. null은 L2 미확정이다. stale version은 409; no-op은 version을 올리지 않는다. |
| GET /companies/{company_id}/pc-input-sources | 활성 회사 관리자, 해당 업무에 배정되고 기존 권한이 있는 활성 구성원, 또는 지정 source owner인 활성 회사 구성원만 조회한다. `/sources` owner-only `Source` 객체를 재사용하지 않으며 source/device ID·locator/path·파일명·credential·원문을 반환하지 않는다. 문자열 쿼리 `owner_only=true`이면 관리자도 본인이 지정한 출처만 본다. `false` 또는 생략 시 기존 범위를 유지한다. no-store다. |
| POST /companies/{company_id}/pc-input-sources | source owner가 자신의 활성 `pc/input` source를 활성 회사에 `display_alias`로 지정한다. source owner·회사 membership·source/device 권한을 검사하고 지정·감사를 원자 확정한다. 응답은 safe designation schema만 반환한다. |
| POST /companies/{company_id}/pc-input-sources/{designation_id}/revoke | 해당 source owner가 `expected_designation_version`으로 철회한다. owner의 회사 membership 제거/계정 비활성화도 같은 권한 변경 트랜잭션에서 자동 철회한다. 재가입만으로 복구하지 않는다. |
| POST /documents/{document_id}/classification/requests | 위 필드와 reason을 받아 등급 변경을 등록한다. Idempotency-Key 필수. `change_mode=owner_confirmation`이면 owner가 `owner_confirmation=true`를 보내야 자기 분류 등급만 즉시 변경하고 `owner_confirmed`로 기록한다. 회사 PC에서 수집한 L2 미확정 문서는 기존 owner/editor가 현재 등급을 포함한 목표 등급을 요청할 수 있으며, 승인 전 미확정 L2·외부 AI/전달 차단을 유지하고 요청자와 다른 활성 회사 관리자 또는 기존 회사 등급 관리 권한자가 기존 decision API로 결정한다. 이 문서 요청은 source default와 별개다. `independent_review`는 기존 독립 승인, `unavailable`은 요청 거부를 따른다. |
| POST /reports/{report_id}/classification/preview | 보고서 자체의 등급 영향과 입력 상속 정책을 미리 본다. 상속 최고 등급보다 낮은 값은 422로 거부하며 서버 판정 `change_mode`를 반환한다. |
| POST /reports/{report_id}/classification/requests | 보고서 자체의 등급 변경을 요청한다. 개인 전용이면 owner 확인을 위해 `owner_confirmation=true`가 필요하다. 상속된 입력의 최고 등급·제한 및 단일 열람 정책은 제거할 수 없다. |
| GET /classification-requests | status, cursor, limit 필터를 사용한다. 요청자는 본인 요청·결과를, 독립 승인자는 지정된 관리 범위의 pending 요청을 조회한다. 회사 PC 미확정 문서는 해당 회사의 활성 관리자 또는 기존 등급 관리 권한자도 회사 범위의 pending 요청을 조회할 수 있다. 이 목록은 분류 요청 메타데이터만 반환한다. 각 항목의 `can_decide`는 현재 호출자 기준 서버 판정이다. |
| POST /classification-requests/{request_id}/decision | pending 독립 승인 요청은 기존 독립 승인자가, 회사 PC 미확정 문서 요청은 요청자와 다른 해당 회사의 활성 관리자 또는 기존 등급 관리 권한자가 decision=approve/reject, reason, expected_policy_version으로 결정한다. 결정 endpoint는 현재 권한·요청 상태·정책 버전을 재검사한다. 요청자 자기 승인은 SELF_APPROVAL 403, 개인 확인 완료 요청이나 stale 요청의 재결정은 CLASSIFICATION_CONFLICT 409다. |

### 회사별 개인 PC 입력 출처 계약

<a id="op-listCompanyPcInputSources"></a>
#### 회사별 개인 PC 입력 출처 목록

`GET /companies/{company_id}/pc-input-sources`는 현재 활성 회사 관리자, 해당 회사 업무에 배정되고 기존 자원 권한을 가진 활성 구성원, 또는 그 회사에 지정한 source owner인 활성 구성원만 조회한다. `Cache-Control: no-store`를 적용한다. 반환하는 `CompanyPcInputSource`에는 `designation_id`, 사용자가 입력한 `display_alias`, `designation_status`, 일반 `availability`, nullable `classification_default`, `designation_version`, `classification_policy_version`만 포함한다. null default는 L2 unconfirmed다. `/sources` 응답과 달리 `source_id`, owner user ID, device ID, locator/path, 파일명, 외부 ID, credential 및 원문을 포함하지 않는다.

<a id="op-designateCompanyPcInputSource"></a>
#### 개인 PC 입력 출처 회사 지정

`POST /companies/{company_id}/pc-input-sources`는 본인 소유의 활성 `pc/input` source ID와 1~80자 별칭을 받는다. 별칭은 폴더명·경로·파일명·기기 정보에서 만들지 않는다. 회사·owner 멤버십·PC source/device permission을 같은 변경 경계에서 검증하며 응답은 safe designation만 반환한다.

<a id="op-revokeCompanyPcInputSource"></a>
#### 개인 PC 입력 출처 지정 철회

`POST /companies/{company_id}/pc-input-sources/{designation_id}/revoke`는 source owner만 `expected_designation_version`으로 호출한다. owner의 회사 멤버십 제거 또는 계정 비활성화도 같은 트랜잭션에서 자동 철회하며, 재가입은 재지정이 아니다.

<a id="op-getCompanyPcInputSourceClassificationDefault"></a>
#### 회사 PC 출처 기밀 기본값 조회·변경

`GET /companies/{company_id}/pc-input-sources/{designation_id}/classification-default`는 safe listing과 같은 회사 권한 범위에서 읽는다. source owner는 읽기 전용이다. `PUT`은 활성 회사 관리자 또는 기존 회사 등급 관리 권한이 있는 사용자만 `classification_default`와 `expected_policy_version`으로 호출한다. 멱등 키를 요구하며 실제 변경 때 default, policy version(+1) 및 감사 이벤트를 원자 확정한다. 같은 값의 no-op은 version을 올리지 않는다. stale 버전은 409 `CLASSIFICATION_CONFLICT`; source owner의 write 시도는 403 `CLASSIFICATION_DENIED`다. source default 변경은 새 수집물에만 적용한다.

모든 listing·default 변경·PC command claim·result commit에서 현재 company/team membership, 업무 배정·grant, designation, source/device 권한과 해당 version을 재검사한다. owner 멤버십 회수·source 연결 해제는 이전 browser claim을 무효화한다. stale PC result는 문서·입력·사용자 접근 가능 file_ref에 연결하지 않으며 외부 AI·전달을 시작하지 않는다. 처리 중 PC 명령의 최종 상태와 임시 객체 정리·재시도는 별도 결정 전 fail-closed한다.

이미 수집된 회사 PC 문서의 `confirmation_state=unconfirmed`는 source default와 분리한다. 기존 document owner 또는 현재 쓰기 권한이 있는 회사 구성원은 `POST /documents/{document_id}/classification/requests`로 목표 등급(현재 L2 확인을 포함)·사유·`expected_policy_version`을 제출한다. 승인 전 현재 L2 미확정 및 외부 AI·전달 차단을 유지한다. 요청자와 다른 활성 회사 관리자 또는 기존 회사 등급 관리 권한자가 `POST /classification-requests/{request_id}/decision`으로 결정한다. 회사 범위의 요청자 본인에게는 승인 권한이 부여되지 않는다. 승인 시 문서 등급 정책만 확정하며 source default·상속 제한·기존 grant·보고서 승인·외부 전달 상태는 변경하지 않는다.

기존 일반 `classification_source_defaults`의 회사 scope 행은 회사 PC designation으로 자동 복사하거나 사용하지 않는다. 새 designation은 null 기본값·L2 unconfirmed로 시작한다. legacy 값을 보존·재확인할 migration 절차는 결정되지 않았으며 확정 전 default 적용을 허용하지 않는다. 변경과 인계의 기존 정책 충돌은 회사 PC 회사-scope default 쓰기 권한에 한정된다. 이 범위에서는 source owner 쓰기 권한을 제거하고 회사 등급 관리자 전용으로 정렬한다. 개인 및 독립 조직 default 정책은 유지한다.

미리보기 응답은 `change_mode`(`owner_confirmation`, `independent_review`, `unavailable`), current/effective classification, owner_only_read, sole_viewer_user_id, policy_version, 영향 건수와 decision_due_at을 반환한다. `ClassificationRequestInput.owner_confirmation`은 optional boolean이며 `true`는 `owner_confirmation` mode의 owner에게만 허용한다. 요청 응답은 requested/current/effective 등급, status(`pending`, `approved`, `rejected`, `expired`, `owner_confirmed`), 필수 boolean `can_decide`, policy_version, decision_due_at, effective_at을 반환한다. `can_decide=true`는 현재 호출자가 (1) pending 독립 승인 요청의 활성·유효한 독립 승인자이거나 (2) 회사 PC 미확정 문서 pending 요청의 활성 회사 관리자 또는 기존 회사 등급 관리 권한자이며 요청자와 다름을 서버가 판정한 경우뿐이다. 요청자 본인, 종료·owner_confirmed 상태, 권한 회수·범위 불일치·정책 충돌은 false다. 이 값은 UI 표시용이며 결정 endpoint가 승인 권한을 다시 검사한다. `owner_confirmed`는 독립 승인·결재 결과가 아니며 owner actor를 별도 감사 이벤트로 기록하고 decision_due_at은 null이다. 열람 권한에 따라 제공하는 문서명 외에 본문·보호 값은 반환하지 않는다. 등급 변경은 요청·정책 버전·감사 이벤트를 원자적으로 저장한다. `ClassificationRequestInput`에 `approver_user_id`는 추가하지 않는다.

`ClassificationRequest`는 현재 자원 열람 권한이 있을 때만 선택 필드 `resource_title`, `requester_name`(각 문자열 또는 null), `request_reason`(문자열)을 제공한다. 권한이 없으면 세 키를 생략한다.

`GET /admin/companies/{company_id}/workflows`는 선택 쿼리 `start_at`과 `end_at`을 함께 받는다. 업무 생성 시각이 시작 이상, 종료 미만인 항목을 `org_id` 조건과 함께 페이지 분할 전에 필터링한다.

`CompanyLookupResult.user_id`는 UUID 또는 null이다. 미가입이면 `user_id`와 `membership`이 모두 null이다.

<a id="schema-ClassificationSummary"></a>
#### 기밀 등급 정책 요약 — `ClassificationSummary`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `current_classification` | 문자열(L1/L2/L3) | 필수 / 불허 | 자원에 지정된 현재 등급 |
| `effective_classification` | 문자열(L1/L2/L3) | 필수 / 불허 | 입력 상속 제한을 포함한 유효 등급 |
| `confirmation_state` | 문자열 | 필수 / 불허 | `confirmed` 또는 `unconfirmed` |
| `owner_only_read` | 불리언 | 필수 / 불허 | 소유자 또는 단일 지정자만 읽을 수 있는지 여부 |
| `sole_viewer_user_id` | UUID / null | 필수 / 허용 | 단일 열람자 식별자 |
| `policy_version` | 64비트 정수 | 필수 / 불허 | 동시 변경을 판정하는 정책 버전 |

L1은 기존 허용 동작을 유지한다. L2 외부 AI는 반출 검사 통과와 현재 유효한 데이터 미보존 증빙을 모두 요구한다. L2 전달은 동일 회사/독립 조직의 활성 사용자로서 기존 권한을 가진 수신자에게만 허용한다. 외부·미확인 수신자 또는 외부 저장 목적지가 포함되면 전체 전달을 보류한다. L3 외부 AI·이메일·외부 저장·다운로드·출력은 CLASSIFICATION_DENIED 403으로 차단한다. 다만 자원 자체가 없거나 기존 권한이 없으면 404를 유지한다.

상향 반려 뒤에는 입력 최고 등급을 다시 계산하며, 정책 복원만으로 보류 송신을 자동 재개하지 않는다. 24시간 내 미결 요청은 높은 등급을 유지하고 승인자에게 재알림한다. 감사 이력은 180일 보존 후 파기한다. VUL-01 보호 값 차단은 등급과 독립적으로 SENSITIVE_DATA_BLOCKED 422, 검사 모듈 장애는 SENSITIVE_CHECK_UNAVAILABLE 503을 반환하며 둘 다 자동 재시도하지 않는다.

## 4. 데이터 계약

스키마는 [OpenAPI v1.25.1](openapi.yaml)의 `components.schemas`를 기준으로 한다. 필수는 키가 반드시 있어야 한다는 뜻이며, 값이 null일 수 있는지는 별도 표시한다. 생략과 null은 다르다. 날짜·정수 형식, 목록·문자열 제한은 YAML 검증 규칙을 따른다.

모든 최상위 스키마는 정의되지 않은 추가 필드를 허용하지 않는다. 중첩 객체의 개별 제약은 해당 정의를 따른다. ERD에 있는 서버 내부 기록 시각은 이 절의 스키마에 명시된 경우에만 API 응답에 포함한다.

### 4.1 공통 응답·인증·설정

| 데이터 계약 | 스키마명 |
|---|---|
| [빈 요청·응답 객체](#schema-Empty) | `Empty` |
| [공통 오류 응답 객체](#schema-ErrorResponse) | `ErrorResponse` |
| [공통 오류 정보](#schema-Error) | `Error` |
| [사용자 계정](#schema-User) | `User` |
| [Google 로그인 시작 요청](#schema-LoginStart) | `LoginStart` |
| [인증 화면 이동 응답](#schema-Redirect) | `Redirect` |
| [외부 서비스 연동 정보](#schema-Integration) | `Integration` |
| [입력·저장 위치 정보](#schema-Source) | `Source` |
| [입력·저장 위치 등록 요청](#schema-SourceInput) | `SourceInput` |
| [작성자가 수동 공개 범위 지정(기본 미공개)](#schema-RecipientInput) | `RecipientInput` |
| [보고서 작성 기본 설정](#schema-ReportDefaults) | `ReportDefaults` |
| [사용자 설정](#schema-Settings) | `Settings` |
| [사용자 설정 변경 요청](#schema-SettingsPatch) | `SettingsPatch` |
| [사용 가이드 진행 상태](#schema-GuideProgress) | `GuideProgress` |
| [부재 기간](#schema-Absence) | `Absence` |
| [부재 기간 등록 입력](#schema-AbsenceInput) | `AbsenceInput` |
| [외부 알림 목적지](#schema-Channel) | `Channel` |
| [외부 알림 목적지 등록 요청](#schema-ChannelInput) | `ChannelInput` |
| [보고서 양식](#schema-Template) | `Template` |
| [등록 기기 입력](#schema-DeviceInput) | `DeviceInput` |
| [기기 활성 상태](#schema-Device) | `Device` |

<a id="schema-Empty"></a>
#### 빈 요청·응답 객체 — `Empty`

빈 객체 `{}`. 정의된 필드 외 추가 필드는 허용하지 않는다.

<a id="schema-ErrorResponse"></a>
#### 공통 오류 응답 객체 — `ErrorResponse`

- 공통 오류 응답 객체. error에 원인 코드·발생 위치·해결 담당·한국어 안내를 제공한다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `error` | [`Error`](#schema-Error) | 필수 / 불허 | HTTP 또는 비동기 작업에 공통 적용하는 오류 정보. |

<a id="schema-Error"></a>
#### 공통 오류 정보 — `Error`

- 공통 오류 정보. details는 허용된 자원 ID·최신 상태·입력 필드 오류만.
- 원문 예외나 비밀 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `code` | 문자열 | 필수 / 불허 | 공통 오류 코드. 2절 오류 코드별 원인·발생 위치·해결 담당 참조. |
| `message` | 문자열 | 필수 / 불허 | 안전하게 표시할 메시지 |
| `request_id` | UUID | 필수 / 불허 | HTTP 요청 또는 비동기 오류의 문의·추적 식별자. 서로 다른 요청 ID를 추정하지 않는다. |
| `retryable` | 참/거짓 | 필수 / 불허 | 실패 단계의 안전한 재시도 가능 여부(자동 반복 지시 아님) |
| `details` | 객체 | 선택 / 불허 | 허용된 자원 ID·최신 상태·입력 필드 오류 등 안전한 세부 정보. 원문 예외·비밀 제외. |
| `origin` | 문자열(열거값) | 필수 / 불허 | 실패가 발생한 위치 또는 조건의 출처. 실제 근거로 선택하며 불명확하면 undetermined |
| `resolution_owner` | 문자열(열거값) | 필수 / 불허 | 오류 해결을 담당하는 주체 |
| `stage` | 문자열(열거값) | 필수 / 불허 | 오류 발생 처리 단계 |
| `external_result` | 문자열(열거값) | 필수 / 불허 | 외부 효과의 확인 수준 |
| `resolution_role` | 문자열(열거값) / null | 선택 / 허용 | 사용자가 해결해야 할 때의 업무별 역할. 해당하지 않으면 null 또는 생략. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `origin` | `client` | 브라우저/클라이언트 |
| `origin` | `backend` | 서버 |
| `origin` | `external_service` | 외부 제공자 |
| `origin` | `network` | 연결 |
| `origin` | `undetermined` | 판단 불가 |
| `resolution_owner` | `user` | 사용자 |
| `resolution_owner` | `frontend` | 프런트엔드 |
| `resolution_owner` | `backend` | 서버 |
| `resolution_owner` | `external_service` | 외부 제공자 |
| `resolution_owner` | `operator` | 운영 담당자 |
| `resolution_owner` | `undetermined` | 판단 불가 |
| `stage` | `authentication` | 인증 |
| `stage` | `settings` | 설정 |
| `stage` | `scheduling` | 예약 |
| `stage` | `input_collection` | 자료확보 |
| `stage` | `upload` | 업로드 |
| `stage` | `extraction` | 추출 |
| `stage` | `recording` | 녹음 |
| `stage` | `transcription` | 전사 |
| `stage` | `generation` | 생성 |
| `stage` | `check` | 검수 |
| `stage` | `editing` | 편집 |
| `stage` | `review` | 검토 |
| `stage` | `delivery` | 발송 |
| `stage` | `storage` | 저장 |
| `stage` | `evidence` | 증빙 |
| `stage` | `reminder` | 알림 |
| `stage` | `backup` | 백업 |
| `stage` | `deletion` | 삭제 |
| `stage` | `other` | 기타 |
| `external_result` | `not_applicable` | 해당 없음 |
| `external_result` | `not_started` | 호출 전 |
| `external_result` | `accepted` | 접수 확인 |
| `external_result` | `confirmed_failure` | 미접수 확정 |
| `external_result` | `unknown` | 불명확 |
| `resolution_role` | `account_owner` | 계정 소유자 |
| `resolution_role` | `author` | 작성자 |
| `resolution_role` | `report_reviewer` | 보고서 독립 검토자 |
| `resolution_role` | `evidence_assignee` | 증빙 담당자 |
| `resolution_role` | `evidence_reviewer` | 증빙 독립 검토자 |
| `resolution_role` | `recipient` | 수신자 |
| `resolution_role` | `administrator` | 팀 관리자 |

<a id="schema-User"></a>
#### 사용자 계정 — `User`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 사용자 계정의 고유 ID. |
| `display_name` | 문자열 | 필수 / 불허 | 표시 이름 |
| `email` | 문자열 | 필수 / 불허 | 이메일 |
| `timezone` | 문자열 | 필수 / 불허 | 시간대 |
| `status` | 문자열(열거값) | 필수 / 불허 | 사용자 계정의 처리 상태 |
| `is_org_admin` | 참/거짓 | 필수 / 불허 | 팀 관리자 권한 보유 여부 |
| `is_service_admin` | 참/거짓 | 필수 / 불허 | 별도 서비스 운영 권한의 현재 유효 여부. |
| `state_version` | 64비트 정수 | 필수 / 불허 | 사용자에게 보이는 확정 상태 변경 번호 |
| `admin_org_ids` | UUID 목록 | 필수 / 불허 | 관리 권한을 가진 팀 식별자 목록 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `active` | 활성 |
| `status` | `withdrawing` | 회원 탈퇴 처리 중 |
| `status` | `deleted` | 삭제됨 |

추가 필수 필드: `is_service_admin` (boolean, null 불허). 독립 서비스 운영 권한의 현재 유효 여부. `is_org_admin` 및 `admin_org_ids`는 팀 단위 권한이며 대체되지 않는다.

<a id="schema-LoginStart"></a>
#### Google 로그인 시작 요청 — `LoginStart`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `return_to` | 문자열 | 선택 / 불허 | 인증 후 이동할 허용된 서비스 내부 주소 |
| `requested_scopes` | 문자열(열거값) 목록 | 필수 / 불허 | 동의를 요청할 외부 서비스 권한 범위 목록 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `requested_scopes` | `identity` | 사용자 식별 동의 |
| `requested_scopes` | `drive_read` | Drive 읽기 동의 |
| `requested_scopes` | `drive_write` | Drive 쓰기 동의 |
| `requested_scopes` | `gmail_send` | Gmail 발송 동의 |

<a id="schema-Redirect"></a>
#### 인증 화면 이동 응답 — `Redirect`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `authorization_url` | 문자열 | 필수 / 불허 | 외부 서비스 동의 화면 주소 |

<a id="schema-Integration"></a>
#### 외부 서비스 연동 정보 — `Integration`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 외부 서비스 연동 정보의 고유 ID. |
| `provider` | 문자열 | 필수 / 불허 | 외부 서비스 제공자 |
| `granted_scopes` | 문자열 목록 | 필수 / 불허 | 동의한 외부 서비스 권한 범위 목록 |
| `status` | 문자열(열거값) | 필수 / 불허 | 외부 서비스 연동 정보의 처리 상태 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `active` | 활성 |
| `status` | `reauth_required` | 직접 재승인 필요 |
| `status` | `revoked` | 권한 철회 |
| `status` | `disconnected` | 연결 해제 |

<a id="schema-Source"></a>
#### 입력·저장 위치 정보 — `Source`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 입력·저장 위치 정보의 고유 ID. |
| `kind` | 문자열(열거값) | 필수 / 불허 | 입력·저장 위치 정보에서 구분하는 종류 |
| `purpose` | 문자열(열거값) | 필수 / 불허 | 용도 |
| `integration_id` | UUID | 선택 / 불허 | 외부 연동 식별자 |
| `device_id` | UUID | 선택 / 불허 | 기기 식별자 |
| `locator` | 문자열 | 필수 / 불허 | Drive 파일·폴더 ID 또는 브라우저에 보관된 PC 핸들의 식별자 |
| `status` | 문자열 | 필수 / 불허 | 등록된 입력·저장 위치의 현재 접근/연결 상태. 실제 조작 권한은 다시 검사한다. |
| `classification_defaults` | `SourceClassificationDefault` 목록 | 필수 / 불허 | 출처별 기밀 등급 기본값 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `drive` | Google Drive |
| `kind` | `pc` | 브라우저 PC |
| `purpose` | `input` | 입력용 |
| `purpose` | `output` | 저장·출력용 |

<a id="schema-SourceInput"></a>
#### 입력·저장 위치 등록 요청 — `SourceInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `kind` | 문자열(열거값) | 필수 / 불허 | 입력·저장 위치 등록 요청에서 구분하는 종류 |
| `purpose` | 문자열(열거값) | 필수 / 불허 | 용도 |
| `integration_id` | UUID | 선택 / 불허 | 외부 연동 식별자 |
| `device_id` | UUID | 선택 / 불허 | 기기 식별자 |
| `locator` | 문자열 | 필수 / 불허 | Drive 파일·폴더 ID 또는 브라우저에 보관된 PC 핸들의 식별자 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `drive` | Google Drive |
| `kind` | `pc` | 브라우저 PC |
| `purpose` | `input` | 입력용 |
| `purpose` | `output` | 저장·출력용 |

<a id="schema-RecipientInput"></a>
#### 작성자가 수동 공개 범위 지정(기본 미공개) — `RecipientInput`

- 작성자가 수동 공개 범위 지정(기본 미공개).
- 모든 정보는 서버에서 투영·검증.
- 동일 범위와 수신자 가시성만 공유. audience_key는 서버 계산.
- 결재자 및 후속 담당자 역할은 서버가 승인된 배정에서 산출.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `email` | 이메일 | 필수 / 불허 | 이메일 |
| `address_kind` | 문자열(열거값) | 필수 / 불허 | 메일 수신 구분(To/CC) |
| `visible_section_ids` | 문자열 목록 | 필수 / 불허 | 공개할 보고서 항목 식별자 목록 |
| `attachment_ref_ids` | UUID 목록 | 필수 / 불허 | 전달 대상 첨부 파일 참조 식별자 목록 |
| `recipient_role` | 문자열(열거값) | 필수 / 불허 | 업무상 수신 또는 참조 역할. To/CC와 별개 |
| `required_recipient` | 참/거짓 | 선택 / 불허 | 핵심 수신 대상 부재 시 활성화 근거가 되는 명시적 일반 필수 수신 대상. 서버 검증. |
| `visible_followup_keys` | 문자열 목록 | 선택 / 불허 | 공개할 후속 업무 ID<br>- 중복 금지<br>- 기본값 `[]` |
| `visible_assignee_keys` | 문자열 목록 | 선택 / 불허 | 담당자 공개 허용 후속 업무 ID<br>- 중복 금지<br>- 기본값 `[]` |
| `visible_deadline_keys` | 문자열 목록 | 선택 / 불허 | 기한 공개 허용 후속 업무 ID<br>- 중복 금지<br>- 기본값 `[]` |
| `visible_source_ref_keys` | 문자열 목록 | 선택 / 불허 | 공개할 근거 참조 키<br>- 중복 금지<br>- 기본값 `[]` |
| `visible_recipient_emails` | 문자열 목록 | 선택 / 불허 | 공개할 수신자 목록<br>- 중복 금지<br>- 기본값 `[]` |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `address_kind` | `to` | 직접 수신 |
| `address_kind` | `cc` | 참조 수신 |
| `recipient_role` | `recipient` | 수신자 |
| `recipient_role` | `reference` | 업무상 수신 또는 참조 역할. To/CC와 별개 |

<a id="schema-ReportDefaults"></a>
#### 보고서 작성 기본 설정 — `ReportDefaults`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `template_id` | UUID | 선택 / 불허 | 작성자가 선택할 수 있는 활성 양식의 버전 ID. 개인 기본값·일정 저장과 예약 회차 시작 시 권한을 확인한다. |
| `reviewer_id` | UUID | 선택 / 불허 | 업무별 독립 보고서 검토자 식별자 |
| `recipients` | [`RecipientInput`](#schema-RecipientInput) 목록 | 필수 / 불허 | 수신 대상 목록 |
| `input_source_ids` | UUID 목록 | 필수 / 불허 | 자동 수집에 사용하는 입력 위치 식별자 목록 |
| `role_mappings` | [`InputRoleMapping`](#schema-InputRoleMapping) 목록 | 선택 / 불허 | 선택한 양식 역할별 자동 수집 출처·검색 조건. automatic 입력 모드에서는 자동 수집 역할마다 설정한다. |
| `output_source_ids` | UUID 목록 | 필수 / 불허 | 외부 저장에 사용하는 위치 식별자 목록 |
| `input_modes` | 문자열(열거값) 목록 | 필수 / 불허 | 녹음·자동 수집·직접 입력 선택 목록<br>- 중복 금지<br>- 최소 항목 수 1<br>- 최대 항목 수 3 |
| `title_query` | string (최대 200) | 선택 / 불허 | 자료 제목 검색어 |
| `work_context` | `WorkContext` | 선택 / 불허 | 업무 소속 |
| `completion_policy` | `CompletionPolicy` | 선택 / 불허 | 완료 정책 |
| `scope_values` | `ScopeValues` | 선택 / 불허 | 범위별 입력값 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `input_modes` | `recording` | 녹음 |
| `input_modes` | `automatic` | 자동 수집 |
| `input_modes` | `direct` | 직접 입력 |

<a id="schema-Settings"></a>
#### 사용자 설정 — `Settings`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `settings_version` | 64비트 정수 | 필수 / 불허 | 사용자 설정 변경 번호 |
| `timezone` | 문자열 | 필수 / 불허 | 시간대 |
| `defaults` | [`ReportDefaults`](#schema-ReportDefaults) | 필수 / 불허 | 기본값 |
| `alarm_interval_min` | 32비트 정수 | 필수 / 불허 | 인증된 본인의 기본 반복 알림 간격(분), 5~120, 기본 30<br>- 최솟값 5<br>- 최댓값 120 |
| `sound_enabled` | 참/거짓 | 필수 / 불허 | 알림음 활성화 |
| `all_alerts_excluded` | 참/거짓 | 필수 / 불허 | 모든 채널 알림 제외 여부 |
| `deletion_default` | 문자열(열거값) | 필수 / 불허 | 원본 삭제 시 기본 선택 방식 |
| `version_display` | 문자열(열거값) | 필수 / 불허 | 숫자형 기본 vN / 문자형 최 N회 반복, 공간 부족 시 최 x N<br>- 기본값 `numeric` |
| `guide_progress` | [`GuideProgress`](#schema-GuideProgress) | 필수 / 불허 | 사용 가이드 진행 상태 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `deletion_default` | `ask` | 항상 묻기 |
| `deletion_default` | `source_only` | 원본만 삭제 |
| `deletion_default` | `include_derived` | 파생 자료까지 포함 |
| `version_display` | `numeric` | 숫자형 |
| `version_display` | `text` | 문자열 |

<a id="schema-SettingsPatch"></a>
#### 사용자 설정 변경 요청 — `SettingsPatch`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_settings_version` | 64비트 정수 | 필수 / 불허 | 요청자가 알고 있는 설정 변경 번호 |
| `timezone` | 문자열 | 선택 / 불허 | 시간대 |
| `defaults` | [`ReportDefaults`](#schema-ReportDefaults) | 선택 / 불허 | 기본값 |
| `alarm_interval_min` | 32비트 정수 | 선택 / 불허 | 반복 알림 간격(분)<br>- 최솟값 5<br>- 최댓값 120 |
| `sound_enabled` | 참/거짓 | 선택 / 불허 | 알림음 활성화 |
| `deletion_default` | 문자열(열거값) | 선택 / 불허 | 원본 삭제 시 기본 선택 방식 |
| `version_display` | 문자열(열거값) | 선택 / 불허 | 숫자형 numeric(기본), 문자형 text(최 반복·공간 부족 축약). 표시 변경만으로 기존 승인 출력물·파일명·해시·제목·정식 버전·권한 변경 금지. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `deletion_default` | `ask` | 항상 묻기 |
| `deletion_default` | `source_only` | 원본만 삭제 |
| `deletion_default` | `include_derived` | 파생 자료까지 포함 |
| `version_display` | `numeric` | 숫자형 |
| `version_display` | `text` | 문자열 |

<a id="schema-GuideProgress"></a>
#### 사용 가이드 진행 상태 — `GuideProgress`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `step` | 32비트 정수 | 필수 / 불허 | 단계<br>- 최솟값 1<br>- 최댓값 5 |
| `completed` | 참/거짓 | 필수 / 불허 | 가이드 완료 여부 |
| `skipped` | 참/거짓 | 필수 / 불허 | 건너뜀 |

<a id="schema-AdminTeamMember"></a>
#### 팀 관리 대상 구성원 — `AdminTeamMember`

| 필드 | 타입 | 의미 |
|---|---|---|
| `user_id` | UUID | 현재 팀의 활성 구성원 식별자 |
| `display_name` | 문자열 | 구성원 표시 이름 |
| `email` | 이메일 문자열(선택) | 관리 대상 활성 구성원의 계정 이메일 |
| `all_alerts_excluded` | 참/거짓 | 모든 알림의 제외 여부 |

`AdminTeamMemberList`는 `items`와 다음 위치를 나타내는 `next_cursor`를 반환한다. 그 밖의 개인 설정은 포함하지 않는다.

<a id="schema-Absence"></a>
#### 부재 기간 — `Absence`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 부재 기간의 고유 ID. |
| `start_at` | UTC 시각 | 필수 / 불허 | 시작 시각 |
| `end_at` | UTC 시각 | 필수 / 불허 | 종료 시각 |
| `timezone` | 문자열 | 필수 / 불허 | 시간대 |
| `absence_type` | `vacation` 또는 `annual_leave` 또는 `monthly_leave` 또는 `half_day` 또는 `unspecified` | 선택 / 불허 | 부재 유형 |

<a id="schema-AbsenceInput"></a>
#### 부재 기간 등록 입력 — `AbsenceInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `start_at` | UTC 시각 | 필수 / 불허 | 시작 시각 |
| `end_at` | UTC 시각 | 필수 / 불허 | 종료 시각 |
| `timezone` | 문자열 | 필수 / 불허 | 시간대 |
| `absence_type` | `vacation` 또는 `annual_leave` 또는 `monthly_leave` 또는 `half_day` 또는 `unspecified` | 선택 / 불허 | 부재 유형 |

<a id="schema-Channel"></a>
#### 외부 알림 목적지 — `Channel`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 외부 알림 목적지의 고유 ID. |
| `provider` | 문자열(열거값) | 필수 / 불허 | 외부 서비스 제공자 |
| `target_ref` | 문자열 | 필수 / 불허 | 외부 알림 목적지 참조 |
| `enabled` | 참/거짓 | 필수 / 불허 | 활성화 |
| `status` | 문자열 | 필수 / 불허 | 외부 알림 목적지의 연결·검증 상태. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `provider` | `slack` | Slack 알림 채널 |
| `provider` | `discord` | Discord 알림 채널 |

<a id="schema-ChannelInput"></a>
#### 외부 알림 목적지 등록 요청 — `ChannelInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `provider` | 문자열(열거값) | 필수 / 불허 | 외부 서비스 제공자 |
| `integration_id` | UUID | 필수 / 불허 | 외부 연동 식별자 |
| `target_ref` | 문자열 | 필수 / 불허 | 외부 알림 목적지 참조 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `provider` | `slack` | Slack 알림 채널 |
| `provider` | `discord` | Discord 알림 채널 |

<a id="schema-Template"></a>
#### 보고서 양식 — `Template`

- 보고서 양식. schema는 공개 항목·형식과 검증 규칙을 반환한다.
- 입력 역할과 필수 여부는 고정 양식 버전에서 정의하며 실행자와 일정은 덮어쓸 수 없다. 기계 계약은 OpenAPI의 `InputRole`·`InputRoleMapping`을 따른다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 보고서 양식의 고유 ID. |
| `template_key` | 문자열 | 필수 / 불허 | 같은 소유 범위 안에서 버전을 묶는 키. 선택과 조회에는 버전 ID를 사용한다. |
| `version` | 32비트 정수 | 필수 / 불허 | 버전 |
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `schema` | 객체 | 필수 / 불허 | 양식 항목·형식 정의 |
| `input_roles` | [`InputRole`](#schema-InputRole) 목록 | 선택 / 불허 | 이 양식 버전에서 사용 가능한 입력 역할 정의. flow_v2는 고정 계산 계획의 역할을, 일반 양식은 버전별 역할 정의를 반환한다. |
| `definition_format` | `docx_v1` 또는 `flow_v2` | 선택 / 불허 | 양식 정의 형식 |
| `calculation_mode` | `none` 또는 `declarative` 또는 `domain` | 선택 / 불허 | 계산 방식 |
| `catalog_visibility` | `official` 또는 `template_only` 또는 `excluded` | 선택 / 불허 | 목록 노출 범위 |
| `owner` | `TemplateOwner` | 선택 / 불허 | 양식 소유 주체 |
| `definition_digest` | 소문자 16진수 64자리 | 선택 / 허용 | 양식 정의 해시 |
| `editor_definition` | `EditorDefinition` | 선택 / 허용 | 편집기용 정의 |

<a id="schema-DeviceInput"></a>
#### 등록 기기 입력 — `DeviceInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `device_id` | UUID | 필수 / 불허 | 기기 식별자 |

<a id="schema-Device"></a>
#### 기기 활성 상태 — `Device`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 기기 활성의 고유 ID. |
| `last_seen_at` | UTC 시각 | 필수 / 불허 | 기기의 마지막 활성 확인 시각 |

### 4.2 업무·일정·요청

| 데이터 계약 | 스키마명 |
|---|---|
| [업무 기록](#schema-Workflow) | `Workflow` |
| [업무 작성 실행 상태](#schema-Run) | `Run` |
| [새 업무 시작 요청](#schema-StartInput) | `StartInput` |
| [업무 시작 결과](#schema-StartResult) | `StartResult` |
| [정기 일정 입력](#schema-ScheduleInput) | `ScheduleInput` |
| [정기 일정](#schema-Schedule) | `Schedule` |
| [정기 일정 변경 요청](#schema-SchedulePatch) | `SchedulePatch` |
| [예약 실행 회차](#schema-Occurrence) | `Occurrence` |
| [완료 조건이 있는 사용자 요청](#schema-Request) | `Request` |
| [검토 요청 목록 항목](#schema-ReviewSummary) | `ReviewSummary` |
| [통합 메인 화면 데이터](#schema-Dashboard) | `Dashboard` |

<a id="schema-Workflow"></a>
#### 업무 기록 — `Workflow`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 업무 기록의 고유 ID. |
| `owner_id` | UUID 또는 null | 필수 / 허용 | 개인 소유 사용자 식별자. 회사 소유 시 null |
| `active_run_id` | UUID / null | 필수 / 허용 | 현재 활성 작성 실행 식별자 |
| `latest_report_id` | UUID / null | 필수 / 허용 | 최신 보고서 식별자 |
| `history_summary` | 객체 | 선택 / 불허 | 요약이 있으면 `title`(문자열)과 `latest_approved_at`(최근 승인 시각)을 모두 포함한다. 승인 이력이 없으면 시각은 `null`이다. |
| `created_at` | UTC 시각 | 필수 / 불허 | 생성 시각 |
| `actor_scope` | `ActorScope` | 선택 / 불허 | 업무 주체 범위 |

<a id="schema-Run"></a>
#### 업무 작성 실행 상태 — `Run`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 개별 작성 실행의 고유 ID. |
| `workflow_id` | UUID | 필수 / 불허 | 업무 식별자 |
| `kind` | 문자열(열거값) | 필수 / 불허 | 작성 실행 시작 사유 |
| `status` | 문자열(열거값) | 필수 / 불허 | 업무 작성 실행의 상태 |
| `input_modes` | 문자열(열거값) 목록 | 필수 / 불허 | 해당 실행에 적용된 입력 방식. 사용자 현재 기본값과 구분. |
| `role_mappings` | [`InputRoleMapping`](#schema-InputRoleMapping) 목록 | 선택 / 불허 | 실행에 고정된 역할별 자동 수집 출처·검색 조건 |
| `calculation_input_roles` | [`InputRole`](#schema-InputRole) 목록 | 선택 / 불허 | 작성 담당자가 자료를 선택할 때 사용하는 고정 양식 버전의 역할 정의. 검토자·수신자 응답에서는 생략한다. |
| `period_start` | UTC 시각 | 필수 / 불허 | 보고 기간 시작 |
| `period_end` | UTC 시각 | 필수 / 불허 | 보고 기간 종료 |
| `deadline_at` | UTC 시각 / null | 필수 / 허용 | 마감 시각 |
| `blocked_stage` | 문자열 | 선택 / 불허 | 해결이 필요한 처리 단계. 필수 역할 누락·모호한 자동 후보는 `input_collection`로 표시한다. |
| `error_code` | 문자열 | 선택 / 불허 | 실패 원인 식별 코드 |
| `slot_held` | 참/거짓 | 필수 / 불허 | 해당 작성 실행의 활성 업무 슬롯 보유 여부 |
| `state_version` | 64비트 정수 | 필수 / 불허 | 사용자에게 보이는 확정 상태 변경 번호 |
| `input_selection_closed_at` | UTC 시각 / null | 필수 / 허용 | 입력 선택을 종료한 시각. 미종료면 null. |
| `selection_finalized_at` | UTC 시각 / null | 필수 / 허용 | 자동 탐색 종료 및 실제 수집 대상 목록 확정 시각. |
| `input_ready` | 참/거짓 | 필수 / 불허 | 공통 준비 게이트 결과. 역할 양식은 모든 필수 역할의 유효 입력과 전체 유효 입력 1개 이상을 요구한다. 모호한 자동 후보·미검증 선택 파일은 false다. 선택 역할의 부재·실패·제외는 차단하지 않는다. 역할이 없는 기존 양식은 비제외 전체 선택 입력 준비 규칙을 유지한다. 생성 Job/snapshot 직전에 Run 잠금 아래 재검사한다. |
| `error` | [`Error`](#schema-Error) / null | 선택 / 허용 | 해결 대기 원인 |
| `assignment_epoch` | int64 (1 이상) | 선택 / 불허 | 배정 세대 |
| `actor_scope` | `ActorScope` | 선택 / 불허 | 실행 주체 범위 |
| `completion_policy` | `CompletionPolicy` | 선택 / 불허 | 실행 완료 정책 |
| `scope_values` | `ScopeValues` | 선택 / 불허 | 실행 범위별 입력값 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `initial` | 최초 작성 실행 |
| `kind` | `revision` | 정식 버전 수정 실행 |
| `kind` | `restore` | 내부 복원 실행 |
| `status` | `waiting_slot` | 활성 업무 슬롯 확보 대기 |
| `status` | `collecting` | 입력 확보 중 |
| `status` | `generating` | AI 초안 생성 중 |
| `status` | `checking` | 최초 AI 검수 중 |
| `status` | `editing` | 편집 중 |
| `status` | `review_pending` | 독립 보고서 검토 대기 |
| `status` | `approved` | 승인 확정 |
| `status` | `blocked` | 해결 대기 또는 실행 차단 |
| `status` | `ended` | 명시 종료 |
| `input_modes` | `recording` | 녹음 |
| `input_modes` | `automatic` | 자동 수집 |
| `input_modes` | `direct` | 직접 입력 |

<a id="schema-StartInput"></a>
#### 새 업무 시작 요청 — `StartInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `template_id` | UUID | 필수 / 불허 | 작성자가 선택할 수 있는 활성 양식의 버전 ID. 업무 시작 시 권한을 확인하고 실행에 고정한다. |
| `title_query` | 문자열 | 선택 / 불허 | 자동 수집 제목 검색 조건. 역할별 설정이 있으면 `role_mappings`의 조건을 우선한다. |
| `source_ids` | UUID 목록 | 필수 / 불허 | 입력·저장 위치 식별자 목록 |
| `role_mappings` | [`InputRoleMapping`](#schema-InputRoleMapping) 목록 | 선택 / 불허 | 자동 수집 역할별 출처·검색 조건. 각 source_id는 이 요청의 `source_ids`에 포함되어야 한다. |
| `period_start` | UTC 시각 | 선택 / 불허 | 보고 기간 시작 |
| `period_end` | UTC 시각 | 선택 / 불허 | 보고 기간 종료 |
| `deadline_at` | UTC 시각 | 선택 / 불허 | 마감 시각 |
| `input_modes` | 문자열(열거값) 목록 | 필수 / 불허 | 녹음·자동 수집·직접 입력 선택 목록<br>- 중복 금지<br>- 최소 항목 수 1<br>- 최대 항목 수 3 |
| `work_context` | `WorkContext` | 선택 / 불허 | 시작할 업무 소속 |
| `completion_policy` | `CompletionPolicy` | 선택 / 불허 | 업무 완료 정책 |
| `scope_values` | `ScopeValues` | 선택 / 불허 | 업무 범위별 입력값 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `input_modes` | `recording` | 녹음 |
| `input_modes` | `automatic` | 자동 수집 |
| `input_modes` | `direct` | 직접 입력 |

<a id="schema-StartResult"></a>
#### 업무 시작 결과 — `StartResult`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `workflow` | [`Workflow`](#schema-Workflow) | 필수 / 불허 | 업무 |
| `run` | [`Run`](#schema-Run) | 필수 / 불허 | 작성 실행 |

<a id="schema-ScheduleInput"></a>
#### 정기 일정 입력 — `ScheduleInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `frequency` | 문자열(열거값) | 필수 / 불허 | 주기 |
| `timezone` | 문자열 | 필수 / 불허 | 시간대 |
| `local_time` | 문자열 | 필수 / 불허 | 사용자 시간대의 예정 실행 시각<br>- 정규식 `^([01][0-9]\|2[0-3]):[0-5][0-9]$` |
| `weekday` | 32비트 정수 | 선택 / 불허 | 요일. 0=월요일, 6=일요일<br>- 최솟값 0<br>- 최댓값 6 |
| `month_day` | 32비트 정수 | 선택 / 불허 | 매월 실행 날짜<br>- 최솟값 1<br>- 최댓값 31 |
| `period_rule` | 객체 | 필수 / 불허 | 보고 기간 산정 규칙 |
| `defaults` | [`ReportDefaults`](#schema-ReportDefaults) | 필수 / 불허 | 기본값 |
| `enabled` | 참/거짓 | 필수 / 불허 | 활성화 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `frequency` | `daily` | 매일 |
| `frequency` | `weekly` | 매주 |
| `frequency` | `monthly` | 매월 |

<a id="schema-Schedule"></a>
#### 정기 일정 — `Schedule`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 정기 일정의 고유 ID. |
| `schedule_version` | 64비트 정수 | 필수 / 불허 | 정기 일정 버전 |
| `config` | [`ScheduleInput`](#schema-ScheduleInput) | 필수 / 불허 | 구성 |
| `assignee_user_id` | uuid | 선택 / 허용 | 일정 담당자 |

<a id="schema-SchedulePatch"></a>
#### 정기 일정 변경 요청 — `SchedulePatch`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_schedule_version` | 64비트 정수 | 필수 / 불허 | 요청자가 알고 있는 일정 변경 번호 |
| `config` | [`ScheduleInput`](#schema-ScheduleInput) | 필수 / 불허 | 구성 |
| `apply_template_to_pending` | 참/거짓 | 선택 / 불허 | 양식 변경 시 미실행 회차에도 적용. 생략은 false. |

<a id="schema-Occurrence"></a>
#### 예약 실행 회차 — `Occurrence`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 예약 실행 회차의 고유 ID. |
| `schedule_version` | 64비트 정수 | 필수 / 불허 | 회차 생성 시 고정한 정기 일정 버전 |
| `schedule_id` | UUID / null | 필수 / 허용 | 정기 일정 식별자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `scheduled_at` | UTC 시각 | 필수 / 불허 | 예약 시각 |
| `period_start` | UTC 시각 | 필수 / 불허 | 보고 기간 시작 |
| `period_end` | UTC 시각 | 필수 / 불허 | 보고 기간 종료 |
| `status` | 문자열(열거값) | 필수 / 불허 | 예약 실행 회차의 처리 상태 |
| `workflow_id` | UUID / null | 필수 / 허용 | 업무 식별자 |
| `template_action_required` | 참/거짓 | 선택 / 불허 | 원본 만료·권한 회수 등으로 양식 재선택이 필요한 미실행 회차 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `scheduled` | 예약 예정 |
| `status` | `queued` | 예약 실행 대기열 등록 |
| `status` | `started` | 실행 시작 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-Request"></a>
#### 완료 조건이 있는 사용자 요청 — `Request`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 완료 조건이 있는 사용자 요청의 고유 ID. |
| `kind` | 문자열(열거값) | 필수 / 불허 | 사용자 요청의 완료 조건 유형 |
| `subject_id` | UUID | 필수 / 불허 | 요청 종류에 대응하는 실제 대상 식별자 |
| `status` | 문자열(열거값) | 필수 / 불허 | 완료 조건이 있는 사용자 요청의 처리 상태 |
| `deadline_at` | UTC 시각 / null | 필수 / 허용 | 마감 시각 |
| `next_notify_at` | UTC 시각 / null | 필수 / 허용 | 다음 알림 예정 시각 |
| `allowed_action` | 문자열 | 필수 / 불허 | 해당 요청의 완료 조건을 해결하는 허용 조작 |
| `workflow_id` | UUID / null | 필수 / 허용 | 요청과 연결된 업무 ID. 업무에 연결되지 않는 요청은 null일 수 있다. |
| `warning_kind` | 문자열(열거값) / null | 필수 / 허용 | 삭제 경고의 종류. 다른 요청은 null |
| `acknowledged_at` | UTC 시각 / null | 필수 / 허용 | 해당 요청의 사용자 명시 확인 시각. 요청 완료 시각과 다르다. |
| `completed_at` | UTC 시각 / null | 필수 / 허용 | 도메인 완료 조건을 충족하여 요청이 완료된 시각. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `review` | 보고서 검토 요청 |
| `kind` | `revision` | 반려 수정 요청 |
| `kind` | `receipt` | 명시 수신 확인 요청 |
| `kind` | `evidence` | 증빙 요청 |
| `kind` | `input_recovery` | 실제 입력·복구 해결 요청 |
| `kind` | `backup` | 백업 관련 해결 요청 |
| `kind` | `deletion_warning` | 삭제 경고 요청 |
| `status` | `open` | 미완료 요청 유지 |
| `status` | `completed` | 완료 조건 충족 |
| `status` | `closed` | 완료 조건과 별개로 종료 |
| `warning_kind` | `pdf` | PDF 미확보 |
| `warning_kind` | `recovery` | 복구용 백업 미확보 |

<a id="schema-ReviewSummary"></a>
#### 검토 요청 목록 항목 — `ReviewSummary`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 검토 요청 목록 항목의 고유 ID. |
| `workflow_id` | UUID | 필수 / 불허 | 업무 식별자 |
| `report_id` | UUID | 필수 / 불허 | 보고서 식별자 |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `reviewer_id` | UUID / null | 필수 / 허용 | 업무별 독립 보고서 검토자 식별자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `editing` | 참/거짓 | 필수 / 불허 | 현재 편집 중 신호 여부 |
| `requested_at` | UTC 시각 | 필수 / 불허 | 요청 시각 |
| `status` | 문자열(열거값) | 필수 / 불허 | 검토 요청 목록 항목의 처리 상태 |
| `config_digest` | 문자열 | 필수 / 불허 | 서버 계산 승인 대상 구성 SHA-256<br>- 정규식 `^[0-9a-f]{64}$` |
| `output_ids` | UUID 목록 | 필수 / 불허 | 검토 요청과 고정한 출력 목록<br>- 최소 항목 수 1<br>- 중복 금지 |
| `decision_reason` | 문자열 / null | 필수 / 허용 | 독립 검토자의 결정 사유. 반려 대상 항목 ID는 rejected_section_ids에서 별도 제공. |
| `rejected_section_ids` | 문자열 목록 | 필수 / 불허 | 반려 항목(반려 아닌 경우 빈 목록)<br>- 중복 금지 |
| `decided_by` | UUID / null | 필수 / 허용 | 승인·반려를 결정한 독립 검토자 ID. |
| `decided_at` | UTC 시각 / null | 필수 / 허용 | 승인·반려 결정 확정 시각. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | 독립 보고서 검토 대기 |
| `status` | `approved` | 승인 확정 |
| `status` | `rejected` | 반려 |
| `status` | `superseded` | 새 요청으로 대체됨 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-Dashboard"></a>
#### 통합 메인 화면 데이터 — `Dashboard`

- 통합 메인 화면 데이터.
- 로그인 가입자 모두 동일 네 영역. review_pending은 본인 배정 pending만; 없으면 [].

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `active_run` | [`Run`](#schema-Run) / null | 필수 / 허용 | 현재 활성 작성 실행 정보 |
| `checklist` | [`Request`](#schema-Request) 목록 | 필수 / 불허 | 체크리스트 |
| `review_pending` | [`ReviewSummary`](#schema-ReviewSummary) 목록 | 필수 / 불허 | 본인에게 배정된 검토 대기 업무 목록 |
| `defaults` | [`ReportDefaults`](#schema-ReportDefaults) | 필수 / 불허 | 기본값 |
| `templates` | [`Template`](#schema-Template) 목록 | 필수 / 불허 | 요청자가 선택할 수 있는 활성 양식 버전 목록 |
| `company_contexts` | `MyCompany` 목록 (최대 500) | 선택 / 불허 | 소속 회사 목록 |

### 4.3 입력 자료·원본·녹음·PC

| 데이터 계약 | 스키마명 |
|---|---|
| [기존 역할 입력 집합 교체 요청](#schema-InputRoleSelection) | `InputRoleSelection` |
| [기존 역할 입력 집합 교체 결과](#schema-InputRoleSelectionResult) | `InputRoleSelectionResult` |
| [실제 선택 입력](#schema-InputSelection) | `InputSelection` |
| [선택한 개별 자료의 실제 상태](#schema-InputItem) | `InputItem` |
| [입력 역할별 자동 수집 설정](#schema-InputRoleMapping) | `InputRoleMapping` |
| [양식 입력 역할](#schema-InputRole) | `InputRole` |
| [자료 재확보·제외 조작](#schema-InputAction) | `InputAction` |
| [선택 범위 종료](#schema-SelectionClosed) | `SelectionClosed` |
| [서버 작업 상태](#schema-Job) | `Job` |
| [서버 작업 식별 정보](#schema-JobRef) | `JobRef` |
| [업로드 예약 입력](#schema-UploadInput) | `UploadInput` |
| [소유자별 논리 용량 예약과 실제 업로드 상태](#schema-Upload) | `Upload` |
| [논리적 파일 참조](#schema-FileRef) | `FileRef` |
| [원본 문서](#schema-Document) | `Document` |
| [원본 버전](#schema-DocumentVersion) | `DocumentVersion` |
| [중요 원본 추적 설정](#schema-TrackInput) | `TrackInput` |
| [버전 비교 결과](#schema-VersionDiff) | `VersionDiff` |
| [개별 변경 항목](#schema-DiffItem) | `DiffItem` |
| [과거 버전 내부 복원 입력](#schema-RestoreInput) | `RestoreInput` |
| [녹음 시작 입력](#schema-RecordingInput) | `RecordingInput` |
| [녹음 상태](#schema-Recording) | `Recording` |
| [시간 또는 조각 범위](#schema-Range) | `Range` |
| [녹음 조각 전송 입력](#schema-ChunkInput) | `ChunkInput` |
| [녹음 종료 입력](#schema-FinishRecording) | `FinishRecording` |
| [읽기 전용 전사 결과](#schema-Transcript) | `Transcript` |
| [발화 시간 구간의 전사](#schema-TranscriptSegment) | `TranscriptSegment` |
| [PC 파일 조작 요청](#schema-PcCommand) | `PcCommand` |
| [회사 PC 입력 출처 지정 요청](#schema-CompanyPcInputSourceDesignationInput) | `CompanyPcInputSourceDesignationInput` |
| [회사 PC 입력 출처 철회 요청](#schema-CompanyPcInputSourceRevokeInput) | `CompanyPcInputSourceRevokeInput` |
| [회사 PC 기밀 기본값 요청](#schema-CompanyPcInputSourceDefaultInput) | `CompanyPcInputSourceDefaultInput` |
| [회사별 PC 입력 출처 안전 조회 항목](#schema-CompanyPcInputSource) | `CompanyPcInputSource` |
| [회사별 PC 입력 출처 목록](#schema-CompanyPcInputSourceList) | `CompanyPcInputSourceList` |
| [PC 조작 실행권 요청](#schema-PcClaim) | `PcClaim` |
| [PC 조작 실행권 획득 결과](#schema-PcClaimResult) | `PcClaimResult` |
| [PC 조작 처리 결과](#schema-PcResult) | `PcResult` |
| [PC 파일 정보](#schema-PcFile) | `PcFile` |
| [보고서 근거 참조](#schema-SourceRef) | `SourceRef` |

<a id="schema-CompanyPcInputSourceDesignationInput"></a>
#### 회사별 PC 입력 출처 지정 요청 — `CompanyPcInputSourceDesignationInput`

`POST /companies/{company_id}/pc-input-sources` 요청이다. source ID는 인증된 요청자 본인의 활성 PC 입력 출처여야 하며 회사 응답에 되돌려주지 않는다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `source_id` | UUID | 필수 / 불허 | owner 본인의 활성 `kind=pc`, `purpose=input` source |
| `display_alias` | 문자열 | 필수 / 불허 | 회사에 표시할 owner 입력 별칭, 1~80자. 폴더명·경로·파일명·기기/사용자 ID·자격 증명에서 자동 생성하지 않음 |

<a id="schema-CompanyPcInputSourceRevokeInput"></a>
#### 회사별 PC 입력 출처 철회 요청 — `CompanyPcInputSourceRevokeInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_designation_version` | 64비트 정수 | 필수 / 불허 | 조회한 지정 버전, 최솟값 1. stale이면 409 |

<a id="schema-CompanyPcInputSourceDefaultInput"></a>
#### 회사별 PC 기밀 기본값 변경 요청 — `CompanyPcInputSourceDefaultInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `classification_default` | `L1`/`L2`/`L3` 또는 null | 필수 / 허용 | 새 수집에만 적용. null은 L2 미확정으로 외부 AI·전달 차단 |
| `expected_policy_version` | 64비트 정수 | 필수 / 불허 | 조회한 회사 default version, 최솟값 1. stale이면 409 |

<a id="schema-CompanyPcInputSource"></a>
#### 회사별 PC 입력 출처 안전 조회 항목 — `CompanyPcInputSource`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `designation_id` | UUID | 필수 / 불허 | 회사별 불투명 지정 ID; 개인 `source_id` 아님 |
| `display_alias` | 문자열 | 필수 / 불허 | owner가 직접 입력한 회사 표시 별칭 |
| `designation_status` | `active`/`revoked` | 필수 / 불허 | 지정 상태; 활성 목록은 `active`만 반환 |
| `availability` | `available`/`unavailable` | 필수 / 불허 | 세부 경로·기기·연결 정보 없는 현재 일반 가용 상태 |
| `classification_default` | `L1`/`L2`/`L3` 또는 null | 필수 / 허용 | 새 수집 default. null은 L2 미확정 |
| `designation_version` | 64비트 정수 | 필수 / 불허 | 지정/철회 경합 버전, 최솟값 1 |
| `classification_policy_version` | 64비트 정수 | 필수 / 불허 | 기본값 변경 경합 버전, 최솟값 1 |

응답은 이 필드만 허용하며 source ID, owner ID, device ID, locator/path, 파일명, 외부 ID, credential 및 원문을 노출하지 않는다.

<a id="schema-CompanyPcInputSourceList"></a>
#### 회사별 PC 입력 출처 목록 — `CompanyPcInputSourceList`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `items` | `CompanyPcInputSource` 목록 | 필수 / 불허 | 현재 조회 권한이 있는 지정 출처 |
| `next_cursor` | 문자열 또는 null | 필수 / 허용 | 다음 페이지 cursor |

<a id="schema-InputRoleSelection"></a>
#### 기존 역할 입력 집합 교체 요청 — `InputRoleSelection`

`PATCH /runs/{run_id}/inputs/role-selection` 요청이다. `input_ids`는 새 입력 등록 목록이 아니라 역할에 연결할 기존 `InputItem.id` 전체 집합이다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `role_id` | 문자열 | 필수 / 불허 | 실행에 고정된 양식 버전의 입력 역할 ID |
| `input_ids` | UUID 목록 | 필수 / 불허 | 같은 Run에 저장된 기존 입력 ID의 전체 희망 집합<br>- 중복 금지<br>- 최대 1개<br>- 빈 목록은 해당 역할의 `role_id` 연결만 해제하며 자료 행은 삭제·제외하지 않음 |
| `expected_state_version` | 64비트 정수 | 필수 / 불허 | 조회 시 알고 있던 Run 상태 버전. 값이 오래되면 전체 교체를 충돌 처리한다. |

교체에서 빠진 기존 역할 입력은 `role_id=null`로 해제하고 모든 입력·원본·근거·출처 관계를 유지한다. 다른 역할에 연결된 ID를 요청 집합에 넣으면 해당 항목을 명시적으로 이 역할로 재배정한다. 실제 변경은 `state_version`을 한 번 올리며 같은 집합의 no-op은 버전을 올리지 않는다.

<a id="schema-InputRoleSelectionResult"></a>
#### 기존 역할 입력 집합 교체 결과 — `InputRoleSelectionResult`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `role_id` | 문자열 | 필수 / 불허 | 교체한 고정 입력 역할 ID |
| `selected_input_ids` | UUID 목록 | 필수 / 불허 | 교체 후 역할에 연결된 전체 입력 ID<br>- 중복 금지<br>- 최대 1개 |
| `changed_inputs` | [`InputItem`](#schema-InputItem) 목록 | 필수 / 불허 | 연결 또는 해제되어 실제 변경된 기존 입력 행. no-op이면 빈 목록. 최대 20개. |

<a id="schema-InputSelection"></a>
#### 실제 선택 입력 — `InputSelection`

- 실제 선택 입력.
- Drive/PC는 등록 출처와 외부 파일 ID, 직접 입력은 파일명, 녹음은 녹음 ID, 회사 라이브러리는 권한 있는 회사 문서 버전 ID가 필요하다.
- 실패 전후 동일 입력 대상의 식별 정보를 유지한다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `source_kind` | 문자열(열거값) | 필수 / 불허 | 실제 입력 자료의 출처 종류 |
| `source_id` | UUID | 선택 / 불허 | 자료 출처 식별자 |
| `external_id` | 문자열 | 선택 / 불허 | 외부 파일·자원 식별자<br>- 최소 길이 1<br>- 최대 길이 2048 |
| `upload_id` | UUID | 선택 / 불허 | 업로드 식별자 |
| `recording_id` | UUID | 선택 / 불허 | 녹음 식별자 |
| `client_filename` | 문자열 | 선택 / 불허 | 사용자가 제공한 파일명<br>- 최소 길이 1<br>- 최대 길이 255 |
| `company_document_version_id` | UUID | 선택 / 불허 | `company_library` 자료에서 사용자가 명시 선택한 회사 문서 버전 |
| `role_id` | 문자열 | 선택 / 불허 | 고정 양식 버전의 입력 역할 ID. 직접·라이브러리 자료를 역할에 연결할 때 지정한다. |
| `classification` | `ClassificationSummary` | 선택 / 불허 | 선택 자료 기밀 등급 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `source_kind` | `drive` | Google Drive |
| `source_kind` | `pc` | 브라우저 PC |
| `source_kind` | `direct` | 직접 입력 |
| `source_kind` | `recording` | 녹음 |
| `source_kind` | `company_library` | 권한 있는 회사 라이브러리 버전 |

**조건부 검증**

- `source_kind` = `drive` / `pc` → 필수: `source_id`, `external_id`
- `source_kind` = `direct` → 필수: `client_filename`
- `source_kind` = `recording` → 필수: `recording_id`
- `source_kind` = `company_library` → 필수: `company_document_version_id`; `source_id`, `external_id`, `upload_id`, `recording_id`는 함께 보낼 수 없다.

입력 역할 ID는 현재 실행에 고정된 양식 정의와 일치해야 한다. 자동 수집은 같은 역할의 유효 후보가 하나일 때만 연결하고, 후보가 없거나 모호하면 사용자 해결을 요청한다. 파일명 일치나 AI 역할 추론은 사용하지 않는다.

<a id="schema-InputItem"></a>
#### 선택한 개별 자료의 실제 상태 — `InputItem`

- 선택한 개별 자료의 실제 상태.
- 문서 본문 확보·추출 또는 녹음 전사 완료 시만 valid.
- 실패 자동 누락 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 실제 선택 입력 자료의 고유 ID. |
| `run_id` | UUID | 필수 / 불허 | 작성 실행 식별자 |
| `source_kind` | 문자열(열거값) | 필수 / 불허 | 실제 입력 자료의 출처 종류 |
| `status` | 문자열(열거값) | 필수 / 불허 | 실제 선택 자료의 확보 상태 |
| `classification` | [`ClassificationSummary`](#schema-ClassificationSummary) | 필수 / 불허 | 실제 선택 자료의 기밀 등급 정책 요약 |
| `document_version_id` | UUID / null | 필수 / 허용 | 원본 문서 버전 식별자 |
| `company_document_version_id` | UUID / null | 필수 / 허용 | 사용자가 명시 선택한 회사 라이브러리 원본 버전 |
| `transcript_id` | UUID / null | 필수 / 허용 | 전사 식별자 |
| `error_code` | 문자열 / null | 필수 / 허용 | 실패 원인 식별 코드 |
| `source_id` | UUID / null | 필수 / 허용 | 선택 자료가 속한 등록 Drive/PC 출처 ID. |
| `external_id` | 문자열 / null | 필수 / 허용 | 외부 출처 내 실제 선택 파일의 식별자. |
| `upload_id` | UUID / null | 필수 / 허용 | 직접 입력 또는 PC 확보의 업로드 예약 ID. |
| `recording_id` | UUID / null | 필수 / 허용 | 선택 녹음의 식별자. |
| `client_filename` | 문자열 / null | 필수 / 허용 | 확보 실패 전후에 실제 입력을 식별하는 사용자 파일명. |
| `excluded_at` | UTC 시각 / null | 필수 / 허용 | 작성자가 해당 입력을 명시적으로 제외한 시각. |
| `excluded_by` | UUID / null | 필수 / 허용 | 해당 입력을 명시적으로 제외한 작성자의 ID. |
| `error` | [`Error`](#schema-Error) / null | 필수 / 허용 | 서버가 기록한 실제 확보 오류. error_code와 일치. |
| `role_id` | 문자열 | 선택 / 불허 | 고정 양식 버전에 연결된 입력 역할 ID. 검색 자동 연결 또는 사용자 선택 결과. |

<a id="schema-InputRoleMapping"></a>
#### 입력 역할별 자동 수집 설정 — `InputRoleMapping`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `role_id` | 문자열 | 필수 / 불허 | 고정 양식 버전에 정의된 안정 입력 역할 ID |
| `source_ids` | UUID 목록 | 필수 / 불허 | 업무/일정 기본 설정에 포함된 등록 출처 중 역할에 사용할 출처<br>- 최소 1개, 최대 20개<br>- 중복 금지 |
| `title_query` | 문자열 | 필수 / 불허 | 역할별 제목의 대소문자 무시 부분 일치 조건. 빈 문자열은 지정 출처 전체를 뜻한다. 최대 200자. |

일정은 이 값을 회차별 설정 snapshot에 고정한다. 수동 직접 입력과 라이브러리 선택은 `InputSelection.role_id`로 연결한다. 같은 role_id 매핑 중복, 권한 없는 source, 상위 설정에 포함되지 않은 source는 거절한다.

<a id="schema-InputRole"></a>
#### 양식 입력 역할 — `InputRole`

OpenAPI `TemplateDefinition.calculation_plan.input_roles`의 계약이다. 역할은 양식 작성자가 버전별로 정의한다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | 문자열 | 필수 / 불허 | 실행·계산·사용자 연결에 쓰는 안정 역할 ID |
| `display_name` | 문자열 | 선택 / 불허 | 선택 화면에 표시할 역할 이름. 생략 시 `id`를 표시한다. 존재할 때 기존 1~200자 제한을 적용한다. |
| `guidance` | 문자열 | 선택 / 불허 | 사용자가 역할에 연결할 자료에 대한 안내. 생략 시 안내 UI를 숨긴다. 존재할 때 기존 최대 2,000자 제한을 적용한다. |
| `formats` | 문자열 목록 | 필수 / 불허 | 허용 파일 형식 |
| `columns` | 객체 목록 | 필수 / 불허 | 허용 열과 값 형식. 각 열은 양식 버전의 고정된 열 정의를 따른다. |
| `key_columns` | 문자열 목록 | 필수 / 불허 | 같은 업무 레코드 중복 제거에 사용하는 키 열 |
| `time_column` | 문자열 / null | 필수 / 허용 | 시간 범위를 적용할 열. 지정하지 않으면 null |
| `timezone` | 문자열 | 필수 / 불허 | 시간 열 값의 해석 시간대 |
| `duplicate_policy` | 문자열(열거값) | 필수 / 불허 | 같은 역할 안의 동일 레코드 중복 처리 정책 |
| `required` | 참/거짓 | 필수 / 불허 | 이 양식 버전의 필수 여부. 양식 작성자만 정하며 계산 필수 의존성은 참이어야 한다. |

`formats`: `csv`, `json`, `jsonl`, `parquet`, `text_document`. `duplicate_policy`: `reject` 또는 `dedupe_identical`.

`InputRoleMapping`에는 필수 여부를 넣지 않는다. `display_name`·`guidance`는 입력 역할 ID와 별개이며 파일명과 일치할 필요가 없다. 두 필드가 생략되어도 안정 ID와 필수/선택 판정은 유지한다. 일반·계산형 양식 모두 역할 목록을 양식 버전에 고정한다.

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `source_kind` | `drive` | Google Drive |
| `source_kind` | `pc` | 브라우저 PC |
| `source_kind` | `direct` | 직접 입력 |
| `source_kind` | `recording` | 녹음 |
| `status` | `selected` | 실제 입력 대상으로 선택됨 |
| `status` | `acquiring` | 확보 중 |
| `status` | `valid` | 유효 입력 확보 |
| `status` | `failed` | 확보 실패 확정 |
| `status` | `excluded` | 사용자가 명시적으로 제외 |

<a id="schema-InputAction"></a>
#### 자료 재확보·제외 조작 — `InputAction`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `action` | 문자열(열거값) | 필수 / 불허 | 조치 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `action` | `retry` | 실패 단계 재시도 |
| `action` | `exclude` | 입력 제외 |

<a id="schema-SelectionClosed"></a>
#### 선택 범위 종료 — `SelectionClosed`

- 선택 범위 종료.
- 자동 탐색이 끝나고 실제 대상 목록이 확정되어야 생성 가능.
- `input_modes`는 입력 방식 선택이며 구조화 양식의 독립 필수 조건이 아니다. 역할 정의 양식은 `InputRole.required`와 전체 유효 입력 최소 1개로 준비를 판정한다. 선택한 방식에 자료가 없다는 안내만으로 필수 역할이 준비된 생성을 막지 않는다. 실제 선택한 녹음은 전사 완료가 필요하다. 역할 없는 기존 양식은 비제외 전체 선택 자료 준비 규칙을 유지한다.
- 선택 방식 0건은 범위 변경·자료 추가·방식 제외를 안내한다.
- 역할 보완으로 선택이 다시 열리면 저장된 후보를 재사용하며, 진행 중 수집이 없으면 새 탐색을 예약하지 않는다. 사용자가 다시 명시 완료해야 한다.
- 생성 Job 등록 전 입력 변경은 잠금 아래 종료·확정을 무효화하고 다시 검증.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `input_modes` | 문자열(열거값) 목록 | 필수 / 불허 | 녹음·자동 수집·직접 입력 선택 목록<br>- 중복 금지<br>- 최소 항목 수 1<br>- 최대 항목 수 3 |
| `excluded_input_ids` | UUID 목록 | 선택 / 불허 | 현재 실행의 유효·실패 입력, 중복 없이 최대 20개 |
| `excluded_recording_input_ids` | UUID 목록 | 선택 / 불허 | 녹음 입력만 중복 없이 최대 20개 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `input_modes` | `recording` | 녹음 |
| `input_modes` | `automatic` | 자동 수집 |
| `input_modes` | `direct` | 직접 입력 |

<a id="schema-Job"></a>
#### 서버 작업 상태 — `Job`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 영속 실행 작업(Job)의 고유 ID. |
| `kind` | 문자열 | 필수 / 불허 | Worker가 실행할 업무 작업의 종류. ERD jobs의 kind와 일치한다. |
| `target_id` | UUID | 필수 / 불허 | Job 종류별 실제 처리 대상 ID. 자원 접근 권한으로 직접 사용할 수 없다. |
| `status` | 문자열(열거값) | 필수 / 불허 | 서버 Job 실행 상태 |
| `attempt_count` | 32비트 정수 | 필수 / 불허 | 현재 복구 주기 내 실행 시도 횟수 |
| `next_attempt_at` | UTC 시각 / null | 필수 / 허용 | 다음 실행 시도 예정 시각 |
| `error_code` | 문자열 / null | 필수 / 허용 | 실패 원인 식별 코드 |
| `result_ref` | UUID / null | 필수 / 허용 | 작업 종류에 맞는 실제 결과 레코드 UUID. 결과 자원이 없으면 null. 증빙 규칙 판정 결과도 가능하며 증빙 원본 파일 참조는 아니다. |
| `error` | [`Error`](#schema-Error) / null | 필수 / 허용 | 공통 오류(외부 효과 확실성 포함). error_code와 일치. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | Worker 실행 대기 |
| `status` | `running` | 실행권 보유·처리 중 |
| `status` | `retry_wait` | 자동 재시도 대기 |
| `status` | `blocked` | 해결 대기 |
| `status` | `paused` | 일시 중단 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 확정 실패 |
| `status` | `unknown` | 외부 결과 불명확 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-JobRef"></a>
#### 서버 작업 식별 정보 — `JobRef`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `job_id` | UUID | 필수 / 불허 | 서버 작업 식별자 |
| `status` | 문자열(열거값) | 필수 / 불허 | 서버 작업 식별 정보의 처리 상태 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | 해당 대상 처리 대기 |
| `status` | `running` | Worker 실행권 보유·처리 중 |
| `status` | `retry_wait` | 안전 재시도 시각 대기 |
| `status` | `blocked` | 해결 대기 또는 실행 차단 |
| `status` | `paused` | 일시 중단 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 실패 확정 |
| `status` | `unknown` | 외부 처리 결과 불명확 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-UploadInput"></a>
#### 업로드 예약 입력 — `UploadInput`

- 업로드 예약 입력. target_id는 목적별 복구 또는 PC 명령 대상과 연결한다. input은 run_id/input_id 필수.
- 증빙 업로드 금지.
- 목적·대상 권한을 확인하고 원본을 만들기 전 용량을 예약한다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `purpose` | 문자열(열거값) | 필수 / 불허 | 입력 파일/복구용 백업/PC 읽기 결과. 증빙 업로드 금지 |
| `size_bytes` | 64비트 정수 | 필수 / 불허 | 파일 크기(바이트)<br>- 최솟값 0 |
| `sha256` | 문자열 | 선택 / 불허 | 파일 바이트의 SHA-256 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `filename` | 문자열 | 필수 / 불허 | 파일명<br>- 최소 길이 1<br>- 최대 길이 255 |
| `media_type` | 문자열 | 필수 / 불허 | 매체 유형 |
| `target_id` | UUID | 선택 / 불허 | 독립 증빙 판정자 식별자 |
| `run_id` | UUID | 선택 / 불허 | 입력 대상 작성 실행 |
| `input_id` | UUID | 선택 / 불허 | 선택 입력 자료 |
| `owner` | `OwnerRef` | 선택 / 불허 | 업로드 소유 주체 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `purpose` | `input` | 입력용 |
| `purpose` | `backup` | 복구용 백업 |
| `purpose` | `pc_result` | PC 조작 결과 |

**조건부 검증**

- `purpose` = `input` → 필수: `run_id`, `input_id`
- `purpose` = `pc_result` → 필수: `target_id`

<a id="schema-Upload"></a>
#### 소유자별 논리 용량 예약과 실제 업로드 상태 — `Upload`

- 소유자별 논리 용량 예약과 실제 업로드 상태.
- 임시 객체 키는 서버 내부 정보.
- 예약/확정/해제와 실제 참조를 트랜잭션 처리.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 용량 예약·업로드 작업의 고유 ID. |
| `status` | 문자열(열거값) | 필수 / 불허 | 소유자별 논리 용량 예약과 실제 업로드의 상태 |
| `reserved_bytes` | 64비트 정수 | 필수 / 불허 | 업로드를 위해 예약한 용량(바이트) |
| `actual_bytes` | 64비트 정수 / null | 필수 / 허용 | 실측 파일 바이트 수 |
| `sha256` | 문자열 / null | 필수 / 허용 | 파일 바이트의 SHA-256 해시<br>- 값: 정규식 `^[0-9a-f]{64}$` |
| `expires_at` | UTC 시각 | 필수 / 불허 | 업로드 용량 예약의 만료 시각. |
| `purpose` | 문자열(열거값) | 필수 / 불허 | 입력 파일/복구용 백업/PC 읽기 결과. 증빙 업로드 금지 |
| `run_id` | UUID / null | 필수 / 허용 | 파일을 입력으로 사용할 작성 실행 ID. |
| `input_id` | UUID / null | 필수 / 허용 | 파일을 연결할 실제 선택 입력 항목 ID. |
| `target_id` | UUID / null | 필수 / 허용 | 백업 재등록 또는 PC 명령 결과 등 업로드 목적에 해당하는 실제 대상 ID. |
| `filename` | 문자열 | 필수 / 불허 | 파일명 |
| `media_type` | 문자열 | 필수 / 불허 | 파일 매체 유형 |
| `declared_bytes` | 64비트 정수 | 필수 / 불허 | 신고 바이트 수<br>- 최솟값 0 |
| `owner` | `OwnerRef` | 선택 / 불허 | 업로드 소유 주체 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `reserved` | 용량 예약 완료 |
| `status` | `staged` | 바이트 검증 완료·아직 자료 참조에 연결되지 않음 |
| `status` | `committed` | 정식 확정 |
| `status` | `released` | 용량 예약 해제 |
| `status` | `expired` | 기한 만료 |
| `purpose` | `input` | 입력용 |
| `purpose` | `backup` | 복구용 백업 |
| `purpose` | `pc_result` | PC 조작 결과 |

<a id="schema-FileRef"></a>
#### 논리적 파일 참조 — `FileRef`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 논리적 파일 참조의 고유 ID. |
| `filename` | 문자열 | 필수 / 불허 | 파일명 |
| `size_bytes` | 64비트 정수 | 필수 / 불허 | 파일 크기(바이트) |
| `sha256` | 문자열 | 필수 / 불허 | 파일 바이트의 SHA-256 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `media_type` | 문자열 | 필수 / 불허 | 매체 유형 |
| `expires_at` | UTC 시각 | 필수 / 불허 | 해당 기록의 만료 시각 |

<a id="schema-Document"></a>
#### 원본 문서 — `Document`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 원본 문서의 고유 ID. |
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `latest_version_id` | UUID / null | 필수 / 허용 | 최신 원본 버전 식별자 |
| `tracked` | 참/거짓 | 필수 / 불허 | 변경 감지 대상 지정 여부 |
| `tracking_reason` | 문자열 / null | 필수 / 허용 | 읽기 전용. `pc_offline`은 PC 미접속, `permission_required`는 원본 권한 부족, `integration_disconnected`는 연동 해제, `cannot_verify`는 그 밖의 검사 실패·결과 미확정이다. 추적을 껐거나 알려진 제한이 없거나 공유받은 문서이면 `null`. |
| `last_successful_check_at` | UTC 시각 / null | 필수 / 허용 | 읽기 전용. 서버가 이 원본의 변경 여부를 마지막으로 확인한 시각. 내용이 같아도 성공하면 갱신하고, 실패·결과 미확정·미접속이면 직전 값을 유지한다. 성공 기록이 없거나 공유받은 문서이면 `null`. |
| `source_id` | UUID / null | 필수 / 허용 | 자료 출처 식별자 |
| `classification` | `ClassificationSummary` | 필수 / 불허 | 문서 기밀 등급 |
| `change_impacts` | object 목록 | 선택 / 불허 | 원본 변경의 보고서별 영향 |
| `copy_to_company_allowed` | boolean | 선택 / 불허 | 회사 복사 허용 여부 |

<a id="schema-DocumentVersion"></a>
#### 원본 버전 — `DocumentVersion`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 원본 버전의 고유 ID. |
| `document_id` | UUID | 필수 / 불허 | 원본 문서 식별자 |
| `version_no` | 32비트 정수 | 필수 / 불허 | 내부 정식 버전 번호 |
| `file` | [`FileRef`](#schema-FileRef) / null | 필수 / 허용 | 유효 원본 버전 이력의 파일 참조. 파일 자체가 삭제·만료 또는 권한 회수되어 접근할 수 없으면 null. 복원·다운로드는 실제 유효 참조가 있어야 한다. |
| `parent_version_id` | UUID / null | 필수 / 허용 | 이전(부모) 원본 버전 식별자 |
| `expires_at` | UTC 시각 | 필수 / 불허 | 해당 기록의 만료 시각 |

<a id="schema-TrackInput"></a>
#### 중요 원본 추적 설정 — `TrackInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `tracked` | 참/거짓 | 필수 / 불허 | 변경 감지 대상 지정 여부 |

<a id="schema-VersionDiff"></a>
#### 버전 비교 결과 — `VersionDiff`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `left_id` | UUID | 필수 / 불허 | 비교 기준 버전 식별자 |
| `right_id` | UUID | 필수 / 불허 | 비교 대상 버전 식별자 |
| `mode` | 문자열(열거값) | 필수 / 불허 | 방식 |
| `changes` | [`DiffItem`](#schema-DiffItem) 목록 | 필수 / 불허 | 변경 내용 |
| `limitation` | 문자열 | 선택 / 불허 | 제한 사항 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `mode` | `section` | 보고서 항목 단위 비교 |
| `mode` | `sentence` | 문장 단위 비교 |
| `mode` | `paragraph` | 문단 단위 비교 |
| `mode` | `line` | 줄 단위 비교 |
| `mode` | `metadata` | 파일 정보 비교 |

<a id="schema-DiffItem"></a>
#### 개별 변경 항목 — `DiffItem`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `kind` | 문자열(열거값) | 필수 / 불허 | 개별 변경 항목에서 구분하는 종류 |
| `item_id` | 문자열 | 필수 / 불허 | 항목 식별자 |
| `before` | 문자열 | 선택 / 불허 | 변경 전 |
| `after` | 문자열 | 선택 / 불허 | 변경 후 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `added` | 추가됨 |
| `kind` | `removed` | 삭제됨 |
| `kind` | `modified` | 수정됨 |
| `kind` | `moved` | 순서 이동 |

<a id="schema-RestoreInput"></a>
#### 과거 버전 내부 복원 입력 — `RestoreInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `source_version_id` | UUID | 필수 / 불허 | 원본 자료 버전 식별자 |
| `expected_latest_id` | UUID / null | 필수 / 허용 | 요청자가 알고 있는 최신 버전 식별자 |

<a id="schema-RecordingInput"></a>
#### 녹음 시작 입력 — `RecordingInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `initial_classification` | 문자열(L1/L2/L3) | 필수 / 불허 | 사용자가 녹음 시작 전에 지정하는 최초 기밀 등급. 전사 결과는 녹음 등급과 모든 제한을 상속한다. |
| `device_id` | UUID | 필수 / 불허 | 기기 식별자 |
| `mode` | 문자열(열거값) | 필수 / 불허 | 방식 |
| `codec` | 문자열 | 필수 / 불허 | 음성 인코딩 방식 |
| `container` | 문자열 | 필수 / 불허 | 파일 컨테이너 형식 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `mode` | `personal` | 개인 녹음 |
| `mode` | `meeting` | 회의 녹음 |

<a id="schema-Recording"></a>
#### 녹음 상태 — `Recording`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `classification` | [`ClassificationSummary`](#schema-ClassificationSummary) | 필수 / 불허 | 녹음의 현재·유효 등급과 정책 상태 |
| `id` | UUID | 필수 / 불허 | 녹음의 고유 ID. |
| `status` | 문자열(열거값) | 필수 / 불허 | 녹음의 상태 |
| `received_sequences` | 32비트 정수 목록 | 필수 / 불허 | 서버가 수신을 확인한 녹음 조각 순번 목록 |
| `missing_ranges` | [`Range`](#schema-Range) 목록 | 필수 / 불허 | 누락된 녹음 시간 또는 조각 범위 |
| `codec` | 문자열 | 필수 / 불허 | 음성 인코딩 방식 |
| `container` | 문자열 | 필수 / 불허 | 파일 컨테이너 형식 |
| `duration_ms` | 64비트 정수 | 필수 / 불허 | 지속 시간(밀리초) |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `recording` | 녹음 |
| `status` | `uploading` | 파일 전송 중 |
| `status` | `ready` | 전사 가능한 음성 확보 |
| `status` | `interrupted` | 녹음 중단 |
| `status` | `failed` | 실패 확정 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-Range"></a>
#### 시간 또는 조각 범위 — `Range`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `start` | 32비트 정수 | 필수 / 불허 | 시작 |
| `end` | 32비트 정수 | 필수 / 불허 | 종료 |

<a id="schema-ChunkInput"></a>
#### 녹음 조각 전송 입력 — `ChunkInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `chunk_key` | 문자열 | 필수 / 불허 | 동일 녹음 조각 중복 방지 키 |
| `seq` | 32비트 정수 | 필수 / 불허 | 녹음 조각 순번<br>- 최솟값 0 |
| `offset_ms` | 64비트 정수 | 필수 / 불허 | 녹음 시작 기준 조각 시작 위치(밀리초)<br>- 최솟값 0 |
| `duration_ms` | 64비트 정수 | 필수 / 불허 | 지속 시간(밀리초)<br>- 최솟값 0 |
| `sha256` | 문자열 | 필수 / 불허 | 파일 바이트의 SHA-256 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `file` | 파일 바이트 | 필수 / 불허 | 파일 |

<a id="schema-FinishRecording"></a>
#### 녹음 종료 입력 — `FinishRecording`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_chunk_count` | 32비트 정수 | 필수 / 불허 | 예상 녹음 조각 개수<br>- 최솟값 0 |
| `duration_ms` | 64비트 정수 | 필수 / 불허 | 지속 시간(밀리초)<br>- 최솟값 0<br>- 최댓값 7200000 |

<a id="schema-Transcript"></a>
#### 읽기 전용 전사 결과 — `Transcript`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `classification` | [`ClassificationSummary`](#schema-ClassificationSummary) | 필수 / 불허 | 원본 녹음에서 상속한 현재·유효 등급과 정책 상태 |
| `id` | UUID | 필수 / 불허 | 읽기 전용 전사 결과의 고유 ID. |
| `status` | 문자열(열거값) | 필수 / 불허 | 읽기 전용 전사 결과의 처리 상태 |
| `raw_text` | 문자열 / null | 필수 / 허용 | 읽기 전용 전사 원문 |
| `corrected_text` | 문자열 / null | 필수 / 허용 | 읽기 전용 자동 보정 전사 |
| `segments` | [`TranscriptSegment`](#schema-TranscriptSegment) 목록 | 필수 / 불허 | 발화 시간 구간 목록 |
| `dictionary_version_id` | UUID / null | 필수 / 허용 | 팀 단어집 버전 식별자 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | 해당 대상 처리 대기 |
| `status` | `processing` | 전사 처리 중 |
| `status` | `ready` | 읽기 전용 전사 결과 확보 |
| `status` | `failed` | 실패 확정 |

<a id="schema-TranscriptSegment"></a>
#### 발화 시간 구간의 전사 — `TranscriptSegment`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `start_ms` | 64비트 정수 | 필수 / 불허 | 녹음 시작 기준 발화 시작 시점(밀리초) |
| `end_ms` | 64비트 정수 | 필수 / 불허 | 녹음 시작 기준 발화 종료 시점(밀리초) |
| `raw_text` | 문자열 | 필수 / 불허 | 읽기 전용 전사 원문 |
| `corrected_text` | 문자열 | 필수 / 불허 | 읽기 전용 자동 보정 전사 |

<a id="schema-PcCommand"></a>
#### PC 파일 조작 요청 — `PcCommand`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | PC 파일 조작 요청의 고유 ID. |
| `job_id` | UUID | 필수 / 불허 | 서버 작업 식별자 |
| `source_id` | UUID | 필수 / 불허 | 자료 출처 식별자 |
| `action` | 문자열(열거값) | 필수 / 불허 | 조치 |
| `status` | 문자열(열거값) | 필수 / 불허 | PC 파일 조작 요청의 처리 상태 |
| `target` | 객체 | 필수 / 불허 | 조작·처리 대상 정보 |
| `claim_until` | UTC 시각 / null | 필수 / 허용 | PC 조작 실행권 만료 시각 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `action` | `list` | 파일 목록 조회 |
| `action` | `read` | 파일 읽기 |
| `action` | `check` | 파일 확인 조작 |
| `action` | `write` | 파일 쓰기 |
| `status` | `pending` | PC 브라우저 조작 대기 |
| `status` | `claimed` | PC 조작 실행권 획득 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 실패 확정 |
| `status` | `unknown` | 외부 처리 결과 불명확 |
| `status` | `expired` | 기한 만료 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-PcClaim"></a>
#### PC 조작 실행권 요청 — `PcClaim`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `device_id` | UUID | 필수 / 불허 | 기기 식별자 |

<a id="schema-PcClaimResult"></a>
#### PC 조작 실행권 획득 결과 — `PcClaimResult`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `command` | [`PcCommand`](#schema-PcCommand) | 필수 / 불허 | 조작 요청 |
| `claim_token` | 문자열 | 필수 / 불허 | 브라우저 PC 조작 실행권 증명 토큰 |

<a id="schema-PcResult"></a>
#### PC 조작 처리 결과 — `PcResult`

- PC 조작 처리 결과.
- 인증된 활성 기기에서 수행한 실제 결과. files의 외부 파일 식별자/해시, 필요한 upload_ids를 함께 전달한다.
- 권한 거절이나 결과 불명확을 성공으로 반환하지 않는다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `device_id` | UUID | 필수 / 불허 | 기기 식별자 |
| `claim_token` | 문자열 | 필수 / 불허 | 브라우저 PC 조작 실행권 증명 토큰 |
| `outcome` | 문자열(열거값) | 필수 / 불허 | 처리 결과 |
| `error_code` | 문자열 | 선택 / 불허 | 실패 원인 식별 코드 |
| `files` | [`PcFile`](#schema-PcFile) 목록 | 선택 / 불허 | 파일 목록 |
| `upload_ids` | UUID 목록 | 선택 / 불허 | 업로드 식별자 목록 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `outcome` | `succeeded` | 작업 성공 확정 |
| `outcome` | `failed` | 실패 확정 |
| `outcome` | `unknown` | 외부 처리 결과 불명확 |

<a id="schema-PcFile"></a>
#### PC 파일 정보 — `PcFile`

- PC 파일 정보.
- 기기 내 권한 폴더에 상대적인 참조.
- 절대 경로 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `relative_locator` | 문자열 | 필수 / 불허 | 기기에 등록한 폴더 기준 상대 위치 |
| `filename` | 문자열 | 필수 / 불허 | 파일명 |
| `size_bytes` | 64비트 정수 | 필수 / 불허 | 파일 크기(바이트) |
| `modified_at` | UTC 시각 | 필수 / 불허 | 변경 시각 |
| `sha256` | 문자열 | 선택 / 불허 | 파일 바이트의 SHA-256 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `external_id` | 문자열 | 선택 / 불허 | 외부 파일·자원 식별자 |

<a id="schema-SourceRef"></a>
#### 보고서 근거 참조 — `SourceRef`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `kind` | 문자열(열거값) | 필수 / 불허 | 보고서 근거 참조에서 구분하는 종류 |
| `version_id` | UUID | 필수 / 불허 | 버전 식별자 |
| `extraction_version` | 문자열 | 선택 / 불허 | 본문 추출 결과의 버전 |
| `locator` | 문자열 | 필수 / 불허 | 원문 내부 페이지·문단·표 셀·발화 시간 위치. Drive/PC 저장 경로 아님.<br>- 최소 길이 1<br>- 최대 길이 2048 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `document` | 원본 문서 |
| `kind` | `transcript` | 읽기 전용 전사 |

### 4.4 보고서·편집·검토

| 데이터 계약 | 스키마명 |
|---|---|
| [보고서 항목](#schema-ReportSection) | `ReportSection` |
| [초안·편집용 후속 업무](#schema-Followup) | `Followup` |
| [생성 및 편집용 보고서 JSON](#schema-ReportBody) | `ReportBody` |
| [전달 및 저장 구성](#schema-DeliveryConfig) | `DeliveryConfig` |
| [보고서 정식 버전](#schema-Revision) | `Revision` |
| [보고서 정보](#schema-Report) | `Report` |
| [편집 시작 요청](#schema-EditStart) | `EditStart` |
| [편집 상태 및 임시 저장본](#schema-EditSession) | `EditSession` |
| [미확정 편집 내용](#schema-EditDraft) | `EditDraft` |
| [임시 편집 내용 저장 요청](#schema-DraftInput) | `DraftInput` |
| [정식 버전 확정 요청](#schema-DraftCommit) | `DraftCommit` |
| [승인 선행 후 작성자 선택](#schema-EditChoice) | `EditChoice` |
| [편집 중 신호 갱신 요청](#schema-EditHeartbeat) | `EditHeartbeat` |
| [보고서 검수 요청](#schema-CheckInput) | `CheckInput` |
| [AI 보고서 검수 결과](#schema-ReportCheck) | `ReportCheck` |
| [AI 검수 후보와 근거](#schema-Finding) | `Finding` |
| [독립 검토자 배정 요청](#schema-ReviewerInput) | `ReviewerInput` |
| [실제 준비된 동일 Revision의 출력 ID 및 구성 고정](#schema-ReviewCreate) | `ReviewCreate` |
| [배정된 검토 상세](#schema-ReviewDetail) | `ReviewDetail` |
| [민감 경고 확인 상태](#schema-SensitiveWarningAcknowledgement) | `SensitiveWarningAcknowledgement` |
| [민감 경고 건수](#schema-SensitiveWarningCount) | `SensitiveWarningCount` |
| [민감 경고 확인 요청](#schema-SensitiveWarningAcknowledgementInput) | `SensitiveWarningAcknowledgementInput` |
| [독립 보고서 승인](#schema-ReviewApprove) | `ReviewApprove` |
| [독립 보고서 반려](#schema-ReviewReject) | `ReviewReject` |
| [대상별 출력 파일](#schema-Output) | `Output` |
| [출력 준비 요청](#schema-OutputRequest) | `OutputRequest` |
| [승인 식별 정보](#schema-Approval) | `Approval` |

<a id="schema-ReportSection"></a>
#### 보고서 항목 — `ReportSection`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | 문자열 | 필수 / 불허 | 보고서 항목의 고유 ID. |
| `order` | 32비트 정수 | 필수 / 불허 | 순서 |
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `text` | 문자열 | 필수 / 불허 | 텍스트 |
| `source_refs` | [`SourceRef`](#schema-SourceRef) 목록 | 필수 / 불허 | 원본 문서·전사 등 근거 참조 목록 |
| `tables` | object 목록 (최대 20) | 선택 / 불허 | 항목 내 표 |

<a id="schema-Followup"></a>
#### 초안·편집용 후속 업무 — `Followup`

- 초안·편집용 후속 업무.
- 미확정 값은 null과 후보/근거로 표현.
- 승인 전 실제 가입 담당자, 필수 기한·조건, 판정자 조건과 권한을 서버에서 확정한다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `action_key` | 문자열 | 필수 / 불허 | 승인 보고서에 고정한 후속 조치 식별 키 |
| `description` | 문자열 | 필수 / 불허 | 설명 |
| `assignee_id` | UUID / null | 필수 / 허용 | 작성자가 선택하고 서버가 확인. 미확정은 null. AI는 임의 UUID를 만들지 않음. |
| `deadline_at` | UTC 시각 / null | 필수 / 허용 | 마감 시각 |
| `conditions` | [`EvidenceCondition`](#schema-EvidenceCondition) / null | 필수 / 허용 | 확정 증빙 조건. 미확정은 null. |
| `judge_id` | UUID / null | 필수 / 허용 | 독립 증빙 판정자 식별자 |
| `assignee_candidates` | 문자열 목록 | 선택 / 불허 | 미확정 이름 후보<br>- 최대 항목 수 20<br>- 항목: 최대 길이 200 |
| `deadline_candidate` | 문자열 / null | 선택 / 허용 | AI가 제안한 기한 후보. 확정 기한이 아니다.<br>- 값: 최대 길이 300 |
| `condition_candidate` | 문자열 / null | 선택 / 허용 | AI가 제안한 증빙 조건 후보. 승인 전 확정 조건과 구분한다.<br>- 값: 최대 길이 2000 |
| `source_refs` | [`SourceRef`](#schema-SourceRef) 목록 | 선택 / 불허 | 후속 업무 후보의 원문 근거<br>- 최대 항목 수 100 |

<a id="schema-ReportBody"></a>
#### 생성 및 편집용 보고서 JSON — `ReportBody`

- 생성 및 편집용 보고서 JSON.
- 필수 양식/실제 후속 실행의 미확정 값은 승인 전 해소.
- 양식별 데이터 타입·필수 항목은 업무 시작 시 고정한 MVP 양식 버전의 JSON Schema에서 검증한다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `sections` | [`ReportSection`](#schema-ReportSection) 목록 | 필수 / 불허 | 보고서 항목 목록 |
| `followups` | [`Followup`](#schema-Followup) 목록 | 필수 / 불허 | 후속 업무 목록 |

<a id="schema-DeliveryConfig"></a>
#### 전달 및 저장 구성 — `DeliveryConfig`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `recipients` | [`RecipientInput`](#schema-RecipientInput) 목록 | 필수 / 불허 | 수신 대상 목록 |
| `attachment_ref_ids` | UUID 목록 | 필수 / 불허 | 전달 대상 첨부 파일 참조 식별자 목록 |
| `output_format` | 문자열(열거값) | 필수 / 불허 | 보고서 출력 형식(현재 PDF) |
| `output_source_ids` | UUID 목록 | 필수 / 불허 | 외부 저장에 사용하는 위치 식별자 목록 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `output_format` | `pdf` | PDF 파일 |

<a id="schema-Revision"></a>
#### 보고서 정식 버전 — `Revision`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 보고서 정식 버전의 고유 ID. |
| `report_id` | UUID | 필수 / 불허 | 보고서 식별자 |
| `version_no` | 32비트 정수 | 필수 / 불허 | 내부 정식 버전 번호 |
| `display_label` | 문자열 / null | 필수 / 허용 | 사용자에게 표시하는 버전 표기 |
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `body` | `LegacyReportBody` 또는 `TemplateDataV2` 또는 null | 필수 / 허용 | `projected`이면 null이며 `document`가 필요하다. `template_data_v2`이면 `editor`이며 `actor_scope`, `template_id`, `completion_policy`, `access_mode`, `document`가 필요하다. |
| `delivery_config` | [`DeliveryConfig`](#schema-DeliveryConfig) | 필수 / 불허 | 수신·참조·첨부·출력·저장 구성 |
| `parent_revision_id` | UUID / null | 필수 / 허용 | 이전(부모) 정식 버전 식별자 |
| `expires_at` | UTC 시각 | 필수 / 불허 | 해당 기록의 만료 시각 |
| `actor_scope` | `ActorScope` | 선택 / 불허 | 버전 작성 주체 범위 |
| `template_id` | uuid | 선택 / 허용 | 양식 식별자 |
| `completion_policy` | `CompletionPolicy` | 선택 / 불허 | 버전 완료 정책 |
| `access_mode` | `editor` 또는 `projected` | 선택 / 불허 | 본문 열람 방식 |
| `document` | `BoundDocument` | 선택 / 허용 | 권한에 맞춘 문서. 투영 또는 V2 본문이면 null 불가 |
| `recalculation_blocked_reason` | `source_unavailable` | 선택 / 불허 | 재계산 차단 사유 |

<a id="schema-Report"></a>
#### 보고서 정보 — `Report`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 보고서 정보의 고유 ID. |
| `workflow_id` | UUID | 필수 / 불허 | 업무 식별자 |
| `latest_revision_id` | UUID / null | 필수 / 허용 | 최신 유효 정식 버전 식별자 |
| `current_revision` | [`Revision`](#schema-Revision) / null | 필수 / 허용 | 현재 최신 정식 버전 정보 |
| `recipient_nicknames` | 객체 목록 | 선택 / 불허 | 현재 전달 대상별 필수 문자열 `email`(이메일), `nickname` |
| `state_version` | 64비트 정수 | 필수 / 불허 | 사용자에게 보이는 확정 상태 변경 번호 |
| `reviewer_assignment` | [`ReviewerAssignment`](#schema-ReviewerAssignment) / null | 필수 / 허용 | 업무별 독립 보고서 검토자 배정 |
| `classification` | `ClassificationSummary` | 필수 / 불허 | 보고서 기밀 등급 |

<a id="schema-EditStart"></a>
#### 편집 시작 요청 — `EditStart`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |
| `observed_review_id` | UUID / null | 필수 / 허용 | 작성자가 마지막으로 확인한 검토 요청 식별자 |
| `observed_approval_id` | UUID / null | 필수 / 허용 | 작성자가 마지막으로 확인한 승인 식별자 |

<a id="schema-EditSession"></a>
#### 편집 상태 및 임시 저장본 — `EditSession`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 편집 상태 및 임시 저장본의 고유 ID. |
| `report_id` | UUID | 필수 / 불허 | 보고서 식별자 |
| `base_revision_id` | UUID | 필수 / 불허 | 편집의 기준 정식 버전 식별자 |
| `status` | 문자열(열거값) | 필수 / 불허 | 편집 상태 및 임시 저장본의 처리 상태 |
| `draft_version` | 64비트 정수 | 필수 / 불허 | 미확정 편집 내용의 변경 번호 |
| `dirty` | 참/거짓 | 필수 / 불허 | 서버가 확인한 미확정 변경 존재 여부 |
| `heartbeat_expires_at` | UTC 시각 / null | 필수 / 허용 | 편집 중 신호 만료 시각 |
| `approval_conflict_id` | UUID / null | 필수 / 허용 | 편집보다 먼저 확정된 승인 식별자 |
| `draft` | [`EditDraft`](#schema-EditDraft) / null | 필수 / 허용 | 임시 편집 내용 |
| `document` | `BoundDocument` | 선택 / 허용 | 편집 문서 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `editing` | 편집 중 |
| `status` | `awaiting_choice` | 승인 선행 후 작성자 선택 대기 |
| `status` | `waiting_slot` | 활성 업무 슬롯 확보 대기 |
| `status` | `committed` | 정식 확정 |
| `status` | `cancelled` | 취소됨 |
| `status` | `expired` | 기한 만료 |

<a id="schema-EditDraft"></a>
#### 미확정 편집 내용 — `EditDraft`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `body` | `LegacyReportBody` 또는 `EditableBodyV2` | 필수 / 불허 | `EditDraft`는 `LegacyEditDraft`와 `EditDraftV2` 중 하나다. 각 분기에 맞는 편집 본문을 사용한다. |
| `delivery_config` | [`DeliveryConfig`](#schema-DeliveryConfig) | 필수 / 불허 | 수신·참조·첨부·출력·저장 구성 |

<a id="schema-DraftInput"></a>
#### 임시 편집 내용 저장 요청 — `DraftInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |
| `expected_draft_version` | 64비트 정수 | 필수 / 불허 | 요청자가 알고 있는 편집 내용 변경 번호 |
| `draft` | [`EditDraft`](#schema-EditDraft) | 필수 / 불허 | 임시 편집 내용 |

<a id="schema-DraftCommit"></a>
#### 정식 버전 확정 요청 — `DraftCommit`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |
| `expected_draft_version` | 64비트 정수 | 필수 / 불허 | 요청자가 알고 있는 편집 내용 변경 번호 |

<a id="schema-EditChoice"></a>
#### 승인 선행 후 작성자 선택 — `EditChoice`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `choice` | 문자열(열거값) | 필수 / 불허 | 선택 |
| `expected_draft_version` | 64비트 정수 | 필수 / 불허 | 요청자가 알고 있는 편집 내용 변경 번호 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `choice` | `continue` | 계속 작성 |
| `choice` | `stop` | 해당 수정만 종료 |

<a id="schema-EditHeartbeat"></a>
#### 편집 중 신호 갱신 요청 — `EditHeartbeat`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |
| `expected_draft_version` | 64비트 정수 | 필수 / 불허 | 요청자가 알고 있는 편집 내용 변경 번호 |

<a id="schema-CheckInput"></a>
#### 보고서 검수 요청 — `CheckInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `edit_session_id` | UUID | 선택 / 불허 | 편집 세션 식별자 |
| `expected_draft_version` | 64비트 정수 | 선택 / 불허 | 요청자가 알고 있는 편집 내용 변경 번호 |
| `section_ids` | 문자열 목록 | 필수 / 불허 | 보고서 항목 식별자 목록 |

<a id="schema-ReportCheck"></a>
#### AI 보고서 검수 결과 — `ReportCheck`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | AI 보고서 검수 결과의 고유 ID. |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `kind` | 문자열(열거값) | 필수 / 불허 | 검수 작업 구분 |
| `status` | 문자열(열거값) | 필수 / 불허 | AI 보고서 검수 결과의 처리 상태 |
| `findings` | [`Finding`](#schema-Finding) 목록 | 필수 / 불허 | 검수 후보와 근거 |
| `edit_session_id` | uuid | 선택 / 불허 | 검사한 편집 세션 |
| `draft_version` | integer (0 이상) | 선택 / 불허 | 검사한 초안 버전 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `initial` | 최초 AI 검수 |
| `kind` | `recheck` | 수정 후 AI 재검수 |
| `status` | `pending` | AI 검수 대기 |
| `status` | `running` | Worker 실행권 보유·처리 중 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 실패 확정 |
| `status` | `paused` | 일시 중단 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-Finding"></a>
#### AI 검수 후보·안전 경고와 근거 — `Finding`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `section_id` | 문자열 | 필수 / 불허 | 보고서 항목 식별자 |
| `kind` | 문자열(열거값) | 필수 / 불허 | AI 검수 후보 또는 서버 안전 경고 종류 |
| `message` | 문자열 | 필수 / 불허 | 안전하게 표시할 메시지 |
| `source_refs` | [`SourceRef`](#schema-SourceRef) 목록 | 필수 / 불허 | 원본 문서·전사 등 근거 참조 목록 |
| `field_id` | `Key` | 선택 / 허용 | 검사 대상 필드 |
| `row_id` | `Key` | 선택 / 허용 | 검사 대상 행 |
| `column_id` | `Key` | 선택 / 허용 | 검사 대상 열 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `kind` | `duplicate` | 중복 후보 |
| `kind` | `missing` | AI 누락 후보 |
| `kind` | `contradiction` | 모순 후보 |
| `kind` | `uncertain` | AI 불확실 정보 후보 |
| `kind` | `link_warning` | 원문 근거 또는 허용 정책 확인이 필요한 외부 링크 |
| `kind` | `instruction_warning` | 원문 AI 지시 인용 |

<a id="schema-ReviewerInput"></a>
#### 독립 검토자 배정 요청 — `ReviewerInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `reviewer_id` | UUID | 필수 / 불허 | 업무별 독립 보고서 검토자 식별자 |
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |

<a id="schema-ReviewCreate"></a>
#### 실제 준비된 동일 Revision의 출력 ID 및 구성 고정 — `ReviewCreate`

- 실제 준비된 동일 Revision의 출력 ID 및 구성 고정.
- 서버 계산 해시를 저장.
- 승인 시 새 PDF 교체 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |
| `output_ids` | UUID 목록 | 필수 / 불허 | 출력 식별자 목록<br>- 최소 항목 수 1<br>- 중복 금지 |

<a id="schema-ReviewDetail"></a>
#### 배정된 검토 상세 — `ReviewDetail`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `review` | [`ReviewSummary`](#schema-ReviewSummary) | 필수 / 불허 | 검토 |
| `revision` | [`Revision`](#schema-Revision) | 필수 / 불허 | 정식 버전 |
| `findings` | [`Finding`](#schema-Finding) 목록 | 필수 / 불허 | AI 검수 후보와 현재 정식 버전에 대해 계산한 서버 안전 경고. 안전 경고는 AI 검수 작업 성공 여부와 무관하게 제공한다. |
| `permitted_attachments` | [`FileRef`](#schema-FileRef) 목록 | 필수 / 불허 | 현재 사용자에게 열람을 허용한 첨부 목록 |
| `outputs` | [`Output`](#schema-Output) 목록 | 필수 / 불허 | 출력 파일 목록 |
| `can_approve` | 참/거짓 | 필수 / 불허 | 현재 승인 가능 여부 |
| `can_reject` | 참/거짓 | 필수 / 불허 | 현재 반려 가능 여부 |
| `blocking_codes` | 문자열 목록 | 필수 / 불허 | 승인을 막는 원인 코드 목록 |
| `sensitive_warning_acknowledgement` | [`SensitiveWarningAcknowledgement`](#schema-SensitiveWarningAcknowledgement) | 필수 / 불허 | 현재 Revision의 안전한 WARN 요약, 확인 상태 및 호출자별 확인 가능 여부 |

<a id="schema-SensitiveWarningAcknowledgement"></a>
#### 민감 경고 확인 상태 — `SensitiveWarningAcknowledgement`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `status` | 문자열(열거값) | 필수 / 불허 | `not_required`(현재 WARN 없음), `required`(현재 WARN 확인 필요·유효 확인 없음), `acknowledged`(현재 배정·Revision·경고 집합과 일치하는 확인 존재) |
| `can_acknowledge` | 참/거짓 | 필수 / 불허 | 상태가 `required`이고 현재 배정 검토자·열람 권한·첫 전달 전·BLOCK 부재가 유효할 때만 참. `not_required`·`acknowledged`는 거짓이며 서버가 계산 |
| `revision_id` | UUID | 필수 / 불허 | 확인 대상 정식 Revision |
| `warning_set_digest` | SHA-256 문자열 / null | 필수 / 허용 | 경고 종류·건수와 `rule_version`의 서버 계산 해시. WARN이 없으면 null. 정규식 `^[0-9a-f]{64}$` |
| `warning_summary` | [`SensitiveWarningCount`](#schema-SensitiveWarningCount) 목록 | 필수 / 불허 | 사전 정의된 안전한 경고 종류와 건수만 제공. 원문 값·발췌·메시지·근거 참조·민감 문맥 제외 |
| `rule_version` | 문자열 | 필수 / 불허 | 현재 Revision의 안전 검사 규칙 버전 |
| `acknowledged_by` | UUID / null | 필수 / 허용 | 현재 유효한 확인을 기록한 배정 검토자. 유효 확인이 없으면 null |
| `acknowledged_at` | UTC 시각 / null | 필수 / 허용 | 현재 유효한 확인 시각. 유효 확인이 없으면 null |

`acknowledged`는 현재 배정 검토자·현재 권한·Revision·Digest·규칙 버전이 모두 일치하는 경우에만 반환한다. 재배정이나 권한 회수 후에는 기존 기록이 감사 이력으로 남더라도 유효 확인으로 인정하지 않는다.

<a id="schema-SensitiveWarningCount"></a>
#### 민감 경고 건수 — `SensitiveWarningCount`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `kind` | 문자열 | 필수 / 불허 | 서버가 허용한 안전 경고 종류 코드 |
| `count` | 정수 | 필수 / 불허 | 해당 종류의 경고 수. 1 이상 |

<a id="schema-SensitiveWarningAcknowledgementInput"></a>
#### 민감 경고 확인 요청 — `SensitiveWarningAcknowledgementInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 확인한 정식 Revision |
| `expected_warning_set_digest` | SHA-256 문자열 | 필수 / 불허 | 검토 상세에서 받은 현재 WARN 종류·건수·규칙 버전의 서버 계산 해시. 정규식 `^[0-9a-f]{64}$` |

<a id="schema-ReviewApprove"></a>
#### 독립 보고서 승인 — `ReviewApprove`

- 독립 보고서 승인.
- 예상 버전 및 검토 시 고정 구성 일치 필수.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 예상 정식 버전 |
| `expected_config_digest` | 문자열 | 필수 / 불허 | 검토 중 확인한 고정 구성 해시<br>- 정규식 `^[0-9a-f]{64}$` |

<a id="schema-ReviewReject"></a>
#### 독립 보고서 반려 — `ReviewReject`

- 독립 보고서 반려.
- 대상 버전 항목과 사유 필수.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 예상 정식 버전 |
| `reason` | 문자열 | 필수 / 불허 | 반려 사유<br>- 최소 길이 1<br>- 최대 길이 4000 |
| `section_ids` | 문자열 목록 | 필수 / 불허 | 반려 항목<br>- 최소 항목 수 1<br>- 중복 금지<br>- 항목: 최소 길이 1 |

<a id="schema-Output"></a>
#### 대상별 출력 파일 — `Output`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 대상별 출력 파일의 고유 ID. |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `audience_key` | 문자열 | 필수 / 불허 | 동일 공개 범위·수신자 가시성 그룹 식별 키 |
| `config_digest` | 문자열 | 필수 / 불허 | 대상별 출력 구성의 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `file` | [`FileRef`](#schema-FileRef) / null | 필수 / 허용 | 유효 출력 이력의 파일 참조. 삭제·만료·권한 회수된 출력 파일은 null. 검토·승인·발송에는 실제 유효 고정 바이트가 필요하다. |
| `author_name` | 문자열 | 필수 / 불허 | PDF에 표시할 인증된 작성자 이름 |
| `purpose` | `review` 또는 `personal_export` | 선택 / 불허 | 출력 용도 |
| `render_spec_digest` | 소문자 16진수 64자리 | 선택 / 허용 | 렌더링 명세 해시 |
| `document_digest` | 소문자 16진수 64자리 | 선택 / 허용 | 문서 해시 |

<a id="schema-OutputRequest"></a>
#### 출력 준비 요청 — `OutputRequest`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `expected_revision_id` | UUID | 필수 / 불허 | 요청자가 알고 있는 정식 버전 식별자 |
| `purpose` | `review` 또는 `personal_export` | 선택 / 불허 | 요청 용도 |

<a id="schema-Approval"></a>
#### 승인 식별 정보 — `Approval`

- 승인 식별 정보.
- 서버 내부 스냅샷은 ConfirmedReportBody의 확정 데이터를 사용하며 권한 없는 클라이언트에 전체 스냅샷을 반환하지 않는다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 승인 식별 정보의 고유 ID. |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `approved_at` | UTC 시각 | 필수 / 불허 | 승인 확정 시각 |
| `reviewer_id` | UUID / null | 필수 / 허용 | 업무별 독립 보고서 검토자 식별자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `output_ids` | UUID 목록 | 필수 / 불허 | 출력 식별자 목록 |
| `delivery_message_ids` | UUID 목록 | 필수 / 불허 | 전달 메시지 식별자 목록 |
| `storage_task_ids` | UUID 목록 | 필수 / 불허 | 외부 저장 작업 식별자 목록 |

### 4.5 전달·외부 저장·증빙

| 데이터 계약 | 스키마명 |
|---|---|
| [승인본 전달·저장 종합 상태](#schema-DeliverySummary) | `DeliverySummary` |
| [개별 Gmail 발송 메시지](#schema-Message) | `Message` |
| [메시지별 수신 대상 정보](#schema-RecipientResult) | `RecipientResult` |
| [목적지별 외부 저장 작업](#schema-StorageTask) | `StorageTask` |
| [외부 저장 파일별 상태](#schema-StorageItem) | `StorageItem` |
| [가입 수신자에게 허용된 전달본](#schema-ReceivedReport) | `ReceivedReport` |
| [열람·명시 수신 확인 기록](#schema-Receipt) | `Receipt` |
| [후속 업무 증빙 조건 및 상태](#schema-EvidenceTask) | `EvidenceTask` |
| [배정 담당자 명시 제출](#schema-EvidenceSubmit) | `EvidenceSubmit` |
| [링크·설명·값 제출 기록](#schema-EvidenceSubmission) | `EvidenceSubmission` |
| [독립 증빙 판정 입력](#schema-EvidenceJudge) | `EvidenceJudge` |
| [규칙/독립 사람 판정 기록](#schema-EvidenceDecision) | `EvidenceDecision` |

<a id="schema-DeliverySummary"></a>
#### 승인본 전달·저장 종합 상태 — `DeliverySummary`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `approval_id` | UUID | 필수 / 불허 | 승인 식별자 |
| `aggregate_status` | 문자열(열거값) | 필수 / 불허 | 종합 처리 상태 |
| `messages` | [`Message`](#schema-Message) 목록 | 필수 / 불허 | 메시지 목록 |
| `storage` | [`StorageTask`](#schema-StorageTask) 목록 | 필수 / 불허 | 외부 저장 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `aggregate_status` | `pending` | 해당 대상 처리 대기 |
| `aggregate_status` | `partial` | 일부 메시지 접수 |
| `aggregate_status` | `accepted` | 외부 서비스 접수 확인 |
| `aggregate_status` | `failed` | 실패 확정 |
| `aggregate_status` | `unknown` | 외부 처리 결과 불명확 |
| `aggregate_status` | `blocked` | 해결 대기 또는 실행 차단 |

<a id="schema-Message"></a>
#### 개별 Gmail 발송 메시지 — `Message`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 개별 Gmail 발송 메시지의 고유 ID. |
| `job_id` | UUID | 선택 / 불허 | 본인 소유의 유효 Job에 한해 제공. 기존 Job 대조/복구 API를 호출할 수 있다. |
| `approval_id` | UUID | 필수 / 불허 | 승인 식별자 |
| `status` | 문자열(열거값) | 필수 / 불허 | 개별 Gmail 발송 메시지의 처리 상태 |
| `accepted_at` | UTC 시각 / null | 필수 / 허용 | 접수 시각 |
| `provider_message_id` | 문자열 / null | 필수 / 허용 | 외부 제공자가 발급한 메시지 식별자 |
| `error_code` | 문자열 / null | 필수 / 허용 | 차단·실패한 메시지의 안전한 원인 코드. WARN 확인 대기는 `SENSITIVE_WARNING_ACK_REQUIRED` |
| `recipients` | [`RecipientResult`](#schema-RecipientResult) 목록 | 필수 / 불허 | 수신 대상 목록 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | Gmail 발송 대기 |
| `status` | `sending` | 외부 발송 중 |
| `status` | `retry_wait` | 안전 재시도 시각 대기 |
| `status` | `accepted` | 외부 서비스 접수 확인 |
| `status` | `failed` | 실패 확정 |
| `status` | `unknown` | 외부 처리 결과 불명확 |
| `status` | `blocked` | 해결 대기 또는 실행 차단 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-RecipientResult"></a>
#### 메시지별 수신 대상 정보 — `RecipientResult`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 메시지별 수신 대상 정보의 고유 ID. |
| `email` | 문자열 | 필수 / 불허 | 이메일 |
| `address_kind` | 문자열(열거값) | 필수 / 불허 | 메일 수신 구분(To/CC) |
| `registered_at_delivery` | 참/거짓 | 필수 / 불허 | 발송이 접수된 시도 직전 가입 여부 |
| `receipt_id` | UUID / null | 필수 / 허용 | 수신 확인 식별자 |
| `delivery_roles` | 문자열(열거값) 목록 | 필수 / 불허 | 승인 시 고정한 업무 역할<br>- 중복 금지<br>- 최소 항목 수 1 |
| `message_id` | UUID | 필수 / 불허 | 수신 대상이 연결된 승인 메시지 |
| `accepted_at` | UTC 시각 / null | 필수 / 허용 | 해당 전달 메시지의 Gmail 접수 확인 시각. 실제 도착·열람 시각이 아니다. |
| `viewed_at` | UTC 시각 / null | 필수 / 허용 | 가입 수신자가 서비스에서 전달본을 실제로 연 시각. |
| `confirmed_at` | UTC 시각 / null | 필수 / 허용 | 가입 수신자가 전달본을 명시적으로 확인한 시각. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `address_kind` | `to` | 직접 수신 |
| `address_kind` | `cc` | 참조 수신 |
| `delivery_roles` | `recipient` | 수신자 |
| `delivery_roles` | `reference` | 승인 시 고정한 업무 역할 |
| `delivery_roles` | `reviewer` | 승인 시 고정한 업무 역할 |
| `delivery_roles` | `followup_assignee` | 승인 시 고정한 업무 역할 |
| `delivery_roles` | `required_recipient` | 필요 수신자 |

<a id="schema-StorageTask"></a>
#### 목적지별 외부 저장 작업 — `StorageTask`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 목적지별 외부 저장 작업의 고유 ID. |
| `job_id` | UUID | 선택 / 불허 | 본인 소유의 유효 Job에 한해 제공. 기존 Job 대조/복구 API를 호출할 수 있다. |
| `status` | 문자열(열거값) | 필수 / 불허 | 목적지별 외부 저장 작업의 처리 상태 |
| `destination_id` | UUID / null | 필수 / 허용 | 목적지 식별자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `error_code` | 문자열 / null | 필수 / 허용 | 차단·실패한 작업의 안전한 원인 코드. WARN 확인 대기는 `SENSITIVE_WARNING_ACK_REQUIRED` |
| `items` | [`StorageItem`](#schema-StorageItem) 목록 | 필수 / 불허 | 외부 저장 파일별 상태의 조회 항목 목록. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | 외부 저장 대기 |
| `status` | `writing` | 외부 파일 저장 중 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 실패 확정 |
| `status` | `unknown` | 외부 처리 결과 불명확 |
| `status` | `blocked` | 해결 대기 또는 실행 차단 |
| `status` | `retry_wait` | 안전 재시도 시각 대기 |

<a id="schema-StorageItem"></a>
#### 외부 저장 파일별 상태 — `StorageItem`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `role` | 문자열(열거값) | 필수 / 불허 | 해당 대상에 배정된 역할 |
| `status` | 문자열(열거값) | 필수 / 불허 | 외부 저장 파일별의 상태 |
| `sha256` | 문자열 / null | 필수 / 허용 | 파일 바이트의 SHA-256 해시<br>- 값: 정규식 `^[0-9a-f]{64}$` |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `role` | `pdf` | PDF 파일 |
| `role` | `json` | 복구용 JSON |
| `role` | `manifest` | 서명된 백업 목록 |
| `status` | `pending` | 외부 파일 저장 대기 |
| `status` | `writing` | 외부 파일 저장 중 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 실패 확정 |
| `status` | `unknown` | 외부 처리 결과 불명확 |
| `status` | `blocked` | 해결 대기 또는 실행 차단 |
| `status` | `retry_wait` | 안전 재시도 시각 대기 |

<a id="schema-ReceivedReport"></a>
#### 가입 수신자에게 허용된 전달본 — `ReceivedReport`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `recipient_id` | UUID | 필수 / 불허 | 수신 대상 식별자 |
| `approval_id` | UUID | 필수 / 불허 | 승인 식별자 |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `title` | 문자열 | 필수 / 불허 | 실제 제목 |
| `pdf` | [`FileRef`](#schema-FileRef) | 필수 / 불허 | PDF |
| `permitted_attachments` | [`FileRef`](#schema-FileRef) 목록 | 필수 / 불허 | 현재 사용자에게 열람을 허용한 첨부 목록 |
| `expires_at` | UTC 시각 | 필수 / 불허 | 해당 기록의 만료 시각 |
| `viewed_at` | UTC 시각 / null | 필수 / 허용 | 서비스 내 실제 열람 기록 시각 |
| `confirmed_at` | UTC 시각 / null | 필수 / 허용 | 명시 확인 시각 |

<a id="schema-Receipt"></a>
#### 열람·명시 수신 확인 기록 — `Receipt`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `recipient_id` | UUID | 필수 / 불허 | 수신 대상 식별자 |
| `viewed_at` | UTC 시각 / null | 필수 / 허용 | 서비스 내 실제 열람 기록 시각 |
| `confirmed_at` | UTC 시각 / null | 필수 / 허용 | 명시 확인 시각 |

<a id="schema-EvidenceTask"></a>
#### 후속 업무 증빙 조건 및 상태 — `EvidenceTask`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 후속 업무 증빙 조건 및의 고유 ID. |
| `approval_id` | UUID | 필수 / 불허 | 승인 식별자 |
| `assignee_id` | UUID / null | 필수 / 허용 | 후속 업무 담당자 식별자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `judge_id` | UUID / null | 필수 / 허용 | 독립 증빙 판정자 식별자 |
| `conditions` | [`EvidenceCondition`](#schema-EvidenceCondition) | 필수 / 불허 | 조건 |
| `deadline_at` | UTC 시각 / null | 필수 / 허용 | 마감 시각 |
| `status` | 문자열(열거값) | 필수 / 불허 | 후속 업무 증빙 조건 및의 상태 |
| `revision_id` | UUID | 필수 / 불허 | 고정 승인 버전 |
| `action_key` | 문자열 | 필수 / 불허 | 승인된 후속 업무 식별 키 |
| `activated_at` | UTC 시각 | 필수 / 불허 | 핵심 대상 접수로 활성화된 시각 |
| `activated_by_message_id` | UUID | 필수 / 불허 | 활성화 근거 메시지 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `waiting` | 증빙 제출 대기 |
| `status` | `validating` | 규칙 검증 중 |
| `status` | `in_review` | 독립 증빙 검토 중 |
| `status` | `satisfied` | 증빙 조건 충족 |
| `status` | `unsatisfied` | 증빙 조건 미충족 |
| `status` | `unverified` | 검증하지 못함 |
| `status` | `cancelled` | 취소됨 |

<a id="schema-EvidenceSubmit"></a>
#### 배정 담당자 명시 제출 — `EvidenceSubmit`

- 배정 담당자 명시 제출.
- 파일 업로드 및 서버 외부 다운로드 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `approval_id` | UUID | 필수 / 불허 | 승인 식별자 |
| `links` | URL 목록 | 필수 / 불허 | 외부 링크 목록<br>- 최대 항목 수 10<br>- 중복 금지<br>- 항목: 최대 길이 2048<br>- 항목: 정규식 `^https?://` |
| `description` | 문자열 | 선택 / 불허 | 제출 설명<br>- 최대 길이 4000 |
| `values` | 키-값 객체(값: 문자열 / 숫자 / 참/거짓 / null) | 필수 / 불허 | 조건에 정의된 항목의 실제 제출값. 서버에서 정의된 타입·필수 여부·키를 검증.<br>- 최대 키 수 30<br>- 키: 최소 길이 1<br>- 키: 최대 길이 100<br>- 값: 값: 최대 길이 4000 |

**`values` 내부 구조**

```yaml
type: object
maxProperties: 30
propertyNames: {minLength: 1, maxLength: 100}
additionalProperties:
  anyOf:
  - {type: string, maxLength: 4000}
  - {type: number}
  - {type: boolean}
  - {type: 'null'}
description: 조건에 정의된 항목의 실제 제출값. 서버에서 정의된 타입·필수 여부·키를 검증.
```

<a id="schema-EvidenceSubmission"></a>
#### 링크·설명·값 제출 기록 — `EvidenceSubmission`

- 링크·설명·값 제출 기록.
- 파일 원본 보관 없음.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 제출 ID |
| `task_id` | UUID | 필수 / 불허 | 증빙 작업 ID |
| `submitted_by` | UUID / null | 필수 / 허용 | 실제 인증 제출자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `links` | URL 목록 | 필수 / 불허 | 외부 링크 목록<br>- 최대 항목 수 10<br>- 중복 금지<br>- 항목: 최대 길이 2048<br>- 항목: 정규식 `^https?://` |
| `description` | 문자열 / null | 필수 / 허용 | 배정 담당자가 제출한 증빙 설명.<br>- 값: 최대 길이 4000 |
| `values` | 키-값 객체(값: 문자열 / 숫자 / 참/거짓 / null) | 필수 / 불허 | 조건에 정의된 항목의 실제 제출값. 서버에서 정의된 타입·필수 여부·키를 검증.<br>- 최대 키 수 30<br>- 키: 최소 길이 1<br>- 키: 최대 길이 100<br>- 값: 값: 최대 길이 4000 |
| `submitted_at` | UTC 시각 | 필수 / 불허 | 제출 시각 |

**`values` 내부 구조**

```yaml
type: object
maxProperties: 30
propertyNames: {minLength: 1, maxLength: 100}
additionalProperties:
  anyOf:
  - {type: string, maxLength: 4000}
  - {type: number}
  - {type: boolean}
  - {type: 'null'}
description: 조건에 정의된 항목의 실제 제출값. 서버에서 정의된 타입·필수 여부·키를 검증.
```

<a id="schema-EvidenceJudge"></a>
#### 독립 증빙 판정 입력 — `EvidenceJudge`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `submission_id` | UUID / null | 필수 / 허용 | 독립 판정의 대상 실제 제출 ID. 시스템 기록을 검토할 때 null을 명시한다. |
| `outcome` | 문자열(열거값) | 필수 / 불허 | 처리 결과 |
| `reason` | 문자열 | 필수 / 불허 | 사유<br>- 최소 길이 1<br>- 최대 길이 4000 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `outcome` | `satisfied` | 증빙 조건 충족 |
| `outcome` | `unsatisfied` | 증빙 조건 미충족 |
| `outcome` | `unverified` | 검증하지 못함 |

<a id="schema-EvidenceDecision"></a>
#### 규칙/독립 사람 판정 기록 — `EvidenceDecision`

- 규칙/독립 사람 판정 기록. task_id에 연결하고 제출·메시지·수신 확인 근거를 선택한다.
- 실제 업무 성과/품질의 보증이 아니다.
- 중복 이벤트 재처리 시 판정 중복 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 규칙/독립 사람 판정 기록의 고유 ID. |
| `submission_id` | UUID / null | 필수 / 허용 | 시스템 이벤트 자동 판정은 null 허용, 가짜 제출 없음. |
| `mode` | 문자열(열거값) | 필수 / 불허 | 방식 |
| `outcome` | 문자열(열거값) | 필수 / 불허 | 처리 결과 |
| `reason` | 문자열 | 필수 / 불허 | 사유 |
| `decided_by` | UUID / null | 필수 / 허용 | 승인·판정·정정을 결정한 사용자 식별자 |
| `decided_at` | UTC 시각 | 필수 / 불허 | 판정·결정 시각 |
| `task_id` | UUID | 필수 / 불허 | 증빙 작업 ID |
| `message_id` | UUID / null | 필수 / 허용 | 규칙 B의 판정 근거인 Gmail 접수 메시지 ID. |
| `receipt_id` | UUID / null | 필수 / 허용 | 규칙 C의 판정 근거인 실제 수신 확인 기록 ID. |
| `rule_version` | 문자열 / null | 필수 / 허용 | 자동 판정에 적용한 규칙 버전. 사람 판정과 구분한다. |
| `basis` | 객체 | 필수 / 불허 | 판정 근거의 안전한 요약 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `mode` | `rule` | 객관적 규칙 검증 |
| `mode` | `human` | 독립 검토자 판정 |
| `outcome` | `satisfied` | 증빙 조건 충족 |
| `outcome` | `unsatisfied` | 증빙 조건 미충족 |
| `outcome` | `unverified` | 검증하지 못함 |
| `outcome` | `in_review` | 독립 증빙 검토 중 |

**`basis` 내부 구조**

```yaml
type: object
description: 판정 근거의 안전한 요약
properties:
  checks:
    type: array
    items:
      type: string
      maxLength: 500
      description: 검증 결과 설명
    maxItems: 50
    description: 검증 항목
additionalProperties: false
required: [checks]
```

### 4.6 사용자 확인·관리자

| 데이터 계약 | 스키마명 |
|---|---|
| [요청별 확인·평가 제외 기록](#schema-Confirmation) | `Confirmation` |
| [확인 기록 정정 요청 입력](#schema-CorrectionInput) | `CorrectionInput` |
| [관리자 정정 판정](#schema-CorrectionDecision) | `CorrectionDecision` |
| [관리자 전체 알림 제외 설정](#schema-AdminExclude) | `AdminExclude` |
| [팀 단어집 항목](#schema-DictionaryEntry) | `DictionaryEntry` |
| [팀 단어집 버전 정보](#schema-Dictionary) | `Dictionary` |
| [단어집 등록·변경 요청](#schema-DictionaryInput) | `DictionaryInput` |

<a id="schema-Confirmation"></a>
#### 요청별 확인·평가 제외 기록 — `Confirmation`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 요청별 확인·평가 제외 기록의 고유 ID. |
| `request_id` | UUID | 필수 / 불허 | 확인 대상 업무 요청의 ID(requests.id). HTTP 문의·추적 식별자와 다르다. |
| `user_id` | UUID | 필수 / 불허 | 사용자 식별자 |
| `classification` | 문자열(열거값) | 필수 / 불허 | 요청별 사용자 확인 및 평가 제외 분류 |
| `opportunity_at` | UTC 시각 / null | 필수 / 허용 | 사용자가 확인할 기회가 검증된 시각 |
| `confirmed_at` | UTC 시각 / null | 필수 / 허용 | 명시 확인 시각 |
| `exclusion_reason` | 문자열 / null | 필수 / 허용 | 제외 사유 |
| `confirmation_kind` | 문자열(열거값) / null | 필수 / 허용 | 일반 명시 확인인지 도메인 완료 행동에 따른 확인인지 구분. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `classification` | `confirmed` | 명시 확인됨 |
| `classification` | `unconfirmed` | 명시 확인 없음 |
| `classification` | `unavailable` | 확인 기회 불명·확인 불가 |
| `classification` | `excluded` | 평가 또는 선택 제외 |
| `confirmation_kind` | `explicit` | 일반 명시 확인인지 도메인 완료 행동에 따른 확인인지 구분 |
| `confirmation_kind` | `domain_action` | 일반 명시 확인인지 도메인 완료 행동에 따른 확인인지 구분 |

<a id="schema-CorrectionInput"></a>
#### 확인 기록 정정 요청 입력 — `CorrectionInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `reason` | 문자열 | 필수 / 불허 | 사유 |

<a id="schema-CorrectionDecision"></a>
#### 관리자 정정 판정 — `CorrectionDecision`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `classification` | 문자열(열거값) | 필수 / 불허 | 요청별 사용자 확인 및 평가 제외 분류 |
| `reason` | 문자열 | 필수 / 불허 | 사유 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `classification` | `confirmed` | 명시 확인됨 |
| `classification` | `unconfirmed` | 명시 확인 없음 |
| `classification` | `unavailable` | 확인 기회 불명·확인 불가 |
| `classification` | `excluded` | 평가 또는 선택 제외 |

<a id="schema-AdminExclude"></a>
#### 관리자 전체 알림 제외 설정 — `AdminExclude`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `user_id` | UUID | 필수 / 불허 | 사용자 식별자 |
| `excluded` | 참/거짓 | 필수 / 불허 | 제외 |
| `reason` | 문자열 | 필수 / 불허 | 사유 |

<a id="schema-DictionaryEntry"></a>
#### 팀 단어집 항목 — `DictionaryEntry`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `term` | 문자열 | 필수 / 불허 | 용어 |
| `standard_form` | 문자열 | 필수 / 불허 | 표준 표기 |
| `pronunciation` | 문자열 | 선택 / 불허 | 발음 |
| `aliases` | 문자열 목록 | 필수 / 불허 | 별칭 목록 |
| `enabled` | 참/거짓 | 필수 / 불허 | 활성화 |

<a id="schema-Dictionary"></a>
#### 팀 단어집 버전 정보 — `Dictionary`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 팀 단어집 버전 정보의 고유 ID. |
| `org_id` | UUID | 필수 / 불허 | 팀 식별자 |
| `scope` | 문자열 | 필수 / 불허 | 이 기록이 적용되는 권한·자료·팀 범위 |
| `version_id` | UUID | 필수 / 불허 | 버전 식별자 |
| `version_no` | 32비트 정수 | 필수 / 불허 | 내부 정식 버전 번호 |
| `entries` | [`DictionaryEntry`](#schema-DictionaryEntry) 목록 | 필수 / 불허 | 팀 단어집 용어 항목 목록 |

<a id="schema-DictionaryInput"></a>
#### 단어집 등록·변경 요청 — `DictionaryInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `scope` | 문자열 | 필수 / 불허 | 이 기록이 적용되는 권한·자료·팀 범위 |
| `expected_version_id` | UUID / null | 필수 / 허용 | 요청자가 알고 있는 대상 버전 식별자 |
| `entries` | [`DictionaryEntry`](#schema-DictionaryEntry) 목록 | 필수 / 불허 | 팀 단어집 용어 항목 목록 |

### 4.7 백업·삭제·공통 상태

| 데이터 계약 | 스키마명 |
|---|---|
| [복구용 백업 묶음](#schema-BackupPackage) | `BackupPackage` |
| [외부 백업 확인 결과](#schema-BackupCheck) | `BackupCheck` |
| [백업 확인 요청](#schema-BackupCheckInput) | `BackupCheckInput` |
| [외부 백업 재등록 요청](#schema-BackupImport) | `BackupImport` |
| [외부 백업 재등록 결과](#schema-BackupImportResult) | `BackupImportResult` |
| [삭제 영향 확인 요청](#schema-DeletePreviewInput) | `DeletePreviewInput` |
| [삭제 영향 범위](#schema-DeleteImpact) | `DeleteImpact` |
| [삭제 영향 대상](#schema-DeleteResource) | `DeleteResource` |
| [삭제 최종 확인 요청](#schema-DeleteConfirm) | `DeleteConfirm` |
| [삭제 작업 상태](#schema-Deletion) | `Deletion` |
| [마지막 팀 관리자 대상](#schema-LastAdminTeam) | `LastAdminTeam` |
| [팀 삭제 선택](#schema-TeamDisposition) | `TeamDisposition` |
| [팀 백업 다운로드 요청](#schema-TeamBackupExport) | `TeamBackupExport` |
| [연동 해제 및 자료 삭제 선택](#schema-DisconnectInput) | `DisconnectInput` |
| [최소 서비스 상태 확인](#schema-Health) | `Health` |
| [재접속 시 서버 최신 상태](#schema-SyncState) | `SyncState` |
| [안전한 작업 재시도 요청](#schema-RetryInput) | `RetryInput` |
| [결과 불명확 작업의 해결 요청](#schema-UnknownResolution) | `UnknownResolution` |

<a id="schema-BackupPackage"></a>
#### 복구용 백업 묶음 — `BackupPackage`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 복구용 백업 묶음의 고유 ID. |
| `revision_id` | UUID / null | 필수 / 허용 | 백업 원본 정식 버전 ID. 정식 버전의 참조가 삭제된 유효 백업 이력에서는 null. 기존 승인·권한은 복구되지 않는다. |
| `pdf` | [`FileRef`](#schema-FileRef) / null | 필수 / 허용 | 백업 PDF 참조. 해당 파일이 삭제되거나 접근이 차단되면 null. |
| `json_file` | [`FileRef`](#schema-FileRef) / null | 필수 / 허용 | 복구용 JSON 참조. 해당 파일이 삭제되거나 접근이 차단되면 null. |
| `manifest` | [`FileRef`](#schema-FileRef) / null | 필수 / 허용 | 서명된 백업 목록 파일 참조. 해당 파일이 삭제되거나 접근이 차단되면 null. |

<a id="schema-BackupCheck"></a>
#### 외부 백업 확인 결과 — `BackupCheck`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 외부 백업 확인 결과의 고유 ID. |
| `source_id` | UUID / null | 필수 / 허용 | 자료 출처 식별자 연결이 삭제된 유효 이력에서만 null. 실행에 필요한 참조가 없으면 신규 동작 금지. |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `pdf_presence` | 문자열(열거값) | 필수 / 불허 | PDF 존재 여부 |
| `byte_match` | 문자열(열거값) | 필수 / 불허 | 비교 대상 파일 바이트 일치 여부 |
| `json_presence` | 문자열(열거값) | 필수 / 불허 | 복구용 JSON 존재 여부 |
| `manifest_presence` | 문자열(열거값) | 필수 / 불허 | 서명된 백업 목록 존재 여부 |
| `integrity` | 문자열(열거값) | 필수 / 불허 | 무결성 |
| `restorability` | 문자열(열거값) | 필수 / 불허 | 복원 가능 여부 |
| `checked_at` | UTC 시각 | 필수 / 불허 | 검사 완료 시각 |
| `pdf_preserved` | 참/거짓 | 필수 / 불허 | 대상 문서/버전·권한·PDF 존재·해시 일치 확인 결과 |
| `preservation_choice` | [`BackupPreservationChoice`](#schema-BackupPreservationChoice) / null | 필수 / 허용 | 해당 버전의 선택 기록, 없으면 null |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `pdf_presence` | `present` | 존재 확인 |
| `pdf_presence` | `absent` | 없음 확인 |
| `pdf_presence` | `unverified` | 검증하지 못함 |
| `byte_match` | `match` | 동일 바이트 확인 |
| `byte_match` | `mismatch` | 다른 바이트 확인 |
| `byte_match` | `unverified` | 검증하지 못함 |
| `json_presence` | `present` | 존재 확인 |
| `json_presence` | `absent` | 없음 확인 |
| `json_presence` | `unverified` | 검증하지 못함 |
| `manifest_presence` | `present` | 존재 확인 |
| `manifest_presence` | `absent` | 없음 확인 |
| `manifest_presence` | `unverified` | 검증하지 못함 |
| `integrity` | `valid` | 유효 입력·검증 통과 |
| `integrity` | `invalid` | 검증 실패 또는 무효 |
| `integrity` | `unverified` | 검증하지 못함 |
| `restorability` | `restorable` | 복원 가능 확인 |
| `restorability` | `not_restorable` | 복원 불가 |
| `restorability` | `unverified` | 검증하지 못함 |

<a id="schema-BackupCheckInput"></a>
#### 백업 확인 요청 — `BackupCheckInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `source_ids` | UUID 목록 | 필수 / 불허 | 입력·저장 위치 식별자 목록 |

<a id="schema-BackupImport"></a>
#### 외부 백업 재등록 요청 — `BackupImport`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `pdf_upload_id` | UUID | 필수 / 불허 | PDF 업로드 식별자 |
| `json_upload_id` | UUID | 필수 / 불허 | 복구용 JSON 업로드 식별자 |
| `manifest_upload_id` | UUID | 필수 / 불허 | 서명된 백업 목록 업로드 식별자 |
| `conflict_choice` | 문자열(열거값) | 선택 / 불허 | 충돌 선택 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `conflict_choice` | `use_imported` | 가져온 내용 선택 |
| `conflict_choice` | `keep_existing` | 기존 내용 유지 |

<a id="schema-BackupImportResult"></a>
#### 외부 백업 재등록 결과 — `BackupImportResult`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `status` | 문자열(열거값) | 필수 / 불허 | 외부 백업 재등록 결과의 처리 상태 |
| `report_id` | UUID / null | 필수 / 허용 | 보고서 식별자 |
| `revision_id` | UUID / null | 필수 / 허용 | 정식 보고서 버전 식별자 |
| `conflicting_revision_ids` | UUID 목록 | 필수 / 불허 | 충돌한 정식 버전 식별자 목록 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `registered` | 재등록 완료 |
| `status` | `conflict` | 충돌 |

<a id="schema-DeletePreviewInput"></a>
#### 삭제 영향 확인 요청 — `DeletePreviewInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `target_kind` | 문자열(열거값) | 필수 / 불허 | 대상 종류 |
| `target_id` | UUID | 필수 / 불허 | 작업이 처리할 실제 대상 식별자 |
| `scope` | 문자열(열거값) | 필수 / 불허 | 이 기록이 적용되는 권한·자료·팀 범위 |
| `owner` | `OwnerRef` | 선택 / 불허 | 삭제 대상 소유 주체 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `target_kind` | `document` | 원본 문서 |
| `target_kind` | `report` | 보고서 |
| `target_kind` | `file_ref` | 논리적 파일 참조 |
| `target_kind` | `integration` | 외부 연동 |
| `target_kind` | `source` | 입력·저장 출처 |
| `target_kind` | `account` | 계정 전체 |
| `scope` | `source_only` | 원본만 삭제 |
| `scope` | `include_derived` | 파생 자료까지 포함 |
| `scope` | `connection_only` | 연결만 해제 |
| `scope` | `account` | 계정 전체 |

<a id="schema-DeleteImpact"></a>
#### 삭제 영향 범위 — `DeleteImpact`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 삭제 영향 범위의 고유 ID. |
| `scope` | 문자열 | 필수 / 불허 | 이 기록이 적용되는 권한·자료·팀 범위 |
| `affected_resources` | [`DeleteResource`](#schema-DeleteResource) 목록 | 필수 / 불허 | 영향받은 자원 목록 |
| `impact_digest` | 문자열 | 필수 / 불허 | 삭제 영향 범위 확인용 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `requires_confirmation` | 참/거짓 | 필수 / 불허 | 사용자 최종 확인이 필요한지 여부 |
| `last_admin_teams` | [`LastAdminTeam`](#schema-LastAdminTeam) 목록 | 필수 / 불허 | 탈퇴자가 마지막 활성 팀 관리자인 팀. 해당 팀이 없으면 빈 목록. |
| `company_impacts` | `CompanyAccountImpactList` | 선택 / 불허 | 회사 계정 삭제 영향 |

`DeletePreviewInput`은 기존 `target_kind=account`, `scope=account`를 유지한다. 일반 자료 삭제와 마지막 관리자가 없는 탈퇴에는 `team_dispositions`를 요구하지 않는다.

<a id="schema-LastAdminTeam"></a>
#### 마지막 팀 관리자 대상 — `LastAdminTeam`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `org_id` | UUID | 필수 / 불허 | 팀 ID |
| `name` | 문자열 | 필수 / 불허 | 팀 이름 |
| `revision` | 정수 | 필수 / 불허 | 미리보기 시점 팀 변경 버전; minimum=1 |

<a id="schema-DeleteResource"></a>
#### 삭제 영향 대상 — `DeleteResource`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `kind` | 문자열 | 필수 / 불허 | 삭제 영향 확인의 대상 자원 종류. |
| `id` | UUID | 필수 / 불허 | 삭제 영향 대상의 고유 ID. |
| `access_effect` | 문자열 | 필수 / 불허 | 접근 외부·업무 효과 |

<a id="schema-DeleteConfirm"></a>
#### 삭제 최종 확인 요청 — `DeleteConfirm`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `impact_digest` | 문자열 | 필수 / 불허 | 삭제 영향 범위 확인용 해시<br>- 정규식 `^[0-9a-f]{64}$` |
| `remember_scope` | 참/거짓 | 필수 / 불허 | 기억 허용·적용 범위 |
| `confirmed` | 참/거짓 | 필수 / 불허 | 명시 확인 |
| `team_dispositions` | [`TeamDisposition`](#schema-TeamDisposition) 목록 | 선택 / 불허 | 마지막 관리자 탈퇴에서 팀별 백업·삭제 선택. 미리보기의 마지막 관리자 팀과 정확히 일치해야 한다. |

탈퇴에 마지막 관리자 팀이 있으면 각 팀에 하나의 선택을 보내야 한다. 팀이 없으면 이 필드를 생략한다. `backup_choice=acknowledged`는 사용자가 백업을 확인했다는 뜻이며 다운로드 성공을 보장하지 않는다. 백업을 건너뛰어도 탈퇴할 수 있다.

<a id="schema-TeamDisposition"></a>
#### 팀 삭제 선택 — `TeamDisposition`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `org_id` | UUID | 필수 / 불허 | 마지막 관리자인 팀 ID |
| `expected_revision` | 정수 | 필수 / 불허 | 미리보기의 팀 변경 버전; minimum=1 |
| `backup_choice` | 문자열(열거값) | 필수 / 불허 | `acknowledged` 또는 `skip` |
| `retention` | 문자열(열거값) | 필수 / 불허 | `delete_now` 또는 `retain_90d` |

<a id="schema-TeamBackupExport"></a>
#### 팀 백업 다운로드 요청 — `TeamBackupExport`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `impact_digest` | 문자열 | 필수 / 불허 | 탈퇴 영향 확인용 SHA-256 digest |
| `expected_revision` | 정수 | 필수 / 불허 | 해당 팀의 미리보기 시점 변경 버전; minimum=1 |

<a id="schema-Deletion"></a>
#### 삭제 작업 상태 — `Deletion`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 삭제 작업의 고유 ID. |
| `status` | 문자열(열거값) | 필수 / 불허 | 로컬 삭제 작업의 상태 |
| `provider_revocation` | 문자열(열거값) | 선택 / 불허 | 제공자 자격증명 폐기 상태. 로컬 삭제 성공과 별개. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | 삭제 실행 대기 |
| `status` | `running` | Worker 실행권 보유·처리 중 |
| `status` | `succeeded` | 작업 성공 확정 |
| `status` | `failed` | 실패 확정 |
| `provider_revocation` | `pending` | 보호 토큰 폐기 대기/재시도 |
| `provider_revocation` | `revoked` | 제공자 폐기 확인 |
| `provider_revocation` | `unconfirmed` | 폐기 미확인 또는 실패 |
| `provider_revocation` | `not_supported` | 제공자 폐기 미지원 또는 공유 권한 보호로 로컬 해제만 수행 |

연동 해제 후 신규 접근은 즉시 차단한다. 보호된 폐기 명령은 DB 커밋 이후 최대 3회 호출하고 종결 시 자격증명을 제거한다. Discord 공유 봇 및 다른 활성 로컬 연동이 사용하는 채널 권한을 전체 폐기하지 않는다. 탈퇴 후에는 해당 세션으로 상태 조회를 재활성화하지 않는다.

<a id="schema-DisconnectInput"></a>
#### 연동 해제 및 자료 삭제 선택 — `DisconnectInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `delete_collected_data` | 참/거짓 | 필수 / 불허 | 기존 수집 자료도 삭제할지 여부 |
| `impact_id` | UUID | 선택 / 불허 | 영향 범위 식별자 |
| `impact_digest` | 문자열 | 선택 / 불허 | 삭제 영향 범위 확인용 해시<br>- 정규식 `^[0-9a-f]{64}$` |

<a id="schema-Health"></a>
#### 최소 서비스 상태 확인 — `Health`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `status` | 문자열(열거값) | 필수 / 불허 | 최소 서비스 상태 확인의 처리 상태 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `ok` | 정상 |
| `status` | `degraded` | 일부 기능 상태 저하 |

<a id="schema-SyncState"></a>
#### 재접속 시 서버 최신 상태 — `SyncState`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `state_version` | 64비트 정수 | 필수 / 불허 | 사용자에게 보이는 확정 상태 변경 번호 |
| `server_time` | UTC 시각 | 필수 / 불허 | 서버 시각 |
| `active_run` | [`Run`](#schema-Run) / null | 필수 / 허용 | 현재 활성 작성 실행 정보 |
| `requests` | [`Request`](#schema-Request) 목록 | 필수 / 불허 | 요청 목록 |
| `review_pending` | [`ReviewSummary`](#schema-ReviewSummary) 목록 | 필수 / 불허 | 본인에게 배정된 검토 대기 업무 목록 |
| `pending_pc_commands` | [`PcCommand`](#schema-PcCommand) 목록 | 필수 / 불허 | 해당 기기의 미처리 PC 조작 요청 목록 |

<a id="schema-RetryInput"></a>
#### 안전한 작업 재시도 요청 — `RetryInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `reason` | 문자열 | 선택 / 불허 | 사유 |

<a id="schema-UnknownResolution"></a>
#### 결과 불명확 작업의 해결 요청 — `UnknownResolution`

- 결과 불명확 작업의 해결 요청.
- 권한 있는 해결자와 검증 가능한 근거.
- 사용자 선언만으로 접수 확정 금지.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `resolution` | 문자열(열거값) | 필수 / 불허 | 외부 처리 결과 확인·해결 방식 |
| `provider_reference` | 문자열 | 선택 / 불허 | 외부 처리 결과를 확인할 수 있는 제공자 참조 |
| `reason` | 문자열 | 필수 / 불허 | 사유 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `resolution` | `request_reconciliation` | 외부 결과 확인 요청 |
| `resolution` | `confirm_no_effect` | 외부 미실행·미접수 증거 확인 |
| `resolution` | `confirm_accepted` | 외부 접수 증거 확인 |

### 4.8 목록 조회 및 추가 입력

| 데이터 계약 | 스키마명 |
|---|---|
| [외부 서비스 연동 정보 목록](#schema-IntegrationList) | `IntegrationList` |
| [입력·저장 위치 정보 목록](#schema-SourceList) | `SourceList` |
| [부재 기간 목록](#schema-AbsenceList) | `AbsenceList` |
| [외부 알림 목적지 목록](#schema-ChannelList) | `ChannelList` |
| [업무 기록 목록](#schema-WorkflowList) | `WorkflowList` |
| [업무 작성 실행 상태 목록](#schema-RunList) | `RunList` |
| [정기 일정 목록](#schema-ScheduleList) | `ScheduleList` |
| [예약 실행 회차 목록](#schema-OccurrenceList) | `OccurrenceList` |
| [완료 조건이 있는 사용자 요청 목록](#schema-RequestList) | `RequestList` |
| [검토 요청 목록 항목 목록](#schema-ReviewList) | `ReviewList` |
| [선택한 개별 자료의 실제 상태 목록](#schema-InputList) | `InputList` |
| [원본 문서 목록](#schema-DocumentList) | `DocumentList` |
| [원본 버전 목록](#schema-DocumentVersionList) | `DocumentVersionList` |
| [보고서 정식 버전 목록](#schema-RevisionList) | `RevisionList` |
| [AI 보고서 검수 결과 목록](#schema-CheckList) | `CheckList` |
| [대상별 출력 파일 목록](#schema-OutputList) | `OutputList` |
| [승인 식별 정보 목록](#schema-ApprovalList) | `ApprovalList` |
| [가입 수신자에게 허용된 전달본 목록](#schema-ReceivedList) | `ReceivedList` |
| [후속 업무 증빙 조건 및 상태 목록](#schema-EvidenceList) | `EvidenceList` |
| [링크·설명·값 제출 기록 목록](#schema-EvidenceSubmissionList) | `EvidenceSubmissionList` |
| [요청별 확인·평가 제외 기록 목록](#schema-ConfirmationList) | `ConfirmationList` |
| [팀 단어집 버전 정보 목록](#schema-DictionaryList) | `DictionaryList` |
| [외부 백업 확인 결과 목록](#schema-BackupCheckList) | `BackupCheckList` |
| [PC 파일 조작 요청 목록](#schema-PcCommandList) | `PcCommandList` |
| [승인본 전달·저장 종합 상태 목록](#schema-DeliveryList) | `DeliveryList` |
| [서버 작업 상태 목록](#schema-JobList) | `JobList` |
| [업로드 파일 연결 요청](#schema-UploadLink) | `UploadLink` |
| [독립 검토자 배정 정보](#schema-ReviewerAssignment) | `ReviewerAssignment` |
| [정정 요청 상태](#schema-CorrectionRequest) | `CorrectionRequest` |
| [실제 선택 자료 확보 실패 기록](#schema-InputFailure) | `InputFailure` |
| [외부 알림 채널 인증 시작 입력](#schema-ChannelConnectionInput) | `ChannelConnectionInput` |
| [외부 채널 인증·연결 결과](#schema-ChannelConnection) | `ChannelConnection` |
| [외부 채널 인증 완료 입력](#schema-ChannelConnectionCallback) | `ChannelConnectionCallback` |
| [복구용 백업 묶음 목록](#schema-BackupList) | `BackupList` |
| [확정 증빙 조건](#schema-EvidenceCondition) | `EvidenceCondition` |

**공통 목록 응답** — `items`는 지정 스키마의 배열(필수·null 불허), `next_cursor`는 다음 페이지의 불투명 문자열 또는 null(필수)이다.

| 스키마 | items 항목 타입 |
|---|---|
| <a id="schema-IntegrationList"></a>`IntegrationList` | [`Integration`](#schema-Integration) |
| <a id="schema-SourceList"></a>`SourceList` | [`Source`](#schema-Source) |
| <a id="schema-AbsenceList"></a>`AbsenceList` | [`Absence`](#schema-Absence) |
| <a id="schema-ChannelList"></a>`ChannelList` | [`Channel`](#schema-Channel) |
| <a id="schema-WorkflowList"></a>`WorkflowList` | [`Workflow`](#schema-Workflow) |
| <a id="schema-RunList"></a>`RunList` | [`Run`](#schema-Run) |
| <a id="schema-ScheduleList"></a>`ScheduleList` | [`Schedule`](#schema-Schedule) |
| <a id="schema-OccurrenceList"></a>`OccurrenceList` | [`Occurrence`](#schema-Occurrence) |
| <a id="schema-RequestList"></a>`RequestList` | [`Request`](#schema-Request) |
| <a id="schema-ReviewList"></a>`ReviewList` | [`ReviewSummary`](#schema-ReviewSummary) |
| <a id="schema-InputList"></a>`InputList` | [`InputItem`](#schema-InputItem) |
| <a id="schema-DocumentList"></a>`DocumentList` | [`Document`](#schema-Document) |
| <a id="schema-DocumentVersionList"></a>`DocumentVersionList` | [`DocumentVersion`](#schema-DocumentVersion) |
| <a id="schema-RevisionList"></a>`RevisionList` | [`Revision`](#schema-Revision) |
| <a id="schema-CheckList"></a>`CheckList` | [`ReportCheck`](#schema-ReportCheck) |
| <a id="schema-OutputList"></a>`OutputList` | [`Output`](#schema-Output) |
| <a id="schema-ApprovalList"></a>`ApprovalList` | [`Approval`](#schema-Approval) |
| <a id="schema-ReceivedList"></a>`ReceivedList` | [`ReceivedReport`](#schema-ReceivedReport) |
| <a id="schema-EvidenceList"></a>`EvidenceList` | [`EvidenceTask`](#schema-EvidenceTask) |
| <a id="schema-EvidenceSubmissionList"></a>`EvidenceSubmissionList` | [`EvidenceSubmission`](#schema-EvidenceSubmission) |
| <a id="schema-ConfirmationList"></a>`ConfirmationList` | [`Confirmation`](#schema-Confirmation) |
| <a id="schema-DictionaryList"></a>`DictionaryList` | [`Dictionary`](#schema-Dictionary) |
| <a id="schema-BackupCheckList"></a>`BackupCheckList` | [`BackupCheck`](#schema-BackupCheck) |
| <a id="schema-PcCommandList"></a>`PcCommandList` | [`PcCommand`](#schema-PcCommand) |
| <a id="schema-DeliveryList"></a>`DeliveryList` | [`DeliverySummary`](#schema-DeliverySummary) |
| <a id="schema-JobList"></a>`JobList` | [`Job`](#schema-Job) |

<a id="schema-UploadLink"></a>
#### 업로드 파일 연결 요청 — `UploadLink`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `upload_id` | UUID | 필수 / 불허 | 업로드 식별자 |
| `initial_classification` | `L1` 또는 `L2` 또는 `L3` | 선택 / 불허 | 최초 기밀 등급 |
| `initial_classification` | 문자열(L1/L2/L3) | 직접 입력일 때 필수, 그 외 생략 | 직접 입력 자료의 최초 등급. 자동 수집·PC 확보는 출처와 소유 경계별 기본값을 사용한다. |

<a id="schema-ReviewerAssignment"></a>
#### 독립 검토자 배정 정보 — `ReviewerAssignment`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `report_id` | UUID | 필수 / 불허 | 보고서 식별자 |
| `reviewer_id` | UUID | 필수 / 불허 | 업무별 독립 보고서 검토자 식별자 |
| `revision_id` | UUID | 필수 / 불허 | 정식 보고서 버전 식별자 |
| `pending_review_id` | UUID / null | 필수 / 허용 | 현재 검토 대기 요청 식별자 |

<a id="schema-CorrectionRequest"></a>
#### 정정 요청 상태 — `CorrectionRequest`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `id` | UUID | 필수 / 불허 | 독립 증빙 판정자 식별자 |
| `confirmation_id` | UUID | 필수 / 불허 | 독립 증빙 판정자 식별자 |
| `status` | 문자열(열거값) | 필수 / 불허 | 정정 요청의 상태 |
| `reason` | 문자열 | 필수 / 불허 | 채널 연결 인증 요청의 위조 방지 검증 값. |
| `created_at` | UTC 시각 | 필수 / 불허 | 생성 시각 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `pending` | 관리자 정정 검토 대기 |
| `status` | `resolved` | 정정 처리 완료 |

<a id="schema-InputFailure"></a>
#### 실제 선택 자료 확보 실패 기록 — `InputFailure`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `error_code` | 문자열(열거값) | 필수 / 불허 | 실패 원인 식별 코드 |
| `upload_id` | UUID | 선택 / 불허 | 독립 증빙 판정자 식별자 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `error_code` | `UPLOAD_FAILED` | 선택 파일 업로드 실패 |
| `error_code` | `SOURCE_ACCESS_FAILED` | 선택 자료 접근 실패 |
| `error_code` | `SOURCE_COLLECTION_FAILED` | 선택 자료 수집 실패 |
| `error_code` | `EXTRACTION_FAILED` | 자료 본문 추출 실패 |
| `error_code` | `PC_OFFLINE` | PC 브라우저 미접속 |
| `error_code` | `PC_REAUTH_REQUIRED` | PC 폴더 재승인 필요 |
| `error_code` | `PC_PERMISSION_REVOKED` | PC 폴더 접근 권한 회수 |

<a id="schema-ChannelConnectionInput"></a>
#### 외부 알림 채널 인증 시작 입력 — `ChannelConnectionInput`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `provider` | 문자열(열거값) | 필수 / 불허 | 외부 서비스 제공자 |
| `credential` | 문자열 | 선택 / 불허 | 외부 채널 인증 자격 증명(민감 정보)<br>- 요청 전용 |
| `return_to` | 문자열 | 선택 / 불허 | 채널 연결 인증 요청의 위조 방지 검증 값. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `provider` | `slack` | Slack 알림 채널 |
| `provider` | `discord` | Discord 알림 채널 |

<a id="schema-ChannelConnection"></a>
#### 외부 채널 인증·연결 결과 — `ChannelConnection`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `status` | 문자열(열거값) | 필수 / 불허 | 외부 채널 인증·연결 결과의 처리 상태 |
| `authorization_url` | 문자열 / null | 필수 / 허용 | 외부 서비스 동의 화면 주소 |
| `integration_id` | UUID / null | 필수 / 허용 | 외부 연동 식별자 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `status` | `authorization_required` | 외부 서비스 동의 필요 |
| `status` | `connected` | 연동 확인 |
| `status` | `verification_failed` | 연동 검증 실패 |

<a id="schema-ChannelConnectionCallback"></a>
#### 외부 채널 인증 완료 입력 — `ChannelConnectionCallback`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `provider` | 문자열(열거값) | 필수 / 불허 | 외부 서비스 제공자 |
| `code` | 문자열 | 필수 / 불허 | 채널 연결 인증 요청의 위조 방지 검증 값. |
| `state` | 문자열 | 필수 / 불허 | 채널 연결 인증 요청의 위조 방지 검증 값. |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `provider` | `slack` | Slack 알림 채널 |
| `provider` | `discord` | Discord 알림 채널 |

<a id="schema-BackupList"></a>
#### 복구용 백업 묶음 목록 — `BackupList`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `items` | [`BackupPackage`](#schema-BackupPackage) 목록 | 필수 / 불허 | 복구용 백업 묶음의 조회 항목 목록. |
| `next_cursor` | 문자열 / null | 필수 / 허용 | 다음 목록 조회 위치 키 |

<a id="schema-EvidenceCondition"></a>
#### 확정 증빙 조건 — `EvidenceCondition`

- 확정 증빙 조건.
- 규칙 A 전달/B 해줘 Gmail 접수/C 해당 수신자 본인 확인/독립 판정.
- AI·범용 스크립트 없음.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `description` | 문자열 | 필수 / 불허 | 조건 설명<br>- 최소 길이 1<br>- 최대 길이 4000 |
| `required_information` | [`EvidenceFieldDefinition`](#schema-EvidenceFieldDefinition) 목록 | 필수 / 불허 | 타입 있는 필수 입력 정의<br>- 최대 항목 수 30 |
| `allow_links` | 참/거짓 | 필수 / 불허 | 링크 제출 허용 |
| `rule_key` | 문자열(열거값) | 필수 / 불허 | 승인 조건의 판정 규칙 |
| `rule_parameters` | [`EvidenceDeliveryParameters`](#schema-EvidenceDeliveryParameters) / [`EvidenceGmailParameters`](#schema-EvidenceGmailParameters) / [`EvidenceReceiptParameters`](#schema-EvidenceReceiptParameters) / [`Empty`](#schema-Empty) (정확히 하나) | 필수 / 불허 | 해당 규칙에 맞는 검증된 매개변수 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `rule_key` | `delivery` | 규칙 A 전달 |
| `rule_key` | `gmail_send` | 규칙 B 시스템 송신 |
| `rule_key` | `receipt_confirmation` | 규칙 C 명시 수신 |
| `rule_key` | `manual` | 독립 사람 판정 |

**조건부 검증**

- `rule_key` = `delivery` → `rule_parameters`: [`EvidenceDeliveryParameters`](#schema-EvidenceDeliveryParameters)
- `rule_key` = `gmail_send` → `rule_parameters`: [`EvidenceGmailParameters`](#schema-EvidenceGmailParameters)
- `rule_key` = `receipt_confirmation` → `rule_parameters`: [`EvidenceReceiptParameters`](#schema-EvidenceReceiptParameters)
- `rule_key` = `manual` → `rule_parameters`: [`Empty`](#schema-Empty)

### 4.9 추가 계약 구조

| 데이터 계약 | 스키마명 |
|---|---|
| [버전별 PDF 보존 선택 기록](#schema-BackupPreservationChoice) | `BackupPreservationChoice` |
| [검증 PDF 단독 보존 선택](#schema-BackupPreservationInput) | `BackupPreservationInput` |
| [승인 가능한 실제 후속 업무](#schema-ConfirmedFollowup) | `ConfirmedFollowup` |
| [승인 스냅샷에 고정하는 확정 JSON 구조](#schema-ConfirmedReportBody) | `ConfirmedReportBody` |
| [규칙 A 전달: 배정 담당자의 명시 제출 및 조건 충족](#schema-EvidenceDeliveryParameters) | `EvidenceDeliveryParameters` |
| [조건에 고정되는 제한된 필수 입력 항목](#schema-EvidenceFieldDefinition) | `EvidenceFieldDefinition` |
| [규칙 B 송신: 승인된 지정 대상 Gmail 메시지 접수 근거](#schema-EvidenceGmailParameters) | `EvidenceGmailParameters` |
| [규칙 C 수신: 지정 가입 수신자 본인의 명시 확인](#schema-EvidenceReceiptParameters) | `EvidenceReceiptParameters` |
| [인증된 수신자 본인의 업무별 설정과 개인 기본값](#schema-WorkflowNotificationPreference) | `WorkflowNotificationPreference` |
| [본인 업무별 간격 변경](#schema-WorkflowNotificationPreferencePatch) | `WorkflowNotificationPreferencePatch` |

<a id="schema-BackupPreservationChoice"></a>
#### 버전별 PDF 보존 선택 기록 — `BackupPreservationChoice`

- 버전별 PDF 보존 선택 기록.
- 외부 사본 삭제·서버 즉시 삭제·기한 연장 없음.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `revision_id` | UUID | 필수 / 불허 | 선택 버전 ID |
| `choice` | 문자열(열거값) | 필수 / 불허 | 선택 결과 |
| `chosen_at` | UTC 시각 | 필수 / 불허 | 확정 시각 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `choice` | `pdf_only` | PDF 단독 보존 선택 |

<a id="schema-BackupPreservationInput"></a>
#### 검증 PDF 단독 보존 선택 — `BackupPreservationInput`

- 검증 PDF 단독 보존 선택.
- 해당 버전의 복구 경고 종료만 요청.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `choice` | 문자열(열거값) | 필수 / 불허 | 검증 PDF 단독 보존 선택의 choice 구분. |
| `confirmed` | 고정값 `true` | 필수 / 불허 | 복원 제한과 예정 삭제를 확인함<br>- 고정값 `True` |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `choice` | `pdf_only` | PDF만 보존하고 예정 삭제 수용 |

<a id="schema-ConfirmedFollowup"></a>
#### 승인 가능한 실제 후속 업무 — `ConfirmedFollowup`

- 승인 가능한 실제 후속 업무.
- 기한·독립 판정자 필요 여부는 양식 및 검증 규칙에 따라 서버 검사.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `action_key` | 문자열 | 필수 / 불허 | 승인 보고서에 고정한 후속 조치 식별 키 |
| `description` | 문자열 | 필수 / 불허 | 설명 |
| `assignee_id` | UUID | 필수 / 불허 | 서버가 확인한 가입 담당자 ID |
| `deadline_at` | UTC 시각 / null | 필수 / 허용 | 마감 시각 |
| `conditions` | [`EvidenceCondition`](#schema-EvidenceCondition) | 필수 / 불허 | 승인 스냅샷에 고정한 확정 증빙 조건. |
| `judge_id` | UUID / null | 필수 / 허용 | 독립 증빙 판정자 식별자 |
| `source_refs` | [`SourceRef`](#schema-SourceRef) 목록 | 선택 / 불허 | 후속 업무 후보의 원문 근거<br>- 최대 항목 수 100 |

<a id="schema-ConfirmedReportBody"></a>
#### 승인 스냅샷에 고정하는 확정 JSON 구조 — `ConfirmedReportBody`

- 승인 스냅샷에 고정하는 확정 JSON 구조.
- 공개 범위별 projection은 서버에서 수행.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `body_format` | `template_data_v2` | V2 필수 / 불허 | `ConfirmedTemplateDataV2` 분기 표시 |
| `data` | `FlowContent` | V2 필수 / 불허 | 확정 데이터 |
| `layout_patch` | `LayoutPatch` | V2 필수 / 불허 | 배치 변경 |
| `sections` | `ReportSection` 목록 | 기존 형식 필수 / 불허 | `ConfirmedReportBody`의 `LegacyConfirmedReportBody` 분기에서만 사용한다. |
| `followups` | [`ConfirmedFollowup`](#schema-ConfirmedFollowup) 목록 | 필수 / 불허 | 확정 후속 업무 |

<a id="schema-EvidenceDeliveryParameters"></a>
#### 규칙 A 전달: 배정 담당자의 명시 제출 및 조건 충족 — `EvidenceDeliveryParameters`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `require_link` | 참/거짓 | 필수 / 불허 | 링크 필수 여부 |
| `require_description` | 참/거짓 | 필수 / 불허 | 설명 필수 여부 |

<a id="schema-EvidenceFieldDefinition"></a>
#### 조건에 고정되는 제한된 필수 입력 항목 — `EvidenceFieldDefinition`

- 조건에 고정되는 제한된 필수 입력 항목.
- 실행 코드가 아니다.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `key` | 문자열 | 필수 / 불허 | 조건 내 고유 키<br>- 최소 길이 1<br>- 최대 길이 100 |
| `label` | 문자열 | 필수 / 불허 | 사용자 표시명<br>- 최소 길이 1<br>- 최대 길이 200 |
| `type` | 문자열(열거값) | 필수 / 불허 | 텍스트/숫자/정수/참거짓/날짜/URL |
| `required` | 참/거짓 | 필수 / 불허 | 필수값 여부 |

**열거값 의미**

| 필드 | 코드 | 의미 |
|---|---|---|
| `type` | `text` | 문자열 |
| `type` | `number` | 숫자 |
| `type` | `integer` | 정수 |
| `type` | `boolean` | 참/거짓 |
| `type` | `date` | 날짜 |
| `type` | `url` | URL |

<a id="schema-EvidenceGmailParameters"></a>
#### 규칙 B 송신: 승인된 지정 대상 Gmail 메시지 접수 근거 — `EvidenceGmailParameters`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `recipient_email` | 이메일 | 필수 / 불허 | 승인 당시 지정된 송신 대상 |

<a id="schema-EvidenceReceiptParameters"></a>
#### 규칙 C 수신: 지정 가입 수신자 본인의 명시 확인 — `EvidenceReceiptParameters`

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `recipient_user_id` | UUID | 필수 / 불허 | 전달 당시 가입한 지정 수신자 |
| `recipient_email` | 이메일 | 필수 / 불허 | 승인된 전달 대상 이메일 |

<a id="schema-WorkflowNotificationPreference"></a>
#### 인증된 수신자 본인의 업무별 설정과 개인 기본값 — `WorkflowNotificationPreference`

- 인증된 수신자 본인의 업무별 설정과 개인 기본값.
- 제외·부재·임박 정책은 발행 직전 적용.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `workflow_id` | UUID | 필수 / 불허 | 업무 ID |
| `user_id` | UUID | 필수 / 불허 | 본인 사용자 ID |
| `interval_min` | 정수 / null | 필수 / 허용 | 인증된 수신자 본인의 업무별 반복 알림 간격(분). null이면 개인 기본값 사용.<br>- 값: 최솟값 5<br>- 값: 최댓값 120 |
| `default_interval_min` | 정수 | 필수 / 불허 | 본인의 기본 간격 분<br>- 최솟값 5<br>- 최댓값 120 |
| `effective_interval_min` | 정수 | 필수 / 불허 | 업무별 값 또는 개인 기본값(임박·제외·외부 한도 적용 전)<br>- 최솟값 5<br>- 최댓값 120 |

<a id="schema-WorkflowNotificationPreferencePatch"></a>
#### 본인 업무별 간격 변경 — `WorkflowNotificationPreferencePatch`

- 본인 업무별 간격 변경. null이면 재설정 행을 제거하고 개인 기본값 사용.

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `interval_min` | 정수 / null | 필수 / 허용 | 인증된 수신자 본인의 업무별 반복 알림 간격(분). null은 개인 기본값으로 복귀.<br>- 값: 최솟값 5<br>- 값: 최댓값 120 |

### 4.10 서비스 운영 데이터 계약

모든 운영 DTO는 `additionalProperties: false`이다. 다음 표의 필드는 모두 필수이며 null 허용 여부는 명시한다. 실제 JSON 구조의 기준은 [OpenAPI](openapi.yaml)다.

<a id="schema-OpsTeam"></a>
#### OpsTeam

팀 기본 정보

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `id` | string · uuid | 팀 ID |
| `name` | string | 팀 이름; minLength=1; maxLength=100 |
| `status` | string | 팀 상태; active, retired |
| `active_member_count` | integer · int64 | 활성 구성원 수; minimum=0 |
| `active_admin_count` | integer · int64 | 활성 팀 관리자 수; minimum=0 |
| `revision` | integer · int64 | 팀 변경 버전; minimum=1 |
| `purge_due_at` | UTC 시각 / null | 팀 데이터 삭제 기한. active이면 null, retired이면 예정 시각. |

<a id="schema-OpsTeamList"></a>
#### OpsTeamList

페이지별 팀 목록과 전체 팀 수. 활성 팀과 제거 후 삭제 대기 팀을 포함하고 영구 삭제된 팀은 제외한다. 커서와 페이지 크기는 전체 팀 수에 영향을 주지 않는다.

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `total_count` | integer · int64 | 필수, minimum=0. 활성 팀과 삭제 대기 팀의 전체 수 |
| `items` | array of OpsTeam | 팀 목록; maxItems=100 |
| `next_cursor` | string/null | 불투명 다음 커서 |

응답의 `data` 예시: `{"total_count": 0, "items": [], "next_cursor": null}`.

<a id="schema-OpsTeamMember"></a>
#### OpsTeamMember

팀의 기존 소속 한 건. `state`는 `inactive`, `member`, `admin` 중 하나다. `absent`는 소속 행이 없으므로 목록에 나오지 않는다.

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `user_id` | string · uuid | 가입 사용자 ID |
| `state` | string | 현재 소속 상태; inactive, member, admin |

<a id="schema-OpsTeamMembers"></a>
#### OpsTeamMembers

팀별 기존 소속과 조회 기준 revision

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `org_id` | string · uuid | 팀 ID |
| `revision` | integer · int64 | 조회한 팀 변경 버전; minimum=1 |
| `items` | array of OpsTeamMember | 기존 소속 목록; maxItems=100 |
| `next_cursor` | string/null | 불투명 다음 커서 |

<a id="schema-OpsUserLookup"></a>
#### OpsUserLookup

가입 계정을 찾기 위한 정확한 이메일 조회 요청

| 필드 | 타입 | 필수 / null | 의미·제약 |
|---|---|---|---|
| `email` | string · email | 필수 / 불허 | 완전 일치 조회. 요청 본문을 로그에 남기지 않는다. |
| `org_id` | UUID | 선택 / 불허 | 해당 팀의 현재 소속 상태도 조회할 때 지정한다. |

<a id="schema-OpsUserTeamMembership"></a>
#### OpsUserTeamMembership

정확한 이메일 조회 결과의 선택 팀 소속

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `org_id` | string · uuid | 조회한 팀 ID |
| `state` | string | 현재 상태; absent, inactive, member, admin |

<a id="schema-OpsUserLookupResult"></a>
#### OpsUserLookupResult

정확한 이메일 조회 결과. 가입 계정이 없으면 `user_id=null`; 팀 소속을 요청하지 않았거나 가입 계정이 없으면 `membership=null`.

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `user_id` | UUID / null | 가입 계정 UUID. 미가입이면 null. |
| `membership` | [`OpsUserTeamMembership`](#schema-OpsUserTeamMembership) / null | 요청한 팀의 현재 소속 상태. |

<a id="schema-OpsTeamCreate"></a>
#### OpsTeamCreate

팀 등록; 초기 팀 관리자 지정

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `name` | string | 공백 제거 후 1~100자; minLength=1; maxLength=100 |
| `initial_admin_user_id` | string · uuid | 운영 등록 절차에서 확인한 유효 가입자의 UUID |

<a id="schema-OpsTeamRetire"></a>
#### OpsTeamRetire

팀 제거

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `expected_revision` | integer · int64 | 조회한 팀 변경 버전; minimum=1 |

<a id="schema-OpsMembershipSet"></a>
#### OpsMembershipSet

팀 구성원/관리자 변경

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `expected_revision` | integer · int64 | 조회한 팀 변경 버전; minimum=1 |
| `expected_state` | string | 현재 소속 상태; absent, inactive, member, admin |
| `state` | string | 목표 소속 상태; inactive, member, admin |

<a id="schema-OpsAiUsage"></a>
#### OpsAiUsage

선택한 UTC 기간의 AI 사용량

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `confirmed_input_tokens` | integer · int64 | 확인 입력 토큰; minimum=0 |
| `confirmed_output_tokens` | integer · int64 | 확인 출력 토큰; minimum=0 |
| `confirmed_cost_microusd` | integer · int64 | 확인 비용 micro-USD; minimum=0 |
| `reserved_cost_microusd` | integer · int64 | reserved/unknown의 미정산 예약 비용; minimum=0 |
| `unknown_attempt_count` | integer · int64 | 사용량 미확인 시도 수; minimum=0 |

<a id="schema-OpsStorageUsage"></a>
#### OpsStorageUsage

기준 시각의 논리 저장량

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `used_bytes` | integer · int64 | 유효 논리 참조의 파일 크기 합; 물리 사용량 아님; minimum=0 |
| `reserved_bytes` | integer · int64 | 유효 미정산 업로드 예약 바이트; minimum=0 |

<a id="schema-OpsUsage"></a>
#### OpsUsage

`scope`에 따라 서로 다른 응답을 반환한다. 각 스키마의 상세 필수 조건은 OpenAPI를 따른다.

| scope | 필드 | 의미 |
|---|---|---|
| `service` | `as_of`, `storage`, `physical` | 논리 사용량 합계와 별도 S3 물리 사용량 |
| `user` | `as_of`, `user_id`, `storage` | 선택한 개인의 논리 사용량 |
| `team` | `as_of`, `org_id`, `single_team`, `multi_team` | 현재 구성원 중 단일·다중 팀 소속자의 논리 사용량 |

`storage`, `single_team`, `multi_team`은 각각 사용량과 예약량을 포함하는 `OpsStorageUsage`다. 서비스 범위의 `physical`은 설정된 S3 버킷의 현재·이전 객체 버전 크기를 페이지별로 합산하며 삭제 표식은 제외한다. `physical.as_of`는 S3 측정 시각이고 응답 최상위 `as_of`는 별도의 DB 논리 집계 시각이다. 조회 실패는 `unavailable`과 NULL로 표시하며 0으로 대체하지 않는다.

<a id="schema-OpsUserAiUsage"></a>
#### OpsUserAiUsage

한 사용자의 AI 사용량. 팀별 합계와 개인 업무 원문은 포함하지 않는다.

| 필드 | 타입 | 의미·제약 |
|---|---|---|
| `user_id` | string · uuid | 조회한 활성 사용자 ID |
| `period_start` | string · date-time | 조회 기간 시작 포함 |
| `period_end` | string · date-time | 조회 기간 종료 미포함 |
| `as_of` | string · date-time | UTC DB 집계 기준 시각 |
| `coverage` | string | 조회 기간의 귀속 완전성. `complete` 또는 `partial` |
| `ai` | OpsAiUsage | 확인 토큰·마이크로 USD 비용·예약 비용·미확인 건수 |

### 4.11 출력 레이아웃 간격

`PrintLayout.charts.*.legend_inset_pt`는 구성비 막대 차트 범례의 좌우 내부 여백(pt)이다. 선택 속성이며 0~32pt를 허용하고 생략하면 기존 기본값 0을 유지한다. D11-01 v3 `service_composition`은 12pt를 사용한다. 공통 Drawing 경로를 통해 PDF와 SVG에 적용되며, 페이지 여백·막대값·글꼴 크기 설정과는 별개다.

## 5. 주요 요청 예시와 구현 경계

### 5.1 수정과 승인

```http
POST /api/v1/review-requests/{review_id}/approve
Idempotency-Key: <unique-key>
X-CSRF-Token: <csrf>
Content-Type: application/json

{"expected_revision_id":"11111111-1111-4111-8111-111111111111","expected_config_digest":"0000000000000000000000000000000000000000000000000000000000000000"}
```

- 승인 전 실제 첨부와 대상별 PDF를 확보한다. 서버는 최신 Revision, 서버에 저장된 dirty 상태, 독립 권한과 승인 대상 구성을 같은 트랜잭션에서 검증한다. 승인 성공은 Approval ID와 후속 메시지/저장 ID를 돌려주지만 Gmail 접수 성공을 뜻하지 않는다.
- 작성자 지연 편집 요청의 `observed_review_id`와 `observed_approval_id`로 경합을 확인한다. `EditSession.status=awaiting_choice`가 오면 UI에서 기존 승인 사실과 계속/중단 선택을 표시한다.
- `/choice` 계속 응답은 `waiting_slot`일 수 있으며 실제 `editing` 전에는 변경 내용 저장을 금지한다. 아직 서버에 도달하지 않은 변경은 클라이언트 임시 데이터로만 보존한다. `/settings` 표시 방식 변경은 Revision/승인/권한을 바꾸지 않는다.

### 5.2 파일과 PC

- `POST /uploads`로 목적·대상·신고 크기·이름·형식을 등록한다. 2 GiB는 사용자별 독립 논리 파일 참조의 바이트 합이다. 같은 50 MB 바이트를 독립 참조 3개로 등록하면 150 MB이며 기존 참조 재사용·조회는 재계량하지 않는다.
- 실제 저장 객체는 SHA-256 중복 제거가 가능하나 다른 사용자 파일의 존재나 접근 권한을 노출하지 않는다. 원본·음성·보고서 파일·PDF·첨부·서버 복구용 파일을 계량하며 증빙 원본은 영구·임시 업로드/다운로드/보존 모두 제공하지 않는다.
- 증빙 링크·설명·필수 입력값·시스템 기록·판정 근거 및 가능한 최소 외부 파일 버전/해시만 DB에 90일 저장한다. 외부 링크 자동 접근은 필수가 아니며 접근 불가 시 독립 검토자가 확인한다. SSRF를 방지한다.
- 예약 ID를 이용해 `PUT /uploads/{upload_id}/content`에서 실제 바이트/해시를 확인한 뒤 같은 소유자의 대상 입력·백업·PC 결과에 한 번만 연결한다. input 목적은 run_id/input_id 필수. 확정 논리 참조와 사용량 반영, 예약 해제는 트랜잭션으로 처리한다.
- 실패·만료·취소 시 임시 객체를 정리한다. `/inputs/{input_id}/failure`는 서버 확인과 클라이언트 보고를 구분하고 Error 구조를 저장한다. 승인 첨부는 실제 바이트를 승인 전에 확보한다.

- PC는 활성 기기 heartbeat → `/devices/{id}/commands` → claim → 실제 브라우저 권한 확인/읽기·쓰기 → 결과 전송 순으로 처리한다. claim은 사용자 업무 슬롯이나 Worker 실행권과 다르다. 사용자 계정·기기·소스·권한·요청 기한을 확인한다.
- 서버는 PC 절대 경로/폴더 핸들을 직접 읽지 않는다. 쓰기 성공 결과에는 실제 외부 파일 참조와 해시를 포함한다. 미접속과 권한 거절은 오류 코드로 구분하며 불명확한 쓰기는 확인 없이 반복하지 않는다.

- 녹음 chunk는 multipart `file`과 seq, chunk_key, offset_ms, duration_ms, sha256으로 전달한다. URI seq와 body seq가 일치해야 한다. 서버 수신 확인에 포함된 seq만 로컬 사본을 정리한다.
- `finish`는 기록된 구간과 누락 정보를 확정해 전사를 등록한다. 전사 GET만 제공하며 전사 수정 API는 만들지 않는다.

**브라우저 기능 지원 기준**

| 기능 | 초기 검증 환경 / 실패 처리 |
|---|---|
| 공통 | 데스크톱 Chrome·Edge 최신 안정판 및 직전 주요 버전, HTTPS/허용 localhost. 다른 브라우저는 기능별 검사. |
| PC | File System Access API·실제 권한 확인. 미지원이면 직접 입력 또는 지원 환경 안내. 핸들 보관=권한 아님. |
| 녹음 | MediaRecorder, WebM/Opus 우선·실제 지원 형식 검사. 기존 5초·120분·256 MiB(실제 허용량과 낮은 값) 유지. 80% 도달 시 사전 경고. |
| 저장·소리 | IndexedDB 저장 실패 안전 중단. Web Audio 자동 재생 제한은 사용자의 조작으로 해제 가능한 경우만; 불가하면 시각 알림 유지. |
| 실시간 | EventSource 재연결·복귀 후 REST 최신 조회. 미지원 시 최신 상태를 수동 조회하도록 안내. |

브라우저 미지원과 권한 거절은 HTTP 요청 전에 해당 기능 화면에서 안내한다. 서버가 PC 직접 접근하거나 브라우저 종료 후 녹음·알림음을 보장하지 않는다.

### 5.3 보고서·증빙·알림

- `input_modes`: 실제 선택한 녹음(`recording`), 자동 수집(`automatic`), 직접 입력(`direct`). `InputSelection`은 실제 선택 대상, `SelectionClosed`는 선택 종료를 기록한다.
- 선택 종료·목록 확정·필수 역할의 유효 입력 및 유효 입력 1개 이상을 서버가 함께 검사한다. 선택 역할 누락은 표시 후 진행할 수 있다. 역할이 없는 기존 양식은 전체 비제외 선택 입력 유효 규칙을 유지한다. 검색 0건은 실제 실패로 기록하지 않고 생성 Job 중복 등록을 금지한다.
- `ReportBody`는 미확정 담당자·기한·증빙 조건의 후보/근거를 허용한다. `ConfirmedReportBody`는 승인 시 서버에서 실제 가입자·필수 항목·권한을 검증한다. `SourceRef.locator`는 원문 내부 위치다. 입력 역할의 필수 여부는 양식 작성자가 버전별로 정하며, 전사 편집·AI 재생성은 제공하지 않는다.

- `/approvals/{approval_id}/delivery`: 승인별 개별 메시지 접수·실패·불명확과 외부 저장 결과를 구분한다. P-03 핵심 대상 접수 후 증빙 활성화는 BR-10/11과 상태 전이 7~8절을 따른다.
- `EvidenceSubmit`은 링크·설명·정의된 값만 입력한다. 증빙 파일 업로드/다운로드 및 AI 증빙 계약은 없다. `EvidenceDecision`은 실제 제출 또는 유효 Gmail/수신 확인 이벤트를 근거로 기록한다.
- `POST /requests/{request_id}/acknowledge`는 일반 확인만 저장한다. 실제 수신 확인은 `/received-reports/{recipient_id}/confirm`으로 구분한다.
- 개인 업무별 알림 간격은 `/workflows/{workflow_id}/notification-preferences`에서 본인만 변경한다.
- 알림 이미지: 공통 정적 마스코트를 웹앱 UI 및 외부 채널 메시지에 포함한다. 마스코트 전용 API·DB·응답 필드는 추가하지 않으며 이미지 실패와 요청 상태는 독립이다.

AI 입력 한도 및 비용은 상태 전이 4절이 기준이다. 한도를 초과한 Job의 Error를 조회해 사용자에게 구체 원인과 입력 범위 변경 또는 운영 확인을 안내한다. 이미 성공한 초안은 다시 생성하지 않는다. `Job.result_ref`는 실제 결과 레코드 참조이며 `Confirmation.request_id`는 업무 요청 ID다. HTTP 추적 ID와 구분한다.

### 5.4 백업·보존

- `BackupCheck`는 PDF 존재, 바이트 일치, JSON/서명 목록 존재, 무결성, 복원 가능 여부를 구분한다.
- `BackupPreservationInput`은 해당 버전의 PDF 단독 보존 선택이며 즉시 삭제·기한 연장·다른 버전 변경이 아니다. PDF 미확보 경고와 복구 경고의 종료 조건은 BR-17 및 상태 전이 9절을 따른다.

## 6. 상세 설계 및 검증 범위

- 계약의 UUID·시각·필수 값·enum은 OpenAPI 기반 타입으로 검증하되 서버가 업무별 인가·상태·무결성을 다시 검증한다. `json` 조건/설정/양식의 세부 허용 규칙은 실제 양식과 제공자 계약에 맞춰 구체화한다.
- P-01~12는 확정 정책이다. 입력 유형별 필수 식별자, 반려 입력, 증빙 rule_key별 rule_parameters는 OpenAPI의 조건부 스키마와 서버 검사로 확인한다. 기본 제공 양식 4종은 [상세 기능 §2](feature-specification.md#2-반복-보고-업무와-양식)를 따르며 운영 자원·시간 설정은 별도 검증한다.
- OAuth redirect/cookie/CSRF, actual MIME/첨부·파일 검증·OpenAPI 생성 타입, 오류 응답·SSE·PC·다중 탭은 실제 구현 후 통합 검증한다. /health는 최소 상태만 제공하며 배포·보안 상세는 ARCH-04/05 담당 팀 범위다.
- BE `main`의 `c47e8e24`에서 `docs/openapi.yaml`과 경로·메서드·스키마 구조를 대조했다. 설명과 문서 버전은 별도로 관리한다. 실제 배포 응답은 환경별로 검증한다.

## 7. OpenAPI 읽는 법과 용어

| 용어 | 의미 |
|---|---|
| `paths` / `operationId` / `tags` | - API 경로와 HTTP 메서드<br>- 각 API 기능의 고유 이름(한국어 summary와 함께 확인)<br>- 관련 기능 묶음 |
| `summary` / `description` | - 기능의 짧은 설명<br>- 세부 계약·권한·유스케이스 참조 |
| `parameters` / `requestBody` / `responses` | - 경로·조회·헤더 입력<br>- 요청 본문<br>- HTTP 상태별 응답 |
| `components.schemas` / `components.responses` / `$ref` | - 재사용 데이터 구조<br>- 재사용 HTTP 응답 정의<br>- 정의 위치에 대한 참조(중복 작성 방지) |
| GET / POST / PATCH / PUT / DELETE | - 조회 / 등록 또는 명령 실행 / 일부 변경 / 지정 자원 내용 전달·대체 / 삭제 |
| `cursor`, `limit`, `items`, `next_cursor`, `q` | - 조회 시작 위치 / 조회 개수 제한 / 조회 목록 / 다음 위치 / 검색어 |
| `data`, `request_id`, `server_time`, `state_version` | - 성공 결과 / 서버 요청 식별자 / 서버 기준 시각 / 사용자별 확정 상태 변경 번호 |
| `Idempotency-Key`, `X-CSRF-Token`, `Origin`, `Cookie` | - 중복 요청 방지 키 / 요청 위조 방지 토큰 / 요청 출처 / 브라우저 세션 쿠키 |
| `HttpOnly`, `Secure`, `SameSite=Lax`, `OAuth state`, `PKCE`, `OIDC` | - JS에서 쿠키 접근 제한 / HTTPS 전달 / 교차 사이트 전송 제한 / 인증 요청 위조 방지 값 / 인증 코드 탈취 방지 절차 / 계정 식별 규격 |
| REST / SSE / EventSource / `Last-Event-ID` / `heartbeat` | - 요청·응답 API / 서버에서 브라우저로 이벤트 전송 / 브라우저 SSE 수신 도구 / 마지막 수신 이벤트 ID / 연결 또는 편집 활성 신호 |
| `claim`, `seq`, `staged`, `dirty`, `draft`, `Revision` | - PC 조작 실행권 획득 / 조각 순번 / 검증 후 연결 전 / 미확정 변경 여부 / 미확정 편집 내용 / 정식 버전 |
| `MIME`, `multipart`, `binary`, `manifest`, `SHA-256` | - 파일·메일 내용 형식 / 여러 입력과 파일을 함께 전달하는 형식 / 파일 바이트 / 서명된 백업 목록 / 바이트 동일성 비교용 해시 |
| `Retry-After`, `Cache-Control: no-store`, `BFF`, `DST` | - 제공자가 안내한 재요청 대기 시간 / 응답을 캐시에 저장하지 말라는 지시 / 프런트엔드 전용 백엔드 / 일광 절약 시간제 |
| Axios / TanStack Query / Zustand / BroadcastChannel / IndexedDB | - HTTP 클라이언트 / 서버 데이터 조회·캐시 / 공유 UI 상태 / 브라우저 탭 간 통신 / 브라우저 로컬 저장소 |

- OpenAPI 3.1은 기존 규격을 유지한다.
- 공식 [OpenAPI 3.1.0 명세](https://spec.openapis.org/oas/v3.1.0), [재사용 구성 요소](https://learn.openapis.org/specification/components.html), [GitHub REST API 공개 명세](https://github.com/github/rest-api-description), [FastAPI 태그 및 문서 UI](https://fastapi.tiangolo.com/tutorial/metadata/)를 이번 가독성 검토의 참조로 사용한다.
- 기존 OpenAPI 초안이 이 공개 명세의 특정 파일을 복제한 것은 아니다. Markdown은 정책·권한·행동을 읽는 계약서이며 YAML은 동일 계약의 기계 판독용 명세다.


## 8. 전체 API 색인

[OpenAPI](openapi.yaml)의 188개 경로와 212개 작업이다. 경로는 해당 명세로 연결한다. 상세 설명이 있는 작업은 ID로 이동할 수 있다.

| 메서드 | 경로 | operationId |
|---|---|---|
| GET | [`/me/nickname`](openapi.yaml#L40) | `getMyNickname` |
| PUT | [`/me/nickname`](openapi.yaml#L76) | `updateMyNickname` |
| GET | [`/reviewers/lookup`](openapi.yaml#L128) | `lookupReviewer` |
| GET | [`/reviewers/search`](openapi.yaml#L190) | `searchReviewers` |
| GET | [`/templates/mine`](openapi.yaml#L272) | `listMyTemplates` |
| POST | [`/templates/mine`](openapi.yaml#L310) | `createMyTemplate` |
| POST | [`/templates/mine/{template_id}/versions`](openapi.yaml#L361) | `createMyTemplateVersion` |
| PATCH | [`/templates/mine/{template_id}`](openapi.yaml#L437) | `setMyTemplateEnabled` |
| POST | [`/support/tickets`](openapi.yaml#L485) | `createSupportTicket` |
| GET | [`/support/tickets`](openapi.yaml#L544) | `listSupportTickets` |
| GET | [`/support/tickets/{ticket_id}`](openapi.yaml#L584) | `getSupportTicket` |
| GET | [`/ops/support/tickets`](openapi.yaml#L627) | `listOpsSupportTickets` |
| GET | [`/ops/support/tickets/{ticket_id}`](openapi.yaml#L677) | `getOpsSupportTicket` |
| POST | [`/ops/support/tickets/{ticket_id}/replies`](openapi.yaml#L743) | `createOpsSupportReply` |
| POST | [`/ops/auth/google/start`](openapi.yaml#L811) | `startOpsGoogleLogin` |
| GET | [`/ops/auth/google/callback`](openapi.yaml#L848) | `completeOpsGoogleLogin` |
| POST | [`/ops/auth/logout`](openapi.yaml#L885) | `logoutOps` |
| POST | [`/auth/google/start`](openapi.yaml#L943) | [`startGoogleLogin`](#op-startGoogleLogin) |
| GET | [`/auth/google/callback`](openapi.yaml#L1025) | [`completeGoogleLogin`](#op-completeGoogleLogin) |
| POST | [`/auth/logout`](openapi.yaml#L1104) | [`logout`](#op-logout) |
| GET | [`/me`](openapi.yaml#L1162) | [`getMe`](#op-getMe) |
| GET | [`/integrations`](openapi.yaml#L1224) | [`listIntegrations`](#op-listIntegrations) |
| POST | [`/integrations/{integration_id}/disconnect`](openapi.yaml#L1290) | [`disconnectIntegration`](#op-disconnectIntegration) |
| GET | [`/settings`](openapi.yaml#L1363) | [`getSettings`](#op-getSettings) |
| PATCH | [`/settings`](openapi.yaml#L1397) | [`updateSettings`](#op-updateSettings) |
| PUT | [`/settings/guide-progress`](openapi.yaml#L1458) | [`saveGuideProgress`](#op-saveGuideProgress) |
| GET | [`/settings/absences`](openapi.yaml#L1539) | [`listAbsences`](#op-listAbsences) |
| POST | [`/settings/absences`](openapi.yaml#L1604) | [`createAbsence`](#op-createAbsence) |
| PATCH | [`/settings/absences/{absence_id}`](openapi.yaml#L1685) | [`updateAbsence`](#op-updateAbsence) |
| DELETE | [`/settings/absences/{absence_id}`](openapi.yaml#L1749) | [`removeAbsence`](#op-removeAbsence) |
| GET | [`/sources`](openapi.yaml#L1804) | [`listSources`](#op-listSources) |
| POST | [`/sources`](openapi.yaml#L1869) | [`registerSource`](#op-registerSource) |
| POST | [`/sources/{source_id}/disconnect`](openapi.yaml#L1958) | [`disconnectSource`](#op-disconnectSource) |
| GET | [`/channels`](openapi.yaml#L2031) | [`listChannels`](#op-listChannels) |
| POST | [`/channels`](openapi.yaml#L2097) | [`connectChannel`](#op-connectChannel) |
| DELETE | [`/channels/{channel_id}`](openapi.yaml#L2200) | [`disconnectChannel`](#op-disconnectChannel) |
| GET | [`/templates/{template_id}`](openapi.yaml#L2265) | [`getTemplate`](#op-getTemplate) |
| GET | [`/dashboard`](openapi.yaml#L2344) | [`getDashboard`](#op-getDashboard) |
| GET | [`/workflows`](openapi.yaml#L2400) | [`listWorkflows`](#op-listWorkflows) |
| POST | [`/workflows`](openapi.yaml#L2475) | [`startWorkflow`](#op-startWorkflow) |
| GET | [`/workflows/{workflow_id}`](openapi.yaml#L2577) | [`getWorkflow`](#op-getWorkflow) |
| GET | [`/workflows/{workflow_id}/runs`](openapi.yaml#L2653) | [`listRuns`](#op-listRuns) |
| GET | [`/runs/{run_id}`](openapi.yaml#L2732) | [`getRun`](#op-getRun) |
| POST | [`/runs/{run_id}/resume`](openapi.yaml#L2784) | `resumeCompanyRun` |
| POST | [`/runs/{run_id}/end`](openapi.yaml#L2855) | [`endRun`](#op-endRun) |
| GET | [`/runs/{run_id}/jobs`](openapi.yaml#L2923) | [`listRunJobs`](#op-listRunJobs) |
| GET | [`/jobs/{job_id}`](openapi.yaml#L3020) | [`getJob`](#op-getJob) |
| POST | [`/jobs/{job_id}/retry`](openapi.yaml#L3112) | [`retryJob`](#op-retryJob) |
| GET | [`/schedules`](openapi.yaml#L3196) | [`listSchedules`](#op-listSchedules) |
| POST | [`/schedules`](openapi.yaml#L3264) | [`createSchedule`](#op-createSchedule) |
| PATCH | [`/schedules/{schedule_id}`](openapi.yaml#L3352) | [`updateSchedule`](#op-updateSchedule) |
| GET | [`/schedules/{schedule_id}/occurrences`](openapi.yaml#L3445) | [`listOccurrences`](#op-listOccurrences) |
| POST | [`/occurrences/{occurrence_id}/cancel`](openapi.yaml#L3522) | [`cancelOccurrence`](#op-cancelOccurrence) |
| POST | [`/uploads`](openapi.yaml#L3619) | [`reserveUpload`](#op-reserveUpload) |
| PUT | [`/uploads/{upload_id}/content`](openapi.yaml#L3712) | [`uploadContent`](#op-uploadContent) |
| DELETE | [`/uploads/{upload_id}`](openapi.yaml#L3810) | [`releaseUpload`](#op-releaseUpload) |
| GET | [`/runs/{run_id}/inputs`](openapi.yaml#L3874) | [`listInputs`](#op-listInputs) |
| POST | [`/runs/{run_id}/inputs`](openapi.yaml#L3957) | [`selectInput`](#op-selectInput) |
| PATCH | [`/runs/{run_id}/inputs/role-selection`](openapi.yaml#L4060) | [`replaceInputRoleSelection`](#op-replaceInputRoleSelection) |
| POST | [`/inputs/{input_id}/upload`](openapi.yaml#L4150) | [`attachInputUpload`](#op-attachInputUpload) |
| POST | [`/inputs/{input_id}/actions`](openapi.yaml#L4252) | [`resolveInput`](#op-resolveInput) |
| POST | [`/runs/{run_id}/input-selection/complete`](openapi.yaml#L4339) | [`completeInputSelection`](#op-completeInputSelection) |
| GET | [`/documents`](openapi.yaml#L4417) | [`listDocuments`](#op-listDocuments) |
| PATCH | [`/documents/{document_id}/tracking`](openapi.yaml#L4490) | [`setTracking`](#op-setTracking) |
| GET | [`/documents/{document_id}/versions`](openapi.yaml#L4577) | [`listDocumentVersions`](#op-listDocumentVersions) |
| GET | [`/documents/{document_id}/diff`](openapi.yaml#L4649) | [`diffDocument`](#op-diffDocument) |
| POST | [`/documents/{document_id}/restore`](openapi.yaml#L4712) | [`restoreDocument`](#op-restoreDocument) |
| GET | [`/files/{file_ref_id}`](openapi.yaml#L4802) | [`downloadFile`](#op-downloadFile) |
| POST | [`/devices/heartbeat`](openapi.yaml#L4867) | [`heartbeatDevice`](#op-heartbeatDevice) |
| GET | [`/devices/{device_id}/commands`](openapi.yaml#L4947) | [`listPcCommands`](#op-listPcCommands) |
| POST | [`/pc-commands/{command_id}/claim`](openapi.yaml#L5025) | [`claimPcCommand`](#op-claimPcCommand) |
| POST | [`/pc-commands/{command_id}/result`](openapi.yaml#L5124) | [`submitPcResult`](#op-submitPcResult) |
| POST | [`/runs/{run_id}/recordings`](openapi.yaml#L5221) | [`startRecording`](#op-startRecording) |
| PUT | [`/recordings/{recording_id}/chunks/{seq}`](openapi.yaml#L5312) | [`putAudioChunk`](#op-putAudioChunk) |
| GET | [`/recordings/{recording_id}`](openapi.yaml#L5391) | [`getRecording`](#op-getRecording) |
| POST | [`/recordings/{recording_id}/finish`](openapi.yaml#L5445) | [`finishRecording`](#op-finishRecording) |
| POST | [`/recordings/{recording_id}/interrupt`](openapi.yaml#L5538) | [`interruptRecording`](#op-interruptRecording) |
| GET | [`/transcripts/{transcript_id}`](openapi.yaml#L5605) | [`getTranscript`](#op-getTranscript) |
| GET | [`/reports/{report_id}`](openapi.yaml#L5684) | [`getReport`](#op-getReport) |
| GET | [`/reports/{report_id}/revisions`](openapi.yaml#L5765) | [`listReportRevisions`](#op-listReportRevisions) |
| GET | [`/report-revisions/{revision_id}`](openapi.yaml#L5840) | [`getRevision`](#op-getRevision) |
| GET | [`/reports/{report_id}/diff`](openapi.yaml#L5911) | [`diffReport`](#op-diffReport) |
| POST | [`/reports/{report_id}/restore`](openapi.yaml#L5974) | [`restoreReport`](#op-restoreReport) |
| POST | [`/reports/{report_id}/edits`](openapi.yaml#L6051) | [`startEdit`](#op-startEdit) |
| GET | [`/edits/{edit_id}`](openapi.yaml#L6141) | [`getEdit`](#op-getEdit) |
| PUT | [`/edits/{edit_id}/draft`](openapi.yaml#L6193) | [`saveDraft`](#op-saveDraft) |
| POST | [`/edits/{edit_id}/heartbeat`](openapi.yaml#L6269) | [`heartbeatEdit`](#op-heartbeatEdit) |
| POST | [`/edits/{edit_id}/commit`](openapi.yaml#L6339) | [`commitEdit`](#op-commitEdit) |
| POST | [`/edits/{edit_id}/choice`](openapi.yaml#L6416) | [`chooseAfterApproval`](#op-chooseAfterApproval) |
| POST | [`/edits/{edit_id}/cancel`](openapi.yaml#L6483) | [`cancelEdit`](#op-cancelEdit) |
| GET | [`/report-revisions/{revision_id}/checks`](openapi.yaml#L6551) | [`listChecks`](#op-listChecks) |
| POST | [`/reports/{report_id}/rechecks`](openapi.yaml#L6654) | [`requestRecheck`](#op-requestRecheck) |
| POST | [`/report-revisions/{revision_id}/outputs`](openapi.yaml#L6741) | [`prepareOutputs`](#op-prepareOutputs) |
| GET | [`/report-revisions/{revision_id}/outputs`](openapi.yaml#L6820) | [`listOutputs`](#op-listOutputs) |
| PUT | [`/reports/{report_id}/reviewer`](openapi.yaml#L6895) | [`setReviewer`](#op-setReviewer) |
| POST | [`/reports/{report_id}/review-requests`](openapi.yaml#L6989) | [`requestReview`](#op-requestReview) |
| GET | [`/review-requests`](openapi.yaml#L7083) | [`listReviewRequests`](#op-listReviewRequests) |
| GET | [`/review-requests/{review_id}`](openapi.yaml#L7167) | [`getReview`](#op-getReview) |
| POST | [`/review-requests/{review_id}/sensitive-warning-acknowledgements`](openapi.yaml#L7241) | [`acknowledgeSensitiveWarnings`](#op-acknowledgeSensitiveWarnings) |
| POST | [`/review-requests/{review_id}/approve`](openapi.yaml#L7335) | [`approveReport`](#op-approveReport) |
| POST | [`/review-requests/{review_id}/reject`](openapi.yaml#L7446) | [`rejectReport`](#op-rejectReport) |
| GET | [`/reports/{report_id}/approvals`](openapi.yaml#L7537) | [`listApprovals`](#op-listApprovals) |
| GET | [`/approvals/{approval_id}/delivery`](openapi.yaml#L7610) | [`getDelivery`](#op-getDelivery) |
| POST | [`/jobs/{job_id}/reconcile`](openapi.yaml#L7696) | [`reconcileUnknown`](#op-reconcileUnknown) |
| GET | [`/received-reports`](openapi.yaml#L7770) | [`listReceivedReports`](#op-listReceivedReports) |
| GET | [`/received-reports/{recipient_id}`](openapi.yaml#L7836) | [`getReceivedReport`](#op-getReceivedReport) |
| POST | [`/received-reports/{recipient_id}/view`](openapi.yaml#L7906) | [`recordReceiptView`](#op-recordReceiptView) |
| POST | [`/received-reports/{recipient_id}/confirm`](openapi.yaml#L7972) | [`confirmReceipt`](#op-confirmReceipt) |
| GET | [`/evidence-tasks`](openapi.yaml#L8038) | [`listEvidence`](#op-listEvidence) |
| GET | [`/evidence-tasks/{task_id}`](openapi.yaml#L8104) | [`getEvidence`](#op-getEvidence) |
| GET | [`/evidence-tasks/{task_id}/submissions`](openapi.yaml#L8174) | [`listEvidenceSubmissions`](#op-listEvidenceSubmissions) |
| POST | [`/evidence-tasks/{task_id}/submissions`](openapi.yaml#L8246) | [`submitEvidence`](#op-submitEvidence) |
| POST | [`/evidence-tasks/{task_id}/decisions`](openapi.yaml#L8337) | [`judgeEvidence`](#op-judgeEvidence) |
| GET | [`/requests`](openapi.yaml#L8426) | [`listRequests`](#op-listRequests) |
| GET | [`/requests/{request_id}`](openapi.yaml#L8498) | [`getRequest`](#op-getRequest) |
| GET | [`/confirmations`](openapi.yaml#L8553) | [`listConfirmations`](#op-listConfirmations) |
| POST | [`/confirmations/{confirmation_id}/correction-requests`](openapi.yaml#L8598) | [`requestCorrection`](#op-requestCorrection) |
| POST | [`/admin/organizations/{org_id}/members/lookup`](openapi.yaml#L8682) | `adminLookupMember` |
| PUT | [`/admin/organizations/{org_id}/members/{user_id}`](openapi.yaml#L8742) | [`adminAddTeamMember`](#op-adminAddTeamMember) |
| GET | [`/admin/organizations/{org_id}/members`](openapi.yaml#L8807) | [`adminListTeamMembers`](#op-adminListTeamMembers) |
| GET | [`/admin/organizations/{org_id}/users/{user_id}/absences`](openapi.yaml#L8867) | [`adminListTeamAbsences`](#op-adminListTeamAbsences) |
| GET | [`/admin/organizations/{org_id}/confirmations`](openapi.yaml#L8941) | [`adminConfirmations`](#op-adminConfirmations) |
| POST | [`/admin/organizations/{org_id}/alert-exclusions`](openapi.yaml#L8997) | [`adminExclude`](#op-adminExclude) |
| PATCH | [`/admin/organizations/{org_id}/users/{user_id}/absences/{absence_id}`](openapi.yaml#L9062) | [`adminCorrectAbsence`](#op-adminCorrectAbsence) |
| POST | [`/admin/organizations/{org_id}/confirmations/{confirmation_id}/decisions`](openapi.yaml#L9135) | [`adminCorrectConfirmation`](#op-adminCorrectConfirmation) |
| GET | [`/admin/organizations/{org_id}/dictionaries`](openapi.yaml#L9229) | [`listDictionaries`](#op-listDictionaries) |
| POST | [`/admin/organizations/{org_id}/dictionaries`](openapi.yaml#L9299) | [`createDictionary`](#op-createDictionary) |
| PUT | [`/admin/organizations/{org_id}/dictionaries/{dictionary_id}`](openapi.yaml#L9385) | [`updateDictionary`](#op-updateDictionary) |
| POST | [`/report-revisions/{revision_id}/backups`](openapi.yaml#L9489) | [`prepareBackup`](#op-prepareBackup) |
| GET | [`/report-revisions/{revision_id}/backups`](openapi.yaml#L9560) | [`listBackups`](#op-listBackups) |
| GET | [`/backups/{backup_id}`](openapi.yaml#L9639) | [`getBackup`](#op-getBackup) |
| POST | [`/backups/imports`](openapi.yaml#L9718) | [`importBackup`](#op-importBackup) |
| POST | [`/backup-checks`](openapi.yaml#L9812) | [`checkBackup`](#op-checkBackup) |
| GET | [`/report-revisions/{revision_id}/backup-checks`](openapi.yaml#L9886) | [`listBackupChecks`](#op-listBackupChecks) |
| POST | [`/requests/{request_id}/acknowledge-deletion`](openapi.yaml#L9965) | [`acknowledgeDeletion`](#op-acknowledgeDeletion) |
| POST | [`/deletions/preview`](openapi.yaml#L10038) | [`previewDeletion`](#op-previewDeletion) |
| POST | [`/deletions/{deletion_id}/confirm`](openapi.yaml#L10125) | [`confirmDeletion`](#op-confirmDeletion) |
| GET | [`/deletions/{deletion_id}`](openapi.yaml#L10203) | [`getDeletion`](#op-getDeletion) |
| POST | [`/deletions/{deletion_id}/teams/{org_id}/backup`](openapi.yaml#L10281) | [`exportTeamBackup`](#op-exportTeamBackup) |
| GET | [`/sync`](openapi.yaml#L10365) | [`getSync`](#op-getSync) |
| GET | [`/events`](openapi.yaml#L10428) | [`streamEvents`](#op-streamEvents) |
| GET | [`/health`](openapi.yaml#L10491) | [`getHealth`](#op-getHealth) |
| POST | [`/inputs/{input_id}/failure`](openapi.yaml#L10542) | [`reportInputFailure`](#op-reportInputFailure) |
| POST | [`/integrations/channel/start`](openapi.yaml#L10621) | [`startChannelConnection`](#op-startChannelConnection) |
| POST | [`/integrations/channel/complete`](openapi.yaml#L10698) | [`completeChannelConnection`](#op-completeChannelConnection) |
| POST | [`/requests/{request_id}/acknowledge`](openapi.yaml#L10777) | [`acknowledgeRequest`](#op-acknowledgeRequest) |
| GET | [`/workflows/{workflow_id}/notification-preferences`](openapi.yaml#L10850) | [`getWorkflowNotificationPreference`](#op-getWorkflowNotificationPreference) |
| PATCH | [`/workflows/{workflow_id}/notification-preferences`](openapi.yaml#L10904) | [`updateWorkflowNotificationPreference`](#op-updateWorkflowNotificationPreference) |
| POST | [`/report-revisions/{revision_id}/backup-preservation`](openapi.yaml#L10976) | [`choosePdfOnlyPreservation`](#op-choosePdfOnlyPreservation) |
| GET | [`/ops/teams`](openapi.yaml#L11048) | [`listOpsTeams`](#op-listOpsTeams) |
| POST | [`/ops/teams`](openapi.yaml#L11114) | [`createOpsTeam`](#op-createOpsTeam) |
| POST | [`/ops/teams/{org_id}/retire`](openapi.yaml#L11208) | [`retireOpsTeam`](#op-retireOpsTeam) |
| PUT | [`/ops/teams/{org_id}/members/{user_id}`](openapi.yaml#L11302) | [`setOpsMembership`](#op-setOpsMembership) |
| GET | [`/ops/teams/{org_id}/members`](openapi.yaml#L11401) | [`listOpsTeamMembers`](#op-listOpsTeamMembers) |
| POST | [`/ops/users/lookup`](openapi.yaml#L11474) | [`lookupOpsUser`](#op-lookupOpsUser) |
| GET | [`/ops/users/{user_id}/ai-usage`](openapi.yaml#L11565) | [`getOpsUserAiUsage`](#op-getOpsUserAiUsage) |
| GET | [`/ops/usage`](openapi.yaml#L11674) | [`getOpsUsage`](#op-getOpsUsage) |
| GET | [`/template-registrations`](openapi.yaml#L11755) | `listTemplateRegistrations` |
| POST | [`/template-registrations`](openapi.yaml#L11816) | `createTemplateRegistration` |
| GET | [`/template-registrations/{registration_id}`](openapi.yaml#L11890) | `getTemplateRegistration` |
| PATCH | [`/template-registrations/{registration_id}`](openapi.yaml#L11949) | `updateTemplateRegistration` |
| POST | [`/template-registrations/{registration_id}/analyze`](openapi.yaml#L12029) | `retryTemplateAnalysis` |
| POST | [`/template-registrations/{registration_id}/validate`](openapi.yaml#L12109) | `validateTemplateRegistration` |
| POST | [`/template-registrations/{registration_id}/cancel`](openapi.yaml#L12191) | `cancelTemplateRegistration` |
| POST | [`/template-registrations/{registration_id}/activate`](openapi.yaml#L12271) | `activateTemplateRegistration` |
| POST | [`/reports/{report_id}/finalize`](openapi.yaml#L12351) | `finalizePersonalReport` |
| POST | [`/templates/from-revision`](openapi.yaml#L12431) | `forkTemplateFromRevision` |
| GET | [`/companies/mine`](openapi.yaml#L12505) | `listMyCompanies` |
| GET | [`/ops/companies`](openapi.yaml#L12561) | `listOpsCompanies` |
| POST | [`/ops/companies`](openapi.yaml#L12616) | `createOpsCompany` |
| GET | [`/ops/companies/{company_id}/members`](openapi.yaml#L12690) | `listOpsCompanyMembers` |
| PUT | [`/ops/companies/{company_id}/members/{user_id}`](openapi.yaml#L12752) | `setOpsCompanyMembership` |
| POST | [`/ops/companies/{company_id}/recover-admin`](openapi.yaml#L12838) | `recoverCompanyAdmin` |
| POST | [`/ops/companies/{company_id}/retire-preview`](openapi.yaml#L12920) | `previewOpsCompanyRetirement` |
| POST | [`/ops/companies/{company_id}/retire`](openapi.yaml#L13000) | `retireOpsCompany` |
| GET | [`/ops/companies/{company_id}/purge/{purge_id}`](openapi.yaml#L13082) | `getCompanyPurge` |
| GET | [`/admin/companies/{company_id}/members`](openapi.yaml#L13148) | [`listCompanyMembers`](#op-listCompanyMembers) |
| POST | [`/admin/companies/{company_id}/members/lookup`](openapi.yaml#L13218) | `lookupCompanyMember` |
| PUT | [`/admin/companies/{company_id}/members/{user_id}`](openapi.yaml#L13302) | `setCompanyMembership` |
| PATCH | [`/admin/companies/{company_id}`](openapi.yaml#L13388) | `renameCompany` |
| GET | [`/admin/companies/{company_id}/teams`](openapi.yaml#L13468) | `listCompanyTeams` |
| POST | [`/admin/companies/{company_id}/teams`](openapi.yaml#L13529) | `createCompanyTeam` |
| POST | [`/admin/companies/{company_id}/teams/attach`](openapi.yaml#L13609) | `attachCompanyTeam` |
| PUT | [`/admin/companies/{company_id}/teams/{org_id}/members/{user_id}`](openapi.yaml#L13691) | `setCompanyTeamMembership` |
| POST | [`/admin/companies/{company_id}/teams/{org_id}/retire`](openapi.yaml#L13783) | `retireCompanyTeam` |
| GET | [`/admin/companies/{company_id}/work-summary`](openapi.yaml#L13871) | `getCompanyWorkSummary` |
| GET | [`/admin/companies/{company_id}/workflows`](openapi.yaml#L13949) | `listCompanyWorkflows` |
| GET | [`/admin/companies/{company_id}/usage`](openapi.yaml#L14031) | [`getCompanyUsage`](#op-getCompanyUsage) |
| GET | [`/ops/companies/{company_id}/usage`](openapi.yaml#L14103) | [`getOpsCompanyUsage`](#op-getOpsCompanyUsage) |
| GET | [`/companies/{company_id}/assets`](openapi.yaml#L14175) | `listCompanyAssets` |
| POST | [`/admin/companies/{company_id}/documents`](openapi.yaml#L14252) | `importCompanyDocument` |
| POST | [`/admin/companies/{company_id}/documents/copy`](openapi.yaml#L14334) | `copyDocumentToCompany` |
| GET | [`/admin/companies/{company_id}/grants`](openapi.yaml#L14416) | `listCompanyGrants` |
| PUT | [`/admin/companies/{company_id}/grants`](openapi.yaml#L14483) | `setCompanyGrant` |
| POST | [`/admin/companies/{company_id}/workflows/{workflow_id}/reassign`](openapi.yaml#L14563) | `reassignCompanyWorkflow` |
| POST | [`/admin/companies/{company_id}/schedules/{schedule_id}/reassign`](openapi.yaml#L14649) | `reassignCompanySchedule` |
| POST | [`/admin/companies/{company_id}/assets/delete-preview`](openapi.yaml#L14737) | `previewCompanyAssetDelete` |
| POST | [`/admin/companies/{company_id}/assets/delete`](openapi.yaml#L14817) | `deleteCompanyAsset` |
| PATCH | [`/admin/companies/{company_id}/templates/{template_id}`](openapi.yaml#L14899) | `setCompanyTemplateEnabled` |
| POST | [`/backups/import-v2`](openapi.yaml#L14985) | `importOwnerBackup` |
| POST | [`/documents/{document_id}/classification/preview`](openapi.yaml#L15063) | `previewDocumentClassification` |
| PUT | [`/sources/{source_id}/classification-defaults/{scope_type}/{scope_id}`](openapi.yaml#L15114) | `updateSourceClassificationDefault` |
| GET | [`/companies/{company_id}/pc-input-sources`](openapi.yaml#L15183) | [`listCompanyPcInputSources`](#op-listCompanyPcInputSources) |
| POST | [`/companies/{company_id}/pc-input-sources`](openapi.yaml#L15245) | [`designateCompanyPcInputSource`](#op-designateCompanyPcInputSource) |
| POST | [`/companies/{company_id}/pc-input-sources/{designation_id}/revoke`](openapi.yaml#L15300) | [`revokeCompanyPcInputSource`](#op-revokeCompanyPcInputSource) |
| GET | [`/companies/{company_id}/pc-input-sources/{designation_id}/classification-default`](openapi.yaml#L15358) | [`getCompanyPcInputSourceClassificationDefault`](#op-getCompanyPcInputSourceClassificationDefault) |
| PUT | [`/companies/{company_id}/pc-input-sources/{designation_id}/classification-default`](openapi.yaml#L15400) | `updateCompanyPcInputSourceClassificationDefault` |
| POST | [`/documents/{document_id}/classification/requests`](openapi.yaml#L15457) | `requestDocumentClassification` |
| POST | [`/reports/{report_id}/classification/preview`](openapi.yaml#L15509) | `previewReportClassification` |
| POST | [`/reports/{report_id}/classification/requests`](openapi.yaml#L15560) | `requestReportClassification` |
| GET | [`/classification-requests`](openapi.yaml#L15612) | `listClassificationRequests` |
| POST | [`/classification-requests/{request_id}/decision`](openapi.yaml#L15657) | `decideClassificationRequest` |

## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.40 | 2026-12-24 | 생성 원본과 운영 앱 범위 명시, 누락 필드 50개와 소유자·본문·편집·확정 분기 정정 |
| 1.39 | 2026-12-24 | OpenAPI 1.25.0에 맞춰 업무 이력 요약과 회사 구성원 전용 페이지 크기 반영 |
| 1.38 | 2026-12-21 | 검토자 검색과 조회 한도, 전달 대상 표시, 회사 조회 필터, 입력 제외, 구성원·등급 응답 및 출처 접근 오류 반영 및 전체 API 색인 추가 |
| 1.37 | 2026-12-19 | 회사별 개인 PC 입력 출처 지정·안전 조회·등급 기본값·미확정 문서 결정 API 계약 추가 |
| 1.36 | 2026-12-18 | 기존 후보 역할 선택 교체와 input_collection 준비·재개 API 계약 추가 |
| 1.35 | 2026-12-18 | OpenAPI 1.22.1 InputRole 표시명·안내 선택 계약 동기화 |
| 1.34 | 2026-12-18 | 입력 역할 메타데이터·역할별 자동 수집·회사 라이브러리 연결 및 예약 snapshot 계약 추가 |
| 1.33 | 2026-12-18 | 민감 WARN 안전 요약·배정 검토자 확인 API와 승인 후 전달 대기/재개 계약 추가 |
| 1.32 | 2026-12-18 | PrintLayout 범례 여백과 기밀 오류 카탈로그 계약 추가 |
| 1.31 | 2026-12-17 | 복구용 백업의 내부 S3 임시 저장·최종 정책 재검증 계약 추가 |
| 1.30 | 2026-12-17 | ClassificationRequest에 현재 호출자 기준 필수 can_decide 결과 추가 |
| 1.29 | 2026-12-17 | 민감정보 차단(422)과 검사 불가(503) 오류 분리, 편집 임시 저장 검사와 오류 목록 명시 |
| 1.28 | 2026-12-17 | 회사 AI 한도 오류 구분과 기존 회사 전체 사용량 API의 집계 의미 명시 |
| 1.27 | 2026-12-17 | 개인 전용 owner 확인 결과·서버 판정·감사 계약 명시 |
| 1.26 | 2026-12-17 | InputItem 응답에 필수 기밀 등급 요약을 명시 |
| 1.25 | 2026-12-16 | 서비스 운영 grant의 기밀 문서 본문·보호값 차단 경계 명시 |
| 1.24 | 2026-12-16 | 문서·보고서·출처 기밀 등급 API와 오류 계약 추가 |
| 1.18 | 2026-12-03 | 팀 관리자의 구성원 및 부재 기간 조회 계약 추가 |
| 1.17 | 2026-12-03 | SSE 동시 연결·요청 상한, lease, 429/503 오류와 Retry-After 계약 추가 |
| 1.16 | 2026-12-02 | 양식 조회의 공개 필드와 내부 S3·DOCX 정보 경계 명시 |
| 1.15 | 2026-12-01 | 동일 이메일의 여러 계정 조회 차단과 중복 안내 명시 |
| 1.14 | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신 |
| 1.13 | 2026-12-01 | 운영 사용량 조회 시점 명시 |
| 1.12 | 2026-12-01 | 개인 AI 사용량·팀 저장량 계약 분리 및 USD 표시 |
| 1.11 | 2026-11-30 | 문서 목록과 추적 설정 응답에 제한 사유와 마지막 원문 확인 성공 시각 추가 |
| 1.10 | 2026-11-30 | 팀 revision 및 expected_revision 최솟값을 1로 통일; SQ-13/14 흐름 갱신 |
| 1.9 | 2026-11-30 | 탈퇴 API 팀 선택·백업 및 운영 소속 조회 API 추가; 총 132 operation |
| 1.8 | 2026-11-30 | 기존 업무 124개 유지; 운영 API 5개 및 상한 2차 검토 |
| 1.7 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |
