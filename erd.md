# 해줘 ERD

## 문서 정보

| 항목      | 내용                                                                                                                                                                                                                       |
| --------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 현재 버전 | 1.26 |
| 갱신일 | 2026-12-24 |
| 책임      | 테이블, 키, 관계, 무결성 및 보존 제약                                                                                                                                                                                      |
| 기준      | [상세 기능 명세 v3.30](feature-specification.md), [유스케이스 v2.24](use-cases.md), [시스템 구조도 v2.36](system-architecture.md), [API v1.40](api.md), [OpenAPI 1.25.1](openapi.yaml), [기술 스택](tech-stack.md), ADR-003~005, [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md), [ADR-029](adr/ADR-029.md), [AGENTS.md](AGENTS.md) |
| 상태      | 현행 설계 기준                                                                                                                                                                                                             |

---

**목차**

- [1. 데이터 설계 기준](#1-데이터-설계-기준)
  - [1.1 테이블 찾기](#11-테이블-찾기)
  - [1.2 공통 컬럼 설계 원칙](#12-공통-컬럼-설계-원칙)
- [2. 사용자·권한·설정](#2-사용자권한설정)
- [3. 업무·일정·작업 실행](#3-업무일정작업-실행)
- [4. 저장 파일·원본 자료·녹음](#4-저장-파일원본-자료녹음)
- [5. 보고서·정식 버전·편집·결재](#5-보고서정식-버전편집결재)
- [6. 전달·외부 저장·수신 확인](#6-전달외부-저장수신-확인)
- [7. 증빙·요청·알림·확인 이력](#7-증빙요청알림확인-이력)
- [8. 백업·삭제·최소 감사](#8-백업삭제최소-감사)
- [9. 동시 변경·무결성 규칙](#9-동시-변경무결성-규칙)
- [10. 저장소별 보존 및 조회 인덱스](#10-저장소별-보존-및-조회-인덱스)
- [11. 추적 및 확인 사항](#11-추적-및-확인-사항)
- [12. 용어 및 식별자 읽는 법](#12-용어-및-식별자-읽는-법)
- [13. 회사 소유권·구조화 보고서 추가 계약](#13-회사-소유권구조화-보고서-추가-계약)
- [13.1 관계도와 신규 테이블](#131-관계도와-신규-테이블)
- [13.2 기존 테이블 물리 변경](#132-기존-테이블-물리-변경)
- [13.3 공통 물리 규약과 변경 없는 테이블](#133-공통-물리-규약과-변경-없는-테이블)
- [13.4 교차 테이블 트랜잭션 불변식](#134-교차-테이블-트랜잭션-불변식)
- [13.5 마이그레이션 및 롤백 기준](#135-마이그레이션-및-롤백-기준)
- [13.6 소유자 스냅샷과 보호 규칙](#136-소유자-스냅샷과-보호-규칙)
- [14. 문서 기밀 등급 정책 데이터](#14-문서-기밀-등급-정책-데이터)

## 1. 데이터 설계 기준

PostgreSQL이 기준 데이터 저장소다. 각 업무 모듈은 담당 테이블의 변경을 소유하고 다른 모듈에는 공개 기능으로 제공한다([시스템 구조도 v2.36](system-architecture.md) 4.3~4.4). S3·Elasticsearch·Redis에 있는 데이터만으로 권한이나 완료를 판단하지 않는다.

각 영역은 논리 관계도와 테이블별 컬럼 그림을 함께 읽는다. PK는 기본 키, FK는 외래 키, UQ(그림의 UK)는 유일 제약이다. `NULL 허용` 표시가 없는 컬럼은 NOT NULL이며 복합 제약과 참조 해제 후 NULL 허용은 그림 아래에 정의한다. 정상 등록 시 필수와 삭제 후 허용을 구분한다. `id`는 UUID PK다. 상태 코드는 [상태 전이 v1.25](state-machine.md)을 따른다.

- `uuid`: 고유 ID, `timestamptz`: UTC 시각, `jsonb`: 구조화 JSON, `text`: 문자열, `integer`/`bigint`: 정수, `boolean`: 참·거짓.
- 개별 테이블 그림과 하단 제약이 컬럼 계약이다. 공통 컬럼은 필요한 테이블에만 직접 명시한다.
- 활성 계정·설정·일정 정의는 사용 기간 동안 유지하고 실행 스냅샷·식별 가능한 업무 이력은 R90을 적용한다. 임시·최소 감사 예외는 10절을 따른다.

모든 업무 참조는 동일 업무·소유자·버전 및 권한을 확인한다. FK는 개별 테이블의 `외래 키 및 삭제` 표가 기준이다. 모든 FK는 개별 표에 명시한 대상 테이블·PK 컬럼을 참조한다. 논리 관계도는 정상 등록 당시 관계를 표현한다. 참조 해제 후 NULL 허용과 접근 차단은 개별 표를 따른다. 하위 데이터가 유효하면 만료된 상위 콘텐츠·식별 정보를 제거하고 필요한 최소 관계만 보존한다. 탈퇴·권한 회수·명시 삭제·제공자 의무는 우선한다.

### 1.1 테이블 찾기

**2. 사용자·권한·설정**

- [사용자 계정 — `users`](#table-users)
- [로그인 세션 — `sessions`](#table-sessions)
- [팀 — `organizations`](#table-organizations)
- [팀 소속 및 관리자 권한 — `org_memberships`](#table-org_memberships)
- [서비스 운영 권한 — `service_operator_grants`](#table-service_operator_grants)
- [서비스 운영 감사 — `service_operator_audit_events`](#table-service_operator_audit_events)
- [외부 서비스 연동 — `integrations`](#table-integrations)
- [제공자 자격증명 폐기 대기 — `credential_revocations`](#table-credential_revocations)
- [설정 변경 이력 — `settings_change_records`](#table-settings_change_records)
- [사용자 설정 — `user_settings`](#table-user_settings)
- [부재 기간 — `absence_periods`](#table-absence_periods)
- [보고서 양식 — `report_templates`](#table-report_templates)
- [양식 원본 파일 — `report_template_assets`](#table-report_template_assets)
- [고객 문의 — `support_tickets`](#table-support_tickets)
- [고객 문의 대화 — `support_messages`](#table-support_messages)
- [고객 문의 답변 발송 — `support_email_deliveries`](#table-support_email_deliveries)
- [등록 기기 — `devices`](#table-devices)
- [입력·저장 위치 — `sources`](#table-sources)
- [외부 알림 목적지 — `channel_destinations`](#table-channel_destinations)

**3. 업무·일정·작업 실행**

- [업무 — `workflows`](#table-workflows)
- [업무의 작성 실행 — `workflow_runs`](#table-workflow_runs)
- [사용자별 활성 업무 슬롯 — `active_slots`](#table-active_slots)
- [정기 실행 일정 — `schedules`](#table-schedules)
- [예약 실행 회차 — `schedule_occurrences`](#table-schedule_occurrences)
- [서버 작업 — `jobs`](#table-jobs)
- [서버 작업 실행 시도 — `job_attempts`](#table-job_attempts)
- [브라우저 PC 파일 조작 요청 — `pc_commands`](#table-pc_commands)
- [중복 요청 방지 기록 — `command_keys`](#table-command_keys)

**4. 저장 파일·원본 자료·녹음**

- [실제 저장 파일 바이트 — `file_blobs`](#table-file_blobs)
- [커밋 후 물리 삭제 대상 — `pending_object_deletions`](#table-pending_object_deletions)
- [논리적 파일 참조 — `file_refs`](#table-file_refs)
- [자원 접근 권한 부여 — `resource_grants`](#table-resource_grants)
- [사용자별 저장 용량 사용량 — `storage_usage`](#table-storage_usage)
- [업로드 용량 예약 — `upload_reservations`](#table-upload_reservations)
- [원본 문서 — `documents`](#table-documents)
- [원본 문서 버전 — `document_versions`](#table-document_versions)
- [실제 선택 입력 자료 — `input_items`](#table-input_items)
- [녹음 — `recordings`](#table-recordings)
- [녹음 조각 — `audio_chunks`](#table-audio_chunks)
- [팀 단어집 — `dictionaries`](#table-dictionaries)
- [팀 단어집 버전 — `dictionary_versions`](#table-dictionary_versions)
- [읽기 전용 전사 결과 — `transcripts`](#table-transcripts)

**5. 보고서·정식 버전·편집·결재**

- [보고서 — `reports`](#table-reports)
- [보고서 정식 버전 — `report_revisions`](#table-report_revisions)
- [AI 보고서 검수 기록 — `report_checks`](#table-report_checks)
- [보고서 편집 세션 — `edit_sessions`](#table-edit_sessions)
- [보고서 출력 파일 — `report_outputs`](#table-report_outputs)
- [독립 검토자 배정 — `review_assignments`](#table-review_assignments)
- [보고서 검토 요청 — `review_requests`](#table-review_requests)
- [민감 경고 확인 기록 — `report_warning_acknowledgements`](#table-report_warning_acknowledgements)
- [검토 요청의 고정 출력 — `review_request_outputs`](#table-review_request_outputs)
- [승인 확정 기록 — `approvals`](#table-approvals)
- [승인 시 고정한 파일 참조 — `approval_files`](#table-approval_files)

**6. 전달·외부 저장·수신 확인**

- [대상별 발송 메시지 — `delivery_messages`](#table-delivery_messages)
- [메시지별 수신·참조 대상 — `delivery_recipients`](#table-delivery_recipients)
- [열람 및 명시 수신 확인 — `receipts`](#table-receipts)
- [외부 저장 목적지별 작업 — `storage_tasks`](#table-storage_tasks)
- [외부 저장 파일별 처리 — `storage_items`](#table-storage_items)

**7. 증빙·요청·알림·확인 이력**

- [후속 업무 증빙 조건 — `evidence_tasks`](#table-evidence_tasks)
- [증빙 제출 기록 — `evidence_submissions`](#table-evidence_submissions)
- [증빙 판정 기록 — `evidence_decisions`](#table-evidence_decisions)
- [사용자별 완료 조건을 가진 요청 — `requests`](#table-requests)
- [채널별 알림 전송 기록 — `notification_deliveries`](#table-notification_deliveries)
- [확인 기록 정정 요청 — `confirmation_corrections`](#table-confirmation_corrections)
- [요청별 확인·평가 제외 기록 — `confirmation_records`](#table-confirmation_records)
- [사용자별 업무 알림 간격 — `workflow_notification_preferences`](#table-workflow_notification_preferences)

**8. 백업·삭제·최소 감사**

- [복구용 백업 묶음 — `backup_packages`](#table-backup_packages)
- [외부 백업 확인 결과 — `backup_checks`](#table-backup_checks)
- [버전별 PDF 단독 보존 선택 — `backup_preservation_choices`](#table-backup_preservation_choices)
- [삭제 작업 — `deletion_tasks`](#table-deletion_tasks)
- [삭제 대상별 처리 — `deletion_items`](#table-deletion_items)
- [팀 데이터 삭제 작업 — `team_purge_tasks`](#table-team_purge_tasks)
- [최소 비식별 감사 기록 — `minimum_audit_events`](#table-minimum_audit_events)
- [서비스 운영 권한 — `service_operator_grants`](#table-service_operator_grants)
- [서비스 운영 감사 — `service_operator_audit_events`](#table-service_operator_audit_events)

### 1.2 공통 컬럼 설계 원칙

- `created_at`: 최초 등록·저장 시각. `updated_at`: 실제 설정·권한 변경 시각. 둘 다 서버가 DB 시각(UTC)으로 기록하며, 그림에 명시된 테이블에만 사용한다. 생성 시 두 값이 있으면 같은 시각을 기록한다. 단순 조회·동일 요청 반복으로 변경하지 않는다.
- [R90(독립 90일 보존)](#r90) 대상은 `created_at`, `expires_at`(개별 만료 시각), `access_state`(논리 접근·삭제 상태)를 유지한다. 새 버전·변경 시각으로 기존 보존 기한을 연장하지 않는다. 활성 계정·설정과 별도 만료 기준은 10절을 따른다.
- 전용 시각이나 상태 컬럼(`acquired_at`, `last_seen_at`, `revoked_at`, `lease_until`, `first_saved_at`, `occurred_at` 등)으로 충분하면 일반 컬럼을 추가하지 않는다. 불변 버전·판정 이력은 수정 시각을 별도로 두지 않는다.
- 시간·접근 상태는 담당 모듈이 트랜잭션으로 관리한다. 일반 수정 시각은 권한·보존·실행권 판단이나 감사 이력을 대신하지 않는다.

## 2. 사용자·권한·설정

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : "세션 보유"
    USERS ||--o{ INTEGRATIONS : "권한 부여"
    USERS ||--|| USER_SETTINGS : "설정 보유"
    USERS ||--o{ ORG_MEMBERSHIPS : "소속"
    ORGANIZATIONS ||--o{ ORG_MEMBERSHIPS : "포함"
    USERS ||--o{ SOURCES : "등록"
    USERS ||--o{ CHANNEL_DESTINATIONS : "연결"
    USERS ||--o{ ABSENCE_PERIODS : "설정"
    USERS ||--o{ DEVICES : "사용"
    USERS |o--o{ REPORT_TEMPLATES : "개인 양식 소유"
    REPORT_TEMPLATES ||--o{ REPORT_TEMPLATE_ASSETS : "버전별 원본"
    USERS ||--o{ SUPPORT_TICKETS : "문의 등록"
    SUPPORT_TICKETS ||--o{ SUPPORT_MESSAGES : "대화 포함"
    SUPPORT_MESSAGES ||--o| SUPPORT_EMAIL_DELIVERIES : "운영자 답변 발송"
```

**테이블별 컬럼 및 제약**

<a id="table-users"></a>

### 사용자 계정 — `users`

담당: `auth`

```mermaid
erDiagram
    users {
        uuid id PK "사용자 계정 식별자"
        text google_sub UK "Google OIDC가 제공하는 고유 계정 식별자"
        text email "이메일"
        text display_name "표시 이름"
        text nickname "사용자가 설정한 고유 닉네임 · NULL 허용"
        text nickname_key "중복 비교용 정규화 값 · NULL 허용"
        text status "사용자 계정의 처리 상태"
        bigint state_version "사용자에게 보이는 확정 상태 변경 번호"
        timestamptz created_at "생성 시각"
    }
```

- UQ google_sub.
- `nickname`과 `nickname_key`는 함께 NULL이거나 함께 존재한다. 기존 계정은 NULL로 유지하고 사용자가 직접 설정한다. `UNIQUE(nickname_key) WHERE status IN ('active', 'withdrawing') AND nickname_key IS NOT NULL`을 적용해 동시 등록 충돌을 막는다. 정규화 기준은 앞뒤 공백 제거, Unicode NFC 및 영문 소문자 비교다. 예약어와 욕설을 서버에서 차단한다. 탈퇴 완료 계정의 닉네임은 재사용할 수 있다.
- 닉네임 변경은 `users.id`와 기존 검토 배정·이력을 바꾸지 않는다. 표시 이름은 고유 닉네임과 별개이며 중복될 수 있다. [ADR-022](adr/ADR-022.md)
- 이메일은 동일 계정의 근거가 아닌 표시/전달 정보이며 Google 고유 ID가 다르면 같은 이메일을 사용해도 별도 계정이다. 같은 이메일의 활성 계정이 여러 개면 운영자 이메일 조회는 계정을 임의로 선택하지 않는다.
- 탈퇴 시 세션 차단. state_version은 해당 사용자에게 보이는 확정 상태 변경에만 증가.

<a id="table-support_tickets"></a>

### 고객 문의 — `support_tickets`

로그인 사용자가 등록한 문의의 소유자와 처리 상태를 보관한다. UUID 기본 키, `owner_id`(users FK), 문의 유형, `status`(open·answered), `created_at`, `updated_at`, `expires_at`, `access_state`를 가진다. 비로그인 방문자는 문의 행을 생성하지 않는다. 문의와 대화 내용은 운영자 지원 권한 또는 본인 소유권으로만 조회한다.

<a id="table-support_messages"></a>

### 고객 문의 대화 — `support_messages`

UUID 기본 키, `ticket_id`(support_tickets FK), 작성자 `author_id`(uuid, NULL 허용, FK `users.id` ON DELETE SET NULL), 작성 주체 `author_kind`(text, NOT NULL, user·operator), 내용, `created_at`, `expires_at`, `access_state`를 가진다. 답변의 보존 기한은 문의 최초 등록부터 90일인 문의 기한을 따른다. 답변 작성은 문의 기한을 연장하지 않는다. 추가 메시지와 종료 기능은 제공하지 않는다. 문의의 내용은 애플리케이션 로그·관측 정보에 포함하지 않는다.

<a id="table-support_email_deliveries"></a>

### 고객 문의 답변 발송 — `support_email_deliveries`

운영자 답변 하나당 발송 기록 하나를 가진다. UUID 기본 키, 답변 메시지 FK(유일), 암호화한 수신 주소 `recipient_ciphertext`(text, NOT NULL), 발송 상태(pending·sending·accepted·unknown·failed), 제공자 메시지 식별자 `provider_id`(text, NULL 허용), `created_at`, `updated_at`, `expires_at`, `access_state`를 보관한다. 답변 저장과 발송 Job 등록은 같은 트랜잭션에서 확정한다. 발송 결과가 불명확하면 자동 재전송하지 않는다. 발송 기록의 기한은 문의 기한을 따른다. 문의 만료·삭제나 작성자 탈퇴 시 답변, 수신 주소와 관련 발송 작업을 함께 정리한다. 이 종속 보존은 고객 문의에만 적용한다. 상세 실행권·복구 계약은 [BE #135](https://github.com/clockout-tf/haejwo-be/issues/135)에서 검증한다.

<a id="table-sessions"></a>

### 로그인 세션 — `sessions`

담당: `auth`

```mermaid
erDiagram
    sessions {
        uuid id PK "로그인 세션 식별자"
        uuid user_id FK "사용자 식별자"
        text token_digest UK "서버 세션 인증 토큰의 해시"
        timestamptz expires_at "해당 기록의 만료 시각"
        timestamptz revoked_at "회수·철회 시각 · NULL 허용"
        timestamptz created_at "세션 발급 시각 UTC"
        timestamptz last_activity_at "마지막 검증된 사용자 활동 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                         | ON DELETE | NULL | 처리 조건                                                                            |
| ---------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `user_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |

- 세션 발급+24시간 절대 만료, 마지막 검증된 사용자 활동+2시간 유휴 만료, revoked_at 회수를 별도 검사한다. `last_activity_at`은 생성 시 DB 시각으로 초기화하고 수동 작업/사용자 시작 녹음·업로드만 갱신한다. SSE·자동 Job으로 연장하지 않는다. 일반 업무 데이터 90일과 구분한다. 자세한 인증 계약은 API 1절.

- UQ token_digest, 서버 세션.
- 세션 원문·OAuth 토큰은 응답/로그에 노출 금지.

<a id="table-organizations"></a>

### 팀 — `organizations`

담당: `auth`

```mermaid
erDiagram
    organizations {
        uuid id PK "팀 식별자"
        text name "이름"
        timestamptz retired_at "팀 비활성화 시각 · NULL이면 활성"
        timestamptz purge_due_at "남은 팀 데이터 삭제 기한 · NULL이면 활성"
        bigint revision "팀 변경 버전 · 기본 1"
    }
```

- CHECK revision >= 1. 활성 팀은 `retired_at`과 `purge_due_at`이 모두 NULL이다. 비활성화 시 팀 접근을 끊고 `purge_due_at`을 확정한다. 서비스 관리자 제거는 기본 90일, 마지막 관리자 탈퇴는 `delete_now` 또는 `retain_90d` 선택을 적용한다.
- 팀 소속과 관리자 범위용이며 업무 데이터의 소유 주체는 아님.

<a id="table-org_memberships"></a>

### 팀 소속 및 관리자 권한 — `org_memberships`

담당: `auth`

```mermaid
erDiagram
    org_memberships {
        uuid id PK "팀 소속 및 관리자 권한 식별자"
        uuid org_id FK "팀 식별자"
        uuid user_id FK "사용자 식별자"
        boolean is_admin "해당 팀 관리자 여부"
        boolean active "활성 여부"
        timestamptz created_at "최초 소속 등록 시각 UTC"
        timestamptz updated_at "소속·관리자 권한의 마지막 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                        | ON DELETE | NULL | 처리 조건                                                                            |
| ------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `org_id` → [`organizations`](#table-organizations).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |
| `user_id` → [`users`](#table-users).`id`                | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |

- 소속 및 관리자 권한의 실제 변경 시각을 기록한다. 현재 소속은 유효한 기간 동안 유지하며 업무 소유권과 별개다.

- UQ(org_id,user_id).
- 팀 관리자는 해당 활성 팀의 가입자를 일반 멤버로 추가할 수 있다. 관리자 지정·강등·제거는 서비스 관리자 권한이며, 팀 관리 권한은 보고서 열람/결재를 부여하지 않는다. 활성 팀의 일반 소속 변경은 마지막 활성 관리자를 제거하거나 강등할 수 없다. 계정 탈퇴는 예외이며, 탈퇴 확정 시 팀을 비활성화하고 삭제 작업을 등록한다.

<a id="table-integrations"></a>

### 외부 서비스 연동 — `integrations`

담당: `auth`

```mermaid
erDiagram
    integrations {
        uuid id PK "외부 서비스 연동 식별자"
        uuid user_id FK "사용자 식별자"
        text provider "외부 서비스 제공자"
        text account_ref "외부 서비스 계정 식별자"
        jsonb granted_scopes "동의한 외부 서비스 권한 범위 목록"
        jsonb encrypted_credentials "암호화 인증 자격 증명"
        text status "외부 서비스 연동의 처리 상태"
        timestamptz expires_at "해당 기록의 만료 시각 · NULL 허용"
        timestamptz created_at "연동 최초 등록 시각 UTC"
        timestamptz updated_at "연동 상태·동의 범위·자격 증명의 마지막 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                         | ON DELETE | NULL | 처리 조건                                                                                      |
| ---------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |

- `expires_at`은 연동 자격 증명의 만료 시각이다. `updated_at`은 동의·연동 상태·자격 증명 변경 시 갱신하고 만료 기준과 구분한다.

- 암호화된 자격증명/키 참조, 동의 범위별 읽기·쓰기·메일 발송 확인.
- 재승인/철회 구분.
- 자격증명 교체 시 원문 노출 금지.

<a id="table-settings_change_records"></a>

### 설정 변경 이력 — `settings_change_records`

담당: `settings`

```mermaid
erDiagram
    settings_change_records {
        uuid id PK "설정 변경 이력 식별자"
        uuid user_id FK "사용자 식별자"
        uuid changed_by FK "변경 수행자 식별자 · NULL 허용"
        text kind "대상 또는 작업 종류"
        uuid affected_id "영향받은 식별자 · NULL 허용"
        jsonb change_summary "변경 내용 요약"
        text reason "사유 · NULL 허용"
        timestamptz created_at "생성 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                            | ON DELETE | NULL | 처리 조건                                                                                      |
| ------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id`    | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `changed_by` → [`users`](#table-users).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |

- 부재·전체 제외 등 변경 근거와 시각 및 정정 이력.
- 민감 내용 금지, 식별 가능 기록 90일 상한.
- 보존: [R90](#r90).

<a id="table-user_settings"></a>

### 사용자 설정 — `user_settings`

담당: `settings`

```mermaid
erDiagram
    user_settings {
        uuid user_id PK, FK "사용자 식별자"
        bigint settings_version "사용자 설정 변경 번호"
        text timezone "시간대"
        jsonb defaults "기본값"
        integer alarm_interval_min "반복 알림 간격(분)"
        boolean sound_enabled "알림음 활성화"
        boolean all_alerts_excluded "모든 채널 알림 제외 여부"
        text deletion_default "원본 삭제 시 기본 선택 방식"
        text version_display "숫자형·문자형 버전 표시 방식"
        jsonb guide_progress "사용 가이드 진행 상태"
        timestamptz created_at "사용자 설정 최초 생성 시각 UTC"
        timestamptz updated_at "사용자 설정의 마지막 실제 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                         | ON DELETE | NULL | 처리 조건                                                                            |
| ---------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `user_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |

- 설정 생성·변경 시각과 `settings_version`을 함께 관리한다. 현재 설정은 사용 기간 동안 유지하고 개인 식별 가능한 변경 이력은 별도로 R90을 적용한다.

- IANA 시간대, 5~120분(기본30), 기본 삭제 항상 묻기.
- 버전 표시 변경은 Revision에 영향 없음.
- CHECK(version_display IN numeric,text), DEFAULT numeric. 문자형은 버전 번호만큼 최 반복, 공간·파일명 한도 초과 시 최 x N. 기존 고정 출력물은 변경하지 않는다.
- 관리자 제외 변경 주체·시각 기록.

<a id="table-absence_periods"></a>

### 부재 기간 — `absence_periods`

담당: `settings`

```mermaid
erDiagram
    absence_periods {
        uuid id PK "부재 기간 식별자"
        uuid user_id FK "사용자 식별자"
        timestamptz start_at "시작 시각"
        timestamptz end_at "종료 시각"
        text absence_type "부재 유형 vacation/annual_leave/monthly_leave/half_day/unspecified"
        text timezone "시간대"
        uuid changed_by FK "변경 수행자 식별자 · 참조 삭제 후 NULL 허용"
        text change_reason "변경 사유 · NULL 허용"
        timestamptz created_at "부재 기간 최초 등록 시각 UTC"
        timestamptz updated_at "부재 기간의 마지막 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                            | ON DELETE | NULL              | 처리 조건                                                                                      |
| ------------------------------------------- | --------- | ----------------- | ---------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id`    | RESTRICT  | 불허              | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `changed_by` → [`users`](#table-users).`id` | SET NULL  | 참조 해제 시 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |

- 등록·정정 시각과 실제 부재 시작·종료 시각을 구분한다. 현재·예정 부재 설정에는 일률적인 90일 만료를 추가하지 않고, 식별 가능한 변경 이력은 `settings_change_records`의 R90을 따른다.

- start < end, 기간 합집합으로 계산.
- 소급 정정 이력 유지.
- 민감 사유 수집 금지.

<a id="table-report_templates"></a>

### 보고서 양식 — `report_templates`

담당: `settings`

```mermaid
erDiagram
    report_templates {
        uuid id PK "보고서 양식 식별자"
        uuid owner_id FK "NULL 허용 · 공용이면 NULL, 개인이면 소유자"
        text template_key "같은 소유 범위 안에서 버전을 묶는 키"
        integer version "버전"
        jsonb schema "양식 항목·형식 및 버전별 입력 역할 정의"
        boolean enabled "활성화"
        timestamptz created_at "양식 버전 최초 등록 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                          | ON DELETE | NULL             | 처리 조건                                                                                           |
| ----------------------------------------- | --------- | ---------------- | --------------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id` | RESTRICT  | 공용 양식만 허용 | 계정 삭제 시 개인 양식 참조부터 정리한다. 소유자 변경이나 NULL 전환으로 개인 양식을 공개할 수 없다. |

- 기존 행과 MVP 운영 등록 행은 공용(`owner_id IS NULL`)이다. 이관 시 기존 ID와 버전을 유지한다.
- 양식 버전의 최초 등록 시각을 보존한다. 양식 정의의 사용 여부는 `enabled`로 관리하며 업무 버전 만료와 구분한다.
- 기존 전역 유일 제약을 부분 유일 인덱스 두 개로 교체한다. 공용은 `UNIQUE(template_key, version) WHERE owner_id IS NULL`, 개인은 `UNIQUE(owner_id, template_key, version) WHERE owner_id IS NOT NULL`이다. 서로 다른 소유자는 공용 양식이나 다른 사람과 같은 키로 v1을 가질 수 있다.
- 승인된 양식의 항목·형식·검증 규칙은 버전별로 관리한다.
- 버전별 DOCX 위치·반복 행 매핑은 등록 정의의 비공개 스키마 확장 키 `x-docx-mapping`에 둔다. 공개 `Template.schema`를 만드는 모든 조회는 이 키를 제외한다. 기존 공개 `title`·`sections`를 읽는 클라이언트와 저장된 정의를 지원한다.
- 별도 필수 입력 파일 목록 필드/테이블은 두지 않는다. 입력 역할과 required 여부는 변경 불가능한 양식 버전 정의에 저장하고, 실행자는 해당 role_id에 자료를 연결한다. 계산 필수 의존 역할은 required=true여야 한다.

신규 선택 목록은 활성 버전 중 공용이거나 작성자가 소유한 행만 반환한다. 상세 조회와 즉시·예약 업무 시작 시에도 버전 ID로 소유 범위를 확인한다. 등록 충돌·버전 활성화는 같은 소유 범위와 키 안에서 처리한다. 개인 등록 기능은 후속이며 해당 기능에서 서버가 인증된 사용자를 소유자로 지정한다.

<a id="table-report_template_assets"></a>

### 양식 원본 파일 — `report_template_assets`

담당: `settings`. 한 `report_templates.id`는 특정 양식 버전이다. 활성 버전에는 MD 작성 기준과 DOCX 출력 원본이 한 개씩 있다. 항목·형식·검증 규칙은 기존 `report_templates.schema`에 둔다.

```mermaid
erDiagram
    report_templates ||--o{ report_template_assets : "버전별 원본"
    report_template_assets {
        uuid id PK
        uuid template_id FK
        text asset_role "markdown 또는 docx"
        text object_key "공용 원본의 비공개 S3 키 · 개인은 NULL"
        uuid file_ref_id FK "개인 원본의 파일 참조 · 공용은 NULL"
        text filename "파일명"
        text media_type "MIME 유형"
        text sha256 "파일 바이트의 SHA-256"
        bigint size_bytes "원본 바이트 수"
        timestamptz created_at "등록 시각 UTC"
    }
```

공용 원본은 `object_key` 필수·`file_ref_id` NULL이고 개인 원본은 `object_key` NULL·`file_ref_id` 필수다. 단 참조 삭제 후 이력만 유지하는 개인 자산의 `file_ref_id`는 NULL을 허용하고 해당 버전은 선택·실행하지 않는다. 소유 범위와 참조 조건은 등록·접근 차단 트랜잭션에서 검사한다. 공용 키에 부분 유일 인덱스 `UNIQUE(object_key) WHERE object_key IS NOT NULL`과 `UNIQUE(template_id, asset_role)`를 적용한다. 개인 키는 `file_refs.blob_id → file_blobs.object_key`로 확인하고 자산에 복제하지 않는다. 동일 blob은 소유자별 참조·기한·용량을 독립 관리한다. 개인 원본은 참조 소유자·크기·해시가 양식과 일치하도록 확정한다. 빈 파일을 거부하고 SHA-256을 64자리 16진수로 검증한다. 두 원본을 검증한 후 같은 트랜잭션에서 파일 관계를 확정하고 버전을 활성화한다. 기존에 파일 관계가 없는 버전은 마이그레이션 시 임의 양식으로 연결하지 않는다. 운영자가 원본을 검증해 연결할 때까지 해당 버전의 신규 생성·출력을 차단하고 기존 정식 본문과 승인 출력은 보존한다.

MD는 `text/markdown`, DOCX는 `application/vnd.openxmlformats-officedocument.wordprocessingml.document`으로 등록한다.

파일의 소유 범위는 부모 버전에서 확인한다. 공용 원본은 개인 용량(2 GiB)과 90일 만료·삭제·탈퇴 대상에서 제외하고 기존 실행·정식본이 참조하는 버전을 보존한다. 개인 양식도 같은 버전 FK와 두 자산 역할을 사용한다. 개인 원본은 공용 `system/templates/`와 분리해 소유자의 파일 참조·용량·삭제 정책에 연결하며, 그 관계와 버전 등록은 [BE #134](https://github.com/clockout-tf/haejwo-be/issues/134)에서 구현·검증한다.

<a id="table-devices"></a>

### 등록 기기 — `devices`

담당: `settings`

```mermaid
erDiagram
    devices {
        uuid id PK "등록 기기 식별자"
        uuid user_id FK "사용자 식별자"
        timestamptz last_seen_at "기기의 마지막 활성 확인 시각"
        timestamptz revoked_at "회수·철회 시각 · NULL 허용"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                         | ON DELETE | NULL | 처리 조건                                                                                      |
| ---------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |

- 기기 식별·활성 확인용.
- 실제 폴더 핸들은 IndexedDB, 서버에는 절대 경로/핸들 저장하지 않음.

<a id="table-sources"></a>

### 입력·저장 위치 — `sources`

담당: `settings`

```mermaid
erDiagram
    sources {
        uuid id PK "입력·저장 위치 식별자"
        uuid user_id FK "사용자 식별자"
        text kind "대상 또는 작업 종류"
        text purpose "용도"
        uuid integration_id FK "외부 연동 식별자 · NULL 허용"
        uuid device_id FK "기기 식별자 · NULL 허용"
        text locator "Drive 파일·폴더 ID 또는 브라우저에 보관된 PC 핸들의 식별자"
        text status "입력·저장 위치의 처리 상태"
        timestamptz created_at "입력·저장 위치 최초 등록 시각 UTC"
        timestamptz updated_at "위치 설정·권한 상태의 마지막 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                              | ON DELETE | NULL | 처리 조건                                                                                      |
| ------------------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id`                      | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `integration_id` → [`integrations`](#table-integrations).`id` | SET NULL  | 허용 | Drive 연결 해제 시 해당 source의 읽기·쓰기 중단. 설정 상태를 연결 해제로 갱신한다.             |
| `device_id` → [`devices`](#table-devices).`id`                | SET NULL  | 허용 | PC 기기 해제 시 명령 취소/대조 후 해당 위치 접근 중단.                                         |

- 최초 등록과 위치 설정·권한 상태 변경 시각을 구분한다. 해제된 위치에서 새 자료를 읽거나 쓰지 않는다.

- kind drive/pc, purpose input/output.
- 입력·쓰기 폴더 분리.
- PC locator는 로컬 핸들 식별자만.
- 대상 권한 검사는 요청별 재수행.

<a id="table-channel_destinations"></a>

### 외부 알림 목적지 — `channel_destinations`

담당: `settings`

```mermaid
erDiagram
    channel_destinations {
        uuid id PK "외부 알림 목적지 식별자"
        uuid user_id FK "사용자 식별자"
        uuid integration_id FK "외부 연동 식별자"
        text provider "외부 서비스 제공자"
        text target_ref "외부 알림 목적지 참조"
        boolean enabled "활성화"
        timestamptz created_at "알림 목적지 최초 등록 시각 UTC"
        timestamptz updated_at "목적지 설정·활성 여부의 마지막 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                              | ON DELETE | NULL | 처리 조건                                                                                      |
| ------------------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id`                      | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `integration_id` → [`integrations`](#table-integrations).`id` | RESTRICT  | 불허 | 토큰 회수 후 해당 목적지 비활성/삭제. 이미 전송한 notification 이력은 독립 보존.               |

- 최초 연결 및 목적지 설정·활성 여부의 변경 시각을 기록한다. 실제 발송 이력은 알림 전송 기록에서 관리한다.

- 허용 DM/비공개 목적지만.
- 비밀은 integrations 소유.

업무별 역할은 아래 `review_requests`, `delivery_recipients`, `evidence_tasks` 및 `resource_grants`로 관리한다. 공통 가입자에게 동일 메인 화면을 제공한다. 조직 직급이나 고정 계정 role로 작성자/검토자를 분리하지 않는다.

<a id="table-credential_revocations"></a>

### 제공자 자격증명 폐기 대기 — `credential_revocations`

담당: `auth`

```mermaid
erDiagram
    credential_revocations {
        uuid id PK "폐기 실행 식별자"
        uuid deletion_id "명시 삭제 결과 연결 · NULL 허용"
        text provider "제공자"
        text principal_digest "재연결 경합 확인용 제공자 계정 해시 · NULL 허용"
        jsonb encrypted_credentials "폐기에만 사용하는 보호된 토큰; 종결 시 빈 객체"
        text status "pending/revoked/unconfirmed/not_supported"
        integer attempt_count "폐기 시도 수"
        timestamptz next_attempt_at "다음 폐기 예정 · NULL 허용"
        timestamptz lease_until "실행권 만료 · NULL 허용"
        timestamptz created_at "최초 등록 UTC"
        timestamptz expires_at "90일 상한 UTC"
    }
```

계정 삭제 이후에도 외부 토큰 폐기를 재개할 수 있도록 사용자 FK는 두지 않는다. 기존 연동의 토큰을 암호화된 형태로만 복사하여 신규 접근은 같은 TX에서 차단한다. 제공자 호출은 TX 밖에서 최대 3회; 성공·실패·미지원 시 자격증명과 계정 해시를 제거하고 최소 감사만 기록한다. 정상 연동 해제의 결과 조회를 위해 종결 상태와 삭제 ID는 삭제 기한까지 남길 수 있다. 외부 폐기 미확인과 로컬 삭제 성공을 구분한다.

- 폐기 상태 CHECK 및 시도 횟수 0~3 CHECK, `(principal_digest,status)`, `(status,next_attempt_at)`, `deletion_id`, 만료 인덱스. 공유 채널은 `not_supported`로 종결하고 다른 로컬 사용자의 연동을 폐기하지 않는다.

## 3. 업무·일정·작업 실행

```mermaid
erDiagram
    USERS ||--o{ WORKFLOWS : "소유"
    USERS ||--o{ ACTIVE_SLOTS : "실행"
    USERS ||--o{ SCHEDULES : "소유"
    SCHEDULES ||--o{ SCHEDULE_OCCURRENCES : "회차 생성"
    WORKFLOWS ||--o{ WORKFLOW_RUNS : "작성 실행"
    SCHEDULE_OCCURRENCES o|--o| WORKFLOWS : "업무 시작"
    WORKFLOW_RUNS ||--o| ACTIVE_SLOTS : "슬롯 보유"
    WORKFLOWS ||--o{ JOBS : "작업 보유"
    JOBS ||--o{ JOB_ATTEMPTS : "기록"
    USERS ||--o{ PC_COMMANDS : "권한 부여"
```

**테이블별 컬럼 및 제약**

<a id="table-workflows"></a>

### 업무 — `workflows`

담당: `workflow`

```mermaid
erDiagram
    workflows {
        uuid id PK "업무 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        text start_key "같은 업무 시작 요청의 중복 방지 키 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        uuid occurrence_id FK "예약 실행 회차 식별자 · NULL 허용"
        timestamptz created_at "생성 시각"
        timestamptz expires_at "해당 기록의 만료 시각"
        text access_state "접근 허용·차단 상태"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 기존 필수 필드 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                             | ON DELETE | NULL | 처리 조건                                                                                      |
| ---------------------------------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`                                    | RESTRICT  | 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `occurrence_id` → [`schedule_occurrences`](#table-schedule_occurrences).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |

- UQ(owner_id,start_key), occurrence_id UQ(있는 경우).
- 업무 자체는 여러 작성 run 및 승인/후속 작업을 가질 수 있다.
- 개인 소유.
- 보존: [R90](#r90).

<a id="table-workflow_runs"></a>

### 업무의 작성 실행 — `workflow_runs`

담당: `workflow`

```mermaid
erDiagram
    workflow_runs {
        uuid id PK "업무의 작성 실행 식별자"
        text resume_status "재개할 상태 · NULL 허용"
        text resume_blocked_stage "재개할 차단 단계 · NULL 허용"
        boolean resume_slot_held "차단 전 슬롯 보유 여부 · NULL 허용"
        uuid workflow_id FK "업무 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text kind "대상 또는 작업 종류 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text status "업무의 작성 실행의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid template_id FK "보고서 양식 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        jsonb settings_snapshot "업무 시작 시 확정한 설정 고정 기록 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz period_start "보고 기간 시작 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz period_end "보고 기간 종료 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz deadline_at "마감 시각 · NULL 허용"
        timestamptz queue_at "대기열에 등록된 시각 · NULL 허용"
        bigint queue_order "대기열 처리 순번 · NULL 허용"
        text blocked_stage "해결이 필요한 처리 단계 · NULL 허용"
        timestamptz input_selection_closed_at "사용자의 입력 선택 조작 종료 시각 · NULL 허용"
        bigint state_version "사용자에게 보이는 확정 상태 변경 번호 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz selection_finalized_at "자동 탐색 및 전체 실제 선택 목록 확정 · NULL 허용"
        jsonb generation_input_snapshot "생성 시작 시 입력·원본·전사·추출·양식·모델·프롬프트·단어집 버전 고정 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `workflow_id`, `owner_id`, `kind`, `status`, `settings_snapshot`, `period_start`, `period_end`, `state_version` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                   | ON DELETE | NULL                | 처리 조건                                                                                               |
| ------------------------------------------------------------------ | --------- | ------------------- | ------------------------------------------------------------------------------------------------------- |
| `workflow_id` → [`workflows`](#table-workflows).`id`               | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제.  |
| `owner_id` → [`users`](#table-users).`id`                          | RESTRICT  | 최소 관계 행만 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제.          |
| `template_id` → [`report_templates`](#table-report_templates).`id` | SET NULL  | 참조 해제 시 허용   | 양식 삭제 시 실행 중 생성/승인 조건 재검사. 사용 가능한 고정 정의가 없으면 해결 대기; 성공 이력은 유지. |

- kind initial/revision/restore. status는 상태 전이 v1.25 §3. period_start < period_end.
- 처음 슬롯 확보 시 실행 설정 확정, 시작 후 변경 금지.
- 다음 버전에는 기존 업무 설정과 별도 변경 승인 대상 적용.
- queue_at은 예약 예정 시각 또는 재개 등록 시각. queue_order는 등록순. 수동·자동·예약 흐름은 같은 입력 준비 게이트를 사용한다. 필수 역할 누락·모호 후보·미검증 선택 파일이면 status=blocked, blocked_stage=input_collection로 저장하고 generation_input_snapshot 및 생성 Job을 만들지 않는다. 선택 보완은 run 잠금 아래 input_selection_closed_at·selection_finalized_at만 초기화하며 기존 input_items 후보를 보존하고 discovery를 enqueue하지 않는다. 이후 completeInputSelection은 pending collection이 없으면 같은 후보를 재사용한다. 필수 역할과 Run 전체 valid 입력 최소 1개, 또는 역할이 없는 기존 양식의 비제외 전체 valid 준비 조건을 만족한 뒤 run 잠금에서 Job UQ(effect_key)를 등록한다. source 권한·owner·분류 정책과 입력 digest를 수집 후 및 snapshot 직전에 재검사한다. 시작한 snapshot은 불변.
- 보존: [R90](#r90).

<a id="table-active_slots"></a>

### 사용자별 활성 업무 슬롯 — `active_slots`

담당: `workflow`

```mermaid
erDiagram
    users ||--o{ active_slots : "실행"
    workflow_runs ||--o| active_slots : "점유"

    active_slots {
        uuid owner_id PK, FK "실행 사용자 식별자"
        uuid run_id PK, FK, UK "작성 실행 식별자"
        timestamptz acquired_at "획득 시각"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                        | ON DELETE | NULL | 처리 조건                                                                            |
| ------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `owner_id` → [`users`](#table-users).`id`               | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id` | RESTRICT  | 불허 | 작성 실행 만료·종료와 슬롯 해제를 함께 커밋. 후속 승인 Job은 독립.                   |

- 기본 키는 `(owner_id, run_id)`다. `UNIQUE(run_id)`로 실행당 슬롯을 하나로 제한한다.
- 서버는 사용자 행을 잠그고 실행 상태와 슬롯을 같은 트랜잭션에서 변경한다. 승인하거나 종료한 실행의 슬롯만 해제한다.
- 사용자는 여러 수동 업무를 동시에 진행할 수 있다. 사용자당 LLM 동시 실행은 1개로 제한한다. 다른 사람의 검토와 후속 작업에는 작성 슬롯이 필요하지 않다.

<a id="table-schedules"></a>

### 정기 실행 일정 — `schedules`

담당: `workflow`

```mermaid
erDiagram
    schedules {
        uuid id PK "정기 실행 일정 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자"
        boolean enabled "활성화"
        bigint schedule_version "정기 일정 버전"
        text frequency "주기"
        jsonb local_rule "현지 시간 기준 예약 실행 규칙"
        text timezone "시간대"
        jsonb period_rule "보고 기간 산정 규칙"
        jsonb settings_ref "일정에서 사용할 설정 참조"
        timestamptz created_at "일정 최초 등록 시각 UTC"
        timestamptz updated_at "일정 설정·활성 여부의 마지막 변경 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                          | ON DELETE | NULL | 처리 조건                                                                                      |
| ----------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |

- 설정이 변경될 때 `schedule_version` 및 `updated_at`을 함께 갱신한다. 회차 예정·실행 시각은 별도이며 기존 회차를 덮어쓰지 않는다.

- daily/weekly/monthly, IANA·말일 정책.
- 일정 수정 시 버전 증가.
- 실행 시점 설정 고정.

<a id="table-schedule_occurrences"></a>

### 예약 실행 회차 — `schedule_occurrences`

담당: `workflow`

```mermaid
erDiagram
    schedule_occurrences {
        uuid id PK "예약 실행 회차 식별자"
        uuid schedule_id FK "정기 일정 식별자 · 참조 삭제 후 NULL 허용"
        timestamptz scheduled_at "예약 시각"
        text timezone "시간대"
        timestamptz period_start "보고 기간 시작"
        timestamptz period_end "보고 기간 종료"
        bigint registration_order "동률 회차의 등록 순서"
        text status "예약 실행 회차의 처리 상태"
        bigint schedule_version "정기 일정 버전"
        jsonb settings_snapshot "회차 생성 시 확정한 양식·정의 digest·범위·출처·입력 역할 매핑 snapshot"
        uuid template_override_id FK "NULL 허용 · 미실행 회차 양식 변경"
        boolean template_override_missing "변경 양식 참조 제거 여부"
        timestamptz started_at "시작 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                     | ON DELETE | NULL              | 처리 조건                                                                                        |
| ---------------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------------------ |
| `schedule_id` → [`schedules`](#table-schedules).`id` | SET NULL  | 참조 해제 시 허용 | 일정 삭제 전에 미실행 회차 취소. 유효한 회차의 예정 시각·기간·버전은 유지하며 재실행하지 않는다. |
| `template_override_id` → [`report_templates`](#table-report_templates).`id` | SET NULL | 허용 | 삭제 전 접근 차단과 missing=true를 같은 트랜잭션에서 확정한다. NULL 전환 뒤 과거 양식으로 자동 복구하지 않고 해당 미실행 회차를 재선택 대기로 유지한다. |

- UQ(schedule_id,scheduled_at), UQ(registration_order) 또는 DB sequence.
- `settings_snapshot`은 생성 시점의 schedule_version, 양식 버전·definition_digest, 보고 범위, input modes/source IDs, role_mappings의 source_ids·title_query 및 일정 기본값을 보존한다. snapshot은 권한을 부여하지 않으며 회차 시작·수집·계산·외부 효과 직전에 현재 owner·멤버십·source·분류 정책을 다시 검사한다. 시작된 회차는 변경하지 않는다.
- `template_override_id`는 `report_templates.id`를 참조한다. NULL이고 missing=false면 원래 일정 버전의 양식을 사용한다. missing=true면 재선택 대기다. 유효한 새 override 설정 시 missing=false로 바꾼다. 기존 회차는 NULL과 false로 이관하며 다른 설정은 원래 일정 버전에서 읽는다. 접근 차단된 양식은 실행하지 않는다. 시작 후 수정 금지.
- 예정 기간 불변. started/cancelled 종결.
- 보존: [R90](#r90).

<a id="table-jobs"></a>

### 서버 작업 — `jobs`

담당: `workflow`

```mermaid
erDiagram
    jobs {
        uuid id PK "서버 작업 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid workflow_id FK "업무 식별자 · NULL 허용"
        uuid run_id FK "작성 실행 식별자 · NULL 허용"
        text kind "서버 Job의 실행 종류 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid request_id "추적용 서버 요청 ID · NULL 허용, 권한 판단에 사용하지 않음"
        text traceparent "서버 발급 W3C trace context · NULL 허용, 최소 관계 행에서는 제거"
        uuid target_id "작업이 처리할 실제 대상 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text effect_key "같은 업무 효과의 중복 방지 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text status "서버 작업의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        integer attempt_count "현재 복구 주기 내 실행 시도 횟수 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        integer recovery_round "명시적 복구를 포함한 작업 재시도 주기 번호 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz next_attempt_at "다음 실행 시도 예정 시각 · NULL 허용"
        timestamptz next_dispatch_at "다음 Redis 전달 검사 시각 · NULL 허용"
        timestamptz dispatch_until "작업 전달 처리권 만료 시각 · NULL 허용"
        timestamptz last_published_at "마지막 작업 메시지 발행 시각 · NULL 허용"
        text lease_owner "Job 실행권을 보유한 Worker 식별자 · NULL 허용"
        timestamptz lease_until "Job 실행권 만료 시각 · NULL 허용"
        bigint lease_epoch "Job 실행권의 세대 번호(이전 실행 결과 차단) · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        jsonb input_ref "작업이 처리할 입력 참조 정보 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid result_ref "작업 종류별 결과 레코드 ID · NULL 허용"
        jsonb error_info "API Error와 동일한 구조 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
        timestamptz unknown_since "외부 결과 불명확 최초 시각 · NULL 허용"
        integer reconcile_count "현재 불명확 처리의 자동 조회 대조 횟수 0~3 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz next_reconcile_at "다음 결과 조회 시각 · NULL 허용"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state만 유지하고 나머지는 NULL. 접근 가능한 정상 행에서는 `owner_id`, `kind`, `target_id`, `effect_key`, `status`, `attempt_count`, `recovery_round`, `lease_epoch`, `input_ref`, `reconcile_count` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                        | ON DELETE | NULL                | 처리 조건                                                                                      |
| ------------------------------------------------------- | --------- | ------------------- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`               | RESTRICT  | 최소 관계 행만 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `workflow_id` → [`workflows`](#table-workflows).`id`    | SET NULL  | 허용                | 업무 관계 제거가 유효 승인 후속 처리의 자동 취소가 되지 않도록 해당 승인 ID 조건으로 판단.     |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id` | SET NULL  | 허용                | 실행이 삭제/만료되면 해당 실행의 미완료 Job 취소/불명확 처리; 유효 승인 후속 Job은 독립.       |

- UQ(effect_key). `target_id`는 작업 종류별 실제 대상 ID를 검증한다. `result_ref`는 실제 결과 레코드가 있을 때만 저장하는 UUID이며, 규칙 증빙 검증 결과도 허용한다. 증빙 원본 파일 참조는 아니다. 결과 종류별 매핑 및 접근 권한은 공개 기능의 반환 계약에서 검사한다.
- 전역 검사/삭제 등 workflow 없는 Job 허용.
- 메시지에는 Job ID만.
- 입력 원문·토큰 보관 금지.
- 실행 상태와 전달 기록 별도. `reconcile_count` 기본 0, CHECK 0~3. 불명확 시각·다음 대조 시각은 unknown 전이와 함께 기록하고, 같은 불명확 회차의 중복 대조는 Job 행 잠금에서 차단한다. 새 외부 시도가 승인된 경우에만 대조 카운트를 초기화한다. 30초·2분·10분 대조 시점을 최초 불명확 시각 기준으로 계산한다. 실제 조회 권한/ID가 없으면 자동 대조를 중단한다.
- `input_ref`의 고정 입력은 생성 성공 전 명시 범위 변경 및 기존 실행권 무효화와 같은 트랜잭션에서만 갱신할 수 있다. 동일 효과 키·비용 이력은 유지한다.
- error_info는 code/origin/stage/resolution_owner/retryable/message/request_id/external_result를 포함하고 error_code와 일치. 권한·만료·실행권 재검사 후 결과 확정.
- 보존: [R90](#r90).

- AI 사용량의 개인 귀속은 [서비스 운영 데이터](#서비스-운영-데이터)의 정책에 따라 `owner_id`로 확인한다. 팀별 AI 귀속은 기록하지 않는다.

<a id="table-job_attempts"></a>

### 서버 작업 실행 시도 — `job_attempts`

담당: `workflow`

```mermaid
erDiagram
    job_attempts {
        uuid id PK "서버 작업 실행 시도 식별자"
        uuid job_id FK "서버 작업 식별자"
        integer recovery_round "명시적 복구를 포함한 작업 재시도 주기 번호"
        integer attempt_no "복구 주기 내 시도 번호"
        bigint lease_epoch "Job 실행권의 세대 번호(이전 실행 결과 차단)"
        timestamptz started_at "시작 시각"
        timestamptz effect_started_at "외부 또는 업무 효과 실행 시작 시각 · NULL 허용"
        timestamptz finished_at "종료 시각 · NULL 허용"
        text outcome "개별 시도의 성공·실패·불명확 결과 · NULL 허용"
        text provider_result_ref "외부 처리 결과를 확인할 참조 · NULL 허용"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        jsonb recipient_membership_snapshot "발송 시도 직전 수신자별 가입 자격 고정 기록 · NULL 허용"
        jsonb error_info "개별 실행 시도의 공통 오류 및 외부 결과 확실성 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
        integer input_token_estimate "호출 전 계산한 입력 토큰 수 · NULL 허용"
        integer output_token_limit "호출에 예약한 최대 출력 토큰 수 · NULL 허용"
        integer actual_input_tokens "제공자가 반환한 실제 입력 토큰 수 · NULL 허용"
        integer actual_output_tokens "제공자가 반환한 실제 출력·과금 토큰 수 · NULL 허용"
        bigint reserved_cost_microusd "호출 전 예약한 최대 비용 마이크로 USD · NULL 허용"
        bigint actual_cost_microusd "확인된 실제 비용 마이크로 USD · NULL 허용"
        text usage_state "AI 사용량 확인 상태 reserved/confirmed/unknown/not_started · NULL 허용"
        jsonb pricing_snapshot "적용 모델·단가·계산 근거의 고정 기록 · NULL 허용"
        uuid usage_user_id FK "AI 사용량의 개인 소유자 · 비AI·삭제 최소 행은 NULL 허용"
        uuid usage_company_id FK "AI 사용량의 회사 owner · 개인·비AI 시도는 NULL"
        uuid usage_actor_user_id FK "회사의 AI 시도를 실행한 사용자 · 감사/사용자 안전 한도용"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                               | ON DELETE | NULL        | 처리 조건                                                                                                                                    |
| ---------------------------------------------- | --------- | ----------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `job_id` → [`jobs`](#table-jobs).`id`          | RESTRICT  | 불허        | Job의 내용이 만료되어도 유효한 독립 시도 이력에 ID 연결만 유지. 새 작업 실행 불가.                                                           |
| `usage_user_id` → [`users`](#table-users).`id` | RESTRICT  | 조건부 허용 | AI 시도 생성 시 Job 소유자를 고정한다. 비AI 시도·개인 삭제 및 만료로 정리된 최소 행은 NULL. 계정 삭제 전 개인 기록을 기존 정책대로 정리한다. |
| `usage_company_id` → [`companies`](#table-companies).`id` | RESTRICT | 허용 | 회사 owner 호출에 한해 비용을 귀속한다. 값이 있으면 `usage_user_id`는 NULL이며 같은 시도를 개인 예산에 중복 합산하지 않는다. |
| `usage_actor_user_id` → [`users`](#table-users).`id` | SET NULL | 허용 | 회사 시도 실행자를 감사·기존 사용자별 안전 한도에만 사용한다. 회사 비용 귀속이나 직원별 비용 보고로 사용하지 않는다. |

- UQ(job_id,recovery_round,attempt_no).
- 외부 효과 전 기록.
- 결과 불명확 판정 근거.
- 최대 3회/복구 주기. 실행권 만료·최대 시간·대조 검사 설정은 상태 전이 6~7절을 따른다.
- AI 시도만 usage_state를 사용한다. `reserved`/`unknown`이면 최대 예약 비용을 유지, `confirmed`이면 확인 비용, `not_started`이면 미호출 확정 근거가 있을 때만 0으로 처리한다. 모든 토큰·금액은 0 이상; 실제 사용량을 모를 때 0으로 채우지 않는다.
- 금액은 정수 마이크로 USD(1 USD=1,000,000)로 저장한다. 같은 Job의 모든 recovery_round/attempt 비용 합계와 유효 예약을 Job 잠금에서 검사해 최대 300,000을 넘지 않게 한다. 제공자 과금이 예측 상한을 넘으면 새 호출을 차단·운영 확인한다. 각 단계의 Job별 한도이며 사용자의 청구액이 아니다. `pricing_snapshot`에는 모델·단가·계산 기준만 저장, 토큰 원문 금지.
- 성공한 효과는 새 주기에서도 반복 금지.
- 외부 접수/실패/불명확을 구분하며 민감 원문·토큰은 저장하지 않는다.
- 보존: [R90](#r90).

- AI 시도는 생성 시 Job의 `owner_id`를 `usage_user_id`로 고정한다. 부모 Job이 먼저 최소 관계 행으로 정리돼도 유효한 시도는 소유자를 유지하며 자체 만료·탈퇴 정책을 따른다. 소유자가 확인되지 않는 과거 시도는 추정해 귀속하지 않는다. 팀 소속 변경·팀 삭제는 개인 AI 기록을 변경하지 않는다.

<a id="table-pc_commands"></a>

### 브라우저 PC 파일 조작 요청 — `pc_commands`

회사 PC 자동 수집의 `list`·`read` 작업은 `jobs.input_ref.company_pc_policy_snapshot`에 지정 버전(`designation_version`)과 기밀 정책 버전(`classification_policy_version`)을 저장한다. 서버는 명령 인수와 결과 반영 시 출처, 기기, 소유자, 권한과 두 버전을 다시 확인한다. 이 값은 작업의 JSON 데이터이며 `pc_commands`에 별도 지정 외래 키를 두지 않는다.

담당: `workflow`

```mermaid
erDiagram
    pc_commands {
        uuid id PK "브라우저 PC 파일 조작 요청 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자"
        uuid job_id FK "서버 작업 식별자"
        uuid device_id FK "기기 식별자 · 참조 삭제 후 NULL 허용"
        uuid source_id FK "자료 출처 식별자 · 참조 삭제 후 NULL 허용"
        text action "조치"
        text status "브라우저 PC 파일 조작 요청의 처리 상태"
        text command_key "PC 조작 중복 방지 키"
        jsonb target "조작·처리 대상 정보"
        text claim_token_digest "PC 조작 실행권 토큰의 해시 · NULL 허용"
        timestamptz claim_until "PC 조작 실행권 만료 시각 · NULL 허용"
        jsonb result "결과 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                               | ON DELETE | NULL              | 처리 조건                                                                                              |
| ---------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------------------------ |
| `owner_id` → [`users`](#table-users).`id`      | RESTRICT  | 불허              | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제.         |
| `job_id` → [`jobs`](#table-jobs).`id`          | RESTRICT  | 불허              | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `device_id` → [`devices`](#table-devices).`id` | SET NULL  | 참조 해제 시 허용 | 기기 연결 해제 시 실행권 무효화. 시작된 쓰기는 결과 대조만 허용.                                       |
| `source_id` → [`sources`](#table-sources).`id` | SET NULL  | 참조 해제 시 허용 | 해제·삭제 후 PC 새 조작 금지. 이미 시작한 외부 효과는 별도 확인.                                       |

- UQ(command_key), action list/read/check/write.
- 활성 기기·사용자·권한 검사.
- 실제 바이트는 파일 참조로 제출.
- 미접속/재승인/권한 철회/결과 불명확을 구분.
- 보존: [R90](#r90).

<a id="table-command_keys"></a>

### 중복 요청 방지 기록 — `command_keys`

담당: 공통 DB

```mermaid
erDiagram
    command_keys {
        uuid user_id PK, FK "사용자 식별자"
        text scope PK "이 기록이 적용되는 권한·자료·팀 범위"
        text key PK "중복 요청을 구분하는 키"
        text request_digest "동일 요청 판별용 요청 내용 해시"
        uuid result_ref "중복 방지 명령이 이미 생성한 결과 자원 ID · NULL 허용"
        integer result_status "기존 명령의 HTTP 결과 코드 · NULL 허용"
        jsonb result_context "백업 재등록의 상태 및 결과 참조 ID 목록만 · NULL 허용"
        timestamptz expires_at "해당 기록의 만료 시각"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                         | ON DELETE | NULL | 처리 조건                                                                            |
| ---------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `user_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |

- PK(user_id,scope,key).
- 동일 키·다른 내용은 409.
- 업무 변경과 함께 확정.
- 민감 요청/응답 원문 저장 금지.
- 접근권한/기한은 재조회 때도 검사.

Job 종류는 `collect_document`, `extract_document`, `transcribe`, `generate_report`, `check_report`, `prepare_pdf`, `send_message`, `store_backup`, `validate_evidence`, `notify`, `track_document`, `prepare_backup`, `check_backup`, `purge_data`, `index_document`, `pc_command` 등이며 같은 `kind + target + effect_key`로 구분한다.

증빙 AI·보고서 재생성 Job은 없다. 운영 실행량 분류는 내부 설정이며 모듈 추가가 아니다.

실행권 조건: `UPDATE jobs ... WHERE id=:id AND status='pending' AND ...`로 획득, `lease_epoch`를 증가시킨다. 결과 확정은 `status='running' AND lease_epoch=:epoch AND lease_owner=:worker AND lease_until>db_now` 조건을 만족해야 한다. 실행권 갱신/회수는 동일 조건과 DB 시각으로 처리한다.

복구 시 외부 효과 시작 기록이 있고 미접수 확증이 없으면 `unknown`. Job 종류별 대상 존재·권한·기한 검사 및 성공 여부는 해당 업무 모듈이 수행한다. 사용자별 LLM 동시 1개는 owner 행을 잠그고 실행 중인 generate/check Job의 유효 실행권 및 아직 끝나지 않은 호출을 검사한다. 중단 요청만으로 외부 호출이 끝났다고 간주하지 않는다.

## 4. 저장 파일·원본 자료·녹음

```mermaid
erDiagram
    FILE_BLOBS ||--o{ FILE_REFS : "파일 저장"
    USERS ||--o{ FILE_REFS : "소유"
    FILE_REFS ||--o{ RESOURCE_GRANTS : "권한 부여"
    USERS ||--o{ DOCUMENT_VERSIONS : "버전 소유"
    DOCUMENTS ||--o{ DOCUMENT_VERSIONS : "버전 보유"
    DOCUMENT_VERSIONS ||--|| FILE_REFS : "원본 참조"
    WORKFLOW_RUNS ||--o{ INPUT_ITEMS : "선택"
    DOCUMENT_VERSIONS o|--o{ INPUT_ITEMS : "입력 제공"
    RECORDINGS ||--o{ AUDIO_CHUNKS : "포함"
    AUDIO_CHUNKS ||--|| FILE_REFS : "파일 저장"
    RECORDINGS ||--o{ TRANSCRIPTS : "전사 결과 보유"
    DICTIONARY_VERSIONS o|--o{ TRANSCRIPTS : "단어집 적용"
```

**테이블별 컬럼 및 제약**

<a id="table-file_blobs"></a>

### 실제 저장 파일 바이트 — `file_blobs`

담당: `platform/storage`

```mermaid
erDiagram
    file_blobs {
        uuid id PK "실제 저장 파일 바이트 식별자"
        text sha256 "파일 바이트의 SHA-256 해시"
        bigint size_bytes "파일 크기(바이트)"
        text object_key "S3에 저장된 실제 객체의 내부 키"
        text state "실제 저장 파일의 보관·삭제 상태"
        timestamptz created_at "생성 시각"
    }
```

- UQ(sha256,size_bytes) 및 UQ(object_key).
- 동일 SHA-256은 동일 바이트로 판단.
- 업로드 검증 후 참조 연결. state staged/available/purge_pending/purged.
- 이 행 자체는 접근 권한이 아님.

<a id="table-file_refs"></a>

### 논리적 파일 참조 — `file_refs`

담당: 소유 모듈/공통 저장 기능

```mermaid
erDiagram
    file_refs {
        uuid id PK "논리적 파일 참조 식별자"
        uuid blob_id FK "실제 저장 파일 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자"
        text kind "대상 또는 작업 종류"
        uuid resource_id "자원 식별자"
        text filename "파일명"
        text media_type "매체 유형"
        text access_state "접근 허용·차단 상태"
        timestamptz expires_at "해당 기록의 만료 시각"
        timestamptz created_at "최초 저장 UTC 시각"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                   | ON DELETE | NULL | 처리 조건                                                                                      |
| -------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `blob_id` → [`file_blobs`](#table-file_blobs).`id` | RESTRICT  | 불허 | 유효 참조와 필요한 실행 중 참조가 0이고 신규 참조 등록을 막은 뒤 S3 객체와 blob 행을 정리.     |
| `owner_id` → [`users`](#table-users).`id`          | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |

- kind source/audio/chunk/report_pdf/recipient_pdf/approval_attachment/backup_json/backup_manifest 등.
- 논리 권한·기한·삭제는 참조 단위. resource_id는 해당 모듈의 실제 대상 확인.
- 해시로 파일 다운로드를 허용하지 않음.
- 보존: [R90](#r90).

- 저장량은 개인 소유자 기준이다. 팀 필터는 [서비스 운영 데이터](#서비스-운영-데이터)의 조회 시점 활성 소속을 따른다.

<a id="table-resource_grants"></a>

### 자원 접근 권한 부여 — `resource_grants`

담당: 소유 모듈

```mermaid
erDiagram
    resource_grants {
        uuid id PK "자원 접근 권한 부여 식별자"
        text resource_kind "자원 종류"
        uuid resource_id "자원 식별자"
        uuid user_id FK "사용자 식별자"
        text role "해당 대상에 배정된 역할"
        jsonb scope "해당 자원에 허용된 접근 범위"
        timestamptz valid_until "권한 유효 종료 시각"
        timestamptz revoked_at "회수·철회 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                         | ON DELETE | NULL | 처리 조건                                                                            |
| ---------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `user_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |

- resource_kind/version 대상 일치, 권한 부여 근거와 업무별 역할 검사. file_ref인 경우 직접 참조 권한만 제공, blob/원본 권한 전파 금지.
- UQ(resource_kind,resource_id,user_id,role).
- 별도 팀 소유권 추상화 없음.
- 보존: [R90](#r90).

<a id="table-storage_usage"></a>

### 사용자별 저장 용량 사용량 — `storage_usage`

담당: 공통 저장 기능

```mermaid
erDiagram
    storage_usage {
        uuid owner_id PK, FK "개인 소유 사용자 식별자"
        bigint used_bytes "사용자에게 산정한 사용량(바이트)"
        bigint reserved_bytes "업로드를 위해 예약한 용량(바이트)"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                          | ON DELETE | NULL | 처리 조건                                                                            |
| ----------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------ |
| `owner_id` → [`users`](#table-users).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |

- CHECK >=0, 잠금 아래 used+reserved ≤ 2 GiB.
- 사용량은 유효한 독립 논리 참조별 blob.size_bytes 합이다. 같은 50 MB 바이트의 별도 참조 3개는 150 MB, 기존 참조 조회·재사용은 재계량하지 않는다. 증빙 파일은 저장하지 않는다.
- 물리 중복 제거와 분리.

<a id="table-upload_reservations"></a>

### 업로드 용량 예약 — `upload_reservations`

담당: 공통 저장 기능

```mermaid
erDiagram
    upload_reservations {
        uuid id PK "업로드 용량 예약 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자"
        text upload_key "동일 업로드 예약 중복 방지 키"
        bigint declared_bytes "업로드 예약 시 신고한 파일 크기(바이트)"
        bigint actual_bytes "실측 파일 바이트 수 · NULL 허용"
        timestamptz expires_at "해당 기록의 만료 시각"
        text status "업로드 용량 예약의 처리 상태"
        text purpose "업로드 목적 input/backup/pc_result"
        uuid run_id FK "대상 작성 실행 · NULL 허용"
        uuid input_id FK "대상 입력 자료 · NULL 허용"
        uuid target_id "목적별 실제 대상 · NULL 허용"
        text filename "사용자가 신고한 파일명"
        text media_type "신고 매체 유형"
        text staged_object_key "임시 저장 객체 키 · NULL 허용"
        text sha256 "실측 바이트 해시 · NULL 허용"
        uuid committed_file_ref_id FK "확정된 논리 참조 · NULL 허용"
        timestamptz created_at "용량 예약 생성 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                               | ON DELETE | NULL | 처리 조건                                                                                      |
| -------------------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`                      | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id`        | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `input_id` → [`input_items`](#table-input_items).`id`          | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `committed_file_ref_id` → [`file_refs`](#table-file_refs).`id` | SET NULL  | 허용 | 참조 삭제로 동일 예약의 재확정이나 재계량 금지. 예약 정리/해제 먼저.                           |

- 예약 생성 시각과 예약 만료 시각을 분리한다. 만료·해제 시 예약 용량을 반환하며, 실제 파일의 90일 보존 기준은 논리 파일 참조에서 관리한다.

- UQ(owner_id,upload_key), reserved/staged/committed/released/expired.
- 업로드 전 용량 예약, 실측 크기 검증 후 참조 확정·사용량 반영, 실패/만료 시 해제.
- CHECK 목적 enum(input,backup,pc_result), 신고/실측 0 이상, input 목적 run_id/input_id 필수 및 소유자 일치. 증빙 목적 없음. 사용자 용량 행 잠금 아래 예약→검증→참조·계량 확정과 예약 해제; committed_file_ref_id 재사용으로 중복 차감 금지. 임시 키와 확정 참조는 상태별 필수; 실패/만료 임시 객체 삭제.

- 저장량은 개인 소유자 기준이다. 팀 필터는 [서비스 운영 데이터](#서비스-운영-데이터)의 조회 시점 활성 소속을 따른다.

<a id="table-documents"></a>

### 원본 문서 — `documents`

담당: `document`

```mermaid
erDiagram
    documents {
        uuid id PK "원본 문서 식별자"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        uuid source_id FK "자료 출처 식별자 · NULL 허용"
        text external_id "외부 파일·자원 식별자 · NULL 허용"
        text title "실제 제목 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        uuid latest_version_id FK "최신 원본 버전 식별자 · NULL 허용"
        boolean tracked "변경 감지 대상 지정 여부 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        timestamptz last_successful_check_at "이 원본의 추적 검사에서 마지막으로 성공을 확인한 UTC 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 기존 필수 필드 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                           | ON DELETE | NULL | 처리 조건                                                                                      |
| -------------------------------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`                                  | RESTRICT  | 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `source_id` → [`sources`](#table-sources).`id`                             | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `latest_version_id` → [`document_versions`](#table-document_versions).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |

- Drive/PC/직접 입력 출처 구분.
- 같은 제목 별개.
- 출처가 확인되는 경우 UQ(owner_id,source_id,external_id).
- `last_successful_check_at`의 초깃값은 NULL이다. 서버가 현재 원본의 추적 검사 결과를 검증하고 성공을 확정하는 트랜잭션에서 기록한다. 변경이 없는 재검사도 갱신한다. PC 명령 인계, 실패·미확정, 추적 설정 변경은 갱신하지 않는다. 이전 원본의 지연 응답은 반영하지 않으며 같은 성공의 재전달로 시각을 바꾸지 않는다. 기존 문서는 검증 가능한 성공 기록이 있을 때만 이전 값을 채운다.
- API의 `tracking_reason`은 조회 시 현재 기기 접속·원본 권한·연동 상태와 해당 원본의 검사 결과에서 계산한다. 확인된 구체적인 사유를 우선하고, 그 밖의 미해결 검사 실패·결과 미확정은 `cannot_verify`로 표시한다. [문서 응답](api.md#schema-Document)
- 보존: [R90](#r90).

<a id="table-document_versions"></a>

### 원본 문서 버전 — `document_versions`

담당: `document`

```mermaid
erDiagram
    document_versions {
        uuid id PK "원본 문서 버전 식별자"
        uuid owner_id FK "원본 정식 버전의 개인 소유자"
        uuid document_id FK "원본 문서 식별자"
        integer version_no "내부 정식 버전 번호"
        uuid parent_version_id FK "이전(부모) 원본 버전 식별자 · NULL 허용"
        text source_version_ref "외부 원본의 버전 참조 · NULL 허용"
        uuid file_ref_id FK "논리적 파일 참조 식별자 · 참조 삭제 후 NULL 허용"
        text extraction_version "본문 추출 결과의 버전 · NULL 허용"
        text extracted_text "원본에서 추출한 본문 · NULL 허용"
        jsonb extraction_metadata "추출 구조·페이지 등 부가 정보 · NULL 허용"
        timestamptz source_modified_at "자료 출처 변경 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                           | ON DELETE | NULL              | 처리 조건                                                                                      |
| -------------------------------------------------------------------------- | --------- | ----------------- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`                                  | RESTRICT  | 불허              | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `document_id` → [`documents`](#table-documents).`id`                       | RESTRICT  | 불허              | 문서 최소 관계 ID만 연결. 유효 버전 자체 owner_id와 원본 권한 검사.                            |
| `parent_version_id` → [`document_versions`](#table-document_versions).`id` | SET NULL  | 허용              | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `file_ref_id` → [`file_refs`](#table-file_refs).`id`                       | SET NULL  | 참조 해제 시 허용 | 삭제·만료된 바이트 접근 차단. 원문이 필요한 미완료 검토만 재확보 요청.                         |

- UQ id만 전역 버전 식별.
- 내부 버전 번호 할당은 문서 잠금으로 직렬화.
- 복원 새 버전, 원본 불변.
- 검색 정보는 ES 파생 데이터.
- 보존: [R90](#r90).

<a id="table-input_items"></a>

### 실제 선택 입력 자료 — `input_items`

담당: `document`

```mermaid
erDiagram
    input_items {
        uuid id PK "실제 선택 입력 자료 식별자"
        uuid run_id FK "작성 실행 식별자"
        text input_key "선택한 입력 자료 중복 방지 키"
        text source_kind "실제 입력 자료의 출처 종류"
        uuid document_version_id FK "원본 문서 버전 식별자 · NULL 허용"
        uuid transcript_id FK "전사 식별자 · NULL 허용"
        text status "실제 선택 입력 자료의 처리 상태"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        uuid source_id FK "등록 Drive/PC 출처 · NULL 허용"
        text role_id "고정 양식 버전의 입력 역할 ID · NULL 허용"
        text external_id "외부 파일 식별자 · NULL 허용"
        uuid upload_id FK "직접 업로드 예약 식별자 · NULL 허용"
        uuid recording_id FK "선택 녹음 식별자 · NULL 허용"
        text client_filename "사용자 선택 파일명 · NULL 허용"
        jsonb error_info "공통 오류·해결 담당·재시도 여부 · NULL 허용"
        timestamptz excluded_at "사용자 명시 제외 시각 · NULL 허용"
        uuid excluded_by FK "명시 제외 수행자 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                             | ON DELETE | NULL | 처리 조건                                                                                              |
| ---------------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id`                      | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `document_version_id` → [`document_versions`](#table-document_versions).`id` | SET NULL  | 허용 | 필요한 입력을 실패/해결 대기로 변경. 제외된 입력은 다시 valid로 만들지 않음.                           |
| `transcript_id` → [`transcripts`](#table-transcripts).`id`                   | SET NULL  | 허용 | 전사 근거가 사라지면 필요한 입력만 해결 대기. 성공 초안은 재생성하지 않음.                             |
| `source_id` → [`sources`](#table-sources).`id`                               | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |
| `upload_id` → [`upload_reservations`](#table-upload_reservations).`id`       | SET NULL  | 허용 | 업로드 임시 예약 삭제로 확정 원본 참조를 다시 지우지 않는다.                                           |
| `recording_id` → [`recordings`](#table-recordings).`id`                      | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |
| `excluded_by` → [`users`](#table-users).`id`                                 | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- UQ(run_id,input_key), valid이면 정확히 하나의 유효 본문/전사 참조.
- 실제 선택 자료만 행 생성.
- 보고서당 자료 20개 한도, 녹음 조각은 입력 자료 개수로 각각 세지 않는다.
- 동시 추가·역할 집합 교체는 run 잠금. PATCH는 이미 같은 Run에 저장된 ID만 대상으로 한 역할의 전체 멤버십을 대체한다. 빠진 이전 ID는 role_id만 NULL로 해제하고 Item·원본·근거·source·owner 관계를 유지하며 새 행을 만들지 않는다. ID들은 같은 run_id에 속하고 제외·inaccessible 상태가 아니어야 한다. 역할별 파일은 최대 하나이며 고정 양식의 format/schema/required column/key/time/duplicate 규칙을 검증한다. expected_state_version과 현재 write authority·source access·content digest를 직렬화 경계에서 재확인해 all-or-none으로 반영한다. 실제 변화는 Run state_version을 한 번 증가시키며 no-op은 증가시키지 않는다. 생성 snapshot 후 role_id 변경 금지.
- 실패 원인 보존.
- `source_kind=company_library`이면 서버는 요청의 `company_document_version_id`로 회사 소유권과 접근 권한을 검증한다. 실행과 같은 회사의 버전 ID를 `input_items.document_version_id`에 저장한다. 원본 접근을 잃으면 새 수집과 계산을 중단한다.
- 생성 경계에서 drive/pc는 소유·종류·활성 상태의 `source_id`와 `external_id`, direct는 `client_filename`, recording은 같은 실행에 속한 `recording_id`를 필수 검증한다. 역할 연결은 고정 양식 버전의 `role_id`와 허용 형식·열로 검사한다. 명시 제외 경계는 신뢰된 수행자와 `excluded_at`을 함께 기록한다. DB CHECK는 출처 종류, 상태·제외 시각 및 valid 상태의 본문/전사 참조 일관성을 검증한다. 참조 FK는 부모 물리 삭제 시 `SET NULL`을 허용하므로 CHECK에서 필수로 만들지 않는다. `excluded_by`가 NULL이어도 제외 사실과 시각은 유지한다. `input_items`는 필수 `run_id` 참조가 남아 있는 동안 만료 삭제를 대기하며, 자체 최소 행으로 축소하지 않는다. 생성 snapshot 후 입력 변경 금지. upload_id는 예약 연결 후 기록하고 역참조는 명시적으로 해제한다.
- 같은 실행에서 정규화 전 원본 바이트의 SHA-256이 같으면 계산 입력은 한 번만 집계하지만 각 `input_items`·source·owner·권한·근거 출처는 유지한다. 이는 기존 독립 논리 파일 참조별 저장량 산정을 변경하지 않는다. 서로 다른 바이트의 입력은 별도 버전으로 남기고, 교차 파일 업무 레코드는 고정 업무 키·계산 규칙으로 중복 제거한다. 불명확하면 입력 준비를 보류한다.
- 보존: [R90](#r90).

<a id="table-recordings"></a>

### 녹음 — `recordings`

담당: `transcription`

```mermaid
erDiagram
    recordings {
        uuid id PK "녹음 식별자"
        uuid run_id FK "작성 실행 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid device_id FK "기기 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        text mode "방식 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text codec "음성 인코딩 방식 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text container "파일 컨테이너 형식 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text status "녹음의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        integer expected_chunk_count "예상 녹음 조각 개수 · NULL 허용"
        bigint duration_ms "지속 시간(밀리초) · 활성 기록 필수, 최소 관계 행 NULL 허용"
        jsonb missing_ranges "누락된 녹음 시간 또는 조각 범위 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid file_ref_id FK "논리적 파일 참조 식별자 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `run_id`, `owner_id`, `mode`, `codec`, `container`, `status`, `duration_ms`, `missing_ranges` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                        | ON DELETE | NULL                | 처리 조건                                                                                              |
| ------------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `owner_id` → [`users`](#table-users).`id`               | RESTRICT  | 최소 관계 행만 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제.         |
| `device_id` → [`devices`](#table-devices).`id`          | SET NULL  | 참조 해제 시 허용   | 기기 해제 후 새 수집 금지. 유효 서버 음성·전사 이력은 자체 권한/기간 적용.                             |
| `file_ref_id` → [`file_refs`](#table-file_refs).`id`    | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- 개인/회의, 120분 상한, 저장된 조각만 복구.
- 손실 형식 원본 유지.
- 보존: [R90](#r90).

<a id="table-audio_chunks"></a>

### 녹음 조각 — `audio_chunks`

담당: `transcription`

```mermaid
erDiagram
    audio_chunks {
        uuid id PK "녹음 조각 식별자"
        uuid recording_id FK "녹음 식별자"
        text chunk_key "동일 녹음 조각 중복 방지 키"
        integer seq "녹음 조각 순번"
        bigint offset_ms "녹음 시작 기준 조각 시작 위치(밀리초)"
        bigint duration_ms "지속 시간(밀리초)"
        uuid file_ref_id FK "논리적 파일 참조 식별자 · 참조 삭제 후 NULL 허용"
        text sha256 "파일 바이트의 SHA-256 해시"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                        | ON DELETE | NULL              | 처리 조건                                                                                              |
| ------------------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------------------------ |
| `recording_id` → [`recordings`](#table-recordings).`id` | RESTRICT  | 불허              | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `file_ref_id` → [`file_refs`](#table-file_refs).`id`    | SET NULL  | 참조 해제 시 허용 | 조각 바이트가 없으면 복구 성공으로 처리하지 않는다.                                                    |

- UQ(recording_id,seq), UQ(recording_id,chunk_key).
- 동일 번호·다른 해시는 충돌.
- 순서와 컨테이너 기준 재구성.
- 보존: [R90](#r90).

<a id="table-dictionaries"></a>

### 팀 단어집 — `dictionaries`

담당: `transcription`

```mermaid
erDiagram
    dictionaries {
        uuid id PK "팀 단어집 식별자"
        uuid org_id FK "팀 식별자"
        text scope "이 기록이 적용되는 권한·자료·팀 범위"
        uuid active_version_id FK "현재 적용 중인 버전 식별자 · NULL 허용"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                               | ON DELETE | NULL | 처리 조건                                                                                    |
| ------------------------------------------------------------------------------ | --------- | ---- | -------------------------------------------------------------------------------------------- |
| `org_id` → [`organizations`](#table-organizations).`id`                        | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리.         |
| `active_version_id` → [`dictionary_versions`](#table-dictionary_versions).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제. |

- 팀/업무 분야별 독립 단어집, 관리자 권한.

<a id="table-dictionary_versions"></a>

### 팀 단어집 버전 — `dictionary_versions`

담당: `transcription`

```mermaid
erDiagram
    dictionary_versions {
        uuid id PK "팀 단어집 버전 식별자"
        uuid dictionary_id FK "팀 단어집 식별자"
        integer version_no "내부 정식 버전 번호"
        jsonb entries "팀 단어집 용어 항목 목록"
        uuid created_by FK "생성한 사용자 식별자 · NULL 허용"
        boolean active "활성 여부"
        timestamptz created_at "단어집 버전 최초 등록 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                             | ON DELETE | NULL | 처리 조건                                                                                    |
| ------------------------------------------------------------ | --------- | ---- | -------------------------------------------------------------------------------------------- |
| `dictionary_id` → [`dictionaries`](#table-dictionaries).`id` | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리.         |
| `created_by` → [`users`](#table-users).`id`                  | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제. |

- 버전 등록 시각과 등록 주체를 관리한다. 용어 변경 시 새 버전을 생성하고 기존 업무에 고정된 버전은 변경하지 않는다.

- UQ(dictionary_id,version_no).
- 용어·표준 표기·발음/별칭 보존, 변경 시 새 버전.

<a id="table-transcripts"></a>

### 읽기 전용 전사 결과 — `transcripts`

담당: `transcription`

```mermaid
erDiagram
    transcripts {
        uuid id PK "읽기 전용 전사 결과 식별자"
        uuid recording_id FK "녹음 식별자"
        uuid dictionary_version_id FK "팀 단어집 버전 식별자 · NULL 허용"
        text status "읽기 전용 전사 결과의 처리 상태"
        text model_id "AI 모델 식별자"
        text raw_text "읽기 전용 전사 원문 · NULL 허용"
        text corrected_text "읽기 전용 자동 보정 전사 · NULL 허용"
        jsonb segments "발화 시간 구간 목록 · NULL 허용"
        jsonb codec_info "음성 인코딩·압축 방식과 복구 정보"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                                   | ON DELETE | NULL | 처리 조건                                                                                              |
| ---------------------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `recording_id` → [`recordings`](#table-recordings).`id`                            | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `dictionary_version_id` → [`dictionary_versions`](#table-dictionary_versions).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- 원문/보정/발화 시간 읽기 전용.
- 성공한 결과를 사용자가 변경할 수 없음.
- 화자 식별 필드 없음.

파일 한도는 서버에서 실제 바이트를 확인한다. 50 MB의 정확한 바이트 상한은 `50,000,000`으로 해석하는 설계안(2 GiB는 2×1024³). 승인 첨부 총합 20 MB 및 Gmail 실제 MIME/제공자 한도 중 엄격한 조건 적용. 용량 예약은 사용자 행 아래 원자적으로 확인하고 실제 바이트를 제한하면서 스트리밍한다. 중복 파일이더라도 타인 권한이 생성되지 않는다. 업로드 성공 전 staged 객체는 직접 접근할 수 없다.

물리 삭제와 새 참조 연결을 blob 잠금으로 직렬화한다. purge_pending blob에는 새 참조를 붙이지 않는다.

- 보존: [R90](#r90).

<a id="table-pending_object_deletions"></a>

### 커밋 후 물리 삭제 대상 — `pending_object_deletions`

담당: `platform/storage`

```mermaid
erDiagram
    pending_object_deletions {
        text object_key PK "내부 객체 식별자"
        timestamptz created_at "삭제 예약 시각"
    }
```

소유자·파일명·본문을 포함하지 않는 내부 삭제 예약이다. staged 객체가 논리 삭제되거나 참조 확정된 트랜잭션에서 함께 예약하고 커밋 후 멱등 삭제한다. 실패 시 행을 유지하고 재처리한다. 외부 사용자 파일에는 적용하지 않는다.

## 5. 보고서·정식 버전·편집·결재

```mermaid
erDiagram
    WORKFLOWS ||--o| REPORTS : "소유"
    REVIEW_REQUESTS ||--o{ REVIEW_REQUEST_OUTPUTS : "출력 고정"
    REPORT_OUTPUTS ||--o{ REVIEW_REQUEST_OUTPUTS : "검토 PDF"
    USERS ||--o{ REPORT_REVISIONS : "버전 소유"
    WORKFLOWS ||--o{ REPORT_REVISIONS : "업무 관계"
    REPORTS ||--o{ REPORT_REVISIONS : "버전 보유"
    REPORT_REVISIONS ||--o{ REPORT_CHECKS : "검수"
    REPORTS ||--o{ EDIT_SESSIONS : "편집"
    WORKFLOWS ||--o| REVIEW_ASSIGNMENTS : "검토자 배정"
    REPORT_REVISIONS ||--o{ REVIEW_REQUESTS : "검토 요청"
    REVIEW_REQUESTS ||--o{ REPORT_WARNING_ACKNOWLEDGEMENTS : "WARN 확인"
    REPORT_REVISIONS ||--o{ REPORT_WARNING_ACKNOWLEDGEMENTS : "대상 Revision"
    USERS ||--o{ REPORT_WARNING_ACKNOWLEDGEMENTS : "배정 검토자"
    REVIEW_REQUESTS ||--o| APPROVALS : "승인"
    REPORT_REVISIONS ||--o{ REPORT_OUTPUTS : "출력"
    APPROVALS ||--o{ APPROVAL_FILES : "승인 시 고정"
    FILE_REFS ||--o{ APPROVAL_FILES : "참조"
```

**테이블별 컬럼 및 제약**

<a id="table-reports"></a>

### 보고서 — `reports`

담당: `report`

```mermaid
erDiagram
    reports {
        uuid id PK "보고서 식별자"
        uuid workflow_id FK "업무 식별자 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        uuid latest_revision_id FK "최신 유효 정식 버전 식별자 · NULL 허용"
        integer known_max_version "확인된 최대 정식 버전 번호 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        bigint state_version "사용자에게 보이는 확정 상태 변경 번호 · 활성 시 필수, 만료 최소 관계 행 NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 기존 필수 필드 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                          | ON DELETE | NULL | 처리 조건                                                                                              |
| ------------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `workflow_id` → [`workflows`](#table-workflows).`id`                      | RESTRICT  | 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `owner_id` → [`users`](#table-users).`id`                                 | RESTRICT  | 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제.         |
| `latest_revision_id` → [`report_revisions`](#table-report_revisions).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- UQ(workflow_id). latest는 해당 보고서의 유효 정식본 또는 null.
- 만료 시 이전 버전 자동 지정 금지.
- 보존: [R90](#r90).

<a id="table-report_revisions"></a>

### 보고서 정식 버전 — `report_revisions`

담당: `report`

```mermaid
erDiagram
    report_revisions {
        uuid id PK "보고서 정식 버전 식별자"
        uuid owner_id FK "보고서 정식 버전의 개인 소유자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid workflow_id FK "독립 보존되는 버전의 업무 관계 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid report_id FK "보고서 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid run_id FK "작성 실행 식별자 · NULL 허용"
        integer version_no "내부 정식 버전 번호 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid parent_revision_id FK "이전(부모) 정식 버전 식별자 · NULL 허용"
        uuid restored_from_id FK "복원에 사용한 과거 버전 식별자 · NULL 허용"
        text title "실제 제목 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        jsonb body "보고서 본문 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid template_id FK "보고서 양식 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        jsonb source_refs "원본 문서·전사 등 근거 참조 목록 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        jsonb delivery_config "수신·참조·첨부·출력·저장 구성 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        jsonb model_meta "사용한 모델·프롬프트·실행 설정 정보 · NULL 허용"
        uuid created_by FK "생성한 사용자 식별자 · NULL 허용"
        timestamptz created_at "생성 시각"
        timestamptz expires_at "해당 기록의 만료 시각"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `owner_id`, `workflow_id`, `report_id`, `version_no`, `title`, `body`, `source_refs`, `delivery_config` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                          | ON DELETE | NULL                | 처리 조건                                                                                      |
| ------------------------------------------------------------------------- | --------- | ------------------- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`                                 | RESTRICT  | 최소 관계 행만 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `workflow_id` → [`workflows`](#table-workflows).`id`                      | RESTRICT  | 최소 관계 행만 허용 | 업무 최소 관계 ID와 유효 Revision 자체 owner_id로 접근 판정.                                   |
| `report_id` → [`reports`](#table-reports).`id`                            | RESTRICT  | 최소 관계 행만 허용 | 보고서 최소 관계 ID만 연결. 이전 버전 자동 최신화 금지.                                        |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id`                   | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `parent_revision_id` → [`report_revisions`](#table-report_revisions).`id` | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `restored_from_id` → [`report_revisions`](#table-report_revisions).`id`   | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `template_id` → [`report_templates`](#table-report_templates).`id`        | SET NULL  | 참조 해제 시 허용   | 정식 본문은 유지. 유효 양식 없이 신규 검토/승인·재검수 금지.                                   |
| `created_by` → [`users`](#table-users).`id`                               | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |

- body는 안정 항목 ID/순서/제목/본문/근거.
- 실제 제목 포함. source_refs는 원본 버전/추출 버전/문단·페이지 또는 전사·발화 시간. delivery_config는 작성자가 고른 수신/참조 범위·첨부 참조·출력 형식.
- 현재 독립 검토자는 review_assignments에 별도 저장.
- 확정 후 본문/구성 변경 금지.
- UUID 기준; 외부 재등록 번호 충돌 허용 가능하므로 전역 번호 unique 금지.
- body JSON은 미확정 후보와 실제 ID를 구분한다. 필수 확정 값이 없으면 승인 금지. SourceRef.locator는 원문 내부 페이지/문단/표 셀/발화 시간이다. 각 정식 버전은 고정한 양식 버전의 스키마로 검증한 본문을 저장한다.
- 보존: [R90](#r90).

<a id="table-report_checks"></a>

### AI 보고서 검수 기록 — `report_checks`

담당: `report`

```mermaid
erDiagram
    report_checks {
        uuid id PK "AI 보고서 검수 기록 식별자"
        uuid revision_id FK "정식 보고서 버전 식별자"
        uuid edit_session_id FK "편집 세션 식별자 · NULL 허용"
        bigint draft_version "미확정 편집 내용의 변경 번호 · NULL 허용"
        text kind "대상 또는 작업 종류"
        text status "AI 보고서 검수 기록의 처리 상태"
        jsonb findings "검수 후보와 근거 · NULL 허용"
        jsonb model_meta "사용한 모델·프롬프트·실행 설정 정보"
        uuid job_id FK "서버 작업 식별자"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                   | ON DELETE | NULL | 처리 조건                                                                                              |
| ------------------------------------------------------------------ | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id` | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `edit_session_id` → [`edit_sessions`](#table-edit_sessions).`id`   | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |
| `job_id` → [`jobs`](#table-jobs).`id`                              | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |

- kind initial/recheck.
- 결과는 수정 후보·근거만.
- 정식 버전 또는 특정 미확정 내용의 대상 식별.
- 성공한 생성의 재실행 없음.
- 보존: [R90](#r90).

<a id="table-edit_sessions"></a>

### 보고서 편집 세션 — `edit_sessions`

담당: `report`

```mermaid
erDiagram
    edit_sessions {
        uuid id PK "보고서 편집 세션 식별자"
        uuid report_id FK "보고서 식별자"
        uuid run_id FK "작성 실행 식별자 · NULL 허용"
        uuid base_revision_id FK "편집의 기준 정식 버전 식별자"
        uuid observed_review_id FK "작성자가 마지막으로 확인한 검토 요청 식별자 · NULL 허용"
        uuid user_id FK "사용자 식별자"
        text status "보고서 편집 세션의 처리 상태"
        jsonb draft_body "미확정 편집 내용 · NULL 허용"
        bigint draft_version "미확정 편집 내용의 변경 번호"
        boolean dirty "서버가 확인한 미확정 변경 존재 여부"
        timestamptz last_heartbeat_at "마지막 편집 중 신호 수신 시각 · NULL 허용"
        timestamptz first_saved_at "임시 편집 내용 최초 저장 시각 · NULL 허용"
        timestamptz last_saved_at "마지막 저장 시각 · NULL 허용"
        timestamptz expires_at "해당 기록의 만료 시각"
        uuid approval_conflict_id FK "편집보다 먼저 확정된 승인 식별자 · NULL 허용"
        timestamptz created_at "편집 세션 시작 시각 UTC"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                        | ON DELETE | NULL | 처리 조건                                                                                    |
| ----------------------------------------------------------------------- | --------- | ---- | -------------------------------------------------------------------------------------------- |
| `report_id` → [`reports`](#table-reports).`id`                          | RESTRICT  | 불허 | 보고서 관계 제거 시 해당 편집 종료 및 임시 내용 정리.                                        |
| `run_id` → [`workflow_runs`](#table-workflow_runs).`id`                 | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제. |
| `base_revision_id` → [`report_revisions`](#table-report_revisions).`id` | RESTRICT  | 불허 | 기준 버전 삭제/만료 시 편집 종료, 임시 내용 접근 차단·정리. 새 명시 복원만 허용.             |
| `observed_review_id` → [`review_requests`](#table-review_requests).`id` | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제. |
| `user_id` → [`users`](#table-users).`id`                                | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리.         |
| `approval_conflict_id` → [`approvals`](#table-approvals).`id`           | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제. |

- 세션 시작(`created_at`), 최초·최종 임시 저장(`first_saved_at`, `last_saved_at`), 마지막 편집 신호(`last_heartbeat_at`)를 구분한다. 세션 시작 시각으로 임시 저장본의 보존 기한을 다시 계산하거나 연장하지 않는다.

- 보고서당 열려 있는 editing/awaiting_choice/waiting_slot 1개 partial unique. base/draft_version 조건부 검사.
- 5초 autosave, 신호 10초/30초 별도.
- 승인 선행 시 승인 ID와 선택 상태 저장.

<a id="table-report_outputs"></a>

### 보고서 출력 파일 — `report_outputs`

담당: `report`

```mermaid
erDiagram
    report_outputs {
        uuid id PK "보고서 출력 파일 식별자"
        uuid revision_id FK "정식 보고서 버전 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text audience_key "동일 공개 범위·수신자 가시성 그룹 식별 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid file_ref_id FK "논리적 파일 참조 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        text config_digest "대상별 출력 구성의 서버 계산 SHA-256 해시 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text output_format "보고서 출력 형식(현재 PDF) · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text author_name "PDF에 표시할 인증된 작성자 이름 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `revision_id`, `audience_key`, `config_digest`, `output_format`, `author_name` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                   | ON DELETE | NULL                | 처리 조건                                                                                              |
| ------------------------------------------------------------------ | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `file_ref_id` → [`file_refs`](#table-file_refs).`id`               | SET NULL  | 참조 해제 시 허용   | 실제 파일이 없으면 미리보기·다운로드·승인·발송 후보에서 제외. 고정 PDF를 재생성해 교체하지 않는다.     |

- UQ(revision_id,audience_key,config_digest,output_format).
- PDF 및 작성자 이름 고정.
- 각 대상별 구성과 해시 검사.
- audience_key는 서버가 공개 범위와 수신자 가시성으로 계산한다. 파일명은 선택 표시 방식 적용 후 실제 생성 시 고정한다. 기존 승인 출력의 바이트·해시 및 고정 전달 파일명은 표시 설정 변경으로 교체하지 않는다.
- 보존: [R90](#r90).

<a id="table-review_assignments"></a>

### 독립 검토자 배정 — `review_assignments`

담당: `review`

```mermaid
erDiagram
    review_assignments {
        uuid workflow_id PK, FK "업무 식별자"
        uuid reviewer_id FK "업무별 독립 보고서 검토자 식별자 · 참조 삭제 후 NULL 허용"
        uuid assigned_by FK "배정한 사용자 식별자 · 참조 삭제 후 NULL 허용"
        timestamptz assigned_at "배정 시각"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                     | ON DELETE | NULL              | 처리 조건                                                                            |
| ---------------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------ |
| `workflow_id` → [`workflows`](#table-workflows).`id` | RESTRICT  | 불허              | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리. |
| `reviewer_id` → [`users`](#table-users).`id`         | SET NULL  | 참조 해제 시 허용 | 결재자 권한 회수 후 유효 배정 없음으로 처리; 활성 배정만 허용.                       |
| `assigned_by` → [`users`](#table-users).`id`         | SET NULL  | 참조 해제 시 허용 | 배정 이력의 식별자 제거, 새 배정은 권한 있는 작성자가 수행.                          |

- 업무별 현재 독립 검토자.
- 작성자와 다른 사용자.
- 배정 자체로 Revision 변경/검토 요청 생성 없음.
- 진행 중인 검토의 재배정은 이전 요청 superseded 및 새 배정 요청 연결.
- 보존: [R90](#r90).

<a id="table-review_requests"></a>

### 보고서 검토 요청 — `review_requests`

담당: `review`

```mermaid
erDiagram
    review_requests {
        uuid id PK "보고서 검토 요청 식별자"
        uuid sender_user_id FK "발송 담당자 · NULL 허용"
        uuid revision_id FK "정식 보고서 버전 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid workflow_id FK "업무 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid reviewer_id FK "업무별 독립 보고서 검토자 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        text status "보고서 검토 요청의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz assigned_at "배정 시각 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz requested_at "요청 시각 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz decided_at "판정·결정 시각 · NULL 허용"
        jsonb decision_reason "판정·결정 사유 · NULL 허용"
        uuid superseded_by_id FK "기존 검토를 대체한 새 검토 요청 식별자 · NULL 허용"
        text config_digest "검토 시 출력 ID·설정·공개 범위·첨부를 고정한 SHA-256 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `revision_id`, `workflow_id`, `status`, `assigned_at`, `requested_at`, `config_digest` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                      | ON DELETE | NULL                | 처리 조건                                                                                              |
| --------------------------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id`    | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `workflow_id` → [`workflows`](#table-workflows).`id`                  | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `reviewer_id` → [`users`](#table-users).`id`                          | SET NULL  | 참조 해제 시 허용   | 배정 검토자 탈퇴 시 미결 요청을 종료/대체. 권한 있는 신규 배정 전 승인 금지.                           |
| `sender_user_id` → [`users`](#table-users).`id` | SET NULL | 허용 | 사용자 삭제 시 발송 담당자 참조를 해제한다. |
| `superseded_by_id` → [`review_requests`](#table-review_requests).`id` | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- 업무당 pending 하나 partial unique.
- 작성자!=reviewer.
- 재배정은 이전 권한 종료.
- 반려 항목/사유 필수.
- 이전 요청을 승인할 수 없음.
- 서버 계산 해시와 현재 검토 요청의 출력 ID·PDF 바이트를 승인 시 비교한다. 반려 reason 및 section_ids는 decision_reason JSON에 필수이며 실제 해당 Revision 항목과 일치해야 한다. 결정자=배정 독립 검토자, 결정 시각 보존.
- 보존: [R90](#r90).

<a id="table-report_warning_acknowledgements"></a>

### 민감 경고 확인 기록 — `report_warning_acknowledgements`

담당: `review`

```mermaid
erDiagram
    report_warning_acknowledgements {
        uuid id PK "민감 경고 확인 기록 식별자"
        uuid review_request_id FK "확인 당시 검토 요청"
        uuid revision_id FK "확인 대상 정식 Revision"
        uuid reviewer_id FK "확인 당시 배정 독립 검토자 · 참조 삭제 후 NULL 허용"
        text warning_set_digest "WARN 종류·건수·규칙 버전의 SHA-256"
        jsonb warning_summary "허용된 경고 종류·건수만 저장; 원문·발췌·문맥 없음"
        text rule_version "확인에 사용한 안전 검사 규칙 버전"
        timestamptz acknowledged_at "명시 확인 시각"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블 | ON DELETE | NULL | 처리 조건 |
|---|---|---|---|
| `review_request_id` → [`review_requests`](#table-review_requests).`id` | RESTRICT | 최소 관계 행만 허용 | 상위 검토 만료 전 활성 기록 유지. 상위 만료 시 비내용 최소 관계 행만 남긴다. |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id` | RESTRICT | 최소 관계 행만 허용 | 참조 Revision과 같은 검토 요청인지 확정 시 검사한다. 상위 만료 시 비내용 최소 관계 행만 남긴다. |
| `reviewer_id` → [`users`](#table-users).`id` | SET NULL | 참조 해제 시 허용 | 계정 삭제 뒤 이력은 유지하되 유효 확인으로 사용할 수 없다. |

- 활성 확인은 현재 배정된 reviewer, 현재 열람 권한, 현재 Revision, 최신 경고 Digest와 규칙 버전이 모두 일치할 때만 유효하다. 재배정·권한 회수·Revision 또는 WARN 집합 변경은 과거 기록을 지우지 않고 효력만 무효화한다.
- UQ(`review_request_id`, `revision_id`, `reviewer_id`, `warning_set_digest`). 같은 요청의 재전송은 기존 중복 요청 키 정책을 적용한다.
- 동일 사용자·동작·`Idempotency-Key`와 같은 본문은 기존 확인 응답을 재사용하고, 같은 키에 다른 본문은 409 `IDEMPOTENCY_CONFLICT`다. 중복 확인은 새 감사 행을 만들지 않는다.
- `warning_summary`에는 서버 허용 목록의 종류와 건수만 보존한다. 보호 값, 원문, 발췌, 메시지, source reference와 민감 문맥을 저장하지 않는다.
- 사용자 확인은 승인과 독립된 감사 기록이다. 새 발송·저장 Job을 만들지 않고 외부 효과를 시작하거나 재시도하지 않는다.
- 보고서 검토의 기존 [R90](#r90) 보존·파기와 최소 관계 행 정책을 그대로 적용한다. 새 보존 기간을 추가하지 않는다.

<a id="table-review_request_outputs"></a>

### 검토 요청의 고정 출력 — `review_request_outputs`

담당: `review`

```mermaid
erDiagram
    review_request_outputs {
        uuid id PK "고정 출력 관계 식별자"
        uuid review_request_id FK "검토 요청"
        uuid output_id FK "실제 검토 PDF 출력"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                       | ON DELETE | NULL | 처리 조건                                                                                              |
| ---------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `review_request_id` → [`review_requests`](#table-review_requests).`id` | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `output_id` → [`report_outputs`](#table-report_outputs).`id`           | RESTRICT  | 불허 | 출력 ID는 보존하되 바이트/구성이 유효하지 않으면 승인 차단.                                            |

- UQ(review_request_id,output_id). 검토 요청 확정 시 함께 등록, 관계 변경 금지. 출력은 고정된 버전·파일 참조·바이트 해시를 가진다. 검토자 확인본=승인본=발송본. 새로운 출력/범위는 새 검토 요청을 사용한다.
- 보존: [R90](#r90).

<a id="table-approvals"></a>

### 승인 확정 기록 — `approvals`

담당: `review`

```mermaid
erDiagram
    approvals {
        uuid id PK "승인 확정 기록 식별자"
        uuid review_request_id FK "검토 요청 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid revision_id FK "정식 보고서 버전 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid reviewer_id FK "업무별 독립 보고서 검토자 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        timestamptz approved_at "승인 확정 시각 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        jsonb snapshot "승인 시 고정한 내용과 구성 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text snapshot_sha256 "승인 스냅샷의 SHA-256 해시 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz expires_at "해당 기록의 만료 시각"
        text access_state "접근 허용·차단 상태"
        timestamptz created_at "최초 저장 UTC 시각"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `review_request_id`, `revision_id`, `approved_at`, `snapshot`, `snapshot_sha256` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                       | ON DELETE | NULL                | 처리 조건                                                                                              |
| ---------------------------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `review_request_id` → [`review_requests`](#table-review_requests).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id`     | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `reviewer_id` → [`users`](#table-users).`id`                           | SET NULL  | 참조 해제 시 허용   | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- UQ(review_request_id), UQ(revision_id) 정상 승인 1건.
- 승인 내용/근거/후속 업무/증빙/수신자/파일/형식/승인자·시각 고정.
- 불변.
- 유효성/접근 차단은 별도 상태이며 이전 승인 이력을 다시 쓰지 않음.
- 보존: [R90](#r90).

<a id="table-approval_files"></a>

### 승인 시 고정한 파일 참조 — `approval_files`

담당: `review`

```mermaid
erDiagram
    approval_files {
        uuid id PK "승인 시 고정한 파일 참조 식별자"
        uuid approval_id FK "승인 식별자"
        uuid file_ref_id FK "논리적 파일 참조 식별자 · 참조 삭제 후 NULL 허용"
        uuid source_version_id FK "원본 자료 버전 식별자 · NULL 허용"
        uuid output_id FK "출력 식별자 · NULL 허용"
        text audience_key "동일 공개 범위·수신자 가시성 그룹 식별 키"
        text role "해당 대상에 배정된 역할"
        text frozen_sha256 "승인 시 고정한 파일 SHA-256 해시"
        bigint frozen_size "승인 시 고정한 파일 크기(바이트)"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                           | ON DELETE | NULL              | 처리 조건                                                                                              |
| -------------------------------------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------------------------ |
| `approval_id` → [`approvals`](#table-approvals).`id`                       | RESTRICT  | 불허              | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `file_ref_id` → [`file_refs`](#table-file_refs).`id`                       | SET NULL  | 참조 해제 시 허용 | 첨부/출력 바이트 접근 차단 및 새로운 발송 중지. 고정 해시/허용 이력만 유지.                            |
| `source_version_id` → [`document_versions`](#table-document_versions).`id` | SET NULL  | 허용              | 원본 연결 해제. 승인 보고서 열람과 첨부 접근은 각각 검사, 고정 해시 불변.                              |
| `output_id` → [`report_outputs`](#table-report_outputs).`id`               | SET NULL  | 허용              | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- UQ(approval_id,audience_key,file_ref_id,role).
- 승인용 첨부와 승인 PDF 구분.
- 별도 논리 참조는 같은 blob을 사용할 수 있다.
- 원본/첨부의 삭제·권한 회수·상위 정책을 발송 전 검증.

승인·정식 저장·편집 시작의 공통 잠금은 사용자/슬롯 → 보고서 → 현재 편집/검토 요청 → 관련 참조/Job 순으로 일관되게 사용한다. 권한과 자료의 실제 접근 상태도 검증한다. 승인 트랜잭션은 `approvals`, 승인 파일 참조, 검토 상태, 후속 Job, run 상태, 슬롯, 상태 변경 번호를 함께 저장한다.

승인 자체로 Revision INSERT 금지. PDF 생성·외부 API 호출은 잠금 밖에서 하고 승인 시 고정된 바이트·구성의 일치 여부를 확인한다. 표시 방식은 user_settings에 저장하며 보고서 제목은 report_revisions에 저장한다. 출력 파일명 조합은 P-02와 별도로 계약 확정 후 적용한다.

- 보존: [R90](#r90).

## 6. 전달·외부 저장·수신 확인

```mermaid
erDiagram
    APPROVALS ||--o{ DELIVERY_MESSAGES : "발송"
    DELIVERY_MESSAGES ||--|{ DELIVERY_RECIPIENTS : "수신 대상"
    APPROVALS ||--o{ STORAGE_TASKS : "외부 저장"
    STORAGE_TASKS ||--o{ STORAGE_ITEMS : "포함"
    FILE_REFS ||--o{ STORAGE_ITEMS : "파일 쓰기"
    DELIVERY_RECIPIENTS ||--o| RECEIPTS : "수신 확인"
```

**테이블별 컬럼 및 제약**

<a id="table-delivery_messages"></a>

### 대상별 발송 메시지 — `delivery_messages`

담당: `delivery`

```mermaid
erDiagram
    delivery_messages {
        uuid id PK "대상별 발송 메시지 식별자"
        uuid sender_user_id FK "발송 담당자 · NULL 허용"
        uuid approval_id FK "승인 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text audience_key "동일 공개 범위·수신자 가시성 그룹 식별 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text message_key "동일 승인본 메시지의 중복 방지 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid sender_integration_id FK "발신자 외부 연동 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        text status "대상별 발송 메시지의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text mime_digest "발송할 이메일의 구성·바이트 해시 · NULL 허용"
        text provider_message_id "외부 제공자가 발급한 메시지 식별자 · NULL 허용"
        timestamptz accepted_at "접수 시각 · NULL 허용"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `approval_id`, `audience_key`, `message_key`, `status` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                     | ON DELETE | NULL                | 처리 조건                                                                                              |
| -------------------------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `approval_id` → [`approvals`](#table-approvals).`id`                 | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `sender_integration_id` → [`integrations`](#table-integrations).`id` | SET NULL  | 참조 해제 시 허용   | 발신 계정 철회·삭제 시 새 발송 금지. 접수한 메일을 회수하지 않는다.                                    |
| `sender_user_id` → [`users`](#table-users).`id` | SET NULL | 허용 | 사용자 삭제 시 발송 담당자 참조를 해제한다. |

- UQ(approval_id,message_key).
- MIME 공유는 공개 범위 및 수신자 가시성이 동일한 경우만.
- 접수 기록은 메시지 단위.
- 최신 Revision 검사 없음.
- 보존: [R90](#r90).

<a id="table-delivery_recipients"></a>

### 메시지별 수신·참조 대상 — `delivery_recipients`

담당: `delivery`

```mermaid
erDiagram
    delivery_recipients {
        uuid id PK "메시지별 수신·참조 대상 식별자"
        uuid message_id FK "메시지 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text email "이메일 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text address_kind "메일 수신 구분(To/CC) · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text audience_key "동일 공개 범위·수신자 가시성 그룹 식별 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid user_id_at_delivery FK "전달 당시 가입한 수신자의 사용자 식별자 · NULL 허용"
        timestamptz membership_fixed_at "발송 시도 당시 가입 여부 확정 시각 · NULL 허용"
        text access_state "접근 허용·차단 상태"
        timestamptz expires_at "해당 기록의 만료 시각"
        jsonb delivery_roles "승인 시 고정한 수신·참조·결재자·후속 담당·일반 필수 수신 역할 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `message_id`, `email`, `address_kind`, `audience_key`, `delivery_roles` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                    | ON DELETE | NULL                | 처리 조건                                                                                                               |
| ------------------------------------------------------------------- | --------- | ------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `message_id` → [`delivery_messages`](#table-delivery_messages).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제.                  |
| `user_id_at_delivery` → [`users`](#table-users).`id`                | SET NULL  | 허용                | 가입 수신자의 탈퇴 시 서비스 권한/확인 요청 종료. 남은 이메일 등 탈퇴자 식별 정보 삭제 범위 적용. 재가입으로 복구 금지. |

- UQ(message_id,email) 정규화 기준.
- To/CC 구분.
- 접수된 시도의 전달 대상 가입 자격을 해당 시도 직전 기록에서 확정하고 접수 시 권한 활성화.
- 확정 실패 뒤 재시도하면 자격을 다시 확인한다.
- 미가입은 null이며 추후 가입으로 채우지 않음.
- 실패/불명확은 접수 확인 전 열람/수신 확인을 부여하지 않음.
- To/CC와 업무 역할은 별개. 서버가 승인 구성·배정을 근거로 역할을 고정한다. 해당 메시지 접수와 당시 가입 자격·수신 확인은 별개. 참조 대상 숨긴 정보는 서버에서 필터링한다.
- 보존: [R90](#r90).

<a id="table-receipts"></a>

### 열람 및 명시 수신 확인 — `receipts`

담당: `delivery`

```mermaid
erDiagram
    receipts {
        uuid id PK "열람 및 명시 수신 확인 식별자"
        uuid recipient_id FK "수신 대상 식별자"
        timestamptz viewed_at "서비스 내 실제 열람 기록 시각 · NULL 허용"
        timestamptz confirmed_at "명시 확인 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                          | ON DELETE | NULL | 처리 조건                                                                    |
| ------------------------------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------- |
| `recipient_id` → [`delivery_recipients`](#table-delivery_recipients).`id` | RESTRICT  | 불허 | 수신 대상 만료 시 새 열람/확인 불가. 유효 이력은 직접 권한이 있을 때만 조회. |

- UQ(recipient_id); 당시 가입자이자 현재 권한 유효한 본인만.
- 열람과 명시 확인 별도.
- 보존: [R90](#r90).

<a id="table-storage_tasks"></a>

### 외부 저장 목적지별 작업 — `storage_tasks`

담당: `delivery`

```mermaid
erDiagram
    storage_tasks {
        uuid id PK "외부 저장 목적지별 작업 식별자"
        uuid approval_id FK "승인 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid source_id FK "자료 출처 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        text status "외부 저장 목적지별 작업의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text destination_key "동일 외부 저장 목적지의 중복 방지 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `approval_id`, `status`, `destination_key` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                     | ON DELETE | NULL                | 처리 조건                                                                                              |
| ---------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `approval_id` → [`approvals`](#table-approvals).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `source_id` → [`sources`](#table-sources).`id`       | SET NULL  | 참조 해제 시 허용   | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- UQ(approval_id,destination_key).
- 별도 쓰기 승인 폴더.
- 발송과 독립.
- 보존: [R90](#r90).

<a id="table-storage_items"></a>

### 외부 저장 파일별 처리 — `storage_items`

담당: `delivery`

```mermaid
erDiagram
    storage_items {
        uuid id PK "외부 저장 파일별 처리 식별자"
        uuid storage_task_id FK "외부 저장 작업 식별자"
        uuid file_ref_id FK "논리적 파일 참조 식별자 · 참조 삭제 후 NULL 허용"
        text role "해당 대상에 배정된 역할"
        text status "외부 저장 파일별 처리의 처리 상태"
        text external_ref "외부 저장 파일 참조(Drive는 호출 전 확보한 대상 ID 포함) · NULL 허용"
        text verified_sha256 "외부 파일에서 확인한 SHA-256 해시 · NULL 허용"
        timestamptz written_at "외부 파일 저장 확인 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                 | ON DELETE | NULL              | 처리 조건                                                                                              |
| ---------------------------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------------------------ |
| `storage_task_id` → [`storage_tasks`](#table-storage_tasks).`id` | RESTRICT  | 불허              | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `file_ref_id` → [`file_refs`](#table-file_refs).`id`             | SET NULL  | 참조 해제 시 허용 | 해당 파일의 미실행 저장을 차단. 허용된 외부 접수/저장 이력만 유지.                                     |

- UQ(storage_task_id,role,file_ref_id).
- PDF, JSON, manifest를 각각 확인.
- 성공 파일의 중복 저장 방지.

Gmail 계정당 앱 발송 최근 24시간 100통은 발신 연동 계정 행 잠금으로 검사하고 시작 예정/결과 불명확한 발송 시도를 보수적으로 포함한다. 동일 계정 다른 연결의 경우 제공자 계정 식별자로 한도를 공유한다. 실제 MIME 크기, 첨부 합계 및 제공자 제한 중 엄격한 값을 적용한다. 메시지별 기록을 합산해 전체/부분/실패/불명확을 표시하되 도착을 추정하지 않는다. P-03에 따라 결재 라인 또는 후속 담당자 메시지 하나 이상 접수 시 증빙을 활성화한다.

둘 다 이메일 대상에 없으면 승인 시 고정한 일반 필수 수신 대상 접수를 기준으로 한다. 참조자만 접수되거나 불명확한 경우는 대기한다.

- 보존: [R90](#r90).

## 7. 증빙·요청·알림·확인 이력

```mermaid
erDiagram
    APPROVALS ||--o{ EVIDENCE_TASKS : "증빙 조건"
    EVIDENCE_TASKS ||--o{ EVIDENCE_SUBMISSIONS : "제출 접수"
    EVIDENCE_TASKS ||--o{ EVIDENCE_DECISIONS : "판정"
    EVIDENCE_SUBMISSIONS o|--o{ EVIDENCE_DECISIONS : "제출 근거"
    USERS ||--o{ WORKFLOW_NOTIFICATION_PREFERENCES : "본인 설정"
    WORKFLOWS ||--o{ WORKFLOW_NOTIFICATION_PREFERENCES : "업무"
    REQUESTS ||--o{ NOTIFICATION_DELIVERIES : "알림"
    REQUESTS ||--o{ CONFIRMATION_RECORDS : "기록"
    CHANNEL_DESTINATIONS o|--o{ NOTIFICATION_DELIVERIES : "채널 지정"
```

**테이블별 컬럼 및 제약**

<a id="table-evidence_tasks"></a>

### 후속 업무 증빙 조건 — `evidence_tasks`

담당: `evidence`

```mermaid
erDiagram
    evidence_tasks {
        uuid id PK "후속 업무 증빙 조건 식별자"
        uuid approval_id FK "승인 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text action_key "승인 보고서에 고정한 후속 조치 식별 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid assignee_id FK "후속 업무 담당자 식별자 · 정상 등록 시 필수, 참조 삭제 또는 최소 관계 행 NULL 허용"
        uuid judge_id FK "독립 증빙 판정자 식별자 · NULL 허용"
        jsonb conditions "조건 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz deadline_at "마감 시각 · NULL 허용"
        text status "후속 업무 증빙 조건의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid revision_id FK "고정 승인 정식 버전 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid activated_by_message_id FK "활성화 근거 접수 메시지 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz activated_at "핵심 대상 접수 기준 활성화 시각 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `approval_id`, `action_key`, `conditions`, `status`, `revision_id`, `activated_by_message_id`, `activated_at` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                                                 | ON DELETE | NULL                | 처리 조건                                                                                              |
| -------------------------------------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `approval_id` → [`approvals`](#table-approvals).`id`                             | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `assignee_id` → [`users`](#table-users).`id`                                     | SET NULL  | 참조 해제 시 허용   | 탈퇴·권한 회수 시 해당 미완료 증빙/요청 종료. 자동 이관하지 않는다.                                    |
| `judge_id` → [`users`](#table-users).`id`                                        | SET NULL  | 허용                | 배정 판정자 제거 시 독립 판정 불가, 기존 정책에 맞는 유효 재배정 전 신규 판정 금지.                    |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id`               | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `activated_by_message_id` → [`delivery_messages`](#table-delivery_messages).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |

- UQ(approval_id,action_key,assignee_id).
- 승인 스냅샷의 후속 조건 사용. judge != submitter(판정 시 재검사).
- 조건은 API EvidenceCondition, 허용 규칙 ID 또는 독립 판정으로 저장.
- 보고서 결재자와 독립 증빙 검토 권한 별도.
- 가입 담당자와 독립 판정자만 배정. 핵심 대상 또는 승인 시 지정한 대체 필수 대상의 접수 근거로 UQ 키를 사용해 활성화. 조건은 정해진 규칙 ID·버전·타입 있는 필수 입력 정의와 검증된 매개변수만 허용.
- 보존: [R90](#r90).

<a id="table-evidence_submissions"></a>

### 증빙 제출 기록 — `evidence_submissions`

담당: `evidence`

```mermaid
erDiagram
    evidence_submissions {
        uuid id PK "증빙 제출 기록 식별자"
        uuid task_id FK "작업 식별자"
        uuid submitted_by FK "제출 수행자 식별자 · 참조 삭제 후 NULL 허용"
        text description "설명 · NULL 허용"
        jsonb links "링크 목록 · NULL 허용"
        timestamptz submitted_at "제출 시각"
        jsonb values "정의된 필수 입력값과 실제 제출값"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                           | ON DELETE | NULL              | 처리 조건                                                                                              |
| ---------------------------------------------------------- | --------- | ----------------- | ------------------------------------------------------------------------------------------------------ |
| `task_id` → [`evidence_tasks`](#table-evidence_tasks).`id` | RESTRICT  | 불허              | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `submitted_by` → [`users`](#table-users).`id`              | SET NULL  | 참조 해제 시 허용 | 제출자 제거는 신규 규칙 판정 근거가 될 수 없다. 삭제 범위의 설명·링크·값도 제거.                       |

- 업무/승인 버전·배정 조건 일치.
- 제출만으로 완료 아님.
- 외부 링크(최대 10개, 각 2048자), 설명(최대 4000자), 값(최대 30개, 문자열 최대 4000자)만 보관. 증빙 파일 영구/임시 업로드·다운로드·서버 사본 저장 금지. 링크 자동 접근 불필요.
- 보존: [R90](#r90).

<a id="table-evidence_decisions"></a>

### 증빙 판정 기록 — `evidence_decisions`

담당: `evidence`

```mermaid
erDiagram
    evidence_decisions {
        uuid id PK "증빙 판정 기록 식별자"
        uuid submission_id FK "증빙 제출 식별자 · NULL 허용"
        text mode "규칙 또는 독립 검토자 판정 방식"
        text outcome "처리 결과"
        text rule_version "사용한 검증 규칙의 버전 · NULL 허용"
        text reason "사유"
        uuid decided_by FK "승인·판정·정정을 결정한 사용자 식별자 · NULL 허용"
        timestamptz decided_at "판정·결정 시각"
        uuid task_id FK "판정 대상 증빙 작업"
        uuid message_id FK "검증 근거 접수 메시지 · NULL 허용"
        uuid receipt_id FK "검증 근거 명시 수신 확인 · NULL 허용"
        text evidence_key "동일 판정 근거 및 규칙 버전 중복 방지 키"
        jsonb basis "판정 근거 및 검사 결과"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                             | ON DELETE | NULL | 처리 조건                                                                                              |
| ---------------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `submission_id` → [`evidence_submissions`](#table-evidence_submissions).`id` | SET NULL  | 허용 | 제출 근거가 만료된 판정 이력만 유지; 새 판정에 사라진 제출을 사용하지 않음.                            |
| `decided_by` → [`users`](#table-users).`id`                                  | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |
| `task_id` → [`evidence_tasks`](#table-evidence_tasks).`id`                   | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `message_id` → [`delivery_messages`](#table-delivery_messages).`id`          | SET NULL  | 허용 | 이력의 근거 연결 해제; 새 송신 증빙 판정에 사용하지 않음.                                              |
| `receipt_id` → [`receipts`](#table-receipts).`id`                            | SET NULL  | 허용 | 이력의 근거 연결 해제; 새 수신 증빙 판정에 사용하지 않음.                                              |

- mode rule/human만, AI 필드 없음.
- 규칙 버전·근거·인증 이벤트 참조를 기록. human이면 독립 판정자 필수.
- 동일 조건의 일관된 판정.
- UQ(task_id,evidence_key). CHECK rule/human, outcome satisfied/unsatisfied/unverified/in_review. 규칙 A는 submission_id, B는 message_id, C는 receipt_id 및 message_id를 검사한다. human은 독립 가입 판정자와 이유 필수; 제출 없는 시스템 판정 허용, 가짜 제출 생성 금지. 이전 유효 이벤트도 활성화 후 대조한다.
- 보존: [R90](#r90).

<a id="table-requests"></a>

### 사용자별 완료 조건을 가진 요청 — `requests`

담당: `reminder`

```mermaid
erDiagram
    requests {
        uuid id PK "사용자별 완료 조건을 가진 요청 식별자"
        uuid target_user_id FK "대상 사용자 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid workflow_id FK "업무 식별자 · NULL 허용"
        text kind "사용자 요청의 종류 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid subject_id "요청 종류에 대응하는 실제 대상 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text request_key "동일 사용자 요청의 중복 방지 키 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text status "사용자별 완료 조건을 가진 요청의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz deadline_at "마감 시각 · NULL 허용"
        timestamptz next_notify_at "다음 알림 예정 시각 · NULL 허용"
        timestamptz completed_at "완료 시각 · NULL 허용"
        text close_reason "요청을 종료한 이유 · NULL 허용"
        text warning_kind "삭제 경고 구분 pdf/recovery · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `target_user_id`, `kind`, `subject_id`, `request_key`, `status` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                     | ON DELETE | NULL                | 처리 조건                                                                                      |
| ---------------------------------------------------- | --------- | ------------------- | ---------------------------------------------------------------------------------------------- |
| `target_user_id` → [`users`](#table-users).`id`      | RESTRICT  | 최소 관계 행만 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `workflow_id` → [`workflows`](#table-workflows).`id` | SET NULL  | 허용                | 업무 ID 연결이 없어져도 유효한 독립 후속 요청의 완료 조건을 확인; 대상 없으면 명시 종료.       |

- UQ(request_key,target_user_id). kind review/revision/receipt/evidence/input_recovery/backup/deletion_warning. subject_id는 종류별 대상 확인.
- 개별 완료 조건.
- CHECK warning_kind는 deletion_warning 유형에만 pdf/recovery(그 밖은 NULL). request_key에는 버전·경고 종류 포함. 일반 명시 확인은 status를 바꾸지 않는다. 실제 도메인 완료 또는 명시 종료만 status 전이.
- 보존: [R90](#r90).

<a id="table-notification_deliveries"></a>

### 채널별 알림 전송 기록 — `notification_deliveries`

담당: `reminder`

```mermaid
erDiagram
    notification_deliveries {
        uuid id PK "채널별 알림 전송 기록 식별자"
        uuid request_id FK "사용자 완료 요청 requests의 식별자"
        uuid destination_id FK "목적지 식별자 · NULL 허용"
        text channel "알림 채널"
        text notification_key "채널별 동일 알림 중복 방지 키"
        text status "채널별 알림 전송 기록의 처리 상태"
        timestamptz planned_at "예정 시각"
        timestamptz sent_at "전송 시각 · NULL 허용"
        text provider_ref "외부 제공자가 발급한 결과 참조 · NULL 허용"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                              | ON DELETE | NULL | 처리 조건                                                                                              |
| ----------------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------------------------------ |
| `request_id` → [`requests`](#table-requests).`id`                             | RESTRICT  | 불허 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `destination_id` → [`channel_destinations`](#table-channel_destinations).`id` | SET NULL  | 허용 | 목적지 삭제 후 해당 채널의 새 발행 금지. 이미 시작한 외부 효과는 결과 확인.                            |

- UQ(notification_key), web/Slack/Discord 구분, 외부 채널 간격·시간당 제한을 요청/목적지 잠금으로 확인.
- 완료·제외 시 미실행 예약 취소.
- 이미 전송 시작된 결과 기록 유지.
- 보존: [R90](#r90).

<a id="table-confirmation_corrections"></a>

### 확인 기록 정정 요청 — `confirmation_corrections`

담당: `reminder`

```mermaid
erDiagram
    confirmation_corrections {
        uuid id PK "확인 기록 정정 요청 식별자"
        uuid confirmation_id FK "확인 기록 식별자"
        uuid requested_by FK "요청 수행자 식별자 · 참조 삭제 후 NULL 허용"
        text reason "사유"
        text status "확인 기록 정정 요청의 처리 상태"
        uuid decided_by FK "승인·판정·정정을 결정한 사용자 식별자 · NULL 허용"
        timestamptz decided_at "판정·결정 시각 · NULL 허용"
        text decision_reason "판정·결정 사유 · NULL 허용"
        text new_classification "정정 후 사용자 확인·평가 제외 분류 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                               | ON DELETE | NULL              | 처리 조건                                                                                              |
| ------------------------------------------------------------------------------ | --------- | ----------------- | ------------------------------------------------------------------------------------------------------ |
| `confirmation_id` → [`confirmation_records`](#table-confirmation_records).`id` | RESTRICT  | 불허              | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `requested_by` → [`users`](#table-users).`id`                                  | SET NULL  | 참조 해제 시 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |
| `decided_by` → [`users`](#table-users).`id`                                    | SET NULL  | 허용              | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- 정정 요청과 관리자 판단 이력을 별도 보존, pending/resolved.
- 요청·대상별 집계는 최신 유효 분류만 사용.
- 보존: [R90](#r90).

<a id="table-confirmation_records"></a>

### 요청별 확인·평가 제외 기록 — `confirmation_records`

담당: `reminder`

```mermaid
erDiagram
    confirmation_records {
        uuid id PK "요청별 확인·평가 제외 기록 식별자"
        uuid request_id FK "사용자 완료 요청 requests의 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        uuid user_id FK "사용자 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        timestamptz opportunity_at "사용자가 확인할 기회가 검증된 시각 · NULL 허용"
        timestamptz confirmed_at "명시 확인 시각 · NULL 허용"
        text classification "요청별 사용자 확인 및 평가 제외 분류 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text exclusion_reason "제외 사유 · NULL 허용"
        text correction_reason "정정 사유 · NULL 허용"
        uuid corrected_by FK "정정한 사용자 식별자 · NULL 허용"
        timestamptz corrected_at "보정 시각 · NULL 허용"
        text confirmation_kind "명시 확인 explicit / 완료 행동 domain_action · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `request_id`, `user_id`, `classification` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                                  | ON DELETE | NULL                | 처리 조건                                                                                              |
| ------------------------------------------------- | --------- | ------------------- | ------------------------------------------------------------------------------------------------------ |
| `request_id` → [`requests`](#table-requests).`id` | RESTRICT  | 최소 관계 행만 허용 | 부모 만료 시 비내용 최소 관계 행만 유지. 유효 자식 자체 기한을 적용하며 마지막 참조 종료 후 부모 삭제. |
| `user_id` → [`users`](#table-users).`id`          | RESTRICT  | 최소 관계 행만 허용 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제.         |
| `corrected_by` → [`users`](#table-users).`id`     | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.           |

- UQ(request_id,user_id), 요청+사용자 1건 집계.
- 정정 이력은 confirmation_corrections에 기록(같은 요청의 최신 분류만 집계).
- 전송 성공이 확인 기회 보장을 뜻하지 않음.
- 팀 범위 제한.

증빙 완료 판정과 요청 완료/종료의 데이터 변경은 내구성 있는 후속 처리와 연결한다. 요청 완료 후 외부 예약 Job이 이미 큐에 있더라도 발행 직전 차단한다. 음소거·닫기·탭 대표권은 브라우저 상태로 관리하고 요청 완료를 변경하지 않는다. 관리자 확인 기록은 90일 상한이고 자동 평가 점수 필드는 없다.

- 확인 시각과 확인 기회 및 평가 분류 별도. 일반 확인은 요청 완료 또는 이메일 수신 확인이 아니다. 해당 사용자 실제 완료 행동도 확인으로 기록, 전송만으로 기회를 확정하지 않는다.
- 보존: [R90](#r90).

<a id="table-workflow_notification_preferences"></a>

### 사용자별 업무 알림 간격 — `workflow_notification_preferences`

담당: `reminder`

```mermaid
erDiagram
    workflow_notification_preferences {
        uuid user_id PK, FK "알림 수신 가입 사용자"
        uuid workflow_id PK, FK "업무 식별자"
        integer interval_min "본인 업무별 반복 간격 분"
        timestamptz updated_at "설정 변경 시각"
        timestamptz expires_at "업무별 설정 보존 만료"
        timestamptz created_at "최초 저장 UTC 시각"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                     | ON DELETE | NULL | 처리 조건                                                                                                                    |
| ---------------------------------------------------- | --------- | ---- | ---------------------------------------------------------------------------------------------------------------------------- |
| `user_id` → [`users`](#table-users).`id`             | RESTRICT  | 불허 | 현재 유효한 관계가 필요한 행. 부모 물리 삭제 전 해당 권한/활성 조작을 종료하고 정리.                                         |
| `workflow_id` → [`workflows`](#table-workflows).`id` | RESTRICT  | 불허 | 업무 자체 만료 시 유효 하위 요청이 남으면 최소 업무 ID 및 기존 본인 간격 보존 가능; 실제 업무 관계 물리 제거 전에 설정 정리. |

- PK(user_id,workflow_id), `workflow_id` 선행 인덱스, CHECK 5≤interval_min≤120. 행이 없으면 개인 기본값. 인증된 본인과 업무 권한 검사; 작성자가 타인 설정 변경 금지. 설정 해제 시 행 제거. 전체 제외·부재·임박 정책 우선.
- 보존: [R90](#r90).

## 8. 백업·삭제·최소 감사

```mermaid
erDiagram
    REPORT_REVISIONS ||--o{ BACKUP_PACKAGES : "백업 제공"
    REPORT_REVISIONS ||--o{ BACKUP_PRESERVATION_CHOICES : "버전별 선택"
    BACKUP_PACKAGES o|--o{ BACKUP_CHECKS : "검증"
    USERS ||--o{ DELETION_TASKS : "삭제 요청"
    DELETION_TASKS ||--o{ DELETION_ITEMS : "삭제 처리"
```

**테이블별 컬럼 및 제약**

<a id="table-backup_packages"></a>

### 복구용 백업 묶음 — `backup_packages`

담당: `lifecycle`

```mermaid
erDiagram
    backup_packages {
        uuid id PK "복구용 백업 묶음 식별자"
        uuid revision_id FK "정식 보고서 버전 식별자 · NULL 허용"
        uuid owner_id FK "개인 소유 사용자 식별자"
        uuid pdf_ref_id FK "PDF 참조 식별자 · NULL 허용"
        uuid json_ref_id FK "복구용 JSON 참조 식별자 · NULL 허용"
        uuid manifest_ref_id FK "서명된 백업 목록 참조 식별자 · NULL 허용"
        text schema_version "백업 데이터 형식 버전"
        text signature_ref "백업 서명 참조 · NULL 허용"
        text package_digest "백업 묶음 해시 요약"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                   | ON DELETE | NULL | 처리 조건                                                                                      |
| ------------------------------------------------------------------ | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id` | SET NULL  | 허용 | 기존 패키지 자체의 유효 권한·구성·서명 검증만 허용. 과거 승인/권한은 복구하지 않는다.          |
| `owner_id` → [`users`](#table-users).`id`                          | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `pdf_ref_id` → [`file_refs`](#table-file_refs).`id`                | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `json_ref_id` → [`file_refs`](#table-file_refs).`id`               | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `manifest_ref_id` → [`file_refs`](#table-file_refs).`id`           | SET NULL  | 허용 | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |

- 서명된 manifest에 문서/버전 UUID·번호·부모/출처·생성 시각·해시·스키마 포함.
- 승인 여부와 백업은 별개.
- `backup_packages`에는 정책·권한 재검증 후 최종 확정된 패키지의 참조만 기록한다. 임시 S3 객체는 `backup_packages`나 사용자 접근 가능한 `file_refs`로 노출하지 않는다. 재검증 실패 시 임시 객체 키를 `pending_object_deletions`에 예약해 실패·재시도 후에도 정리한다. 기존 ERD 컬럼과 관계는 변경하지 않는다.
- 재등록 검증 및 충돌 처리.
- 보존: [R90](#r90).

<a id="table-backup_checks"></a>

### 외부 백업 확인 결과 — `backup_checks`

담당: `lifecycle`

```mermaid
erDiagram
    backup_checks {
        uuid id PK "외부 백업 확인 결과 식별자"
        uuid package_id FK "백업 묶음 식별자 · NULL 허용"
        uuid owner_id FK "개인 소유 사용자 식별자"
        uuid source_id FK "자료 출처 식별자 · 참조 삭제 후 NULL 허용"
        uuid document_id "원본 문서 식별자"
        uuid revision_id "정식 보고서 버전 식별자"
        text pdf_presence "PDF 존재 여부"
        text byte_match "비교 대상 파일 바이트 일치 여부"
        text json_presence "복구용 JSON 존재 여부"
        text manifest_presence "서명된 백업 목록 존재 여부"
        text integrity "무결성"
        text restorability "복원 가능 여부"
        timestamptz checked_at "검사 완료 시각"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                | ON DELETE | NULL              | 처리 조건                                                                                      |
| --------------------------------------------------------------- | --------- | ----------------- | ---------------------------------------------------------------------------------------------- |
| `package_id` → [`backup_packages`](#table-backup_packages).`id` | SET NULL  | 허용              | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.   |
| `owner_id` → [`users`](#table-users).`id`                       | RESTRICT  | 불허              | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `source_id` → [`sources`](#table-sources).`id`                  | SET NULL  | 참조 해제 시 허용 | 외부 저장소 해제 시 신규 확인 금지. 과거 확인은 현재 복원 가능을 보장하지 않는다.              |

- 최신 확인 결과와 확인 시각, 부재·미확인 분리.
- PDF 일치만으로 복구 판단 금지.
- PDF 보존은 동일 문서/버전 권한·PDF 존재·해시 일치로 판단. 복구 가능은 JSON/manifest 존재와 서명·해시·권한 검증까지 필요. 경고 구분과 PDF 단독 선택을 별도 기록한다.
- 보존: [R90](#r90).

<a id="table-backup_preservation_choices"></a>

### 버전별 PDF 단독 보존 선택 — `backup_preservation_choices`

담당: `lifecycle`

```mermaid
erDiagram
    backup_preservation_choices {
        uuid id PK "선택 기록 식별자"
        uuid owner_id FK "개인 소유자"
        uuid revision_id FK "선택 대상 정식 버전"
        text choice "pdf_only: PDF 단독 보존 선택"
        timestamptz chosen_at "선택 시각"
        timestamptz expires_at "선택 대상의 만료 시각"
        timestamptz created_at "최초 저장 UTC 시각"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                   | ON DELETE | NULL | 처리 조건                                                                                      |
| ------------------------------------------------------------------ | --------- | ---- | ---------------------------------------------------------------------------------------------- |
| `owner_id` → [`users`](#table-users).`id`                          | RESTRICT  | 불허 | 개인 소유 또는 대상 사용자 삭제 범위 확인 후 이 행의 접근 차단·정리. 계정은 참조 정리 뒤 삭제. |
| `revision_id` → [`report_revisions`](#table-report_revisions).`id` | RESTRICT  | 불허 | 해당 버전 삭제/만료 후 복구 경고 종료. 다른 버전에 선택 전파 금지.                             |

- UQ(owner_id,revision_id); CHECK choice=pdf_only. 대상 권한 및 PDF 보존 확인 후 기록. 해당 버전 복구 경고만 종료하며 즉시 삭제/보존 연장 없음. 다른 버전에 적용하지 않는다.
- 보존: [R90](#r90).

<a id="table-deletion_tasks"></a>

### 삭제 작업 — `deletion_tasks`

담당: `lifecycle`

```mermaid
erDiagram
    deletion_tasks {
        uuid id PK "삭제 작업 식별자"
        uuid requested_by FK "요청 수행자 식별자 · NULL 허용"
        uuid owner_id FK "개인 소유 사용자 식별자 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text reason "사유 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text scope "이 기록이 적용되는 권한·자료·팀 범위 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text status "삭제 작업의 처리 상태 · 활성 기록 필수, 최소 관계 행 NULL 허용"
        text impact_digest "삭제 영향 범위 확인용 해시 · NULL 허용"
        timestamptz confirmed_at "명시 확인 시각 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

- 최소 관계 행: `access_state=purged`이면 id·created_at·expires_at·access_state 외 모든 컬럼 NULL. 접근 가능한 정상 행에서는 `owner_id`, `reason`, `scope`, `status` 필수. 아래 FK에서 허용한 참조 해제 예외는 별도 검사.

**외래 키 및 삭제**

| FK → 참조 테이블                              | ON DELETE | NULL                | 처리 조건                                                                                                              |
| --------------------------------------------- | --------- | ------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `requested_by` → [`users`](#table-users).`id` | SET NULL  | 허용                | 부모 접근 차단 직후 관련 신규 처리·권한 검사. 허용된 이력만 유지하고 물리 삭제 시 연결 해제.                           |
| `owner_id` → [`users`](#table-users).`id`     | RESTRICT  | 최소 관계 행만 허용 | 탈퇴자 접근 차단 후 삭제 대상·계정 연동·Job과 삭제 작업 내용을 정리하고 계정을 마지막에 삭제. 최소 비식별 감사만 남김. |

- 원본만/파생 포함/연동 해제/탈퇴/자동 만료 구분.
- 사용자 삭제는 영향 확인 후 최종 확정.
- 상위 삭제 의무 우선.
- 보존: [R90](#r90).

<a id="table-deletion_items"></a>

### 삭제 대상별 처리 — `deletion_items`

담당: `lifecycle`

```mermaid
erDiagram
    deletion_items {
        uuid id PK "삭제 대상별 처리 식별자"
        uuid deletion_task_id FK "삭제 작업 식별자"
        text target_kind "대상 종류"
        uuid target_id "작업이 처리할 실제 대상 식별자"
        text status "삭제 대상별 처리의 처리 상태"
        text error_code "실패 원인 식별 코드 · NULL 허용"
        timestamptz created_at "최초 저장 UTC 시각"
        timestamptz expires_at "독립 만료 시각 UTC"
        text access_state "접근 상태 active/inaccessible/purge_pending/purged"
    }
```

**외래 키 및 삭제**

| FK → 참조 테이블                                                    | ON DELETE | NULL | 처리 조건                                                                      |
| ------------------------------------------------------------------- | --------- | ---- | ------------------------------------------------------------------------------ |
| `deletion_task_id` → [`deletion_tasks`](#table-deletion_tasks).`id` | RESTRICT  | 불허 | 부모 삭제 작업 종료 전 개별 정리 결과를 확인. 만료된 부모의 새 명령 실행 금지. |

- UQ(deletion_task_id,target_kind,target_id).
- DB/S3/ES/Redis/브라우저 정리 상태 구분, 실패 재처리.
- 완료 후 식별 내용은 보존 정책에 따라 정리.
- 보존: [R90](#r90).

<a id="table-team_purge_tasks"></a>

### 팀 데이터 삭제 작업 — `team_purge_tasks`

담당: `lifecycle`

```mermaid
erDiagram
    team_purge_tasks {
        uuid id PK "팀 삭제 작업 식별자"
        uuid org_id "삭제 대상 팀 UUID · FK 없음"
        text status "pending/running/failed/succeeded"
        timestamptz purge_due_at "삭제 실행 기한 UTC"
        text lease_owner "작업 실행권 소유 Worker · NULL 허용"
        timestamptz lease_until "작업 실행권 만료 시각 · NULL 허용"
        bigint lease_epoch "이전 Worker 결과 차단용 세대 번호"
        integer attempt_count "실행 횟수"
        text last_error_code "마지막 실패 코드 · NULL 허용"
        timestamptz created_at "최초 등록 UTC 시각"
        timestamptz updated_at "작업 상태 변경 시각 UTC"
        timestamptz completed_at "성공 완료 UTC 시각 · NULL 허용"
        timestamptz expires_at "완료 후 180일 기록 만료 · NULL 허용"
    }
```

- `org_id`에는 FK를 두지 않는다. 작업은 `organizations` 행을 물리 삭제한 뒤에도 실행·재시도할 수 있어야 한다.
- UQ(org_id). 반복 요청은 기존 작업을 재사용하며 `purge_due_at`을 뒤로 미루지 않는다. `purge_due_at`은 `organizations.purge_due_at`과 일치한다.
- 실행권 만료 후 새 Worker가 같은 작업을 인수한다. 성공한 정리 단계는 건너뛰고 남은 팀 자료만 정리한다. 실패해도 팀 접근은 복구하지 않는다.
- 요청자 계정, 세션, 개인 삭제 작업을 참조하지 않는다. 오류 필드에는 비밀·원문·이메일을 저장하지 않는다.
- 팀 설정, 소속 관계, 팀 단어집·버전을 정리한 뒤 `organizations` 행을 삭제한다. 전사 결과는 유지하고 삭제된 단어집 버전 FK만 해제한다.
- 성공 시 `completed_at`을 기록하고 `expires_at=completed_at+180×24h`로 설정한다. 성공 전에는 `expires_at=NULL`; 실패한 작업은 성공적으로 재시도될 때까지 유지한다. 비식별 최소 감사 기록은 기존 180일 정책을 따른다.

<a id="table-minimum_audit_events"></a>

### 최소 비식별 감사 기록 — `minimum_audit_events`

담당: 공통

```mermaid
erDiagram
    minimum_audit_events {
        uuid id PK "최소 비식별 감사 기록 식별자"
        text event_type "이벤트 유형"
        text outcome "처리 결과"
        timestamptz occurred_at "발생 시각"
        timestamptz expires_at "해당 기록의 만료 시각"
    }
```

- 180일 비내용·비식별 최소 이벤트. actor/resource/trace/해시 등 재식별 가능한 연결정보 금지.
- 실제 운영 로그 보존 및 필수 감사 실패 정책은 보안/인프라 협의.

새 정식 버전 및 백업 재등록은 자체 보존 기한을 갖는다. 외부 재등록은 필요한 문서/업무 관계만 등록하며 실행 이력을 만들어내거나 슬롯을 획득하지 않는다. 이 경우 report_revisions.run_id는 null일 수 있다. 이후 내부 복원/수정은 새로운 run 및 슬롯을 사용한다. 이전 ID가 만료되어 존재하지 않으면 FK를 null로 정리하되 허용 범위의 출처/관계 기록만 유지하며 없는 이력을 만들어내지 않는다.

삭제된 근거가 필요한 미완료 작업에만 해결 요청을 생성한다. 유효한 승인 보고서와 삭제 원본/첨부의 조회 권한을 분리한다. 가입/해제/탈퇴/삭제로 기존 외부 사본을 회수하지 않는다.

### 서비스 운영 데이터

기존 `organizations`와 `org_memberships`는 팀과 소속이다. 회사 상위 계층을 추가하지 않는다. `organizations.retired_at`은 팀 비활성화 시각(NULL=활성), `purge_due_at`은 남은 팀 데이터 삭제 기한, `revision`은 팀 변경 버전이다. `org_memberships.is_admin`은 팀 관리 권한이며 서비스 운영 권한과 무관하다. `team_purge_tasks.org_id`에는 외래 키가 없으므로 도식에서 팀과 연결하지 않는다.

```mermaid
erDiagram
    USERS ||--o| SERVICE_OPERATOR_GRANTS : "독립 운영 권한"
    USERS o|--o{ SERVICE_OPERATOR_AUDIT_EVENTS : "행위자"
    USERS ||--o{ ORG_MEMBERSHIPS : "소속"
    ORGANIZATIONS ||--o{ ORG_MEMBERSHIPS : "팀"
    USERS {
        uuid id PK
    }
    ORGANIZATIONS {
        uuid id PK
        timestamptz retired_at "NULL 허용"
        timestamptz purge_due_at "NULL 허용"
        bigint revision
    }
    ORG_MEMBERSHIPS {
        uuid org_id FK
        uuid user_id FK
        boolean is_admin
        boolean active
    }
    SERVICE_OPERATOR_GRANTS {
        uuid user_id PK, FK
        timestamptz granted_at
        timestamptz revoked_at "NULL 허용"
    }
    SERVICE_OPERATOR_AUDIT_EVENTS {
        uuid id PK
        uuid actor_id FK "NULL 허용"
        text actor_kind
        text action
        text target_kind "NULL 허용"
        uuid target_id "NULL 허용"
        uuid request_id
        text outcome
        timestamptz created_at
        timestamptz expires_at
    }
```

#### 개인 AI·저장량과 팀 필터

AI 시도는 생성 시 Job의 개인 소유자를 고정한다. 파일 참조·예약도 개인이 소유한다. 팀 필터는 조회 시점의 활성 소속으로 개인 사용량을 구분하며 파일을 팀에 귀속하지 않는다.

```mermaid
erDiagram
    USERS ||--o{ JOBS : "개인 소유"
    USERS o|--o{ JOB_ATTEMPTS : "AI 사용량 소유자"
    JOBS ||--o{ JOB_ATTEMPTS : "AI 시도"
    USERS ||--o{ FILE_REFS : "파일 참조 소유"
    USERS ||--o{ UPLOAD_RESERVATIONS : "업로드 예약 소유"
    USERS ||--o{ ORG_MEMBERSHIPS : "현재 팀 필터"
    ORGANIZATIONS ||--o{ ORG_MEMBERSHIPS : "팀"
```

<a id="table-service_operator_grants"></a>

#### 서비스 운영 권한 — `service_operator_grants`

담당: `auth`. `user_id` PK/FK → users.id ON DELETE CASCADE. `granted_at` NOT NULL, `revoked_at` NULL 허용. CHECK revoked_at IS NULL OR revoked_at >= granted_at. 활성 계정·유효 세션·미회수 grant를 모두 검사한다. 배포 운영자 제한 절차로만 부여/회수하며 같은 TX에서 감사한다. 재부여는 granted_at 갱신. 일반 웹/API에서 해당 행 변경 금지. 탈퇴 시 권한 회수 및 행 정리.

<a id="table-service_operator_audit_events"></a>

#### 서비스 운영 감사 — `service_operator_audit_events`

담당: `service_ops`. `id` UUID PK, `actor_id` UUID FK users.id ON DELETE SET NULL, `actor_kind` enum `operator/deployment/unauthenticated/user`, `action` enum `teams_read/team_create/team_retire/membership_set/usage_read/members_read/user_lookup/team_backup_export/support_read/support_reply/grant/revoke`, `target_kind` nullable enum `team/user/grant`, `target_id` nullable UUID(둘 다 NULL 또는 둘 다 존재), `request_id` UUID NOT NULL, `outcome` enum `succeeded/denied/failed`, `created_at` UTC, `expires_at=created_at+90×24h`. 인덱스 `(created_at,id)`, `(expires_at)`, `(actor_id,created_at)`, `(target_kind,target_id)`. 운영 조회는 감사 저장 뒤 응답, 변경은 같은 TX 감사와 함께 확정한다. 이메일 조회 요청 본문, 백업 내용, 원문·파일명·토큰·자유 JSON은 감사에 저장하지 않는다. 감사 장애는 실패 처리한다. 계정 탈퇴/대상 삭제 시 식별 가능한 감사 제거·비식별화; 최소 비식별 감사는 기존 180일 보존을 따른다.

#### 팀 등록·제거 및 소속 무결성

- `organizations.revision` 기본 1, 1 이상. 등록과 첫 활성 관리자 소속은 동일 TX. 팀 이름은 1~100자(공백 제거)이며 중복 이름 허용; UUID로 식별한다. 활성 가입자 UUID의 유효 상태를 잠금에서 재검사한다. 자기 소속 변경 금지.
- 팀 변경은 `organizations` 행 잠금·기대 revision·활성 가입자 및 운영 grant 확인. 구성원 변경 시 기존 UQ(org_id,user_id), active/is_admin·expected_state 비교. 활성 팀은 활성 관리자 ≥1명. 일반 소속 변경은 마지막 관리자 제거·강등을 거절한다. 계정 탈퇴는 예외로 허용하며 사용자 탈퇴 미리보기에서 각 마지막 관리자 팀의 선택을 요구한다. 정상 변경 시 revision과 영향 사용자 state_version 증가, no-op은 revision 유지.
- 제거는 `retired_at=DB UTC`, 모든 멤버십 active=false/is_admin=false, 팀 전용 새 단어집·관리 권한 차단, `purge_due_at` 확정 및 `team_purge_tasks` 등록을 같은 TX에서 처리한다. 서비스 관리자의 명시 제거는 기본 90일 보존, 마지막 관리자 탈퇴는 `delete_now` 또는 `retain_90d`를 적용한다. 팀 데이터 삭제는 개인 소유 업무·자료·보고서·독립 업무 권한을 변경하지 않는다. 탈퇴자 개인 자료 삭제와 팀 삭제 작업은 분리한다. 팀 삭제 작업은 사용자 계정/세션/`deletion_tasks.owner_id`에 의존하지 않는다. 재등록은 새 UUID; 제거된 팀은 복구 API 없음.

#### 사용량 귀속 및 조회

- AI: 시도 생성 시 `jobs.owner_id`를 `job_attempts.usage_user_id`에 고정한다. 동일 효과의 재시도·복구 시도도 같은 개인 소유자에게 귀속하며, 팀 소속에 따라 배분하거나 팀별 합계를 만들지 않는다. 기존 시도는 Job 소유자가 확인되는 경우에만 보충하고 확인 불가 기록은 추측하지 않는다. 개인 기록은 기존 보존·탈퇴 정책을 따른다.
- 회사 AI: 기존 `usage_company_id`에 고정된 `owner_company_id`를 기록하고 `usage_actor_user_id`는 감사·기존 사용자별 안전 한도에만 사용한다. 개인 업무는 실행자가 회사 구성원이어도 개인 owner에 남긴다. 회사별 UTC 일간·월간 한도와 모델별 단가는 운영 설정으로 두며 DB 예산 테이블을 추가하지 않는다. `job_attempts.reserved_cost_microusd`·`actual_cost_microusd`·`usage_state`로 호출별 예약·정산·unknown을 보존하고, 동일 회사 예산 잠금에서 확정 실비·미정산 예약을 원자적으로 검사한다. 회사 전체 실제·예약·unknown 사용량은 기존 CompanyUsage 조회로 반환하며 팀·직원별 비용 분해는 하지 않는다.
- 저장: `storage_usage`는 개인 소유자의 유효 논리 파일 참조와 예약량을 기록한다. 같은 바이트의 독립 참조는 각각 계량하며 기존 참조 재사용은 재계량하지 않는다.
- 서비스 전체 논리 사용량은 개인 사용량을 합산한다. S3 물리 사용량은 실제로 확인된 값과 별도 측정 시각을 제공한다. 확인 실패는 미확인으로 표시하고 0이나 논리 합계로 대체하지 않는다.
- 팀 필터는 동일 DB 읽기 스냅샷 `as_of`에서 해당 팀의 활성 구성원을 찾고 개인 사용량을 활성 팀 하나인 사용자와 둘 이상인 사용자로 나누어 집계한다. 다중 소속자는 여러 팀 필터에 나타날 수 있으며 팀별 값을 더해 서비스 전체 사용량으로 판단하지 않는다.
- 팀 변경·삭제는 파일 소유와 개인 사용량을 바꾸지 않는다. 필터는 변경된 현재 소속을 반영한다. 과거 파일을 팀에 귀속하거나 새 권한을 부여하지 않는다.
- AI는 선택한 사용자의 유효 `job_attempts.started_at` UTC [start,end)를 집계한다. confirmed 실제 입력·출력·USD 비용, reserved/unknown 예약 금액, unknown 건수를 구분한다. 과거 소유자를 확인할 수 없으면 `coverage='partial'`을 표시한다. 기간은 최대 31일 및 최근 90일 내다.

관련: OPS-01~06, UC-07, BR-21~24, AT-37~41. 기존 90일 보존 정책 유지.

## 9. 동시 변경·무결성 규칙

| 불변 조건           | 구현 기준                                                                                                           |
| ------------------- | ------------------------------------------------------------------------------------------------------------------- |
| 실행별 슬롯 | `active_slots`의 복합 기본 키는 `(owner_id, run_id)`다. `run_id`는 고유하다. 사용자 행을 잠그고 해당 실행만 갱신한다. |
| 예약/업무 중복 방지 | UQ 일정+예정 시각, owner+start_key, 대기 순서 잠금                                                                  |
| 편집·승인 경합      | report 잠금 및 base Revision/draft_version/현재 검토·dirty 검사, 승인과 후속 Job/슬롯 동일 커밋                     |
| 승인 불변성         | approvals·report_revisions·approval_files 내용은 수정하지 않고 새 Revision/승인. 접근 상태는 별도로 차단 가능.      |
| 실행권              | jobs 조건부 UPDATE·epoch·lease_until, 시도 기록, 만료 후 stale 결과 차단                                            |
| 외부 중복           | message/storage/notification 효과별 UQ, 외부 시작 기록, 불명확 자동 재전송 금지                                     |
| 파일 참조와 용량    | 소유자별 사용량/예약 잠금, blob 참조 잠금, 업로드 만료·실패 해제. 동일 바이트와 권한·논리 용량 분리.                |
| 삭제와 접근 경합    | 논리 참조의 권한/만료를 다운로드·발송 시 검사. 삭제/만료 확정 후 새 작업을 차단. 이미 시작한 외부 효과는 별도 기록. |
| 상태 번호           | 영향을 받는 사용자 행을 안정된 ID 순으로 갱신. 커밋 후 SSE/REST 반영. 읽기 스냅샷은 일관된 DB 트랜잭션으로 구성.    |

트랜잭션 간 잠금 순서가 겹치는 경우 동일 순서로 정렬하고, DB deadlock은 안전한 내부 트랜잭션만 제한적으로 재시도한다. 외부 호출이나 큰 파일 처리 중 DB 잠금을 유지하지 않는다. ORM·저장소 구현은 담당 모듈 내부로 제한한다.

### 상태별 조건부 제약

- `requests`: 정상/접근 차단 행에서 `kind=deletion_warning`이면 `warning_kind`는 `pdf` 또는 `recovery` 필수이고, 그 밖의 kind는 NULL이다. 최소 관계 행(`purged`)은 두 값 모두 NULL을 허용한다.
- `evidence_decisions`: mode는 `rule`/`human`, outcome은 `satisfied`/`unsatisfied`/`unverified`/`in_review`로 제한한다.
- `upload_reservations`: 종결된 예약의 staged 객체 참조가 모두 정리된 뒤 생성 시각+90일에 예약 메타데이터를 제거한다. 독립 `file_ref`와 유효 파일 바이트는 삭제하지 않는다.
- Alembic `0006_gate_a_integrity`가 추가 CHECK를 순차 적용한다. 기존 충돌 데이터는 자동 정리하지 않는다.

### 비용 및 업로드 예약 무결성

- `0007_value_integrity`: Job 시도별 추정/실측 토큰 및 비용은 음수 금지. `reserved`, `unknown`, `confirmed` 사용량은 추정 입력·출력 상한·비용 예약·가격 스냅샷을 유지하고, `confirmed`는 실측 토큰·비용을 유지한다.
- 활성 입력 업로드 예약에는 run/input 참조가 필요하며 staged 상태에는 실제 크기·해시·객체 키가 필요하다. 종료된 예약의 독립 이력은 기존 FK SET NULL을 유지한다. 부모 삭제 시 먼저 미확정 예약 용량을 반환하고 임시 객체 정리를 등록한다.
- 기존 PostgreSQL 충돌 행은 ALTER CHECK 검증에서 거절하며 자동 데이터 변경/삭제를 하지 않는다. 신규 SQLite는 최신 스키마로 검증하며 구형 SQLite 자동 재구축을 하지 않는다. 실제 기존 PostgreSQL 업그레이드는 미검증.

## 10. 저장소별 보존 및 조회 인덱스

<a id="r90"></a>
**R90 — 독립 90일 보존:** 최초 저장 +90×24시간 UTC의 개별 만료 적용(상위 기한 연장·연쇄 삭제 금지). 만료 즉시 접근 차단 후 10절 삭제 규칙 적용.

| 대상          | 기준                                                                                                                                 |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| 정식 데이터   | R90: created_at+90×24시간 UTC. 조회·참조·변경으로 연장하지 않는다. 논리 참조 단위 기한.                                              |
| 임시 편집     | min(last_saved+24h,first_saved+90d); 신호 만료와 별도.                                                                               |
| 최소 감사     | 180일. 비식별 이벤트만.                                                                                                              |
| 주요 인덱스   | 아래 목록 참조.                                                                                                                      |
| Elasticsearch | owner·source·external ID·제목·수정 시각·허용 범위 및 상태의 파생 색인. 실제 자료 조회 전 DB 인가/기한 검사. 본문 권한의 근거가 아님. |
| Redis         | Job ID 메시지, 필요한 임시 데이터. 기준 상태 및 영구 이벤트 아님.                                                                    |
| IndexedDB     | 계정/기기별 폴더 핸들, 미전송 녹음, 대표 알림 탭 레코드(tab_id, epoch, lease_until). 해제/만료/삭제/계정 전환 시 격리·정리.          |

**주요 인덱스**

- jobs(status,next_dispatch_at,next_attempt_at)
- jobs(status,lease_until)
- jobs(status,next_reconcile_at), job_attempts(job_id,recovery_round,attempt_no), sessions(user_id,expires_at,last_activity_at)
- schedule_occurrences(status,scheduled_at,registration_order)
- review_requests(reviewer_id,status)
- requests(target_user_id,status,next_notify_at)
- file_refs(blob_id,access_state,expires_at)
- report_revisions(report_id,version_no)
- R90의 만료·접근 차단 검사: (expires_at,access_state). 별도 만료 기준의 테이블은 자체 만료·상태 컬럼을 사용한다.

**독립 만료와 FK 삭제 순서**

1. 만료·명시 삭제·탈퇴·제공자 의무의 범위를 계산하고 관련 업무 모듈의 공개 기능으로 대상 및 필요한 작업 참조를 잠근다. 같은 트랜잭션에서 접근 차단, 권한 회수, 실행권 epoch 무효화, 미실행 Job/요청 정리 및 삭제 Job을 등록한다. 새 다운로드·발송·외부 접근부터 금지한다.
2. 만료된 원문/보고서/첨부·추출·임시 데이터 및 식별 가능한 본문을 정리한다. 독립 유효 하위는 해당 하위의 접근 상태·기한 및 자체 소유권 또는 현재 유효한 `resource_grants`로 검사한다. 만료된 부모의 권한을 승계하지 않는다. 유효 하위가 필요한 경우 처음 저장할 때 소유자/업무 역할에 근거한 직접 자원 grant를 해당 자원 자체 기한 이내로 기록한다(기존 grant 사용). 새 권한을 임의 부여하지 않는다.
3. 각 테이블의 FK 표에 따라 `SET NULL`을 적용하거나 `RESTRICT` 관계의 자식 정리를 확인한다. RESTRICT는 일괄 삭제 금지가 아니라 명시적 순서다. 권한·동일 삭제 범위에서 삭제할 자식을 먼저 정리한다. 아직 유효한 독립 자식을 위한 최소 관계 행은 id·created_at·expires_at·access_state='purged'만 유지하며 본문·owner_id·역할·토큰·이름·해시 등 나머지는 NULL로 제거한다. 이 행은 조회·권한·새 Job·버전 계산에 사용할 수 없다. 마지막 자식 참조가 사라지면 물리 삭제한다.
4. 최소 관계 행이 아닌 독립 기록에서 삭제된 참조 ID는 허용된 NULL로 정리한다. 실행에 필요한 참조가 없으면 신규 처리 금지·해결 대기 또는 종료. 유효한 별도 기록의 확인된 성공/판정 이력을 실패로 바꾸지 않는다. 삭제 범위에 들어가는 개인 식별자·내장 JSON·캐시·근거 링크도 정리한다. 승인 고정 바이트 자체가 의무 삭제 대상이면 기존 바이트를 수정해 같은 승인본처럼 제공하지 않고 접근 차단·삭제한다.
5. 파일 참조·용량 계량을 같은 트랜잭션에서 정리한다. S3 blob은 유효 논리 참조와 필요한 실행 참조가 0이고 새 등록을 잠금으로 막은 경우만 제거한다. DB·ES·Redis·브라우저 정리를 대상별로 확인하고 실패는 deletion_items로 재처리한다. 외부 사본은 임의 회수하지 않는다.

**제약 적용 기준**

- `RESTRICT`는 실제 PostgreSQL `ON DELETE RESTRICT`, `SET NULL`은 실제 `ON DELETE SET NULL`로 구현한다. 원본/승인/업무 등 독립 보존 대상에는 자동 `CASCADE`를 사용하지 않는다. 현재 설계에는 모든 관계가 명시적인 정리 경로로 충분하므로 CASCADE를 신규 도입하지 않는다.
- 최소 관계 행을 허용한 테이블은 개별 그림의 NULL 조건과 표 아래 CHECK를 적용한다. id·created_at·expires_at·access_state는 NOT NULL. `access_state='purged'`인 최소 관계 행은 개별 테이블에서 별도 허용한 최소 필드만 남긴다. 그 외 컬럼은 NULL이어야 한다. 정상 행은 원래 필수 컬럼을 유지한다. 참조가 삭제되어 NULL이 허용된 컬럼은 정상 생성/실행 시 필수 여부를 기존 업무 조건과 함께 확인하고 이력 조회에서만 연결 없음이 허용된다. 활성 권한·미결 검토·실행 중인 증빙/Job에 필요한 연결은 삭제 전에 무효화한다.
- 원래 유일 제약은 유지한다. 최소 관계 행의 NULL은 다른 활성 레코드의 유일성을 해치지 않는다. 상태에 따른 부분 유일 제약은 기존 조건을 적용한다. 모든 FK 컬럼 또는 필요한 복합 FK의 선행 컬럼에 인덱스를 만든다. 순환 참조는 최초 등록 시 허용된 NULL로 시작해 같은 트랜잭션에서 연결하고, 삭제 시 선택 FK부터 해제한다. PK 구성 요소는 NULL로 바꾸지 않는다.
- 다형 참조(`target_id`, `result_ref`, `resource_id`, `subject_id`, `affected_id`, `input_ref`, `source_refs`, `delivery_config`, `backup_checks.document_id/revision_id`, 삭제 대상 ID 등)는 일반 FK로 표시하지 않는다. 종류별 실제 대상·업무·소유권을 서버가 검사하며 대상 접근 차단 뒤 새로운 사용 금지, 유효한 독립 이력만 유지하고 삭제 범위의 참조 및 JSON 내 식별자를 제거한다. 작업 결과가 없는 경우 result_ref=null. 실제 삭제 작업 대상은 이미 사라질 수 있다.
- 사용자 탈퇴: 먼저 `withdrawing`과 세션 회수로 접근 차단. 해당 사용자의 직접 소유 자료와 개인정보를 삭제 범위대로 정리한다. 타인의 독립 소유 자료는 삭제 의무가 해당하는 부분만 제거하고, 제거된 작성자/검토자/판정자 등 actor FK를 해제한다. 진행 중 배정은 종료하거나 기존 권한으로 재배정 가능한 경우만 허용. 자동 업무 이관 없음. 삭제 대상/작업/계정 참조를 정리 후 계정 행을 물리 삭제하고 비식별 최소 감사만 남긴다.
- 세션·현재 설정·활성 일정·단어집 등 별도 보존 테이블은 자체 기한/사용 여부를 적용한다. 임시 저장은 24시간/90일 상한, 최소 비식별 감사는 180일. R90은 접근 차단 시각 이후 작업 재시도가 기한을 연장하지 않는다.

**서버 백업 복구 시 재노출 방지**

- 복구 환경은 외부 접근/Worker 실행을 막은 상태에서 검증한다. 현재 유효한 삭제·만료·회수 근거와 DB 시각을 대조해 R90, 명시 삭제, 계정 탈퇴 및 제공자 의무 대상의 내용/파일/권한을 다시 정리한다. 만료 이후 Job·SSE·검색·캐시를 복구하지 않는다. 불명확 외부 접수는 새 발송으로 이어지지 않는다.
- 인프라의 물리 백업 만료 연동 삭제 또는 검증된 암호학적 삭제를 적용한다. 삭제 이후 만들어진 별도 검증 근거 또는 삭제 대상의 내용이 실제로 복원·노출 불가능한 상태임을 증명할 수 없다면 복구본을 서비스에 노출하지 않는다. 민감 데이터의 별도 영구 삭제 목록을 새로 도입하지 않는다. 구체적인 키·백업 매체·폐기 및 검증 책임은 ARCH-04/05 담당 팀과 연계한다.

**Alembic 마이그레이션 대조**

| 확인 항목    | 기준                                                                                                                                              |
| ------------ | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| 구조         | 개별 Mermaid의 컬럼·타입·PK·필수/NULL 및 FK 표의 참조 대상·ON DELETE와 실제 PostgreSQL catalog 비교                                               |
| 무결성       | 기존 UQ/CHECK·FK 인덱스·부분 유일 제약, 최소 관계 행의 조건부 NULL, 용량·비용·실행권 잠금 확인                                                    |
| 삭제 시험    | 부모 만료/유효 자식, 공유 바이트, 계정 삭제와 타인 자료, 순환 참조 해제, 삭제 중 늦은 결과 및 백업 복구 시험                                      |
| 마이그레이션 | 빈 DB에서 upgrade, 이전 schema 데이터로 upgrade, 필요 시 downgrade의 데이터 손실 영향 확인. 설계 변경 시 ERD·API·상태 전이 및 Alembic을 함께 갱신 |

실제 DDL 및 catalog 검사는 아직 실행하지 않았다. 설계상 FK 계약은 위 개별 표에 정의한다. 생성 가능한 DDL 및 적용 시 기존 데이터의 실제 유효성을 함께 검증한다.

## 11. 추적 및 확인 사항

| 영역             | 원본                                       | 후속 계약                                        |
| ---------------- | ------------------------------------------ | ------------------------------------------------ |
| 사용자·설정·실행 | BR-01~03/13/19/20, AT-02/05/20/21/29/30/35 | API 인증·메인·일정, 상태 전이 v1.25 §2~3         |
| 파일·입력·음성   | BR-04~06/38~39, AT-01~04/06/07/34/64       | 업로드·PC·전사 읽기, 상태 전이 v1.25 §4          |
| 보고서·승인·전달 | BR-07~10/18/37, AT-08~14/23/24/27/36/63    | 수정·승인·전달 계약, 상태 전이 v1.25 §5~7        |
| 증빙·알림        | BR-11~14, AT-18/19/25/26/28/29/32          | 독립 판정/알림, 상태 전이 v1.25 §8               |
| 삭제·복구        | BR-15~17/36, AT-15~17/20/31/33/62          | 백업·삭제 계약, 상태 전이 v1.25 §9               |
| 문서 기밀 등급   | BR-25~32/35, AT-48~58                       | [ADR-027](adr/ADR-027.md), 상태 전이 v1.25 §13  |
| 회사 AI 공용 예산·flow_v2 최초 초안 | BR-33/34, AT-59/60 | [ADR-029](adr/ADR-029.md), 상태 전이 v1.25 §4, API v1.40 |
| 입력 역할·예약 회차 | BR-38~40, AT-64/65 | 일정·자료 역할, 상태 전이 v1.25 §2~4 |
| 공통 검증        | AT-22                                      | 실제 DDL/migration·통합·보안 시험은 구현 후 수행 |

P-01~12는 [상태 전이 v1.25](state-machine.md) 10절에 추적한다. 문서 기밀 등급은 14절 및 [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md)을 따른다. 향후 팀 소유 확장 시 생성자와 소유 주체 관계를 검토하되 MVP는 기존 개인·회사·독립 조직 경계를 유지한다.

## 12. 용어 및 식별자 읽는 법

| 용어                                                                                                                             | 의미                                                                                                                                       |
| -------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| ERD / DDL / Alembic                                                                                                              | - ERD: 테이블 및 관계를 나타낸 그림<br>- DDL: 데이터베이스 구조를 정의하는 SQL<br>- Alembic: 테이블 변경 이력을 실행·관리하는 도구         |
| UUID / PK / FK / UQ(UK) / CHECK                                                                                                  | - UUID: 고유 식별자 형식<br>- PK: 기본 키<br>- FK: 외래 키<br>- UQ(그림 UK): 유일 제약<br>- CHECK: 값이 정해진 조건에 맞는지 검사하는 제약 |
| `text`, `integer`, `bigint`, `boolean`, `timestamptz`, `jsonb`                                                                   | - 문자열, 정수, 큰 정수, 참·거짓, 시간대 정보가 있는 시각, 구조화 JSON 저장 타입                                                           |
| `NOT NULL` / `NULL` / `ON DELETE RESTRICT`                                                                                       | - 반드시 값이 있어야 함 / 값 없음 허용 / 참조가 존재할 때 대상 삭제 제한                                                                   |
| `run`, `job`, `attempt`, `lease`, `epoch`                                                                                        | - 작성 실행 / 서버 작업 / 개별 시도 / 작업 실행권 / 실행권 세대 번호                                                                       |
| `snapshot`, `revision`, `draft`, `dirty`, `heartbeat`                                                                            | - 특정 시점의 고정 기록 / 정식 버전 / 미확정 편집 내용 / 미확정 변경 존재 여부 / 활성 신호                                                 |
| `blob`, `file_ref`, `digest`, `SHA-256`, `staged`                                                                                | - 실제 파일 바이트 / 논리적 파일 참조 / 해시 요약 / 파일 동일성 비교용 해시 알고리즘 / 전송·검증 후 참조 연결 전                           |
| `partial unique`, `cascade`, `tombstone`, `deadlock`                                                                             | - 특정 조건에 해당하는 행만 유일하도록 제한 / 연쇄 삭제 / 삭제 표식 / 서로 가진 잠금을 기다리는 교착 상태                                  |
| `effect_key`, `idempotency`, `state_version`, `stale`                                                                            | - 동일 효과 중복 방지 키 / 같은 요청 반복 시 중복 효과 방지 / 확정 상태 변경 번호 / 이미 무효가 된 이전 상태·실행 결과                     |
| `MIME`, `To/CC`, `manifest`, `OCR`, `Diff`                                                                                       | - 이메일 본문·첨부 형식 / 직접 수신·참조 / 서명된 복구용 백업 목록 / 이미지 글자 인식 / 버전 비교                                          |
| `OIDC`, `OAuth`, `S3`, `ES`, `Redis`, `IndexedDB`                                                                                | - Google 계정 식별 규격 / 외부 접근 권한 동의 규격 / 파일 저장소 / Elasticsearch 검색 색인 / 작업 전달·임시 데이터 / 브라우저 로컬 저장소  |
| `auth`, `settings`, `workflow`, `document`, `transcription`, `report`, `review`, `delivery`, `evidence`, `reminder`, `lifecycle` | - 인증·권한 / 설정 / 업무·작업 / 원본 문서 / 음성 전사 / 보고서 / 검토·승인 / 전달·저장 / 증빙 / 요청·알림 / 백업·삭제                     |

상태 코드의 한국어 의미와 전이 조건은 [상태 전이 다이어그램](state-machine.md), API 열거값의 의미는 [API 계약](api.md)의 해당 스키마를 따른다. 그림은 테이블별 명시 컬럼 정의이며, 각 영역의 논리 관계도와 그림 아래 제약 조건을 함께 적용한다.

## 13. 회사 소유권·구조화 보고서 추가 계약

이 문서가 현행 ERD의 기준이다. 보고서·회사 물리 변경과 신규 테이블 정의도 이 절에 통합했다. 아래 delta는 설계 전용이며 별도 ERD나 실제 migration을 뜻하지 않는다. 소유권·제약의 기준은 이 문서이고, 실제 DDL은 Backend의 기존 migrations와 database/schema.py를 따른다.

### 13.1 관계도와 신규 테이블

기준 스키마는 Backend commit 74bc43b9d467b1b7f268a1ac5fd5eed7a9d03d35다. 아래는 설계 전용 delta이며 실제 migration 적용을 뜻하지 않는다.

```mermaid
erDiagram
  USERS ||--o{ COMPANY_MEMBERSHIPS : belongs
  COMPANIES ||--o{ COMPANY_MEMBERSHIPS : has
  COMPANIES o|--o{ ORGANIZATIONS : contains
  ORGANIZATIONS ||--o{ ORG_MEMBERSHIPS : has
  COMPANIES ||--|| COMPANY_STORAGE_USAGE : accounts
  USERS o|--o{ WORKFLOWS : personal_owner
  COMPANIES o|--o{ WORKFLOWS : company_owner
  USERS o|--o{ WORKFLOW_RUNS : assignee
  WORKFLOWS ||--o{ WORKFLOW_RUNS : executes
  WORKFLOWS ||--|| REPORTS : creates
  REPORTS ||--o{ REPORT_REVISIONS : immutable
  REPORT_TEMPLATES ||--o{ REPORT_REVISIONS : fixed_definition
  REPORT_TEMPLATES ||--o{ REPORT_TEMPLATE_ASSETS : assets
  REPORT_REVISIONS ||--o{ REPORT_OUTPUTS : renders
  REPORT_REVISIONS ||--o| PERSONAL_FINALIZATIONS : private
  REPORT_REVISIONS ||--o| APPROVALS : independent
  FILE_BLOBS ||--o{ FILE_REFS : physical_bytes
```

**신규 테이블.**

| 신규 테이블 | 컬럼 정의 | UNIQUE / CHECK |
|---|---|---|
| <a id="table-companies"></a><code>companies</code> | <code>id</code> · uuid · NOT NULL · PK<br><code>name</code> · text · NOT NULL<br><code>status</code> · text · NOT NULL · DEFAULT "active"<br><code>revision</code> · bigint · NOT NULL · DEFAULT 1<br><code>authz_revision</code> · bigint · NOT NULL · DEFAULT 1<br><code>quota_bytes</code> · bigint · NOT NULL · DEFAULT 2147483648<br><code>created_at</code> · timestamptz · NOT NULL<br><code>retired_at</code> · timestamptz · NULL<br><code>purge_due_at</code> · timestamptz · NULL | CHECK <code>status IN ('active','admin_vacant','retired')</code><br>CHECK <code>revision >= 1 AND authz_revision >= 1</code><br>CHECK <code>quota_bytes >= 0</code><br>CHECK <code>(status='retired') = (retired_at IS NOT NULL AND purge_due_at IS NOT NULL)</code> |
| <code>company_memberships</code> | <code>id</code> · uuid · NOT NULL · PK<br><code>company_id</code> · uuid · NOT NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>user_id</code> · uuid · NOT NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>active</code> · boolean · NOT NULL<br><code>is_admin</code> · boolean · NOT NULL<br><code>revision</code> · bigint · NOT NULL · DEFAULT 1<br><code>created_at</code> · timestamptz · NOT NULL<br><code>updated_at</code> · timestamptz · NOT NULL | UNIQUE (<code>company_id</code>, <code>user_id</code>)<br>CHECK <code>NOT is_admin OR active</code><br>CHECK <code>revision >= 1</code> |
| <code>company_storage_usage</code> | <code>company_id</code> · uuid · NOT NULL · PK · FK <code>companies.id ON DELETE RESTRICT</code><br><code>used_bytes</code> · bigint · NOT NULL · DEFAULT 0<br><code>reserved_bytes</code> · bigint · NOT NULL · DEFAULT 0 | CHECK <code>used_bytes >= 0 AND reserved_bytes >= 0</code> |
| <code>company_purge_tasks</code> | <code>asset_kind</code> · text · NULL<br><code>asset_id</code> · uuid · NULL<br><code>purge_manifest</code> · jsonb · NULL<br><code>id</code> · uuid · NOT NULL · PK<br><code>company_id</code> · uuid · NOT NULL<br><code>status</code> · text · NOT NULL<br><code>purge_due_at</code> · timestamptz · NOT NULL<br><code>impact_digest</code> · text · NOT NULL<br><code>lease_epoch</code> · bigint · NOT NULL · DEFAULT 0<br><code>lease_owner</code> · text · NULL<br><code>lease_until</code> · timestamptz · NULL<br><code>next_attempt_at</code> · timestamptz · NULL<br><code>attempt_count</code> · bigint · NOT NULL · DEFAULT 0<br><code>stage</code> · text · NOT NULL<br><code>error_code</code> · text · NULL<br><code>created_at</code> · timestamptz · NOT NULL<br><code>completed_at</code> · timestamptz · NULL<br><code>expires_at</code> · timestamptz · NULL | UNIQUE (<code>company_id</code>)<br>CHECK <code>status IN ('pending','running','retry_wait','succeeded','failed')</code> |
| <code>template_registration_drafts</code> | <code>validated_authz_revision</code> · bigint · NULL<br><code>owner_kind</code> · text · NOT NULL<br><code>owner_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>id</code> · uuid · NOT NULL · PK<br><code>title</code> · text · NOT NULL<br><code>source_kind</code> · text · NOT NULL<br><code>source_ref_id</code> · uuid · NULL · FK <code>file_refs.id ON DELETE SET NULL</code><br><code>clone_from_template_id</code> · uuid · NULL · FK <code>report_templates.id ON DELETE SET NULL</code><br><code>previous_template_id</code> · uuid · NULL · FK <code>report_templates.id ON DELETE SET NULL</code><br><code>example_ref_ids</code> · jsonb · NOT NULL · DEFAULT []<br><code>candidate_definition</code> · jsonb · NULL<br><code>questions</code> · jsonb · NOT NULL · DEFAULT []<br><code>answers</code> · jsonb · NOT NULL · DEFAULT {}<br><code>issues</code> · jsonb · NOT NULL · DEFAULT []<br><code>status</code> · text · NOT NULL<br><code>revision</code> · bigint · NOT NULL · DEFAULT 1<br><code>candidate_digest</code> · text · NULL<br><code>validated_digest</code> · text · NULL<br><code>validation_result</code> · jsonb · NULL<br><code>failed_stage</code> · text · NULL<br><code>active_template_id</code> · uuid · NULL · FK <code>report_templates.id ON DELETE SET NULL</code><br><code>created_by</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>created_at</code> · timestamptz · NOT NULL<br><code>expires_at</code> · timestamptz · NOT NULL<br><code>access_state</code> · text · NOT NULL · DEFAULT "active" | CHECK <code>owner_active_xor</code><br>CHECK <code>source_kind IN ('upload','clone','revision_fork')</code><br>CHECK <code>status IN ('draft','analyzing','needs_confirmation','validating','ready','active','failed','cancelled','expired')</code><br>CHECK <code>revision>=1</code><br>CHECK <code>status <> 'ready' OR (validated_digest IS NOT NULL AND candidate_digest IS NOT NULL)</code> |
| <code>personal_finalizations</code> | <code>id</code> · uuid · NOT NULL · PK<br><code>run_id</code> · uuid · NOT NULL · FK <code>workflow_runs.id ON DELETE RESTRICT</code><br><code>revision_id</code> · uuid · NOT NULL · FK <code>report_revisions.id ON DELETE RESTRICT</code><br><code>owner_id</code> · uuid · NOT NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>finalized_by</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>finalized_at</code> · timestamptz · NOT NULL<br><code>snapshot_sha256</code> · text · NOT NULL<br><code>created_at</code> · timestamptz · NOT NULL<br><code>expires_at</code> · timestamptz · NOT NULL<br><code>access_state</code> · text · NOT NULL · DEFAULT "active" | UNIQUE (<code>run_id</code>)<br>UNIQUE (<code>revision_id</code>) |

### 13.2 기존 테이블 물리 변경

아래 변경은 owner_id의 사용자 FK 의미를 유지하면서 회사 owner, actor/context, 보고서 구조화 계약과 독립 보존에 필요한 컬럼을 추가한다. 실제 기존 컬럼의 nullability와 제약은 현재 backend schema 및 migration과 대조한다.

| 기존 테이블 | 추가·변경 컬럼 | 제약 및 backfill |
|---|---|---|
| <code>workflows</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>work_context</code> · jsonb · NULL<br><code>assignee_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>created_by</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>CHECK <code>purged_minimum_row alternative</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>workflow_runs</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>work_context</code> · jsonb · NULL<br><code>assignee_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>completion_policy</code> · text · NULL · DEFAULT "independent_review"<br><code>assignment_epoch</code> · bigint · NULL · DEFAULT 1<br><code>scope_values</code> · jsonb · NULL<br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor OR purged_minimum_row</code><br>CHECK <code>completion_policy matches context; private only personal owner</code><br>CHECK <code>active run states include finalized</code><br>CHECK <code>flow_v2 live run scope_values must match registered scope_schema; legacy runs can be NULL</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>reports</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>work_context</code> · jsonb · NULL<br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>CHECK <code>purged_minimum_row alternative</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>report_revisions</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>work_context</code> · jsonb · NULL<br><code>contributor_ids</code> · jsonb · NULL<br><code>completion_policy</code> · text · NULL · DEFAULT "independent_review"<br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor OR purged_minimum_row</code><br>CHECK <code>body format agrees with fixed template</code><br>CHECK <code>immutable</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>documents</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>work_context</code> · jsonb · NULL<br><code>created_by</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>CHECK <code>purged_minimum_row alternative</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>document_versions</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>source_copy_version_id</code> · uuid · NULL · FK <code>document_versions.id ON DELETE SET NULL</code><br><code>created_by</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>recordings</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>CHECK <code>purged_minimum_row alternative</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>file_refs</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>created_by</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>upload_reservations</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>actor_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>schedules</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>work_context</code> · jsonb · NOT NULL<br><code>assignee_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>completion_policy</code> · text · NOT NULL · DEFAULT "independent_review"<br><code>scope_values</code> · jsonb · NULL<br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>CHECK <code>flow_v2 schedule scope_values must match scope_schema; legacy schedules can be NULL</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>jobs</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>actor_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code><br><code>authz_revision</code> · bigint · NULL<br><code>assignment_epoch</code> · bigint · NULL<br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor OR purged_minimum_row</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>backup_packages</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>backup_checks</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>backup_preservation_choices</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>deletion_tasks</code> | <code>owner_kind</code> · text · NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>owner_id</code> 변경: nullable=True | CHECK <code>owner_active_xor</code><br>CHECK <code>purged_minimum_row alternative</code><br>backfill: owner_kind='user', owner_company_id=NULL for live rows; existing purged minimal rows retain NULL owner |
| <code>organizations</code> | <code>company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code> | CHECK <code>team_company_match at TX</code> |
| <code>report_templates</code> | <code>owner_kind</code> · text · NOT NULL<br><code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>definition_format</code> · text · NOT NULL · DEFAULT "docx_v1"<br><code>catalog_visibility</code> · text · NOT NULL · DEFAULT "official"<br><code>definition_digest</code> · text · NULL<br><code>source_template_id</code> · uuid · NULL · FK <code>report_templates.id ON DELETE SET NULL</code><br><code>source_definition_digest</code> · text · NULL | CHECK <code>owner_active_xor OR public_template_extension</code><br>CHECK <code>definition_format IN ('docx_v1','flow_v2')</code><br>CHECK <code>catalog_visibility IN ('official','template_only','excluded')</code><br>CHECK <code>definition_format <> 'flow_v2' OR definition_digest IS NOT NULL</code><br>backfill: owner_id NULL=>public; otherwise user; docx_v1; no new reference catalog relabel. |
| <code>report_template_assets</code> | <code>asset_key</code> · text · NOT NULL · DEFAULT "original" |  |
| <code>job_attempts</code> | <code>usage_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>usage_actor_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE SET NULL</code> | CHECK <code>usage attribution: usage_company_id nonnull => usage_user_id null; existing personal/unattributed semantics preserved</code> |
| <code>resource_grants</code> | <code>owner_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code> | CHECK <code>owner_company_id when company resource; active membership and same owner verified in TX</code> |
| <code>report_outputs</code> | <code>purpose</code> · text · NULL · DEFAULT "review"<br><code>render_spec_digest</code> · text · NULL<br><code>document_digest</code> · text · NULL<br><code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL | CHECK <code>purpose IN ('review','personal_export') for live rows</code> |
| <code>input_items</code> | <code>role_id</code> · text · NULL<br><code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL | 회사 라이브러리 입력의 기존 `document_version_id`는 실행과 같은 회사가 소유한 버전을 참조한다. |
| <code>schedule_occurrences</code> | <code>settings_snapshot</code> · jsonb · NOT NULL for new live rows | snapshot contains schedule/template/scope/source/role-mapping versions; no authorization grant |
| <code>edit_sessions</code> | <code>assignment_epoch</code> · bigint · NULL<br><code>authz_revision</code> · bigint · NULL |  |
| <code>audio_chunks</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>transcripts</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>report_checks</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>review_assignments</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>review_requests</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>review_request_outputs</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>approvals</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>approval_files</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>delivery_messages</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>delivery_recipients</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>receipts</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>storage_tasks</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>storage_items</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>evidence_tasks</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>evidence_submissions</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>evidence_decisions</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>requests</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>notification_deliveries</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>confirmation_corrections</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>confirmation_records</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |
| <code>schedule_occurrences</code> | <code>ownership_user_id</code> · uuid · NULL · FK <code>users.id ON DELETE RESTRICT</code><br><code>ownership_company_id</code> · uuid · NULL · FK <code>companies.id ON DELETE RESTRICT</code><br><code>ownership_kind</code> · text · NULL |  |

### 13.3 공통 물리 규약과 변경 없는 테이블

설계 상태: design_only · 기준 schema commit: 74bc43b9d467b1b7f268a1ac5fd5eed7a9d03d35.

| 규약 | 정의 |
|---|---|
| <code>owner_active_xor</code> | (owner_kind='user' AND owner_id IS NOT NULL AND owner_company_id IS NULL) OR (owner_kind='company' AND owner_id IS NULL AND owner_company_id IS NOT NULL) |
| <code>public_template_extension</code> | owner_kind='public' AND owner_id IS NULL AND owner_company_id IS NULL |
| <code>purged_minimum_row</code> | For tables using existing minimal purged row semantics only: access_state='purged' AND owner_kind IS NULL AND owner_id IS NULL AND owner_company_id IS NULL; other content columns cleared per existing schema. |
| <code>immutable_scope</code> | owner kind+ID and fixed work_context do not change for committed objects; author/assignee may change by explicit command only. Child owner matches parent at creation, retained independently while live. |

| 구분 | 변경 없는 대상 |
|---|---|
| <code>actor_only_unchanged</code> | <code>users</code>, <code>sessions</code>, <code>integrations</code>, <code>devices</code>, <code>sources</code>, <code>channel_destinations</code>, <code>user_settings</code>, <code>absence_periods</code>, <code>pc_commands</code>, <code>command_keys</code>, <code>settings_change_records</code>, <code>workflow_notification_preferences</code>, <code>service_operator_grants</code>, <code>support_tickets</code>, <code>support_messages</code>, <code>support_email_deliveries</code> |
| <code>team_owned_unchanged</code> | <code>dictionaries</code>, <code>dictionary_versions</code>, <code>team_purge_tasks</code>, <code>org_memberships</code> |
| <code>blob_physical</code> | <code>file_blobs</code> |
| <code>personal_quota_unchanged</code> | <code>storage_usage</code> |

### 13.4 교차 테이블 트랜잭션 불변식

1. company admin invariant active requires >=1 active admin; withdrawal exception admin_vacant
2. 담당자를 변경할 때 해당 실행의 기존 슬롯을 해제한다. 후임자가 재개를 요청하면 필요한 슬롯을 확보한다.
3. company work context company_id equals owner_company_id and optional org belongs to same company
4. legacy standalone team owner remains user, no backfill of past membership into company
5. child scope checked at insert and on reads/operations even if parent purged
6. resource grant active membership; no cross-owner grant
7. company quota reserved+used atomic and all logical file refs accounted once
8. effect key existing uniqueness and worker lease/epoch checked; owner/actor separate
9. for new outputs review frozen config includes render_spec and document digest; legacy bytes unchanged
10. new reference asset roles according to definition_format; original and clone cases differ
11. company purge row account independent and no FK to deleted company
12. personal finalization unique run/revision; never approvals

### 13.5 마이그레이션 및 롤백 기준

1. 기존 migration head, owner 조회·정리·백업 경로를 복제 DB에서 확인하고 스냅샷과 승인 파일 hash를 기록한다. 운영 DB에서 시험하지 않는다.
2. 회사·멤버십·용량·등록·개인 완료 테이블과 nullable owner 컬럼을 additive로 추가한다. 기존 사용자 소유와 공용 양식은 검증 가능한 범위만 backfill하며, 기존 독립 팀·Revision·승인 bytes를 회사 데이터로 바꾸지 않는다. 귀속 불명 행은 별도 기록한다.
3. 기존 행을 검증한 뒤 owner XOR 및 부분 유일 제약을 적용한다. purged 최소 행 예외를 보존하고 owner 조회·파일 참조·Job·백업·SSE·API를 함께 전환한다. 알 수 없는 owner를 개인 데이터로 추정하지 않는다.
4. 회사 쓰기와 flow_v2는 현재 인증·소속·grant·담당·버전 검증을 통과해야 한다. PoC flag는 권한 판단을 대체하지 않는다. quota, 독립 파일 참조, 승인·발송 및 기존 승인본 보존을 검증하고 양식 검증 전 선택을 막는다.
5. 실패 시 신규 쓰기를 중지한다. 새 데이터가 생긴 뒤 구형 코드로 무조건 되돌리지 않는다. 미사용 복제 DB는 스냅샷 복구가 가능하며, 이후의 복구·호환 읽기·폐기는 별도 검토한다. 운영 배포 전 별도 롤백 리허설과 보안 검토를 하고, 데이터 삭제·스냅샷 복원은 실제 작업자의 명시 확인 후 실행한다.

실제 DDL과 적용된 revision의 기준은 Backend migrations 및 app/platform/database/schema.py다. 이 문서의 delta는 구현 완료나 migration 적용 증거가 아니다.

| 마이그레이션 | 적용 | 롤백 |
|---|---|---|
| `0047_concurrent_workflows` | `active_slots`를 잠그고 기본 키를 `(owner_id, run_id)`로 변경한다. | 한 사용자에게 슬롯이 2개 이상 있으면 중단한다. 그 외에는 기본 키를 `owner_id`로 복원한다. |
| `0048_company_pc_input_source_designations` | 회사별 PC 출처 지정과 기밀 기본값을 별도 테이블로 관리한다. | 기본값 테이블을 먼저 삭제한 후 지정 테이블을 삭제한다. 두 테이블의 데이터가 삭제된다. |


`owner_id`는 사용자 FK로 유지하고 회사 UUID를 넣지 않는다. 회사 소유 자원은 별도의 `owner_company_id`와 `owner_kind`로 구분하며 정상 데이터의 소유자 XOR, 공용 양식 예외, 최소 보존 행의 기존 NULL 예외를 적용한다. 실제 실행자·검토자·수신자는 자원의 owner와 구분한다.

companies·company_memberships·company_storage_usage·company_purge_tasks, template_registration_drafts와 personal_finalizations를 추가한다. 자식 출력·승인·백업은 독립 만료와 소유 snapshot을 유지한다. 회사 파일 참조와 개인 파일 참조는 같은 물리 blob을 사용하더라도 별도 논리 용량과 삭제 권한을 갖는다.

`active_slots.owner_id`는 실행 사용자 기준이다. 개인·회사 업무의 슬롯은 실행별로 관리한다. 담당 인계는 이전 슬롯·실행권을 회수하고 새 담당자의 명시 실행으로 연결한다. 기존 migration revision ID, 물리 테이블명, stored body_format, 과거 Revision·승인 bytes를 이름 정리 때문에 재작성하지 않는다.

### 13.6 소유자 스냅샷과 보호 규칙

**소유자별 유일성 및 참조 의미.**

- upload_reservations는 owner_kind=user일 때 owner_id+upload_key, owner_kind=company일 때 owner_company_id+upload_key로 각각 부분 유일성을 적용한다.
- report_templates는 owner_kind=public일 때 template_key+version, owner_kind=user일 때 owner_id+template_key+version, owner_kind=company일 때 owner_company_id+template_key+version으로 각각 부분 유일성을 적용한다.
- report_template_assets는 template_id+asset_role+asset_key로 유일성을 적용한다. report_outputs는 revision_id+audience_key+config_digest+output_format+purpose로 유일성을 적용한다.
- resource_grants의 기존 resource_kind+resource_id+user_id+role 유일성을 유지한다. 기존 scope는 visibility와 row scope를 나타내며 회사 role은 reader/editor/manager를 사용한다. 활성 멤버십과 자원 소유자 일치는 서비스와 트랜잭션에서 검사한다.
- input_items의 source_kind=company_library는 실제 회사 문서 버전을 가리킨다. edit_sessions의 draft_body는 legacy 또는 EditableBodyV2 계약을 그대로 저장하며 user_id는 소유자가 아니라 실행자다.

**하위 레코드 소유자 snapshot.**

owner를 갖는 부모에서 생성되는 report_outputs, input_items, audio_chunks, transcripts, report_checks, review_assignments, review_requests, review_request_outputs, approvals, approval_files, delivery_messages, delivery_recipients, receipts, storage_tasks, storage_items, evidence_tasks, evidence_submissions, evidence_decisions, requests, notification_deliveries, confirmation_corrections, confirmation_records, schedule_occurrences는 새 live row 생성 시 부모 owner를 복사한다. 소유 snapshot은 변경하지 않고 레코드가 살아 있는 동안 유지한다. 부모가 purged 최소 행으로 정리되면 기존 규약에 따라 owner를 비운다. 사용자 대상 알림·확인처럼 콘텐츠에 묶이지 않은 기존 user 범위는 회사 소유로 추정하지 않는다. 과거 row는 확인 가능한 유효 부모에서만 채우며 임의 owner를 만들지 않는다.

**권한·입력·처리 불변식.**

- 입력 role_id는 고정된 양식 정의와 일치해야 한다. 원본 hash·version·선택·업로드 owner가 허용된 관계인지 확인한다.
- 회사 리소스의 owner_company_id와 actor_scope.company_id가 일치해야 한다. 조직 FK가 있다면 저장 시 해당 조직이 같은 회사에 속하는지 검사한다. 기존 독립 조직의 과거 기록은 회사 소유로 바꾸지 않고, 이전 work_context의 조직 UUID는 역사 정보로 유지한다.
- active_slots.owner_id는 업무 실행자 사용자 ID다. 동일 사용자가 서로 다른 실행의 슬롯을 보유할 수 있다. 담당 변경은 기존 슬롯과 실행권을 회수하고 후임의 명시 인수 때 새 슬롯을 확보한다.
- 다른 테이블 권한을 DB CHECK만으로 판정하지 않는다. FK·유일성·CHECK와 잠금이 있는 트랜잭션에서 교차 관계를 확인한다. 최소 보존 관계 행의 형태는 현재 schema 규칙을 따른다.
- 양식 활성화 digest는 후보 정의, 자산 hash, 규칙 버전, 검증 사례와 출력 환경을 포함한다. report_template_assets의 Markdown·DOCX 역할을 유지하고 upload/clone 출처별 필수 자산을 검사한다. 고정 schema JSON이 등록 정의의 원본이다.
- 파일 다운로드·외부 호출·Worker 결과 확정 전에 현재 권한·lease·epoch를 다시 검사한다. 회사 범위 인덱스는 owner_company_id와 실제 필터·시각, 활성 membership, purge 기한 등 조회 경로에 맞춘다. 디렉터리명으로 소유권을 추정하지 않는다.

## 14. 문서 기밀 등급 정책 데이터

분류 정책은 기존 owner·조직 멤버십·resource_grants 위에 추가되는 제한이다. 권한을 만들거나 소유권을 바꾸지 않는다. 아래 구조는 BE 스키마 기준이다. 운영 DB 적용 여부는 마이그레이션 이력으로 확인한다.

### 회사별 PC 입력 출처

```mermaid
erDiagram
    companies ||--o{ company_pc_input_source_designations : "지정"
    sources ||--o{ company_pc_input_source_designations : "연결"
    company_pc_input_source_designations ||--o| company_pc_input_source_defaults : "기본값"

    company_pc_input_source_designations {
        uuid id PK
        uuid company_id FK
        uuid source_id FK
        text display_alias
        text status
        bigint designation_version
        timestamptz created_at
        timestamptz updated_at
        timestamptz revoked_at
    }

    company_pc_input_source_defaults {
        uuid id PK
        uuid designation_id FK, UK
        text classification_default
        bigint policy_version
        uuid updated_by FK
        timestamptz updated_at
    }
```

출처 소유자는 `sources.user_id`로 확인한다. 회사와 출처의 조합은 철회 후에도 고유하다. 다시 지정하면 기존 행을 활성화하고 지정 버전을 증가시킨다. 기본값 행이 없으면 L2 미확정으로 처리하며 논리 정책 버전은 1이다. 저장한 정책 버전은 2 이상이다.

| 테이블 | 고유 제약과 값 | 참조와 삭제 |
|---|---|---|
| `company_pc_input_source_designations` | `UNIQUE(company_id, source_id)`. 상태는 `active` 또는 `revoked`다. 지정 버전은 1 이상이다. `revoked_at`만 NULL을 허용한다. | `company_id`는 `companies.id`, `source_id`는 `sources.id`를 참조한다. 두 FK 모두 ON DELETE CASCADE를 적용한다. |
| `company_pc_input_source_defaults` | `UNIQUE(designation_id)`. `classification_default`는 L1·L2·L3 또는 NULL이다. 이 컬럼과 `updated_by`만 NULL을 허용한다. | `designation_id`는 지정 행의 `id`를 참조한다(ON DELETE CASCADE). `updated_by`는 `users.id`를 참조한다(ON DELETE SET NULL). |

### 등급 정책과 변경 요청

| 테이블 | 주요 필드 | 제약 및 관계 |
|---|---|---|
| `classification_policies` | `id`, `resource_type`, `resource_id`, `classification`(L1/L2/L3), `confirmation_state`(confirmed/unconfirmed), `owner_only_read`, `sole_viewer_user_id`, `policy_version`, `updated_by`, `updated_at`, `reassessment_state`(text, NOT NULL) | UQ(resource_type, resource_id); policy_version ≥ 1; 단독 열람은 L3에서만 가능하며 지정 사용자는 자원 경계 안의 활성 사용자이자 기존 자원 권한 보유자. 대상은 document, recording, transcript, report |
| `classification_source_defaults` | `id`, `source_id`, `scope_type`(personal/company/organization), `scope_id`, nullable `classification_default`(L1/L2/L3), `policy_version`, `updated_by`, `updated_at` | UQ(source_id, scope_type, scope_id); scope_id의 활성 owner·멤버십은 서비스/TX에서 검증; null 또는 설정 없음은 미확정 L2; 변경은 새 수집물에만 적용 |
| `classification_requests` | `id`, `resource_type`, `resource_id`, `requested_by`, `requested_classification`, `requested_owner_only_read`(boolean, NOT NULL), `requested_sole_viewer_user_id`(uuid, NULL 허용, FK `users.id` ON DELETE SET NULL), `previous_policy` JSONB, `expected_policy_version`, `status`, `reason`, `decision_due_at`, `decided_by`, `decision_reason`, `created_at`, `decided_at` | 상태 pending/approved/rejected/expired/owner_confirmed; Preview `change_mode`는 서버 계산값이며 저장 컬럼이 아님; 개인 전용 자료는 입력의 `owner_confirmation=true`와 owner 확인으로 owner_confirmed 처리하고 독립 승인자를 두지 않으며 `decided_by`는 null; 그 밖의 상향은 즉시 강화 후 독립 사후 승인, 하향은 독립 승인 전 기존 정책 유지; 24시간 경과 시 높은 정책 유지 및 재알림; 요청자 자기 승인을 금지; resource 참조는 다형성이므로 자원 존재·소유자 일치는 서비스와 같은 TX에서 확인 |
| `classification_audit_events` | `id`, `resource_type`, `resource_id`, `actor_user_id`, `request_id`, `event_type`, `policy_version`, `before_policy` JSONB, `after_policy` JSONB, 사유, `created_at`, `expires_at` | 추가 전용; 정책 변경과 같은 TX에서 기록; `resource_type=company_pc_input_source`의 지정·철회·기본값 변경은 불투명 designation ID와 전후 정책 값만 기록; owner 본인 확인은 `event_type=owner_confirmed`와 owner actor로 독립 승인과 구분; 180일 뒤 파기; 제목·본문·파일명·경로·기기 ID·자격 증명·보호 값 미저장. 탈퇴 시 사용자 접근은 즉시 회수하고 유효한 감사 기록은 만료까지 보존 |

일반 source의 자동 수집 기본 등급은 `classification_source_defaults`에서 관리한다. 회사에 지정한 개인 PC 입력 출처는 지정 관계 안에 별도 회사별 기본값을 둔다. 기존 generic company default를 새 지정으로 자동 복사·승계하지 않는다. 기본값 미설정·기존 데이터의 등급 미확정은 `unconfirmed` L2로 판정하고 확인 전 외부 AI·전달을 차단한다. 기본값 변경은 새 수집물에만 적용한다. 문서·보고서 파생물은 실제 입력 중 최고 등급과 모든 열람 제한을 상속한다. 단독 열람자가 다른 입력끼리는 결합할 수 없다. 새 원본 버전은 현재 정책을 상속한다.

모든 정책 변경은 `expected_policy_version`과 멱등성을 확인하고 정책·감사·요청 상태 및 필요한 재평가 Job을 일관된 TX로 확정한다. 오래된 버전·중복 결정은 충돌 처리한다. 재평가 중이거나 정책을 판정할 수 없는 파생물은 접근을 차단한다. 기존 개인·회사·독립 조직 소유권 계약은 [§13](#13-회사-소유권구조화-보고서-추가-계약)을 따른다.

개인 전용 여부는 서버가 불변 생성 `work_context`, owner 일치, 활성 제3자 공유 여부 및 연결된 실행·입력 이력을 종합해 판정한다. 새 자료의 맥락은 생성 run에서 고정한다. 기존 자료는 원본 보존 context를 우선하고, 없으면 연결 input·run·generation snapshot·report source 이력을 모두 대조한다. 하나라도 team/company/타인 소유/불명확이거나 context가 누락·모순되면 개인 전용으로 인정하지 않는다. 팀 가입으로 context를 추론하지 않는다. 개인 전용 owner 확인은 자기 분류 등급만 변경하며 상속 제한·기존 grant·보고서 완료·승인 상태를 변경하지 않는다. 공유된 개인 자료는 자료 자체에 귀속된 기존 독립 검토 배정만 재사용하며, 요청·결정 시점 모두 활성 계정·기존 열람 권한·독립성을 확인한다. 연결 보고서의 검토자를 원본 자료에 승격하지 않는다. 배정 변경·후보 모호·자원 연결 근거 부족은 `change_mode=unavailable`로 하향을 차단한다. grant나 승인 배정으로 새 본문 grant를 만들지 않는다. `owner_confirmation`과 `change_mode`는 API 계약이며 새 `approver_user_id` 컬럼은 추가하지 않는다.

## 버전 이력

| 버전   | 날짜       | 변경 내용                                                               |
| ------ | ---------- | ----------------------------------------------------------------------- |
| 1.26 | 2026-12-24 | 회사 테이블 이동 링크 복구 및 참조 버전 정정 |
| 1.25 | 2026-12-21 | 실행별 슬롯, 회사 PC 출처와 정책 버전, 회사 입력 참조, 재개·분류·발송·문의·양식·삭제 컬럼 및 0047·0048 롤백 조건 반영 |
| 1.24 | 2026-12-19 | 회사별 개인 PC 출처 binding/default, command 권한 snapshot 및 최소 감사 계약 추가 |
| 1.23 | 2026-12-18 | 입력 후보 역할 집합 교체·input_collection 보완 대기와 공통 준비 게이트 무결성 추가 |
| 1.22 | 2026-12-18 | 예약 회차 설정 snapshot과 입력 역할·회사 라이브러리 원본 관계 추가 |
| 1.21 | 2026-12-18 | 보고서 Revision·배정 검토자·WARN 집합에 결속된 민감 경고 확인 기록 추가 |
| 1.20 | 2026-12-17 | 백업 패키지 참조의 최종 재인가·임시 객체 정리 경계 명시 |
| 1.19 | 2026-12-17 | 기존 job_attempts 회사 비용 귀속·예약 원장을 공용 예산 정책에 연결 |
| 1.18 | 2026-12-17 | 개인 전용 등급 owner 확인 상태와 불변 맥락 판정 기준 추가 |
| 1.17 | 2026-12-16 | 보고서·회사 물리 delta를 기존 ERD에 통합; 분류 정책 데이터 추가 |
| 1.16 | 2026-12-16 | 문서 기밀 등급의 정책·요청·감사 데이터와 상속·보존 제약 추가 |
| 1.15 | 2026-12-14 | 보고서·회사 계약 확장과 정식 계약 경로 연결 |
| 1.14   | 2026-12-03 | 고유 닉네임과 고객 문의·답변의 소유·보존 기준 추가                      |
| 1.13   | 2026-12-02 | 양식 원본 관계, 소유 범위별 버전 유일 제약과 공용 원본 보존 기준 추가   |
| 1.12   | 2026-12-01 | 동일 이메일의 별도 계정과 운영 조회 제한 명시                           |
| 1.11   | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신                                  |
| 1.10   | 2026-12-01 | 개인 AI 사용량·팀 저장량 계약 분리 및 USD 표시                          |
| 1.9    | 2026-11-30 | 원본 문서의 마지막 추적 검사 성공 시각과 제한 사유 산출 기준 추가       |
| 1.8    | 2026-11-30 | 운영 권한·감사와 사용량 귀속 ERD를 분리하고 FK 없는 삭제 작업 연결 제거 |
| 1.7    | 2026-11-30 | 마지막 관리자 탈퇴·팀 삭제 작업·사용량 귀속 상태 추가                   |
| 1.6    | 2026-11-30 | 운영 권한·감사, 팀 제거 상태와 사용량 귀속 제약 확정                    |
| 1.5 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준                                             |
