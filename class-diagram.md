# 해줘 클래스 다이어그램

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.16 |
| 갱신일 | 2026-12-17 |
| 책임 | 코드 책임·공개 기능·모듈 의존 관계 |
| 기준 | [기능 요구사항 v3.16](feature-specification.md), [유스케이스 v2.13](use-cases.md), [시스템 구조도 v2.24](system-architecture.md), [API v1.27](api.md), [기술 스택 v1.15](tech-stack.md), ADR-003~005, [ADR-017](adr/ADR-017.md), [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md), [AGENTS.md](AGENTS.md) |
| 상태 | 현행 설계 기준 |

---

**목차**

- [1. 코드 책임과 배치 기준](#1-코드-책임과-배치-기준)
- [2. 인증·설정·업무 실행](#2-인증설정업무-실행)
- [3. Job·파일 처리 및 전사](#3-job파일-처리-및-전사)
- [4. 보고서·편집·결재](#4-보고서편집결재)
- [5. AI·렌더링 연결 코드](#5-ai렌더링-연결-코드)
- [6. 전달·증빙·알림](#6-전달증빙알림)
- [7. 백업·삭제·공통 트랜잭션](#7-백업삭제공통-트랜잭션)
- [8. 공개 의존 관계와 Worker 진입점](#8-공개-의존-관계와-worker-진입점)
- [9. 프런트엔드 함수·컴포넌트 책임](#9-프런트엔드-함수컴포넌트-책임)
  - [서비스 운영 관리 책임](#서비스-운영-관리-책임)
- [10. 추적 관계와 검증 범위](#10-추적-관계와-검증-범위)

## 1. 코드 책임과 배치 기준

모듈러 모놀리스(Modular Monolith)와 업무 기능별 구성(Vertical Slice)을 유지한다. 외부 기술 교체가 필요한 곳에만 Ports & Adapters를 사용한다. 그림은 책임과 공개 기능의 이름을 제시하며, 모든 클래스를 별도 파일·추상 클래스·Repository로 구현할 필요는 없다.

클래스명은 PascalCase, Python 메서드·필드는 snake_case, TS 함수·Hook은 camelCase를 사용한다. FastAPI 라우터와 Worker 진입점은 업무 모듈의 공개 기능을 호출한다.

상태는 [상태 전이](state-machine.md), 데이터는 [ERD](erd.md), 외부 계약은 [API 계약](api.md)과 [OpenAPI](openapi.yaml)를 기준으로 한다. 엔티티와 테이블을 1:1 클래스로 만들 필요는 없다. 업무 규칙은 ORM·FastAPI·외부 SDK와 분리한다. 공개 함수는 인증 정보, 대상 UUID, 예상 버전·실행권을 받고 명확한 도메인 결과 또는 전송용 데이터(DTO)를 반환한다.

```mermaid
classDiagram
    class ApiRouter
    class WorkerEntry
    class UseCase
    class DomainRule
    class Repository
    class UnitOfWork
    class ExternalPort
    class Adapter
    ApiRouter --> UseCase : 명령과 조회
    WorkerEntry --> UseCase : 작업 실행
    UseCase --> DomainRule : 규칙 검사
    UseCase --> Repository : 자체 데이터
    UseCase --> UnitOfWork : 트랜잭션
    UseCase --> ExternalPort : 필요 시 연결
    Adapter ..|> ExternalPort
```

| 위치 | 책임 |
|---|---|
| `app/main.py`, `app/bootstrap.py` | FastAPI 진입점 및 설정/연결 조합. `route_factory`는 경로/쿼리·세션/Origin/CSRF 사전 검사와 제한 본문 파싱, `dispatch`는 재인가·멱등·TX 확정 조율. 다른 모듈의 비공개 Repository를 꺼내 쓰지 않는다. |
| `app/use_cases/*_flow.py` | 현재 API의 모듈 공개 기능 조합: workflow/input/pc/settings/review/delivery. 새 업무 모듈 또는 별도 서비스가 아니다. 기존 소유권/공개 호출 규칙 유지. |
| `app/modules/<module>/` | 공개 use case/contract, 필요한 domain 규칙, 자체 저장소 접근 및 외부 연동 어댑터. 기존 11개 업무 모듈에 service_ops와 classification을 더해 총 13개 설계 모듈. |
| `app/platform/database/`, `queue/`, `storage/`, `observability/` | DB 세션·트랜잭션, Redis 전달, 파일 바이트, 계측 제공. 업무별 인가·승인·증빙 규칙을 포함하지 않는다. |
| `app/workers/` | Beat 요청, Job 전달·복구 및 실행 진입점. Job ID를 받아 공개 기능을 연결한다. Worker 추가 서비스 없음. |
| `app/core/` | 설정, 예외, 의존성 구성. 도메인 모듈의 내부 규칙을 복사하지 않는다. |

## 2. 인증·설정·업무 실행

### 분류 정책 공개 기능

| 유형 | 공개 기능·책임 | 협력 |
|---|---|---|
| ClassificationService | 현재 자원 정책 조회, 서버 계산 `change_mode`, `owner_confirmation=true` 개인 전용 owner 확인, 팀·회사·공유·혼합 자료의 기존 독립 결정, 단일 열람자 설정, 행위별 정책 판정, 영향 재평가 등록 | AuthService, ResourcePolicy, UseCase |
| ClassificationPolicy | 등급·지정 출처·현재 버전·단일 열람 옵션·지정 열람자·변경 상태를 표현한다. 이 값만으로 자원 접근을 허용하지 않는다. | ResourcePolicy |
| ClassificationSourceDefault | 출처·개인/회사/독립 조직 경계별 새 수집물 기본 등급과 정책 버전을 표현한다. 미설정은 미확정 L2다. | ClassificationService |
| ClassificationEvent | 요청·전후 정책·행위자·승인자·결과·시각을 담는 추가 전용 보안 감사 이벤트. 내용·제목·보호 값은 보관하지 않고 180일 후 파기한다. | ClassificationService |

ClassificationService는 기존 인증·업무 배정·resource grant, 불변 work_context, 공유 및 연결 입력 이력을 함께 확인한다. 미리보기는 `owner_confirmation`, `independent_review`, `unavailable` 중 `change_mode`를 계산한다. 공유 자료는 자원에 이미 고정된 독립 검토 배정만 재사용하고, 개인 전용 owner 확인은 `owner_confirmation=true`와 `owner_confirmed`로 독립 승인과 구분한다. 자원별 내용과 본문 저장은 document/report/lifecycle 책임으로 유지하며, 권한이 없으면 기존 비노출 응답을 유지한다. 요청 변경과 정책 버전 갱신·감사·영향 작업 보류는 UseCase가 원자적으로 조율한다. 모든 API와 Worker는 외부 효과 및 결과 공개 직전에 정책을 재확인한다.

```mermaid
classDiagram
    class AuthService {
        +authenticate(session) ActorContext
        +start_oauth(command) Redirect
        +complete_oauth(callback) User
        +get_integration(user_id, scope) Integration
        +revoke_integration(id)
        +logout(session)
    }
    class SettingsService {
        +get_settings(actor) Settings
        +update_settings(command) Settings
        +snapshot(owner_id) SettingsSnapshot
        +get_alert_policy(user_id) AlertPolicy
        +update_guide(command)
    }
    class WorkflowService {
        +start_workflow(command) StartResult
        +start_occurrence(occurrence_id)
        +select_next_run(owner_id, now) Run
        +acquire_slot(owner_id, run_id)
        +try_register_generation(run_id, input_facts) JobRef
        +release_slot(owner_id, run_id)
        +end_run(run_id)
        +register_job(spec) JobRef
    }
    class WorkflowRun {
        +id UUID
        +status RunState
        +advance(event)
        +block(stage, reason)
        +end()
    }
    class ActiveSlot {
        +owner_id UUID
        +run_id UUID
    }
    class ScheduleService {
        +create_schedule(command)
        +update_schedule(command)
        +resolve_local_occurrence(local_time, timezone) datetime
        +register_due_occurrences(now)
        +cancel_occurrence(id)
    }
    WorkflowService --> AuthService
    WorkflowService --> SettingsService
    WorkflowService --> WorkflowRun
    WorkflowService --> ActiveSlot
    ScheduleService --> WorkflowService
```

| 클래스 | 공개 기능과 책임 |
|---|---|
| `AuthService` | `authenticate`: 세션 인증 |
| `AuthService` | `start_oauth`, `complete_oauth`: 동의 시작과 인증 완료 |
| `AuthService` | `get_integration`, `revoke_integration`: 연동 권한 조회와 해제 |
| `AuthService` | `logout`: 세션 종료 |
| `SettingsService` | `get_settings`, `update_settings`: 설정 조회와 변경 |
| `SettingsService` | `snapshot`: 작성자의 소유 범위와 선택 가능 여부를 확인하고 실행용 설정·양식 버전을 고정 |
| `SettingsService` | `get_alert_policy`: 수신자 알림 정책 조회 |
| `SettingsService` | `update_guide`: 가이드 진행 저장 |
| `WorkflowService` | `start_workflow`, `start_occurrence`: 즉시 업무·예약 회차 시작 |
| `WorkflowService` | `select_next_run`: 공통 대기 순서 선택 |
| `WorkflowService` | `acquire_slot`, `release_slot`, `end_run`: 슬롯 획득·해제와 실행 종료 |
| `WorkflowService` | `try_register_generation`: 전체 입력 준비 확인 후 생성 Job 등록 |
| `WorkflowService` | `register_job`: 영속 작업 등록 |
| `ScheduleService` | `create_schedule`, `update_schedule`: 일정 생성·수정 |
| `ScheduleService` | `resolve_local_occurrence`: 현지 예약 시각 해석(DST 포함) |
| `ScheduleService` | `register_due_occurrences`: 예정 회차 중복 없이 등록 |
| `ScheduleService` | `cancel_occurrence`: 회차 취소 |
| `WorkflowRun`, `ActiveSlot` | 실행 상태 전이(`advance`), 단계 차단(`block`), 종료(`end`), 소유자별 활성 실행 연결. |

상태 전이 2~4절 및 ERD의 해당 테이블을 기준으로 저장한다. 공통 대기 순서와 슬롯 제약은 `WorkflowService`, 시각 해석과 회차 중복 방지는 `ScheduleService`가 담당한다.

`ActorContext`는 인증된 사용자 ID·세션·조직 관리 범위다. 계정에 고정된 결재 역할이 아니며, 자원별 인가는 담당 모듈에서 검사한다. `SettingsSnapshot`은 실행에 사용한 설정·양식 버전의 고정 기록이다.

**인증과 권한의 위임**

`AuthService.authenticate`가 API 1절의 절대·유휴 만료, 회수, CSRF/Origin과 실제 사용자 활동을 검사한다. OAuth state/nonce/PKCE는 일회용으로 소비한다. `AuthService.get_integration`은 요청 목적별 OAuth 승인 범위를 확인하고 비밀을 서버 코드에서만 사용한다. 사용자별 업무 인가·버전 검사 및 오류 해결 역할의 판정은 해당 공개 use case의 책임이다.

로그인·로그아웃 또는 계정 전환을 자원 삭제와 혼동하지 않는다.

현행 함수 대응: `app/main.py.authenticate_request`는 DB 세션 및 선택 계정 일치 검사; `bounded_stream`/`route_factory`는 파싱 전 사전 인가 및 최대 바이트/파일·필드 개수 제한; `oauth.start`는 브라우저 쿠키 해시를 포함한 Redis state 등록; `oauth.exchange_callback`은 동일 브라우저 검증·원자 GETDEL·OIDC 교환; `oauth.callback`은 외부 교환/암호화를 DB 쓰기 TX 밖에서 수행하고 현재 권한·폐기 상태 재검증 후 세션 교체를 담당한다. 실제 구현은 공개 함수 중심이며 `AuthService` 그림은 논리 책임이지 클래스 파일 존재의 단언이 아니다.

## 3. Job·파일 처리 및 전사

```mermaid
classDiagram
    class JobService {
        +register_job(spec) JobRef
        +due_jobs(now) JobRef[]
        +reserve_dispatch(job_id)
        +mark_published(job_id)
        +claim(job_id, worker_id) JobLease
        +renew(lease)
        +finish(lease, result)
        +record_failure(lease, error_info)
        +recover_expired(now)
    }
    class Job {
        +id UUID
        +status JobState
        +lease_epoch int
        +lease_until datetime
        +attempt_count int
        +error_info Error
        +transition(event)
    }
    class JobAttempt {
        +effect_started_at datetime
        +mark_effect_started()
        +record_outcome(outcome, error_info)
    }
    class JobLease {
        +job_id UUID
        +epoch int
        +owner str
        +until datetime
    }
    class QueuePublisher {
        +publish(job_id)
    }
    class WorkerEntry
    JobService --> Job
    Job --> JobAttempt
    JobService --> JobLease
    WorkerEntry --> JobService
    WorkerEntry --> QueuePublisher
```

| 클래스·메서드 | 책임 |
|---|---|
| `JobService.register_job` | 업무 변경과 함께 Job 등록 |
| `due_jobs`, `reserve_dispatch`, `mark_published` | 전달 후보 조회, 전달 예약, 발행 기록 저장 |
| `claim`, `renew` | DB 실행권 획득·갱신 |
| `finish`, `record_failure` | 실행권 검증 후 결과·오류 확정 |
| `recover_expired` | 만료 실행권과 외부 효과 기록 검사 후 복구 |
| `Job.transition` | 개별 작업 상태 변경 |
| `JobAttempt.mark_effect_started`, `record_outcome` | 외부 효과 시작과 시도 결과 기록 |
| `JobLease` | Job ID·실행권 번호(epoch)·담당 Worker·만료 시각 |
| `QueuePublisher.publish` | Job ID를 Redis에 발행 |

`JobService`는 workflow 소유이며 `QueuePublisher`는 platform/queue에 둔다. Worker 진입점이 둘을 연결한다. Job은 Redis에 직접 의존하지 않는다. DB 실행권, ACK, 결과 불명확의 전이는 상태 전이 6절, 오류 필드는 API 2절을 따른다. 외부 호출 전 시도 기록을 확정하고 외부 호출 동안 DB 잠금을 유지하지 않는다. 상태 전이 6절의 종류별 최대 시도 시간·실행권·갱신 설정을 적용한다.

`JobService`가 epoch·만료·시도 마감을 검사하고, Worker 진입점이 갱신·안전 종료를 실행한다. 외부 효과의 결과 대조는 해당 어댑터에 위임하며 미접수 증거 없이 재실행하지 않는다.

```mermaid
classDiagram
    class DocumentService {
        +select_input(command) InputItem
        +complete_selection(run_id, modes) InputReadiness
        +get_input_readiness(run_id) InputReadiness
        +retry_or_exclude(command) InputItem
        +collect(input_id, lease)
        +extract(version_id, lease)
        +track_changes(source_id)
        +diff(left_id, right_id)
        +restore(command)
        +get_source_ref(actor, version_id)
    }
    class TranscriptionService {
        +start_recording(command) Recording
        +store_chunk(command) Recording
        +finish_recording(command)
        +transcribe(recording_id, lease)
        +get_transcript(actor, id) Transcript
        +update_dictionary(command)
    }
    class FileStorage {
        +reserve(owner_id, upload_input) Upload
        +release_reservation(upload_id)
        +calculate_logical_usage(owner_id) int
        +put_staged(upload_id, stream)
        +attach_ref(upload_id, resource)
        +read_bytes(blob_id)
        +purge_if_unreferenced(blob_id)
    }
    class DocumentExtractor {
        <<interface>>
        +extract(stream, format) ExtractedDocument
    }
    class SpeechRecognizer {
        <<interface>>
        +transcribe(audio, dictionary) TranscriptResult
    }
    class PdfPlumberAdapter
    class FasterWhisperAdapter
    DocumentService --> FileStorage
    DocumentService --> DocumentExtractor
    TranscriptionService --> FileStorage
    TranscriptionService --> SpeechRecognizer
    PdfPlumberAdapter ..|> DocumentExtractor
    FasterWhisperAdapter ..|> SpeechRecognizer
```

| 클래스 | 공개 기능과 책임 |
|---|---|
| `DocumentService` | `select_input`, `complete_selection`: 대상 지정과 선택 종료 |
| `DocumentService` | `get_input_readiness`: 전체 선택 입력 준비 여부 조회 |
| `DocumentService` | `retry_or_exclude`: 실패 자료 재확보 또는 명시 제외 |
| `DocumentService` | `collect`, `extract`: 자료 확보와 본문 추출 |
| `DocumentService` | `track_changes`, `diff`, `restore`: 변경 추적·비교·복원 |
| `DocumentService` | `get_source_ref`: 허용 원문 근거 조회 |
| `TranscriptionService` | `start_recording`, `store_chunk`, `finish_recording`: 녹음 시작·조각 저장·종료 |
| `TranscriptionService` | `transcribe`, `get_transcript`: 자동 전사와 읽기 전용 조회 |
| `TranscriptionService` | `update_dictionary`: 팀 단어집 변경 |
| `FileStorage` | `reserve`, `release_reservation`: 논리 용량 예약·해제 |
| `FileStorage` | `calculate_logical_usage`: 사용자별 논리 참조 사용량 산정 |
| `FileStorage` | `put_staged`, `attach_ref`: 임시 바이트 저장·참조 확정 |
| `FileStorage` | `read_bytes`, `purge_if_unreferenced`: 내부 읽기·유효 참조 없는 객체 정리 |
| `DocumentExtractor.extract` | 허용 바이트를 본문·표·근거 위치로 변환. PdfPlumberAdapter는 텍스트 PDF 경로를 구현한다. |
| `SpeechRecognizer.transcribe` | 검증 음성과 단어집으로 원문·자동 보정·시간 구간 생성. FasterWhisperAdapter가 선정 STT를 연결한다. |
| PC command 연결 | workflow가 요청·실행권·결과를 관리하고 실제 파일 조작은 활성 브라우저가 수행한다. |

자료·녹음 상태와 용량 한도는 상태 전이 4절 및 ERD의 파일·입력 계약에 따른다. `FileStorage`는 논리 참조별 권한을 업무 모듈에서 확인한 후 호출하며, 증빙 파일 용도는 제공하지 않는다.

- `Recording`: 조각 ID·순서·수신 확인·코덱·누락 범위 관리. `Transcript`는 읽기 전용 성공 결과다.
- `InputItem`: 실제 입력 출처·참조·실패·제외 기록. `get_input_readiness`는 잠긴 실행에서 선택 종료, 목록 확정, 모든 비제외 입력과 전사 유효성, 방식별 0건 해결 여부를 반환한다.
- API/Worker 진입점은 이 사실과 입력·양식·모델·프롬프트·단어집 고정 정보를 `try_register_generation`에 넘긴다. 같은 트랜잭션에서 Job을 등록하며 workflow는 document 내부 저장소를 참조하지 않는다.
- `read_bytes`는 서버 내부 기능이다. HTTP 다운로드는 자원 권한과 기한을 검사한 뒤 호출한다.

### 기존 공개 기능 보완

기존 모듈 소유 구조와 역할을 유지한다. `workflow.start_workflow`/PC 수집/GoogleAdapter는 실행 시 고정한 `title_query`를 적용한다. `document.change_impacts`는 사용된 원본 버전에서 변경 영향을 계산한다.

`transcription.dictionary_for_run`은 조직의 양식 범위(버전 ID 또는 공용 양식 키) 활성 버전을 먼저, 조직 공통 범위를 다음으로 선택하며 동일 우선순위 복수 후보는 오류로 해결을 요청한다. 개인 양식에는 해당 양식 버전 ID로 지정한 범위만 일치시키며 이름이 같은 공용 키는 적용하지 않는다. `fixed_dictionary`는 실행 시 고정한 버전과 현재 조직 권한을 재검사한다. 보고서 검수 조회는 정식본/임시본의 edit/draft 쌍을 구분한다. PDF 렌더러는 공개 범위로 투영된 구조화 표를 출력한다.

`GoogleAdapter`는 저장 전 제공자 ID 할당, 동일 ID 조회 및 만료 토큰 갱신을 담당한다. `workers.engine`은 Job 종류별 실행 한도, `workers.reconciliation`은 읽기 전용 대조를 담당한다. `platform/storage/files.py`의 staged 물리 삭제 예약·후속 정리는 DB 확정 후 삭제를 보장하는 데 사용한다. 전체 모듈 경계 정합화와 운영 검증은 별도 미완 상태이다.

## 4. 보고서·편집·결재

```mermaid
classDiagram
    class ReportService {
        +generate_report(run_id, lease) Revision
        +validate_confirmed_body(revision_id) ConfirmedReportBody
        +prepare_outputs(command) JobRef
        +check_report(target, lease) CheckResult
        +start_edit(command) EditSession
        +save_draft(command) EditSession
        +commit_edit(command) Revision
        +apply_choice(command) EditSession
        +get_approval_inputs(revision_id)
        +restore(command) Revision
    }
    class Revision {
        +id UUID
        +version_no int
        +title str
        +body ReportBody
        +delivery_config DeliveryConfig
    }
    class EditSession {
        +base_revision_id UUID
        +draft_version int
        +dirty bool
        +status EditState
        +heartbeat()
        +save(expected_version, draft)
        +pause_for_approval(approval_id)
        +choose(choice)
    }
    class ReviewService {
        +assign_reviewer(command)
        +request_review(command) ReviewSummary
        +get_frozen_outputs(review_id) Output[]
        +approve(command: ReviewApprove) Approval
        +reject(command: ReviewReject) ReviewSummary
        +get_approval(approval_id) ApprovalSnapshot
    }
    class ApprovalSnapshot {
        +id UUID
        +revision_id UUID
        +snapshot_sha256 str
        +approved_at datetime
    }
    class WorkflowService
    ReportService --> Revision
    ReportService --> EditSession
    ReportService --> WorkflowService
    ReviewService --> ReportService
    ReviewService --> WorkflowService
    ReviewService --> ApprovalSnapshot
    ApprovalSnapshot --> Revision : 승인 대상 고정
```

| 공개 기능 | 책임과 결과 |
|---|---|
| `report.generate_report` | 고정 입력과 실행권으로 최초 정식 Revision 생성 및 최초 검수 Job 등록. |
| `report.validate_confirmed_body` | 승인 가능한 본문·필수값·담당자·권한 검사. |
| `report.check_report` | Revision 또는 임시 저장본의 허용 검수 후보와 근거 반환. 본문을 자동 수정하지 않는다. |
| `report.start_edit` | 예상 Revision·관찰한 검토/승인 상태로 편집 시작. |
| `report.save_draft`, `heartbeat` | 임시 저장 버전과 편집 신호를 각각 갱신. |
| `report.commit_edit` | 변경을 정식 Revision으로 확정. |
| `report.apply_choice`, `cancel_edit` | 승인 선행 후 작성 계속 또는 중단. 계속은 슬롯 확보/대기 뒤 재개. |
| `report.diff`, `restore` | 버전 비교 또는 새 정식 버전 복원. |
| `report.prepare_outputs` | 서버 계산 audience_key·config_digest 기준으로 대상별 PDF·실제 첨부 준비. 서버에서 숨김 정보 제거. |
| `report.get_approval_inputs` | 고정 출력·첨부·확정 본문 등 승인 입력 제공. |
| `EditSession.heartbeat`, `save` | 편집 신호와 실제 임시 변경 기록을 분리. |
| `EditSession.pause_for_approval`, `choose` | 승인 선행 시 편집 중단·작성자 선택 상태 관리. |
| `review.assign_reviewer` | 가입 독립 검토자 배정, 이전 권한 회수. |
| `review.request_review`, `get_frozen_outputs` | 검토 요청과 출력 ID·구성 해시 고정, 동일 출력 조회. |
| `review.reject` | 예상 버전·실제 항목·사유 확인 후 반려 기록. |
| `review.approve` | 최신·미확정 변경·독립 권한·필수값·고정 출력 검사 후 승인. 새 PDF를 만들지 않는다. |
| `review.get_approval` | 승인 ID 기준 고정 스냅샷 제공. |

각 메서드의 입력·출력 계약은 API 3~4절과 상태 전이 5절을 따른다.

`ReportService`는 review 내부를 직접 참조하지 않는다. API/Worker 진입점이 승인 선행 여부와 이전 검토 요청의 대체(`superseded`) 처리를 각 공개 기능으로 조율한다. 승인·후속 Job·슬롯 해제는 호출자의 단일 트랜잭션으로 확정한다.

실제 제목·본문·전달 구성의 정식 변경은 report가 Revision으로 저장한다. 버전 표시 방식은 settings가 담당하며 기존 승인 스냅샷·출력 바이트·해시를 다시 쓰지 않는다.

## 5. AI·렌더링 연결 코드

```mermaid
classDiagram
    class ReportService
    class ReportGenerator {
        <<interface>>
        +generate(context, schema) ReportBody
    }
    class ReportInspector {
        <<interface>>
        +check(body, context, sections) CheckResult
    }
    class OpenAIReportAdapter
    class PdfRenderer {
        +render(body, disclosure, author) OutputBytes
    }
    class InputSelector {
        +select(valid_sources, budget) InputContext
        +fallback_if_missing(context)
    }
    ReportService --> ReportGenerator
    ReportService --> ReportInspector
    ReportService --> PdfRenderer
    ReportService --> InputSelector
    OpenAIReportAdapter ..|> ReportGenerator
    OpenAIReportAdapter ..|> ReportInspector
```

- `ReportGenerator.generate`는 구조화 초안을, `ReportInspector.check`는 수정 후보와 근거를 반환한다. 하나의 `OpenAIReportAdapter`로 구현할 수 있다. 모델 ID는 `GENERATION_MODEL`, `REVIEW_MODEL` 설정과 기술 스택/ADR을 따른다.
- `InputSelector.select`는 전체 준비된 고정 입력에서 허용 근거를 구성한다. `fallback_if_missing`은 ADR-004의 중요 근거·부정 표현 누락 시 전체 유효 본문으로 복귀한다. `ReportService`는 상태 전이 4절의 입력/출력 및 모델별 실제 한도, 비용 상한을 검사하고 workflow의 공개 Job 기능에 비용 예약·사용량을 전달한다. 초과하면 Job을 해결 대기로 기록한다. 다른 자료를 조용히 제외하지 않는다.
- `OpenAIReportAdapter`는 요청/응답 ID와 실제 제공자 사용량을 반환하며, 제공자 SDK의 숨은 재시도를 비활성화해 기존 Job 최대 시도 횟수와 비용을 초과하지 않게 한다. 확인할 수 없는 사용량은 0으로 반환하지 않는다. 형식·의미·검수 오류를 구분하고 성공한 생성은 반복하지 않는다.
- `PdfRenderer.render`는 고정된 양식 버전의 DOCX에 수신자별로 허용된 본문과 반복 행을 매핑해 PDF를 만든다. 보고서 본문은 변경하지 않는다. ReportService가 승인용 고정 해시·첨부를 검사한다. 숨긴 내용은 PDF 텍스트 계층과 메타데이터에도 넣지 않는다.

**보고서 PDF 초기 출력 계약**

| 항목 | 설정 |
|---|---|
| 용지 | A4 세로 |
| 글꼴 | 나눔고딕 Regular·Bold 정적 TTF. 사용·재배포·PDF 포함 허용 확인, 필요한 한글·기호 글리프와 실제 임베딩 검사. |
| 본문 | 11pt / 줄 간격 15pt |
| 여백 | 좌우·상단 18mm, 하단 22mm |
| 작성자 표시 | 모든 페이지 우측 하단 9pt, 본문·표와 분리된 하단 영역. 인증된 작성자 이름을 고정한다. |
| 페이지 | 문단·긴 표의 자동 줄바꿈·페이지 분할, 표 머리글 반복. 지나치게 긴 행은 안전하게 분할한다. 이름/행이 길어도 잘라내거나 겹치게 하지 않는다. |
| 검증 | 누락 글리프·비정상 레이아웃·분할 불가·폰트 오류 시 출력 준비 실패로 기록하고 검토 요청을 차단한다. 임의 대체 글꼴로 이미 검토한 출력물을 교체하지 않는다. |

위 기준은 4종의 DOCX 매핑 후에도 적용한다. 실제 한글 PDF에서 글꼴 포함 여부, 반복 행의 페이지 분할 및 출력값을 검사한다. 검토한 PDF, 승인 고정 PDF, 실제 발송 PDF는 동일 바이트·SHA-256을 사용한다.

## 6. 전달·증빙·알림

```mermaid
classDiagram
    class DeliveryService {
        +send_message(message_id, lease)
        +store_backup(task_id, lease)
        +reconcile(job_id, evidence)
        +get_received(actor, recipient_id)
        +confirm_receipt(actor, recipient_id)
    }
    class ReviewService
    class ReportService
    class EvidenceService {
        +activate(approval_id, acceptance)
        +evaluate_system_event(task_id, event_ref)
        +submit(command) EvidenceSubmission
        +validate(task_id, submission_id_or_event_ref)
        +judge(command) EvidenceDecision
    }
    class EvidenceRuleValidator {
        +validate(context) RuleDecision
        +validate_delivery(context) RuleDecision
        +validate_gmail_send(context) RuleDecision
        +validate_receipt(context) RuleDecision
    }
    class ReminderService {
        +create_request(condition)
        +acknowledge(actor, request_id) Confirmation
        +close_if_satisfied(request_id)
        +get_workflow_preference(actor, workflow_id)
        +set_workflow_preference(command)
        +notify(delivery_id, lease)
        +correct_confirmation(command)
    }
    DeliveryService --> ReviewService
    DeliveryService --> ReportService
    EvidenceService --> DeliveryService
    EvidenceService --> ReviewService
    EvidenceService --> EvidenceRuleValidator
    ReminderService --> EvidenceService
    ReminderService --> DeliveryService
```

| 공개 기능 | 책임과 결과 |
|---|---|
| `delivery.send_message` | 승인 ID·고정 메시지·실행권을 검사해 Gmail 발송 및 목적지별 접수 결과 기록. |
| `delivery.store_backup` | 승인별 목적지에 PDF·JSON·manifest 저장, 구성 파일별 성공 유지. |
| `delivery.reconcile` | 접수 불명확 결과를 제공자 근거와 대조. 확인 없는 자동 재발송 금지. |
| `delivery.get_received`, `record_view` | 전달 당시 가입자의 허용 승인 보고서·첨부 조회 및 열람 기록. |
| `delivery.confirm_receipt` | 해당 인증 수신자 본인의 명시 수신 확인 기록. |
| `evidence.activate` | 고정 역할 관계와 실제 핵심 대상 접수 결과로 증빙 요청 활성화. |
| `evidence.evaluate_system_event` | 선행·신규 Gmail 접수 또는 명시 수신 확인 근거 검증. |
| `evidence.submit` | 배정 담당자의 링크·설명·정의된 값 제출 저장. 파일 업로드 없음. |
| `evidence.validate` | 정해진 규칙 또는 시스템 이벤트 검사, 제출·이벤트 중복 방지. |
| `evidence.judge` | 독립 가입 검토자의 판정·근거 기록. 자기 판정 금지. |
| `EvidenceRuleValidator.validate` | 고정 조건과 허용된 매개변수의 규칙 판정. |
| `validate_delivery`, `validate_gmail_send`, `validate_receipt` | 규칙 A 전달, B Gmail 접수, C 가입 수신자의 명시 확인. |
| `reminder.create_request` | 도메인 완료 조건이 연결된 요청 등록. |
| `reminder.acknowledge` | 일반 명시 확인만 기록. 완료 상태는 변경하지 않는다. |
| `reminder.close_if_satisfied` | 담당 도메인의 완료 조건이 충족된 요청 종료 및 후속 예약 취소. |
| `reminder.get_workflow_preference`, `set_workflow_preference` | 수신자 본인의 업무별 간격 조회·설정. |
| `reminder.notify` | 최신 제외·부재·간격·완료 조건 검사 후 채널 메시지 발행. |
| `reminder.correct_confirmation` | 권한과 확인 기회를 검사하여 관리자 정정 기록. |

`EvidenceRuleValidator`는 규칙 A/B/C만 사용한다. 진위·주관 판단은 독립 검토자의 책임이다. 활성화 조건·가입 시점·증빙의 의미는 BR-10/11 및 상태 전이 7~8절을 따른다. 채널 메시지는 최소 정보·인증 링크·공개 HTTPS 마스코트 이미지를 포함하고, 웹앱은 공통 알림 UI를 사용한다. 이미지 실패가 안내·인증 링크 또는 상태 처리에 영향을 주지 않는다.

`GmailSender`, `DriveStorage`, `MessageChannel`은 제공자별 좁은 연결 계약이다. `accepted/succeeded`(접수/성공), `confirmed_failure`(확정 실패), `unknown`(결과 불명확)을 구분하고 비밀·원문 예외를 노출하지 않는다. PC 저장은 활성 브라우저 command로 수행한다. delivery에서 evidence/reminder를 직접 호출하지 않고 후속 Job 및 Worker 진입점으로 연결한다.

`DeliveryService`의 외부 전송·저장 어댑터는 제공자별 실제 접수 식별자와 응답 확실성만 반환한다. 상태 전이 7절의 30초/2분/10분 대조 조건을 적용하며, 조회 권한이 없으면 unknown을 유지한다. Gmail 읽기 권한을 새로 요청하지 않는다. Drive 바이너리는 미리 확보한 대상 ID로 저장·확인하고, PC 저장은 실제 파일의 크기·SHA-256을 대조한다. 알림 채널은 기존 허용 응답/메시지 ID만 사용한다.

`EvidenceService`의 규칙 판정과 `ReminderService`의 요청 종료·채널 전송 기록은 기존 공개 기능으로 각각 처리한다.

## 7. 백업·삭제·공통 트랜잭션

```mermaid
classDiagram
    class LifecycleService {
        +prepare_backup(revision_id)
        +verify_backup(command) BackupCheck
        +choose_pdf_only(command) BackupPreservationChoice
        +register_backup(command)
        +preview_deletion(command)
        +export_team_backup(command) ZipStream
        +confirm_deletion(command)
        +expire_due(now)
        +purge(task_id, lease)
        +purge_team(task_id, lease)
        +detach_expired_relations(target_id)
    }
    class TeamPurgeWorker {
        +run_due(now)
        +claim(task_id, lease)
        +execute(task_id, lease)
    }
    class ManifestSigner {
        <<interface>>
        +sign(manifest) Signature
        +verify(manifest, signature) bool
    }
    class FileStorage
    class ReportService
    class DocumentService
    class DeliveryService
    class ReminderService
    class AuthService
    LifecycleService --> ManifestSigner
    LifecycleService --> FileStorage
    LifecycleService --> ReportService
    LifecycleService --> DocumentService
    LifecycleService --> DeliveryService
    LifecycleService --> ReminderService
    LifecycleService --> AuthService
    TeamPurgeWorker --> LifecycleService
```

| 공개 기능 | 책임 |
|---|---|
| `LifecycleService.prepare_backup` | 허용 버전의 백업 구성 준비 |
| `verify_backup` | PDF 보존과 복구 구성·무결성·복원 가능 여부 분리 검증 |
| `choose_pdf_only` | 대상 버전의 PDF 단독 보존 선택과 복구 경고 종료 |
| `register_backup` | 서명·해시·권한을 검증하고 재등록 |
| `preview_deletion` | 계정 탈퇴의 영향 범위와 마지막 관리자 팀을 미리보기 |
| `export_team_backup` | 마지막 관리자의 요청을 재검사하고 허용된 팀 자료만 다운로드 응답으로 제공. 서버 장기 사본 없음. |
| `confirm_deletion` | 영향 digest·팀 revision·마지막 관리자 여부를 다시 확인하고 계정·팀 접근 차단과 개인/팀 삭제 작업 등록을 같은 TX에서 확정 |
| `expire_due`, `purge` | 독립 만료 확인 및 저장소별 물리 정리 |
| `purge_team` | 계정·세션·개인 삭제 작업과 독립적으로 팀 데이터와 사용량 귀속을 정리하고 실패 단계를 재시도 |
| `detach_expired_relations` | 유효한 하위 관계 확인 및 만료 콘텐츠·식별정보 제거 |
| `ManifestSigner.sign`, `verify` | 복구용 목록 서명과 검증 |

lifecycle은 각 모듈의 공개 기능으로 처리하며 내부 ORM에 직접 접근하지 않는다. 전체 의존성은 시스템 구조도 4.4절을 따른다. 실제 KMS 키·권한과 모든 FK 삭제 조건은 후속 인프라/보안·DDL 검증 대상이다. 외부 사본은 임의 회수하지 않는다.

`UnitOfWork`는 platform/database의 트랜잭션 경계다. API/Worker 또는 복합 업무 기능이 세션을 열고 각 모듈의 공개 기능을 같은 세션으로 호출한다. 모듈은 중간 commit하지 않는다. 승인·Job·슬롯, 파일 예약·참조, 상태 변경 번호를 각 계약에 따라 함께 확정한다. 외부 호출은 트랜잭션 밖에서 실행하고 결과 저장 전에 권한·삭제·실행권을 재검사한다.

생성·변경 시각은 ERD의 개별 테이블 정의에 따라 서버가 같은 저장 트랜잭션에서 기록하며, 별도 공통 컬럼 상속 계층은 추가하지 않는다.

삭제는 `lifecycle`이 ERD 10절 및 개별 FK 표의 순서를 조율하되 업무 데이터의 물리 변경은 각 소유 모듈 공개 기능이 한다. `FileStorage`는 논리/실행 참조 0을 소유 모듈의 검증 결과로 확인한 후 바이트를 정리한다. 최소 관계 행·선택 FK 해제·유효 자식 보존과 계정 탈퇴의 처리 결과를 구분한다. 백업 복구 환경의 외부 접근 차단·삭제 근거 대조는 인프라/보안팀과 연결한다.

### 외부 연동 및 저장소 복구 책임

- auth `revocation.enqueue / process_due / ensure_reconnect_allowed`는 탈퇴 이후에도 가능한 보호 토큰 폐기를 조율한다. GoogleAdapter.revoke 및 ChannelAdapter.revoke가 실제 외부 제공자를 담당한다. 기존 연동을 재활성화하지 않는다.
- lifecycle `backup_snapshot / ensure_package / execute_prepare`는 서명 전후의 버전/해시와 실행권을 검사하며 ManifestSigner 호출은 DB 쓰기 TX 밖에서 수행한다. delivery `execute_store / execute_check`는 이 공개 기능을 재사용한다.
- storage `queue_orphan_objects` 및 `S3Storage.delete`는 실제 참조 없는 관리 키의 삭제 예약·특정 키 버전 정리를 수행한다. workflow `reconciliation`은 기존 성공 및 미확인 효과를 분리한다. 업무 모듈 수는 유지한다.

### 백업 재등록 및 대조 책임

- lifecycle `backup_uploads`는 인증된 소유자·예약을 고정한다. `verify_backup_uploads`는 외부 저장소 및 서명 검증을 DB TX 밖에서 수행한다. `import_backup`은 현재 세션·권한·기한과 예약 스냅샷을 다시 검사하고 확정한다. `command_replay.replay`는 `command_keys.result_context`에 저장된 참조만 현재 권한 검사 후 반환한다.
- workflow `reconcile_unknown`은 저장된 제공자 접수 증거나 읽기 가능한 대상만 대조 예약한다. lifecycle `expire_temporary`와 delivery `refresh_pc_storage_status`는 만료된 PC 대조 실행권을 종결하고 남은 횟수 안에서 새 읽기 명령을 예약한다.

## 8. 공개 의존 관계와 Worker 진입점

| 사용 모듈 | 사용할 수 있는 공개 기능 제공 모듈 |
|---|---|
| auth | 없음 |
| settings | auth |
| workflow | auth, settings |
| document | auth, settings, workflow |
| transcription | auth, settings, workflow, document |
| report | auth, settings, workflow, document, transcription |
| review | auth, workflow, report |
| delivery | auth, settings, workflow, report, review |
| evidence | auth, workflow, review, delivery |
| reminder | auth, settings, workflow, review, delivery, evidence |
| lifecycle | auth, settings, workflow, document, transcription, report, review, delivery, evidence, reminder |
| service_ops | auth, workflow, 공통 저장 기능 |

화살표와 표는 공개 기능 사용 방향이다. 실행 순서나 다른 모듈의 ORM 참조를 허용하지 않는다.

| Worker 진입점 | 담당 호출 |
|---|---|
| `schedule_tick` | ScheduleService로 예정 회차 등록/대기 및 실행 가능 회차 시작 |
| `dispatch_due_jobs` / `recover_jobs` | JobService로 DB 전달 대상/만료 실행권 확인, QueuePublisher로 Job ID 발행 |
| `execute_job(job_id)` | JobService.claim → 해당 모듈 공개 use case → 결과/후속 Job 확정 |
| `run_pc_command` | workflow의 PC command 생성/결과 확인, document/delivery/lifecycle 공개 기능에 결과 전달 |
| 상태 변경 번호 갱신 | 별도 Worker 진입점/메시지 서비스 없음. 실제 업무 변경과 함께 사용자별 state_version 증가; FastAPI가 SSE 갱신 신호 제공 |

`app/workers/`는 Job 종류별 공개 함수를 등록한다. `register_job(kind,target_id,effect_key,owner_id,workflow_id?,run_id?,input_ref)`는 영속 Job을 만들고 `execute_job`은 실행권 확보 후 결과·후속 등록을 확정한다. Job별 상속 계층이나 별도 서비스는 강제하지 않는다. 큐 분류와 동시 실행량은 구현 측정 및 인프라 담당 범위다.

**공개 기능의 직접 처리·위임·조율**

| 조율 책임 | 직접 처리 | 위임 및 트랜잭션 경계 |
|---|---|---|
| `WorkflowService`, `JobService` | 슬롯·회차·실행권·Job 상태 | 설정 고정은 settings 공개 기능. 자료·AI·외부 작업은 Worker 진입점이 해당 모듈 공개 기능 호출. |
| `DocumentService`, `TranscriptionService` | 전체 입력 준비·자료/음성 상태 | workflow에 입력 준비 사실 및 Job 등록 위임. 원문 저장·추출·전사 결과는 자신의 책임. |
| `ReportService` | JSON·Revision·편집·출력·AI 입력/비용 판단 | workflow Job 공개 기능으로 예약/기록. 실제 생성·검수·렌더링은 기존 연결 코드. |
| `review` 공개 승인 기능 | 독립 검토·승인 스냅샷 | report 공개 검증, workflow 후속 Job 등록·슬롯 해제를 같은 TX에서 조율. delivery 직접 호출 없음. |
| `delivery` 공개 전송 기능 | 접수·저장·수신 확인·대조 | review/report 공개 고정 자료 검증, workflow Job 기록. evidence/reminder의 규칙 실행은 Worker가 후속 Job으로 연결. |
| `evidence`, `reminder` 공개 기능 | 증빙 판정, 요청 상태·알림·확인 | 허용 delivery/review/evidence 등 공개 결과 확인. 다른 모듈의 상태를 직접 변경하지 않는다. |
| `lifecycle` 공개 기능 | 백업·복원·삭제 조율 | 각 데이터 소유 모듈에 접근 차단·정리·결과 기록 위임. 물리 저장 기술은 platform을 사용. |

FastAPI/Worker 진입점은 공개 기능을 조합하지만 업무별 공개 책임을 유지하고 신규 서비스 운영 모듈 service_ops 외 별도 오케스트레이션 계층을 추가하지 않는다. 같은 TX 참여 함수는 중간 commit을 하지 않는다. 외부 효과 호출과 DB 기록 경계를 분리한다.

## 9. 프런트엔드 함수·컴포넌트 책임

React에 별도 객체지향 계층을 강제하지 않는다. 아래 구조는 기능의 호출 관계이며 `app → features → shared` 및 필요한 직접 `app → shared`만 사용한다.

```mermaid
classDiagram
    class DashboardPage
    class ReviewPage
    class ReportEditor
    class FeatureApi {
        +query()
        +mutate(command)
    }
    class QueryClient
    class HttpClient
    class EventConnection
    class BrowserAdapters
    DashboardPage --> FeatureApi
    ReviewPage --> FeatureApi
    ReportEditor --> FeatureApi
    FeatureApi --> QueryClient
    FeatureApi --> HttpClient
    EventConnection --> QueryClient : 갱신 신호
    ReportEditor --> BrowserAdapters
```

| 기능 경계 | 주요 컴포넌트·Hook·함수 | 책임 |
|---|---|---|
| `app/page.tsx` | `DashboardPage`, `useDashboard` | 통합 메인 4영역. 배정 검토와 자신의 슬롯 독립. 전체 이력 경로 유지. |
| `app/review/` | `ReviewPage`, `useReview`, `approveReport`, `rejectReport` | 예상 Revision·고정 출력/해시·권한·미확정 변경 표시. 반려 대상 항목·사유 검증. 승인/반려 결과 서버 재조회. |
| `features/workflow`, `document`, `recording` | `useRun`, `useInputSelection`, `useRecording`, `uploadAudioChunk` | 입력 모드·선택 종료·전체 준비·재확보/제외·실제 오류/Job 상태·5초 저장/전송. PC/음성 브라우저 권한 직접 확인. |
| `features/report`, `review`, `delivery` | `ReportEditor`, `useEditSession`, `saveDraft`, `commitEdit`, `chooseAfterApproval`, `useDelivery` | 임시 저장/정식 확정, 승인 선행 선택·대기, 실제 제목과 표시 구분, 승인/발송 독립. |
| `features/evidence`, `reminder` | `useEvidenceTasks`, `submitEvidence`, `judgeEvidence`, `useRequests`, `acknowledgeRequest`, `useWorkflowNotificationPreference`, `NotificationCard` | 링크·설명·값 제출/시스템 판정/독립 판정 구분. 일반 확인·실제 완료 분리. 개인 업무별 알림 설정·공통 마스코트 표시. |
| `features/auth`, `settings`, `lifecycle` | `useSession`, `useSettings`, `useBackupChecks`, `choosePdfOnlyPreservation`, `confirmDeletion` | 인증·설정·백업·삭제. 사용자별 상태 격리. |
| `shared/api`, `shared/browser`, `shared/theme` | Axios 클라이언트, EventSource 연결, PC/녹음/Web Audio/BroadcastChannel, ThemeProvider | 공통 기술 기능만. API 생성 타입 사용. 테마는 디자인 토큰/프리셋으로 확장. |

- `useEditSession`: 서버 초안과 로컬 입력을 분리한다. 5초 저장과 10초 편집 신호는 별도 요청이다. 저장 충돌은 서버 재조회 후 해결하며 승인 선행이면 선택 화면으로 이동한다.
- `useRequests`: 서버 요청 상태·시각으로 경고 표시를 계산한다. `shared/browser`는 기존 IndexedDB에서 계정·기기별 대표권(tab_id, epoch, lease_until)을 원자적으로 얻고 BroadcastChannel로 변경을 알린다.
- 알림음을 재생하기 직전 대표권·활성 탭·사용자 설정을 확인한다. 숨김·권한 상실·로그아웃은 정지/해제하고 중단 시 만료 후 재획득한다. 확인 실패 시 소리를 재생하지 않는다. 초기 대표권은 6초, 갱신 2초, 획득 가능 검사 1초(상태 전이 10절)다. 실제 알림음 반복 간격과 구분한다.
- 계정 전환·로그아웃 시 SSE 종료, Query 캐시·Zustand 상태 정리, 민감 임시 자료 격리/보존을 수행한다. `/privacy`는 공개 페이지다.

- `shared/browser`는 API 5.2절의 Chrome·Edge 우선 지원, HTTPS/localhost, 실제 폴더·마이크·MediaRecorder(WebM/Opus 우선)·IndexedDB·Web Audio·EventSource 지원을 기능별 확인한다. 녹음 저장량 80% 경고 및 기존 상한에서 안전 중단. 미지원 기능은 대체 경로/안내를 제공하며 서비스 전체를 차단하지 않는다.
- `shared/api`는 OpenAPI의 HTTP 오류 코드와 해당 작업의 화면 처리 기준을 적용한다. 202 접수와 Job 성공을 구분하며, 저장된 실패/불명확 상태를 단순 HTTP 실패로 처리하지 않는다. `useSession`은 세션 만료·회수와 인증 실패를 계정 격리 및 SSE 종료로 연결한다.

현재 FE `SettingsFeature.tsx`의 부재 종료/시작 비교는 `resolveInput` 반환 ISO 문자열을 `Date.parse`에 전달하고 허용 열거형만 선택한다. 기존 BR-13과 날짜/부재 상태 정책은 유지한다. 변경은 타입·입력 검증 보완이며 실브라우저/DST 회귀는 미실행이다.

### 서비스 운영 관리 책임

```mermaid
classDiagram
    direction LR
    namespace service_ops {
        class OpsRouter {
            +dispatch(request)
        }
        class ServiceOpsService {
            +list_teams(actor, page)
            +read_members(actor, org_id, page)
            +lookup_user(actor, exact_email, org_id)
            +change_team(actor, command)
            +get_usage(actor, org_id, period)
        }
        class OperatorAuditService {
            +record(event)
        }
    }
    namespace auth {
        class AuthService {
            +require_service_operator(actor)
            +read_team_and_membership(query)
            +lookup_exact_email(email, org_id)
            +apply_team_change(command)
            +resolve_usage_team(owner_id)
        }
    }
    namespace usage {
        class AiUsageService {
            +get_team_usage(org_id, period, as_of)
        }
        class StorageUsageService {
            +get_team_usage(org_id, as_of)
        }
    }
    namespace lifecycle {
        class LifecycleService {
            +export_team_backup(command)
            +register_team_purge(command)
        }
        class TeamPurgeWorker {
            +claim_due_task()
            +purge_team_data(task_id, epoch)
        }
        class TeamPurgeTask {
            +org_id
            +status
            +purge_due_at
            +lease_epoch
        }
    }
    OpsRouter --> ServiceOpsService : /ops 요청
    ServiceOpsService --> AuthService : 권한·팀·소속
    ServiceOpsService --> AiUsageService : AI 집계
    ServiceOpsService --> StorageUsageService : 저장량 집계
    ServiceOpsService --> OperatorAuditService : 운영 기록
    LifecycleService --> TeamPurgeTask : 작업 등록
    TeamPurgeWorker --> TeamPurgeTask : 실행권·결과
```

`auth`가 팀과 독립 운영 grant를 소유하며 `service_ops`가 팀 변경·소속 조회·정확 이메일 가입자 조회·허용 집계·감사를 조율한다. 소속 목록에는 UUID와 상태만 포함한다. 이메일 조회는 완전 일치이며 요청 본문·이메일을 로그나 감사 이벤트에 저장하지 않는다. `workflow`의 AI 사용량 책임과 공통 저장 기능은 각각 귀속·집계를 제공한다. `lifecycle`은 팀 백업과 계정 독립 `team_purge_tasks` 처리를 담당한다. 일반 팀 제거는 기본 90일 이내 삭제를 예약하고, 마지막 관리자 탈퇴는 `delete_now` 또는 `retain_90d`를 반영한다. 기존 모듈에 역의존을 추가하지 않는다. 감사 실패는 조회/변경을 중단한다.

사내 운영 앱의 팀·소속·사용량 기능은 별도 인증 진입점과 OpenAPI 생성 타입을 사용한다. 개인 AI와 개인 저장량에는 사용자 ID를, 저장량 팀 필터에는 선택한 팀 ID를 전달한다. 이메일로 조회한 가입 사용자 ID와 해당 팀의 소속 상태를 지정 동작에만 전달한다. 회원 앱의 `/admin` 화면 및 업무 모듈은 유지한다. 운영 권한은 UI 추정으로 결정하지 않는다.

기존 클래스 다이어그램은 설계 책임과 공개 기능 수준에서 유지한다. 새 운영 클래스/메서드는 구현 대상 설계이며 현재 코드에 존재한다고 간주하지 않는다.

### 닉네임·개인 양식·고객 지원 책임

- `auth`는 고유 닉네임의 중복 검사와 정확 조회를 담당한다. 업무 배정과 권한 판단은 사용자 UUID를 사용한다.
- `settings`는 개인 양식의 소유자·버전·원본 검증과 사용 범위를 담당한다. 파일 저장 및 개인 용량·삭제는 기존 저장소와 생명주기 기능을 사용한다.
- 고객 지원은 문의의 소유권·내용·답변을 관리한다. 운영자의 권한과 감사는 기존 운영 경계를 사용하고 Gmail 발송은 기존 Job과 외부 효과 처리 원칙을 따른다.
- 팀 관리자 조회는 `auth`의 현재 팀 관리·소속 계약과 `settings`의 부재·알림 제외 상태를 사용한다.

### 세션·삭제·브라우저 상태 책임

- 인증 디스패처는 `authenticate_request(u, cookie, expected_user)`로 세션과 선택 탭 계정 일치를 확인한다. 브라우저는 첫 인증 계정을 탭 수명 동안 고정한다.
- workflow `invalidate_job(u, job)`은 삭제/탈퇴 시 실행권과 미확정 외부 효과의 종결 상태를 책임진다. evidence `withdraw_participant(u, actor)`는 탈퇴 관련 증빙 의무를 정리한다.
- 로컬 저장소 `purgeAccount(userId)`는 서버에서 확인된 탈퇴만 해당 계정의 IndexedDB 및 기기 식별자 정리에 사용하고, 같은 계정 탭에 정리 이벤트를 전파한다. 일반 로그아웃 및 401과 구분한다.

- `reconcileLocalRecords(userId, isActive)`는 인증된 현재 계정의 완전하고 변경되지 않은 소스 목록과 개별 녹음 상태를 조회하여 서버에서 확인된 삭제·해제·수신 대상만 정리한다. 실패/미완성 페이지는 유지한다. 폴더 등록이 미확정인 로컬 핸들은 24시간, 녹음 임시 조각은 최초 시작 후 최대 90일이다.

## 10. 추적 관계와 검증 범위

| 모듈 | 기존 UC 그룹 | 핵심 상세 설계 |
|---|---|---|
| auth / settings | UC-00-01~10, UC-05-11, UC-06-05 | 세션·연동·설정·부재·가이드, 표시 방식 |
| workflow / document | UC-01-01~12, UC-00-07 | 예약·슬롯·Job·실제 입력/파일·추적 |
| transcription | UC-02-01~05, UC-05-13 | 녹음·전사·단어집 |
| report / review | UC-03-01~03, UC-04-01~15 | 정식/임시 버전·AI·결재·PDF |
| delivery | UC-04-16~21 | 승인별 메시지·목적지·수신 |
| evidence / reminder | UC-05-01~12 | 규칙 및 독립 사람 판정·요청·알림·정정 |
| lifecycle | UC-06-01~09 | 백업·복원·삭제·탈퇴 |

정책·상태·데이터·HTTP 계약은 연결된 원본을 따른다. 실제 ORM/Repository, Pydantic 모델·타입 생성 및 테스트는 구현 후 검증한다.


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.16 | 2026-12-17 | 개인 전용 owner 확인과 불변 맥락 판정 책임 반영 |
| 1.15 | 2026-12-16 | 공통 분류 정책 서비스·요청·감사 책임과 기존 권한 결합 반영 |
| 1.14 | 2026-12-03 | 닉네임·개인 양식·고객 지원·팀 부재 조회 책임 반영 |
| 1.13 | 2026-12-02 | 고정 DOCX 원본의 공개 범위별 필드·반복 행 매핑 책임 명시 |
| 1.12 | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신 |
| 1.11 | 2026-12-01 | 개인 AI 사용량·팀 저장량 계약 분리 및 USD 표시 |
| 1.10 | 2026-11-30 | 텍스트 PDF 추출 어댑터를 PdfPlumberAdapter로 변경 |
| 1.9 | 2026-11-30 | 운영 클래스 의존 관계와 팀 삭제 작업을 모듈별로 정리 |
| 1.8 | 2026-11-30 | 마지막 관리자 탈퇴·팀 백업·독립 팀 삭제 및 소속 조회 책임 추가 |
| 1.7 | 2026-11-30 | 기존 업무 클래스 유지; 서비스 운영 책임만 계약에 맞춰 수정 |
| 1.6 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |
