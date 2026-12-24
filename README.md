<div align="center">

<img src="mascot/칼추위_마스코트.png" width="124" alt="노트북 앞에 앉은 해줘 마스코트">

# 해줘

**회의 녹음과 업무 자료로 보고서를 만들고, 승인부터 전달까지 한곳에서 관리합니다.**

[서비스 기획안 ↗](requirements.pdf)　·　[핵심 기능](core-features.md)　·　[시스템 구조](system-architecture.md)　·　[검증 결과](requirements-traceability.md)

</div>

## 보고서 한 편이 전달되기까지

| 01 자료 수집 | 02 초안 작성 | 03 검토와 승인 | 04 전달과 후속 업무 |
| --- | --- | --- | --- |
| 작성자가 녹음과 업무 자료를 양식에 연결합니다. | AI가 자료를 바탕으로 초안을 만들고 작성자가 내용을 다듬습니다. | 검토자가 근거를 확인하고 승인하거나 수정을 요청합니다. | 해줘가 승인본을 전달합니다. 작성자는 수신 여부와 후속 업무를 확인합니다. |

전체 과정은 [유스케이스](use-cases.md)에서, 단계별 처리 순서는 [시퀀스 다이어그램](sequence-diagram.md)에서 확인할 수 있습니다.

## 문서 찾기

| 궁금한 내용 | 기준 문서 |
| --- | --- |
| 어떤 기능을 제공하고 어떻게 검증하나요? | [상세 기능과 인수 조건](feature-specification.md) · [개발 백로그](backlog.md) · [요구사항 추적표](requirements-traceability.md) |
| 개인과 회사의 자료는 누가 관리하나요? | [소유권과 접근 권한](reporting-ownership.md) · [회사 소유권 데이터 구조](erd.md#13-회사-소유권구조화-보고서-추가-계약) |
| 보고서 양식과 계산은 어떻게 구성하나요? | [양식 정의](templates/) · [계산 및 출력 규칙](feature-specification.md#15-보고서회사-소유권-확장-계약) · [보고서 인터페이스](reporting-interfaces.md) |
| 어떤 기술을 왜 선택했나요? | [기술 스택](tech-stack.md) · [아키텍처 결정 기록](adr/README.md) |
| API와 데이터 구조는 어디서 확인하나요? | [API 계약](api.md) · [OpenAPI](openapi.yaml) · [ERD](erd.md) · [클래스 다이어그램](class-diagram.md) |
| 업무 상태는 언제 바뀌고 어떻게 복구하나요? | [상태 전이와 복구 조건](state-machine.md) · [보고서 상태 전이](state-machine.md#12-구조화-보고서회사-소유권-확장-전이) |

## 분야별 산출물

| [풀스택](산출물/haejwo-fullstack.md) | [인프라](산출물/haejwo-infrastructure.md) | [보안](산출물/haejwo-security.md) |
| :---: | :---: | :---: |
| 서비스 구현과 API | 배포 환경과 운영 구조 | 보안 점검과 결과 |

## 개발과 협업

[Google OAuth 설정](google-oauth-setup.md) · [협업 규칙](AGENTS.md) · [마스코트 디자인 가이드](mascot/mascot-design-guide.md) · [날짜별 변경 기록](changelog/)

<details>
<summary><strong>API 계약과 클라이언트 생성 기준</strong></summary>

Docs의 [API 1.40](api.md)과 [OpenAPI 1.25.1](openapi.yaml)은 HTTP 설계 계약을 정의한다. 실제 요청 처리와 응답은 [Backend 구현](https://github.com/clockout-tf/haejwo-be/tree/dev/app)에서 확인한다.

사용자 앱과 운영자 앱은 같은 [Backend OpenAPI](https://github.com/clockout-tf/haejwo-be/blob/dev/docs/openapi.yaml)에서 필요한 API를 선택해 클라이언트를 생성한다. 계약이 다르면 경로와 요청·응답 스키마를 구현과 대조하고 차이를 추적한다.

</details>

<details>
<summary><strong>주요 설계 결정 · ADR 031–048</strong></summary>

| 영역 | 결정 | 근거 |
|---|---|---|
| API | 설계 계약과 클라이언트 생성 기준을 구분한다. | [ADR-031](adr/ADR-031.md) |
| AI 비용 | 입력 크기와 비용 한도에 따라 생성 출력 상한을 정한다. | [ADR-032](adr/ADR-032.md) |
| 검토자 검색 | 같은 회사의 활성 구성원 사이에서 닉네임 부분 검색을 허용한다. | [ADR-033](adr/ADR-033.md) |
| 서비스 운영 | 운영자는 허용된 범위에서 회사와 사용량을 관리하고 고객 문의에 답한다. | [ADR-034](adr/ADR-034.md) |
| PDF | 다운로드 사본에 워터마크를 적용하고 승인본을 보존한다. | [ADR-035](adr/ADR-035.md) |
| 동시 실행 | 대기 조건을 충족하면 여러 수동 업무를 준비할 수 있다. 사용자별 LLM 실행은 동시에 1개로 제한한다. | [ADR-036](adr/ADR-036.md) |
| 자료 할당 | 입력 역할별로 자료를 연결한다. 필수 자료가 없거나 후보가 모호하면 같은 실행에서 사용자가 보완한다. | [ADR-037](adr/ADR-037.md) |
| 업무 인계 | 담당자가 바뀌어도 회사 자료와 승인본을 보존한다. 개인 PC 자료의 접근 권한은 이전하지 않는다. | [ADR-038](adr/ADR-038.md) |
| 음성 변환 | 전용 큐와 Worker에서 음성을 처리한다. | [ADR-039](adr/ADR-039.md) |
| 앱 분리 | 사용자 앱과 운영자 앱의 인증 세션, OAuth 클라이언트, 배포 경로를 분리한다. | [ADR-040](adr/ADR-040.md) |
| 업무 이력 | 권한 기반 업무 이력 요약 및 페이지 단위 조회 | [ADR-041](adr/ADR-041.md) |
| 양식 | 공용 양식 변환·검증 캐시와 기동 시 사전 준비 | [ADR-042](adr/ADR-042.md) |
| 세션 | 로그인 세션 단위 SSE 연결 및 계정별 조회 캐시 격리 | [ADR-043](adr/ADR-043.md) |
| 음성 | 음성 전사의 무음 처리 및 발화 구간 유효성 판정 | [ADR-044](adr/ADR-044.md) |
| 환경 | DEV·PROD 인프라 및 데이터 격리 | [ADR-045](adr/ADR-045.md) |
| 배포 | 배포 전 검증 기반 DEV 자동 배포 | [ADR-046](adr/ADR-046.md) |
| 관측 | OpenTelemetry 기반 관측성과 장애 알림 분리 | [ADR-047](adr/ADR-047.md) |
| GPU | EXAONE 시험 환경의 GPU 가용성과 자동 복구 | [ADR-048](adr/ADR-048.md) |

</details>

<details>
<summary><strong>문서 관리와 검증 기준</strong></summary>

- 요구사항 정의서 PDF는 별도 산출물입니다. 요구사항이 바뀌면 해당 정책을 관리하는 Markdown 문서도 갱신합니다.
- 기능과 제약은 설계 문서에서, 구현은 담당 저장소의 코드에서 확인합니다. 테스트 결과는 해당 커밋의 PR과 CI 기록으로 확인합니다.
- 외부 서비스 연동과 운영 배포는 해당 환경의 실행 기록으로 검증합니다.
- GitHub Issues와 Projects에서 담당자, 일정, 진행 상황을 관리합니다. Jira는 보조 연동에, Figma는 디자인 협업에 사용합니다. 일일 작업은 [변경 기록 양식](changelog/TEMPLATE.md)에 따라 기록합니다.
- 개인 PoC 계정, 비밀 정보, 내부 실행 원장, 취약점 상세와 중복 인계 파일은 공개하지 않습니다.

</details>

<details>
<summary><strong>README 변경 이력 · v3.17</strong></summary>

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 3.17 | 2026-12-24 | API 계약 버전과 ADR-041~048 연결 |
| 3.16 | 2026-12-21 | 보고 업무 흐름, 질문별 기준 문서, 분야별 산출물 중심으로 첫 화면 개편 |
| 3.15 | 2026-12-21 | 문서 탐색을 목적별로 정리하고 API 1.38, OpenAPI 1.24.0, ADR-031~040 및 검증 기준을 연결 |
| 3.14 | 2026-12-19 | 회사별 개인 PC 출처·분류 기본값 계약과 API 1.37·OpenAPI 1.23.0 연결 |
| 3.13 | 2026-12-18 | 민감 WARN 확인·전달 대기/재개 계약과 API 1.33·OpenAPI 1.21.0 연결 |
| 3.12 | 2026-12-18 | PrintLayout 범례 여백·기밀 오류 계약과 OpenAPI 1.20.0 연결 |
| 3.11 | 2026-12-17 | 백업 S3 임시 저장 정책 및 OpenAPI 1.19.0 연결 |
| 3.10 | 2026-12-17 | ClassificationRequest.can_decide와 OpenAPI 1.18.0 연결 |
| 3.9 | 2026-12-17 | 회사 AI 공용 예산·flow_v2 최초 초안과 OpenAPI 1.17.0 연결 |
| 3.8 | 2026-12-17 | 개인 전용 기밀 등급 owner 확인 정책과 OpenAPI 1.16.0 연결 |
| 3.7 | 2026-12-17 | OpenAPI 1.15.2를 현행 HTTP 계약 원본으로 연결 |
| 3.6 | 2026-12-16 | 서비스 운영자의 L3 본문·보호값 접근 금지 경계 추가 |
| 3.5 | 2026-12-16 | 보고서·회사 계약을 기존 기준 문서에 통합하고 전용 보조 문서만 유지 |
| 3.4 | 2026-12-16 | 문서 기밀 등급 결정과 OpenAPI 1.15.0 기준 연결 |
| 3.3 | 2026-12-14 | 보고서·회사 계약과 양식 정의를 정식 경로로 연결하고 OpenAPI 1.14.0 기준 명시 |
| 3.2 | 2026-11-30 | PDF를 별도 산출물로 안내하고 현재 설계 문서 연결 갱신 |
| 3.1 | 2026-11-30 | 고정 파일명·책임 정리·최소 운영 계약 및 PDF 후속본 |
| 3.0 R1 | 2026-11-30 | 직전 기준선 유지 |

</details>
