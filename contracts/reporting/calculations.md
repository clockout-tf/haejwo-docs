# 양식별 계산 계약

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.0 |
| 갱신일 | 2026-12-14 |
| 책임 | 입력 검증과 계산·원본 데이터 보호 |
| 기준 | [OpenAPI](../../openapi.yaml), [제품 계약](README.md) |
| 상태 | 현행 설계 기준 |

---

## 입력과 정규화

`InputRole`의 `id`, required, formats, columns, key_columns, time_column, timezone, duplicate_policy를 등록한다. 선택된 입력의 역할은 사용자가 확인하고 run에서 고정한다. 필수 역할마다 한 논리 데이터셋을 매핑한다. 여러 파일 결합은 명시한 동일 스키마·키 검증 후에만 허용한다. 필수 열 누락, 알 수 없는 단위, 모호한 날짜/중복키/잘못된 타입은 명시 오류다. extra column은 승인된 입력 범위에서 무시할 수 있다. 샘플 파일명이 같다고 계약이 충족되었다고 판단하지 않는다. 원자료는 변환하지 않고 해시와 버전을 보존한다. CSV는 BOM 포함 UTF-8, JSON 배열/JSONL 객체, Parquet는 검증된 타입 및 자원 제한으로 파싱한다. 기존 파일/입력 용량 제한과 모든 입력 준비 게이트를 적용한다. 지원 형식과 파서의 호환성은 Backend의 잠금 파일과 실제 입력 시험으로 확인한다. 자료의 지시문은 데이터이지 실행 명령이 아니다.

시간은 원천 오프셋을 보존하고 등록 시간대로 정규화한다. naive 시각은 등록한 시간대가 확인된 경우만 해석한다. 참조 데이터는 KST 기준으로 검증한다. 구간은 `[start,end)`다. 기준일/월/부스 등 `scope_values`는 양식의 `scope_schema`로 검증하고 입력/계산 snapshot과 함께 고정한다. 날짜 필드와 기존 workflow period는 일치해야 한다. 다르게 지정된 기간은 자동 보정하지 않는다.

## 제한 연산: 개인 양식

개인 양식 등록자는 코드나 SQL을 입력하지 않는다. LLM이 입력 역할·필드 의미·연산 후보를 만든다. 서버는 `CalculationPlan`과 출력 facts_schema로 검증한다. 의미가 불분명하면 분자/분모·집계 단위·기간·중복·null 정책을 확인한다. 일반 연산 외에는 검증된 domain module을 사용한다. 직접 업로드한 JavaScript/Python/수식 문자열의 평가, 외부 URL, 임의 SQL, 원본 DB 질의를 금지한다.

| op | 입력 | 결과·유효성 |
|---|---|---|
| select | role_id, all/report_period, filters | 원본 행의 결정적 선택. report_period는 time_column 필수. 필터 AND, eq/ne/lt/lte/gt/gte/in/is_null/not_null. 타입 검증. null 비교는 is_null/not_null 외 false. |
| aggregate | 앞 select의 ID, function, column, group_by, null_policy, unit | count는 행 수(column null), count_distinct/sum/mean/min/max는 타입 있는 열. distinct는 null 제외/거절 정책. group_by가 있으면 그룹별 rowset. 비교 기준이 다르면 거절. |
| direct_value | 앞 select, column, unit | 유효 행 정확히 1개, 타입 일치. 0개 missing, 2개 이상 conflict. |
| ratio_percent | 앞 scalar 두 개, numerator_id/denominator_id | 같은 집계 의미의 단위/범위 확인. 분모 0은 not_observed/null. 결과는 numerator / denominator ×100, unit=percent. |
| difference | 앞 scalar 두 개, 동일 단위, left/right | left-right. 값/비교 기준 미확정이면 missing/conflict. 비율 차이는 명시 percent_point. |

연산 ID는 유일하고 앞에 정의된 ID만 참조한다. 순환, 중복 출력, 잘못된 타입 연결은 등록 실패다. group_by는 안정 레코드 키를 사용한다. 그룹별 산술 연산·복합 조인·윈도·백분위·코호트는 초기 개인 DSL의 지원 밖이다. 등록된 domain module을 사용하거나 자동 계산 지원 불가로 표시한다. `outputs`는 fact field_id→step_id로 지정한다. 선택 결과/rowset/스칼라 타입과 facts_schema가 일치해야 한다. 입력 전수 처리에 필요한 메모리/행수/실행 시간은 서버의 입력·연산 안전 한도으로 제한한다. 필드/행/키 수는 schemas.json의 한도보다 크지 않다. 한도를 조용히 잘라 숫자를 확정하지 않는다.

정수는 정확히 저장한다. Decimal은 문자열로 정규화한다(최대 30자리 정수부/18자리 소수부). 연산 내부는 Decimal 또는 정수, 나눗셈은 명시 precision/rounding을 적용한다. 표/차트/본문 표시는 등록 format에 따라 별도로 반올림한다. 표현 문자열에서 수치를 역산하지 않는다. 빈 관측과 실제 0을 구분한다. count 빈 집합 0은 범위가 확인된 경우에만 available이다. 평균/최솟값/최댓값의 빈 집합은 not_observed, 합계 빈 집합은 관측 없음(사용자가 정의한 0 의미 확인 전까지 null)이다. 필수 사실값이 미확정이면 완료/승인 전에 해결한다. 선택적인 null은 이유와 함께 표시한다.

개인 양식 예시는 `personal_fixture.json`의 실제 선언형 계획과 `verification/fixtures/personal_a.csv`/`personal_b.csv`다. 10/8→80%, 12/3→25%, 0분모→null을 독립 검증한다. 파일 업로드 및 실제 사용자의 규칙 해석은 이후 제품에서 검증한다. 이 예시는 임의 전문 계산 지원을 뜻하지 않는다.

## 도메인별 초기 5종

각 `module_key`/rule_version의 레지스트리는 code-defined이다. 실제 구현자가 등록한 모듈만 호출한다. 모든 `facts_schema` 출력 필드의 이름과 단위를 맞춘다. `authored_schema`는 LLM 작성/사용자 편집 공통이다. 샘플 데이터는 등록/레이아웃 검증용 synthetic fixture로, 실제 계산 원본이나 기대값으로 사용하지 않는다. 실제 원자료 기대값은 `verification/reference_oracles.json`과 이전 참고 수치 대사 자료에서 확인한다.

