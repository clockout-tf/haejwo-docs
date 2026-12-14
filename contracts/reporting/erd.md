# 데이터 계약 — ERD 변경

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.0 |
| 갱신일 | 2026-12-14 |
| 책임 | 회사 소유권과 보고서 구조의 데이터 제약 |
| 기준 | [OpenAPI](../../openapi.yaml), [제품 계약](README.md) |
| 상태 | 현행 설계 기준 |

---

이 문서는 `erd_delta.json`을 설명한다. JSON은 물리 타입·NULL·FK·유일성·TX 제약을 명시한 추가된 데이터 구조의 변경 정의다. 실행 마이그레이션이 아니다. 기준은 BE `74bc43b`의 `app/platform/database/erd.json`에서 실제로 확인한 테이블 및 컬럼이다. 현재 migration/schema의 실제 CHECK와 인덱스는 구현자가 대조한다. `owner_active_xor`, `purged_minimum_row` 등 이름은 JSON의 conventions와 아래 불변식을 적용하는 명세 표기이며 그대로 SQL에 복사하지 않는다.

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

## 신규 테이블

| 테이블 | 주 키·주요 필드 | 제약 |
|---|---|---|
| companies | id UUID, name text, status text, revision/authz_revision bigint, quota_bytes bigint, 생성/종료/삭제 기한 | 상태 active/admin_vacant/retired; quota≥0; 활성 관리자 검사 TX |
| company_memberships | UUID, company_id/user_id UUID FK, active/is_admin boolean, revision bigint, timestamps | UQ(company_id,user_id), admin→active, last admin 검사 |
| company_storage_usage | company_id PK/FK, used_bytes/reserved_bytes bigint | 둘 다 ≥0, quota 검사 TX |
| company_purge_tasks | UUID, company_id UUID(의도적으로 FK 없음), status, due, digest, lease, retry, stage, 시각 | UQ(company_id), 기존 team purge 패턴, account independent |
| template_registration_drafts | UUID, owner XOR, 원본 ref/복제 ID, 후보/질문/응답/검증 JSONB, revision/digest, status, 만료 | 활성화 단일 결과, ready digest 일치, 취소/만료 후 late result 차단 |
| personal_finalizations | UUID, run/revision/owner, finalized_by, 시간, snapshot SHA256, access_state/expires_at | UQ(run_id), UQ(revision_id), private only, 승인 FK 없음 |

## 기존 변경

`owner_id`는 현재 사용자 FK의 이름을 유지한다. 회사 UUID를 넣지 않는다. `owner_kind`, `owner_company_id`를 추가한다. 정상 user/company 자원은 정확히 한 소유 FK만 갖는다. 공용 양식만 둘 다 null + public을 허용한다. 기존 최소 관계 행은 현행 purged 제약의 예외 범위 안에서만 NULL을 허용한다. `report_templates`의 소유별 부분 유일 인덱스는 public/user/company 각각 분리한다.

| 대상 | 소유/변경 |
|---|---|
| workflows/runs/reports/revisions | owner XOR, 실행 당시 context 및 completion 정책, 별도 담당자/기여자. `body` JSONB 판별형. Revision 불변 |
| schedules | owner XOR, 담당자·고정 문맥/완료 정책. 탈퇴 시 pause, 명시 인수 |
| documents/document_versions/recordings | owner XOR. 직접 회사 입력은 회사 owner. 사본은 별도 버전과 제공 근거 |
| file_refs/upload_reservations | owner XOR, actor 분리. 업로드 중복 키는 owner별. 논리 참조·용량 예약 원자적 |
| report_templates/assets | owner XOR 또는 public, flow_v2, visibility, digest, asset_key. UQ(template_id,asset_role,asset_key) |
| jobs/job_attempts | owner XOR, actor/epoch, 시도 비용 owner와 실제 호출자 분리. effect_key와 실행권 규칙 유지 |
| backup/deletion 계열 | owner XOR, 서명 manifest·보존·복원. 기존 개인/회사 purge 분리 |
| resource_grants | 회사 owner와 실제 resource 일치, role 및 활성 멤버 검증. 기존 resource_kind/id/user/role 유일성 유지 |
| report_outputs | purpose, render_spec/document digest. review와 personal_export 혼용 금지 |
| input_items / edit_sessions | 입력 role_id, 회사 library 식별, 편집 epoch/기존 버전 조건 |

독립적으로 만료하는 자식 레코드(출력, 검토·승인, 발송, 증빙, 전사, 오디오 조각 등)는 저장 시 owner 스냅샷을 갖는다. 현재 부모 FK와 독립 보존 규칙을 유지한다. 살아 있는 자식의 부모가 최소 관계 행으로 정리된 경우에도 접근·회사 삭제 판단이 가능해야 한다. 모든 자식은 새 쓰기에서 부모 owner와 일치한다. 사용자 대상 알림/확인 상태의 user_id는 실제 대상 사용자이지 자원 소유자가 아니다. 회사 소유의 알림 근거는 별도 ownership snapshot으로 확인한다. 개인 설정·통합 자격증명·기기·command keys·세션은 개인으로 남긴다. 전체 대상과 정확한 필드 타입은 ERD delta를 따른다.

