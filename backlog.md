# 해줘 개발 백로그

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 3.8 |
| 갱신일 | 2026-12-24 |
| 책임 | 작업별 수행 결과, 담당 팀, 인수 결과와 근거 연결 |
| 기준 | [상세 기능 v3.29](feature-specification.md#13-인수-기준-및-검증-계획) · [유스케이스 v2.23](use-cases.md#4-요구사항-및-인수-테스트-연결표) · [요구사항 추적](requirements-traceability.md) · [협업 규칙](AGENTS.md) |

## 작업 목록

[기존 계획 47개](https://github.com/clockout-tf/haejwo-docs/blob/40cfaca89b3d04ee3b59a91dfad195b325061692/backlog.md) 중 성공 기록이 있는 44개의 검증 범위를 정리했다. 12월 24일에 작업 12개의 수행 결과와 근거를 보완했다. 구성·코드 확인, 로컬 시험, DEV 실행 결과를 구분하고 남은 검증은 해당 작업에 표시했다. 전체 세부 작업의 완료 여부와 담당자, 일정은 GitHub Issues와 Projects에서 관리한다.

[추가 시험의 조건과 제한](feature-specification.md#132-검증-범위와-제한)은 상세 기능 명세서 §13.2에 기록했다. 인수 ID를 선택하면 상세 기능 명세서에 기록된 시험 환경과 근거를 확인할 수 있다. 같은 인수 결과가 여러 작업에 연결되면 각 작업에 해당하는 범위만 적용한다. 관련 이슈와 PR은 개발 이력을 추적하는 데 사용한다.

| ID | 작업 | 담당 팀 |
|---|---|---|
| [BL-001](#bl-001) | 설계 문서 및 API 계약 정합성 검토 | 기획/BE/FE |
| [BL-002](#bl-002) | Google 인증 및 세션 관리 | BE/FE/보안 |
| [BL-003](#bl-003) | 통합 업무 화면 및 검토자 검색 | FE/BE |
| [BL-004](#bl-004) | 사용자 설정 및 화면 개인화 | FE/BE |
| [BL-005](#bl-005) | 신규 사용자 온보딩 | FE/기획 |
| [BL-006](#bl-006) | 공용·개인 보고서 양식 관리 | 기획/BE/FE |
| [BL-007](#bl-007) | 업무 실행 및 입력 방식 선택 | FE/BE |
| [BL-008](#bl-008) | Google Drive 자료 수집 | BE/FE/인프라 |
| [BL-009](#bl-009) | PC 자료 수집 및 접근 제어 | FE/BE |
| [BL-010](#bl-010) | 파일 업로드 및 문서 추출 | BE/FE/보안 |
| [BL-011](#bl-011) | 원본 버전 및 변경 영향 조회 | BE/FE |
| [BL-012](#bl-012) | 입력 역할 할당 및 자료 준비 | BE/FE |
| [BL-013](#bl-013) | 정기 보고 및 예약 회차 관리 | BE/FE |
| [BL-014](#bl-014) | 녹음 저장 및 복구 | FE/BE |
| [BL-015](#bl-015) | 음성 전사 및 전사본 저장 | BE/FE/인프라 |
| [BL-016](#bl-016) | 팀 단어집 적용 | FE/BE |
| [BL-017](#bl-017) | AI 보고서 초안 생성 | BE/FE |
| [BL-018](#bl-018) | AI 사용량 및 비용 관리 | BE/인프라/보안 |
| [BL-019](#bl-019) | 보고서 편집 및 버전 관리 | FE/BE |
| [BL-020](#bl-020) | 독립 검토 및 승인 | BE/FE |
| [BL-021](#bl-021) | 승인본 보호 및 수신자별 PDF 생성 | BE/FE/보안 |
| [BL-022](#bl-022) | Gmail 보고서 전달 | BE/FE/보안 |
| [BL-023](#bl-023) | Google Drive 승인본 저장 | BE/FE/인프라 |
| [BL-024](#bl-024) | 수신 보고서 조회 및 확인 | FE/BE |
| [BL-025](#bl-025) | 증빙 제출 및 독립 판정 | BE/FE/보안 |
| [BL-026](#bl-026) | 웹 알림 및 반복 주기 관리 | FE/BE |
| [BL-027](#bl-027) | Slack·Discord 외부 알림 | BE/FE/인프라/보안 |
| [BL-028](#bl-028) | 구성원 부재 관리 | BE/FE |
| [BL-029](#bl-029) | 팀별 확인 기록 조회 | FE/BE/보안/기획 |
| [BL-030](#bl-030) | 백업 생성 및 무결성 검사 | BE/FE/보안 |
| [BL-031](#bl-031) | 원본 비교 및 백업 복원 | BE/FE |
| [BL-032](#bl-032) | 보존 만료 및 삭제 처리 | BE/FE/인프라 |
| [BL-033](#bl-033) | 삭제 영향 확인 및 회원 탈퇴 | BE/FE/보안 |
| [BL-034](#bl-034) | API 계약 및 데이터 무결성 검증 | BE/FE/보안 |
| [BL-035](#bl-035) | 비동기 작업 및 장애 재처리 | BE/인프라 |
| [BL-036](#bl-036) | SSE 연결 및 세션 상태 동기화 | FE/BE |
| [BL-037](#bl-037) | 사용자·운영자 앱 격리 및 CI 검증 | BE/FE/인프라 |
| [BL-038](#bl-038) | 컨테이너 이미지 및 클러스터 구성 검증 | 인프라/BE/FE |
| [BL-039](#bl-039) | 클러스터 재기동 및 데이터 보존 확인 | 인프라/BE |
| [BL-040](#bl-040) | 접근 제어 및 보안 정책 검증 | 보안/BE/FE/인프라 |
| [BL-041](#bl-041) | 실제 외부 서비스 연동 검증 | 전 팀/QA |
| [BL-043](#bl-043) | 서비스 운영 및 팀 관리 | FE/BE/보안 |
| [BL-045](#bl-045) | 고객 문의 및 운영자 답변 | FE/BE/인프라 |
| [BL-047](#bl-047) | 문서 기밀 등급 및 접근 제어 | 기획/Docs/FE/BE/인프라/보안 |

## 설계·인증·자료 수집

<a id="bl-001"></a>

### BL-001 | 설계 문서 및 API 계약 정합성 검토

**담당 팀** 기획/BE/FE

API 설계 계약과 클라이언트 생성 기준을 구분했다. 공용 양식 30개의 승인 정의 해시를 BE와 대조했다.

- [API v1.39](api.md)와 [OpenAPI v1.25.0](openapi.yaml)의 업무 이력 요약과 회사 구성원 페이지 크기를 BE 계약과 대조했다. 다른 목록의 공통 한도는 유지했다. [계약 변경](https://github.com/clockout-tf/haejwo-docs/commit/0ad52e96ce99bb1f439b3b04991a08e1b60d0a4f)
- [ADR 목록 v2.5](adr/README.md)에 ADR-041~048을 추가해 설계 결정 48건을 연결했다. [시스템 구조도 v2.35](system-architecture.md), [기술 스택 v1.18](tech-stack.md), [시퀀스 v1.20](sequence-diagram.md), [클래스 v1.18](class-diagram.md)에 조회·전사·배포·관측 변경을 반영했다.

**검증 근거** [README](https://github.com/clockout-tf/haejwo-docs/pull/53) · [양식 정의 대조](https://github.com/clockout-tf/haejwo-docs/pull/54)

**개발 이력** [FE #1](https://github.com/clockout-tf/haejwo-fe/issues/1) · [FE #21](https://github.com/clockout-tf/haejwo-fe/issues/21) · [BE #1](https://github.com/clockout-tf/haejwo-be/issues/1) · [BE #2](https://github.com/clockout-tf/haejwo-be/issues/2) · [BE #9](https://github.com/clockout-tf/haejwo-be/issues/9) · [BE #10](https://github.com/clockout-tf/haejwo-be/issues/10)

<a id="bl-002"></a>

### BL-002 | Google 인증 및 세션 관리

**담당 팀** BE/FE/보안

실제 Google 계정으로 로그인했다. OAuth 대역을 사용한 시험에서 가입 이전 전달본의 소급 접근을 차단했다.

- 회원 앱의 활성 계정별 세션 관리와 사전 조회 코드를 확인했다. 메뉴 이동 시 기존 연결을 유지하며 로그아웃·계정 전환 시 이전 계정의 연결과 조회 캐시를 정리한다. [FE #265](https://github.com/clockout-tf/haejwo-fe/pull/265)

**검증 근거** [AT-36](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L922) · [실제 로그인](https://github.com/clockout-tf/haejwo-be/issues/251#issuecomment-7859305694)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [BE #4](https://github.com/clockout-tf/haejwo-be/issues/4) · [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-003"></a>

### BL-003 | 통합 업무 화면 및 검토자 검색

**담당 팀** FE/BE

대시보드 응답의 회사 업무 맥락을 검사했다. 같은 회사에서 닉네임 일부로 검색하고 같은 팀을 우선 표시했다. 개인별 화면 배치를 읽었다.

- 기본 이력 목록은 허용된 보고서 요약을 표시한다. 기간 검색·상세 펼치기·요약 누락 시 상세 자료를 추가 조회한다. 로컬 Chromium에 80ms 지연을 추가한 시험에서 이력 표시 중앙값이 1,209ms에서 281ms로 줄었다. 목록·상세 API의 추가 성능 검토는 [BE #417](https://github.com/clockout-tf/haejwo-be/issues/417)에서 추적한다. [BE #412](https://github.com/clockout-tf/haejwo-be/pull/412) [FE #263](https://github.com/clockout-tf/haejwo-fe/pull/263)

**검증 근거** [AT-35](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L921) · [AT-44](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L933) · [AT-46](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L935)

**개발 이력** [FE #29](https://github.com/clockout-tf/haejwo-fe/issues/29) · [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [BE #132](https://github.com/clockout-tf/haejwo-be/issues/132) · [BE #136](https://github.com/clockout-tf/haejwo-be/issues/136)

<a id="bl-004"></a>

### BL-004 | 사용자 설정 및 화면 개인화

**담당 팀** FE/BE

회차별 시간대를 고정했다. 테마 10종과 카드 크기를 확인하고 PC와 모바일의 배치를 구분했다.

**검증 근거** [AT-05](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L878) · [AT-46](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L935)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32)

<a id="bl-005"></a>

### BL-005 | 신규 사용자 온보딩

**담당 팀** FE/기획

신규 계정에서 안내가 자동으로 열렸다. 건너뛰기와 다시 보기, 진행 상태 저장을 확인했다. 안내 중 업무 변경 요청은 발생하지 않았다.

**검증 근거** [AT-21](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L904)

**개발 이력** [FE #12](https://github.com/clockout-tf/haejwo-fe/issues/12) · [FE #20](https://github.com/clockout-tf/haejwo-fe/issues/20) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32)

<a id="bl-006"></a>

### BL-006 | 공용·개인 보고서 양식 관리

**담당 팀** 기획/BE/FE

기본 양식 4종의 원본 8개를 실제 S3에서 내려받아 크기와 해시, 원본 바이트를 대조했다. 공용 정의 30개가 BE 승인 해시와 일치했다. 추가 양식 D01-02의 연동 시험 1건이 통과했다. 개인 양식의 원본 접근 제한과 예약 회차의 양식 재선택을 확인했다.

- 공용 양식의 원본별 변환 결과와 응답별 검증 성공 기록을 분리하고 회원 API 기동 시 미리 준비했다. 로컬에서 공용 양식 34개로 새 프로세스를 전후 각 5회 측정했다. 최초 응답 중앙값은 897.64ms에서 83.57ms로 줄었고 기동 시간은 2,388.37ms에서 3,253.76ms로 늘었다. 34개는 성능 시험의 입력 수다. [BE #415](https://github.com/clockout-tf/haejwo-be/pull/415) [BE #418](https://github.com/clockout-tf/haejwo-be/pull/418)

**검증 근거** [AT-01](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L874) · [AT-12](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L890) · [AT-45](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L934) · [AT-60](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L959) · [AT-64](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L968) · [S3 원본 검증](https://github.com/clockout-tf/haejwo-be/issues/130#issuecomment-7537064136) · [양식 정의 대조](https://github.com/clockout-tf/haejwo-docs/pull/54) · [D01-02 시험](https://github.com/clockout-tf/haejwo-fe/pull/111#issuecomment-7772198427)

**개발 이력** [BE #87](https://github.com/clockout-tf/haejwo-be/issues/87) · [BE PR #118](https://github.com/clockout-tf/haejwo-be/pull/118) · [BE PR #120](https://github.com/clockout-tf/haejwo-be/pull/120) · [BE PR #139](https://github.com/clockout-tf/haejwo-be/pull/139) · [BE #130](https://github.com/clockout-tf/haejwo-be/issues/130) · [BE #134](https://github.com/clockout-tf/haejwo-be/issues/134) · [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25) · [DOCS #26](https://github.com/clockout-tf/haejwo-docs/issues/26)

<a id="bl-007"></a>

### BL-007 | 업무 실행 및 입력 방식 선택

**담당 팀** FE/BE

음성과 자료를 각각 또는 함께 선택했다. 두 수동 업무의 종료 권한을 구분했다. 자료 선택에서 역할별 입력과 회사 PC 출처 지정 권한을 확인했다.

**검증 근거** [AT-01](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L874) · [AT-30](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L912) · [AT-35](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L921) · [AT-64](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L968) · [AT-66](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L970) · [AT-67](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L971)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #20](https://github.com/clockout-tf/haejwo-fe/issues/20) · [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-008"></a>

### BL-008 | Google Drive 자료 수집

**담당 팀** BE/FE/인프라

실제 Drive 폴더에서 자료를 수집했다. 별도 검색 시험에서 접근 권한이 없거나 만료된 문서를 제외했다.

**검증 근거** [AT-01](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L874) · [AT-03](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L876) · [AT-64](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L968)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23) · [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-009"></a>

### BL-009 | PC 자료 수집 및 접근 제어

**담당 팀** FE/BE

승인 경로 아래 5단계까지 탐색했다. 회사 PC 출처는 소유자만 지정했고 응답에서 원본 식별 정보를 숨겼다.

**검증 근거** [AT-02](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L875) · [AT-67](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L971) · [PC·녹음 시험](https://github.com/clockout-tf/haejwo-fe/pull/70)

**개발 이력** [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [BE #20](https://github.com/clockout-tf/haejwo-be/issues/20) · [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-010"></a>

### BL-010 | 파일 업로드 및 문서 추출

**담당 팀** BE/FE/보안

구조화 파일의 내용을 추출했다. 업로드한 문서의 최초 응답에서 기밀 등급을 확인했다.

**검증 근거** [AT-01](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L874) · [AT-48](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L942)

**개발 이력** [BE PR #45](https://github.com/clockout-tf/haejwo-be/pull/45) · [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [BE #21](https://github.com/clockout-tf/haejwo-be/issues/21) · [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-011"></a>

### BL-011 | 원본 버전 및 변경 영향 조회

**담당 팀** BE/FE

원본 버전과 영향 건수를 표시하고 이전 원본을 비교했다. 일부 원문이 만료된 승인 보고서의 검토 상세를 조회했다.

**검증 근거** [AT-03](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L876) · [AT-04](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L877) · [AT-17](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L895) · [AT-27](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L910)

**개발 이력** [FE #3](https://github.com/clockout-tf/haejwo-fe/issues/3) · [BE #7](https://github.com/clockout-tf/haejwo-be/issues/7) · [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22)

<a id="bl-012"></a>

### BL-012 | 입력 역할 할당 및 자료 준비

**담당 팀** BE/FE

후보가 한 개일 때만 자동 연결했다. 필수 역할이 비어 있으면 생성을 차단했다. 파일 선택 시 필수 열 누락과 권한 충돌을 거부했다.

**검증 근거** [AT-06](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L879) · [AT-08](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L881) · [AT-64](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L968) · [AT-66](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L970)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-013"></a>

### BL-013 | 정기 보고 및 예약 회차 관리

**담당 팀** BE/FE

회차의 시간대와 양식 설정을 고정했다. 두 Worker가 동시에 처리해도 회차를 한 번만 생성했다.

**검증 근거** [AT-05](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L878) · [AT-65](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L969)

**개발 이력** [FE #20](https://github.com/clockout-tf/haejwo-fe/issues/20) · [BE #31](https://github.com/clockout-tf/haejwo-be/issues/31)

## 보고서 생성·검토·전달

<a id="bl-014"></a>

### BL-014 | 녹음 저장 및 복구

**담당 팀** FE/BE

격리 브라우저에서 저장된 녹음의 복구와 업무 화면 탐색을 확인했다.

**검증 근거** [AT-07](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L880) · [PC·녹음 시험](https://github.com/clockout-tf/haejwo-fe/pull/70)

**개발 이력** [FE #16](https://github.com/clockout-tf/haejwo-fe/issues/16) · [BE #24](https://github.com/clockout-tf/haejwo-be/issues/24)

<a id="bl-015"></a>

### BL-015 | 음성 전사 및 전사본 저장

**담당 팀** BE/FE/인프라

녹음 복구를 확인했다. 별도 로컬 Docker 환경에서 FasterWhisper로 한국어 합성 음성 2건을 전사하고 회사 소유 전사본을 PostgreSQL에 저장했다. 전사 작업이 전용 큐로 전달되는지 확인했다.

- 후행 무음과 범위 밖 구간을 제외한 마지막 유효 발화의 종료 시각을 보정했다. 중간 발화가 녹음 끝을 100ms 넘게 초과하면 검증에 실패한다. [BE #402](https://github.com/clockout-tf/haejwo-be/pull/402)
- 무음 감지를 적용하고 이전 전사문 참조를 끄면서 반복 전사를 줄였다. [DEV 재시험](https://github.com/clockout-tf/haejwo-be/issues/397#issuecomment-7949087954)에서 94.7초 음성은 성공했다. 작은 음성과 무음을 포함한 96.3초 녹음은 전체가 무음으로 판정됐다. 입력 음량과 감지 설정 중 어느 쪽이 원인인지 추가 확인이 필요하다. [BE #403](https://github.com/clockout-tf/haejwo-be/pull/403)
- 전사 장치와 연산 형식을 설정할 수 있도록 변경했다. 기본값은 `cpu`와 `int8`이다. 모든 GPU 조합의 실행 성공 여부는 별도 검증 대상이다. [BE #408](https://github.com/clockout-tf/haejwo-be/pull/408)

**검증 근거** [AT-07](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L880) · [AT-34](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L920) · [AT-57](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L951) · [큐 분리 시험](https://github.com/clockout-tf/haejwo-be/blob/89a394d4045f8c1079738f19fe4c941f638f6215/tests/test_worker_queue_routing.py)

**개발 이력** [FE #16](https://github.com/clockout-tf/haejwo-fe/issues/16) · [BE #24](https://github.com/clockout-tf/haejwo-be/issues/24)

<a id="bl-016"></a>

### BL-016 | 팀 단어집 적용

**담당 팀** FE/BE

전사 시 명시한 팀의 단어집을 선택했다. 개인 업무에는 소속 팀의 단어집을 자동 적용하지 않았다.

**검증 근거** [AT-34](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L920)

**개발 이력** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19) · [BE #24](https://github.com/clockout-tf/haejwo-be/issues/24)

<a id="bl-017"></a>

### BL-017 | AI 보고서 초안 생성

**담당 팀** BE/FE

실제 계정으로 AI 보고서를 생성했다. 격리 시험에서 최초 초안의 작성 대상을 편집 가능한 필드로 제한하고 필수 자료 누락 시 생성을 차단했다.

**검증 근거** [AT-08](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L881) · [AT-60](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L959) · [AT-64](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L968)

**개발 이력** [DOCS #26](https://github.com/clockout-tf/haejwo-docs/issues/26) · [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17) · [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25) · [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-018"></a>

### BL-018 | AI 사용량 및 비용 관리

**담당 팀** BE/인프라/보안

비용 한도를 초과한 요청을 거부했다. 개인 예산과 회사 예산을 분리하고 여러 팀이 동시에 예약한 비용의 중복 정산을 막았다.

**검증 근거** [AT-08](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L881) · [AT-59](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L958)

**개발 이력** [DOCS #26](https://github.com/clockout-tf/haejwo-docs/issues/26) · [BE #259](https://github.com/clockout-tf/haejwo-be/issues/259) · [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17) · [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25) · [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-019"></a>

### BL-019 | 보고서 편집 및 버전 관리

**담당 팀** FE/BE

브라우저에서 수정한 내용을 저장하고 다시 조회했다. 편집 충돌을 감지하고 원본 버전을 비교했다.

**검증 근거** [AT-09](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L882) · [AT-10](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L883) · [AT-27](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L910)

**개발 이력** [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17) · [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22) · [BE #28](https://github.com/clockout-tf/haejwo-be/issues/28)

<a id="bl-020"></a>

### BL-020 | 독립 검토 및 승인

**담당 팀** BE/FE

닉네임으로 독립 검토자를 지정했다. 승인 후 권한 변경을 조회 결과에 반영했다. 민감 정보 경고 확인과 전달 실행을 구분했다.

**검증 근거** [AT-10](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L883) · [AT-11](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L889) · [AT-44](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L933) · [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962)

**개발 이력** [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17) · [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [FE #74](https://github.com/clockout-tf/haejwo-fe/issues/74) · [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27) · [BE #28](https://github.com/clockout-tf/haejwo-be/issues/28) · [BE #201](https://github.com/clockout-tf/haejwo-be/issues/201) · [DOCS #10](https://github.com/clockout-tf/haejwo-docs/issues/10)

<a id="bl-021"></a>

### BL-021 | 승인본 보호 및 수신자별 PDF 생성

**담당 팀** BE/FE/보안

수신자용 PDF에 선택한 그룹만 표시했다. 다운로드 사본에 사용자와 시각을 표시한 뒤 승인 원본의 해시를 확인했다. 경고 확인은 전달과 분리했다.

**검증 근거** [AT-12](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L890) · [AT-23](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L906) · [AT-24](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L907) · [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962)

**개발 이력** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [BE #26](https://github.com/clockout-tf/haejwo-be/issues/26) · [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27)

<a id="bl-022"></a>

### BL-022 | Gmail 보고서 전달

**담당 팀** BE/FE/보안

실제 Gmail 발송 요청이 접수됐다. 수신 시험에서 첨부 PDF를 열었다. 격리 시험에서 늦게 도착한 발송 접수 결과를 다시 대조했다. 경고 재검사 실패 시 발송을 차단했다.

**검증 근거** [AT-13](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L891) · [AT-23](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L906) · [AT-36](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L922) · [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962) · [발송 결과 대조](https://github.com/clockout-tf/haejwo-be/pull/227)

**개발 이력** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5) · [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27) · [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-023"></a>

### BL-023 | Google Drive 승인본 저장

**담당 팀** BE/FE/인프라

실제 Drive에 PDF, JSON과 서명 목록을 저장했다. 다시 읽은 PDF를 승인 원본과 대조하고 서명과 해시를 검증했다.

**검증 근거** [AT-14](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L892) · [AT-54](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L948) · [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962)

**개발 이력** [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5) · [BE #20](https://github.com/clockout-tf/haejwo-be/issues/20) · [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-024"></a>

### BL-024 | 수신 보고서 조회 및 확인

**담당 팀** FE/BE

격리 시험에서 참조자의 전체 보고서 접근을 차단했다. 가입 후 새로 전달된 보고서만 조회하고 수신을 확인했다.

**검증 근거** [AT-23](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L906) · [AT-36](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L922)

**개발 이력** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27)

## 증빙·알림·데이터 관리

<a id="bl-025"></a>

### BL-025 | 증빙 제출 및 독립 판정

**담당 팀** BE/FE/보안

격리 시험에서 전달 후 증빙 업무를 활성화했다. 담당자가 제출하고 독립 판정자가 최종 판정을 내렸다.

**검증 근거** [AT-18](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L896)

**개발 이력** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27)

<a id="bl-026"></a>

### BL-026 | 웹 알림 및 반복 주기 관리

**담당 팀** FE/BE

마감까지 남은 시간에 따라 알림 간격을 조정했다. 같은 예약 시각에는 알림을 한 번만 표시했다.

**검증 근거** [AT-19](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L897)

**개발 이력** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19) · [BE #29](https://github.com/clockout-tf/haejwo-be/issues/29) · [BE #30](https://github.com/clockout-tf/haejwo-be/issues/30)

<a id="bl-027"></a>

### BL-027 | Slack·Discord 외부 알림

**담당 팀** BE/FE/인프라/보안

실제 검토 요청의 알림을 Slack과 Discord에서 수신자가 확인했다.

**검증 근거** [AT-25](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L908)

**개발 이력** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19) · [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5) · [BE #30](https://github.com/clockout-tf/haejwo-be/issues/30)

<a id="bl-028"></a>

### BL-028 | 구성원 부재 관리

**담당 팀** BE/FE

팀 관리자가 부재를 등록·정정·삭제했다. 격리 DB에서 부재 시작과 복귀 정책을 확인했다.

**검증 근거** [AT-29](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L911) · [AT-47](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L936)

**개발 이력** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19) · [BE #29](https://github.com/clockout-tf/haejwo-be/issues/29) · [BE #30](https://github.com/clockout-tf/haejwo-be/issues/30)

<a id="bl-029"></a>

### BL-029 | 팀별 확인 기록 조회

**담당 팀** FE/BE/보안/기획

관리자가 담당 팀의 확인 기록과 활성 구성원 정보를 조회했다. 모의 API 화면 시험에서 업무 요청 ID 표시를 확인했다.

**검증 근거** [AT-26](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L909) · [AT-47](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L936)

**개발 이력** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19) · [BE #29](https://github.com/clockout-tf/haejwo-be/issues/29)

<a id="bl-030"></a>

### BL-030 | 백업 생성 및 무결성 검사

**담당 팀** BE/FE/보안

서명과 해시를 확인했다. 격리 시험에서 변조된 백업을 거부했다. 백업 중 권한이 바뀌면 최종 참조를 만들지 않고 임시 객체 삭제를 재시도했다.

**검증 근거** [AT-14](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L892) · [AT-16](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L894) · [AT-33](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L919) · [AT-62](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L961)

**개발 이력** [FE #3](https://github.com/clockout-tf/haejwo-fe/issues/3) · [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [BE #19](https://github.com/clockout-tf/haejwo-be/issues/19) · [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22) · [BE PR #271](https://github.com/clockout-tf/haejwo-be/pull/271)

<a id="bl-031"></a>

### BL-031 | 원본 비교 및 백업 복원

**담당 팀** BE/FE

원본 변경 영향을 비교했다. 격리 환경에서 합성 백업을 복원하고 기존 수신자가 승계되지 않음을 확인했다.

**검증 근거** [AT-04](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L877) · [AT-16](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L894) · [AT-27](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L910)

**개발 이력** [FE #3](https://github.com/clockout-tf/haejwo-fe/issues/3) · [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22)

<a id="bl-032"></a>

### BL-032 | 보존 만료 및 삭제 처리

**담당 팀** BE/FE/인프라

만료된 참조를 차단했다. 일부 파일 삭제가 실패한 뒤 재시작하면 남은 파일만 삭제했다.

**검증 근거** [AT-15](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L893) · [AT-17](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L895) · [AT-62](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L961)

**개발 이력** [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18) · [BE #3](https://github.com/clockout-tf/haejwo-be/issues/3) · [BE #19](https://github.com/clockout-tf/haejwo-be/issues/19)

<a id="bl-033"></a>

### BL-033 | 삭제 영향 확인 및 회원 탈퇴

**담당 팀** BE/FE/보안

삭제 미리보기 대상이 바뀌면 이전 응답을 폐기했다. 마지막 관리자의 팀별 선택을 확인하고 탈퇴 처리 중 다른 사용자 자료를 보존했다.

**검증 근거** [AT-20](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L898) · [AT-31](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L918) · [AT-39](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L925)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15) · [BE #3](https://github.com/clockout-tf/haejwo-be/issues/3) · [BE #4](https://github.com/clockout-tf/haejwo-be/issues/4) · [BE #19](https://github.com/clockout-tf/haejwo-be/issues/19)

## 시스템·보안·서비스 운영

<a id="bl-034"></a>

### BL-034 | API 계약 및 데이터 무결성 검증

**담당 팀** BE/FE/보안

API 응답의 팀 수와 버전 정보를 확인했다. 동일 버전의 동시 요청을 한 번만 반영하고 입력 열이나 권한이 유효하지 않으면 변경을 거부했다.

- `projection=history`를 지정한 경우 열람이 허용된 보고서에만 `history_summary`가 포함되고, 생략하면 기존 응답 형식을 유지하는지 검사했다. 관련 테스트 67건과 OpenAPI 검증이 통과했다. [BE #412](https://github.com/clockout-tf/haejwo-be/pull/412)

**검증 근거** [AT-03](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L876) · [AT-10](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L883) · [AT-38](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L924) · [AT-55](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L949) · [AT-66](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L970)

**개발 이력** [FE #1](https://github.com/clockout-tf/haejwo-fe/issues/1) · [FE #4](https://github.com/clockout-tf/haejwo-fe/issues/4) · [FE #21](https://github.com/clockout-tf/haejwo-fe/issues/21) · [BE #1](https://github.com/clockout-tf/haejwo-be/issues/1) · [BE #2](https://github.com/clockout-tf/haejwo-be/issues/2) · [BE #9](https://github.com/clockout-tf/haejwo-be/issues/9) · [BE #10](https://github.com/clockout-tf/haejwo-be/issues/10) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32)

<a id="bl-035"></a>

### BL-035 | 비동기 작업 및 장애 재처리

**담당 팀** BE/인프라

Worker 재시작 후 미확정 AI 예약을 복구했다. Redis가 작업을 재전달해도 외부 작업을 반복하지 않았다. 경고 확인 후 같은 대기 작업을 재개했다.

**검증 근거** [AT-05](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L878) · [AT-30](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L912) · [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962) · [재시작 시험](https://github.com/clockout-tf/haejwo-be/blob/89a394d4045f8c1079738f19fe4c941f638f6215/tests/test_celery_worker_restart.py)

**개발 이력** [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22) · [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5) · [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6) · [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34)

<a id="bl-036"></a>

### BL-036 | SSE 연결 및 세션 상태 동기화

**담당 팀** FE/BE

스트림 오류가 발생하면 REST 인증 복구 후에만 다시 연결했다. 세션 종료 중 도착한 응답은 재연결을 예약하지 않았다.

- 로컬 API·Chromium에 80ms 지연을 추가하고 메뉴를 24회 이동했다. 세션 단위 연결을 적용한 뒤 SSE 연결은 16회에서 1회로, HTTP 429는 10회에서 0회로 줄었다. 별도 주소 직접 진입 시험에서는 63회 중 46회에 연결 제한이 발생했다. [FE #265](https://github.com/clockout-tf/haejwo-fe/pull/265)

**검증 근거** [세션 시험](https://github.com/clockout-tf/haejwo-fe/blob/2d7d5393a0189f1cad87bec2cf9fa823dc5b1731/apps/user/tests/session-events.test.ts) · [사용자 앱 CI](https://github.com/clockout-tf/haejwo-fe/actions/runs/50724527830/job/156524168556)

**개발 이력** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14) · [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32) · [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34) · [BE #112](https://github.com/clockout-tf/haejwo-be/issues/112)

<a id="bl-037"></a>

### BL-037 | 사용자·운영자 앱 격리 및 CI 검증

**담당 팀** BE/FE/인프라

두 앱을 각각 빌드하고 실행했다. 상대 앱의 파일이 실행 이미지에 포함되지 않았음을 확인했다. BE 격리 회귀 1,098건과 검색 시험 1건이 통과했다.

- 회원·운영자 앱의 Zod 폼 검증에서 동적 코드 생성을 껐다. 회원 364건·운영자 59건과 양쪽 타입 검사가 통과했다. [DEV CSP 강제 전환 PR](https://github.com/clockout-tf/haejwo-infra/pull/72)은 열려 있으며 [로그인 화면 재검증](https://github.com/clockout-tf/haejwo-infra/issues/5#issuecomment-7993254339)이 남아 있다. [FE #260](https://github.com/clockout-tf/haejwo-fe/pull/260)
- DEV 회원 FE는 최신 main 커밋의 필수 검사 4개, 화면 변경 여부, 직전 배포 성공과 API 계약 일치를 확인한 뒤 자동 배포하도록 구성했다. 스크립트 시험 14건과 앱 격리 검사가 통과했다. 해당 시험은 실제 배포 결과와 구분한다. [FE #262](https://github.com/clockout-tf/haejwo-fe/pull/262) [FE #267](https://github.com/clockout-tf/haejwo-fe/pull/267)

**검증 근거** [AT-22](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L905) · [BE 회귀](https://github.com/clockout-tf/haejwo-be/actions/runs/50597184192/job/156123831574)

**개발 이력** [FE #2](https://github.com/clockout-tf/haejwo-fe/issues/2) · [FE #21](https://github.com/clockout-tf/haejwo-fe/issues/21) · [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22) · [BE #17](https://github.com/clockout-tf/haejwo-be/issues/17) · [BE #18](https://github.com/clockout-tf/haejwo-be/issues/18) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32) · [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34)

<a id="bl-038"></a>

### BL-038 | 컨테이너 이미지 및 클러스터 구성 검증

**담당 팀** 인프라/BE/FE

BE CI에서 CPU API 이미지를 빌드하고 API와 STT 이미지를 발행했다. 클러스터에서는 워커 재기동 전후에 저장소 상태를 확인했다.

- DEV와 PROD의 네트워크·클러스터·DB·업무 저장소를 분리하고 PROD 전용 IAM 역할을 정의했다. Terraform 검증과 Kustomize 렌더링을 확인했다. 실제 권한 적용과 데이터 전환은 별도 확인한다. [INFRA #43](https://github.com/clockout-tf/haejwo-infra/pull/43) [INFRA #45](https://github.com/clockout-tf/haejwo-infra/pull/45) [INFRA #55](https://github.com/clockout-tf/haejwo-infra/pull/55) [INFRA #56](https://github.com/clockout-tf/haejwo-infra/pull/56)
- DEV 회원 API와 Worker의 Argo CD 자동 동기화를 활성화했다. 의존성·DB 버전·API 계약을 검사하고 API 교체 후 Worker를 교체한다. 활성화 직후 두 앱의 Synced / Healthy 상태를 확인했다. [INFRA #68](https://github.com/clockout-tf/haejwo-infra/pull/68) [INFRA #71](https://github.com/clockout-tf/haejwo-infra/pull/71)
- API·STT 이미지 빌드에 `INSTALL_OBSERVABILITY=1`을 적용했다. API와 Worker 4종에 OTLP 전송 주소를 설정했다. [BE #408](https://github.com/clockout-tf/haejwo-be/pull/408) [INFRA #64](https://github.com/clockout-tf/haejwo-infra/pull/64)
- [DEV 수집 기록](https://github.com/clockout-tf/haejwo-infra/issues/57#issuecomment-7983250304)에서 BE `07c9ace`의 API·일반·제어 Worker 지표를 프로세스별로 확인했다. 거절 요청 10건은 인증 필요 9건과 자원 없음 1건으로 일치했다. 5xx·P50·P95·작업별 대기열 조회도 확인했다. 보고서·전사 작업 지표, Worker 중단·복귀와 수신기 장애 시험은 남아 있다.
- Alertmanager 운영 경보 6종의 전달·제외 규칙과 발생·복구 문안을 시험했다. 실제 채널 수신은 추가 확인이 필요하다. Argo CD 배포 실패·재실패·비교 오류의 Discord 수신은 확인했다. [INFRA #69](https://github.com/clockout-tf/haejwo-infra/pull/69) [INFRA #70](https://github.com/clockout-tf/haejwo-infra/pull/70) [INFRA #71](https://github.com/clockout-tf/haejwo-infra/pull/71)

**검증 근거** [AT-22](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L905) · [AT-33](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L919) · [이미지 발행](https://github.com/clockout-tf/haejwo-be/actions/runs/50599609292)

**개발 이력** [FE #4](https://github.com/clockout-tf/haejwo-fe/issues/4) · [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6) · [BE #33](https://github.com/clockout-tf/haejwo-be/issues/33)

<a id="bl-039"></a>

### BL-039 | 클러스터 재기동 및 데이터 보존 확인

**담당 팀** 인프라/BE

워커 수를 1대에서 0대로 줄였다가 다시 1대로 복구한 뒤 Elasticsearch 영구 볼륨 보존을 확인했다.

- DEV 시험용 GPU에 온디맨드 T4 선택지를 추가하고 EXAONE 서버를 StatefulSet으로 구성했다. 노드 교체 후 실제 추론 복구 시간과 [문맥 가드의 BE 연동](https://github.com/clockout-tf/haejwo-sec/issues/8)은 별도로 검증한다. [INFRA #58](https://github.com/clockout-tf/haejwo-infra/pull/58)

**검증 근거** [AT-33](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L919)

**개발 이력** [FE #23](https://github.com/clockout-tf/haejwo-fe/issues/23) · [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6) · [BE #33](https://github.com/clockout-tf/haejwo-be/issues/33) · [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34)

<a id="bl-040"></a>

### BL-040 | 접근 제어 및 보안 정책 검증

**담당 팀** 보안/BE/FE/인프라

운영 권한 회수 후 캐시를 비웠다. 격리 시험에서 기밀 정책에 따라 외부 AI 호출, 단일 열람 우회와 외부 전달을 차단했다.

- [DEV Grafana 보안 화면](https://github.com/clockout-tf/haejwo-infra/issues/7#issuecomment-7983613645)에서 등급·오류 코드별 차단과 WAF 차단을 구분했다. 정상 404와 구별하기 어려운 `RESOURCE_NOT_FOUND`는 제외했다. Worker 지표에는 `error_code`가 없어 민감정보 차단과 발송 보류의 원인별 구분은 남아 있다. [INFRA #65](https://github.com/clockout-tf/haejwo-infra/pull/65) [INFRA #67](https://github.com/clockout-tf/haejwo-infra/pull/67)

**검증 근거** [AT-11](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L889) · [AT-37](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L923) · [AT-49](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L943) · [AT-52](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L946) · [AT-54](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L948) · [AT-56](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L950)

**개발 이력** [FE #4](https://github.com/clockout-tf/haejwo-fe/issues/4) · [FE #13](https://github.com/clockout-tf/haejwo-fe/issues/13) · [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22) · [BE #8](https://github.com/clockout-tf/haejwo-be/issues/8) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32) · [BE #33](https://github.com/clockout-tf/haejwo-be/issues/33)

<a id="bl-041"></a>

### BL-041 | 실제 외부 서비스 연동 검증

**담당 팀** 전 팀/QA

실제 Google 로그인과 Drive 수집·저장, Gmail 첨부 열람, Slack·Discord 수신, AI 보고서 생성을 확인했다. STT는 별도 로컬 환경에서 실제 모델로 시험했다.

**검증 근거** [AT-01](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L874) · [AT-07](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L880) · [AT-08](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L881) · [AT-13](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L891) · [AT-14](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L892) · [AT-25](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L908) · [실제 로그인](https://github.com/clockout-tf/haejwo-be/issues/251#issuecomment-7859305694)

**개발 이력** [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32) · [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34) · [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35) · [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-043"></a>

### BL-043 | 서비스 운영 및 팀 관리

**담당 팀** FE/BE/보안

전체 팀 수와 저장량을 구분해 표시했다. 팀원 등록 요청에 버전을 포함했고 활성 구성원 연락처 조회와 운영 권한 회수 시 캐시 정리를 확인했다.

- 회사 관리자 목록의 페이지당 최대 1,000명 조회, 잘못된 커서·상한 초과 거부와 권한 검사를 확인했다. 회원 앱은 같은 커서가 반복되면 추가 조회를 중단하고 재조회를 안내한다. 팀별 조회 한도는 유지했다. [BE #412](https://github.com/clockout-tf/haejwo-be/pull/412) [FE #263](https://github.com/clockout-tf/haejwo-fe/pull/263)

**검증 근거** [AT-37](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L923) · [AT-38](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L924) · [AT-39](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L925) · [AT-40](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L926) · [AT-47](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L936)

**개발 이력** [BE PR #157](https://github.com/clockout-tf/haejwo-be/pull/157) · [BE #130](https://github.com/clockout-tf/haejwo-be/issues/130) · [FE #5](https://github.com/clockout-tf/haejwo-fe/issues/5) · [FE #6](https://github.com/clockout-tf/haejwo-fe/issues/6) · [FE #8](https://github.com/clockout-tf/haejwo-fe/issues/8) · [FE #9](https://github.com/clockout-tf/haejwo-fe/issues/9) · [BE #11](https://github.com/clockout-tf/haejwo-be/issues/11) · [BE #12](https://github.com/clockout-tf/haejwo-be/issues/12) · [BE #13](https://github.com/clockout-tf/haejwo-be/issues/13) · [BE #15](https://github.com/clockout-tf/haejwo-be/issues/15) · [BE #16](https://github.com/clockout-tf/haejwo-be/issues/16) · [BE #111](https://github.com/clockout-tf/haejwo-be/issues/111)

<a id="bl-045"></a>

### BL-045 | 고객 문의 및 운영자 답변

**담당 팀** FE/BE/인프라

일반 문의와 팀 생성 신청을 구분했다. 문의 답변을 등록한 뒤 Worker가 보낸 메일을 실제 Gmail API가 접수했다.

**검증 근거** [AT-43](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L932)

**개발 이력** [BE PR #143](https://github.com/clockout-tf/haejwo-be/pull/143) · [FE #7](https://github.com/clockout-tf/haejwo-fe/issues/7) · [FE #11](https://github.com/clockout-tf/haejwo-fe/issues/11) · [BE #14](https://github.com/clockout-tf/haejwo-be/issues/14) · [BE #135](https://github.com/clockout-tf/haejwo-be/issues/135)

<a id="bl-047"></a>

### BL-047 | 문서 기밀 등급 및 접근 제어

**담당 팀** 기획/Docs/FE/BE/인프라/보안

기밀 등급의 지정·상속·독립 승인과 본인 확인을 구분했다. 정책 변경 후 파생물을 재평가하고 결과 저장 전 권한을 재검사했다. 시험 시각을 기준으로 감사 기록의 180일 보존 조건을 확인했다.

**검증 근거** [AT-48](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L942) · [AT-49](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L943) · [AT-50](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L944) · [AT-51](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L945) · [AT-52](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L946) · [AT-53](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L947) · [AT-54](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L948) · [AT-55](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L949) · [AT-56](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L950) · [AT-57](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L951) · [AT-58](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L957) · [AT-61](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L960) · [AT-62](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L961) · [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962) · [AT-67](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L971)

**개발 이력** [DOCS #25](https://github.com/clockout-tf/haejwo-docs/issues/25) · [BE #248](https://github.com/clockout-tf/haejwo-be/issues/248) · [FE PR #111](https://github.com/clockout-tf/haejwo-fe/pull/111)

## 기존 계획과 검증 범위

기존 세부 작업 112개의 [수용 기준과 체크리스트](https://github.com/clockout-tf/haejwo-docs/blob/40cfaca89b3d04ee3b59a91dfad195b325061692/backlog.md#작업별-수용-기준-및-이슈-연결)를 보존했다. 다음 세 작업은 직접적인 완료 증빙이 부족해 수행 결과에서 제외했다. 기존 ID는 재사용하지 않는다.

<a id="bl-042"></a>

- [BL-042 실사용 출시 정책·인사평가/외부 데이터 정책 검토](https://github.com/clockout-tf/haejwo-docs/blob/40cfaca89b3d04ee3b59a91dfad195b325061692/backlog.md#bl-042) · [FE #10](https://github.com/clockout-tf/haejwo-fe/issues/10)

<a id="bl-044"></a>

- [BL-044 API 상한·비용·실제 운영 부하 2차 검토](https://github.com/clockout-tf/haejwo-docs/blob/40cfaca89b3d04ee3b59a91dfad195b325061692/backlog.md#bl-044) · [BE #1](https://github.com/clockout-tf/haejwo-be/issues/1) · [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6) · [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25) · [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32) · [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-046"></a>

- [BL-046 FE/BE 작업 지침·컨벤션 현행성 검토](https://github.com/clockout-tf/haejwo-docs/blob/40cfaca89b3d04ee3b59a91dfad195b325061692/backlog.md#bl-046)

## 3일 스프린트 계획

[2026-11-30 기준 원래 일정](https://github.com/clockout-tf/haejwo-docs/blob/40cfaca89b3d04ee3b59a91dfad195b325061692/backlog.md#3일-스프린트-계획)을 이력으로 보존한다. 아래 일정은 당시 계획이며 실제 완료일과 시험 범위는 각 작업의 근거에서 확인한다.

| 스프린트 | 날짜 | 핵심 작업 |
|---|---|---|
| S1 | 11/30~12/02 | 기준선·인증·양식·공통 계약·통합 실행·상한 검토 시작 |
| S2 | 12/03~12/05 | 메인·설정·온보딩·입력·운영 권한·인프라·위협 모델 |
| S3 | 12/06~12/08 | 자료/녹음·입력 게이트·운영 팀 API |
| S4 | 12/09~12/11 | STT/AI·일정·편집·백업·Job/SSE·사용량/부하 |
| S5 | 12/12~12/14 | 승인·전달·저장·복원·운영 UI·배포/관측 |
| S6 | 12/15~12/17 | 증빙·알림·삭제·운영 권한/감사 |
| S7 | 12/18~12/20 | 외부 연동·복구·보안 재검증 |
| S8 | 12/21~12/23 | 초기 인수 조건 통합 시험·결함 수정 |
| S9 | 12/24~12/26 | 회귀·시연·평가 준비 |
| 버퍼 | 12/27~12/28 | 변경 동결·최종 평가 |


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 3.8 | 2026-12-24 | 작업 12개에 조회·양식·전사·세션·배포·관측 관련 변경 20건을 반영하고 인수 근거를 상세 기능 v3.29에 연결 |
| 3.7 | 2026-12-21 | 검증된 작업 44개와 인수 결과 63개를 연결하고 기존 세부 계획과 일정을 분리 |
| 3.6 | 2026-12-19 | BL-007에 회사별 개인 PC 출처·기밀 기본값·미확정 문서 AT-67 구현·검증 연결 |
| 3.5 | 2026-12-18 | 화면 개인화 테마 수를 FE 코드(10종)에 맞춰 정정 |
| 3.4 | 2026-12-18 | 입력 역할 필수 정책·업무키 중복 제거·회차 snapshot·Q5/Q6 인수 연결 추가 |
| 3.3 | 2026-12-17 | BL-030 내부 S3 임시 백업 경계·AT-62·PR #271 검증 기준 연결 |
| 3.2 | 2026-12-17 | BL-047에 서버 판정 can_decide 및 AT-61 연결 |
| 3.1 | 2026-12-17 | 회사 AI 공용 예산과 flow_v2 최초 초안 수용 기준 연결 |
| 3.0 | 2026-12-17 | 개인 전용 owner 확인·맥락 판정 정책과 AT-58 추적 추가 |
| 2.9 | 2026-12-16 | BL-047 기밀 등급·정책 전파·승인·보안 재검증 작업 추가 |
| 2.8 | 2026-12-03 | 프런트 개편과 닉네임·개인 양식·고객 지원 착수 범위 반영 |
| 2.7 | 2026-12-02 | BL-006에 기본·추가 공용 양식의 등록·생성·출력, 개인 소유 격리 검증 및 BE #87 연결 |
| 2.6 | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신 |
| 2.5 | 2026-12-01 | 개인 AI 사용량·팀 저장량 계약 분리 및 USD 표시 |
| 2.4 | 2026-11-30 | pdfplumber 추출 및 별도 검증 범위를 백로그에 연결 |
| 2.3 | 2026-11-30 | FE/BE dev 루트의 AGENTS.md·CONVENTIONS.md 현황을 반영하고 BL-046을 현행성 검토로 조정 |
| 2.2 | 2026-11-30 | FE/BE 코딩 컨벤션 파일 복구 작업과 확인 범위 추가 |
| 2.1 | 2026-11-30 | 마지막 관리자 탈퇴·팀 삭제와 소속 조회 인수 작업 연결 |
| 2.0 | 2026-11-30 | 기존 BL-001~042 유지·정리; 운영/상한/후속 확장 추가; GitHub 이슈 연결 |
| 1.0 | 2026-11-30 | 직전 기준선 |
