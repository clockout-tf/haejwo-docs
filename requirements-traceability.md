# 요구사항 및 운영 백로그 연결

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.13 |
| 갱신일 | 2026-12-19 |
| 책임 | 요구사항·인수 조건·작업 및 합반 목표/인계 증빙의 설계 부합 여부 |
| 기준 | [상세 기능 명세](feature-specification.md), [유스케이스](use-cases.md), [시스템 구조](system-architecture.md), [API](api.md), [ERD](erd.md), [OpenAPI](openapi.yaml), [ADR-029](adr/ADR-029.md), [개발 백로그](backlog.md) |
| 상태 | 현행 설계 기준 |

---

[유스케이스 추적표](use-cases.md#4-요구사항-및-인수-테스트-연결표)가 기존 F/BR/UC와 AT의 기준 연결이다. 작업 상세·이슈는 [Backlog](backlog.md)를 참조한다.

## 운영 요구사항 연결

| 요구 | UC | AT | 작업 | FE | BE |
|---|---|---|---|---|---|
| OPS-01 | UC-07-01 | AT-37 | [BL-043](backlog.md#bl-043) | [#5](https://github.com/clockout-tf/haejwo-fe/issues/5) | [#11](https://github.com/clockout-tf/haejwo-be/issues/11) |
| OPS-02 | UC-07-02 | AT-38 | [BL-043](backlog.md#bl-043) | [#5](https://github.com/clockout-tf/haejwo-fe/issues/5) | [#12](https://github.com/clockout-tf/haejwo-be/issues/12) |
| OPS-03 | UC-07-03 | AT-38/39 | [BL-033](backlog.md#bl-033), [BL-043](backlog.md#bl-043) | [#6](https://github.com/clockout-tf/haejwo-fe/issues/6) | [#12](https://github.com/clockout-tf/haejwo-be/issues/12) |
| OPS-04 | UC-07-04 | AT-40 | [BL-043](backlog.md#bl-043) | [#8](https://github.com/clockout-tf/haejwo-fe/issues/8) | [#13](https://github.com/clockout-tf/haejwo-be/issues/13) |
| OPS-05 | UC-07-05 | AT-40 | [BL-032](backlog.md#bl-032), [BL-043](backlog.md#bl-043) | [#9](https://github.com/clockout-tf/haejwo-fe/issues/9) | [#15](https://github.com/clockout-tf/haejwo-be/issues/15) |
| OPS-06 | UC-07-06 | AT-41 | [BL-043](backlog.md#bl-043) | [#5](https://github.com/clockout-tf/haejwo-fe/issues/5) | [#16](https://github.com/clockout-tf/haejwo-be/issues/16) |
| OPS-07 | UC-07-07 | AT-42 | [BL-042](backlog.md#bl-042) | [#10](https://github.com/clockout-tf/haejwo-fe/issues/10) | 공개 정적 화면 |
| OPS-07 고객 문의 | UC-07-08 | AT-43 | [BL-045](backlog.md#bl-045) | [#11](https://github.com/clockout-tf/haejwo-fe/issues/11) | [#135](https://github.com/clockout-tf/haejwo-be/issues/135) |
| 검토자 닉네임 | UC-00-05, UC-04-10 | AT-44 | [BL-003](backlog.md#bl-003) | [#29](https://github.com/clockout-tf/haejwo-fe/issues/29) | [#136](https://github.com/clockout-tf/haejwo-be/issues/136) |
| 개인 양식 | UC-01-01 | AT-45 | [BL-006](backlog.md#bl-006) | [#29](https://github.com/clockout-tf/haejwo-fe/issues/29) | [#134](https://github.com/clockout-tf/haejwo-be/issues/134) |
| 화면 개인화 | UC-00-03 | AT-46 | [BL-003](backlog.md#bl-003) | [#29](https://github.com/clockout-tf/haejwo-fe/issues/29) | 브라우저 저장 |
| 팀원 부재 조회 | UC-05-11 | AT-47 | [BL-028](backlog.md#bl-028) | [#29](https://github.com/clockout-tf/haejwo-fe/issues/29) | [#133](https://github.com/clockout-tf/haejwo-be/issues/133) |

## 기밀 등급 요구사항 연결

| 요구사항 | UC | AT | BL | 설계 기준 |
|---|---|---|---|---|
| 문서 기밀 등급 L1~L3·최초 지정·기존 자료 이행 | UC-08-01/02 | AT-48, AT-56, AT-58 | [BL-047](backlog.md#bl-047) | [기능 명세 3.2.1](feature-specification.md#321-문서-기밀-등급), [BR-25~37](use-cases.md#br-2537-문서-기밀-등급전달-보호-규칙) |
| L2 외부 AI·전달·VUL-01 | UC-08-02/07 | AT-49, AT-54 | [BL-047](backlog.md#bl-047) | [기능 명세 3.2.1](feature-specification.md#321-문서-기밀-등급), [보안 관제](산출물/haejwo-security.md) |
| 등급 상향·하향·owner 확인·단일 열람 승인 | UC-08-03~06 | AT-51/52/55/58 | [BL-047](backlog.md#bl-047) | [상태 전이](state-machine.md#13-문서-기밀-등급과-정책-승인), [API](api.md#310-문서-기밀-등급) |
| 보고서 완료와 등급 변경 분리·개인/팀/회사 맥락 판정 | UC-08-04/05, UC-01-01 | AT-35, AT-58 | [BL-047](backlog.md#bl-047) | [ADR-028](adr/ADR-028.md), [소유권 기준](reporting-ownership.md#개인-전용-자료의-기밀-등급-판정) |
| 등급 상속·파생물·최신 정책 재평가 | UC-08-07 | AT-50/53/57 | [BL-047](backlog.md#bl-047) | [시스템 구조](system-architecture.md), [ERD](erd.md#14-문서-기밀-등급-정책-데이터) |
| 등급 요청의 호출자별 결정 가능 표시·결정 시 재인가 | UC-08-06 | AT-61 | [BL-047](backlog.md#bl-047) | [BR-35](use-cases.md#br-2537-문서-기밀-등급전달-보호-규칙), [API](api.md#310-문서-기밀-등급), [OpenAPI](openapi.yaml) |
| 복구용 백업 내부 S3 임시 객체·최종 재인가·삭제 재처리 | UC-06-01, UC-08-07 | AT-62 | [BL-030](backlog.md#bl-030), [BL-032](backlog.md#bl-032) | [BR-17/36](use-cases.md#br-17-백업과-복원), [상태 전이 §9](state-machine.md#9-백업만료삭제연동), [BE PR #271](https://github.com/clockout-tf/haejwo-be/pull/271) |
| 보고서 민감 WARN 확인·승인 후 전달 대기/재개 | UC-04-11/13, UC-04-16~19 | AT-63 | — | [BR-37](use-cases.md#br-2537-문서-기밀-등급전달-보호-규칙), [기능 명세 7.2.1](feature-specification.md#721-민감-warn-확인-및-전달-대기), [API](api.md#op-acknowledgeSensitiveWarnings), [OpenAPI](openapi.yaml), [ERD](erd.md#table-report_warning_acknowledgements), [BE #265](https://github.com/clockout-tf/haejwo-be/issues/265) |

## 회사 AI 예산·최초 초안 추가 인수 연결

| 계약 | UC | AT | BL | 설계·이슈 기준 |
|---|---|---|---|---|
| 개인/회사 owner별 AI 비용 귀속, 회사 UTC 일·월 한도 예약·정산·unknown 및 회사 전체 조회 | UC-02-02/03, UC-03-01/03, UC-04-01/02 | AT-59 | [BL-018](backlog.md#bl-018) | [ADR-029](adr/ADR-029.md), [API](api.md#op-getCompanyUsage), [BE #259](https://github.com/clockout-tf/haejwo-be/issues/259), [Docs #26](https://github.com/clockout-tf/haejwo-docs/issues/26) |
| 공용·자사 flow_v2 최초 초안의 편집 가능 영역 전체와 계산값·근거 보호 | UC-02-02/03, UC-03-01/03 | AT-60 | [BL-006](backlog.md#bl-006), [BL-017](backlog.md#bl-017) | [ADR-029](adr/ADR-029.md), [보고서 인터페이스](reporting-interfaces.md) |

## 인수 조건과 작업 연결

[BL-006](backlog.md#bl-006)은 기본 양식 4종의 버전 고정·본문 생성·대상별 PDF·예약 회차 및 개인 파일 삭제 경계를 다룬다. 다섯 번째 공용 양식의 등록·출력과 개인 양식 등록·소유권·원본 삭제를 검증한다. 격리 저장소와 실제 S3에서 수행한 결과는 [BE #87](https://github.com/clockout-tf/haejwo-be/issues/87)과 [BE #134](https://github.com/clockout-tf/haejwo-be/issues/134)에서 구분한다.

| 인수 ID | BL 작업 |
|---|---|
| AT-01 | [BL-006](backlog.md#bl-006), [BL-007](backlog.md#bl-007), [BL-008](backlog.md#bl-008), [BL-009](backlog.md#bl-009), [BL-010](backlog.md#bl-010), [BL-012](backlog.md#bl-012), [BL-014](backlog.md#bl-014), [BL-017](backlog.md#bl-017) |
| AT-02 | [BL-008](backlog.md#bl-008), [BL-009](backlog.md#bl-009) |
| AT-03 | [BL-008](backlog.md#bl-008), [BL-010](backlog.md#bl-010), [BL-011](backlog.md#bl-011), [BL-034](backlog.md#bl-034) |
| AT-04 | [BL-008](backlog.md#bl-008), [BL-009](backlog.md#bl-009), [BL-011](backlog.md#bl-011) |
| AT-05 | [BL-004](backlog.md#bl-004), [BL-007](backlog.md#bl-007), [BL-013](backlog.md#bl-013), [BL-035](backlog.md#bl-035) |
| AT-06 | [BL-007](backlog.md#bl-007), [BL-008](backlog.md#bl-008), [BL-009](backlog.md#bl-009), [BL-010](backlog.md#bl-010), [BL-012](backlog.md#bl-012), [BL-017](backlog.md#bl-017), [BL-035](backlog.md#bl-035) |
| AT-07 | [BL-014](backlog.md#bl-014), [BL-015](backlog.md#bl-015) |
| AT-08 | [BL-006](backlog.md#bl-006), [BL-012](backlog.md#bl-012), [BL-015](backlog.md#bl-015), [BL-017](backlog.md#bl-017), [BL-018](backlog.md#bl-018), [BL-034](backlog.md#bl-034), [BL-040](backlog.md#bl-040), [BL-044](backlog.md#bl-044) |
| AT-09 | [BL-004](backlog.md#bl-004), [BL-019](backlog.md#bl-019), [BL-031](backlog.md#bl-031) |
| AT-10 | [BL-019](backlog.md#bl-019), [BL-020](backlog.md#bl-020), [BL-034](backlog.md#bl-034) |
| AT-11 | [BL-002](backlog.md#bl-002), [BL-003](backlog.md#bl-003), [BL-020](backlog.md#bl-020), [BL-021](backlog.md#bl-021), [BL-024](backlog.md#bl-024), [BL-033](backlog.md#bl-033), [BL-034](backlog.md#bl-034), [BL-040](backlog.md#bl-040) |
| AT-12 | [BL-006](backlog.md#bl-006), [BL-020](backlog.md#bl-020), [BL-021](backlog.md#bl-021), [BL-022](backlog.md#bl-022), [BL-034](backlog.md#bl-034), [BL-040](backlog.md#bl-040) |
| AT-13 | [BL-022](backlog.md#bl-022), [BL-035](backlog.md#bl-035) |
| AT-14 | [BL-009](backlog.md#bl-009), [BL-023](backlog.md#bl-023), [BL-030](backlog.md#bl-030), [BL-035](backlog.md#bl-035) |
| AT-15 | [BL-030](backlog.md#bl-030), [BL-032](backlog.md#bl-032) |
| AT-16 | [BL-023](backlog.md#bl-023), [BL-030](backlog.md#bl-030), [BL-031](backlog.md#bl-031) |
| AT-17 | [BL-011](backlog.md#bl-011), [BL-031](backlog.md#bl-031), [BL-032](backlog.md#bl-032), [BL-033](backlog.md#bl-033) |
| AT-18 | [BL-024](backlog.md#bl-024), [BL-025](backlog.md#bl-025) |
| AT-19 | [BL-004](backlog.md#bl-004), [BL-026](backlog.md#bl-026), [BL-027](backlog.md#bl-027), [BL-036](backlog.md#bl-036) |
| AT-20 | [BL-002](backlog.md#bl-002), [BL-004](backlog.md#bl-004), [BL-032](backlog.md#bl-032), [BL-033](backlog.md#bl-033), [BL-040](backlog.md#bl-040), [BL-043](backlog.md#bl-043) |
| AT-21 | [BL-005](backlog.md#bl-005) |
| AT-22 | [BL-001](backlog.md#bl-001), [BL-002](backlog.md#bl-002), [BL-018](backlog.md#bl-018), [BL-023](backlog.md#bl-023), [BL-034](backlog.md#bl-034), [BL-035](backlog.md#bl-035), [BL-036](backlog.md#bl-036), [BL-037](backlog.md#bl-037), [BL-038](backlog.md#bl-038), [BL-039](backlog.md#bl-039), [BL-040](backlog.md#bl-040), [BL-044](backlog.md#bl-044) |
| AT-23 | [BL-021](backlog.md#bl-021), [BL-022](backlog.md#bl-022), [BL-034](backlog.md#bl-034), [BL-040](backlog.md#bl-040) |
| AT-24 | [BL-021](backlog.md#bl-021), [BL-022](backlog.md#bl-022) |
| AT-25 | [BL-026](backlog.md#bl-026), [BL-027](backlog.md#bl-027) |
| AT-26 | [BL-026](backlog.md#bl-026), [BL-027](backlog.md#bl-027), [BL-029](backlog.md#bl-029), [BL-042](backlog.md#bl-042) |
| AT-27 | [BL-011](backlog.md#bl-011), [BL-019](backlog.md#bl-019), [BL-031](backlog.md#bl-031) |
| AT-28 | [BL-026](backlog.md#bl-026), [BL-028](backlog.md#bl-028) |
| AT-29 | [BL-004](backlog.md#bl-004), [BL-026](backlog.md#bl-026), [BL-028](backlog.md#bl-028) |
| AT-30 | [BL-006](backlog.md#bl-006), [BL-013](backlog.md#bl-013), [BL-020](backlog.md#bl-020), [BL-035](backlog.md#bl-035) |
| AT-31 | [BL-004](backlog.md#bl-004), [BL-033](backlog.md#bl-033) |
| AT-32 | [BL-028](backlog.md#bl-028), [BL-029](backlog.md#bl-029), [BL-042](backlog.md#bl-042) |
| AT-33 | [BL-006](backlog.md#bl-006), [BL-030](backlog.md#bl-030), [BL-032](backlog.md#bl-032), [BL-033](backlog.md#bl-033), [BL-035](backlog.md#bl-035), [BL-038](backlog.md#bl-038), [BL-039](backlog.md#bl-039), [BL-040](backlog.md#bl-040), [BL-042](backlog.md#bl-042), [BL-043](backlog.md#bl-043) |
| AT-34 | [BL-015](backlog.md#bl-015), [BL-016](backlog.md#bl-016) |
| AT-35 | [BL-002](backlog.md#bl-002), [BL-003](backlog.md#bl-003), [BL-006](backlog.md#bl-006), [BL-007](backlog.md#bl-007), [BL-016](backlog.md#bl-016), [BL-020](backlog.md#bl-020), [BL-024](backlog.md#bl-024), [BL-025](backlog.md#bl-025), [BL-034](backlog.md#bl-034), [BL-036](backlog.md#bl-036) |
| AT-36 | [BL-002](backlog.md#bl-002), [BL-024](backlog.md#bl-024), [BL-025](backlog.md#bl-025) |
| AT-37 | [BL-043](backlog.md#bl-043) |
| AT-38 | [BL-033](backlog.md#bl-033), [BL-043](backlog.md#bl-043) |
| AT-39 | [BL-032](backlog.md#bl-032), [BL-033](backlog.md#bl-033), [BL-043](backlog.md#bl-043) |
| AT-40 | [BL-032](backlog.md#bl-032), [BL-043](backlog.md#bl-043), [BL-044](backlog.md#bl-044) |
| AT-41 | [BL-043](backlog.md#bl-043) |
| AT-42 | [BL-042](backlog.md#bl-042) |
| AT-48 | [BL-047](backlog.md#bl-047) |
| AT-49 | [BL-047](backlog.md#bl-047), [BL-040](backlog.md#bl-040) |
| AT-50 | [BL-047](backlog.md#bl-047) |
| AT-51 | [BL-047](backlog.md#bl-047), [BL-034](backlog.md#bl-034) |
| AT-52 | [BL-047](backlog.md#bl-047) |
| AT-53 | [BL-047](backlog.md#bl-047), [BL-035](backlog.md#bl-035) |
| AT-54 | [BL-047](backlog.md#bl-047), [BL-022](backlog.md#bl-022) |
| AT-55 | [BL-047](backlog.md#bl-047), [BL-040](backlog.md#bl-040) |
| AT-56 | [BL-047](backlog.md#bl-047), [BL-034](backlog.md#bl-034) |
| AT-57 | [BL-047](backlog.md#bl-047), [BL-040](backlog.md#bl-040), [BL-041](backlog.md#bl-041) |
| AT-58 | [BL-047](backlog.md#bl-047), [Docs #25](https://github.com/clockout-tf/haejwo-docs/issues/25), [BE #248](https://github.com/clockout-tf/haejwo-be/issues/248), [FE PR #111](https://github.com/clockout-tf/haejwo-fe/pull/111) |
| AT-59 | [BL-018](backlog.md#bl-018), [Docs #26](https://github.com/clockout-tf/haejwo-docs/issues/26), [BE #259](https://github.com/clockout-tf/haejwo-be/issues/259) |
| AT-60 | [BL-006](backlog.md#bl-006), [BL-017](backlog.md#bl-017), [Docs #26](https://github.com/clockout-tf/haejwo-docs/issues/26) |
| AT-61 | [BL-047](backlog.md#bl-047) |
| AT-62 | [BL-030](backlog.md#bl-030), [BL-032](backlog.md#bl-032), [BE PR #271](https://github.com/clockout-tf/haejwo-be/pull/271) |
| AT-63 | [BE #265](https://github.com/clockout-tf/haejwo-be/issues/265) |
| AT-64 | [BL-006](backlog.md#bl-006), [BL-007](backlog.md#bl-007), [BL-008](backlog.md#bl-008), [BL-009](backlog.md#bl-009), [BL-010](backlog.md#bl-010), [BL-012](backlog.md#bl-012), [BL-017](backlog.md#bl-017) |
| AT-65 | [BL-006](backlog.md#bl-006), [BL-007](backlog.md#bl-007), [BL-012](backlog.md#bl-012), [BL-013](backlog.md#bl-013), [BL-017](backlog.md#bl-017) |
| AT-67 | [BL-007](backlog.md#bl-007) |

## 합반 목표 및 인계 증빙

통합 목표 원본의 필수 구현 30항목과 최종 산출물 9종을 기준으로 한다. 부합은 현행 설계와 백로그가 요구 범위를 포함한다는 뜻이다. 실제 인수 통과 또는 산출물 제출 완료가 아니다.

| ID | 필수 목표 또는 인계 증빙 | 설계 부합 여부 |
|---|---|---|
| FS-01-01 | 반복 보고 시나리오·목적·양식·주기·역할·수신자·채널 | 부합 |
| FS-01-02 | 상태 흐름·핵심 API·데이터 모델 | 부합 |
| FS-02-01 | 문서 입력·관리·지원 형식·텍스트 추출 | 부합 |
| FS-02-02 | LLM 요약·정보 추출·양식 생성·프롬프트 및 호출 실패 처리 | 부합 |
| FS-03-01 | 검토·수정·승인/반려·승인본 전달·결과 이력 | 부합 |
| FS-03-02 | 인증·역할·문서/보고서/승인/수신자 권한 검증 | 부합 |
| FS-03-03 | 업로드·검토·승인·전달 결과 화면 | 부합 |
| FS-04-01 | 실행법·환경 변수·OpenAPI·테스트 데이터·교체 가능한 모델 설정 | 부합 |
| FS-04-02 | 서비스 상태 확인 엔드포인트 | 부합 |
| FS-04-03 | 서비스 취약점 1건 이상 개선 및 재검증 | 부합 |
| FS-04-04 | 정상·권한·승인 오류 API 테스트·README | 부합 |
| IF-01-01 | Docker 이미지·AWS CPU Kubernetes 배포 | 부합 |
| IF-01-02 | 외부 API·CPU/Memory 설정·상태 확인 | 부합 |
| IF-02-01 | CI/CD 컨테이너 빌드·배포 자동화 | 부합 |
| IF-02-02 | 서비스 배포·오류 롤백 | 부합 |
| IF-03-01 | 요청량·지연·오류·CPU/Memory Grafana 관측 | 부합 |
| IF-03-02 | Alertmanager 규칙 1개 이상 실제 동작 | 부합 |
| IF-03-03 | 장애 1건 이상 재현·분석·Kubernetes 자동 복구 | 부합 |
| IF-04-01 | 인프라 취약점/보안 요구 1건 이상 개선·검증 | 부합 |
| IF-04-02 | 배포·관측·알림·장애·복구 문서 | 부합 |
| SE-01-01 | 보호 자산·데이터 흐름·신뢰 경계·위협·통제 지점 | 부합 |
| SE-01-02 | 보안 요구·담당 과정·역할별 접근 통제 | 부합 |
| SE-02-01 | API·코드·Secret·컨테이너/배포 초기 취약점 리포트 | 부합 |
| SE-02-02 | 필수 4유형 각 2건 이상 공격 및 정상 시나리오·방어율 | 부합 |
| SE-03-01 | 입력·출력·전달 가드레일 | 부합 |
| SE-03-02 | 동일 시나리오 재검증·개선 전후 방어율 | 부합 |
| SE-03-03 | 보안 이벤트 기록·탐지/차단 관제 | 부합 |
| SE-04-01 | 인프라 취약점 1건 이상 전달·개선 후 재검증 | 부합 |
| SE-04-02 | 풀스택 취약점 1건 이상 개선 요청·재검증 | 부합 |
| SE-04-03 | 결과 문서·잔여 위험 | 부합 |
| D-FS-01 | 서비스 요구사항 정의서 | 부합 |
| D-FS-02 | FE/BE 코드 저장소·환경 예시·README | 부합 |
| D-FS-03 | API 명세서·입출력·권한·오류·변경 이력 | 부합 |
| D-IF-01 | 인프라 구성 코드·Docker/K8s/CI/CD/관측 설정 | 부합 |
| D-IF-02 | AI 서비스 통합 관측 대시보드 및 알림 증빙 | 부합 |
| D-IF-03 | 운영 및 장애 대응 보고서 | 부합 |
| D-SE-01 | 위협 모델링 및 보안 요구사항 정의서 | 부합 |
| D-SE-02 | 레드팀 검증 결과서·개선 전후 방어율 | 부합 |
| D-SE-03 | 가드레일 정책 및 보안 관제 리포트 | 부합 |


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.13 | 2026-12-19 | 회사별 개인 PC 출처·기밀 기본값·미확정 문서 확인 AT-67 연결 |
| 1.12 | 2026-12-18 | 입력 역할·예약 snapshot·필수 보완 재개 AT-64/65 추적 추가 |
| 1.11 | 2026-12-18 | BE #265 민감 WARN 확인·전달 경합 AT-63 추적 추가 |
| 1.10 | 2026-12-17 | 백업 임시 S3·최종 재인가·정리 재처리 AT-62 추적 추가 |
| 1.9 | 2026-12-17 | ClassificationRequest.can_decide AT-61 추적 추가 |
| 1.8 | 2026-12-17 | 회사 공용 AI 비용·flow_v2 최초 초안 AT-59/60 추적 추가 |
| 1.7 | 2026-12-17 | 개인 전용 등급 owner 확인·서버 맥락 판정 AT-58 추적 추가 |
| 1.6 | 2026-12-16 | AT-48~57 기밀 등급 요구·UC·BL 추적 연결 |
| 1.5 | 2026-12-03 | 프런트 개편·고유 닉네임·개인 양식·고객 문의·팀 부재 조회 연결 |
| 1.4 | 2026-12-02 | 양식 버전별 생성·예약·개인 삭제 경계의 인수 기준에 BL-006 연결 |
| 1.3 | 2026-11-30 | 마지막 관리자 탈퇴·팀 삭제·소속 조회 인수 연결 보완 |
| 1.2 | 2026-11-30 | 팀·최소 운영 계약 및 원문 합반 목표 전체 연결 |
| 1.1 | 2026-11-30 | 직전 기준선 |
