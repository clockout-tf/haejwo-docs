# 해줘 상태 전이 다이어그램

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.25 |
| 갱신일 | 2026-12-24 |
| 책임 | 상태·전이·경합·실행권·복구 규칙 |
| 기준 | [상세 기능 명세 v3.30](feature-specification.md), [유스케이스 v2.24](use-cases.md), [시스템 구조도 v2.36](system-architecture.md), [ERD v1.26](erd.md), [API v1.40](api.md), [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md), [ADR-029](adr/ADR-029.md) |
| 상태 | 현행 설계 기준 |

---

**목차**

- [1. 상태 관리 단위](#1-상태-관리-단위)
- [2. 업무 시작과 예약 회차](#2-업무-시작과-예약-회차)
- [3. 승인 전 업무 실행](#3-승인-전-업무-실행)
  - [3.1 초안 생성과 최초 검수](#31-초안-생성과-최초-검수)
  - [3.2 보고서 수정과 승인](#32-보고서-수정과-승인)
  - [3.3 오류 해결과 업무 종료](#33-오류-해결과-업무-종료)
- [4. 자료 확보·녹음·AI 처리](#4-자료-확보녹음ai-처리)
- [5. 편집과 승인 경합](#5-편집과-승인-경합)
- [6. Job 전달과 Worker 실행권](#6-job-전달과-worker-실행권)
  - [6.1 실행과 자동 재시도](#61-실행과-자동-재시도)
  - [6.2 실행 중단과 복구](#62-실행-중단과-복구)
  - [6.3 외부 처리 결과 불명확](#63-외부-처리-결과-불명확)
- [7. 승인본 발송·저장·수신 확인](#7-승인본-발송저장수신-확인)
- [8. 증빙과 요청·알림](#8-증빙과-요청알림)
  - [8.1 증빙 판정](#81-증빙-판정)
  - [8.2 사용자 요청 (`requests`)](#82-사용자-요청-requests)
  - [8.3 채널별 알림 전송 (`notification_deliveries`)](#83-채널별-알림-전송-notification_deliveries)
  - [8.4 사용자 확인 기록 (`confirmation_records`)](#84-사용자-확인-기록-confirmation_records)
- [9. 백업·만료·삭제·연동](#9-백업만료삭제연동)
- [10. 상태 전달과 확정 정책](#10-상태-전달과-확정-정책)
  - [서비스 운영 권한 및 팀 관리 상태](#서비스-운영-권한-및-팀-관리-상태)
- [11. 추적 관계](#11-추적-관계)
- [12. 구조화 보고서·회사 소유권 확장 전이](#12-구조화-보고서회사-소유권-확장-전이)
- [12.1 추가 상태 전이 규칙](#121-추가-상태-전이-규칙)
- [13. 문서 기밀 등급과 정책 승인](#13-문서-기밀-등급과-정책-승인)

## 1. 상태 관리 단위

보고서가 승인된 뒤에도 발송·저장·수신 확인·증빙은 진행될 수 있다. 따라서 업무 하나에 단일 상태를 부여하지 않고 아래 단위별로 상태를 관리한다.

| 상태를 관리하는 대상 | 담당 모듈 | ERD 테이블 | 상태 관리 컬럼 및 판단 기준 |
|---|---|---|---|
| 정기 보고의 개별 예약 회차 | workflow | `schedule_occurrences` | `status`: 회차 상태 |
| 승인 전 보고서 작성 실행(최초·새 버전·복원) | workflow | `workflow_runs` | - `status`: 작성 실행 상태<br>- `blocked_stage`: 해결이 필요한 단계<br>- `input_selection_closed_at`, `selection_finalized_at`: 입력 선택 종료·탐색 확정<br>- `generation_input_snapshot`: 생성 입력 고정 기록 |
| 활성 업무 슬롯 | workflow | `active_slots` | `owner_id`는 실행 사용자, `run_id`는 슬롯을 보유한 실행을 식별한다. |
| 선택된 개별 입력 자료 | document | `input_items` | `status`: 자료 확보 상태<br>- `error_info`: 실패 계약<br>- `excluded_at`, `excluded_by`: 사용자 제외 기록 |
| 녹음 1회 | transcription | `recordings` | `status`: 녹음·전송·복구 상태 |
| 개별 전사 작업 | transcription | `transcripts` | `status`: 전사 처리 상태 |
| AI 검수 1회 | report | `report_checks` | - `status`: 검수 처리 상태<br>- `kind`: 최초 검수·재검수 구분 |
| 보고서 임시 편집 세션 | report | `edit_sessions` | - `status`: 편집 세션 상태<br>- `dirty`: 미확정 변경 존재 여부<br>- `last_heartbeat_at`: 편집 신호의 유효 여부 판단<br>- `expires_at`: 임시 저장 만료 시각 |
| 보고서의 최신 정식 버전 | report | `reports` | `latest_revision_id`: 최신 유효 정식 버전 참조 |
| 특정 버전의 검토 요청 | review | `review_requests` | `status`: 검토 요청 상태 |
| 서버 실행 작업(Job) 1개 | workflow | `jobs` | - `status`: 작업 실행 상태<br>- `lease_owner`: 실행권 보유 Worker<br>- `lease_until`: 실행권 만료 시각<br>- `lease_epoch`: 실행권 세대 번호<br>- `error_info`: 공통 오류 및 외부 결과 확실성 |
| 개별 Job 실행 시도 | workflow | `job_attempts` | `outcome`: 개별 시도의 처리 결과 |
| 메일 1건 | delivery | `delivery_messages` | `status`: 메일 발송 상태 |
| 수신 대상의 서비스 접근 | delivery | `delivery_recipients` | - `access_state`: 수신 대상의 접근 상태<br>- `user_id_at_delivery`: 전달 당시 가입 사용자 참조<br>- `expires_at`: 접근 만료 시각 |
| 수신자의 열람·명시 확인 | delivery | `receipts` | - `viewed_at`: 열람 시각<br>- `confirmed_at`: 명시 확인 시각 |
| 외부 저장 목적지별 작업 | delivery | `storage_tasks` | `status`: 목적지별 저장 상태 |
| 외부 저장의 개별 파일 | delivery | `storage_items` | `status`: 파일별 저장 상태 |
| 특정 PC 기기에 대한 읽기·쓰기 등 명령 | workflow | `pc_commands` | `status`: PC 명령 처리 상태 |
| 승인 버전의 후속 업무 증빙 조건 | evidence | `evidence_tasks` | `status`: 증빙 검증·판정 상태 |
| 사용자별 미완료 요청 | reminder | `requests` | `status`: 요청 완료·종료 상태<br>- `warning_kind`: PDF/복구 경고 구분 |
| 채널별 알림 전송 | reminder | `notification_deliveries` | `status`: 알림 전송 상태 |
| 사용자별 알림 확인·평가 분류 | reminder | `confirmation_records` | `classification`: 확인 및 평가 제외 분류<br>- `confirmed_at`, `confirmation_kind`: 일반 확인 또는 완료 행동 |
| 논리적 파일 참조의 접근·삭제 상태 | 각 소유 모듈 | `file_refs` | - `access_state`: 접근·삭제 상태<br>- `expires_at`: 참조 만료 시각 |
| 삭제 작업 | lifecycle | `deletion_tasks` | `status`: 삭제 작업 상태 |
| 외부 백업 확인 | lifecycle | `backup_checks` | - `pdf_presence`: PDF 존재<br>- `byte_match`: 파일 바이트 일치<br>- `json_presence`: JSON 존재<br>- `manifest_presence`: 서명된 백업 목록 존재<br>- `integrity`: 무결성<br>- `restorability`: 복원 가능 여부 |
| 외부 연결 | auth | `integrations` | `status`: 외부 연결 상태 |
| 사용자 계정 | auth | `users` | `status`: 계정 상태 |
| PDF 단독 보존 선택 | lifecycle | `backup_preservation_choices` | `choice`, `chosen_at`: 대상 버전의 복구 경고 종료 근거 |
| 수신자의 업무별 알림 간격 | reminder | `workflow_notification_preferences` | `interval_min`: 본인 업무별 설정, 없으면 개인 기본값 |

**별도 상태 코드가 없는 관리 기준**

- `active_slots`의 기본 키는 `(owner_id, run_id)`다. 한 실행은 슬롯을 최대 하나 보유한다. 사용자는 여러 수동 업무를 동시에 진행할 수 있다. 사용자당 LLM 동시 실행은 1개로 제한한다.
- 최신 정식 버전(`reports`): `latest_revision_id`가 비어 있으면 최신본 없음이다. 이전 버전을 자동으로 지정하지 않는다.
- 수신 확인(`receipts`): `confirmed_at`이 비어 있으면 미확인, 기록되어 있으면 명시 확인 완료다. `viewed_at`에 열람 시각이 기록되어도 명시 확인으로 처리하지 않는다. 전달 당시 가입 및 현재 접근 권한을 별도로 검사한다.
- 개별 실행 시도와 외부 백업 확인은 각각 `outcome`과 여섯 확인 컬럼을 사용한다. 실행 중인 시도의 `outcome`은 비어 있을 수 있으며, 백업의 PDF 존재·바이트 일치·복원 가능 여부는 각각 판단한다.
- 편집 신호가 만료되어도 `dirty`가 나타내는 미확정 변경은 자동으로 없어지지 않는다. Job의 실행권은 활성 업무 슬롯과 별개로 관리한다.

표의 컬럼은 [ERD v1.26](erd.md)의 정의를 참조한다. 상태 변경 번호(`users.state_version`)는 화면 갱신용 번호다(10절).

- 상태를 변경할 때 서버는 권한, 현재 상태, 대상 버전, 만료 여부와 중복 요청 키를 검사한다. 다른 상태도 함께 변경해야 한다면 같은 DB 트랜잭션에서 확정하거나 Job으로 후속 처리한다. 그림은 핵심 전이를 표시하며, 그림에 생략된 예외 전이는 각 절의 표를 따른다. 한글 상태명은 읽기 위한 명칭이다.
- 영문 상태 코드는 해당 상태 관리 단위 안에서 해석하며 DB·API·클래스 설계에서 공유한다. 예를 들어 Job의 `pending`은 실행 대기, 검토 요청의 `pending`은 독립 검토 대기다.

서비스 운영 권한 및 팀 멤버십의 상세 전이는 [서비스 운영 권한 및 팀 관리 상태](#서비스-운영-권한-및-팀-관리-상태)를 따른다.

## 2. 업무 시작과 예약 회차

```mermaid
stateDiagram-v2
    state "예약됨" as scheduled
    state "실행 순서 대기" as queued
    state "업무 시작됨" as started
    state "예약 취소" as cancelled
    [*] --> scheduled
    scheduled --> queued: 예정 시각 도달
    queued --> started: 슬롯 확보
    scheduled --> cancelled: 미실행 취소
    queued --> cancelled: 미실행 취소
    started --> [*]
    cancelled --> [*]
```

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 예약됨<br>`scheduled` | 일정의 예정 회차 등록 |
| 예약됨<br>`scheduled` | 실행 순서 대기<br>`queued` | Beat의 실행 요청을 Worker가 처리 |
| 실행 순서 대기<br>`queued` | 업무 시작됨<br>`started` | 실행 가능 순서 도달 및 슬롯 확보 |
| - 예약됨<br>- 실행 순서 대기 | 예약 취소<br>`cancelled` | 미실행 회차 취소 또는 명시 종료의 취소 범위 |

**예약 및 즉시 실행**

- 일정 ID와 예정 UTC 시각의 조합으로 회차 중복을 막는다. 예약은 예정 시각순, 동률은 등록순으로 대기한다.
- 회차가 생성될 때 schedule version, template ID·definition digest, 범위, 입력 출처와 역할별 검색 매핑을 `settings_snapshot`으로 고정한다. 이 snapshot은 권한을 부여하지 않으며, 회차 시작·각 수집·계산·외부 효과 시 현재 권한·기밀 정책을 검사한다.
- 회차 시작 시 예약 회차와 업무·작성 실행의 연결, 고정 설정 복사, 자료 확보 Job 등록을 함께 저장한다. 원래 보고 기간은 유지한다. Beat 자체가 업무를 확정하지 않는다. 필수 자료가 준비되지 않으면 같은 회차의 Run을 해결 대기시켜 보완·재접속 후 이어서 실행한다.
- 같은 실행 키로 수동 업무를 중복 생성하지 않는다. 다른 업무가 슬롯을 보유해도 새 수동 업무를 시작할 수 있다. 단, 대기 실행이나 실행 가능한 예약 회차가 있으면 `ACTIVE_SLOT_BUSY`를 반환한다. 거절된 요청은 대기열에 추가하지 않는다.
- 사용 중인 슬롯이 하나라도 있으면 예약 회차는 `queued`를 유지한다. 슬롯이 모두 해제되면 예약 예정 시각과 수정 재개 대기 시각을 비교한다. 시각이 같으면 등록 순서를 따른다. 서버는 사용자 행을 잠근 뒤 대기 대상을 선택하고 슬롯을 확보한다.
- 사용자가 일정 양식 변경 시 미실행 회차에도 적용할지 선택한다. 동의하면 일정과 대상 회차를 잠그고 scheduled·queued인 회차의 양식 override만 갱신한다. 시작과 경합하면 같은 잠금에서 상태를 재검사하며 이미 started인 회차는 갱신하지 않는다. 새 양식의 활성 상태·소유권·원본 접근과 고정된 역할 매핑 호환성을 확정 직전에 재검사한다. 예약 양식과 회차 변경은 같은 트랜잭션에서 확정한다. 기존 기간·순서·일정 버전과 나머지 설정은 보존한다. 매핑이 호환되지 않으면 해당 회차를 재선택 대기로 둔다.
- 일정 행 잠금 아래 실행 설정을 확정한다. 이미 시작된 업무의 설정은 바꾸지 않는다. DST 중복 현지 시각은 첫 시각에 1회, 누락 시각은 이후 최초 유효 시각에 실행한다. IANA/UTC·말일·공휴일·원래 회차 기간을 유지한다.

미실행 예약을 취소해도 이미 승인된 보고서의 전달 작업은 취소하지 않는다.

## 3. 승인 전 업무 실행

`workflow_runs`는 승인 전 작성 실행 한 번을 관리한다. 최초 작성과 새 버전 작성·복원은 같은 업무 안에서도 별개의 실행이다.

그림의 시작과 종료는 각 절에서 설명하는 구간의 경계다. 업무를 명시적으로 종료한 상태는 `ended`다.

### 3.1 초안 생성과 최초 검수

```mermaid
stateDiagram-v2
    direction TB

    state "시작" as start
    state "입력 자료 확보 중" as collecting
    state "입력 보완 대기" as blocked
    state "AI 초안 생성 중" as generating
    state "최초 AI 검수 중" as checking
    state "종료" as finish

    [*] --> start
    start --> collecting
    collecting --> blocked: 필수 자료 부족
    blocked --> collecting: 자료 보완
    collecting --> generating: 입력 검증 완료
    generating --> checking: 초안 저장
    checking --> finish: 최초 검수 완료
    finish --> [*]
```

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 입력 자료 확보 중<br>`collecting` | 수동 업무 시작 시 실행 생성과 슬롯 확보를 함께 처리한다. `waiting_slot`을 거치지 않는다. |
| 없음 | 입력 자료 확보 중<br>`collecting` | 예약 회차가 실행 순서에 도달하고 슬롯을 확보하면 첫 실행을 생성한다. |
| 입력 자료 확보 중<br>`collecting` | 해결 대기<br>`blocked` | 자동 탐색 후 필수 역할 누락·모호 후보 또는 미검증 데이터셋. `blocked_stage=input_collection`; snapshot·생성 Job·계산·AI 호출 없음 |
| 해결 대기<br>`blocked` | 입력 자료 확보 중<br>`collecting` | 현재 쓰기 권한자의 PATCH 역할 집합 교체. 기존 후보 행을 유지하고 선택 종료·확정 시각만 초기화. `completeInputSelection`을 명시 호출해야 함 |
| 입력 자료 확보 중<br>`collecting` | AI 초안 생성 중<br>`generating` | `completeInputSelection`의 공통 준비 게이트 통과: 모든 필수 역할, 유효 입력 1개 이상, 현재 권한. 역할 없는 기존 양식은 기존 전체 입력 준비 |
| AI 초안 생성 중<br>`generating` | 최초 AI 검수 중<br>`checking` | 유효 JSON 초안의 정식 저장 |

**처리 기준**

- `active_slots`에서 실행당 한 행을 확보하고 양식·기간·입력 방식과 실행 설정을 고정한다.
- 입력 선택 종료와 자동 탐색·실제 수집 목록을 확정한다. 역할이 정의된 양식은 모든 필수 역할의 허용 형식·schema·열·key 검증을 통과한 유효 자료와 Run 전체 유효 입력 1개 이상을 요구한다. declarative·domain 모두 같은 역할에는 파일을 최대 하나 연결하고 고정 데이터셋 검증을 통과해야 한다. 선택 역할의 부재·실패·제외는 필수 역할이 준비된 경우 `input_ready`를 false로 만들지 않는다. 역할이 없는 기존 양식은 비제외 전체 선택 입력 확보·추출·전사 완료 규칙을 유지한다.
- 자동 후보가 모호하거나 필수 역할이 누락된 예약/수동/자동 실행은 `status=blocked`, `blocked_stage=input_collection`, `input_ready=false`로 지속 보관한다. 이때 생성 snapshot·Job·계산·AI 호출은 없다. 역할 없는 legacy 양식은 기존 준비 규칙을 사용한다. AI 추정만으로 승인·발송을 차단하지 않는다.
- `PATCH /runs/{run_id}/inputs/role-selection`은 동일 Run의 기존 InputItem 집합만 원자 교체한다. 빠진 ID는 `role_id`만 해제하고 행·근거·source 관계를 보존한다. 비종료 수집/`input_collection` 대기에서 생성 snapshot 전에만 허용하며, 실제 변경은 `state_version`을 한 번 올린다. 선택 종료·확정 시각을 초기화하되 후보를 삭제하거나 새 탐색을 예약하지 않는다.
- 보완 뒤 `completeInputSelection`을 명시 호출한다. 입력 선택 재개 시 저장된 후보를 재사용하며 진행 중인 수집이 없으면 재탐색하지 않는다. Run, 영향받는 입력, current authority/source access, expected state version을 잠금 경계에서 재검사하고 모든 required roles와 전체 valid-input 조건을 충족할 때만 생성 Job을 한 번 등록한다. source 권한은 수집 후와 snapshot 직전에도 재검사한다. 성공 생성은 재생성하지 않는다.
- 수집 또는 전사가 진행 중이면 생성하지 않는다. 실제 실패는 해결 대기, 선택 방식의 자료 0건은 범위 변경 또는 추가 요청이다.
- 초안은 정식 Revision으로 저장하고 최초 검수 Job을 별도로 등록한다. 최초 검수 실패로 성공한 생성 결과를 지우거나 다시 생성하지 않는다.

### 3.2 보고서 수정과 승인

```mermaid
stateDiagram-v2
    direction TB

    state "시작" as start
    state "보고서 수정 중" as editing
    state "독립 검토 대기" as review_pending
    state "개인 완료" as finalized
    state "승인 확정" as approved
    state "종료" as finish

    [*] --> start
    start --> editing
    editing --> finalized: 개인 완료
    editing --> review_pending: 검토 요청
    review_pending --> editing: 반려
    review_pending --> approved: 승인
    finalized --> finish
    approved --> finish
    finish --> [*]
```

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 최초 AI 검수 중 | 작성자 수정 단계<br>`editing` | 최초 검수 완료 |
| 최초 AI 검수 중 | 독립 검토 대기<br>`review_pending` | 예약 검수 완료 및 자동 검토 요청 |
| 활성 업무 슬롯 대기 | 작성자 수정 단계<br>`editing` | 새 버전 작성·복원 슬롯 확보 |
| 작성자 수정 단계<br>`editing` | 개인 완료<br>`finalized` | `private_finalize`인 개인 업무에서 작성자가 최신 버전을 확정한다. 필수 항목과 슬롯을 확인하고 미저장 변경이 없어야 한다. |
| 작성자 수정 단계<br>`editing` | 독립 검토 대기<br>`review_pending` | 작성자 검토 요청 |
| 독립 검토 대기<br>`review_pending` | 작성자 수정 단계<br>`editing` | 반려 또는 새 정식 버전 확정 |
| 독립 검토 대기<br>`review_pending` | 승인 확정<br>`approved` | 승인 조건 충족 및 DB 저장 성공 |

**수정 및 승인**

- 실제 제목·본문·승인 대상이 변경되면 새 정식 Revision을 저장한다. 최초 검수 또는 필요한 재검수 결과를 해당 버전에 연결한다.
- 최신 정식 버전 대상으로 열린 검토 요청은 한 건만 유지한다. 정기 실행은 검수 완료 후 전달 준비와 결재자 설정이 유효할 때 자동 검토를 요청한다.
- 승인 스냅샷, 발송·저장 Job 등록, 검토 결정, 실행 상태의 승인 확정 및 슬롯 해제를 같은 트랜잭션에서 저장한다. 승인 자체로 새 Revision을 생성하지 않는다.
- `approved`는 해당 작성 실행의 승인 확정이다. 메일 접수·저장 성공·증빙 충족을 뜻하지 않는다. 다음 버전의 작성 실행은 새 슬롯을 확보한다. 기존 승인본과 후속 Job은 유지한다.

### 3.3 오류 해결과 업무 종료

정상 흐름에서 벗어나면 실패한 단계를 기록한다. `blocked`는 입력 보완, 처리 실패, 담당자 부재 등으로 진행을 멈춘 상태다. 역할 후보가 모호하거나 필수 역할 데이터셋 검증 전이면 `blocked_stage=input_collection`이다. 선택 역할 실패·부재·제외는 상태에 표시하되 준비된 필수 역할의 생성 대기를 만들지 않는다. 명시 제외 또는 보완 후 변경 범위를 다시 검사한다.

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 입력 자료 확보 중<br>`collecting` | 해결 대기<br>`blocked` | 필수 역할 자료 실패·누락·모호 후보·미검증 데이터셋, 역할이 없는 기존 양식의 선택 자료 실패, 또는 유효 입력이 없는 경우 |
| AI 초안 생성 중<br>`generating` | 해결 대기<br>`blocked` | 생성 실패 |
| 최초 AI 검수 중<br>`checking` | 해결 대기<br>`blocked` | 최초 검수 실패 |
| 작성자 수정 단계<br>`editing` | 해결 대기<br>`blocked` | 편집 단계에 필요한 처리 실패 |
| 해결 대기<br>`blocked` | 입력 자료 확보 중<br>`collecting` | `blocked_stage=input_collection`인 Run의 현재 쓰기 권한자 역할 집합 보완 PATCH. 입력 집합 변경 없으면 no-op으로 state_version을 올리지 않는다. 보완 뒤 입력 선택 완료가 다시 필요 |
| 해결 대기<br>`blocked` | AI 초안 생성 중<br>`generating` | 생성 단계 복구 |
| 해결 대기<br>`blocked` | 최초 AI 검수 중<br>`checking` | 검수 단계 복구 |
| 해결 대기<br>`blocked` | 작성자 수정 단계<br>`editing` | 편집 단계 복구 |
| `waiting_slot`, `collecting`, `editing`, `review_pending`, `blocked` | 명시 종료<br>`ended` | 사용자가 종료를 확정하고 아래의 작업 상태 검사를 통과한다. |

**복구 및 종료**

- 차단 시 실패 단계(`blocked_stage`)와 원인을 저장한다. 복구 명령은 실패한 단계만 재개한다. 재확보 또는 명시 제외 후 전체 준비 조건을 재검사한다.
- 서버는 `approved`, `finalized`, `ended` 상태의 실행을 다시 종료하지 않는다.
- 실행이 `generating` 또는 `checking`이면 종료 요청에 HTTP 409(`INVALID_STATE`)를 반환한다. 전사(`transcribe`), 생성(`generate_report`), 검수(`check_report`) 작업 중 하나라도 `pending` 또는 `running`이면 같은 오류를 반환한다. 실행 상태와 슬롯은 유지한다.
- 종료가 확정되면 해당 실행의 슬롯만 해제한다. 취소할 수 있는 미처리 작업을 취소하고 지연된 결과의 반영을 차단한다. 결과가 불명확한 외부 작업의 기록은 대조를 위해 보존한다. 다른 실행과 기존 승인 이력은 유지한다.
- `waiting_slot`과 승인 선행에 따른 편집의 `awaiting_choice`는 슬롯을 보유하지 않는다. 업무 기록 조회와 타인의 보고서 검토는 슬롯과 무관하다.

참조: BR-02~04, BR-07~08, AT-05/06/10/30.

## 4. 자료 확보·녹음·AI 처리

```mermaid
stateDiagram-v2
    state "입력 대상으로 선택됨" as selected
    state "자료 확보 중" as acquiring
    state "유효 입력 확보" as valid
    state "자료 확보 실패" as failed
    state "입력 대상 제외" as excluded
    [*] --> selected
    selected --> acquiring
    acquiring --> valid: 본문 또는 전사 검증 성공
    acquiring --> failed: 실제 확보 오류
    failed --> acquiring: 재확보
    selected --> excluded: 제외
    failed --> excluded: 제외 선택
    valid --> excluded: 제외 선택
```

**개별 입력 자료** (`input_items`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 입력 대상으로 선택됨<br>`selected` | 실제 입력 대상 선택 |
| 입력 대상으로 선택됨<br>`selected` | 자료 확보 중<br>`acquiring` | 자료 확보 시작 |
| 자료 확보 중<br>`acquiring` | 유효 입력 확보<br>`valid` | 본문 또는 전사 검증 성공 |
| 자료 확보 중<br>`acquiring` | 자료 확보 실패<br>`failed` | 접근·업로드·수집·추출·제한 오류 |
| 자료 확보 실패<br>`failed` | 자료 확보 중<br>`acquiring` | 재확보 |
| - 입력 대상으로 선택됨<br>- 자료 확보 실패<br>- 유효 입력 확보 | 입력 대상 제외<br>`excluded` | 사용자가 제외 선택 |

실제 실패 코드를 기록한다. 검색 결과 0건만으로 실패한 자료 기록을 임의 생성하지 않는다.

입력 역할은 실행에 고정된 양식 버전의 정의를 따른다. 필수/선택 여부는 그 양식 버전 작성자만 정하며, 계산 필수 역할은 선택으로 만들 수 없다. 자동 수집은 초기 설정의 역할별 source·title query에서 허용 형식/열까지 유효한 후보 하나만 자동 연결한다. 후보가 없거나 여러 개면 사용자 입력 해결을 기다리고 AI가 배정하지 않는다. 직접 입력과 회사 라이브러리 입력은 사용자가 role_id를 지정한다.

선택 누락은 화면에 표시하고 계산을 계속할 수 있다. 필수 누락은 같은 Run/예약 회차를 `blocked` 입력 준비 상태로 두고 알림·보완·재접속 후 재개하며 성공한 수집·계산 단계를 중복 실행하지 않는다. PC가 오프라인이면 다른 출처는 수집할 수 있지만 필수 PC 역할은 브라우저 재접속까지 대기한다. 예약은 녹음을 시작하지 않으며 녹음/전사는 계산 필수 자료를 대체하지 않는다.

같은 Run에서 확보한 원본 바이트 SHA-256이 같으면 계산에서 한 번만 반영하고 input/source/owner/permission/evidence 참조는 각각 보존한다. 별도 파일의 겹친 레코드는 고정 업무 키와 계산 규칙으로 중복 제거하며, 해결할 키가 없거나 결과가 모호하면 계산과 초안 생성을 보류한다. 물리 blob 중복 제거와 owner별 논리 저장량은 별개다.

**녹음** (`recordings`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 녹음 중<br>`recording` | 사용자가 녹음 시작 |
| 녹음 중<br>`recording` | 전송 마무리 중<br>`uploading` | 녹음 종료 및 전송 처리 |
| 전송 마무리 중<br>`uploading` | 전사 가능 음성 확보<br>`ready` | 서버 수신 및 음성 확보 |
| 녹음·전송 중 | 녹음 중단<br>`interrupted` | 연결 단절 또는 비정상 종료 |
| 녹음 중단<br>`interrupted` | - 전송 마무리 중<br>`uploading`<br>- 전사 가능 음성 확보<br>`ready` | 저장 조각 확인 후 복구(누락 표시) |
| 처리 중 | 녹음 처리 실패<br>`failed` | 녹음·저장·복구 오류 |
| 진행 중 | 녹음 취소<br>`cancelled` | 사용자가 명시 중단 |

**전사** (`transcripts`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 전사 대기<br>`pending` | 전사 작업 등록 |
| 전사 대기<br>`pending` | 전사 중<br>`processing` | 전사 시작 |
| 전사 중<br>`processing` | 전사 결과 확보<br>`ready` | 전사 성공 |
| 전사 중<br>`processing` | 전사 실패<br>`failed` | 전사 오류 |

- 전사 실패는 실패한 전사 단계만 재시도한다. `failed` → `pending`은 안전한 재시도 또는 사용자 재개 요청을 검증한 경우에만 허용한다. 녹음 `failed` → `uploading`/`ready`는 실제 저장된 구간을 복구할 수 있을 때만 가능하며, 불가능하면 새 녹음을 시작한다.
- 녹음 바이트가 준비되어도 전사가 성공하기 전에는 해당 입력을 valid로 바꾸지 않는다. 단어집 버전, 원문, 자동 보정 결과, 발화 시간 구간을 보존한다. 전사 결과는 읽기 전용이며 작성자는 보고서에서 오류를 수정한다.

**AI 검수** (`report_checks`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 검수 대기<br>`pending` | 최초 검수 또는 재검수 등록 |
| 검수 대기<br>`pending` | 검수 중<br>`running` | 검수 시작 |
| 검수 중<br>`running` | 검수 완료<br>`succeeded` | 검수 결과 확정 |
| 검수 중<br>`running` | 검수 실패<br>`failed` | 검수 오류 |
| 검수 중<br>`running` | 검수 일시 중단<br>`paused` | 관련 편집 처리 일시 중단 |
| 검수 중<br>`running` | 검수 취소<br>`cancelled` | 관련 처리 종료 |

- 최초 검수와 수정 후 재검수는 `kind`로 구분한다. `failed` → `pending`은 실패한 검수 단계의 안전한 복구, `paused` → `pending`은 작성자 계속 선택 및 슬롯 확보 후 재개에만 허용한다.
- `paused` → `cancelled`는 명시 중단이며 성공한 초안은 다시 생성하지 않는다. 중단된 작업은 사용자 선택과 실행권의 유효성을 확인한 뒤에만 결과를 반영한다.

**생성 진입 조건**

- `input_items.valid`는 개별 문서 추출 또는 개별 전사 성공을 나타낸다. 선택 종료와 자동 탐색 확정 후 제외하지 않은 모든 입력이 valid이고 유효 입력이 1개 이상일 때만 `generating`으로 전이한다.
- 작성 실행을 잠그고 목록·버전·양식·모델·프롬프트·단어집을 고정하며 생성 Job을 중복 등록하지 않는다. 범위 수정은 생성 확정 전에만 가능하다.
- AI 초안은 담당자·기한·증빙 조건 등 미확정 값과 후보·근거를 허용하며 UUID·날짜·사실을 지어내지 않는다. 작성자가 선택하고 서버가 가입·권한·형식을 검증한다. 양식 필수 항목 또는 실제 후속 실행의 필수 정보가 미확정이면 승인만 차단한다. 선택 정보는 강제하지 않는다.
- 즉시·예약 실행에 고정된 양식 ID를 생성·출력·재시도에 사용한다. MD·DOCX 읽기나 무결성 확인에 실패하면 해당 단계의 실패·해결 대기 경로로 들어간다. 안전하게 재시도할 때도 같은 버전을 사용한다. 검증된 생성 후보와 승인 가능한 확정 데이터는 구분한다.

**입력 및 처리 한도**

- 녹음 조각은 5초 단위로 저장한다. 회당 120분, 브라우저 256 MiB와 실제 허용량 중 낮은 값을 적용한다. 서버 수신이 확인된 조각만 로컬 사본을 정리한다.
- 조각은 순서와 컨테이너 정보를 이용해 복구하며 각각을 독립 재생 파일로 간주하지 않는다. STT·문서 변환은 장시간 CPU 작업으로 분류한다.
- 파일당 50 MB, 보고서당 20개, 사용자당 논리 참조 합 2 GiB. 동일 바이트 독립 참조별 계량, 기존 참조 재사용은 재계량하지 않는다. 용량 예약·확정·실패 해제는 원자적 처리한다. 업로드와 AI 입력·출력 한도는 별개다.
- BM25 입력 축소 후 주요 근거가 누락되면 ADR-004에 따라 전체 유효 본문으로 복귀한다. 호출 전과 복귀 후 실제 모델의 컨텍스트·출력 한도와 아래 내부 한도를 모두 검사한다. 선정 모델과 품질 기준은 변경하지 않는다.

**AI 호출 초기 한도**

| 기준 | 초기 설정 |
|---|---|
| 입력 / 출력 | 호출당 입력 최대 64,000 토큰 / 출력 최대 8,000 토큰(시스템 지시·양식·근거 포함 실제 입력, 출력은 추론 등 제공자 과금 토큰 포함 가능한 상한). 실제 모델 제한이 더 낮으면 그 값을 적용. |
| 비용 | 생성·최초 검수·명시 재검수 각각 작업당 USD 0.30. 자동 재시도와 명시 복구를 포함한 동일 효과 전체 합산. |
| 계산 | 서버가 모델 ID별 검증된 단가·토큰 계산과 보수적 상한을 적용. 호출 전 비용 예약, 시도별 사용량 기록. 응답 유실 시 예약 상한을 사용량 미확인 금액으로 유지. |
| 동시 실행 | 사용자당 LLM 1개. Job 실행권 만료만으로 외부 호출 종료를 간주하지 않는다. |

- 64k/8k와 비용 한도를 함께 충족해야 호출한다. 컨텍스트는 입력과 출력 예약분의 합까지 모델 지원 범위에서 검사한다. 단가/한도를 확인할 수 없으면 호출을 보류한다. 승인된 초기값이며 실제 모델 접근·단가는 통합 검증 대상이다.
- 비용 owner는 불변 `owner_kind`와 `owner_company_id`로 판정한다. 개인 owner 업무는 실행자가 회사 구성원이어도 개인 예산에 귀속하고, 회사 및 회사 소속 팀 owner 업무는 해당 회사 공용 예산에 귀속한다. 클라이언트의 actor·팀 소속 값으로 귀속을 바꾸지 않는다.
- 회사 AI 호출은 현재 정책·업무/자원 권한, 입력 기밀 등급과 외부 전송 허용, provider 인증·가격 설정, 기존 전역·사용자·Job별 상한 및 회사별 UTC 일간·월간 운영 한도를 모두 통과해야 한다. 회사별 한도 금액은 운영 설정이며 여기서 값을 정하지 않는다. 회사 owner만으로 호출을 허용하거나 차단하지 않는다.
- 생성, 최초 검수, 명시 재검수의 각 provider 호출 직전에 확정 비용과 같은 회사의 활성 예약·unknown을 포함해 두 기간의 잔액을 다시 검사한다. 동일 회사 예산은 원자적으로 직렬화하고, 검증된 단가와 최대 출력량으로 비용을 `job_attempts` 시도에 예약한 다음 provider를 호출한다. 한도 부족이면 호출과 예약을 만들지 않는다.
- 실제 입력·출력 토큰과 고정한 모델 가격이 확인되면 같은 시도를 한 번만 정산하고 남은 예약을 해제한다. 외부 호출이 시작되지 않았음이 확실한 경우에만 전액 해제한다. 결과가 불명확하면 최대 예약을 `unknown`으로 유지하고 대조 전 재호출하거나 한도 잔액으로 돌려주지 않는다. 실제 비용이 예약을 넘으면 실비를 보존하고 잔액이 회복될 때까지 후속 호출을 막는다.
- 오류를 구분한다: `AI_POLICY_BLOCKED`는 정책 차단, `AI_PROVIDER_CONFIG_UNAVAILABLE`는 provider 인증·가격 설정 누락, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`는 회사 한도 설정 누락, `COMPANY_AI_BUDGET_EXCEEDED`는 일·월 잔액 부족이다. 기존 Job별 `AI_COST_LIMIT` 및 한도 초과 복구 규칙은 유지한다. 회사 사용량은 전체 합계만 제공하고 팀·직원별 비용 집계는 하지 않는다.
- `AI_INPUT_LIMIT` 또는 `AI_COST_LIMIT`은 자료 확보 실패가 아니다. 생성 전이면 작성 실행 `generating → blocked`(또는 `collecting → blocked`, blocked_stage=generation), Job은 `blocked`; 유효 자료와 성공 단계를 유지한다. 입력 범위를 변경하려면 기존 생성 미실행·실패의 실행권 및 입력 고정을 무효화한 뒤 동일 효과 Job을 재사용하고 전체 선택 조건을 다시 검사한다. 성공한 초안은 재생성하지 않는다.
- 검수/재검수 한도 초과는 해당 검사만 해결 대기로 두고 Job `blocked`, 최초 검수 실행은 `checking → blocked`. `report_checks`는 실패 원인을 연결해 `failed`로 기록하되 성공한 초안은 유지한다. 최초 검수의 근거 범위는 임의 축소하지 않는다. 허용되는 수정 후 재검수 범위 변경 또는 운영 설정 조정 후 실패 단계만 재개한다.
- 비용 초과는 입력 범위 변경 또는 운영자 확인으로 해결한다. 이미 발생한 비용을 삭제하거나 동일 효과의 복구 주기를 바꿔 상한을 초기화하지 않는다. 결과가 불명확한 시도는 비용 대조 전 예약을 해제하지 않는다.

참조: DF-01~03, BR-04~06/18/20.

## 5. 편집과 승인 경합

```mermaid
stateDiagram-v2
    state "편집 중" as editing
    state "정식 저장 완료" as committed
    state "편집 취소" as cancelled
    state "작성자 선택 대기" as awaiting_choice
    state "활성 업무 슬롯 대기" as waiting_slot
    state "임시 저장 만료" as expired
    [*] --> editing
    editing --> committed: 정식 저장
    editing --> cancelled: 명시 취소
    editing --> awaiting_choice: 승인 선행 확인
    awaiting_choice --> waiting_slot: 계속 작성 선택
    awaiting_choice --> cancelled: 중단 선택
    waiting_slot --> editing: 슬롯 확보
    editing --> expired: 임시 보존 만료
    awaiting_choice --> expired: 임시 보존 만료
    waiting_slot --> expired: 임시 보존 만료
```

**편집 세션** (`edit_sessions`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 편집 중<br>`editing` | 편집 시작 |
| 편집 중<br>`editing` | 정식 저장 완료<br>`committed` | 정식 버전 저장 확정 |
| 편집 중<br>`editing` | 편집 취소<br>`cancelled` | 작성자 명시 취소 |
| 편집 중<br>`editing` | 작성자 선택 대기<br>`awaiting_choice` | 기존 승인 선행 확인 |
| 작성자 선택 대기<br>`awaiting_choice` | 활성 업무 슬롯 대기<br>`waiting_slot` | 계속 작성 선택 |
| 작성자 선택 대기<br>`awaiting_choice` | 편집 취소<br>`cancelled` | 중단 선택 |
| 활성 업무 슬롯 대기<br>`waiting_slot` | 편집 중<br>`editing` | 새 실행의 슬롯 확보 |
| - 편집 중<br>- 작성자 선택 대기<br>- 활성 업무 슬롯 대기 | 임시 저장 만료<br>`expired` | 임시 보존 기간 만료 |

**검토 요청** (`review_requests`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 검토 대기<br>`pending` | 최신 정식 버전 검토 요청 |
| 검토 대기<br>`pending` | 승인됨<br>`approved` | 독립 검토자 승인 |
| 검토 대기<br>`pending` | 반려됨<br>`rejected` | 독립 검토자 반려 |
| 검토 대기<br>`pending` | 이전 요청 대체됨<br>`superseded` | 새 정식 버전 저장 또는 재배정 |
| 검토 대기<br>`pending` | 검토 요청 취소<br>`cancelled` | 해당 요청 취소 조건 충족 |

새 정식 버전은 별도 검토를 요청한다. 검토자를 재배정하면 새 검토자에게만 새 요청을 연결한다. 단순 편집 시작은 검토 요청 자체를 종료하지 않는다.

**편집 신호와 임시 저장본**

- 보고서마다 열린 편집 세션 한 개를 공유한다. 편집 토큰과 증가하는 임시 저장 버전(`draft_version`)으로 여러 탭의 덮어쓰기를 막는다.
- 수정 중 신호는 10초마다 갱신하고 마지막 신호(`last_heartbeat_at`) 이후 30초가 지나면 만료한다. 신호 만료는 미확정 내용의 취소나 승인 허용을 뜻하지 않는다.
- 5초 임시 저장과 실제 미확정 변경 여부(`dirty`)를 따로 기록한다. 세션 시작 시각(`created_at`)과 최초·최종 저장 시각(`first_saved_at`, `last_saved_at`)은 서로 다르다. 임시 내용은 정식 저장·명시 취소·보존 만료로만 정리한다.

**수정과 승인 중 먼저 확정된 처리**

| 서버에서 먼저 확인한 상태 | 서버 처리 |
|---|---|
| 수정 선행 | - 서버에 미확정 변경이 있거나 예상 Revision이 다르면 신규 승인 거절<br>- 검토자에게 수정 중 상태·최신본 안내 |
| 승인 선행 | - 작성자에게 승인 사실 안내<br>- 편집·관련 AI 결과 반영 중단<br>- 계속 작성 또는 중단 선택 대기 |
| 계속 작성 선택 | - 새 실행 및 활성 슬롯 확보<br>- 기존 대기 업무와 공통 순서로 대기 후 재개 |
| 중단 선택 | - 해당 편집 및 관련 처리만 종료 |

- 두 요청의 우선순위는 동일한 잠금 순서에서 서버가 확정한 트랜잭션을 기준으로 판단한다. 예상 검토 요청·승인 상태를 비교한다. 아직 도달하지 않은 변경은 브라우저에 보존할 수 있지만 서버에서 확인했다고 간주하지 않는다. 사용자 선택의 중복 실행을 막는다.
- 이미 승인된 보고서와 발송 Job은 유지한다. 단순 버전 표시 변경은 미확정 변경이 아니다.
- 외부 AI 호출 취소는 제공자가 지원할 때만 시도한다. 취소할 수 없으면 실행권·편집 세대를 검사해 늦은 결과를 반영하지 않는다. 재개는 허용된 재검수만 대상으로 한다.
- 정식 저장 시 예상 Revision·`draft_version`·슬롯·권한을 검사하고 새 Revision과 이전 열린 검토 요청의 종료를 함께 저장한다. 임시 저장본만으로 정식 버전이 증가하지 않는다. 최신본 만료 시 이전 버전을 자동 지정하지 않고 명시적 복원으로 새 버전을 만든다.
- 검토 요청 시 실제 출력 ID·공개 범위·설정 해시를 고정한다. 승인 직전 동일 PDF·첨부 바이트와 권한, 독립 결재자, 최신본, 사람 검토, 필수 확정 정보를 검사한다. 반려에는 대상 항목과 사유가 필요하다. 승인 중 새 출력을 생성하지 않는다. 임시 저장 만료는 임시 내용에만 적용한다.

참조: G02, G14, BR-07~09, AT-09/10/12/30.

## 6. Job 전달과 Worker 실행권

Job은 DB에 저장된 개별 실행 작업이다. Worker 실행권은 특정 Job을 실행하고 결과를 확정할 권한이며 실행별 활성 업무 슬롯과 다르다.

### 6.1 실행과 자동 재시도

```mermaid
stateDiagram-v2
    state "작업 실행 대기" as pending
    state "실행권 보유·처리 중" as running
    state "작업 성공 확정" as succeeded
    state "자동 재시도 대기" as retry_wait
    [*] --> pending
    pending --> running: 실행권 획득
    running --> succeeded: 결과 확정
    running --> retry_wait: 안전한 일시 실패
    retry_wait --> pending: 재시도 시각 도달
```

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 작업 실행 대기<br>`pending` | Job 등록 |
| 작업 실행 대기<br>`pending` | 실행권 보유·처리 중<br>`running` | Worker의 실행권 획득 |
| 실행권 보유·처리 중<br>`running` | 작업 성공 확정<br>`succeeded` | 업무 결과와 Job 결과 저장 성공 |
| 실행권 보유·처리 중<br>`running` | 자동 재시도 대기<br>`retry_wait` | 확정된 일시 실패 및 안전한 재시도 |
| 자동 재시도 대기<br>`retry_wait` | 작업 실행 대기<br>`pending` | 재시도 예정 시각 도달 |

**등록과 전달**

- 업무 변경과 Job 등록을 함께 저장하고 동일 효과 키(`effect_key`)로 중복 등록을 막는다. `pending`은 DB에 등록된 작업의 실행 대기 상태이며 Redis 메시지 발행 여부와 무관하다.
- Beat는 검사 실행을 요청하고 Worker가 전달할 Job을 DB에서 찾는다. 짧은 전달 예약을 획득한 뒤 Redis에는 Job ID만 보낸다.
- 발행 기록(`last_published_at`, `next_dispatch_at`)과 Job 실행 상태를 분리한다. 발행 기록 저장 실패나 Redis 유실 시 미완료 Job을 다시 검사하여 안전하게 전달한다.
- 최초 시도를 포함해 최대 3회 실행한다. 재시도는 기본 5초·15초 후이며 요청이 몰리지 않도록 제한된 범위에서 시간을 조정(지터)하고 제공자가 안내한 대기 시간(`Retry-After`)을 준수한다.

### 6.2 실행 중단과 복구

복구는 실패한 단계만 대상으로 한다. 재시도할 수 없는 오류, 사용자 선택에 따른 중단, 명시 종료를 자동 재시도와 구분한다.

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 실행권 보유·처리 중 | 해결 대기<br>`blocked` | 권한·입력 오류 등 해결 필요 |
| 실행권 보유·처리 중 | 확정 실패<br>`failed` | 실패 확정 |
| 실행권 보유·처리 중 | 일시 중단<br>`paused` | 관련 처리 일시 중단 |
| 일시 중단<br>`paused` | 작업 실행 대기<br>`pending` | 재개 허용 |
| 해결 대기<br>`blocked` | 작업 실행 대기<br>`pending` | 원인 해결 |
| 확정 실패<br>`failed` | 작업 실행 대기<br>`pending` | 안전한 명시 복구 |
| 실행권 보유·처리 중 | 작업 실행 대기<br>`pending` | 실행권 만료 및 안전한 재실행 확인 |
| 실행 전 상태(pending/retry_wait/blocked/paused) | 실행 취소<br>`cancelled` | 명시 종료·영구 권한 회수·삭제·만료로 실행 금지 |
| 실행 전 상태(pending/retry_wait/paused) | 해결 대기<br>`blocked` | 재승인·입력 복구가 가능한 조건 오류 |
| 실행권 보유·처리 중<br>`running` | 실행 취소<br>`cancelled` | 실행 금지 확정, 외부 효과 시작 기록 없음 |
| 실행권 보유·처리 중<br>`running` | 해결 대기<br>`blocked` | 재승인 가능한 오류, 외부 효과 시작 기록 없음 |
| 실행권 보유·처리 중<br>`running` | 결과 불명확<br>`unknown` | 외부 효과 시작 가능 기록 존재, 취소·권한 회수·만료·중단 또는 결과 기록 실패로 접수 확인 불가 |

실패 기록은 HTTP 공통 오류와 같은 코드·발생 위치·단계·해결 담당·재시도 가능·안내·추적 ID·외부 결과 확실성을 저장한다. `unknown`은 확정 실패가 아니다. 사용자 조치, 운영자 조치, 제공자 결과 대조 및 안전한 자동 재시도를 구분한다.

**실행권 검사**

- Worker는 조건부 DB 갱신으로 실행자(`lease_owner`), 만료 시각(`lease_until`)과 증가하는 실행 세대 번호(`lease_epoch`)를 획득한다. 실행권은 DB 시각을 기준으로 만료 전에 갱신한다.
- 유효한 실행권과 동일 실행 세대의 Worker만 결과 및 후속 Job을 확정한다. 실행권을 잃은 Worker는 새 외부 효과를 시작하거나 늦은 결과를 반영할 수 없다.
- 실행권이 만료되면 안전한 내부 작업만 다시 전달한다. 외부 효과 시작 기록이 있는 경우 6.3절을 따른다. 종료·만료·권한 회수 대상은 취소 또는 차단한다.
- 수동 복구는 같은 효과의 새 복구 주기로 기록한다. 결과가 불명확하다면 먼저 확인해야 한다. 이미 성공한 효과를 반복하지 않는다.
- 장시간 STT·문서 변환·LLM과 짧은 알림·삭제·발송은 작업 분류·동시 실행량·자원 제한으로 관리한다. 별도 서비스는 추가하지 않는다. 사용자당 LLM 동시 실행 1개는 활성 슬롯과 별도로 검사한다.
- 사용자가 종료한 업무의 생성·검수 Job이 `unknown`이면 기존 상태·시도·예약 비용을 유지하고 해당 작업을 재실행하지 않는다. 같은 작성자의 다른 업무와 다른 실행에서 새 생성을 허용하며, 그 실행의 검수는 불명확 판정 이후 성공한 생성이 있을 때만 허용한다. 종료되지 않은 업무의 `unknown`은 다른 AI 실행을 계속 차단한다. 서버 실행권은 사용자당 하나이며, 종료된 요청이 제공자에서 계속 처리됐을 가능성과 별도 호출의 추가 비용은 남는다.
- 실행권 획득 시 사용자와 Job 잠금을 얻은 뒤 DB 시각을 갱신하고 유효 상태·기한을 다시 검사한다. 이 시각으로 실행권과 시도 시작을 기록한다. 업무 종료 후 늦게 실패가 기록돼도 종료 상태를 `blocked`로 되돌리지 않는다.

**경합·취소 시 변경 및 유지 계약**

| 사건 | 변경할 상태·조치 | 유지할 상태·데이터 |
|---|---|---|
| 명시 업무 종료 | §3.3의 종료 조건을 충족하면 해당 실행을 `ended`로 변경하고 슬롯을 해제한다. 취소 가능한 미처리 작업을 취소한다. | 기존 승인·접수·정식 버전·독립 후속 작업과 결과가 불명확한 외부 작업 기록을 보존한다. |
| 편집 승인 선행 | 해당 편집은 작성자 선택 대기. 미시작 관련 Job은 `paused`, 외부 효과 시작 후 접수 확인 불가는 `unknown`. 선택 및 슬롯 재획득 후 안전한 단계만 재개. | 승인·발송은 유지. 이미 시작된 AI 결과는 현재 편집에 자동 반영하지 않는다. |
| 권한 재승인 가능 | 실제 영향을 받는 입력·저장만 차단하고 외부 효과 미시작 Job은 `blocked`, 시작 후 접수 확인 불가는 `unknown`. 권한 회복 후 조건 재검사. | 다른 유효 자료와 성공 단계는 유지. |
| 영구 회수·삭제·만료 | 논리 접근 즉시 차단. 미실행 Job 취소, 실행 중 회수 및 epoch 무효화. 관련 요청은 필요에 따라 `closed`. | 무관한 업무, 허용된 승인 보고서와 유효 독립 하위, 외부 접수 사실은 유지. |
| 결과가 늦게 도착 | 이전 epoch·종료·권한 회수·만료를 확인하고 도메인 결과 반영 금지. | 아직 보존·기록 권한이 유효하면 접수 사실만 별도 대조; 만료/삭제된 자료를 되살리지 않는다. |

- `input_items` 확보 중 제외는 해당 입력을 `excluded`로 변경하고 관련 미실행 작업을 취소한다. 자료 결과를 받더라도 입력을 다시 valid로 바꾸지 않는다. `recordings`/`transcripts`의 취소·차단 시 저장된 허용 조각은 보존 정책에 따라 유지하며 전사 성공을 위조하지 않는다. 전사 도메인 코드에 취소 상태를 추가하지 않고, 접근 금지/Job 취소 시 해당 전사 처리 결과를 반환하지 않는다.
- 검토 요청·발송·저장·증빙·알림은 소유 모듈이 같은 트랜잭션에서 상태와 access_state를 검사한다. 발송/저장/알림의 외부 효과 시작 후 결과 불명확이면 무조건 cancelled로 덮어쓰지 않는다. 독립 만료·권한 회수 때문에 접수/판정 이력을 다시 활성화하지 않는다. 증빙·요청 완료 및 후속 알림 취소는 기존 완료 조건으로만 처리한다.
- 외부 호출을 중단할 수 없으면 진행 중인 작업을 성공으로 저장하지 않고 결과 대조를 분리한다. 취소 이후 대조 결과는 권한·보존 범위에서 기록할 수 있는 사실에 한정하며 새 외부 호출·증빙 활성화를 자동 허용하지 않는다.

### 6.3 외부 처리 결과 불명확

OpenAI 인증 거부가 확인된 경우 해당 시도는 `confirmed_failure`와 `INTEGRATION_UNAVAILABLE`로 기록한다. 자동 재시도하지 않으며 설정 복구 후 사용자가 명시적으로 재시도할 수 있다. 응답 유실·시간 초과는 `unknown`으로 유지하고 확인되지 않은 사용량의 비용 예약을 해제하지 않는다.

```mermaid
stateDiagram-v2
    state "실행권 보유·처리 중" as running
    state "외부 결과 불명확" as unknown
    state "작업 성공 확정" as succeeded
    state "확정 실패" as failed
    running --> unknown: 외부 접수 확인 불가
    unknown --> succeeded: 접수 근거 확인
    unknown --> failed: 미접수 확정
```

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 실행권 보유·처리 중 | 외부 결과 불명확<br>`unknown` | 응답·결과 기록 유실 또는 접수 여부 확인 불가 |
| 외부 결과 불명확<br>`unknown` | 작업 성공 확정<br>`succeeded` | 유효한 접수 근거 확인 |
| 외부 결과 불명확<br>`unknown` | 확정 실패<br>`failed` | 미접수 확정 |

**외부 호출 및 메시지 확인**

- 외부 호출 전에 `job_attempts`에 외부 효과 시작 가능 상태를 기록한다. 결과와 업무 상태는 함께 저장한다.
- 외부 접수 후 DB 기록 실패, 응답 유실 또는 실행권 만료 시 외부 효과의 시작 기록은 있으나 미접수 증거가 없다면 `unknown`으로 처리한다. 확인 없이 자동 재발송하지 않는다. 내부 실행권만으로 외부 중복 효과까지 막을 수 있다고 가정하지 않는다.
- Celery의 ACK는 메시지 처리 확인이다. DB에 결과 또는 안전한 다음 상태를 확정한 뒤 ACK하도록 구현한다. Redis Visibility Timeout은 메시지 재전달 기준이며 DB 실행권의 만료와 별개다. 중복 메시지는 현재 상태·실행권 검사에서 종료한다.
**초기 실행 설정 (초 단위, 구현 후 측정·조정)**

| Job 종류 | 시도 최대 시간 | 실행권 | 갱신 |
|---|---:|---:|---:|
| `notify`, `validate_evidence`, `index_document` | 60 | 60 | 15 |
| `send_message` | 90 | 120 | 30 |
| `collect_document`, `track_document`, `store_backup`, `check_backup`, `pc_command`의 서버 실행 구간 | 300 | 180 | 45 |
| `extract_document`, `prepare_pdf`, `prepare_backup` | 600 | 180 | 45 |
| `generate_report`, `check_report` | 210 | 180 | 45 |
| `transcribe` | 9000 | 180 | 45 |
| `purge_data`(대상 단위) | 150 | 120 | 30 |

| 공통 설정 | 초기값 |
|---|---|
| DB 미완료·만료 실행권 검사 | 5초 |
| 전달 예약 | 15초 |
| 미실행 메시지 재전달 검사 | 30초 |
| Redis Visibility Timeout | 10800초(3시간) |
| Worker 메시지 선점 | 실행 슬롯당 1개(`worker_prefetch_multiplier=1`) |
| 자동 재시도 | 최초 포함 3회. 5~6초, 15~18초 후. Retry-After가 더 길면 우선 적용. |

- 최대 시간은 시도 1회의 제한이다. 실행권 갱신은 실제 처리와 독립적으로 DB 시각을 기준으로 수행하며 시도 마감 시각을 넘겨 갱신하지 않는다. 장시간 작업은 가능한 취소/중단과 결과 무효화를 구분한다. 실행권 획득 실패 또는 갱신 실패 시 새 효과를 시작하지 않는다.
- 외부 호출 제한 시간은 남은 시도 시간보다 작게 설정하고 결과 저장 여유를 둔다(초기 최소 5초, 호출 연결 10초 이내). 응답 유실을 미접수로 간주하지 않는다. SDK·HTTP 자동 재시도는 같은 Job 시도 안에서 숨은 추가 외부 요청이 되지 않도록 비활성화한다.
- Beat는 검사 Job을 기존 Worker에 전달한다. 검사 자체 중복은 DB 예약으로 제어한다. 30초 재전달 검사에서 이미 유효한 실행권·미실행 전달 예약이 있으면 중복 실행하지 않는다. 최대 실행 150분보다 Redis 재전달 대기 180분을 길게 잡되 DB 검사로 중단을 더 일찍 발견한다.
- PC의 사용자/기기 응답 대기는 `pc_commands`로 영속화하고 서버 Worker 슬롯을 해제한다. Job은 해결 대기(`blocked`, stage=storage/input_collection) 또는 기존 대기 처리로 전환한다. 명령 결과를 받을 때 권한·대상·기한·명령 실행권을 검증한 뒤 같은 Job을 재개한다. 이미 시작된 PC 쓰기는 결과 대조가 우선이다.
- 회사별 개인 PC 입력 출처는 owner의 명시 지정으로만 활성화한다. company/source owner의 활성 상태, source/device 접근, 해당 업무의 현재 배정·grant, designation version과 default policy version을 목록·claim·result commit에서 다시 검사한다. owner의 회사 membership 회수·계정 비활성화는 designation을 같은 권한 변경 경계에서 철회한다. source/device 권한 회수도 새 claim과 result commit을 차단한다.
- 지정·membership·기본값 변경과 claim/result commit은 같은 DB serialization boundary에서 순서화한다. final commit에서 권한·지정·정책 version이 달라졌으면 사용자 접근 가능한 document/input/file reference를 만들지 않고 AI·전달을 시작하지 않는다. 이미 claim한 읽기 명령의 terminal status, 임시 업로드 정리와 재시도 방식은 미결정이며 결정 전 fail-closed한다.
- `job_attempts.started_at +` 최대 시도 시간은 시도 마감이다. DB 실행권 회수 시 epoch를 증가시키고 후속 기록을 기존 실행자가 수정하지 못하게 한다. 업무 성공이나 안전한 다음 상태를 커밋한 뒤 ACK한다. 실제 실행량·CPU·큐 분류와 적정성은 인프라/통합 검증에서 조정한다.

참조: ARCH-03, ADR-005, BR-18.

### 외부 대조 및 실행권 보완

- PC 저장 효과의 결과 불명확 상태에서 읽기 전용 대조를 30초/2분/10분 기준으로 등록한다. 대상 파일명·경로·크기·해시 일치만 성공 근거로 사용하며 쓰기 재수행은 금지한다. 기기 미접속/권한 실패는 성공이 아니다.
- Drive 저장은 제공자 생성 ID를 작업 항목에 먼저 확정하고 그 ID를 대상으로 파일을 생성한다. 대조는 같은 ID와 실제 부모·이름·바이트 정보를 검사한다. 새 ID로 불명확 효과를 반복하지 않는다.
- Job 시도 시간 상한과 실행권 만료를 별개 조건으로 회수한다. 실행권 갱신은 시도 마감 이후 중단한다. `dispatch_options`는 전사·추출을 long 큐, 나머지를 short 큐에 연결하고 control 큐에서 발행·복구를 담당한다. DB 기준 상태는 기존과 같다. 제공자별 전체 대조와 큐 공정성 검증은 여전히 완료 원장에 남는다.
- 논리 참조 삭제 및 물리 삭제 예약을 먼저 같은 DB 트랜잭션에 확정한다. 미사용 staged 객체의 삭제 실패는 `pending_object_deletions` 예약을 유지하고 재시도한다. DB 롤백 중 실제 바이트 삭제 금지.
- 부재 유형은 상태 전이를 추가하지 않는다. 현재 전체 알림 제외의 변경 시 해당 열린 요청의 미발행 알림을 억제하고 미확인 분류를 재계산한다. 해제 시 이전 제외로 인한 미확인 건에는 새 확인 기회를 예약한다. 이미 확인한 사실 및 업무/삭제 기한은 변경하지 않는다.

## 7. 승인본 발송·저장·수신 확인

```mermaid
stateDiagram-v2
    state "발송 대기" as pending
    state "Gmail 요청 중" as sending
    state "Gmail 접수 확인" as accepted
    state "재시도 대기" as retry_wait
    state "발송 결과 불명확" as unknown
    state "확정 발송 실패" as failed
    state "발송 조건 해결 대기" as blocked
    [*] --> pending
    pending --> sending: 발송 조건 확인
    sending --> accepted: Gmail 접수 기록
    sending --> retry_wait: 확정 일시 실패
    retry_wait --> pending
    sending --> unknown: 응답 또는 결과 기록 유실
    sending --> failed: 확정 실패
    pending --> blocked: WARN 확인 누락 또는 권한 삭제 만료
    unknown --> accepted: 접수 근거 확인
    unknown --> failed: 미접수 확정
    failed --> pending: 안전한 명시 복구
    blocked --> pending: 정상 Dispatcher 재검증 후 조건 해결
```

**메일 1건** (`delivery_messages`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 발송 대기<br>`pending` | 승인된 메일 작업 등록 |
| 발송 대기<br>`pending` | Gmail 요청 중<br>`sending` | 승인·발송 조건 확인 |
| Gmail 요청 중<br>`sending` | Gmail 접수 확인<br>`accepted` | 접수 기록 저장 |
| Gmail 요청 중<br>`sending` | 재시도 대기<br>`retry_wait` | 확정 일시 실패 |
| 재시도 대기<br>`retry_wait` | 발송 대기<br>`pending` | 재시도 시각 도달 |
| Gmail 요청 중<br>`sending` | 발송 결과 불명확<br>`unknown` | 응답·결과 기록 유실 |
| Gmail 요청 중<br>`sending` | 확정 발송 실패<br>`failed` | 실패 확정 |
| 발송 대기<br>`pending` | 발송 조건 해결 대기<br>`blocked` | 권한·삭제·만료 또는 현재 Revision의 WARN 확인 누락·무효. WARN이면 `error_code=SENSITIVE_WARNING_ACK_REQUIRED`를 기록하고 외부 호출은 시작하지 않는다. |
| 발송 결과 불명확<br>`unknown` | Gmail 접수 확인<br>`accepted` | 접수 근거 확인 |
| 발송 결과 불명확<br>`unknown` | 확정 발송 실패<br>`failed` | 미접수 확정 |
| 확정 발송 실패<br>`failed` | 발송 대기<br>`pending` | 안전한 명시 복구 |
| 발송 조건 해결 대기<br>`blocked` | 발송 대기<br>`pending` | 일반 Dispatcher가 동일 작업의 현재 권한·배정·Revision·경고 Digest/규칙 버전·전달 정책을 재검사하고 모든 조건을 통과 |

`cancelled`(발송 작업 취소)는 기존 실행 금지 조건에 따른 취소 상태다. 새 버전의 작성·저장·검토 요청을 취소 조건으로 사용하지 않는다.

민감 WARN 확인은 배정 검토자가 승인 전이나 승인 후 전달 전에 수행할 수 있다. 전체 승인 Revision의 확인은 현재 review request·Revision·배정 검토자·WARN 종류/건수·`rule_version` Digest에 묶인다. 경고 집합 또는 규칙 버전이 바뀌거나 배정이 교체되거나 검토 권한이 회수되면 기존 확인은 유효하지 않다. 확인 API는 승인·Job 등록·발송·저장·재시도를 하지 않는다. 승인 후 Worker가 확인 전에 도달하면 기존 `delivery_messages` 또는 `storage_tasks`를 `blocked`와 409 의미의 `SENSITIVE_WARNING_ACK_REQUIRED`로 기록하고, 이를 `failed`나 `unknown`으로 만들지 않는다. 확인 뒤 일반 Dispatcher의 다음 정상 poll이 같은 작업을 재획득해 최신 확인·권한·등급·목적지 경계를 직전 재검사한 뒤 진행한다. 확인이 Dispatcher를 직접 깨우거나 외부 효과를 일으키지 않는다.

이 확인은 BLOCK 422 `SENSITIVE_DATA_BLOCKED`, 검사 장애 503 `SENSITIVE_CHECK_UNAVAILABLE`(fail-closed), MASK 처리, L3의 이메일·Drive 제한이나 기존 목적지 권한을 대체·완화하지 않는다. 이메일과 Drive의 각 외부 호출 직전에 모두 재검사한다.

- 메일(MIME 메시지)별로 승인 ID, 대상별 PDF, 첨부와 수신자를 고정한다. 발송 직전 승인본·첨부의 권한과 보존 기간, 연결 상태 및 한도를 검사한다. 최신 Revision과 같을 필요는 없다.
- Gmail 접수는 해당 메시지를 제공자가 받아들였다는 사실이다. 실제 수신자별 도착을 추정하지 않는다. 승인 단위 집계에는 개별 메시지의 결과와 일부 접수(`partial`)를 유지한다.

**수신 확인**

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 미확인<br>`unconfirmed` | 명시 확인 완료<br>`confirmed` | 해당 가입 수신자의 직접 확인 |

- 실제 접수된 발송 시도 직전의 가입 자격을 기록해 확정하는 설계안이다. 확정 실패 후 재시도할 때 다시 확인한다.
- 전달 당시 가입자에게만 허용된 열람·명시 확인 권한과 수신 확인 요청을 중복 없이 생성한다. 열람은 명시 확인과 별도다. 미가입 수신자의 추후 가입으로 소급 생성하지 않는다.
- 최초 명시 확인 시 `confirmed_at`을 기록한다. `viewed_at`이 없으면 같은 트랜잭션에서 같은 시각을 기록한다. 기존 열람 시각은 유지한다. 반복 확인은 두 시각을 변경하지 않는다.
- 결재 라인 또는 후속 담당자에게 보내는 메시지 하나 이상이 Gmail에서 접수되면 해당 승인본의 증빙 요청을 활성화한다. 둘 다 이메일 수신 대상에 없으면 승인 시 고정한 일반 필수 수신 대상 접수를 기준으로 한다. To/CC로 역할을 추정하지 않는다.
- 참조자만 접수되거나 결과 불명확이면 대기하며 이미 활성화·충족한 증빙을 참조 실패로 취소하지 않는다. 증빙은 결과물 전달·송신·수신 확인을 관리하는 기능이지 실제 업무 완료·품질 보증이 아니다.

**외부 저장** (`storage_tasks`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 저장 대기<br>`pending` | 저장 중<br>`writing` | 유효한 저장 권한 및 실행 조건 확인 |
| 저장 대기<br>`pending` | 저장 조건 해결 대기<br>`blocked` | 현재 Revision의 WARN 확인 누락·무효. `error_code=SENSITIVE_WARNING_ACK_REQUIRED`를 기록하고 Drive 외부 호출은 하지 않는다. |
| 저장 조건 해결 대기<br>`blocked` | 저장 대기<br>`pending` | 일반 Dispatcher가 같은 작업을 재획득해 확인·권한·Revision·Digest/규칙 버전·기밀 등급·목적지 경계를 재검사하고 모두 유효함을 확인 |
| 저장 중<br>`writing` | 저장 완료<br>`succeeded` | 저장 결과 확인 |
| 저장 중<br>`writing` | 저장 실패<br>`failed` | 실패 확정 |
| 저장 중<br>`writing` | 저장 결과 불명확<br>`unknown` | 실제 결과 확인 불가 |
| 저장 중<br>`writing` | 저장 조건 해결 대기<br>`blocked` | 해결이 필요한 오류 |
| 저장 중<br>`writing` | 재시도 대기<br>`retry_wait` | 안전한 일시 실패 |

- `retry_wait` → `pending`은 재시도 시각 도달, `blocked`/`failed` → `pending`은 조건 해결 및 안전한 복구, `unknown` → `succeeded` 또는 `failed`는 저장 여부 대조로 확정할 때만 허용한다. WARN 확인으로 `blocked`를 해제할 때는 확인 API가 아니라 일반 Dispatcher의 정상 poll이 같은 작업을 재개한다.
- 만료·삭제로 더 이상 실행할 수 없는 미완료 작업은 실행 금지 및 종료한다. 목적지별 PDF·JSON·서명된 manifest의 결과를 구분한다. 성공한 파일은 반복해서 쓰지 않으며 확인 불가 상태를 성공으로 표시하지 않는다.

**PC 명령** (`pc_commands`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 기기 처리 대기<br>`pending` | 기기 실행권 확보<br>`claimed` | 인증된 활성 기기가 명령 획득 |
| 기기 실행권 확보<br>`claimed` | 명령 완료<br>`succeeded` | 실행 결과 확인 |
| 기기 실행권 확보<br>`claimed` | 명령 실패<br>`failed` | 실패 확인 |
| 기기 실행권 확보<br>`claimed` | 명령 결과 불명확<br>`unknown` | 결과 확인 불가 |
| 미완료 명령 | 명령 만료<br>`expired` | 명령 유효 기간 만료 |
| 미완료 명령 | 명령 취소<br>`cancelled` | 명령 취소 조건 충족 |

브라우저는 해당 기기의 실제 핸들 권한을 확인하고 결과를 전달한다. 미접속, 재승인 필요, 권한 회수를 구분한다. 쓰기 결과가 불명확하면 외부 파일을 확인한 후 안전하게 처리한다. 이미 시작한 외부 효과를 회수하지 않는다.

참조: BR-08~10/12, AT-12~14/23/24/36.

**제공자별 결과 대조**

| 외부 처리 | 확인할 증거 | 불명확 상태 처리 |
|---|---|---|
| Gmail | 성공 응답의 message ID 및 승인한 MIME 구성 | 응답 유실 시 현재 gmail.send로 메일함 조회 불가. 신뢰 가능한 접수 증거 없으면 unknown 유지. |
| Drive 저장 | 쓰기 전 발급한 Drive 파일 ID, 허용된 대상의 크기·해시·내용 확인 | 일반 바이너리 업로드는 같은 ID를 재사용. 허용 ID 조회로 동일 바이트 확인 또는 확정 미접수 확인. 접근 불가·불일치면 자동 덮어쓰기 금지. |
| PC 쓰기 | 해당 활성 기기의 대상 경로·SHA-256 검사 | 미접속 또는 권한 부족은 unknown/미확인. 같은 명령을 무조건 재실행하지 않는다. |
| Slack | 전송 방식별 HTTP 접수와 메시지 식별자 등 검증 가능한 결과 | 기존 승인된 연결 범위로만 대조. 웹훅처럼 식별자·조회가 없으면 unknown 유지. |
| Discord | 메시지 응답·ID(웹훅 사용 시 wait=true) | 권한 있는 기존 연결에서만 ID 확인. 없으면 unknown 유지. |
| OpenAI | 요청·응답 ID, 저장 여부, 반환된 유효 결과·사용량 | 실제 API에서 기존 데이터 정책·권한으로 조회할 수 있을 때만 대조. 성공 생성 반복 및 비용 예약 해제 금지. |

- 불명확 발생 후 30초·2분·10분(최초 발생 시각 기준)에 최대 3회 조회 대조한다. 조회할 권한/식별자가 없으면 자동 확인을 건너뛰고 기존 해결 절차를 제공한다. 이 횟수는 외부 효과 재시도 횟수가 아니다.
- `reconcileUnknown`은 증거 기반 확인을 등록하는 API다. 시간 경과·사용자 주장만으로 성공/미접수를 만들지 않는다. 미접수 확정과 유효 조건을 확인한 경우에만 기존 안전한 복구 계약으로 새 시도를 허용한다. 권한 회수·삭제·만료는 대조 조회에도 적용한다.

## 8. 증빙과 요청·알림

### 8.1 증빙 판정

```mermaid
stateDiagram-v2
    state "증빙 제출 대기" as waiting
    state "규칙 검증 중" as validating
    state "증빙 조건 충족" as satisfied
    state "독립 증빙 검토 중" as in_review
    state "증빙 조건 미충족" as unsatisfied
    state "증빙 판정 불가" as unverified
    [*] --> waiting
    waiting --> validating: 제출 또는 유효 이벤트
    validating --> satisfied: 객관적 조건 충족
    validating --> in_review: 독립 판정 필요
    validating --> unsatisfied: 조건 불충족
    validating --> unverified: 확인 불가
    in_review --> satisfied: 독립 판정 충족
    in_review --> unsatisfied: 미충족 판정
    in_review --> unverified: 판정 불가
    unsatisfied --> validating: 보완 제출 또는 이벤트
    unverified --> validating: 보완 제출 또는 이벤트
```

**증빙** (`evidence_tasks`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 증빙 제출 대기<br>`waiting` | 후속 증빙 요청 활성화 |
| 증빙 제출 대기<br>`waiting` | 규칙 검증 중<br>`validating` | 제출 또는 유효 시스템 이벤트 |
| 규칙 검증 중<br>`validating` | 증빙 조건 충족<br>`satisfied` | 객관적 조건 충족 확인 |
| 규칙 검증 중<br>`validating` | 독립 증빙 검토 중<br>`in_review` | 독립 판정 필요 |
| 규칙 검증 중<br>`validating` | 증빙 조건 미충족<br>`unsatisfied` | 규칙 검사 불충족 |
| 규칙 검증 중<br>`validating` | 증빙 판정 불가<br>`unverified` | 확인 불가 |
| 독립 증빙 검토 중<br>`in_review` | 증빙 조건 충족<br>`satisfied` | 독립 검토자 충족 판정 |
| 독립 증빙 검토 중<br>`in_review` | 증빙 조건 미충족<br>`unsatisfied` | 독립 검토자 미충족 판정 |
| 독립 증빙 검토 중<br>`in_review` | 증빙 판정 불가<br>`unverified` | 독립 검토자 판정 불가 |
| - 증빙 조건 미충족<br>- 증빙 판정 불가 | 규칙 검증 중<br>`validating` | 보완 제출 또는 유효 이벤트 |

- `cancelled`: 증빙 작업 종료.
- 규칙 A(전달)는 유효한 제출, 규칙 B(송신)는 지정 대상 Gmail 접수, 규칙 C(수신)는 지정 수신자의 명시 확인을 검증한다. 근거가 부족하면 독립 판정 또는 미검증 상태를 유지한다(BR-11, API EvidenceCondition).
- 실제 업무 완료·품질을 판정하지 않는다. 동일 요청 및 근거 이벤트는 중복 반영하지 않는다.
- 서버는 증빙 작업을 잠그고 `submitted_at`과 `id` 순으로 최신 제출본을 확인한다. 이전 제출본의 판정과 동일 제출본의 중복 판정은 `INVALID_STATE`로 거부한다.

- 사용자 제출 또는 기존 유효 시스템 이벤트로 전이한다. 활성화 전에 발생한 유효 이벤트도 검사한다. 자동 판정에 가짜 제출을 만들지 않으며 원본 파일 저장은 없다. 독립 판정의 권한과 조건은 BR-11을 따른다.

### 8.2 사용자 요청 (`requests`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 미완료 요청<br>`open` | 해당 요청 발생 |
| 미완료 요청<br>`open` | 조건 충족 완료<br>`completed` | 요청의 완료 조건 충족 |
| 미완료 요청<br>`open` | 조건 외 종료<br>`closed` | 명시 종료·대상 삭제/만료 등 종료 근거 |

| 요청 유형 | 완료 조건 |
|---|---|
| 보고서 검토<br>`review` | 해당 버전 승인 또는 반려 |
| 반려 수정<br>`revision` | 수정 확정 및 재검토 요청 |
| 수신 확인<br>`receipt` | 당시 가입 수신자의 명시 확인 |
| 증빙<br>`evidence` | 증빙 조건 충족 |
| 입력 복구·백업<br>`input_recovery` / `backup` | 문제 해결 또는 명시 종료 조건 확인 |
| 삭제 경고<br>`deletion_warning` | PDF 경고: 검증 PDF 확보·예정 삭제 확인·만료<br>복구 경고: 검증 패키지 확보·PDF 단독 보존 선택·예정 삭제 확인·만료 |

### 8.3 채널별 알림 전송 (`notification_deliveries`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 발행 대기<br>`pending` | 발행 중<br>`sending` | 전송 조건 확인 |
| 발행 중<br>`sending` | 전송 성공<br>`sent` | 전송 결과 확인 |
| 발행 중<br>`sending` | 전송 실패<br>`failed` | 실패 확정 |
| 발행 중<br>`sending` | 전송 결과 불명확<br>`unknown` | 결과 확인 불가 |
| 발행 중<br>`sending` | 발행 제외<br>`suppressed` | 외부 전송 시작 전 최신 조건상 제외 |
| 발행 중<br>`sending` | 발행 취소<br>`cancelled` | 외부 전송 시작 전 취소 조건 충족 |
| 발행 중<br>`sending` | 재시도 대기<br>`retry_wait` | 안전한 일시 실패 확정 및 횟수 확인 |
| 재시도 대기<br>`retry_wait` | 발행 대기<br>`pending` | 안전한 확정 실패의 재시도 시각 도달 |
| 전송 결과 불명확<br>`unknown` | 전송 성공 또는 실패<br>`sent` / `failed` | 제공자 결과 대조로만 확정 |

### 8.4 사용자 확인 기록 (`confirmation_records`)

| 분류 | 의미 |
|---|---|
| `confirmed` | 명시 확인 |
| `unconfirmed` | 확인 기록 없음 |
| `unavailable` | 확인 기회 확인 불가 |
| `excluded` | 평가 제외 |

- 닫기·음소거·단순 열람은 확인이나 완료를 기록하지 않는다. 진행 중인 요청의 일반 명시 확인은 `confirmed_at`과 `confirmation_kind`만 기록하며 요청은 `open`을 유지한다. 도메인 완료 행동은 해당 사용자 확인과 요청 완료를 기록한다.
- 일반 알림 확인은 진행 중인 요청을 처음 확인할 때 시각을 기록하고 `open`을 유지한다. 이미 확인한 요청은 기존 확인 결과를 반환하며 시각을 갱신하지 않는다. 확인하지 않은 채 종료된 요청을 처음 확인하면 409 `INVALID_STATE`를 반환하고 기록을 변경하지 않는다. 확인과 종료가 동시에 처리되면 먼저 확정된 결과를 따른다. 성공한 동일 요청의 재전송은 기존 결과를 반환하고 삭제·권한 회수 시 기존 접근 차단을 적용한다.
- 수신 확인은 `receipts.confirmed_at`을 별도로 갱신한다. 외부 채널은 인증된 해줘 화면에서 확인한다. 요청·사용자당 하나의 확인 기록을 사용하며 전송 성공만으로 확인 기회를 확정하지 않는다.
- 요청 완료 또는 종료와 이후 알림 예약 취소를 함께 저장한다. 발행 직전 최신 상태를 확인한다. 이미 시작한 외부 전송의 결과는 기록하되 회수하지 않는다.
- 브라우저 표시·소리의 닫기와 음소거는 요청 상태를 바꾸지 않는다. 복귀·재연결 시 최신 DB 상태와 시각을 조회한다. 부재와 전체 제외는 알림 발행·평가를 제어하며 업무 마감·보존 기한·Gmail 전달을 바꾸지 않는다.
- 반복 간격: 전체 알림 제외 → 부재 → 임박 경고 → 본인의 업무별 설정 → 개인 기본값(BR-12/13). 간격 변경은 마감·보존 기한 또는 요청 상태를 변경하지 않는다. 마스코트 표시 성공 여부도 전이 조건이 아니다.

참조: DF-05, BR-11~14.

## 9. 백업·만료·삭제·연동

```mermaid
stateDiagram-v2
    state "접근 가능" as active
    state "접근 차단" as inaccessible
    state "삭제 작업 대기" as purge_pending
    state "삭제 정리 완료" as purged
    [*] --> active
    active --> inaccessible: 만료 또는 삭제 확정
    inaccessible --> purge_pending: 삭제 작업 등록
    purge_pending --> purged: 정리 성공
    purge_pending --> purge_pending: 실패 재처리
```

**파일 참조 및 정식 데이터** (`file_refs`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 접근 가능<br>`active` | 유효 데이터 등록 |
| 접근 가능<br>`active` | 접근 차단<br>`inaccessible` | 만료 또는 삭제 확정 |
| 접근 차단<br>`inaccessible` | 삭제 작업 대기<br>`purge_pending` | 삭제 작업 등록 |
| 삭제 작업 대기<br>`purge_pending` | 삭제 정리 완료<br>`purged` | 정리 성공 |
| 삭제 작업 대기<br>`purge_pending` | 삭제 작업 대기<br>`purge_pending` | 실패한 삭제 재처리 |

- 만료 시각 또는 삭제 결정 즉시 조회·발송을 차단한다. 논리 참조별 권한과 만료를 검사하고 유효 참조가 없는 실제 저장 바이트만 정리한다.
- 저장·삭제 실패는 재처리하고 운영 사고를 기록한다. 원본만 삭제·만료·권한 회수되더라도 권한과 기한이 유효한 승인 보고서는 열람할 수 있다. 삭제 원본·권한 없는 첨부의 우회 조회나 새 발송은 금지한다. 해당 근거가 필요한 미완료 검토에만 재확보 요청을 만든다.

**삭제 작업** (`deletion_tasks`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 삭제 대기<br>`pending` | 삭제 중<br>`running` | 삭제 Job 실행 |
| 삭제 중<br>`running` | 삭제 작업 성공<br>`succeeded` | 정리 성공 |
| 삭제 중<br>`running` | 삭제 작업 실패<br>`failed` | 정리 실패 |

실패는 복구 Job으로 재처리한다. DB·S3·추출·검색·캐시·작업·접근 가능한 브라우저를 정리한다. 미접속 기기는 다음 접속 시 확인한다. 이미 외부에 전달된 사본을 회수하지 않는다.

**팀 삭제 작업** (`team_purge_tasks`)

| 현재 상태 | 다음 상태 | 전이 조건 |
|---|---|---|
| 없음 | 대기<br>`pending` | 팀 비활성화와 같은 TX에서 작업을 등록한다. |
| 대기<br>`pending` | 실행 중<br>`running` | `purge_due_at` 도달 후 Worker가 실행권을 얻는다. |
| 실행 중<br>`running` | 실패<br>`failed` | 정리 단계가 실패한다. 팀 접근은 차단된 상태로 남는다. |
| 실패<br>`failed` | 실행 중<br>`running` | 새 실행권을 얻어 실패한 단계부터 재처리한다. |
| 실행 중<br>`running` | 실행 중<br>`running` | 실행권이 만료되어 다른 Worker가 인계한다. |
| 실행 중<br>`running` | 완료<br>`succeeded` | 팀 데이터 정리와 사용량 귀속 제거를 확정한다. |
| 완료<br>`succeeded` | 없음 | 완료 기록 보존 기간 180일이 지나 정리한다. |

팀 삭제 작업은 계정 삭제 작업과 별개다. 사용자 계정이나 세션이 제거된 뒤에도 실행하고 재시도할 수 있다. `delete_now`는 `purge_due_at=retired_at`, `retain_90d`는 `purge_due_at=retired_at+90일`로 설정한다. 개별 데이터의 기존 만료 시각은 연장하지 않는다. 반복 등록은 기존 작업을 재사용한다.

**백업 확인 결과** (`backup_checks`)

| 확인 대상 | 결과 코드 |
|---|---|
| PDF·JSON·manifest 존재 | `present` 존재<br>`absent` 부재<br>`unverified` 미확인 |
| 파일 바이트 동일성 | `match` 일치<br>`mismatch` 불일치<br>`unverified` 미확인 |
| 패키지 무결성 | `valid` 유효<br>`invalid` 무효<br>`unverified` 미검증 |
| 복원 가능 여부 | `restorable` 복원 가능<br>`not_restorable` 복원 불가<br>`unverified` 미확인 |

- PDF 일치만으로 복원 가능 여부를 확정하지 않는다. 재등록 시 서명·해시·권한을 검사해 문서 관계와 버전 UUID를 복구한다. 번호 충돌 시 사용자의 선택에 따라 새 버전을 생성한다. 기존 승인·권한을 복구하지 않는다. 내부 복원은 새 정식 버전을 생성한다.
- 각 데이터·정식 버전의 최초 UTC 저장 시각+90×24시간을 적용한다. 새 버전은 이전 기한을 연장하지 않으며 상위 업무 만료만으로 유효 하위 버전을 삭제하지 않는다. 관계에 필요한 최소 비내용·비식별 구조만 유지하고 관련 자료가 모두 만료되면 정리한다. 만료된 식별 정보·본문을 연장 보존하지 않는다.
- 임시 마지막 저장 24시간/최초 90일 상한, 최소 비식별 감사 180일, 명시 삭제·탈퇴·권한 회수·제공자 의무 우선 및 최신본 자동 승격 금지를 유지한다.
- PDF 보존과 복구용 백업을 각각 확인한다. 검증된 PDF만 있으면 PDF 경고만 종료한다. 해당 버전의 복구용 백업을 추가 확보하거나 PDF만 보존하고 예정 삭제를 받아들이면 복구 경고를 종료한다. 선택은 즉시 삭제가 아니며 다른 버전에 적용하지 않는다.
- PDF만으로 구조·버전 관계를 완전히 복원할 수 없음을 안내한다. 7일·3일·1일·마지막 10분 경고, 90일 만료와 외부 사본 유지 정책은 그대로다.

**외부 연결과 계정**

| 대상 | 상태 코드 및 의미 |
|---|---|
| 외부 연결<br>`integrations` | - `active`: 연결 유효<br>- `reauth_required`: 재승인 필요<br>- `revoked`: 권한 회수<br>- `disconnected`: 연결 해제 |
| 사용자 계정<br>`users` | - `active`: 계정 사용 가능<br>- `withdrawing`: 탈퇴 처리 중<br>- `deleted`: 탈퇴 삭제 완료 |

- PC 핸들 보관은 실제 권한 상태와 별개다. 연결을 해제하면 신규 접근·발송·저장을 중단하고 기존 수집 자료의 삭제 여부를 확인한다.
- 탈퇴 시 `active → withdrawing → deleted`로 처리한다. 탈퇴 확정 TX에서 세션을 회수하고 개인 삭제 작업을 등록한다. 마지막 팀 관리자는 탈퇴할 수 있으며 각 해당 팀의 백업 여부와 삭제 시점을 확인한다. 확정 TX는 최신 팀 revision과 마지막 관리자 여부를 다시 검사하고, 팀 비활성화·권한 해제·팀 삭제 작업 등록을 함께 확정한다. 충돌은 409로 돌려보내 다시 미리보기하게 한다.
- 다른 구성원의 개인 소유 업무·자료·보고서와 독립 업무 권한은 팀 데이터 정리 범위에서 제외한다. 사용자가 백업을 건너뛰거나 백업이 실패해도 탈퇴는 진행한다.

참조: BR-01/15~17, DF-06.

### 토큰 폐기·백업 및 객체 정리

- 로컬 연동은 확인 TX에서 `disconnected`로 전환한다. 보호된 제공자 폐기 대기는 계정 삭제에 종속되지 않으며 `pending → revoked / unconfirmed / not_supported` 상태를 사용한다. 실행권 60초, 최대 3회, 5/15초 및 Retry-After 우선; 종결 시 토큰/계정 해시를 제거한다. 동일 제공자 계정의 재연결은 기존 폐기 대기 중 차단한다. 공유 Slack/Discord 봇은 임의 전체 폐기하지 않는다.
- 백업 서명 준비는 고정 PDF/JSON 해시와 버전 확인 → DB TX 종료 → KMS 서명 → 실행권·소유자·버전·바이트 재확인 → 서명 패키지 확정 순서다. 서명 중 삭제/만료된 버전의 결과는 저장하지 않는다. 외부 서명 실패 시 기존 실패 정책 적용.
- Drive 쓰기 응답이 유실되면 기록된 ID의 실제 해시만 읽기 대조한다. 이미 성공한 파일은 다시 쓰지 않고, 미확인 파일은 unknown 유지, 모든 불명확 파일이 증명된 뒤 미시작/확정 실패 항목만 기존 시도 한도 내에서 재개한다.
- 개인 업무 파일에 새로 쓰는 객체는 `haejwo-UUID` 내부 키와 24시간 유예를 사용한다. DB 참조가 없는 고아 객체는 쓰기와 공통 키 잠금 아래 삭제 예약한다. 기존 UUID 키를 이름만으로 고아로 판단하지 않는다. S3의 논리 삭제 대상 키에 속한 모든 버전과 삭제 마커를 정리한다. 사용자 외부 사본과 `system/templates/` 공용 원본은 이 정리 대상에서 제외한다.

#### 기밀 정책을 적용하는 복구용 백업 생성

1. 백업 시작 요청에서 현재 작성 권한, 원본·파생 자료 접근 권한, 각 자료의 최신 기밀 정책 버전을 확인하고 작업 기준으로 고정한다.
2. Worker는 서비스 관리 비공개·암호화 S3에 PDF·JSON·manifest 임시 객체를 쓸 수 있다. 이 저장은 사용자 외부 저장이 아니며 사용자 직접 접근·다운로드·공유 URL을 제공하지 않는다. 외부 네트워크 호출은 DB 트랜잭션 밖에서 수행한다.
3. 패키지·파일 참조를 만들기 직전에 원본, 상속 원본과 파생 자료의 정책 버전·권한·접근 제한을 다시 읽는다. 검증 대상 정책·권한 행은 정해진 ID 순서의 공통 잠금으로 잠근다. 정책 변경·권한 회수도 같은 잠금 규칙을 사용하고, 비교와 `backup_packages`·`file_refs` 생성을 한 짧은 DB 트랜잭션에서 확정한다. 잠금은 S3·KMS·외부 API 호출 동안 유지하지 않는다.
4. 버전 불일치, 권한 회수, 정책 강화, 상속 원본 변경 또는 잠금 경합이면 최종 패키지·사용자 접근 가능한 파일 참조를 만들지 않는다. 모든 임시 객체 키에 대해 `pending_object_deletions`를 같은 실패 처리에서 예약한다. 실제 S3 삭제는 트랜잭션 밖에서 하고, 실패하면 예약을 유지해 기존 삭제 Worker가 재시도한다.
5. 외부 Drive·PC 다운로드·이메일·외부 전달은 내부 임시 저장과 별개로 기존 기밀 정책을 따른다. 외부 저장이 차단된 경우 외부 요청을 호출하지 않는다. 허용된 내부 S3 임시 저장을 이유로 백업을 거부하거나 실패 처리하지 않는다.

### 재등록·삭제 및 대조 경합

- 백업 재등록: 인증된 예약 스냅샷 → TX 종료 → 서명·해시 검증 → 세션과 예약 상태 재검사 → DB 확정. 검증 중 만료/회수 시 소비 금지. 검증 서비스 장애 503은 검증 실패로 처리하며 사용자가 안전하게 다시 요청할 수 있다. 동일 요청키는 기존 참조 결과를 재인가하며 서명 검증·소비를 반복하지 않는다.
- PC 저장 결과 확인용 check 명령의 실행권 만료는 해당 명령을 실패로 종결한다. 원래 쓰기의 unknown은 유지하고 최대 3회 조회 대조 규칙 안에서 다음 읽기만 예약한다. 일반 읽기의 복구 정책은 변경하지 않는다.
- 실제 제공자의 수동 대조 요청은 유효한 기존 근거가 있을 때만 Worker 읽기 대조를 예약한다. 성공 주장이나 시간 경과로 외부 쓰기·전송을 재시도하지 않는다.
- 늦은 색인 쓰기 직후 DB 권한/기한을 재검사하고 무효 색인을 제거한다. S3 관리 객체의 최신 버전/삭제 마커 시각을 함께 확인해 24시간 경과한 무참조 관리 키만 수거한다. 기존 소유 근거 없는 객체는 임의 삭제하지 않는다.

### 삭제·탈퇴와 세션 경계

- 보고서 삭제 확정 시 미승인 작성 실행을 종료하고 활성 슬롯을 즉시 반환한다. 만료된 대상의 열려 있는 요청은 완료가 아닌 `closed`로 종결한다.
- 탈퇴한 후속 담당자의 미충족 의무는 자동 이관/충족이 아닌 취소로 기록하며, 판정자 탈퇴 중 미확정 수동 판정은 `unverified`로 남긴다.
- 삭제·탈퇴로 실행권을 회수할 때 미시작 작업은 취소하고 외부 효과가 시작된 작업은 `unknown`을 보존한다. 낡은 실행권 결과가 업무를 재활성화하지 못하게 한다.
- 자동 PC claim/result와 PC 결과 업로드, 편집·기기 heartbeat는 유휴 세션을 연장하지 않는다. 사용자 잠금 획득 뒤 현재 시각과 세션을 재검사한다. 브라우저의 선택 계정 헤더가 세션 사용자와 다르면 401이다.

## 10. 상태 전달과 확정 정책

**서버 상태 갱신**

- DB에서 사용자별 상태 변경 번호(`state_version`)를 확정된 변경과 같이 증가시킨다. 여러 FastAPI 인스턴스는 같은 DB 상태를 확인한다.
- SSE는 상태 변경 번호와 갱신 영역을 전달하는 신호다. 상태 번호만 저장하므로 전체 갱신(`all`)을 전달한다. 브라우저는 REST로 최신 상태를 조회하고 이전·중복 번호를 무시한다.
- 재연결 시 최신 상태를 조회한다. 계정 전환 시 SSE 연결, Query 캐시, UI 상태, 민감한 임시 데이터를 정리한다. DB 상태 변경 번호 조회는 연결당 초기 2초 간격, SSE heartbeat는 15초 간격이다. 여러 연결은 인스턴스 안에서 사용자별 조회를 공유할 수 있으며 부하를 측정한다.

**다중 탭 알림**

- 기존 IndexedDB의 계정·기기별 대표 탭 기록을 읽기·쓰기 트랜잭션으로 획득하고 BroadcastChannel로 변경을 알린다.
- 활성·재생 허용 탭만 대표권을 갱신한다. 권한 상실, 탭 숨김, 로그아웃 시 소리를 끈다. 대표권 만료 후 새 탭이 획득한다.
- 대표권을 확인할 수 없으면 중복 소리를 내지 않고 목록과 경고 표시만 유지한다.
- 초기 대표권: 6초 유효, 2초 갱신, 1초 재획득 검사. 계정·기기별 tab_id/epoch/lease_until을 IndexedDB의 단일 읽기·쓰기 트랜잭션에서 비교한다. 만료/해제된 행만 획득하며 새 획득 시 epoch 증가. DB가 아니라 브라우저 로컬 기록이다.
- 탭 숨김·종료·로그아웃·권한 상실 때 즉시 재생을 멈추고 자기 epoch인 경우에만 해제한다. 비정상 종료 시 만료까지 기다린다. 갱신/재생 직전 대표권과 최신 요청, 시각, 사용자 재생 허용을 다시 검사한다. 타이머 지연/시계 변동으로 대표권을 검증할 수 없으면 소리 중단 후 재획득한다. 다른 탭의 소리를 멈췄다고 추정하지 않으며 재생은 짧은 유효 기간 안에서만 허용한다.
- 새 탭은 최신 REST 상태를 조회하고 대표권을 획득한 뒤 재생한다. 시각 알림·마스코트는 대표권과 독립이다. 백그라운드 타이머/종료 이벤트는 정확히 보장되지 않으므로 만료와 재검사로 복구한다.

| ID | 확정 정책 | 구현 연결 |
|---|---|---|
| P-01 | PDF 보존과 복구 경고 분리 | 9절 · backup_checks / backup_preservation_choices |
| P-02 | 숫자형 기본, 최 반복·축약 | 5절 · user_settings / report_outputs |
| P-03 | 핵심 수신 대상 접수 후 전달 중심 증빙 | 7~8절 · delivery_recipients / evidence_tasks |
| P-04 | 논리 용량과 증빙 파일 미저장 | 4·9절 · file_refs / storage_usage |
| P-05 | 공통 대기 순서와 DST | 2~3절 · schedule_occurrences / workflow_runs |
| P-06 | 필수 역할 준비 후 생성; 역할 없는 기존 양식은 전체 선택 입력 준비 | 3~4절 · input_items / workflow_runs / jobs |
| P-07 | 명시 확인과 요청 완료 분리 | 8절 · requests / confirmation_records |
| P-08 | 개인·업무별 알림 간격 | 8절 · user_settings / workflow_notification_preferences |
| P-09 | 미확정 초안과 확정 승인 데이터 | 3~5절 · report_revisions / review_requests |
| P-10 | 버전별 독립 보존 | 9절 · 만료·접근 상태 / deletion_tasks |
| P-11 | 가입 담당자·독립 검토자 | 5·7~8절 · review_requests / evidence_tasks |
| P-12 | 참조자 수동 공개 범위 | 5·7절 · delivery_recipients / report_outputs |

작업별 실행권·시간 제한, 전달 검사 간격, 지터·SSE·대표 탭은 4·6·7·10절의 승인된 초기값을 적용한다. 실제 부하·품질·외부 제공자 응답 및 운영 실행량은 구현 후 검증·조정한다. 새 기술 선정이나 추가 사전 PoC를 요구하지 않는다.

### 서비스 운영 권한 및 팀 관리 상태

운영 권한, 팀 생명주기, 삭제 작업을 각각 독립 상태로 표시한다.

#### 운영 권한 상태

```mermaid
stateDiagram-v2
    direction LR
    [*] --> absent
    absent --> active: 제한 운영 절차로 부여
    active --> revoked: 제한 운영 절차로 회수
    revoked --> active: 제한 운영 절차로 재부여
    active --> absent: 탈퇴 시 grant 행 정리
    revoked --> absent: 탈퇴 시 grant 행 정리
```

운영 grant 상태와 세션·계정 상태를 함께 검사한다. 팀 관리자 권한을 운영 grant로 전환하지 않는다. 회수 후 403, 미인증/만료 401. 운영 화면 캐시 제거.

#### 팀 상태

```mermaid
stateDiagram-v2
    direction LR
    [*] --> active: 팀과 초기 관리자 등록
    active --> active: 소속 변경, revision 증가
    active --> retired: 제거 확정, 접근 차단, purge task 등록
    retired --> purged: purge task 성공, 팀 행 삭제
    purged --> [*]
```

#### 팀 삭제 작업 상태

```mermaid
stateDiagram-v2
    direction LR
    [*] --> pending: 작업 등록
    pending --> running: 기한 도달, 실행권 획득
    running --> succeeded: 팀 데이터 정리 완료
    running --> failed: 정리 실패
    failed --> running: 재시도 Worker가 실행권 획득
    running --> running: 실행권 만료 후 다른 Worker가 인수
    succeeded --> [*]: 완료 기록 180일 만료
```

#### 팀 상태 전이 및 제약

| 상태·명령 | 조건 및 결과 |
|---|---|
| 없음 → active | 유효 초기 관리자, 운영 권한, 멱등 키, 감사 성공. |
| active → active | 대상 가입자 유효, 기대 revision/소속 상태 일치, 자기 변경 금지. 일반 변경은 마지막 관리자를 제거하거나 강등할 수 없다. no-op은 상태·revision 유지. |
| active → retired | 기대 revision·운영 권한 검사, 모든 소속과 팀 관리자 권한 비활성화, 영향 사용자 상태 번호 증가, `purge_due_at` 설정, `team_purge_tasks` 등록. 운영자 제거는 기본 90일 보존. |
| retired → purged | 기한이 지난 작업의 실행권을 얻은 Worker가 팀 데이터를 정리한다. 개인 AI와 저장량은 변경하지 않는다. 성공하면 `organizations` 행을 삭제하고 완료 시각을 기록한다. |
| retired | 새 소속 등록·팀 관리 금지. 보존 중인 팀 메타데이터만 만료 기한까지 조회한다. 재등록은 새 팀이다. |
| 실패/충돌 | 403/404/409 또는 감사 실패 500; DB 변경 없이 종료. 동일 멱등 키는 기존 결과 재인가. |

#### 팀 삭제 작업 전이

| 상태·명령 | 조건 및 결과 |
|---|---|
| 없음 → pending | 팀 비활성화와 같은 트랜잭션에서 삭제 작업을 등록한다. |
| pending → running | 삭제 기한 도달 후 Worker가 실행권을 획득한다. |
| running → succeeded | 팀 데이터 정리를 확정한다. 개인 AI와 저장량은 변경하지 않는다. |
| running → failed | 정리 단계가 실패하면 팀 접근 차단을 유지한다. |
| failed → running | 새 실행권으로 실패한 단계부터 재처리한다. |
| running → running | 실행권 만료 후 다른 Worker가 작업을 인계한다. |
| succeeded → 없음 | 완료 기록 보존 기간 180일이 지나 정리한다. |

계정 탈퇴는 마지막 관리자 보호의 예외다. 탈퇴 미리보기에서 해당 팀별 `delete_now` 또는 `retain_90d`와 백업 선택을 받고, 확정 시 서버가 영향 digest·팀 revision·관리자 수를 다시 검사한다. 팀 삭제는 개인 저장량을 변경하지 않는다.

운영 집계 조회는 업무 상태를 변경하지 않는다. AI 비용 unknown 및 저장 예약은 기존 상태와 보존 정책을 적용한다. 운영 감사는 식별 가능 기록 90일, 비식별 최소 180일. AT-37~42.

### 개인 양식과 고객 문의 상태

개인 양식은 원본과 매핑 검증이 성공할 때 버전을 등록한다. 사용 중지는 새 선택과 예약 회차 시작을 막고 양식 재선택을 요청한다. 이미 시작된 회차의 버전과 승인본은 변경하지 않는다. 새 버전 등록은 이전 버전의 정의·원본을 덮어쓰지 않는다. 원본 만료·삭제와 권한 회수 시 미실행 회차는 시작하지 않고 양식 재선택이 필요하다고 표시한다. 다른 회차의 대기를 막지 않는다.

| 문의 상태 | 전이 |
|---|---|
| 없음 → `open` | 로그인 사용자의 문의와 소유자를 기록한다. |
| `open` → `answered` | 운영자의 답변과 Gmail 발송 작업을 같은 트랜잭션에서 등록한다. 답변 기록과 발송 성공은 별도 상태다. |

답변별 발송은 `pending` → `sending` → `accepted` 또는 `failed`/`unknown`으로 기록한다. 외부 결과가 불명확한 `unknown`은 성공으로 판단하거나 자동 재발송하지 않는다. 문의는 최초 등록부터 90일이며 답변으로 기한을 연장하지 않는다. 문의 만료·삭제 또는 작성자 탈퇴 시 접근을 차단하고 답변·수신 주소·관련 발송 작업을 정리한다. 발송 시작 전에 만료·삭제·탈퇴가 확정되면 전송을 막는다. 이미 발송된 메일은 회수하지 않는다. 발송 시작과 만료·탈퇴가 경합하면 발송 전 접근 상태를 같은 트랜잭션에서 재검사한다.

## 11. 추적 관계

| 상태 영역 | UC / BR | AT |
|---|---|---|
| 2~3 일정·업무 | UC-01-01~07<br>BR-02~04 | AT-01/05/06/30/35 |
| 4 자료·전사·AI | UC-01-08~12<br>UC-02-01~05<br>UC-03-01~03<br>UC-04-01/02<br>UC-05-13<br>BR-04~06/18/20 | AT-01~04/06~08/34 |
| 5 편집·승인 | UC-04-03~15<br>BR-01/07~09 | AT-09~12/23/24/27/30/35 |
| 6 Job | UC-01-05/12<br>UC-03-03<br>UC-04-19<br>BR-18 | AT-06/13/22/30 |
| 7 전달 | UC-04-16~21<br>BR-08~10 | AT-11~14/23/24/36 |
| 8 증빙·알림 | UC-05-01~12<br>BR-11~14 | AT-18/19/25/26/28/29/32/36 |
| 9 보존·계정 | UC-06-01~09<br>UC-00-01/10<br>BR-15~17 | AT-11/15~17/20/31/33 |
| 10 상태 전달 및 설정 | UC-00-02~09<br>UC-01-05<br>BR-01/19 | AT-19/21/22/35 |

## 12. 구조화 보고서·회사 소유권 확장 전이

양식 등록, 개인 완료, 회사 권한 회수·인계, 회사 종료와 기밀 등급 요청은 이 절의 전이 규칙을 따른다. 기존 Job·Delivery의 unknown 상태, 외부 결과 대조와 안전한 재시도 조건은 유지한다.

### 12.1 추가 상태 전이 규칙

이 표는 구조화 보고서·회사 소유권·기밀 등급 요청의 세부 전이 계약(v1.15.0)을 기존 상태 기준에 통합한다.

| 대상 | 현재 상태 | 이벤트 | 다음 상태 | 가드·처리 조건 |
|---|---|---|---|---|
| <code>classification_request</code> | <code>absent</code> | <code>create</code> | <code>pending</code> | authorized requester; expected_policy_version; idempotency; existing independent approval path; atomic request+policy+audit+reassessment registration |
| <code>classification_request</code> | <code>absent</code> | <code>request_and_owner_confirm</code> | <code>owner_confirmed</code> | preview change_mode=owner_confirmation; server-proven personal-only resource and owner; owner_confirmation=true; changes resource's own classification only; no inherited restriction or sole-viewer relaxation; expected_policy_version+idempotency; atomic policy+audit+reassessment registration; no independent approval |
| <code>classification_request</code> | <code>pending</code> | <code>approve</code> | <code>approved</code> | independent authorized approver; current policy version; atomic decision+audit |
| <code>classification_request</code> | <code>pending</code> | <code>reject</code> | <code>rejected</code> | independent authorized approver; stricter upgrade remains until safe rollback to previous policy; recompute inherited maximum; no automatic send resume |
| <code>classification_request</code> | <code>pending</code> | <code>decision_deadline_elapsed</code> | <code>expired</code> | 24 hours; preserve stricter effective policy; notify approver; never auto-relax |
| <code>classification_request</code> | <code>pending</code> | <code>approve_downgrade</code> | <code>approved</code> | current policy version; independent approver; only then apply lower policy and reassess all inherited restrictions |
| <code>classification_policy</code> | <code>current</code> | <code>source_default_changed</code> | <code>current</code> | personal/organization scopes retain current owner or grade-manager policy; company-designated PC source requires active company admin or existing company grade-management authority; expected policy version; applies only to future collected items; unset means unconfirmed L2; atomic audit |
| <code>company_pc_input_source</code> | <code>absent</code> | <code>owner_designates</code> | <code>active</code> | owner-owned active PC input source; active company and owner membership; explicit display alias; source/device permission check; create mapping and audit atomically; versions start at 1 |
| `company_pc_input_source` | `revoked` | `owner_designates` | `active` | 소유자가 다시 지정하면 기존 행을 활성화하고 `designation_version`을 증가시킨다. 회사에 다시 가입해도 자동으로 복구하지 않는다. |
| <code>company_pc_input_source</code> | <code>active</code> | <code>owner_revokes</code> | <code>revoked</code> | owner and expected designation version; lock mapping/company/membership; increment version; audit atomically; invalidate new claims |
| <code>company_pc_input_source</code> | <code>active</code> | <code>owner_membership_removed_or_deactivated</code> | <code>revoked</code> | membership/account change and mapping revocation in same transaction; do not auto-reactivate on rejoin |
| <code>company_pc_input_source_default</code> | <code>current</code> | <code>admin_changes_default</code> | <code>current</code> | active company admin or existing company grade-management authority; expected policy version; audit in same transaction; new collections only; NULL remains unconfirmed L2 |
| <code>classification_request</code> | <code>absent</code> | <code>request_unconfirmed_document</code> | <code>pending</code> | current document owner/editor and policy version; existing ClassificationRequest route; no policy confirmation or AI/delivery enablement before decision |
| <code>classification_request</code> | <code>pending</code> | <code>approve_unconfirmed_document</code> | <code>approved</code> | requester-distinct active company admin or existing company grade-management authority; current policy version; atomic decision+audit; confirm document policy only, do not change source default |
| <code>classification_request</code> | <code>pending</code> | <code>reject_unconfirmed_document</code> | <code>rejected</code> | same requester-distinct company decision authority; atomic decision+audit; keep document L2 unconfirmed and external AI/delivery blocked |
| <code>template_registration</code> | <code>absent</code> | <code>create</code> | <code>draft</code> | owner and verified upload/clone; atomic analysis job registration |
| <code>template_registration</code> | <code>draft</code> | <code>lease_acquired</code> | <code>analyzing</code> | valid owner, source and revision |
| <code>template_registration</code> | <code>analyzing</code> | <code>analysis_succeeded</code> | <code>needs_confirmation</code> | same input digest, authz, lease |
| <code>template_registration</code> | <code>analyzing</code> | <code>confirmed_failure</code> | <code>failed</code> | record failed stage; no false success |
| <code>template_registration</code> | <code>needs_confirmation</code>, <code>ready</code> | <code>update</code> | <code>needs_confirmation</code> | expected_revision; invalidate validated_digest |
| <code>template_registration</code> | <code>needs_confirmation</code> | <code>validate</code> | <code>validating</code> | required questions resolved; candidate digest matches |
| <code>template_registration</code> | <code>validating</code> | <code>validation_succeeded</code> | <code>ready</code> | schema+rules+safe render+boundary tests; freeze validated digest |
| <code>template_registration</code> | <code>validating</code> | <code>validation_rejected</code> | <code>needs_confirmation</code> | issues stored |
| <code>template_registration</code> | <code>validating</code> | <code>confirmed_failure</code> | <code>failed</code> | record failed stage |
| <code>template_registration</code> | <code>failed</code> | <code>retry_analysis</code> | <code>draft</code> | analysis failed safely; explicit retry; unknown result not retried |
| <code>template_registration</code> | <code>failed</code> | <code>retry_validation</code> | <code>needs_confirmation</code> | validation failed safely; explicit retry |
| <code>template_registration</code> | <code>ready</code> | <code>activate</code> | <code>active</code> | expected_revision+validated_digest; original ownership/quota/asset/version checks; atomic activation |
| <code>template_registration</code> | <code>draft</code>, <code>analyzing</code>, <code>needs_confirmation</code>, <code>validating</code>, <code>ready</code>, <code>failed</code> | <code>cancel</code> | <code>cancelled</code> | owner, expected revision, revoke candidate access, invalidate jobs |
| <code>template_registration</code> | <code>draft</code>, <code>analyzing</code>, <code>needs_confirmation</code>, <code>validating</code>, <code>ready</code>, <code>failed</code> | <code>expire</code> | <code>expired</code> | existing retention and access cutoff |
| `run` | 없음 | 최초 실행 생성 | `collecting` | 수동 업무는 §2의 시작 조건을 검사한다. 예약 회차는 실행 순서와 슬롯 확보를 확인한다. |
| <code>run</code> | <code>collecting</code> | <code>all_inputs_ready</code> | <code>generating</code> | all selected inputs, role mapping and frozen snapshot |
| <code>run</code> | <code>generating</code> | <code>generation_saved</code> | <code>checking</code> | valid schema and facts, new revision+check job same TX |
| <code>run</code> | <code>checking</code> | <code>check_completed</code> | <code>editing</code> | existing check gate |
| <code>run</code> | <code>editing</code> | <code>finalize_personal</code> | <code>finalized</code> | personal private_finalize, latest revision, no dirty draft, owner, active slot, required checks; finalization+release atomic |
| <code>run</code> | <code>editing</code> | <code>request_review</code> | <code>review_pending</code> | independent_review; valid reviewer and frozen review output+attachments |
| <code>run</code> | <code>review_pending</code> | <code>reject_or_commit_new_revision</code> | <code>editing</code> | existing review rejection/supersession and revision guards |
| <code>run</code> | <code>review_pending</code> | <code>approve</code> | <code>approved</code> | independent reviewer not contributor; latest/frozen bytes and permissions; approval+jobs+slot release TX |
| <code>run</code> | <code>waiting_slot</code>, <code>collecting</code>, <code>generating</code>, <code>checking</code>, <code>editing</code>, <code>review_pending</code>, <code>blocked</code> | <code>assignee_or_company_permission_lost</code> | <code>blocked</code> | 담당자 권한을 회수하고 `blocked_stage=assignee_unavailable`을 기록한다. 기존 실행권과 슬롯을 회수하고 예약을 일시 중지한다. 정식 버전은 유지한다. |
| `run` | `blocked` | `explicit_reassign` | `blocked` | 회사 관리자가 담당자 부재로 차단된 최신 실행의 담당자를 변경한다. `assignment_epoch`를 증가시키고 재개 요청을 기다린다. |
| `run` | `blocked` | `explicit_resume` | `waiting_slot` | 슬롯이 필요한 단계에서 후임자의 사용 중인 슬롯이나 선순위 대기가 있다. |
| `run` | `blocked` | `explicit_resume` | 재개 대상 상태 | 슬롯이 필요 없거나 즉시 확보할 수 있다. §12.2의 검사를 통과해야 한다. |
| `run` | `waiting_slot` | `slot_acquired` | 재개 대상 상태 | 후임자의 실행 순서가 되어 권한을 다시 확인하고 슬롯을 확보한다. |
| `run` | `waiting_slot`, `collecting`, `editing`, `review_pending`, `blocked` | `end` | `ended` | §3.3의 종료 조건을 충족한다. 전사·생성·검수 작업이 대기 중이거나 실행 중이면 종료를 거부한다. |
| <code>company</code> | <code>absent</code> | <code>create</code> | <code>active</code> | operator and initial active admin; atomic membership/quota |
| <code>company</code> | <code>active</code> | <code>ordinary_membership_change</code> | <code>active</code> | expected revision; active admin remains; epoch increments |
| <code>company</code> | <code>active</code> | <code>last_admin_account_withdrawal</code> | <code>admin_vacant</code> | allow account deletion; company content retained; writes paused |
| `company` | `admin_vacant` | `recover_admin` | `active` | 서비스 운영자가 최신 회사 버전을 확인하고 활성 계정을 보유한 기존 활성 멤버를 관리자로 지정한다. 복구 이력을 기록한다. 중단된 업무는 자동으로 재개하지 않는다. |
| <code>company</code> | <code>active</code>, <code>admin_vacant</code> | <code>confirmed_retire</code> | <code>retired</code> | authorized operator, current impact digest and revision; access cutoff and purge task atomic |
| <code>company_purge</code> | <code>pending</code> | <code>lease_acquired</code> | <code>running</code> | due or delete_now; no actor account dependency |
| <code>company_purge</code> | <code>running</code> | <code>safe_retryable_failure</code> | <code>retry_wait</code> | step checkpoint and lease guard |
| <code>company_purge</code> | <code>retry_wait</code> | <code>lease_acquired</code> | <code>running</code> | retry policy |
| <code>company_purge</code> | <code>running</code> | <code>all_owned_items_purged</code> | <code>succeeded</code> | no company content or owned refs left; shared other-owner bytes retained |
| <code>company_purge</code> | <code>running</code> | <code>nonretryable_failure</code> | <code>failed</code> | access remains blocked; no false completion |

**종료 상태 및 기존 결과 불변식**
- finalized and approved are distinct terminal run states; new edit starts new run; personal export does not create approval
- company retired does not reactivate; recreated company has new UUID
- existing Job/Delivery states including unknown remain unchanged; only safe confirmed failures retry
- old revisions and approval files remain immutable


등록은 draft → analyzing → needs_confirmation → validating → ready → active 순서이며 예상 revision·원본 접근·후보 digest·검증 digest를 검사한다. 취소·만료 후 늦은 결과는 후보를 되살리지 않는다. 검증 실패·확정 실패·결과 불명확을 같은 성공 상태로 처리하지 않는다.

편집 run의 private_finalize는 finalized, independent_review의 승인 완료는 approved로 구분한다. 개인 완료가 승인·발송을 만들지 않는다. 둘 다 기존 고정 버전의 불변성을 유지한다.

### 12.2 회사 업무 인계

```mermaid
stateDiagram-v2
    direction TB

    state "시작" as start
    state "업무 진행 중" as working
    state "담당자 부재" as blocked
    state "슬롯 대기" as waiting_slot
    state "업무 재개" as resumed
    state "종료" as finish

    [*] --> start
    start --> working
    working --> blocked: 담당자 권한 회수
    blocked --> blocked: 담당자 재배정
    blocked --> waiting_slot: 후임자 재개 요청 및 대기
    blocked --> resumed: 후임자 즉시 재개
    waiting_slot --> resumed: 슬롯 확보
    resumed --> finish
    finish --> [*]
```

그림의 `working`과 `resumed`는 인계 전후를 표시한다. 서버는 실제 실행 단계와 재개 정보를 저장한다.

1. 담당자 권한을 회수하면 서버는 미완료 실행의 이전 상태, 차단 단계와 슬롯 보유 여부를 저장한다. 기존 편집 세션과 실행권을 회수하고 해당 슬롯을 해제한다.
2. 회사 관리자는 최신 회사 버전과 실행 버전을 확인하고 같은 회사의 활성 멤버를 후임자로 지정한다. 팀 업무는 해당 팀 소속도 확인한다. 재배정 후에도 실행은 `blocked` 상태를 유지한다.
3. 후임자가 `resumeCompanyRun`을 요청한다. 서버는 `expected_state_version`과 `expected_assignment_epoch`를 현재 실행 버전과 배정 버전에 대조한다. 값이 다르면 `REVISION_CONFLICT`로 거부한다.
4. 서버는 기존 검토 배정을 다시 확인한다. 검토 대기 중 배정이 무효이면 재개 대상을 `editing`으로 변경한다. 이전 생성·검수 결과가 불명확하면 해당 단계의 재개를 거부한다.
5. 슬롯이 필요하고 즉시 확보할 수 없으면 `waiting_slot`으로 전환한다. 그 외에는 재개 대상 단계로 바로 복귀한다. 이미 승인되거나 외부에 접수된 작업은 다시 실행하지 않는다.

### 12.3 회사 관리자 복구와 회사 종료

마지막 관리자가 탈퇴하면 회사는 `admin_vacant`로 전환한다. §12.1의 관리자 복구 조건을 충족하면 `active`로 복귀한다. 운영자가 회사 종료를 확정하면 `retired`로 전환한다. retired를 재활성화하지 않는다. 회사 purge는 직원 계정과 독립된 작업과 checkpoint로 처리하며 실패를 완료로 표시하지 않는다.

## 13. 문서 기밀 등급과 정책 승인

등급 정책 변경은 보고서 작성·검토·승인 상태를 바꾸지 않는다. 승인 상태와 등급 변경 요청을 분리하고, 등급 변경으로 기존 검토·전달이 안전하지 않게 된 경우 해당 작업을 별도 차단한다.

| 현재 등급 요청 | 이벤트 | 적용 정책 | 다음 상태 | 처리 |
|---|---|---|---|---|
| 없음 | 직접 업로드·녹음 최초 지정 | 지정 등급 즉시 | 없음 | 승인 불필요, 이벤트 추가 |
| 없음 | 출처 기본값 상속 | 기본 등급 즉시 | 없음 또는 미확정 | 값 누락은 L2·미확정, 외부 AI·전달 차단 |
| 개인 전용 | `change_mode=owner_confirmation` + `owner_confirmation=true` | 자기 분류 등급 즉시 적용 | owner_confirmed | owner·불변 personal context·무공유·무교차 맥락을 서버가 확인; 상속·단일 열람·grant는 유지; 감사와 재평가를 원자 처리 |
| 개인 전용이 아님 | 상향 요청 | 높은 등급 즉시 | pending | 정책 버전 증가, 파생물 재평가, 진행 중 외부 작업 보류, 24시간 내 독립 사후 승인 요청 |
| pending | 승인 | 높은 등급 유지 | approved | 승인자·결정 시각 기록 |
| pending | 반려 | 이전 등급 복원 후 원본 최고 등급 재평가 | rejected | 복원만으로 보류 송신을 재개하지 않음 |
| pending | 24시간 경과 | 높은 등급 유지 | expired | 관리자 재알림, 자동 완화 금지 |
| 개인 전용이 아님 | 하향 요청 | 이전 등급 유지 | pending | 사전 독립 승인 대기, 승인 전 효력 없음 |
| 하향 pending | 승인 | 승인된 낮은 등급 적용 | approved | 남은 원본·파생물 제한 재계산 |
| 하향 pending | 반려·기한 경과 | 이전 등급 유지 | rejected / expired | 접근 또는 처리 범위 확대 금지 |
| 단일 열람 해제 | 단일 열람 설정 | 지정 단일 열람자만 즉시 허용 | current | 강화 정책 버전 증가 |
| 단일 열람 설정 | 단일 열람 해제 | 기존 단일 열람 유지 | pending | 하향 사전 승인 후에만 해제 |

녹음 시작 요청은 최초 등급을 필수로 받는다. 생성된 전사는 원본 녹음의 등급과 열람·처리 제한을 상속한다.

회사 자료는 기존 회사 관리자 또는 지정 등급 관리자가, 독립 조직 자료는 지정 등급 관리자가 기존 독립 승인 경로로 결정한다. 공유된 개인 자료도 개인 전용으로 취급하지 않으며 자료 자체에 고정된 독립 검토 배정만 재사용한다. 승인자는 요청·결정 시점에 모두 활성 계정·현재 열람 권한·독립성을 만족해야 한다. 연결 보고서의 검토 배정은 그 보고서에만 유효하며 원본 입력 자료의 등급 승인자로 승격하지 않는다. 배정 변경·후보 모호·자원 연결 근거 부족·권한 회수는 `unavailable`이다. 승인 배정으로 새 본문 grant를 만들지 않는다. 개인 전용 여부는 서버가 불변 생성 `work_context`, owner, 현재 공유 grant 및 연결 실행·입력 이력을 확인해 판정한다. 팀 가입만으로 context를 바꾸지 않으며, 맥락이 누락·모순되면 개인 전용 경로를 허용하지 않는다. 독립 승인 경로에서는 요청자 자기 승인을 금지하고 유효한 승인자가 없으면 하향을 적용하지 않는다. 개인 owner 확인은 승인 결정이 아니며 별도 `owner_confirmed` 상태·감사 이벤트로 기록한다. 오래된 정책 버전, 중복 멱등 키, 이미 종료된 요청은 409 충돌이며 새로운 영향 미리보기를 요구한다.

등급 변경은 보고서 완료·독립 결재 상태를 바꾸지 않는다. `private_finalize`는 개인 보고서 확정과 슬롯 해제만 수행한다. 기밀 등급 변경은 `finalized`/`approved` 상태, 승인 snapshot·파일, 외부 전달 상태를 수정하지 않는다.

원본 정책 버전이 바뀌면 연결된 검색 문서, 보고서 버전, 출력, 검수 결과, 알림, 백업 및 대기 Job을 reassessment_pending으로 전환한다. 재평가 중에는 결과를 숨기며 안전하게 판정할 수 없으면 blocked를 유지한다. 재평가가 완료되면 현재 정책 버전을 기록한다. Worker는 외부 호출 전과 결과 공개 전 정책을 다시 확인한다. 이미 외부에 접수된 송신은 회수되었다고 표시하지 않는다.

등급 변경, 정책 적용, 파생물 보류·복원·거부는 요청 상태·정책 버전·감사 이벤트를 하나의 트랜잭션에서 확정한다. 재평가 Job 등록은 정책 갱신과 원자적으로 연결하며 멱등하게 처리한다. 이벤트 기록 실패나 정책 버전 충돌은 전체 변경을 롤백한다. 감사 이벤트는 180일 보존한 뒤 파기한다.

## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.25 | 2026-12-24 | 상태별 데이터와 API 참조 기준 정정 |
| 1.24 | 2026-12-21 | 수동·예약 실행과 종료 조건, 개인 완료, 회사 업무 인계, 수신 확인, 증빙 판정, PC 출처 재지정과 관리자 복구 반영 |
| 1.23 | 2026-12-19 | 회사 PC 출처 designation·권한/version 경합·미확정 문서 승인 전이 추가 |
| 1.22 | 2026-12-18 | input_collection 역할 보완 대기·원자 교체와 완료 게이트 재검사 전이 추가 |
| 1.21 | 2026-12-18 | 예약 회차 설정 snapshot, 역할별 입력 준비·중복·보완 재개 전이 추가 |
| 1.20 | 2026-12-18 | 민감 WARN 확인 무효화 및 승인 후 전달 Job의 blocked·Dispatcher 재개 전이 추가 |
| 1.19 | 2026-12-17 | 백업 정책 재검증·임시 객체 정리와 동시 확정 직렬화 전이 추가 |
| 1.18 | 2026-12-17 | 회사 공용 AI 한도 검사·예약·정산·미확인 전이 추가 |
| 1.17 | 2026-12-17 | 개인 전용 owner 확인 상태와 맥락 판정·완료 분리 전이 추가 |
| 1.16 | 2026-12-16 | 보고서·회사·기밀 등급 전이 규칙을 본문에 통합 |
| 1.15 | 2026-12-16 | 문서 기밀 등급 요청·승인·만료와 재판정 전이 추가 |
| 1.14 | 2026-12-14 | 보고서·회사 계약 확장과 정식 계약 경로 연결 |
| 1.13 | 2026-12-04 | 종료된 업무의 AI 결과 불명확 보존과 별도 업무 실행·경합 규칙 명시 |
| 1.12 | 2026-12-03 | 개인 양식 버전과 고객 문의·답변 발송 상태 추가 |
| 1.11 | 2026-12-02 | 고정 버전 양식 실패·재시도와 공용 원본 삭제 제외 명시 |
| 1.10 | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신 |
| 1.9 | 2026-12-01 | 팀 삭제와 개인 AI 사용량의 독립 범위 명시 |
| 1.8 | 2026-11-30 | 팀 상태와 team_purge_tasks 실행 상태를 분리해 표시 |
| 1.7 | 2026-11-30 | 마지막 관리자 탈퇴와 독립 팀 삭제 작업 전이 추가 |
| 1.6 | 2026-11-30 | 기존 업무 전이 유지; 운영 권한·팀 제거 전이 갱신 |
| 1.5 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |
