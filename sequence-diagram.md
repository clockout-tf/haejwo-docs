# 해줘 시퀀스 다이어그램

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.21 |
| 갱신일 | 2026-12-24 |
| 책임 | 구성 요소 간 호출 순서와 트랜잭션 경계 |
| 기준 | [상세 기능 명세 v3.30](feature-specification.md), [유스케이스 v2.24](use-cases.md), [시스템 구조도 v2.36](system-architecture.md), [API v1.40](api.md), [OpenAPI 1.25.1](openapi.yaml), [ERD v1.26](erd.md), [상태 전이 v1.25](state-machine.md), [기술 스택 v1.19](tech-stack.md), ADR-003~005, [ADR-027](adr/ADR-027.md), [ADR-028](adr/ADR-028.md), [ADR-029](adr/ADR-029.md), [AGENTS.md](AGENTS.md) |
| 상태 | 현행 설계 기준 |

---

**목차**

- [1. 시퀀스 다이어그램 구성 요소](#1-시퀀스-다이어그램-구성-요소)
- [2. SQ-01 로그인 및 통합 메인](#2-sq-01-로그인-및-통합-메인)
- [3. SQ-02 예약 실행 및 활성 슬롯](#3-sq-02-예약-실행-및-활성-슬롯)
- [4. SQ-03 Job 전달·실행·복구](#4-sq-03-job-전달실행복구)
- [5. SQ-04 입력 자료와 PC 접근](#5-sq-04-입력-자료와-pc-접근)
- [6. SQ-05 녹음 조각 및 자동 전사](#6-sq-05-녹음-조각-및-자동-전사)
- [7. SQ-06 AI 초안과 최초 검수](#7-sq-06-ai-초안과-최초-검수)
- [8. SQ-07 편집과 승인 경합](#8-sq-07-편집과-승인-경합)
- [9. SQ-08 검토 요청·PDF 준비·승인 확정](#9-sq-08-검토-요청pdf-준비승인-확정)
- [10. SQ-09 Gmail 접수·DB 기록 실패 및 외부 저장](#10-sq-09-gmail-접수db-기록-실패-및-외부-저장)
- [11. SQ-10 증빙 제출·독립 판정·요청 종료](#11-sq-10-증빙-제출독립-판정요청-종료)
- [12. SQ-11 SSE·웹 알림·외부 채널](#12-sq-11-sse웹-알림외부-채널)
- [13. SQ-12 백업 확인·재등록·내부 복원](#13-sq-12-백업-확인재등록내부-복원)
- [14. SQ-13 접근 차단·삭제·탈퇴](#14-sq-13-접근-차단삭제탈퇴)
  - [SQ-14 서비스 관리자 조회 및 팀 권한 변경](#sq-14-서비스-관리자-조회-및-팀-권한-변경)
- [SQ-15 등급 변경과 작업 재판정](#sq-15-등급-변경과-작업-재판정)
- [SQ-16 민감 WARN 확인과 전달 재개](#sq-16-민감-warn-확인과-전달-재개)
- [SQ-17 회사 업무 인계](#sq-17-회사-업무-인계)
- [SQ-18 업무 이력 조회](#sq-18-업무-이력-조회)
- [15. 추적 관계와 확인 사항](#15-추적-관계와-확인-사항)

## 1. 시퀀스 다이어그램 구성 요소

| 표기 | 구성 요소 | 의미 |
|---|---|---|
| `actor` | 행위자(Actor) | 사용자 또는 사용자의 업무별 역할. 브라우저를 포함해 사용자 측 조작을 나타낼 수 있다. |
| `participant` | 참여자(Participant) | 처리에 참여하는 프로그램·업무 모듈·저장소·외부 서비스의 논리적 역할. |
| 세로 점선 | 생명선(Lifeline) | 참여자의 시간 흐름. 위에서 아래로 읽는다. |
| 실선 화살표 `->>` | 호출·요청 | 다른 참여자에게 요청하거나 작업을 전달한다. |
| 점선 화살표 `-->>` | 결과·응답 | 요청 처리 결과 또는 이벤트를 돌려준다. |
| `alt` / `else` | 조건 분기 | 조건에 따라 다른 처리 경로를 실행한다. |
| `opt` | 선택 처리 | 조건을 만족할 때만 내부 흐름을 수행한다. |
| `loop` | 반복 처리 | 표시된 조건에 따라 내부 흐름을 반복한다. |
| `Note over` | 설명 | 참여자나 처리 단계에 대한 보충 설명. |
| `TX` | 트랜잭션 | 같은 DB 세션에서 필요한 변경을 하나의 단위로 확정한다. |

`GET`, `POST` 등 HTTP 경로는 API 계약과 일치하며 기본 경로 `/api/v1`은 생략한다. HTTP 경로가 없는 호출은 내부 공개 기능 또는 UI 동작이다. Gateway는 동일 출처의 공통 통신 경로로 그림에서 생략할 수 있다. Next.js는 화면·정적 자산을 제공하고, 업무 API는 FastAPI가 처리한다. Worker는 Celery Worker, Beat는 단일 활성 Celery Beat다.

FastAPI에 붙은 모듈 이름이나 Worker의 역할 구분은 별도 서비스를 뜻하지 않는다.

상태: [상태 전이](state-machine.md) · 데이터: [ERD](erd.md) · 통신: [API](api.md)·[OpenAPI](openapi.yaml) · 코드 책임: [클래스](class-diagram.md). 그림에서 생략된 권한·유효 기한·멱등성 검사도 해당 계약을 따른다.

## 2. SQ-01 로그인 및 통합 메인

```mermaid
sequenceDiagram
    actor U as 사용자
    participant B as 브라우저
    participant A as 회원 FastAPI
    participant G as Google OAuth
    participant R as Redis
    participant D as PostgreSQL
    U->>B: Google 로그인 선택
    B->>A: POST /auth/google/start
    A->>R: state/nonce/PKCE + 브라우저 쿠키 해시 TTL 600초
    A-->>B: 허용 동의 URL 및 결합 쿠키
    B->>G: 로그인과 필요한 권한 동의
    G-->>B: 인증 코드 및 state
    B->>A: GET /auth/google/callback + 결합 쿠키
    A->>R: state 조회·쿠키 해시 검사
    alt 만료·불일치·이미 소비
        A-->>B: 400 OAUTH_STATE_INVALID
    else 유효한 최초 브라우저
        A->>R: GETDEL로 일회 소비
        A->>G: 코드 교환 및 ID 검증
    G-->>A: 인증 결과 및 승인 범위
    A->>D: TX 계정 및 암호화 연동과 세션 저장
    A-->>B: 세션 쿠키와 리다이렉트
    B->>A: GET /me 및 /dashboard
    A->>D: 본인 업무와 배정 검토와 요청 조회
    A-->>B: 통합 메인 네 영역
    end
```

- 인증 성공 시 서버가 연동·세션을 저장하고 토큰 원문을 브라우저에 반환하지 않는다. `/privacy`는 공개 페이지다. 이후 조회·변경에도 해당 업무·자원에 대한 권한과 유효 기한을 검사한다(유스케이스 BR-01, API 공통 계약).
- 통합 메인은 본인 업무와 배정 검토를 독립 조회한다. 로그아웃·탈퇴는 세션과 UI 상태 정리로 연결한다.
- 권한·가입 시점: BR-01, UC-00-01/10, UC-01-05, UC-04-11, AT-11/35/36.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`startGoogleLogin`](api.md#op-startGoogleLogin) | `POST /auth/google/start` |
| [`completeGoogleLogin`](api.md#op-completeGoogleLogin) | `GET /auth/google/callback` |
| [`getMe`](api.md#op-getMe) | `GET /me` |
| [`getDashboard`](api.md#op-getDashboard) | `GET /dashboard` |
| [`logout`](api.md#op-logout) | `POST /auth/logout` |

- 상세 실행: 세션 발급은 API 1절의 일회용 10분 인증 상태·OIDC 검사와 절대 24시간/유휴 2시간을 적용한다. 신규 세션을 발급하고 이전 세션을 회수한다. 수동 조작만 활동으로 갱신하며 토큰은 서버에서 암호화한다.

### 통합 메인 조회와 공용 양식 준비

```mermaid
sequenceDiagram
    participant B as 회원 앱
    participant A as 회원 API
    participant D as PostgreSQL
    participant C as 양식 캐시
    Note over A,C: API 기동 시 기본 카탈로그 설치 직후
    A->>A: 공용 양식 34개 변환 및 Dashboard.templates 검증
    A->>C: 원본별 변환 결과와 검증 성공 기록 저장
    Note over B,C: 로그인 후 통합 메인 조회
    B->>A: GET /dashboard
    A->>D: 공용 양식별 최신 버전과 사용자별 허용 자료 조회
    D-->>A: 최신 버전의 활성 상태와 허용 자료
    loop 최신 버전이 활성인 공용 양식
        A->>C: 원본에 대응하는 변환 결과 조회
        alt 동일한 원본
            C-->>A: 기존 변환 결과
        else 처음 조회하거나 원본 변경
            A->>A: 양식 재변환
            A->>C: 새 변환 결과 저장
        end
    end
    alt 동일한 양식 응답의 검증 성공 기록 있음
        A->>A: 검증 성공 기록 재사용
    else 응답 변경 또는 기록 없음
        A->>A: Dashboard.templates 검증
        opt 검증 성공
            A->>C: 성공 기록 저장
        end
    end
    opt 응답 검증 통과
        A-->>B: 허용된 대시보드 데이터
    end
    B->>B: 현재 계정의 메뉴별 데이터 사전 조회
```

최신 공용 버전이 비활성이면 이전 버전을 대신 노출하지 않는다. 캐시에서 양식을 가져와도 개인·회사 자료의 접근 권한은 별도로 확인한다. 회원 앱은 동일 계정의 조회 결과만 재사용한다. 계정 전환 처리는 SQ-11을 따른다. [be #415](https://github.com/clockout-tf/haejwo-be/pull/415) [be #418](https://github.com/clockout-tf/haejwo-be/pull/418) [fe #265](https://github.com/clockout-tf/haejwo-fe/pull/265)

### 공통 보호 변경 요청 흐름 (SQ-01 보완)

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant A as FastAPI route_factory
    participant D as DB/세션
    participant U as dispatch/use case
    B->>A: 변경 요청 헤더 및 본문 스트림
    A->>A: 경로·쿼리 형식 검사
    A->>D: 세션·선택 계정 사전 확인
    A->>A: Origin·CSRF 확인
    alt 사전 확인 실패
        A-->>B: 401 또는 403
    else 확인 성공
        A->>A: 본문 크기·multipart 제한·schema 검사
        alt 크기 초과
            A-->>B: 413 FILE_SIZE_LIMIT
        else 유효한 본문
            A->>U: dispatch
            U->>D: 외부 I/O 전 인가 및 최종 TX 재검증
            U-->>B: 업무 결과 또는 계약 오류
        end
    end
```

공개 로그인 시작도 JSON 크기 제한을 적용한다. GET 및 OAuth callback은 별도 계약을 따른다. multipart 파일/필드 개수·구문 오류는 400, 필드 스키마 오류는 422. 자세한 수치와 예외는 [API v1.40](api.md) 참조.

## 3. SQ-02 예약 실행 및 활성 슬롯

### 수동 업무 시작

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant A as FastAPI
    participant D as PostgreSQL

    B->>A: 수동 업무 시작 요청
    A->>D: 선순위 대기 확인
    alt 선순위 대기 있음
        A-->>B: 시작 거부 409
    else 시작 가능
        A->>D: 실행 생성 및 슬롯 확보
        A-->>B: 입력 자료 확보 시작
    end
```

다른 실행이 슬롯을 보유해도 새 수동 업무를 시작할 수 있다. 대기 실행이나 실행 가능한 예약 회차가 있으면 서버는 HTTP 409(`ACTIVE_SLOT_BUSY`)를 반환한다. 거부한 요청은 자동으로 대기열에 추가하지 않는다.

### 예약 회차 실행

브라우저가 `POST /schedules`로 일정을 등록한다. 서버는 일정 설정을 저장하고 등록 결과를 반환한다.

```mermaid
sequenceDiagram
    participant T as Beat
    participant Q as Redis
    participant W as Worker
    participant D as PostgreSQL workflow
    T->>Q: 예정 회차 검사 요청
    Q->>W: schedule_tick
    W->>D: TX DST 해석 및 회차 중복 검사와 공통 대기 등록
    alt 슬롯 사용 중
        D-->>W: 대기 유지
    else 공통 대기 순서 첫 업무 및 슬롯 비어 있음
        W->>D: TX 슬롯 확보와 설정 고정과 Job 등록
    end
```

- 회차를 생성할 때 일정 설정을 고정한다. 실행을 시작할 때 회차 설정과 현재 권한을 확인하고 실행 설정을 저장한다.
- 사용 중인 슬롯이 하나라도 있으면 예약 회차는 `queued`를 유지한다. 모든 슬롯이 해제되면 공통 대기 순서에 따라 첫 실행이 슬롯을 확보한다.
- 순서·DST·보고 기간 조건: 상태 전이 2~3절, BR-02/03, UC-01-01~07, AT-05/30.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`startWorkflow`](api.md#op-startWorkflow) | `POST /workflows` |
| [`createSchedule`](api.md#op-createSchedule) | `POST /schedules` |
| [`updateSchedule`](api.md#op-updateSchedule) | `PATCH /schedules/{schedule_id}` |
| [`listOccurrences`](api.md#op-listOccurrences) | `GET /schedules/{schedule_id}/occurrences` |
| [`cancelOccurrence`](api.md#op-cancelOccurrence) | `POST /occurrences/{occurrence_id}/cancel` |
| [`endRun`](api.md#op-endRun) | `POST /runs/{run_id}/end` |
| [`getRun`](api.md#op-getRun) | `GET /runs/{run_id}` |

## 4. SQ-03 Job 전달·실행·복구

```mermaid
sequenceDiagram
    participant A as FastAPI 또는 업무 Worker
    participant D as PostgreSQL
    participant T as Beat
    participant W as Worker 전달 역할
    participant Q as Redis
    participant X as Worker 실행 역할
    A->>D: TX 업무 변경과 Job 등록
    T->>Q: 전달 및 복구 검사 요청
    Q->>W: 검사 실행
    W->>D: 전달 가능한 Job 조회 및 예약
    W->>Q: Job ID 발행
    W->>D: 발행 기록
    Q->>X: Job ID 전달
    X->>D: TX 실행권 획득과 시도 기록
    alt 실행권 획득 성공
        X->>X: 공개 업무 기능 실행 및 실행권 갱신
        X->>D: TX 실행권과 권한/만료 검사 및 결과·공통 오류·후속 Job 저장
    else 중복 또는 만료 및 실행 금지
        X->>D: 기존 상태 확인 및 안전 종료
    end
    X-->>Q: ACK
```

- 전달 역할과 실행 역할은 동일 Worker 실행 프로그램의 논리 구분이다. 발행 기록 실패는 DB 재검사와 중복 전달로 복구하고, 실행권으로 중복 반영을 막는다. 외부 API·파일 처리는 DB 잠금 밖에서 실행하며 결과 저장 시 권한·기한·멱등성·실행권을 확인한다(상태 전이 6절, ERD 9절).
- 결과 확정 전 성공 ACK를 보내지 않는다. API 202나 Celery ACK 자체는 업무 성공이 아니다. Job ID 전달, 실행권 검사·결과·후속 Job 등록의 기준은 PostgreSQL이다. 실행권 만료 후 내부 안전 작업만 새 epoch로 재개한다. 외부 효과 시작 기록이 있으면 SQ-09의 확인 절차를 사용한다.
- Redis 복구 후 DB 미완료 Job을 재검사한다. 상태 전이 6절, ARCH-03, ADR-005, BR-18, AT-06/13/22.

**사용자의 업무 종료 요청**

브라우저가 `endRun`을 요청하면 서버는 실행과 관련 작업을 잠근다. 실행이 `generating` 또는 `checking`이거나 전사·생성·검수 작업이 `pending` 또는 `running`이면 HTTP 409(`INVALID_STATE`)를 반환한다. `approved`, `finalized`, `ended` 상태도 종료할 수 없다.

종료가 가능하면 서버는 해당 실행만 `ended`로 변경하고 슬롯을 해제한다. 취소 가능한 미처리 작업을 취소하고 지연된 결과의 반영을 차단한다. 다른 실행과 결과가 불명확한 외부 작업의 기록은 유지한다.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`getJob`](api.md#op-getJob) | `GET /jobs/{job_id}` |
| [`listRunJobs`](api.md#op-listRunJobs) | `GET /runs/{run_id}/jobs` |
| [`retryJob`](api.md#op-retryJob) | `POST /jobs/{job_id}/retry` |
| [`reconcileUnknown`](api.md#op-reconcileUnknown) | `POST /jobs/{job_id}/reconcile` |

- 상세 실행: 작업별 시간·실행권·갱신 주기와 DB 검사 5초, 전달 예약 15초, 미실행 재전달 30초는 상태 전이 6절을 따른다. 실행 중 취소·만료·권한 회수는 epoch를 무효화한다. 이미 시작된 외부 효과는 취소 성공을 가정하지 않고 결과 대조로 처리한다.

## 5. SQ-04 입력 자료와 PC 접근

```mermaid
sequenceDiagram
    actor U as 작성자
    participant B as 브라우저
    participant A as FastAPI
    participant D as PostgreSQL
    participant W as Worker
    participant S as S3
    participant G as Drive
    U->>B: 입력 방식과 실제 자료 선택
    B->>A: POST /runs/{run_id}/inputs
    A->>D: TX 선택 자료의 출처/외부 ID/파일명/녹음 ID 및 확보 Job 등록
    alt 직접 입력
        B->>A: POST /uploads 대상 run/input 및 신고 크기
        A->>D: TX 논리 용량 예약
        B->>A: PUT /uploads/{upload_id}/content
        A->>S: 검증된 임시 바이트 저장
        B->>A: POST /inputs/{input_id}/upload
        A->>D: TX 해시와 실제 크기 검증 및 참조·계량 확정/예약 해제와 추출 Job 등록
    else Drive 자동 수집
        W->>G: 허용 원문 요청
        W->>S: 허용 바이트 저장
        W->>D: TX 원본 참조 및 수집 결과
    else PC 자동 수집
        W->>D: TX pc_command 등록
        B->>A: 기기 명령 조회 및 실행권 확보
        B->>B: 핸들 및 실제 권한 확인 후 읽기
        B->>A: 업로드 및 POST /pc-commands/{command_id}/result
        A->>D: TX 명령 결과와 자료 참조
    end
    W->>S: 원본 읽기 및 문서 추출
    W->>D: TX 유효 입력 또는 실제 실패와 해결 담당 기록
```

- 직접 입력은 용량 예약 → 임시 업로드 → 논리 참조·사용량 확정 → 추출 Job 등록으로 연결한다. 실패 시 예약을 해제한다.
- 회사 라이브러리 자료는 `selectInput`에 `source_kind=company_library`와 `company_document_version_id`를 전달한다. 서버는 실행과 같은 회사가 소유한 버전인지 확인하고 현재 접근 권한을 검사한다. 검증한 버전을 `input_items.document_version_id`에 연결한다. 기존 파일을 다시 업로드하지 않는다.
- PC 명령 조회·확보: `GET /devices/{device_id}/commands`, `POST /pc-commands/{command_id}/claim`. 해당 계정·기기의 활성 브라우저가 실제 권한을 검사한다.
- 회사 PC 자동 수집의 목록·읽기 작업은 `jobs.input_ref.company_pc_policy_snapshot`에 출처 지정 버전과 기밀 정책 버전을 저장한다. 서버는 명령 인수와 결과 저장 시 출처, 기기, 소유자, 접근 권한과 두 버전을 다시 검사한다. 검증에 실패한 결과는 입력 자료로 공개하지 않는다.
- 실제 실패는 대상·원인·해결 담당을 DB에 저장한다. 전체 입력 준비 판단은 SQ-06, 자료·용량 조건은 BR-04/05 및 상태 전이 4절을 따른다. UC-01-07~12, UC-00-04/07, AT-01~04/06.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`selectInput`](api.md#op-selectInput) | `POST /runs/{run_id}/inputs` |
| [`reserveUpload`](api.md#op-reserveUpload) | `POST /uploads` |
| [`uploadContent`](api.md#op-uploadContent) | `PUT /uploads/{upload_id}/content` |
| [`releaseUpload`](api.md#op-releaseUpload) | `DELETE /uploads/{upload_id}` |
| [`attachInputUpload`](api.md#op-attachInputUpload) | `POST /inputs/{input_id}/upload` |
| [`listPcCommands`](api.md#op-listPcCommands) | `GET /devices/{device_id}/commands` |
| [`claimPcCommand`](api.md#op-claimPcCommand) | `POST /pc-commands/{command_id}/claim` |
| [`submitPcResult`](api.md#op-submitPcResult) | `POST /pc-commands/{command_id}/result` |
| [`heartbeatDevice`](api.md#op-heartbeatDevice) | `POST /devices/heartbeat` |
| [`reportInputFailure`](api.md#op-reportInputFailure) | `POST /inputs/{input_id}/failure` |
| [`resolveInput`](api.md#op-resolveInput) | `POST /inputs/{input_id}/actions` |
| [`listInputs`](api.md#op-listInputs) | `GET /runs/{run_id}/inputs` |

- 상세 실행: 브라우저 미지원·PC 오프라인·실제 권한 회수와 업로드 실패를 구분한다. API 5.2절의 기능별 지원 기준으로 직접 입력/재승인을 안내한다. PC 사용자 대기는 Worker 실행 슬롯을 점유하지 않는다.

## 6. SQ-05 녹음 조각 및 자동 전사

```mermaid
sequenceDiagram
    actor U as 작성자
    participant B as 브라우저
    participant A as FastAPI
    participant D as PostgreSQL
    participant S as S3
    participant W as Worker STT
    U->>B: 마이크 승인 후 녹음 시작
    B->>A: POST /runs/{run_id}/recordings
    loop 5초 단위 저장 및 전송
        B->>B: IndexedDB 조각 보관
        B->>A: PUT /recordings/{recording_id}/chunks/{seq}
        A->>S: 조각 저장
        A->>D: TX 순서와 해시 및 참조 확정
        A-->>B: 서버 수신 순서
        B->>B: 확인된 조각만 정리
    end
    U->>B: 종료 또는 복구
    B->>A: GET /recordings/{recording_id} 및 미전송 조각 재전송
    B->>A: POST /recordings/{recording_id}/finish
    A->>D: TX 저장 구간 확정 및 전사 Job 등록
    W->>S: 저장 조각과 코덱 정보 읽기
    W->>W: 저장 구간 재구성 및 VAD 적용
    W->>W: 이전 전사문을 조건으로 사용하지 않고 전사
    W->>W: 구간 형식 검사 후 무음과 녹음 범위 밖 구간 제외
    W->>W: 원래 번호를 보존하고 마지막 유효 발화 판별
    alt 중간 구간이 허용 오차를 초과
        W->>W: 검증 실패 처리 후 정상 저장 중단
        Note over W,D: 입력을 valid로 확정하지 않음
    else 구간 검증 통과
        opt 마지막 유효 발화 종료 시각이 녹음 길이를 초과
            W->>W: 종료 시각을 녹음 끝으로 보정
        end
        W->>D: TX 원문·자동 보정·발화 구간 저장 및 해당 녹음 입력 valid
    end
```

- 서버는 조각 순서·코덱·컨테이너·해시를 검증한 뒤 수신 확인한다. 브라우저는 확인된 조각만 정리한다.
- CPU 전사는 `vad_filter=True`, `condition_on_previous_text=False`를 사용한다. 중간 구간의 100ms 초과 오류에는 마지막 발화 보정을 적용하지 않는다. [be #402](https://github.com/clockout-tf/haejwo-be/pull/402) [be #403](https://github.com/clockout-tf/haejwo-be/pull/403)
- Worker는 저장 구간과 고정 단어집 버전으로 전사하고 읽기 전용 결과와 해당 입력의 유효 상태를 함께 확정한다. 저장하지 않은 구간의 복구는 보장하지 않는다.
- 압축·녹음 한도: BR-06/20, 상태 전이 4절. UC-02-01~05, UC-05-13, AT-07/34.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`startRecording`](api.md#op-startRecording) | `POST /runs/{run_id}/recordings` |
| [`putAudioChunk`](api.md#op-putAudioChunk) | `PUT /recordings/{recording_id}/chunks/{seq}` |
| [`getRecording`](api.md#op-getRecording) | `GET /recordings/{recording_id}` |
| [`finishRecording`](api.md#op-finishRecording) | `POST /recordings/{recording_id}/finish` |
| [`interruptRecording`](api.md#op-interruptRecording) | `POST /recordings/{recording_id}/interrupt` |
| [`getTranscript`](api.md#op-getTranscript) | `GET /transcripts/{transcript_id}` |

- 상세 실행: 녹음 전에 MediaRecorder와 권한·저장 가능량을 검사한다. WebM/Opus 우선, 실제 지원 형식만 사용하며 80% 경고 후 기존 상한에서 안전하게 중단한다.

## 7. SQ-06 AI 초안과 최초 검수

### 입력 역할 보완

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant A as FastAPI
    participant D as PostgreSQL
    participant W as Worker

    B->>A: 입력 선택 완료
    A->>D: 필수 입력 역할 검증
    opt 입력 보완 필요
        A-->>B: 보완 대상 안내
        B->>A: 입력 역할 변경
        A->>D: 입력 관계 갱신
        B->>A: 입력 선택 완료
        A->>D: 준비 조건 재검사
    end
    opt 준비 완료
        A->>D: 입력 고정 및 생성 작업 등록
        W->>D: 생성 작업 인수
    end
```

필수 역할의 입력이 없거나 후보가 모호하면 `blocked_stage=input_collection`으로 보완을 기다린다. 브라우저는 `replaceInputRoleSelection`으로 기존 후보의 역할을 저장한다. 사용자가 입력 선택을 다시 완료하면 브라우저가 `completeInputSelection`을 요청한다. 필수 역할 검증을 통과하고 유효 입력이 하나 이상 있어야 생성 작업을 등록한다. 선택 역할 누락만으로 생성을 차단하지 않는다.

### 초안 생성과 최초 검수

아래 그림은 같은 입력 선택 완료 요청에서 시작하는 처리 과정이다. 생성 작업은 한 번만 등록한다.

```mermaid
sequenceDiagram
    participant B as 브라우저
    participant A as FastAPI
    participant W as Worker
    participant D as PostgreSQL
    participant T as settings · 양식 조회
    participant L as OpenAI
    B->>A: POST /runs/{run_id}/input-selection/complete
    A->>D: TX 선택 종료 및 탐색/전체 입력/전사 상태 검사
    alt 준비 중
        A->>D: 전체 완료 대기
    else 실제 실패 또는 선택 방식 0건
        A-->>B: 실패 원인 및 범위 변경 안내
        B->>A: POST /inputs/{input_id}/actions 및 필요 시 선택 종료
        A->>D: TX 변경 범위 재검사
    else 입력 준비 조건 충족 및 유효 입력 1개 이상
        A->>D: TX 입력 버전 고정 및 생성 Job 한 번 등록
        W->>D: 실행권 획득 및 허용 근거 조회
        W->>T: 고정한 양식 ID의 정의와 MD 요청
        T-->>W: 스키마와 검증된 MD 또는 조회·무결성 오류
        W->>W: 입력 복귀 및 실제 토큰·모델 가격 상한 검사
        W->>D: TX owner·정책·외부 전송·provider 설정·개인/회사 예산 확인
        alt 정책 차단, provider/예산 설정 누락 또는 잔액 부족
            W->>D: TX 호출 없이 분류된 Job 오류 저장
        else 양식 검증·기존 상한·회사 일/월 잔액 충족
            W->>D: TX 동일 회사 예산 잠금·예약 및 호출 시작 기록
            W->>L: 구조화 초안 생성 요청
            L-->>W: 초안 JSON 및 확인된 사용량
            W->>D: TX 결과·실비 1회 정산·예약 잔액 해제 및 최초 검수 Job 등록
            W->>D: 검수 실행권 획득·정책/provider/일·월 한도 재검사·원자 예약
            opt 검수 호출 가능
                W->>L: 별도 최초 검수 요청
                L-->>W: 수정 후보와 근거 및 사용량
                W->>D: TX 최초 검수 결과·실비 1회 정산·예약 잔액 해제
            end
        else 양식 읽기·무결성 실패 또는 기존 Job별 한도 초과
            W->>D: TX 해결 대기 및 원인 기록
        end
    end
    B->>A: 실행·보고서·검수 결과 조회(각 GET 계약)
    A-->>B: 진행 상태 및 허용 근거
```

- 예약 실행에서도 Worker가 탐색·선정 종료를 기록하고 같은 준비 조건을 검사한다. 입력 역할이 없는 양식은 제외하지 않은 모든 입력과 전사의 준비 상태를 확인한다.
- 실패·검색 0건은 구분한다. 범위 변경·재확보·명시 제외 이후 재검사하고, 조건 충족 때만 입력 버전을 고정해 생성 Job을 한 번 등록한다(BR-04).
- 고정 정보: 대상 목록, 원본·전사·추출 버전, 양식·모델·프롬프트·단어집 버전. 중요한 근거 누락 시 ADR-004 입력 복귀 기준을 적용한다.
- 즉시 시작과 예약 회차 모두 작성자에게 허용된 양식 버전 ID를 실행에 고정한다. Worker도 해당 작성자의 권한으로 버전 정의와 원본을 조회한다. Worker는 MD 무결성 확인 → 구조화 본문 생성·검증·저장 → 출력 단계에서 같은 버전의 DOCX 검증 → 허용 필드·반복 행 매핑 → PDF 준비 순서로 처리한다. 실패한 단계는 같은 버전으로 복구한다. 승인 후 발송은 고정 PDF를 읽는다.
- 생성 결과 저장과 최초 검수 Job 등록은 같은 TX다. 검수 실패는 검수만 복구하며 성공한 초안을 다시 생성하지 않는다. 미확정 후보와 승인 필수값 검증은 BR-08과 API의 ReportBody/ConfirmedReportBody를 따른다.
- UC-03-01~03, UC-04-01/02, BR-04/07/18, AT-06/08.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`completeInputSelection`](api.md#op-completeInputSelection) | `POST /runs/{run_id}/input-selection/complete` |
| [`replaceInputRoleSelection`](openapi.yaml#L4060) | `PATCH /runs/{run_id}/inputs/role-selection` |
| [`resolveInput`](api.md#op-resolveInput) | `POST /inputs/{input_id}/actions` |
| [`getRun`](api.md#op-getRun) | `GET /runs/{run_id}` |
| [`getJob`](api.md#op-getJob) | `GET /jobs/{job_id}` |
| [`getReport`](api.md#op-getReport) | `GET /reports/{report_id}` |
| [`listChecks`](api.md#op-listChecks) | `GET /report-revisions/{revision_id}/checks` |
| [`requestRecheck`](api.md#op-requestRecheck) | `POST /reports/{report_id}/rechecks` |

- 상세 실행: 생성·최초 검수·명시 재검수 각각의 provider 호출 직전에 Worker가 정책, 입력 권한·기밀 등급, provider 설정·가격, 기존 모델/Job/사용자 한도와 owner별 예산을 재확인한다. 개인 owner는 개인 예산, 회사 및 회사 소속 팀 owner는 해당 회사 UTC 일간·월간 공용 예산을 사용한다. 회사 예산은 같은 `owner_company_id` 기준으로 원자 잠금하고 확정 실비·예약·unknown을 반영해 예상 비용을 먼저 예약한다. 확정 사용량은 동일 시도에 한 번 정산하며, 확실한 미호출만 해제한다. 결과 불명확은 최대 예약을 유지하고 대조 전 재호출하지 않는다. `AI_POLICY_BLOCKED`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`, `AI_COST_LIMIT`을 서로 구분한다. 실패·검수 재개는 실패한 단계만 처리하고 성공 본문을 덮어쓰지 않는다(상태 전이 4절).

## 8. SQ-07 편집과 승인 경합

```mermaid
sequenceDiagram
    actor E as 작성자 브라우저
    actor R as 검토자 브라우저
    participant A as FastAPI 공개 기능
    participant D as PostgreSQL
    E->>A: POST /reports/{report_id}/edits
    A->>D: TX 예상 Revision 및 관찰한 검토 상태 검사
    A-->>E: 편집 상태
    E->>A: 임시 저장 및 편집 신호 갱신
    A->>D: TX draft_version과 dirty 및 신호 갱신
    R->>A: POST /review-requests/{review_id}/approve 예상 버전·구성 해시
    A->>D: TX 독립 권한 및 최신 Revision과 dirty 확인
    alt 서버 미확정 변경 선행
        A-->>R: 409 UNCOMMITTED_CHANGES
    else 승인 조건 충족
        A->>D: 같은 TX 승인과 후속 Job 등록 및 슬롯 해제
        A-->>R: 승인 확정
    end
```

승인 선행의 별도 경로는 아래 그림처럼 처리한다.

```mermaid
sequenceDiagram
    actor E as 작성자 브라우저
    actor R as 검토자 브라우저
    participant A as FastAPI
    participant D as PostgreSQL
    R->>A: 승인 요청
    A->>D: TX 최신 버전과 조건 확인 후 승인 확정
    E->>A: 지연된 수정 시작 또는 저장 요청
    A->>D: TX 선행 승인 확인 및 awaiting_choice
    A-->>E: 승인 사실과 선택 안내
    E->>A: POST /edits/{edit_id}/choice
    alt 계속 작성
        A->>D: TX 새 run과 공통 순서의 슬롯 확보 또는 대기
        A-->>E: editing 또는 waiting_slot
    else 작성 중단
        A->>D: TX 해당 편집과 관련 Job 종료
        A-->>E: cancelled
    end
    Note over D: 기존 승인과 발송 Job은 유지
```

- 임시 저장: `PUT /edits/{edit_id}/draft`(5초). 편집 신호: `POST /edits/{edit_id}/heartbeat`(10초 갱신·30초 만료). 신호 만료 후에도 미확정 변경은 승인 차단 조건이다.
- 승인 선행이면 관련 AI 결과 반영을 중단하고 지원되는 경우 외부 호출 취소를 시도한다. 작성자 선택 및 슬롯 확보 후 재개한다. 서버 도달 전 변경까지 감지할 수는 없다.
- 버전 변경 조건: BR-07/08, 상태 전이 5절. UC-04-04/11/13, UC-01-05/06, AT-09/10/30.

### 개인 보고서 완료

```mermaid
sequenceDiagram
    actor U as 작성자
    participant A as FastAPI
    participant D as PostgreSQL

    U->>A: 개인 완료 요청
    A->>D: 최신 버전과 완료 조건 검사
    alt 조건 미충족
        A-->>U: 완료 거부
    else 조건 충족
        A->>D: 개인 완료 기록
        A->>D: 실행 확정 및 슬롯 해제
        A-->>U: 개인 완료
    end
```

개인 업무의 `private_finalize` 경로에서 작성자는 `finalizePersonalReport`를 요청한다. 서버는 최신 정식 버전, 실행 버전, 편집 상태, 슬롯, 미저장 변경, 필수값과 검토·승인 이력을 검사한다. 최초 실행은 최초 검수 성공도 확인한다. 서버는 같은 트랜잭션에서 완료 기록을 저장하고 실행을 `finalized`로 변경한 후 슬롯을 해제한다. 독립 승인과 외부 전달은 발생하지 않는다.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`finalizePersonalReport`](openapi.yaml#L12351) | `POST /reports/{report_id}/finalize` |
| [`startEdit`](api.md#op-startEdit) | `POST /reports/{report_id}/edits` |
| [`getEdit`](api.md#op-getEdit) | `GET /edits/{edit_id}` |
| [`saveDraft`](api.md#op-saveDraft) | `PUT /edits/{edit_id}/draft` |
| [`heartbeatEdit`](api.md#op-heartbeatEdit) | `POST /edits/{edit_id}/heartbeat` |
| [`commitEdit`](api.md#op-commitEdit) | `POST /edits/{edit_id}/commit` |
| [`chooseAfterApproval`](api.md#op-chooseAfterApproval) | `POST /edits/{edit_id}/choice` |
| [`cancelEdit`](api.md#op-cancelEdit) | `POST /edits/{edit_id}/cancel` |
| [`approveReport`](api.md#op-approveReport) | `POST /review-requests/{review_id}/approve` |

## 9. SQ-08 검토 요청·PDF 준비·승인 확정

```mermaid
sequenceDiagram
    actor E as 작성자
    actor R as 독립 검토자
    participant A as FastAPI
    participant W as Worker
    participant S as S3
    participant D as PostgreSQL
    E->>A: 정식 저장 및 PDF 준비 요청
    A->>D: TX 최신 Revision 및 준비 Job 등록
    W->>S: 허용 원본과 첨부 확보 후 대상별 PDF 저장
    W->>D: TX 구성과 출력 참조 및 해시 기록
    E->>A: POST /reports/{report_id}/review-requests (output_ids)
    A->>D: TX 배정과 출력 ID/구성 해시 고정 및 검토 요청 등록
    R->>A: GET /review-requests/{review_id}
    A-->>R: 허용 근거와 대상별 미리보기
    alt 반려
        R->>A: POST /review-requests/{review_id}/reject 예상 버전·사유·항목 ID
        A->>D: TX 해당 버전 실제 항목 확인 및 반려 이력과 수정 요청
    else 승인
        R->>A: POST /review-requests/{review_id}/approve 예상 버전·고정 구성 해시
        A->>D: TX 권한과 최신 버전과 필수 확정값 및 같은 고정 PDF 검사
        A->>D: 같은 TX 승인 및 전달/저장 Job과 슬롯 해제
    end
    A-->>R: 결정 결과
```

- 검토 요청 전에 실제 출력·첨부를 준비한다. `output_ids` 및 서버 계산 구성 해시를 검토 요청에 고정하고, 승인 시 동일 바이트·해시를 재검증한다. 검토 중 임의 교체 금지.
- Worker는 Gmail 수신자별 PDF의 모든 페이지 하단에 수신자 표시를 추가한 후 파일 해시를 계산한다. 서버는 검토 요청에 고정한 출력과 승인 대상의 해시를 대조한다. 다운로드용 사본에 추가한 표시로 승인 파일을 변경하지 않는다.
- 공개 범위는 작성자가 선택하고 서버가 API·PDF·첨부·근거·검색·캐시에서 숨김 정보를 제거한다. 그룹 조건과 역할별 조회 범위는 BR-09에 따른다.
- 반려는 대상 버전의 실제 항목·사유를 기록한다. 승인은 새 Revision 없이 승인·Job·슬롯 해제를 함께 확정한다.
- UC-04-07~15, BR-02/08/09, AT-10~12/23/24/30.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`commitEdit`](api.md#op-commitEdit) | `POST /edits/{edit_id}/commit` |
| [`prepareOutputs`](api.md#op-prepareOutputs) | `POST /report-revisions/{revision_id}/outputs` |
| [`listOutputs`](api.md#op-listOutputs) | `GET /report-revisions/{revision_id}/outputs` |
| [`setReviewer`](api.md#op-setReviewer) | `PUT /reports/{report_id}/reviewer` |
| [`requestReview`](api.md#op-requestReview) | `POST /reports/{report_id}/review-requests` |
| [`getReview`](api.md#op-getReview) | `GET /review-requests/{review_id}` |
| [`approveReport`](api.md#op-approveReport) | `POST /review-requests/{review_id}/approve` |
| [`rejectReport`](api.md#op-rejectReport) | `POST /review-requests/{review_id}/reject` |

- 상세 실행: PDF 출력 준비는 클래스 5절의 A4·한글 글꼴·페이지 분할·작성자 표시 계약을 따른다. 렌더링/검증 실패는 준비 Job 오류로 남기고 검토 요청을 차단한다. 검토한 바이트·승인·발송 바이트가 동일해야 한다.

## 10. SQ-09 Gmail 접수·DB 기록 실패 및 외부 저장

```mermaid
sequenceDiagram
    participant W as Worker delivery
    participant D as PostgreSQL
    participant G as Gmail
    W->>D: TX 실행권 및 해당 승인 ID와 발송 조건 검사
    W->>D: TX 외부 효과 시작 가능 시도 및 가입 자격 기록
    W->>G: 고정 MIME 발송
    alt 접수 응답 및 DB 기록 성공
        G-->>W: 제공자 메시지 ID
        W->>D: TX accepted 및 가입 수신 확인 요청과 증빙 활성화 검사 Job 등록
    else 확정된 일시 실패
        G-->>W: 안전한 실패 결과
        W->>D: TX retry_wait 또는 failed
    else 응답 유실 또는 DB 기록 실패
        W->>D: 가능하면 unknown 기록
        Note over D: 복구 검사도 외부 시작 기록으로 unknown 판정
    end
```

- 발송 전에 해당 승인 ID·실행권·권한·기한·첨부를 확인한다. 새 Revision이 존재해도 유효한 기존 승인본을 취소하지 않는다.
- 외부 효과 시작 기록을 먼저 확정한다. 응답 유실 또는 DB 기록 실패 시 불명확 상태로 두고 제공자 근거를 대조한다. 자동 재발송하지 않는다.
- 실제 접수 시도 직전의 가입 자격을 고정한다. 확정 실패 후 재시도는 재검사한다. 접수 성공 트랜잭션에서 당시 가입자의 수신 확인 요청과 증빙 활성화 검사 Job을 등록한다.
- 가입 수신자가 `confirmReceipt`를 처음 요청하면 서버는 `confirmed_at`을 기록한다. `viewed_at`이 비어 있으면 같은 트랜잭션에서 같은 시각을 기록한다. 기존 열람 시각과 최초 확인 시각은 유지한다.
- 증빙 활성화는 승인 시 고정한 핵심 역할의 접수(또는 지정 필수 수신 대상 예외)를 기준으로 한다. 참조 실패와 독립이며, 접수·실제 도착·열람·확인은 각각 관리한다(BR-10/11, 상태 전이 7~8절).

```mermaid
sequenceDiagram
    participant W as Worker delivery
    participant D as PostgreSQL
    participant G as Drive
    participant B as 활성 PC 브라우저
    participant A as FastAPI
    W->>D: 목적지별 storage_task 및 권한 확인
    alt Drive 저장
        W->>G: 대상 구성별 파일 ID 요청
        W->>D: TX 제공받은 Drive 파일 ID 기록
        W->>G: 확보한 ID로 승인 PDF와 JSON과 manifest 쓰기
        G-->>W: 개별 파일 결과
    else PC 저장
        W->>D: TX 기기별 write 명령 등록
        B->>A: 명령 claim
        A->>D: TX 기기 명령 실행권 확인
        B->>B: 실제 쓰기 권한 확인 및 파일 저장
        B->>A: 파일별 결과 제출
        A->>D: TX 명령 결과 확정
    end
    W->>D: TX 목적지 및 구성 파일별 결과
```

- PC 브라우저는 `GET /devices/{device_id}/commands`, `POST /pc-commands/{command_id}/claim`, `POST /pc-commands/{command_id}/result`로 처리한다. DB 직접 접근은 없다.
- 저장과 Gmail 발송은 독립적이며 PDF·JSON·manifest 각각의 결과를 확정한다. 이미 성공한 파일의 재저장은 방지한다. 실제 복원 가능 여부는 SQ-12에서 검사한다.
- UC-04-16~21, BR-08~10/18, AT-13/14/36.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`getDelivery`](api.md#op-getDelivery) | `GET /approvals/{approval_id}/delivery` |
| [`reconcileUnknown`](api.md#op-reconcileUnknown) | `POST /jobs/{job_id}/reconcile` |
| [`retryJob`](api.md#op-retryJob) | `POST /jobs/{job_id}/retry` |
| [`listPcCommands`](api.md#op-listPcCommands) | `GET /devices/{device_id}/commands` |
| [`claimPcCommand`](api.md#op-claimPcCommand) | `POST /pc-commands/{command_id}/claim` |
| [`submitPcResult`](api.md#op-submitPcResult) | `POST /pc-commands/{command_id}/result` |

- 상세 실행: 불명확 상태 이후 30초·2분·10분에 가능한 조회만 실시한다. Gmail 발송 전용 권한으로 메일함을 조회하지 않는다. Drive 바이너리 저장 전에 확보한 파일 ID를 기록하고 해당 파일의 실제 크기·해시를 대조한다. PC는 활성 기기의 파일 확인이 필요하다. 접수/미접수 근거 없이 상태를 확정하거나 자동 재발송하지 않는다(상태 전이 7절).

### 외부 저장·복구 및 staged 정리

회사 PC에 저장하기 전에 서버는 현재 담당자, 출력 출처와 기기의 활성 상태, 기밀 등급의 외부 저장 허용 여부와 승인 파일 해시를 확인한다. 쓰기 결과가 불명확하면 `unknown`을 유지하고 자동 재시도하지 않는다.

1. Worker: Drive ID 예약 → storage item의 `external_ref` DB 확정 → 같은 ID로 부모/이름/바이트 지정해 생성 → 정상 응답 해시 검증 → 저장 결과 확정.
2. 응답 유실: unknown 유지 → 지정된 대조 시각에 해당 ID 읽기 → 동일 대상/실제 바이트 일치 시 성공. PC는 활성 기기에 읽기 전용 check를 요청해 실제 파일을 대조한다. 확인 불가 상태에서 자동 쓰기 금지.
3. 자료/예약 만료: 논리 참조·물리 삭제 예약 커밋 → 삭제 Worker가 저장소 삭제 → 성공한 예약 제거. 실패 시 예약 보존.

위 시퀀스는 적용 범위의 구현 보완이다. 모든 외부 제공자의 응답 유실과 운영 저장소 삭제까지 완성했다는 선언이 아니다.

## 11. SQ-10 증빙 제출·독립 판정·요청 종료

```mermaid
sequenceDiagram
    actor E as 후속 담당자
    actor J as 독립 증빙 검토자
    participant A as FastAPI evidence
    participant W as Worker
    participant D as PostgreSQL
    W->>D: 핵심 대상 접수 확인 및 중복 없는 증빙 활성화
    alt 규칙 A 명시 제출
        E->>A: POST /evidence-tasks/{task_id}/submissions (링크·설명·값)
        A->>D: TX 실제 제출과 검증 Job 등록
    else 규칙 B 또는 C 시스템 기록
        W->>D: 기존/신규 유효 Gmail 접수 또는 명시 수신 확인 조회
        Note over D: 가짜 제출 행 없음
    end
    W->>D: 승인 조건 및 실제 제출 또는 시스템 이벤트 대조
    W->>W: 정해진 규칙 A/B/C 검사
    alt 객관적 충족
        W->>D: TX 근거 키 중복 검사 및 충족 판정과 요청 완료 연결
    else 독립 판정 필요
        W->>D: TX in_review 및 판정 요청
        J->>A: POST /evidence-tasks/{task_id}/decisions
        A->>D: TX 독립 권한과 판정 근거 기록
    else 불충족 또는 확인 불가
        W->>D: TX unsatisfied 또는 unverified
    end
    W->>D: 완료 조건 확인 후 미실행 알림 예약 종료
```

- 자동 판정은 승인 조건과 실제 제출 또는 유효 시스템 이벤트를 대조한다. 규칙 A/B/C의 세부 조건은 BR-11, API EvidenceCondition을 따른다. 파일 업로드·AI·사용자 스크립트는 없다.
- 활성화 전 발생한 유효 이벤트도 검사하며, 가짜 제출을 만들지 않는다. 동일 이벤트·근거 키는 중복 요청·판정을 생성하지 않는다.
- 독립 검토자는 자기 증빙을 판정할 수 없다. 충족 판정 및 도메인 요청 완료 후 미실행 알림을 종료한다. 일반 확인은 SQ-11로 구분한다.
- 서버는 증빙 작업을 잠근 후 최신 제출본만 판정한다. 이전 제출본이나 이미 판정한 제출본에 대한 요청은 `INVALID_STATE`로 거부한다.
- UC-05-01~08, BR-11/12, AT-18/19/25.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`getEvidence`](api.md#op-getEvidence) | `GET /evidence-tasks/{task_id}` |
| [`submitEvidence`](api.md#op-submitEvidence) | `POST /evidence-tasks/{task_id}/submissions` |
| [`judgeEvidence`](api.md#op-judgeEvidence) | `POST /evidence-tasks/{task_id}/decisions` |
| [`listEvidenceSubmissions`](api.md#op-listEvidenceSubmissions) | `GET /evidence-tasks/{task_id}/submissions` |
| [`confirmReceipt`](api.md#op-confirmReceipt) | `POST /received-reports/{recipient_id}/confirm` |
| [`getRequest`](api.md#op-getRequest) | `GET /requests/{request_id}` |

## 12. SQ-11 SSE·웹 알림·외부 채널

```mermaid
sequenceDiagram
    participant B as 회원 앱 세션 공통 영역
    participant A as FastAPI
    participant D as PostgreSQL
    participant W as Worker reminder
    participant M as Slack 또는 Discord
    B->>A: GET /sync 및 GET /events
    Note over B,A: 로그인 세션에서 EventSource 연결 관리
    A->>D: 사용자 기준 상태 번호 조회
    A-->>B: 최신 상태 및 갱신 이벤트
    opt 같은 계정으로 메뉴 이동
        B->>B: 기존 연결 유지 및 화면별 조회 결과 갱신
    end
    W->>D: 발행 직전 미완료/수신자 간격/임박/부재/제외 검사
    alt 미완료 및 발행 허용
        W->>M: 승인 목적지에 최소 정보와 인증 링크 및 마스코트 이미지 전송
        W->>D: TX 전송 결과 및 상태 번호 갱신
    else 완료 또는 제외
        W->>D: TX 미실행 예약 취소 또는 발행 제외
    end
    A->>D: 확정된 상태 번호 확인
    A-->>B: SSE state_changed
    B->>A: REST 최신 요청 조회
    B->>B: 활성 탭 마스코트 경고 표시 및 대표 탭 소리 제어
    B->>A: POST /requests/{request_id}/acknowledge
    A->>D: TX 본인 명시 확인 기록만 저장
    A-->>B: 확인 결과 및 미완료 요청 유지
```

### SSE 오류 복구와 세션 종료

```mermaid
sequenceDiagram
    participant B as 회원 앱
    participant E as EventSource
    participant A as 회원 API
    alt 연결 오류
        E-->>B: 오류 알림
        B->>E: 연결 종료
        B->>A: GET /sync
        alt 401 세션 만료
            A-->>B: 401 인증 만료
            B->>B: 로그아웃 및 계정 캐시 정리
        else 인증 유효 및 동기화 성공
            A-->>B: 최신 상태와 서버 시각
            B->>B: 화면 갱신 후 재시도 대기
            opt 동일 세션 유지
                B->>A: GET /events 재연결
            end
        end
    else 로그아웃 또는 계정 변경
        B->>E: 이전 계정 연결 종료
        B->>B: 재연결 중지 및 이전 계정 캐시 정리
    end
```

메뉴 이동만으로 연결을 다시 열지 않는다. 세션이 바뀌면 이전 계정의 사전 조회 결과도 새 계정에서 재사용하지 않는다. [fe #265](https://github.com/clockout-tf/haejwo-fe/pull/265)

- SSE는 DB에서 확정된 상태의 변경 신호다. 화면의 진행 상태는 DB 기준이며 재연결·복귀 때 REST로 최신 상태·서버 시각을 조회하고 대표 탭에서 알림음을 관리한다(클래스 9절).
- 발행 직전에 제외·부재·임박·수신자 간격·완료 조건을 검사한다. 자세한 정책은 BR-12~14 및 상태 전이 8절을 따른다. 이미지 실패 시에도 본문과 인증 링크는 유지한다.
- 일반 명시 확인은 확인 기록만 저장하고 완료 전 알림을 유지한다. 이메일 수신 확인은 해당 전달 건의 별도 API다. Slack·Discord에서는 인증 링크로 서비스에 진입한다.
- 요청·사용자당 한 건으로 집계하고 전송 성공과 확인 기회를 구분한다. UC-05-05~12, BR-12~14, AT-19/25/26/28/29/32.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`getSync`](api.md#op-getSync) | `GET /sync` |
| [`streamEvents`](api.md#op-streamEvents) | `GET /events` |
| [`listRequests`](api.md#op-listRequests) | `GET /requests` |
| [`getRequest`](api.md#op-getRequest) | `GET /requests/{request_id}` |
| [`acknowledgeRequest`](api.md#op-acknowledgeRequest) | `POST /requests/{request_id}/acknowledge` |
| [`getWorkflowNotificationPreference`](api.md#op-getWorkflowNotificationPreference) | `GET /workflows/{workflow_id}/notification-preferences` |
| [`updateWorkflowNotificationPreference`](api.md#op-updateWorkflowNotificationPreference) | `PATCH /workflows/{workflow_id}/notification-preferences` |
| [`confirmReceipt`](api.md#op-confirmReceipt) | `POST /received-reports/{recipient_id}/confirm` |

- 상세 실행: FastAPI는 DB 상태 번호 2초 확인·15초 heartbeat, 유효 세션 검사 후 전송한다. 브라우저는 IndexedDB 대표권 6초/갱신 2초/획득 검사 1초를 적용한다. 탭 숨김·종료·로그아웃·대표권 상실 시 즉시 소리를 정지하고 활성 탭의 재획득을 허용한다. Slack·Discord 결과 대조는 상태 전이 7절을 따른다.

## 13. SQ-12 백업 확인·재등록·내부 복원

```mermaid
sequenceDiagram
    actor U as 작성자
    participant A as FastAPI lifecycle
    participant W as Worker
    participant D as PostgreSQL
    participant S as 서비스 관리 비공개 S3
    opt 복구용 백업 준비
        U->>A: POST /report-revisions/{revision_id}/backups
        A->>D: TX 현재 권한·정책 확인, 버전 스냅샷 및 Job 등록
        A-->>U: 202 JobRef
        W->>D: 시작 시 권한·기밀 정책 재확인
        W->>S: 비공개·암호화 임시 PDF·JSON·manifest 저장
        W->>D: 짧은 TX 공통 정책·권한 잠금, 최신 원본/상속/파생 버전 비교
        alt 정책·권한·버전 일치
            D->>D: backup_packages와 file_refs 최종 확정
        else 정책 변경·권한 회수·버전 불일치
            D->>D: 확정 거부, 패키지/ref 없음, 임시 키 삭제 예약
            W->>S: TX 밖에서 임시 객체 삭제
            opt S3 삭제 실패
                S-->>W: 삭제 실패
                W->>D: 삭제 예약 유지, 재처리 대기
            end
        end
    end
    U->>A: 백업 확인 또는 다운로드 요청
    A->>D: TX 권한 확인 및 작업 등록
    W->>S: PDF와 JSON과 manifest 존재 및 해시 확인
    W->>D: TX PDF 보존 및 복구 가능 결과 분리
    opt PDF만 보존 선택
        U->>A: POST /report-revisions/{revision_id}/backup-preservation
        A->>D: TX 검증 PDF 확인 및 해당 버전 선택/복구 경고 종료
        A-->>U: 예정 삭제 및 복원 제한 안내
    end
    U->>A: 외부 백업 재등록 요청
    A->>S: 내부 업로드 임시 구성 읽기
    A->>A: 서명과 해시 및 권한 검증
    alt 번호 충돌
        A-->>U: 충돌 및 명시 선택 안내
    else 검증 완료
        A->>D: TX 버전 UUID 및 관계 재등록
    end
    U->>A: 명시 내부 복원 요청
    A->>D: TX 슬롯 및 권한 확인 후 새 정식 버전 생성
    A-->>U: 새 버전 별도 검토와 승인
```

- 백업 확인에서 PDF 보존과 복구 가능 결과를 별도로 저장한다. PDF 단독 선택은 해당 버전의 복구 경고만 종료하고 예정 삭제·복원 제한을 안내한다.
- 재등록은 서명·해시·권한 및 번호 충돌을 검증한다. 기존 승인·권한을 승계하지 않는다. 내부 복원은 슬롯·권한 확인 후 새 정식 Revision으로 저장한다.
- 내부 S3 임시 객체는 사용자 외부 저장이 아니며 사용자 접근 URL을 제공하지 않는다. 외부 저장소·다운로드·이메일·전달은 기존 등급 정책을 적용한다. S3·KMS 호출 동안 DB 잠금을 유지하지 않고, 최신 정책 재검증 및 참조 확정은 공통 정책 잠금의 짧은 TX에서 끝낸다. 거부 시 외부 호출 0건, 최종 패키지·사용자 접근 가능한 참조 0건이며 임시 삭제는 실패 후 재처리한다.
- 보존 기한·경고·복원 정책: BR-15/17/36, 상태 전이 9절. UC-04-05/06, UC-06-01~04/09, AT-09/15/16/33/62.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`checkBackup`](api.md#op-checkBackup) | `POST /backup-checks` |
| [`prepareBackup`](api.md#op-prepareBackup) | `POST /report-revisions/{revision_id}/backups` |
| [`listBackups`](api.md#op-listBackups) | `GET /report-revisions/{revision_id}/backups` |
| [`getBackup`](api.md#op-getBackup) | `GET /backups/{backup_id}` |
| [`downloadFile`](api.md#op-downloadFile) | `GET /files/{file_ref_id}` |
| [`choosePdfOnlyPreservation`](api.md#op-choosePdfOnlyPreservation) | `POST /report-revisions/{revision_id}/backup-preservation` |
| [`importBackup`](api.md#op-importBackup) | `POST /backups/imports` |
| [`restoreDocument`](api.md#op-restoreDocument) | `POST /documents/{document_id}/restore` |
| [`restoreReport`](api.md#op-restoreReport) | `POST /reports/{report_id}/restore` |
| [`acknowledgeDeletion`](api.md#op-acknowledgeDeletion) | `POST /requests/{request_id}/acknowledge-deletion` |
| [`listBackupChecks`](api.md#op-listBackupChecks) | `GET /report-revisions/{revision_id}/backup-checks` |

## 14. SQ-13 접근 차단·삭제·탈퇴

```mermaid
sequenceDiagram
    actor U as 탈퇴 사용자
    participant FE as 마이페이지
    participant API as FastAPI
    participant LIFE as lifecycle
    participant AUTH as auth
    participant D as PostgreSQL
    participant W as Worker
    participant S as S3 및 검색/캐시
    U->>FE: 회원 탈퇴 선택
    FE->>API: POST /deletions/preview
    API->>LIFE: previewDeletion
    LIFE->>D: 개인 영향·마지막 관리자 팀·digest·revision 조회
    LIFE-->>API: 삭제 영향 범위
    API-->>FE: 영향 범위와 선택 가능한 팀
    opt 마지막 관리자 팀이 있음
        loop 팀별 백업·삭제 시점 선택
            FE->>U: 백업 확인 또는 건너뛰기, 즉시 삭제 또는 90일 보존
            opt 백업 다운로드 선택
                FE->>API: POST /deletions/{deletion_id}/teams/{org_id}/backup
                API->>LIFE: exportTeamBackup
                LIFE->>D: 계정·digest·팀 revision·마지막 관리자 재검사
                LIFE-->>FE: 허용된 팀 데이터 ZIP, no-store
            end
        end
    end
    FE->>API: POST /deletions/{deletion_id}/confirm + team_dispositions
    API->>LIFE: confirmDeletion
    LIFE->>D: TX 최신 영향·digest·팀 revision·마지막 관리자 여부 재검사
    alt 영향 또는 revision 변경
        LIFE-->>API: 409 DELETE_IMPACT_CHANGED
        API-->>FE: 새 미리보기 요구, 삭제 미실행
    else 확인 가능
        LIFE->>AUTH: TX 계정 접근·세션·팀 소속 회수
        AUTH->>D: 개인 접근 차단 및 팀 접근 해제
        LIFE->>D: 같은 TX 개인 deletion_tasks 및 팀별 team_purge_tasks 등록
        Note over LIFE,D: delete_now는 purge_due_at을 현재로 설정. retain_90d는 최대 90일로 설정하며 기존 만료일은 연장하지 않는다.
        LIFE-->>API: 탈퇴와 팀 삭제 접수
        API-->>FE: 202 삭제 접수
        W->>D: 계정 상태와 무관하게 개인 삭제 작업 실행
        W->>D: purge_due_at이 지난 팀 삭제 작업 조회
        W->>S: 팀 데이터와 파생 데이터 정리
        W->>D: TX 팀 메타데이터·소속·단어집·귀속 정리 및 작업 결과 기록
    end
```

- 삭제 영향 범위를 조회하고 최종 확인 시 digest, 팀 revision, 마지막 관리자 여부를 다시 검사한다. 하나라도 바뀌면 409로 새 미리보기를 요구한다.
- 팀별 백업은 탈퇴 확정 전에만 다운로드한다. 백업 실패는 탈퇴를 막지 않으며 사용자는 백업을 건너뛸 수 있다. 서버는 장기 백업 사본을 남기지 않는다.
- 최종 확인은 개인 삭제와 팀 삭제 작업을 같은 트랜잭션에 등록한다. 개인 작업은 계정 상태와 무관하게 실행하고, 팀 작업은 `purge_due_at`을 기준으로 별도 실행한다.
- `delete_now`는 접근을 즉시 막고 팀 삭제 작업의 기한을 현재로 둔다. `retain_90d`도 기존 데이터 만료 기한을 연장하지 않는다.
- Worker는 개별 기한과 유효 하위·파일 참조를 검사하여 만료 콘텐츠·식별정보를 제거하고 최소 관계만 유지한다. 유효 참조 없는 저장 바이트를 정리하며 실패 저장소만 재처리한다.
- 늦은 Job 결과, 검색·캐시·백업의 재노출을 차단한다. 승인 보고서와 원본·첨부를 각각 인가하고 외부 사본을 임의 회수하지 않는다.
- 세부 독립 만료/삭제 조건: BR-15/16, 상태 전이 9절, ERD 10절. UC-06-05~09, BR-01/15/16, AT-11/17/20/31/33.

**회사 삭제**

서비스 운영자가 `previewOpsCompanyRetirement`로 삭제 영향을 확인한다. 같은 운영자가 10분 안에 `retireOpsCompany`로 삭제 방식을 확정한다. 서버는 실행자, 유효 시간, 회사 버전과 영향 요약값을 검사한다. 불일치하거나 만료되면 HTTP 409를 반환한다. 운영자는 미리보기부터 다시 시작한다. 검사를 통과하면 서버는 회사와 하위 팀의 접근을 차단하고 삭제 작업을 등록한다.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`previewDeletion`](api.md#op-previewDeletion) | `POST /deletions/preview` |
| [`previewOpsCompanyRetirement`](openapi.yaml#L12920) | `POST /ops/companies/{company_id}/retire-preview` |
| [`retireOpsCompany`](openapi.yaml#L13000) | `POST /ops/companies/{company_id}/retire` |
| [`getCompanyPurge`](openapi.yaml#L13082) | `GET /ops/companies/{company_id}/purge/{purge_id}` |
| [`exportTeamBackup`](api.md#op-exportTeamBackup) | `POST /deletions/{deletion_id}/teams/{org_id}/backup` |
| [`confirmDeletion`](api.md#op-confirmDeletion) | `POST /deletions/{deletion_id}/confirm` |
| [`getDeletion`](api.md#op-getDeletion) | `GET /deletions/{deletion_id}` |

- 상세 실행: 접근 차단과 실행권 epoch 무효화를 먼저 확정한다. 각 소유 모듈이 ERD 개별 FK 표에 따라 선택 참조 해제·유효 자식 보호·콘텐츠 제거·최소 관계 행 정리·파일 참조 0 확인을 실행한다. 복구본 외부 접근 차단 및 삭제·만료·권한 대조를 통과한 후에만 서비스에 노출한다.

### SQ-14 서비스 관리자 조회 및 팀 권한 변경

```mermaid
sequenceDiagram
    actor OP as 서비스 관리자
    participant FE as 사내 운영 화면
    participant GW as 운영 Gateway
    participant API as 운영 FastAPI
    participant AUTH as auth
    participant OPS as service_ops
    participant LIFE as lifecycle
    participant USAGE as workflow·공통 저장 기능
    participant DB as PostgreSQL

    OP->>FE: 팀·소속 조회, 가입자 확인 또는 팀 관리
    FE->>GW: /api/v1/ops/* 요청
    GW->>API: 요청 전달
    API->>AUTH: 별도 운영 세션·계정 확인
    alt 세션 또는 계정이 유효하지 않음
        AUTH-->>API: 인증 실패
        API-->>GW: 401, no-store
        GW-->>FE: 인증 오류
    else 인증된 사용자
        AUTH-->>API: 인증 사용자
        API->>OPS: 운영 요청
        OPS->>AUTH: 독립 운영 grant 재검사
        alt grant 미인가 또는 회수
            OPS->>DB: denied 감사 저장
            DB-->>OPS: 저장 완료
            OPS-->>API: 403
            API-->>GW: 403, no-store
            GW-->>FE: 권한 오류
        else 운영 권한 확인
            alt 팀·소속 목록 또는 정확 이메일 조회
                OPS->>AUTH: 팀·현재 소속 상태 조회
                AUTH->>DB: 활성 팀·기존 소속 조회
                DB-->>AUTH: 팀·소속 데이터
                AUTH-->>OPS: 허용 DTO
                Note over AUTH,DB: absent 사용자는 구성원 목록에 포함하지 않는다.
                Note over OPS,DB: 이메일 본문은 로그·감사에 저장하지 않는다.
            else 개인 AI 또는 서비스·개인 저장량과 팀 필터 조회
                OPS->>USAGE: 사용자·기간별 AI 또는 서비스·개인 저장량과 팀 필터 요청
                USAGE->>DB: 같은 스냅샷에서 귀속 데이터 조회
                DB-->>USAGE: 사용량·예약 데이터
                USAGE-->>OPS: 집계 DTO
            else 팀 등록·소속 변경·제거
                OPS->>AUTH: 가입·revision·소속·관리자 제약 검사 및 변경
                AUTH->>DB: 팀·소속 변경 TX
                DB-->>AUTH: 검증·변경 결과
                AUTH-->>OPS: 적용 결과
                opt 팀 제거
                    OPS->>LIFE: 같은 TX에 삭제 작업 등록
                    LIFE->>DB: purge_due_at·team_purge_tasks 저장
                    DB-->>LIFE: 작업 등록 완료
                    LIFE-->>OPS: 등록 결과
                end
            end
            OPS->>DB: 감사·멱등 결과 저장
            Note over OPS,DB: 변경·삭제 작업·감사·멱등 결과는 같은 TX에서 확정한다.
            DB-->>OPS: 확정 또는 rollback
            OPS-->>API: 허용 DTO 또는 오류
            API-->>GW: 결과, no-store
            GW-->>FE: 결과
        end
    end
```

권한 자체의 부여/회수는 배포 운영 절차에서 실행한다. 운영 조회에는 외부 효과가 없고 팀 제거는 개인 데이터 삭제가 아니다. 소속 목록은 기존 관계와 상태만 반환하며 `absent` 행은 만들지 않는다. 가입자 조회는 정확한 이메일만 받고, 요청 본문과 이메일을 로그·감사에 남기지 않는다. 팀 제거는 팀 접근을 해제하고 기본 90일 이내 삭제 작업을 등록한다. AI 사용량은 Job 소유자에게 귀속하며 팀별 합계는 제공하지 않는다. 저장량은 개인 소유를 기준으로 하고 팀 필터는 조회 시점 소속에 따른다.

**마지막 관리자 복구**

마지막 관리자가 탈퇴하면 회사는 `admin_vacant` 상태로 전환한다. 서비스 운영자는 `recoverCompanyAdmin`으로 활성 계정을 보유한 기존 활성 멤버를 지정한다. 서버는 회사 상태와 버전을 검사한 후 관리자를 복구하고 회사를 `active`로 전환한다. 중단된 업무는 자동으로 재개하지 않는다.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`listOpsTeams`](api.md#op-listOpsTeams) | `GET /ops/teams` |
| [`recoverCompanyAdmin`](openapi.yaml#L12838) | `POST /ops/companies/{company_id}/recover-admin` |
| [`listOpsTeamMembers`](api.md#op-listOpsTeamMembers) | `GET /ops/teams/{org_id}/members` |
| [`lookupOpsUser`](api.md#op-lookupOpsUser) | `POST /ops/users/lookup` |
| [`createOpsTeam`](api.md#op-createOpsTeam) | `POST /ops/teams` |
| [`retireOpsTeam`](api.md#op-retireOpsTeam) | `POST /ops/teams/{org_id}/retire` |
| [`setOpsMembership`](api.md#op-setOpsMembership) | `PUT /ops/teams/{org_id}/members/{user_id}` |
| [`getOpsUsage`](api.md#op-getOpsUsage) | `GET /ops/usage` |
| [`getOpsUserAiUsage`](api.md#op-getOpsUserAiUsage) | `GET /ops/users/{user_id}/ai-usage` |

### 연동 해제·백업 서명·대조 호출

연동 해제: API → DB(로컬 차단·암호화 폐기 대기) → commit → Worker(폐기 실행권 획득) → 제공자 revoke → DB(종결 상태·보호 토큰 제거). 서명 백업: Worker → DB(고정 facts 조회) → TX 종료 → KMS Sign → DB(실행권 및 facts 재검증·패키지 확정). Drive 불명확 쓰기: Worker → 제공자 동일 ID 읽기 → DB(파일별 성공 확정) → 미시작 작업만 재개.

### 백업 재등록·대조·색인 경합

1. API 재등록 인증 및 예약 스냅샷 조회 → TX 종료 → 저장소 읽기·KMS Verify → DB 현재 세션/예약 재검사 및 원자적 소비·등록 → 참조 결과 저장. 동일 키 재호출은 DB 참조 결과의 재인가만 실행한다.
2. PC check 실행권 만료 → 실패 종결·토큰 해제 → Job unknown 유지 → 다음 제한된 읽기 대조 예약. 제공자 수동 대조 요청 → 기존 접수 근거 재확인 → Worker 예약 → 재검증/확정.
3. 색인 Worker 쓰기 → DB 재검사 → 삭제 또는 만료 확인 시 무효 색인 제거. 논리 접근 차단은 DB를 기준으로 유지한다.

### 고객 문의 접수와 운영자 답변

```mermaid
sequenceDiagram
    actor U as 로그인 사용자
    actor OP as 서비스 운영자
    participant APP as 회원 화면·API
    participant OPS as 사내 운영 화면·API
    participant DB as PostgreSQL
    participant W as Worker
    participant MAIL as 운영용 Gmail

    U->>APP: 문의 유형·내용 제출
    APP->>DB: 사용자 소유 문의 저장
    OP->>OPS: 문의 확인·답변 작성
    OPS->>DB: 운영 권한 확인 후 답변·발송 Job 확정
    W->>DB: Job 실행권 확보
    W->>MAIL: 답변 발송
    MAIL-->>W: 결과 또는 불명확 응답
    W->>DB: 결과 기록
    U->>APP: 본인 문의·답변·발송 상태 조회
```

비로그인 방문자에게는 문의 이메일만 안내한다. 회원 세션은 운영 API에 사용할 수 없다. 전송 결과가 불명확하면 확인 없이 다시 발송하지 않는다.

#### 관리자별 구성원 조회

```mermaid
sequenceDiagram
    participant B as 회원 앱 관리 화면
    participant A as 회원 API
    participant D as PostgreSQL
    alt 팀 관리
        B->>A: GET /admin/organizations/{org_id}/members
        A->>D: 팀 관리 권한 및 대상 소속 확인
        A-->>B: 허용된 팀 구성원 또는 접근 오류
    else 회사 관리
        loop 첫 페이지 또는 다음 페이지 요청
            B->>A: GET /admin/companies/{company_id}/members?limit=1000
            A->>D: 활성 회사 관리자 권한과 회사 범위 확인
            alt 권한 없음 또는 대상 없음
                A-->>B: 403 또는 404
                B->>B: 후속 조회 중단
            else 커서 또는 페이지 크기 오류
                A-->>B: 422 VALIDATION_ERROR
                B->>B: 잘못된 요청 반복 중단
            else 조회 성공
                A-->>B: items 및 next_cursor
                alt 다음 커서가 null
                    B->>B: 마지막 페이지로 처리
                else 이미 요청한 커서
                    B->>B: 중복 커서 감지 및 추가 요청 차단
                else 새 커서
                    B->>B: 다음 요청의 cursor로 지정
                end
            end
        end
    end
```

[회사 구성원 조회](api.md#op-listCompanyMembers)의 기본값은 20명이고 회원 앱은 페이지당 최대 1,000명을 요청한다. 두 번째 페이지부터 `cursor`를 함께 보낸다. 이 한도는 [팀 구성원 조회](api.md#op-adminListTeamMembers)에 적용하지 않는다. [be #412](https://github.com/clockout-tf/haejwo-be/pull/412) [fe #263](https://github.com/clockout-tf/haejwo-fe/pull/263)

### 개인 양식과 팀 관리 조회

- 개인 양식 등록은 소유자의 MD·DOCX와 매핑을 검증하고 용량을 예약한 뒤 버전과 파일 참조를 확정한다. 실패 복구는 부분 저장된 원본을 확인하며 기존 승인본을 바꾸지 않는다.
- 팀 관리자는 현재 활성 팀의 구성원과 알림 제외 여부를 조회하고, 선택한 구성원의 부재 목록에서 대상을 고른 뒤 기존 정정 요청을 보낸다. 각 요청에서 팀 관리 권한과 대상 소속을 검사한다.
- `lookupReviewer`는 고유 닉네임을 정확히 조회한다. `searchReviewers`는 같은 회사의 활성 사용자를 부분 일치로 찾고, 미소속자는 정확히 일치하는 후보만 찾는다. 같은 팀을 우선하고 그 안에서 정확한 일치를 우선해 최대 10명을 반환한다. 이메일은 노출하지 않는다. 배정에는 UUID를 사용하며 검색만으로 원문 접근 권한을 부여하지 않는다([ADR-033](adr/ADR-033.md)).

### SQ-15 등급 변경과 작업 재판정

```mermaid
sequenceDiagram
    actor Owner as 요청자
    actor Approver as 등급 관리자
    participant API as API Router
    participant UC as Use Case
    participant Classify as Classification
    participant DB as PostgreSQL
    participant Queue as Job Queue
    participant Worker as Worker
    participant External as 외부 처리자

    Owner->>API: 목표 등급·정책 버전으로 변경 미리보기
    API->>UC: 인증·CSRF 검사
    UC->>Classify: 기존 권한·owner·업무 맥락·현재 정책 확인
    Classify->>DB: 불변 work_context·공유 grant·연결 입력·정책 버전 조회
    DB-->>Classify: 현재 owner/context·grant·입력 lineage·종속 자원
    Classify-->>API: change_mode(owner_confirmation/independent_review/unavailable)
    API-->>Owner: 변경 모드·영향 범위·정책 버전 표시
    Owner->>API: 목표 등급·정책 버전·사유 제출; owner 모드면 owner_confirmation=true
    API->>UC: 인증·CSRF·멱등성 검증 후 요청
    UC->>Classify: 미리보기 이후 owner/context/grant·정책 버전 재확인
    alt 개인 전용 판정 + owner_confirmation=true
        UC->>DB: 자기 분류 등급 적용·owner_confirmed 요청·owner 감사 이벤트 저장
        UC->>DB: 파생물 재평가 등록, 상속·단일 열람·grant 제한 유지
        DB-->>UC: owner_confirmed와 정책 변경을 같은 TX로 확정
    else independent_review
      alt 상향
        UC->>DB: 높은 등급 즉시 적용·요청 pending·감사 이벤트 저장
        UC->>DB: 진행 중 외부 작업 보류·재평가 Job 등록
        DB-->>UC: 정책 변경 트랜잭션 확정
      else 하향
        UC->>DB: 기존 등급 유지·하향 요청 pending·감사 이벤트 저장
        DB-->>UC: 요청 저장, 기존 제한 유지
      end
    else unavailable 또는 확인 플래그 불일치
        UC-->>API: CLASSIFICATION_DENIED, 정책 변경 없음
        API-->>Owner: 변경 불가와 사유 표시
    end
    UC-->>API: 정책 버전·유효 등급·승인 상태 반환
    API-->>Owner: 처리 상태 표시

    opt pending 독립 승인 요청
        Note over Owner,Approver: 공유된 개인 자료는 이미 자원에 고정된 독립 검토 배정만 재사용한다. 현재 열람 권한을 재검사하고 grant만으로 승인자를 추측하지 않는다. 추가 approver_user_id는 없다.
        Approver->>API: 요청 승인 또는 반려
        API->>UC: 독립 승인 권한·요청자 불일치·기대 버전 검사
        UC->>Classify: 최신 정책·현재 grant·요청 상태 재확인
        alt 승인
            UC->>DB: 승인 상태·정책·감사 이벤트 원자적 확정
        else 반려
            UC->>DB: 상향 정책 복원·나머지 입력 제한 재계산·감사 기록
        else 승인자 없음·권한 회수·24시간 초과
            UC->>DB: 결정 거부·기존 등급 유지; 기한 초과면 expired 기록·재알림
        end
    end

    Worker->>Classify: 외부 호출·렌더·송신 전 행위 정책 확인
    Classify->>DB: 현재 owner·grant·등급·policy_version 조회
    DB-->>Classify: 현재 정책
    alt L2 증빙·수신자 조건 충족 또는 L1 허용
        Classify-->>Worker: 기존 권한과 정책 모두 허용
        Worker->>External: VUL-01 통과 입력으로 처리
        External-->>Worker: 처리 결과
        Worker->>Classify: 결과 공개 직전 정책 재확인
        alt 정책 버전 불변 및 권한 유지
            Classify-->>Worker: 결과 공개 허용
            Worker->>DB: 결과와 정책 버전 기록
        else 정책 변경·접근 회수
            Classify-->>Worker: 결과 공개 차단·처리 이력만 기록
        end
    else L3 외부 처리 또는 정책 미확인
        Classify-->>Worker: CLASSIFICATION_DENIED, 외부 효과 금지
    end
```

기존 resource 권한이 없는 요청은 기존 비노출 응답을 유지한다. 새 자료는 생성 당시 run의 불변 context, 기존 자료는 보존 context 또는 연결 input/run/generation snapshot/report source 이력을 모두 확인한다. 팀 가입만으로 개인 맥락을 바꾸지 않으며 맥락을 증명하지 못하면 개인 전용 경로를 허용하지 않는다. 상향 반려는 상속된 최고 등급을 다시 계산하며, 정책 복원만으로 대기 송신을 재개하지 않는다. 등급 변경과 보고서 `finalized`/`approved`·승인 snapshot·외부 전달 상태는 독립적이다. 감사 이벤트 저장 실패, stale policy_version, 중복 멱등 키는 전체 상태 변경을 거부한다.

### SQ-16 민감 WARN 확인과 전달 재개

```mermaid
sequenceDiagram
    actor Reviewer as 현재 배정 검토자
    participant API as FastAPI review
    participant Scanner as Sensitive Check
    participant DB as PostgreSQL
    participant Dispatcher as Dispatcher/Worker
    participant Mail as Gmail
    participant Drive as Drive

    Reviewer->>API: GET /review-requests/{review_id}
    API->>Scanner: 현재 Revision의 안전 경고 집합·규칙 버전 계산
    Scanner-->>API: 허용 종류·건수·rule_version·Digest
    API->>DB: 현재 배정·권한·일치하는 기존 확인 조회
    DB-->>API: 유효 확인 및 호출자 권한
    API-->>Reviewer: safe summary·status·can_acknowledge

    opt 현재 배정 검토자가 확인 가능
        Reviewer->>API: POST /review-requests/{review_id}/sensitive-warning-acknowledgements
        API->>Scanner: 예상 Revision·Digest 재검증
        Scanner-->>API: 현재 WARN 집합·rule_version
        API->>DB: TX 배정·권한·Revision 재검사 후 sanitized ACK 기록
        DB-->>API: ACK 영속화 완료
        API-->>Reviewer: 201 acknowledged
        Note over API,Dispatcher: ACK 요청은 승인·Job 등록·전송·재시도를 시작하지 않음
    end

    Dispatcher->>DB: 정상 poll로 기존 승인 전달 Job 탐색·claim
    Dispatcher->>Scanner: 직전 권한·등급·WARN·Digest/규칙·목적지 경계 재검사
    Scanner-->>Dispatcher: 현재 검사 결과
    alt ACK 누락·무효 또는 검사/권한/정책 변경
        Dispatcher->>DB: 동일 Job을 blocked·SENSITIVE_WARNING_ACK_REQUIRED로 유지
        Note over Dispatcher,Drive: Gmail/Drive 외부 호출 0건; failed/unknown으로 바꾸지 않음
    else ACK와 현재 경계가 모두 유효
        Dispatcher->>Mail: 이메일 전달 (허용된 경우)
        Dispatcher->>Drive: 외부 저장 (허용된 경우)
        Dispatcher->>DB: 실제 결과 기록
    end

    Note over Dispatcher,DB: 확인 기록 뒤 일반 poll에서 같은 blocked Job을 다시 검사·재개
    Note over Scanner,Drive: BLOCK·MASK·L3 제한은 ACK로 우회할 수 없음; 검사 장애는 fail-closed
```

- `GET`과 확인 `POST`는 종류·건수·규칙 버전만 보여주며 원문 값·발췌·메시지·근거 링크·민감 문맥을 반환하거나 기록하지 않는다.
- Digest는 전체 Revision의 WARN 종류·건수·`rule_version`에 결속하고 기록은 검토 요청·Revision·현재 배정 검토자에 결속한다. Revision/경고/규칙 변경, 재배정 또는 권한 회수는 과거 확인의 유효성을 끝낸다.
- 승인 전이나 승인 후 첫 외부 전달 전에 확인할 수 있다. Worker가 확인보다 먼저 도달하면 같은 Job을 `blocked`로 보류하고, 확인 뒤 정상 Dispatcher poll만 재개한다. 확인 API는 Dispatcher를 직접 깨우지 않는다.
- 외부 효과 직전에 현재 배정·권한·등급·WARN Digest/규칙 버전·목적지 경계를 다시 검사한다. BLOCK 422, 검사 장애 503, MASK 및 L3 외부 처리 제한은 기존 정책을 유지한다.

### SQ-17 회사 업무 인계

```mermaid
sequenceDiagram
    actor M as 회사 관리자
    actor U as 후임자
    participant A as FastAPI
    participant D as PostgreSQL

    M->>A: 담당자 재배정
    A->>D: 권한과 실행 버전 검사
    A->>D: 담당자 및 배정 버전 변경
    A-->>M: 재배정 완료
    U->>A: 업무 재개 요청
    A->>D: 재개 조건 검사
    alt 슬롯 대기 필요
        A->>D: 대기 등록
        A-->>U: 슬롯 대기
    else 즉시 재개 가능
        A->>D: 기존 단계 복구
        A-->>U: 업무 재개
    end
```

- 회사 관리자는 담당자 부재로 차단된 최신 실행만 재배정한다. 서버는 회사 버전, 실행 버전과 후임자의 활성 계정·회사 소속을 확인한다. 팀 업무는 팀 소속도 확인한다. 배정 버전을 증가시키고 실행은 `blocked`로 유지한다.
- 후임자는 `resumeCompanyRun`에 예상 실행 버전과 배정 버전을 전달한다. 서버는 두 버전과 검토 배정을 확인한다. 기존 검토 배정이 무효이면 편집 단계로 복귀한다. 슬롯이 필요하고 사용 중인 슬롯이나 선순위 대기가 있으면 `waiting_slot`으로 전환한다. 실행 순서가 되면 권한을 다시 확인하고 재개한다.
- 회사 관리자는 일시 중지된 예약만 재배정한다. 서버는 회사·예약 버전과 후임자 자격을 확인한다. 입력 방식을 직접 입력으로 초기화하고 입력·출력 출처, 역할 매핑과 수신자 설정을 지운다. 후임자가 설정을 완료한 후 예약을 활성화한다.

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`reassignCompanyWorkflow`](openapi.yaml#L14563) | `POST /admin/companies/{company_id}/workflows/{workflow_id}/reassign` |
| [`resumeCompanyRun`](openapi.yaml#L2784) | `POST /runs/{run_id}/resume` |
| [`reassignCompanySchedule`](openapi.yaml#L14649) | `POST /admin/companies/{company_id}/schedules/{schedule_id}/reassign` |

### SQ-18 업무 이력 조회

```mermaid
sequenceDiagram
    actor U as 사용자
    participant B as 회원 앱
    participant A as 회원 API
    participant D as PostgreSQL
    U->>B: 업무 이력 열기
    B->>A: GET /workflows?projection=history&limit=20
    A->>D: 허용된 업무 페이지와 보고서 열람 범위 조회
    D-->>A: 업무 목록과 열람 가능한 보고서 요약 정보
    A->>A: 열람할 수 없는 보고서의 history_summary 제외
    A-->>B: 업무별 선택적 요약과 다음 커서
    loop 표시 대상 업무별 처리
        alt 요약 있음 · 기간 검색 없음 · 상세 닫힘
            alt latest_approved_at 값 있음
                B-->>U: 제목과 최근 승인 시각 표시
            else latest_approved_at 값이 null
                B-->>U: 제목과 승인 이력 없음 표시
            end
        else 기간 검색 또는 상세 펼치기 또는 요약 없음
            opt 조회할 보고서 ID 있음
                B->>A: 보고서 및 승인 이력 조회
                A->>D: 요청별 열람 권한 재검사
                alt 열람 허용
                    A-->>B: 허용된 보고서와 승인 이력
                    B-->>U: 기간 조건과 펼침 상태에 맞게 표시
                else 열람 불가
                    A-->>B: 접근 오류
                    B->>B: 보호된 상세 정보 표시 안 함
                end
            end
        end
    end
```

`projection`을 생략하면 기존 목록 형식을 유지한다. 요약 필드가 없는 경우와 요약 안의 최근 승인 시각이 `null`인 경우를 구분한다. 목록에서 업무를 볼 수 있어도 보고서 열람 권한이 자동으로 부여되지는 않는다. [be #410](https://github.com/clockout-tf/haejwo-be/pull/410) [be #412](https://github.com/clockout-tf/haejwo-be/pull/412) [fe #263](https://github.com/clockout-tf/haejwo-fe/pull/263)

**연결 HTTP 계약**

| 작업명(operationId) | HTTP 요청 |
|---|---|
| [`listWorkflows`](api.md#op-listWorkflows) | `GET /workflows?projection=history&limit=20` |
| [`getReport`](api.md#op-getReport) | `GET /reports/{report_id}` |
| [`listApprovals`](api.md#op-listApprovals) | `GET /reports/{report_id}/approvals?limit=100` |

## 15. 추적 관계와 확인 사항

| 시퀀스 | 시스템 구조 및 UC | 주요 계약 |
|---|---|---|
| SQ-01~02 | ARCH-01, DF-01, UC-00, UC-01-01~07 | 세션/통합 메인·공용 양식 준비/일정·회차/슬롯 |
| SQ-03 | ARCH-03 | DB Job/Redis/실행권/복구 |
| SQ-04~06 | DF-01~03, UC-01-08~12, UC-02, UC-03, UC-04-01/02, UC-09-05 | 파일 예약, PC, 전사·발화 구간 검증, AI 생성·검수 |
| SQ-07~09 | DF-04, UC-04-03~22 | 편집·개인 완료·승인·발송·저장·수신 |
| SQ-10~11 | DF-05, UC-05 | 증빙 규칙·독립 판정·SSE 세션 유지·복구/채널 |
| SQ-12~13 | DF-06, UC-06, UC-09-01 | 백업·복원·보존·개인·팀·회사 삭제 |
| SQ-14 | UC-07, UC-09-01 | 회사 관리자 복구·운영 권한·회사 구성원 페이지 조회·팀 소속 조회·정확 이메일 조회·팀 관리 |
| SQ-15 | UC-08, AT-48~58 | 개인 전용 owner 확인·독립 승인·정책 재판정·외부 효과 차단 |
| SQ-16 | DF-04, UC-04-11/13/16~19, AT-63 | 안전 WARN 요약·배정 검토자 확인·같은 전달 Job의 대기/재개 |
| SQ-17 | UC-09-04/05, 상태 전이 §12.2 | 회사 업무 재배정·후임자 재개·예약 설정 초기화 |
| SQ-18 | ARCH-02, UC-01-05 | 업무 이력 요약·보고서 열람 권한·기간 검색과 상세 조회 |

원본 추적·가이드·설정·단어집은 같은 API/모듈 인가 및 트랜잭션 패턴을 사용한다. 실제 외부 API 지원·대표 탭 복구·장애 시험은 MVP 1차 구현 후 검증한다.


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.21 | 2026-12-24 | 검토자 정확 조회와 후보 검색 구분 및 참조 갱신 |
| 1.20 | 2026-12-24 | SQ-01 공용 양식 준비, SQ-05 발화 보정, SQ-11 연결 복구, SQ-14 구성원 조회, SQ-18 업무 이력 조회 및 HTTP 계약 링크 갱신 |
| 1.19 | 2026-12-21 | 수동·예약 실행, 업무 종료, 입력 보완, 개인 완료, 승인·전달·증빙, 회사 관리와 SQ-17 업무 인계 반영 |
| 1.18 | 2026-12-18 | SQ-16 민감 WARN 확인, 전달 경계 재검사와 기존 Job의 대기/재개 순서 추가 |
| 1.17 | 2026-12-17 | 백업 내부 S3 임시 저장·최종 권한 재검증·삭제 경합 순서 추가 |
| 1.16 | 2026-12-17 | 생성·검수별 회사 공용 예산 사전 확인·예약·정산 흐름 추가 |
| 1.15 | 2026-12-17 | 개인 전용 owner 확인과 독립 승인 경로 분리 |
| 1.14 | 2026-12-16 | SQ-15 등급 변경 승인·Worker 실행 시점 재판정 흐름 추가 |
| 1.13 | 2026-12-03 | 운영 로그인, 고객 문의·Gmail 답변, 개인 양식과 팀 부재 조회 흐름 반영 |
| 1.12 | 2026-12-02 | 고정 양식 조회와 무결성 검증을 생성·출력 순서에 반영 |
| 1.11 | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신 |
| 1.10 | 2026-12-01 | 개인 AI 사용량·팀 저장량 계약 분리 및 USD 표시 |
| 1.9 | 2026-11-30 | SQ-14 운영 권한·조회·변경 흐름과 감사 경계 정리 |
| 1.8 | 2026-11-30 | 마지막 관리자 탈퇴·팀 삭제 및 운영 소속 조회 흐름 보완 |
| 1.7 | 2026-11-30 | 기존 업무 호출 순서 유지; SQ-14 운영 호출 변경 |
| 1.6 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |
