# 구현 인터페이스 및 데이터 흐름

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.8 |
| 갱신일 | 2026-12-24 |
| 책임 | 모듈 경계와 구조화 보고서의 데이터 흐름 |
| 기준 | [OpenAPI 1.25.1](openapi.yaml), [기능 명세 §15](feature-specification.md#15-보고서회사-소유권-확장-계약), [보고서·회사 소유권](reporting-ownership.md), [ADR-029](adr/ADR-029.md), [시스템 구조](system-architecture.md) |
| 상태 | 현행 설계 기준 |

---

이 문서의 의사 시그니처는 모듈의 책임과 데이터 흐름을 설명한다. 실제 프로젝트의 기존 Protocol과 AI 비용/콜백/실패 의미는 보존한다. 불필요한 클래스나 DI 프레임워크를 추가하지 않는다. 기계 판독 API 스키마는 [OpenAPI](openapi.yaml)의 `components.schemas`를 기준으로 한다. 등록한 양식의 facts_schema/authored_schema/scope_schema를 함께 적용한다. schema 검증만으로 권한·계산·의미가 검증되었다고 판단하지 않는다.

## 모듈별 책임과 호출 방향

- settings: 등록 후보, 원본/안전 자산, 의미 ID, version 및 계약 검증을 소유한다. document의 공개 추출 기능을 사용한다. report의 제한 연산/계산 레지스트리 검증 결과를 호출한다. 분석 Job은 기존 Worker가 조율한다.
- auth: 사용자/회사/팀 멤버십, 권한과 회사 상태/epoch를 소유한다. workflow, report, document, settings가 권한 API를 호출한다. auth가 보고서를 작성하지 않는다.
- workflow: 입력 선택/전체 준비, 업무 run, 고정 owner/context/policy, actor 슬롯, Job 등록과 실행권을 소유한다. use_cases가 모듈 간 TX를 조율한다.
- report: 계산, 작성/검수 포트, body validation, immutable Revision, edit merge, 투영/바인딩/렌더 snapshot을 소유한다. 특정 양식 이름을 router/FE 업무 흐름에 하드코딩하지 않는다.
- review/delivery/lifecycle: 현재 승인 및 외부 효과, 보존·삭제·복구의 실제 계약을 확장한다. 회사 삭제 조율은 lifecycle, 각 소유 모듈이 데이터 삭제를 수행한다. 승인/전달은 report의 공개 고정 결과를 사용한다.
- classification: 자원별 등급·단일 열람 제한·요청·감사와 현재 정책 판정을 소유한다. 문서·보고서·출력·검색·백업·전달 모듈은 공개 정책 판정을 호출하고 소유권·기존 grant 검사를 계속 수행한다. 분류 관리자 권한은 본문 접근을 부여하지 않는다.

정책 변경 use case는 정책 버전, 요청·감사 이벤트와 필요한 파생물 재평가 등록을 함께 확정한다. DB 외부 호출·다운로드·전달과 Worker 결과 공개 시점에 최신 정책을 다시 확인한다. 세부 상태와 보존은 [ERD §14](erd.md#14-문서-기밀-등급-정책-데이터), [상태 전이 §12~13](state-machine.md#12-구조화-보고서회사-소유권-확장-전이), [보고서·회사 소유권](reporting-ownership.md)을 따른다.

## 실제 인터페이스와 개념 모델

### 개념 모델

```python
# 의사 타입. 생성하거나 실행할 제품 코드가 아니다.
OwnerRef = UserOwner | CompanyOwner
WorkContext = PersonalContext | StandaloneTeamContext | CompanyContext
CompletionPolicy = Literal['private_finalize', 'independent_review']

class MetricCalculator(Protocol):
    def calculate(self, inputs: PreparedInputs, scope: FrozenScope,
                  plan: DomainPlan) -> CalculatedFacts: ...

# 실제 계산 primitive/DSL은 pure functions. domain module만 레지스트리에서 선택.
def execute_rules(plan: DeclarativePlan, inputs: PreparedInputs,
                  scope: FrozenScope) -> CalculatedFacts: ...

def validate_definition(candidate: TemplateDefinition, assets: VerifiedAssets,
                        registry: RuleRegistry) -> ValidationResult: ...

def validate_body(definition: TemplateDefinition, body: TemplateDataV2,
                  evidence: AllowedEvidence) -> None: ...

def merge_edit(base: TemplateDataV2, draft: EditableBodyV2,
               definition: TemplateDefinition) -> TemplateDataV2: ...

def project_data(body: TemplateDataV2, definition: TemplateDefinition,
                 audience: VerifiedAudience) -> ProjectedData: ...

def bind_document(definition: TemplateDefinition, projected: ProjectedData,
                  context: FrozenRenderContext) -> BoundDocument: ...
```

### 구현 인터페이스

| 호출 | 입력 | 반환값 |
|---|---|---|
| `ReportGenerator.generate` | 자료 목록, 양식(`template: JsonObject`), 프롬프트 버전, 요청 시작 콜백 | `AIResponse` |
| `ReportInspector.check` | 본문, 자료 목록, 요청 시작 콜백 | `AIResponse` |
| `PdfRenderer.render` | 제목, 본문, 작성자, 선택 사항인 DOCX 양식과 표 머리글 정보 | PDF 바이트(`bytes`) |
| `flow_pdf.render` | 렌더러, 제목, 출력 문서, 선택 사항인 인쇄 설정 | PDF 바이트(`bytes`) |

생성 전에는 `estimate_generation`, 검수 전에는 `estimate_review`로 비용을 추정한다. 두 호출은 예상 입력·출력 토큰 수와 가격 정보를 반환한다. `on_request_started`는 실제 요청의 시작을 기록하는 선택 콜백이다.

`PreparedInputs`에는 실제 document/transcript version, 해시, 정규화 version, 역할/타입, 데이터 범위와 권한 snapshot을 포함한다. `CalculatedFacts`는 facts map, evidence map, 경고, 누락 상태다. `GenerationContract`는 생성 입력을 설명하는 개념 모델이다. 실제 생성기는 `JsonObject`로 양식 정보를 받는다. 개념 모델은 template version/digest, authored schema, writing guide, 검증된 facts와 허용 원문/evidence ID만 포함한다. LLM 응답은 authored + 작성 근거/후속 업무 후보만 받는다. 일반 `facts` 쓰기는 허용하지 않는다. 모델별 Structured Output 제한으로 등록 schema를 그대로 제공할 수 없으면 허용된 전용 출력 subset으로 변환 후 full server validation한다. 추정·요청 시작·사용량 추적·unknown 처리 계약을 바꾸지 않는다. 모델 성공 결과를 다른 스키마에 맞추려고 자동으로 임의 보정하지 않는다.

## 입력 수집과 예약 설정

### 양식 등록과 입력 역할

일반·개인 양식의 MD+DOCX 등록 화면은 입력 역할 설정을 제공하지 않는다. 서버는 공개 스키마에 `title`과 `sections`만 허용한다. `input_roles`를 추가하면 HTTP 422를 반환한다. 역할이 이미 정의된 양식은 해당 역할을 조회하고 실행할 수 있다.

`InputRole`은 양식 작성자가 고정된 양식 버전마다 정의하는 안정 `id`, 선택 화면 표시용 `display_name`·`guidance`, 허용 `formats`·`columns`, 업무 키와 필수 여부를 담는다. `display_name` 생략 시 role ID를 표시하고 `guidance` 생략 시 안내 UI를 숨긴다. 필드가 있으면 기존 길이 검증을 유지한다. 실행자·일정·AI는 역할 정의나 필수 여부를 바꾸지 않는다. 계산에 실제로 필요한 역할은 `required=true`여야 한다.

### 자동 수집과 직접 선택

| 입력 경로 | 처리 기준 |
|---|---|
| 일반 자동 수집 | 실행 또는 예약의 `title_query`로 파일 이름을 검색한다. 보고서 제목과 검색어는 별도 값이다. |
| 역할별 자동 수집 | `role_mappings`의 각 항목에서 `role_id`, `source_ids`, `title_query`를 읽는다. 지정된 출처의 파일 이름에 해당 역할의 검색어가 포함되는지 확인한다. |
| 직접 입력 | 사용자가 역할을 선택하면 `InputSelection.role_id`로 전달한다. |
| 회사 라이브러리 | 서버는 요청의 `company_document_version_id`로 회사 자료의 버전과 접근 권한을 확인한다. 해당 버전 ID를 `input_items.document_version_id`에 저장한다. |

서버는 출처의 활성 상태와 현재 업무의 접근 권한을 확인한다. 역할별 허용 형식을 확인하고 CSV·JSON·Parquet 자료의 스키마, 필수 열과 업무 키를 검증한다. 한 역할에 유효한 후보가 하나이고 그 후보가 다른 역할과도 겹치지 않을 때만 자동 연결한다. 후보가 없거나 모호하면 사용자가 선택한다. AI는 역할을 추론하지 않는다.

회사 PC 입력 작업은 지정 버전(`designation_version`)과 기밀 정책 버전(`classification_policy_version`)을 `jobs.input_ref.company_pc_policy_snapshot`에 저장한다. 서버는 PC 명령을 인수할 때와 결과를 반영할 때 현재 권한과 버전을 다시 검사한다.

같은 Run에서 같은 raw SHA-256 bytes는 계산에서 한 번만 집계하지만 별도 입력의 source, owner, 권한과 provenance는 보존한다. 다른 파일의 업무 레코드는 `key_columns`와 고정 계산 규칙으로 중복 제거하고 불명확하면 계산하지 않는다. 빠진 필수 역할은 같은 Run을 대기시켜 보완 후 재개하며 선택 역할 누락은 표시 후 진행할 수 있다. 녹음/전사는 계산 의존 자료를 대체하지 않는다.

### 예약 회차와 담당자 변경

`schedule_occurrences.settings_snapshot`은 회차 생성 시 schedule/template version과 digest, scope, source IDs, role mapping을 고정한다. 회차 시작·수집·계산 및 외부 효과마다 현재 권한·기밀 정책을 확인한다. snapshot은 권한이나 source 접근을 부여하지 않는다.

회사 관리자는 일시 중지된 예약만 재배정한다. 서버는 입력 방식을 직접 입력(`direct`)으로 초기화한다. 입력·출력 소스, 역할 매핑과 수신자 설정을 지운다. 후임자는 필요한 설정을 다시 입력한 후 예약을 활성화한다.

### 열람 대상과 출력 데이터

`VerifiedAudience`는 서버가 현재 역할/공개 그룹/근거 접근으로 만든 값이다. `ProjectedData`는 허용된 블록과 사실/작성값, 렌더에 필요한 자산만 포함한다. 접근 가능한 원문만 인용한다. `FrozenRenderContext`는 revision/template/definition digest, audience key, 고정 config digest, 렌더러/폰트/페이지 설정을 포함한다. ReportLab이 PDF를 생성한다. 호출부는 반환된 바이트를 기준으로 파일 해시를 계산한다. 렌더러는 업무 정책, AI 계산, 수신자 결정, 승인 상태를 처리하지 않는다.

## DTO와 양식 바인딩

`TemplateDataV2`는 `body_format`, `data.facts`, `data.authored`, `data.provenance`, `data.authored_evidence`, `layout_patch`, `followups`를 가진다. 외부 Revision ID/owner/version/template ID는 body 중복 없음. `EditableBodyV2`는 `body_format`, `authored`, `authored_evidence`, `layout_patch`, `followups`만 쓴다. OpenAPI의 기존 `EditDraft` 외곽 `{title, body, delivery_config}` 유지. 새 본문 저장에는 신규 schema를 요구하고 구형 생성과 혼용하지 않는다. 구형 이행 기간에는 legacy template에만 legacy body를 쓰며, 해당 양식이 flow_v2로 활성화되면 종료한다. legacy 승인 파일/과거 body는 변경하지 않는다.

`facts`와 `authored`의 키는 의미 필드 ID다. rowset은 `{order:[row_id], rows:{row_id:{field_id:value}}}`. order와 rows의 키 집합이 정확히 일치한다. 사실 행 ID는 source business key 또는 승인된 canonical composite digest; 새 작성행은 서버/FE가 충돌 없는 UUID 기반 ID를 할당하고 저장 시 검증한다. 위치/인덱스로 사실 ID를 다시 만들지 않는다. `DocumentSpec.blocks`의 ID는 의미 ID다. fixed, field(heading/paragraph/metric/caption), table, chart, repeat, image만 허용한다. 스타일과 페이지 규칙은 등록 값이다. `DataRef`는 origin+field_id로만 바인딩한다. 셀은 source row의 field_id 또는 작성 overlay를 참조한다. 실제 필드/셀 타입, 해당 표의 row_source와 연결해야 한다. `group_by_field`는 상위 repeat row ID를 참조하는 작성용 행 필터이며, 등록된 관계만 허용한다. 반복 블록 instance ID는 고정 block ID와 row ID를 canonical hash로 합성해 128자 이내로 유지한다. 차트는 동일 fact rowset에서 값/축/series를 읽고 SVG로 표현한다.

`LayoutPatch.block_order=[]`는 등록 순서, 비어 있지 않으면 모든 기본 block ID의 중복 없는 순열이다. hidden_block_ids는 선택 표시만 숨긴다. 필수 표시는 숨긴 상태로 확정할 수 없다. `tables` 항목 없음은 기본 row/column 순서, 항목이 있으면 row_order/column_order는 현재 표시할 정확한 순서다. 계산 행 삭제는 표시 제외이며 facts 및 분모 불변이다. 작성행의 실제 삭제는 authored.rowset에서 제거하고 고아 binding/overlay를 함께 정리한다. 표에 추가된 계산 행의 새 셀은 작성용 메모로 취급하고 계산으로 위장하지 않는다. `custom_cells`는 `authored_field_id`로 등록된 확장 키를 참조한다. 서버는 허용 `layout_patch`에서 도출한 custom key의 타입(텍스트)과 편집 범위를 동적 스키마에 결합한다. 임의 extra authored key 금지. 고정/사실 셀의 overlay로 원본 값을 바꾸지 않는다. 필수 열/행 또는 출력 의미에 필요한 범위를 제외할 때 완료/승인 게이트에서 차단한다. 기존 지원 한도를 초과하면 오류로 반환한다.

가로 4정렬, 세로 3정렬, 색, 굵기, 크기, 행간, 여백, 행 최소 높이, 열 너비, 선 스타일을 allowlist로 제한한다. 각 스타일 우선순위는 template→block/table→column→row→cell. 동일 대상/속성 중복은 거절한다. HTML/CSS/JS 문자열, 임의 URL, 경로, 식별되지 않은 binding은 금지한다. 문단 높이는 내용으로 결정하며 정렬·최소 높이는 글을 자르지 않는다. `BoundDocument`는 읽기용 표현이며 정식 원본을 대체하지 않는다. `edit_target`은 작성 필드/row cell/custom cell의 의미 키만 제공하며 read-only audience에서는 null, editable=false다. 값 편집과 스타일 권한을 독립 검사한다. `document_digest`는 digest 자신을 제외한 canonical UTF-8 JSON의 SHA256. 비교/검수/반려에서 같은 ID를 사용한다.

## 처리 단계별 트랜잭션 경계

### 실행과 재개

사용자는 수동 업무를 여러 개 동시에 진행할 수 있다. 서버는 업무 ID와 실행 ID로 각 실행을 구분한다. 대시보드의 `active_run`은 최신 활성 실행 한 건만 반환한다. 사용자당 LLM 동시 실행은 1개로 제한한다.

담당자 부재로 차단된 최신 실행을 재배정해도 자동으로 재개하지 않는다. 후임자가 재개를 요청하면 서버는 `expected_state_version`과 `expected_assignment_epoch`를 현재 실행 버전과 배정 버전에 대조한다. 값이 다르면 요청을 거부한다. 재개 단계에 필요한 슬롯을 확보하지 못하면 `waiting_slot` 상태로 대기한다.

### 생성부터 승인까지

1. `startWorkflow`에서 양식 버전, owner/context/completion, scope, 담당자와 슬롯을 확인한다. 등록 활성화가 되지 않은 양식의 생성은 차단한다.
2. 기존 입력 완료 Job에서 모든 자료를 검증한다. prepared snapshot 고정 후 계산 및 LLM 작성은 DB TX 밖. 결과 확정 TX에서 현재 scope/lease/권한을 확인하고 immutable body와 검수 Job을 같이 저장한다.
3. 프런트엔드는 `startEdit`으로 편집을 시작하고 `heartbeatEdit`으로 세션을 유지한다. `saveDraft`로 임시 저장하고 `commitEdit`으로 변경을 확정한다. 클라이언트가 받은 사실값은 표시만 한다. 서버가 base의 facts/provenance digest를 보존하며 authored/표/스타일만 병합한다. 낡은 revision/draft_version은 기존 409.
4. 개인 완료는 개인 owner+private 정책+최신/dirty/필수 필드/슬롯 검사를 하고 finalization/상태/슬롯을 TX로 확정한다. PDF 없이 완료 가능. `personal_export`는 실제 PDF Job이며 승인 효과 없음. 외부 전달·증빙 배정은 독립 승인 필요.
   보고서 완료와 기밀 등급 변경은 별도 명령·감사 이벤트다. 완료는 기밀 등급이나 공유·전달 권한을 낮추지 않으며, 등급 변경은 `finalized`/`approved` 상태·승인 snapshot·승인 파일을 변경하지 않는다. 개인 전용 등급 변경은 [기밀 등급 정책](feature-specification.md#321-문서-기밀-등급)의 서버 판정과 owner 확인을 따르며, 입력 상속 제한과 외부 전달 검증은 그대로 적용한다.
5. 독립 검토는 audience별 안전한 투영을 고정 출력으로 만든다. 승인 TX에 latest/digest/독립 검토자/회사 authz/실제 파일/첨부를 검증한다. 승인 파일을 변경하지 않고 기존 delivery/storage/evidence/reminder 경로를 사용한다. 결과가 확인된 실패 단계만 복구한다. 퇴사 또는 권한 회수는 reporting-ownership.md를 따른다.

### PDF 생성과 전달

| 대상 | 처리 시점과 표시 내용 |
|---|---|
| 보고서 PDF | 서버가 확인한 작성자 이름을 모든 페이지 오른쪽 하단에 표시한다. |
| Gmail 수신자별 PDF | 승인 해시를 계산하기 전에 모든 페이지 하단에 수신자 이름을 표시한다. 외부 수신자나 식별이 불확실한 대상은 `외부 N`으로 표시한다. 이메일 주소는 표시하지 않는다. |
| 브라우저 다운로드 사본 | 보고서·수신자 PDF 사본 상단에 다운로드 사용자의 표시 이름과 UTC 시각을 추가한다. 승인 파일, 승인 해시와 백업 원본은 변경하지 않는다. |
| 업로드 원본과 PC 저장 파일 | 다운로드 사용자와 시각을 추가하지 않는다. |

실제 PDF 생성에 성공한 경우에만 검토 출력을 준비 완료로 표시한다. 승인 전에 이전 워터마크 규칙으로 생성한 출력은 다시 만든다.

회사 보고서를 승인한 후 PC에 저장할 때 서버는 현재 담당자, 출력 소스와 장치의 활성 상태, 기밀 등급의 외부 저장 허용 여부와 승인 파일 해시를 확인한다. 저장 결과가 불명확하면(`unknown`) 자동으로 재시도하지 않는다. 기존 작업의 결과를 먼저 대조한다.

## 최초 초안 및 AI 비용 경계

활성 공용·자사 `flow_v2` 양식의 최초 AI 초안은 개인·회사 업무 모두에서 사용자가 편집할 수 있는 작성 영역 전체를 대상으로 한다. 사용자 작성 전용 내용, 표·반복 행·사용자 정의 영역, 분석·계획도 포함한다. 계산 모드 `none`은 계산값 없이 진행하고 `declarative`·`domain`은 서버에서 계산·검증한 facts와 근거를 읽기 전용으로 제공한다. 근거가 부족하거나 충돌하는 사실은 확인 후보로 반환한다. AI는 계산값·수식·고정 원본·승인·서명·검토 이력을 만들거나 바꾸지 않는다. 최초 생성 뒤 본문은 사용자가 직접 수정하며 최초 검수·재검수는 발견 사항만 반환한다.

각 실제 provider 호출은 기존 입력·기밀·권한·Job별 상한을 통과해야 한다. 비용 귀속은 불변 owner 기준으로 개인 owner는 개인, 회사 또는 회사 소속 팀 owner는 회사 공용 예산 한 곳에만 한다. 회사별 UTC 일간·월간 운영 한도를 호출 직전에 검사하고 같은 회사의 확정 실비·활성 예약·unknown을 포함해 예상 상한을 원자적으로 예약한다. 응답 토큰과 검증된 가격으로 같은 시도를 한 번 정산한다. 확실한 미호출만 예약을 해제하며 결과 불명확은 대조 전까지 unknown 예약으로 유지한다. 금액은 운영 설정으로 두고 팀·직원별 비용 집계는 만들지 않는다. 상세 상태 전이는 [상태 전이 §4](state-machine.md#4-자료-확보녹음ai-처리), 오류와 조회는 [API](api.md) 및 [ADR-029](adr/ADR-029.md)를 따른다.

## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.8 | 2026-12-24 | HTTP 계약 참조 갱신 |
| 1.7 | 2026-12-21 | OpenAPI 1.24.0 기준으로 생성·출력 인터페이스, 입력 수집, 예약 인계, 실행 재개와 승인 파일 처리 절차 갱신 |
| 1.6 | 2026-12-18 | OpenAPI 1.22.1 선택적 입력 역할 표시명·안내 동기화 |
| 1.5 | 2026-12-18 | 입력 역할·역할별 자동 수집·계산 준비 게이트와 예약 회차 snapshot 동기화 |
| 1.4 | 2026-12-17 | flow_v2 최초 초안 범위와 회사 AI 비용 게이트 동기화 |
| 1.3 | 2026-12-16 | 구조화 보고서의 사실·작성 분리와 개인 완료 경계 반영 |

## 현행 구현 위치

BE 경로는 `app/`, FE 경로는 `apps/user/src/features/`를 기준으로 한다.

| 처리 단계 | BE | FE |
|---|---|---|
| 양식과 입력 역할 | `modules/settings/personal_templates.py`, `modules/settings/template_definition.py`, `modules/settings/service.py` | `settings/PersonalTemplates.tsx` |
| 자료 선택과 PC 수집 | `use_cases/input_flow.py`, `use_cases/pc_flow.py`, `modules/workflow/pc.py` | `workflow/WorkflowFeature.tsx`, `workflow/ScheduleOptions.tsx` |
| 실행과 회사 예약 인계 | `modules/workflow/service.py`, `use_cases/company_flow.py` | `workflow/company-schedule.ts`, `company-admin/CompanySchedules.tsx` |
| 생성과 검수 | `modules/report/contracts.py`, `platform/openai_report.py`, `modules/report/flow_generation.py` | `report/ReportFeature.tsx` |
| 계산과 편집 | `modules/report/calculations.py`, `modules/report/flow_body.py`, `modules/report/bound_document.py` | `report/flow-document-edit.ts` |
| 완료와 출력 | `modules/report/service.py`, `modules/report/renderer.py`, `modules/report/flow_pdf.py`, `modules/document/pdf_watermark.py` | `report/PersonalCompletion.tsx`, `report/ReportFeature.tsx` |