| ID | 입력·범위 | 핵심 계산/작성 |
|---|---|---|
| D04-02 | investment_documents_dataset, report_date | 월요일 00:00부터 직전 월요일 00:00까지 지난 달력 주(반열린 구간). 보고일 08:00 전 문서만 고려. doc_id 고유. 전주 비교는 한 주 더 이전. 파일명 `DOC_번호_기업_테마.pdf` 파싱과 원문 명시 판단 발췌는 제공 자료 정보로 표시. 주간 요약·주 테마·문서 판단·안건·행별 분석 전체 authored. 선택 주 빈 경우 결과 없음 안내(새 임의 문서 생성 금지). |
| D05-01 | clean 교육 로그, month | event_id 고유 검증. 전체 파일에서 session_id별 earliest/latest, course_complete 존재 여부 집계. 세션을 최초 이벤트 월/주에 귀속. 선택 월 고유 user_id는 distinct, 주별 합 금지. 월요일–일요일을 월 경계에서 자름. 월간 발생 수료 세션/세션×100. 체류 중앙값=(세션 마지막-첫 시각)/60; 실제 시청시간 아님. |
| D06-02 | 위치 로그·zone/collector metadata, zone_id | ENTER/LEAVE만 device+zone+시각+log_id 순으로 정렬. 연속 ENTER→LEAVE, 차이 ≥0 유효 체류. 총 방문은 ENTER 행 수. 전체 입장 ENTRANCE 고유 device가 도달률 분모. 같은 유형 BOOTH/SPECIAL의 중앙값(본인 포함), 경쟁 순위, 실제 일별 입장 분모와 유형 중앙값, 0분모 null/미관측. 300초 이상 체류/유효 방문, 동일일 2회 이상 ENTER 기기/부스 고유 기기. peak 시간 동점 이른 시각, 동시체류는 동일 시각 LEAVE 먼저. 상대 포지션 제목/설명 및 개선 제안은 전체 authored. 새 구현에서는 선택 기간을 명시하고, 양 경계의 pair 정책을 검증한다(참조의 전체 제공 기간 재현 우선). |
| D10-03 | 감사 로그/라벨/user/resource 4종, month | request_id 1:1, user/resource N:1 결합. normal 외 라벨=이상. 반복 실패 라벨을 KST day,user,IP별 정렬하고 gap>5분이면 새 사건. 원점수=2×반복사건+시간외 실패/성공 3/5+권한상승 실패/성공 5/10+중요자원 이상 성공 5. 일일 min(100,raw), 등급 경계 25/50/75. 관측일 일일 점수 평균; 월간 이상률=이상 건수 합/전체 건수 합. 무로그일 미평가. 상위 5일 score 내림차순/date 오름차순. 기간 총평·관리자 판단·후속 권고 authored. |
| D01-02 | benchmark_300, 선택 보충 manual | id 중복 거절, `is_trap_question=false` 일반 교과 원문을 출처로 제공. 보충 파일은 동일 ID 메타정보이며 새 모집단으로 합산하지 않음. 질문·제작 후보·표·콘티 타임코드/내레이션 등 LLM이 작성하고 사용자가 편집. 콘티 개수와 페이지는 가변. 실제 교육 효과/모델 평가 수치로 해석하지 않음. |

D06/D10 등 전문 모듈은 원본 참고 코드의 표시 문자열 생성 부분을 그대로 포팅하지 않는다. 실측 사실을 계산하고 typed result로 변환한다. 참조 코드는 독립 앱이 아니며 정식 런타임 모듈로 import하지 않는다. 첫 등록 정의의 일부 보조 도표/표현은 실제 화면과 원본 대조 시 보완한다. 25개 잔여 retained 양식은 `catalog_policy.json`과 원본 form/slot/계산 참조를 기준으로 동일 등록 검증을 통과해야 한다. 원본 의미를 추정한 신규 숫자를 fixture에 넣어 PASS 처리하지 않는다.

## 근거와 공개

각 available fact에는 하나 이상의 검증된 evidence ID가 있어야 한다. direct: 원문 버전, 추출 버전, 안전한 locator, 인용값 hash. calculation: 입력 버전/해시/선택 digest, 기간/시간대, 규칙 version, counts, 분자/분모, 정규화 version 및 필요한 선택 manifest 참조. system: 인증/업무 설정의 고정 스냅샷. sample은 등록 검증에서만 사용한다. 실제 Revision에 `scenario`를 실측처럼 저장하거나 sample evidence를 포함하지 않는다. 수동 작성 권고/가정은 authored로 저장한다. 원문 인용 수치와 원시 계산을 같은 검증 수준으로 표시하지 않는다.

LLM이 사실값을 쓰거나 원자료에서 복사한 수치를 위조할 수 없다. 제한 연산/등록 모듈에서 나온 facts를 읽기 입력으로 전달하고 authored만 생성한다. 사람이 쓴 문장 안의 숫자도 편집 가능하다. 불일치 후보는 표시하되 사실값을 바꾸지 않는다. 검수는 실제 field/block ID를 반환하고 자동 덮어쓰지 않는다. 공개 범위는 데이터 바인딩 전 적용한다. 숨긴 값의 합계/그래프/본문/근거에서 유출되는지 검사한다. 범위에 맞는 별도 지표 정의가 없는 파생값은 제외한다.
