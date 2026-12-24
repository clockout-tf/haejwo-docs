# 해줘 클래스 다이어그램

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.19 |
| 갱신일 | 2026-12-24 |
| 책임 | 코드 책임·공개 기능·모듈 의존 관계 |
| 기준 | [상세 기능 명세 v3.30](feature-specification.md), [유스케이스 v2.24](use-cases.md), [시스템 구조도 v2.36](system-architecture.md), [API v1.40](api.md), [OpenAPI 1.25.1](openapi.yaml), [ERD v1.26](erd.md), [상태 전이 v1.25](state-machine.md), [시퀀스 v1.21](sequence-diagram.md), [기술 스택 v1.19](tech-stack.md), ADR-003~005, [ADR-017](adr/ADR-017.md), [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md), [AGENTS.md](AGENTS.md) |
| 상태 | 현행 설계 기준 |

---

**목차**

- [1. 코드 책임과 배치 기준](#1-코드-책임과-배치-기준)
- [2. 인증·설정·업무 실행](#2-인증설정업무-실행)
  - [업무 이력과 회사 구성원 조회](#업무-이력과-회사-구성원-조회)
  - [공용 양식 변환과 검증](#공용-양식-변환과-검증)
- [3. Job·파일 처리 및 전사](#3-job파일-처리-및-전사)
  - [음성 인식과 발화 구간 검증](#음성-인식과-발화-구간-검증)
- [4. 보고서·편집·결재](#4-보고서편집결재)
- [5. AI·렌더링 연결 코드](#5-ai렌더링-연결-코드)
- [6. 전달·증빙·알림](#6-전달증빙알림)
- [7. 백업·삭제·공통 트랜잭션](#7-백업삭제공통-트랜잭션)
- [8. 공개 의존 관계와 Worker 진입점](#8-공개-의존-관계와-worker-진입점)
- [9. 프런트엔드 함수·컴포넌트 책임](#9-프런트엔드-함수컴포넌트-책임)
  - [회원 세션과 화면별 조회](#회원-세션과-화면별-조회)
  - [서비스 운영자 앱](#서비스-운영자-앱)
  - [서비스 운영 관리 책임](#서비스-운영-관리-책임)
- [10. 추적 관계와 검증 범위](#10-추적-관계와-검증-범위)

## 1. 코드 책임과 배치 기준

백엔드는 모듈러 모놀리스 구조를 사용한다. 업무별로 코드를 배치하고 외부 서비스와의 연결에는 포트와 어댑터를 사용한다.

그림의 `Service`와 `Flow`는 업무 책임을 묶은 이름이다. 데이터 상자는 상태와 관계를 나타낸다. 실제 Python 클래스와 함수는 본문의 구현 경로로 구분한다. 그림에서 빈 괄호는 인자를 생략한 표기다. 프런트엔드 화살표는 화면이 사용하는 컴포넌트 또는 모듈을 가리킨다.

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
| `app/use_cases/` | 현재 API의 모듈 공개 기능 조합: workflow, input, pc, settings, review, delivery, company, personal_completion. 새 업무 모듈 또는 별도 서비스가 아니다. 기존 소유권/공개 호출 규칙 유지. |
| `app/modules/` | 업무 모듈 14개가 각자의 규칙과 데이터 접근을 관리한다. `auth`, `classification`, `delivery`, `document`, `evidence`, `lifecycle`, `reminder`, `report`, `review`, `service_ops`, `settings`, `support`, `transcription`, `workflow`를 포함한다. |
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
    direction TB

    class WorkflowService {
        +start()
        +acquire()
        +release()
        +end_run()
    }

    class WorkflowRun {
        +UUID id
        +string status
        +int state_version
        +int assignment_epoch
        +string resume_status
    }

    class ActiveSlot {
        +UUID owner_id
        +UUID run_id
    }

    class User {
        +UUID id
    }

    WorkflowService --> WorkflowRun
    WorkflowService --> ActiveSlot
    User "1" --> "0..*" ActiveSlot
    WorkflowRun "1" --> "0..1" ActiveSlot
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
| `WorkflowService` | `start`는 선순위 대기를 확인하고 수동 실행을 생성한다. `acquire`와 `release`는 실행별 슬롯을 확보하고 해제한다. |
| `WorkflowService` | `end_run`은 종료 조건을 검사하고 대상 실행의 슬롯과 관련 작업만 정리한다. `register_job`은 작업을 등록한다. |
| 예약 관리 | `create_schedule`과 `update_schedule`은 일정을 저장한다. `register_occurrences`는 현지 시각과 중복을 검사하고 회차를 등록한다. `cancel_occurrence`는 미실행 회차를 취소한다. |
| 대기 순서 | `waiting_runs`와 `eligible_queued_occurrences`는 대기 대상을 조회한다. `activate_occurrences`는 실행 가능한 회차를 시작한다. |
| `WorkflowRun` | `state_version`은 실행 변경을, `assignment_epoch`는 배정 변경을 구분한다. `resume_status`, `resume_blocked_stage`, `resume_slot_held`는 중단 전 상태, 차단 단계와 슬롯 보유 여부를 기록한다. |
| `ActiveSlot` | 기본 키는 `(owner_id, run_id)`다. `owner_id`는 실행 사용자다. `run_id`는 고유하다. |

실행과 예약 함수는 `app/modules/workflow/service.py`에 있다. 한 사용자는 여러 수동 업무를 동시에 진행할 수 있다. 선순위 대기 실행이나 실행 가능한 예약 회차가 있으면 새 수동 업무를 시작할 수 없다. 예약 회차는 사용 중인 슬롯이 모두 해제될 때까지 기다린다. 사용자당 LLM 동시 실행은 1개로 제한한다.

### 업무 이력과 회사 구성원 조회

```mermaid
classDiagram
    direction TB
    class WorkflowFlow {
        +list_workflows()
        -_history_report_id()
    }
    class WorkflowPageReads {
        +attach_history(items)
    }
    class Workflow {
        latest_report_id
        history_summary
    }
    class HistorySummary {
        title
        latest_approved_at
    }
    WorkflowFlow ..> WorkflowPageReads : 페이지 단위 조회
    WorkflowFlow ..> Workflow : 목록 응답 구성
    WorkflowPageReads ..> Workflow : 허용된 요약 추가
    Workflow "1" *-- "0..1" HistorySummary : 선택 응답
    CompanyFlow ..> Companies : list_members
    Companies ..> Contracts : page
    WorkflowFlow ..> Contracts : page
```

| 구현 | 책임 |
|---|---|
| [workflow_flow.py](https://github.com/clockout-tf/haejwo-be/blob/main/app/use_cases/workflow_flow.py) | `list_workflows()`가 본인 업무와 배정받은 검토 업무를 페이지로 나눈다. `_history_report_id()`가 열람 가능한 보고서 ID를 결정한다. `projection=history`인 경우에만 요약을 요청한다. |
| [workflow_page.py](https://github.com/clockout-tf/haejwo-be/blob/main/app/use_cases/workflow_page.py) | `WorkflowPageReads`는 같은 페이지에서 조건이 일치하는 조회만 재사용한다. 잠금 조회는 저장소에 맡긴다. `attach_history()`는 이미 허용된 보고서 ID에 대해서만 제목과 최근 승인 시각을 일괄 조회한다. |
| [Workflow 응답](api.md#schema-Workflow) | `history_summary`는 조회 응답의 선택 필드다. 필드가 있으면 `title`과 `latest_approved_at`을 포함한다. 승인 이력이 없으면 시각은 `null`이다. 별도 테이블이나 저장 컬럼을 추가하지 않는다. |
| [company_flow.py](https://github.com/clockout-tf/haejwo-be/blob/main/app/use_cases/company_flow.py) · [companies.py](https://github.com/clockout-tf/haejwo-be/blob/main/app/modules/auth/companies.py) | `list_members()`가 회사 관리자 권한과 대상 회사를 확인하고 `companies.members()`에 회사 ID와 상한 1,000을 전달한다. 구성원 조회와 응답 변환은 회사 모듈이 맡는다. |
| [contracts.py](https://github.com/clockout-tf/haejwo-be/blob/main/app/core/contracts.py) | `page()`가 커서와 페이지 크기를 검사한다. 기본 크기는 20, 기본 `max_limit`은 100이다. [회사 관리자 구성원 조회](api.md#op-listCompanyMembers)에서만 상한을 1,000으로 높인다. |

### 공용 양식 변환과 검증

```mermaid
classDiagram
    direction TB
    class DefaultCatalog {
        +prepare_dashboard_templates()
    }
    class SettingsService {
        +enabled_templates()
        +public_template_responses()
        -_public_template_json()
    }
    class UnitOfWork {
        +latest_enabled_public_templates()
    }
    class Contracts {
        +validate()
        -_dashboard_reference()
    }
    MemberAPI ..> DefaultCatalog : 기동 시 준비
    DefaultCatalog ..> UnitOfWork : 최신 공용 양식
    DefaultCatalog ..> SettingsService : 응답 변환
    DefaultCatalog ..> Contracts : 양식 검증
    SettingsService ..> UnitOfWork : 요청 시 조회
    SettingsService ..> ConversionCache : 변환 결과
    Contracts ..> ValidationCache : 검증 성공 기록
```

[회원 API](https://github.com/clockout-tf/haejwo-be/blob/main/app/main.py)는 기본 카탈로그 설치 후 [prepare_dashboard_templates()](https://github.com/clockout-tf/haejwo-be/blob/main/app/use_cases/default_catalog.py)를 호출한다. 기동 시 실제 요청과 같은 변환 함수와 `Dashboard.templates` 검증 규칙을 사용한다. 준비가 실패해도 실제 요청에서 조회와 검증을 수행한다.

| 책임 | 구현과 재사용 조건 |
|---|---|
| 최신 버전 선택 | [UnitOfWork](https://github.com/clockout-tf/haejwo-be/blob/main/app/platform/database/store.py)가 공용 양식별 최신 버전을 집계한 뒤 활성 상태를 검사한다. 최신 버전이 비활성이면 구버전을 노출하지 않는다. |
| 응답 구성 | [enabled_templates()](https://github.com/clockout-tf/haejwo-be/blob/main/app/modules/settings/service.py)가 조회 결과를 구성한다. `public_template_responses()`는 카탈로그 허용 조건을 통과한 공용 양식을 변환하고 호출마다 새 객체를 반환한다. |
| 변환 캐시 | `_public_template_json()`은 ID·양식 키·버전·원본 JSON을 키로 사용한다. LRU 캐시에 최대 64개를 보관한다. 버전이 같아도 원본이 바뀌면 다시 변환한다. |
| 검증 캐시 | [validate()](https://github.com/clockout-tf/haejwo-be/blob/main/app/core/contracts.py)의 대시보드 전용 `_dashboard_reference()`는 개별 `Template` 응답 전체의 해시로 검증 성공 여부를 확인한다. 성공 기록만 최대 128개 보관하며 다른 스키마 참조는 일반 검증기에 맡긴다. |

두 캐시는 구현 책임을 나타낸다. 사용자별 접근 권한은 요청마다 별도로 확인한다.

### 회사 업무 인계

```mermaid
classDiagram
    direction TB

    class CompanyFlow {
        +reassign_workflow()
        +resume_workflow()
        +reassign_schedule()
    }

    class Company {
        +UUID id
        +int revision
    }

    class WorkflowRun {
        +string status
        +int state_version
        +int assignment_epoch
    }

    class Schedule {
        +boolean enabled
        +int schedule_version
    }

    CompanyFlow --> Company
    CompanyFlow --> WorkflowRun
    CompanyFlow --> Schedule
```

`CompanyFlow`는 `app/use_cases/company_flow.py`의 조율 책임을 나타낸다.

| 함수 | 검사와 처리 |
|---|---|
| `reassign_workflow` | 회사 관리자 권한, 회사·실행 버전과 후임자 소속을 확인한다. 담당자 부재로 차단된 최신 실행의 배정 버전을 증가시킨다. 실행은 차단 상태를 유지한다. |
| `resume_workflow` | 후임자의 권한과 실행·배정 버전을 검사한다. 검토 배정이 무효이면 편집 단계로 복귀한다. 슬롯이 필요하고 즉시 확보할 수 없으면 `waiting_slot`으로 전환한다. |
| `reassign_schedule` | 일시 중지된 예약의 회사·예약 버전과 후임자 자격을 확인한다. `workflow.service.reassign_company_schedule`이 입력 방식을 직접 입력으로 초기화하고 입력·출력 출처, 역할 매핑과 수신자 설정을 지운다. |

담당자가 권한을 잃으면 `workflow.service.pause_company_schedule`이 예약을 중지한다. 재배정 후 후임자가 필요한 설정을 입력하고 예약을 활성화한다.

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
- `input_flow.try_generation`은 현재 실행의 입력과 준비 상태를 검사한다. 준비가 끝나면 입력 정보를 고정하고 같은 트랜잭션에서 생성 작업을 등록한다.
- `read_bytes`는 서버 내부 기능이다. HTTP 다운로드는 자원 권한과 기한을 검사한 뒤 호출한다.

### 음성 인식과 발화 구간 검증

```mermaid
classDiagram
    direction TB
    class FasterWhisperAdapter {
        device
        compute_type
        +preload()
        +transcribe()
    }
    class TranscriptionService {
        +transcribe_job()
        +correct_segments()
        +validated_segments()
        -_speech_candidates()
    }
    FasterWhisperAdapter ..> SpeechSegments : 인식 결과
    TranscriptionService ..> SpeechSegments : 보정 및 검증
    TranscriptionService ..> Transcript : 유효한 결과 저장
```

- [FasterWhisperAdapter](https://github.com/clockout-tf/haejwo-be/blob/main/app/platform/speech_recognition.py)는 장치와 연산 형식을 모델에 전달한다. 기본값은 `cpu`와 `int8`이다. `vad_filter=True`로 무음을 걸러 내고 `condition_on_previous_text=False`로 이전 전사문을 다음 구간의 조건에서 제외한다.
- [전사 서비스](https://github.com/clockout-tf/haejwo-be/blob/main/app/modules/transcription/service.py)의 `transcribe_job()`은 단어집 보정 후 `validated_segments()`로 구간을 검사한다. `_speech_candidates()`는 원래 구간 번호를 유지하면서 무음과 녹음 범위 밖 구간을 제외한다.
- `validated_segments()`는 남은 발화 순서로 마지막 구간을 판단한다. 녹음 길이를 100ms 넘게 초과한 중간 발화는 검증에 실패한다. 마지막 유효 발화는 종료 시각을 녹음 끝으로 보정할 수 있다. 유효한 원문이 없으면 `EXTRACTION_FAILED`로 처리한다.

### 회사 자료와 입력 역할

| 구현 위치 | 책임 |
|---|---|
| `app/use_cases/input_flow.py` | `_select_company_library`는 `_company_version`으로 회사 소유권과 현재 접근 권한을 확인한다. 요청의 `company_document_version_id`를 검증해 `input_items.document_version_id`에 연결한다. |
| `app/use_cases/input_flow.py` | `assign_unique_automatic_input_roles`는 후보와 역할이 하나씩 대응할 때 자동 연결한다. 사용자가 `replace_input_role_selection`으로 역할을 보완한 뒤 입력 선택을 다시 완료한다. `try_generation`은 필수 역할과 유효 입력 등 준비 조건을 확인한 후 생성 작업을 등록한다. |
| `app/modules/settings/company_pc_sources.py` | 출처 소유자의 회사별 지정·철회와 지정 버전을 관리한다. |
| `app/modules/classification/changes.py` | `company_pc_source_default`와 `set_company_pc_source_default`로 지정 출처의 기밀 등급 기본값과 정책 버전을 관리한다. |
| `app/modules/workflow/pc.py` | 회사 PC 자동 수집 시 지정·정책 버전을 작업에 기록한다. 명령 인수와 결과 반영 시 현재 권한과 버전을 다시 검사한다. |

### 기존 공개 기능 보완

기존 모듈 소유 구조와 역할을 유지한다. `workflow.service.start`는 전체 제목 검색어와 역할별 출처·검색 조건을 고정한다. PC·Drive 수집 시 해당 조건을 적용한다. `document.change_impacts`는 사용된 원본 버전에서 변경 영향을 계산한다.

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

### 개인 완료와 독립 승인

`app/use_cases/personal_completion.py`의 `finalize`는 개인 업무의 최신 정식 버전, 실행 버전, 슬롯, 필수값과 미저장 변경을 검사한다. 최초 실행은 최초 검수 성공도 확인한다. 완료 기록 저장, `finalized` 전환과 슬롯 해제는 같은 트랜잭션에서 처리한다. 개인 완료는 승인이나 외부 전달을 생성하지 않는다. 독립 승인은 검토자 배정과 고정 출력 검사를 거쳐 `approved`로 확정한다.

## 5. AI·렌더링 연결 코드

```mermaid
classDiagram
    direction TB

    class ReportGenerator {
        <<interface>>
        +generate() AIResponse
        +estimate_generation()
    }

    class ReportInspector {
        <<interface>>
        +check() AIResponse
        +estimate_review()
    }

    class OpenAIReportAdapter

    class AIResponse {
        +object value
        +int input_tokens
        +int output_tokens
        +string provider_id
    }

    OpenAIReportAdapter ..|> ReportGenerator
    OpenAIReportAdapter ..|> ReportInspector
    ReportGenerator --> AIResponse
    ReportInspector --> AIResponse
```

`app/modules/report/contracts.py`는 두 Python 프로토콜과 공통 응답 `AIResponse`를 정의한다. `app/platform/openai_report.py`의 `OpenAIReportAdapter`가 두 프로토콜을 구현한다. 모델 ID는 `GENERATION_MODEL`과 `REVIEW_MODEL` 설정을 따른다.

| 메서드 | 입력 | 반환값 |
|---|---|---|
| `generate` | `sources: list[Source]`, `template: JsonObject`, 프롬프트 버전과 선택적 요청 시작 콜백 | `AIResponse`에 구조화 초안을 담는다. |
| `check` | `body: JsonObject`, `sources: list[Source]`, 선택적 요청 시작 콜백 | `AIResponse`에 검수 결과와 근거를 담는다. 본문을 수정하지 않는다. |
| `estimate_generation` | AI 설정, 자료, 양식과 프롬프트 버전 | 예상 입력·출력 토큰 수와 `PricingSnapshot` |
| `estimate_review` | AI 설정, 본문과 자료 | 예상 입력·출력 토큰 수와 `PricingSnapshot` |

응답의 `input_tokens`, `output_tokens`, `provider_id`는 값이 없을 수 있다. Worker는 호출 전에 예상 비용 상한을 예약하고 확인한 사용량으로 같은 시도를 한 번만 정산한다. 개인 업무는 개인 예산에, 회사 업무는 회사 공용 예산에 귀속한다. 미호출이 확실할 때만 예약을 해제한다. 결과가 불명확하면 대조할 때까지 예약을 유지한다.

- `app/modules/report/selection.py`의 `select_sources`는 검증한 입력에서 사용할 자료를 선택한다. 중요 근거·부정 표현 누락 시 전체 유효 본문으로 복귀하는 기준은 ADR-004를 따른다.
- `OpenAIReportAdapter`는 요청/응답 ID와 실제 제공자 사용량을 반환하며, 제공자 SDK의 숨은 재시도를 비활성화해 기존 Job 최대 시도 횟수와 비용을 초과하지 않게 한다. 확인할 수 없는 사용량은 0으로 반환하지 않는다. 형식·의미·검수 오류를 구분하고 성공한 생성은 반복하지 않는다.
- `app/modules/report/renderer.py`의 `PdfRenderer.render`는 제목·본문·작성자와 선택적 DOCX 양식 및 표 머리글 정보를 받는다. `app/modules/report/flow_pdf.py`의 `render`는 렌더러·제목·출력 문서와 선택적 인쇄 설정을 받는다. 두 경로 모두 ReportLab으로 PDF를 만들고 `bytes`를 반환한다. 보고서 모듈은 고정 출력의 해시와 첨부를 검증한다. 숨긴 내용은 PDF 텍스트 계층과 메타데이터에도 포함하지 않는다.

**기본 PDF 출력 기준**

아래 수치는 `PdfRenderer.render`에 적용한다. 구조화 보고서의 `flow_pdf.render`는 해당 인쇄 설정을 따른다.

| 항목 | 설정 |
|---|---|
| 용지 | A4 세로 |
| 글꼴 | `PDF_FONT_REGULAR`와 `PDF_FONT_BOLD`로 지정한 TTF 파일을 읽고 한글 음절 지원 여부를 확인한다. |
| 본문 | 11pt / 줄 간격 15pt |
| 여백 | 좌우·상단 18mm, 하단은 작성자 표시 높이에 따라 최소 22mm |
| 작성자 표시 | 모든 페이지 우측 하단 9pt, 본문·표와 분리된 하단 영역. 인증된 작성자 이름을 고정한다. |
| 페이지 | 문단·긴 표의 자동 줄바꿈·페이지 분할, 표 머리글 반복. 지나치게 긴 행은 안전하게 분할한다. 이름/행이 길어도 잘라내거나 겹치게 하지 않는다. |
| 검증 | 누락 글리프·비정상 레이아웃·분할 불가·폰트 오류 시 출력 준비 실패로 기록하고 검토 요청을 차단한다. 임의 대체 글꼴로 이미 검토한 출력물을 교체하지 않는다. |

실제 한글 PDF에서 글꼴 포함 여부, 반복 행의 페이지 분할 및 출력값을 검사한다. 검토한 PDF, 승인 고정 PDF, 실제 발송 PDF는 동일 바이트·SHA-256을 사용한다.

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
| `schedule_tick` | `workflow.service.register_occurrences`로 회차를 등록하고 `activate_occurrences`로 실행 가능한 회차를 시작한다. |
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

사용자 앱은 `apps/user`, 서비스 운영자 앱은 `apps/operator`에 있다. 두 앱은 각자의 페이지와 기능 코드를 사용한다. 아래 그림은 사용자 앱의 주요 화면과 하위 컴포넌트를 나타낸다. 표의 `features/`와 `shared/`는 `apps/user/src/` 기준이다.

```mermaid
classDiagram
    direction TB

    class RunPanel
    class CompanyLibraryInput
    class InputRoleAssignments
    class ReportPanel
    class PersonalCompletion
    class ReportEditor

    RunPanel --> CompanyLibraryInput
    RunPanel --> InputRoleAssignments
    ReportPanel --> PersonalCompletion
    ReportPanel --> ReportEditor
```

| 기능 경계 | 주요 컴포넌트·Hook·함수 | 책임 |
|---|---|---|
| `app/page.tsx` | `Page`, `Main` | 세션과 통합 메인 화면을 구성한다. 업무 선택과 보고서 이동을 처리한다. |
| `features/review/ReviewFeature.tsx` | `ReviewDetail` | 예상 Revision·고정 출력/해시·권한·미확정 변경 표시. 반려 대상 항목·사유 검증. 승인/반려 결과 서버 재조회. |
| `features/workflow/WorkflowFeature.tsx` | `NewWorkflow`, `RunPanel` | 새 업무를 시작하고 실행 상태를 조회한다. `CompanyLibraryInput`에서 회사 자료를 선택하고 `InputRoleAssignments`에서 입력 역할을 보완한다. |
| `features/document`, `features/recording` | `PcAgent`, `RecordingPanel` | PC와 마이크 접근 권한을 확인한다. 녹음 조각을 저장하고 전송한다. |
| `features/company-admin` | `CompanyAdministration`, `CompanyMembers`, `CompanyWorkSummary`, `CompanySchedules`, `CompanyUsagePanel` | 회사 구성원과 업무·예약 담당자를 관리하고 회사 사용량을 조회한다. |
| `features/report/ReportFeature.tsx` | `ReportPanel`, `ReportEditor`, `PersonalCompletion` | 편집·임시 저장·정식 확정과 승인 선행 시 작성자의 선택을 처리한다. 개인 완료는 `finalizePersonalReport`를 호출한다. |
| `features/delivery` | `DeliveryOverview`, `ReceivedReports` | 승인 후 전달 상태와 수신 보고서를 조회한다. |
| `features/evidence`, `reminder` | `EvidenceTasks`, `RequestList`, `NotificationCard` | 링크·설명·값 제출/시스템 판정/독립 판정 구분. 일반 확인·실제 완료 분리. 개인 업무별 알림 설정·공통 마스코트 표시. |
| `features/auth`, `settings`, `lifecycle` | `useSession`, `Backups`, `Lifecycle`, `OwnerBackupRestore` | 인증·설정·백업·삭제. 사용자별 상태 격리. |
| `shared/api`, `shared/browser`, `shared/theme` | Axios 클라이언트, EventSource 연결, PC/녹음/Web Audio/BroadcastChannel, ThemeProvider | 공통 기술 기능만. API 생성 타입 사용. 테마는 디자인 토큰/프리셋으로 확장. |

- `ReportEditor`는 서버 초안과 로컬 입력을 분리한다. 5초 저장과 10초 편집 신호는 별도 요청이다. 저장 충돌은 서버 재조회 후 해결하며 승인 선행이면 선택 화면으로 이동한다.
- `RequestList`는 서버 요청 상태·시각으로 경고 표시를 계산한다. `shared/browser`는 기존 IndexedDB에서 계정·기기별 대표권(tab_id, epoch, lease_until)을 원자적으로 얻고 BroadcastChannel로 변경을 알린다.
- 알림음을 재생하기 직전 대표권·활성 탭·사용자 설정을 확인한다. 숨김·권한 상실·로그아웃은 정지/해제하고 중단 시 만료 후 재획득한다. 확인 실패 시 소리를 재생하지 않는다. 초기 대표권은 6초, 갱신 2초, 획득 가능 검사 1초(상태 전이 10절)다. 실제 알림음 반복 간격과 구분한다.
- 계정 전환·로그아웃 시 SSE 종료, Query 캐시·Zustand 상태 정리, 민감 임시 자료 격리/보존을 수행한다. `/privacy`는 공개 페이지다.

- `shared/browser`는 API 5.2절의 Chrome·Edge 우선 지원, HTTPS/localhost, 실제 폴더·마이크·MediaRecorder(WebM/Opus 우선)·IndexedDB·Web Audio·EventSource 지원을 기능별 확인한다. 녹음 저장량 80% 경고 및 기존 상한에서 안전 중단. 미지원 기능은 대체 경로/안내를 제공하며 서비스 전체를 차단하지 않는다.
- `shared/api`는 OpenAPI의 HTTP 오류 코드와 해당 작업의 화면 처리 기준을 적용한다. 202 접수와 Job 성공을 구분하며, 저장된 실패/불명확 상태를 단순 HTTP 실패로 처리하지 않는다. `useSession`은 세션 만료·회수와 인증 실패를 계정 격리 및 SSE 종료로 연결한다.

현재 FE `SettingsFeature.tsx`의 부재 종료/시작 비교는 `resolveInput` 반환 ISO 문자열을 `Date.parse`에 전달하고 허용 열거형만 선택한다. 기존 BR-13과 날짜/부재 상태 정책은 유지한다. 변경은 타입·입력 검증 보완이며 실브라우저/DST 회귀는 미실행이다.

### 회원 세션과 화면별 조회

```mermaid
classDiagram
    direction TB
    Providers --> SessionSync
    SessionSync ..> QueryClient : getMe 구독
    SessionSync --> Sync : 활성 계정별 마운트
    Sync ..> connectSessionEvents : 실시간 연결 관리
    History --> WorkflowHistoryEntry
    WorkflowHistoryEntry --> HistoryHeader : 기본 요약
    WorkflowHistoryEntry --> HistoryDetails : 상세 또는 검색
    HistoryDetails --> HistoryHeader
    CompanyAdministration ..> companyMemberOptions
    prefetchWorkspace ..> QueryClient : 메뉴별 사전 조회
```

| 구현 | 책임과 분기 |
|---|---|
| [SessionSync · Sync](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/features/auth/Sync.tsx) | 공통 `Providers`의 `SessionSync`가 `getMe` 캐시를 구독한다. 활성 사용자 ID를 키로 `Sync`를 마운트한다. `Sync`는 `connectSessionEvents()`와 REST 동기화를 관리한다. 메뉴 이동 시 연결을 유지하고 계정 교체나 로그아웃 시 기존 연결과 이벤트 구독을 해제한다. |
| [WorkflowHistoryEntry](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/features/workflow/WorkflowFeature.tsx) | `history_summary`가 있고 기간 검색과 상세 펼치기가 모두 꺼져 있으면 `HistoryHeader`에 제목과 최근 승인 시각을 전달한다. 승인 시각이 `null`이면 승인 이력이 없다고 표시한다. |
| [HistoryDetails](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/features/workflow/WorkflowFeature.tsx) | 기간 검색, 상세 펼치기 또는 요약 누락 시 보고서와 승인 이력을 조회한다. 조건에 맞는 승인 내역을 계산하고 제목과 시각 표시는 `HistoryHeader`에 맡긴다. |
| [companyMemberOptions()](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/features/company-admin/companyMemberOptions.ts) | 회사 ID별로 목록 캐시를 분리한다. 한 페이지에 최대 1,000명을 요청한다. 다음 커서가 없거나 이미 사용한 커서면 다음 페이지 요청을 중단한다. |
| [prefetchWorkspace()](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/features/auth/workspace-prefetch.ts) | 선택한 메뉴에 필요한 자료·부재·검토·이력 데이터를 TanStack Query로 미리 조회한다. |
| [prepareNavigation()](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/shared/api/navigation-reads.ts) | 페이지 진입 시 저장된 계정과 경로를 기준으로 초기 GET 요청을 준비한다. `takeNavigationRead()`는 같은 계정과 요청 키에만 결과를 한 번 전달한다. 미사용 요청 기록은 1초 후 비운다. |
| [rememberAccount() · discardNavigationReads()](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/shared/api/navigation-reads.ts) | 계정이 달라지면 이전 요청 기록을 비운다. 로그아웃 시 세션 저장소의 계정과 조회 범위를 제거한다. `discardNavigationReads()`는 대기 중인 조회 기록을 비운다. |
| [서비스 워커](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/scripts/shell-worker.js) | 현재 정적 빌드와 일치하는 공개 HTML만 최대 120초 재사용한다. API 응답은 서비스 워커 캐시에 저장하지 않는다. |

### 서비스 운영자 앱

```mermaid
classDiagram
    direction TB

    class ServiceOps
    class OpsCompanyManagement
    class OpsTeamManagement
    class OpsUsageReports
    class OpsSupport

    ServiceOps --> OpsCompanyManagement
    ServiceOps --> OpsTeamManagement
    ServiceOps --> OpsUsageReports
    ServiceOps --> OpsSupport
```

`apps/operator/src/features/service-ops/ServiceOps.tsx`는 선택한 메뉴에 따라 운영 화면을 구성한다.

| 화면 또는 모듈 | 제공 기능 |
|---|---|
| `OpsCompanyManagement` | 회사 목록 조회, 회사 등록, 관리자 복구, 회사 삭제 |
| `OpsTeamManagement` | 팀과 소속 구성원 관리 |
| `OpsUsageReports.tsx` | `OpsAiReports`는 AI 사용량을, `OpsStorageReports`는 저장량을 표시한다. |
| `OpsSupport` | 고객 문의 조회와 답변 |

운영자 API의 `setOpsCompanyMembership`과 `getOpsCompanyUsage`는 현재 운영자 화면에서 호출하지 않는다. 회사 관리자는 사용자 앱의 `/admin`에서 구성원과 회사별 사용량을 관리한다.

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

- `auth`는 닉네임 중복을 검사한다. `lookupReviewer`는 고유 닉네임을 정확히 조회한다. `searchReviewers`는 같은 회사의 활성 사용자를 부분 일치로 찾고, 미소속자는 정확히 일치하는 후보만 찾는다. 같은 팀을 우선하고 그 안에서 정확한 일치를 우선해 최대 10명을 반환한다. 이메일은 노출하지 않는다. 배정에는 UUID를 사용하며 검색만으로 원문 접근 권한을 부여하지 않는다([ADR-033](adr/ADR-033.md)).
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
| auth / settings | UC-00-01~10, UC-05-11, UC-06-05, SQ-01·11 | 세션·연동·설정·부재·가이드, 공용 양식 준비·세션 동기화 |
| workflow / document | UC-01-01~12, UC-00-07, UC-09-05 | 예약·슬롯·Job·실제 입력/파일·추적 |
| 업무 이력 / 회원 앱 | UC-01-05, [SQ-18](sequence-diagram.md#sq-18-업무-이력-조회) | 열람 범위·선택 요약·기간 검색·상세 조회 |
| transcription | UC-02-01~05, UC-05-13, SQ-05 | 녹음·전사·발화 구간 검증·단어집 |
| report / review | UC-03-01~03, UC-04-01~15, UC-04-22 | 정식/임시 버전·AI·개인 완료·결재·PDF |
| delivery | UC-04-16~21 | 승인별 메시지·목적지·수신 |
| evidence / reminder | UC-05-01~12 | 규칙 및 독립 사람 판정·요청·알림·정정 |
| lifecycle | UC-06-01~09 | 백업·복원·삭제·탈퇴 |
| 회사 관리 / 서비스 운영 | UC-09-01~05, SQ-14·17 | 회사 관리·구성원 페이지 조회, 자료 접근, 업무 인계와 예약 재배정 |

정책·상태·데이터·HTTP 계약은 연결된 원본을 따른다. v1.18에서는 BE·FE `main`의 조회, 양식 변환·검증, 전사 및 회원 화면 코드와 공개 API 계약을 대조했다. 실행 시험 결과는 해당 버전의 테스트 기록에서 확인한다.


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.19 | 2026-12-24 | 닉네임 검색과 배정 책임 구분 및 참조 갱신 |
| 1.18 | 2026-12-24 | 업무 이력과 회사 구성원 조회, 공용 양식 캐시, 전사 구간 검증, 회원 세션·화면별 조회 책임과 SQ-18 연결 반영 |
| 1.17 | 2026-12-21 | 실행별 슬롯과 회사 인계, 입력 역할, 생성·검수 계약, PDF 출력, 개인 완료와 사용자·운영자 앱 구성 반영 |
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