## 보강 제약

- 정형 입력 role_id는 고정 양식 정의와 일치한다. 원본 hash/버전/선택/업로드 owner의 허용 관계를 검사한다.
- 회사 리소스의 `owner_company_id` 및 actor_scope의 company_id는 같아야 한다. 팀 FK가 있으면 저장 당시 해당 회사 소속 팀임을 검사한다. 기존 독립 팀 과거 기록은 편입 후에도 개인 소유다. 이전 context의 팀 UUID는 역사 정보로 보존한다.
- `active_slots.owner_id`는 **실행 사용자** PK다. 회사별 슬롯으로 바꾸지 않는다. 개인 및 여러 회사 업무를 포함해 한 사용자당 동시에 한 활성 실행이다. run FK와 슬롯 실행자 일치. 회사 담당자 교체는 old slot 해제 후 명시 인수 시 새 슬롯 확보한다.
- DB CHECK로 다른 테이블의 권한을 검사하려 하지 않는다. FK, UQ, CHECK와 TX 잠금에서 교차 관계를 검증한다. 현재 `schema.py`가 요구하는 정리 최소 행 형태를 유지한다.
- 양식 활성화의 digest는 후보, 자산 hash, 규칙 버전, 검증 케이스와 출력 환경을 포함한다. 기존 `report_template_assets`의 markdown/docx 두 역할은 그대로 유지한다. flow_v2는 upload/clone 출처별 필수 자산을 검증한다. `schema`의 고정 JSON이 정식 정의다.
- 권한 검증 이후 파일 다운로드·외부 호출·Worker 결과 반영 전에 필요한 최신 권한/lease/epoch를 다시 확인한다. 회사 범위 인덱스는 owner_company_id + 실제 필터 컬럼/시각, membership active, purge due 등 실제 조회에 맞춰 추가한다. 회사 소유 여부를 폴더 이름으로 추정하지 않는다.

## 마이그레이션·롤백 원칙

1. 실제 복제 DB에서 기존 migration head 및 기존 정리/백업/owner 조회를 확인한다. DB 스냅샷과 기존 승인 파일 hash를 저장한다. 운영 DB를 사용하지 않는다.
2. 새 회사/멤버십/용량/등록/완료 테이블과 nullable 회사 소유 컬럼을 additive로 추가한다. 기존 사용자 owner 및 기존 public template은 명시 owner_kind로 backfill한다. 현재 팀은 company_id=NULL. 모든 과거 revision/approved bytes는 손대지 않는다. 기존 종속 레코드의 소유자는 확인되는 실제 관계에서만 채운다. 귀속을 확인할 수 없으면 누락 사실을 기록한다.
3. 새 `owner_id` nullable 조건과 새 XOR/부분 유일 인덱스는 기존 row 검증 후 적용한다. 기존 purged NULL 예외는 그대로 유지한다. 기존 `owner()` 호출, 파일 저장량/삭제 SQL, `create_ref`, Job·백업·SSE, API 검증을 함께 전환한다. 알 수 없는 owner 또는 신규 포맷을 과거 개인으로 fallback하지 않는다.
4. 신규 flow_v2/회사 쓰기는 기존 인증·회사 소속·자원 권한·담당자·버전 조건을 모두 검사한다. 별도 PoC 기능 활성화 환경 변수로 권한을 대체하지 않는다. 회사와 개인 원본 파일 참조의 독립 삭제·quota·검토·발송 및 이전 승인 파일을 실제 비교한다. 대표 양식 등록 전에는 해당 양식을 선택 목록에 활성으로 표시하지 않는다.
5. 실패 시 신규 쓰기를 중지한다. 기존 데이터에 영향을 주지 않은 실험 DB는 미리 확보한 테스트 스냅샷으로 복원한다. 이미 회사/flow 데이터가 생성된 DB에서는 구형 코드로 무조건 되돌리지 않는다(신규 owner NULL/새 포맷 해석 불가). 호환 읽기/백업 제공을 유지하거나 전체 실험 DB를 폐기한다. 운영 배포 전 별도 롤백 리허설 및 보안 검토 필수. 데이터 삭제/스냅샷 복원은 실제 작업자의 명시 확인 후 실행한다.

실행 DDL과 적용된 revision의 기준은 Backend의 기존 migrations 및 `app/platform/database/schema.py`다. 문서 정리를 이유로 이미 적용된 revision ID, 물리 테이블명 또는 과거 저장 형식을 변경하지 않는다. 업그레이드·경합·기존 승인본 보존은 실제 DB에서 별도로 검증하며, 문서 존재를 시험 통과로 해석하지 않는다.
