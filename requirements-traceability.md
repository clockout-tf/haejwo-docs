# 해줘 | 요구사항 추적표

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.15 |
| 갱신일 | 2026-12-24 |
| 책임 | 요구사항, 유스케이스, 인수 결과, 수행 작업과 인계 근거 연결 |
| 기준 | [상세 기능 v3.29](feature-specification.md) · [유스케이스 v2.23](use-cases.md) · [개발 백로그 v3.8](backlog.md) |
| 설계 계약 | [API 1.39](api.md) · [OpenAPI 1.25.0](openapi.yaml) · [ERD](erd.md) · [시스템 구조](system-architecture.md) |

## 추적 기준

- **설계 부합**은 목표에 대응하는 설계와 작업이 문서에 있음을 뜻한다. [유스케이스 4절](use-cases.md#4-요구사항-및-인수-테스트-연결표)에서 관련 업무 단계를 확인한다.
- **검증 결과**는 [상세 기능 13절](feature-specification.md#13-인수-기준-및-검증-계획)에 기록된 시험 환경과 동작에 한정한다. AT 번호는 시험 결과와 증빙으로, BL 번호는 수행 결과와 개발 이력으로 연결된 [추가 검증 기록](feature-specification.md#132-검증-범위와-제한)은 로컬 측정과 DEV 실행 결과를 구분한다. |
- **제출 상태**는 별도 인계 기록으로 확인한다. 이 문서에서는 제출 여부를 판정하지 않는다.

인수 결과 63개와 작업 42개 사이에 130개 연결이 있다. 직접 대응하는 AT가 없는 작업 2개를 더해 총 44개 작업을 추적한다. [이전 추적표](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/requirements-traceability.md)에 기존 계획과 이슈 연결을 보존했다.

## 기능별 요구사항 연결

| 기능 | 관련 업무 | 확인 범위 |
|---|---|---|
| F-01 업무 실행·자료 수집 | UC-01 | 입력 선택, Drive 수집, PC 탐색, 복수 업무 종료 권한, 역할별 자료 선택과 예약 회차 고정. [BL-003](backlog.md#bl-003)·[BL-034](backlog.md#bl-034)에서 열람 권한에 따른 [업무 이력 요약과 상세 조회](sequence-diagram.md#sq-18-업무-이력-조회)를 확인한다. |
| F-02 녹음·전사 | UC-02 | 녹음 복구, 로컬 모델 전사, 회사 전사본 저장과 팀 단어집 선택. [BL-015](backlog.md#bl-015)에서 무음 처리와 마지막 유효 발화 보정을 확인했다. [DEV 재시험](https://github.com/clockout-tf/haejwo-be/issues/397#issuecomment-7949087954)에서 긴 음성은 성공했으나 작은 음성은 전체가 무음으로 판정됐다. |
| F-03 AI 초안 | UC-03 | 실제 보고서 생성, 편집 가능한 필드, 비용 상한과 회사 예산 중복 정산 방지 |
| F-04 검토·전달 | UC-04 | 독립 검토, 승인본 보호, 수신자별 PDF, Gmail 수신과 Drive 저장 |
| F-05 증빙·알림 | UC-05 | 독립 판정, 부재 관리, 팀별 확인 기록, Slack·Discord 수신. [BL-036](backlog.md#bl-036)에서 메뉴 이동 시 SSE 연결 유지와 오류 후 REST 동기화를 확인했다. |
| 계정·자료 관리 | UC-00, UC-06 | 가입 전후 권한, 가이드, 개인화, 백업 복원과 삭제 처리. [BL-002](backlog.md#bl-002)에서 계정 전환 시 이전 계정의 연결·조회 캐시 정리를 확인했다. |
| 서비스 운영 | UC-07 | 운영 권한 회수, 팀 조회, 저장량 표시, 고객 문의와 답변 발송 접수. [BL-043](backlog.md#bl-043)에서 팀별 조회 권한과 회사 관리자 조회 범위를 구분했다. |
| 기밀·회사 업무 | UC-08, UC-09 | 등급 상속과 독립 승인, 회사 경계, PC 출처 지정과 기본 등급 변경 권한. 회사 구성원은 페이지당 최대 1,000명까지 조회한다. 권한·커서 오류와 중복 커서 처리 근거는 [BL-034](backlog.md#bl-034)·[BL-043](backlog.md#bl-043)에 있다. |

[공용 양식](templates/definitions/)은 기본 4종의 S3 원본 8개를 대조했다. 정식 29개와 양식 전용 1개는 정의 해시를 확인했다. 추가 양식 D01-02는 연동 시험 1건이 통과했다. [BL-006](backlog.md#bl-006)에서 각 시험의 근거를 확인한다. 공용 양식의 변환·검증 캐시를 기동 시 미리 준비한 로컬 시험에서는 최초 응답 시간이 줄고 기동 시간은 늘었다. 시험에 사용한 34개는 성능 측정용 양식 수다.

## 인수 조건과 작업 연결

각 행에서 유스케이스를 선택하면 해당 업무의 확인 범위를 볼 수 있다. AT-22는 앱별 빌드와 실행을 확인한 기술 시험이다.

### 자료 수집·생성·승인

| 인수 ID | 검증 항목 | 관련 유스케이스 | 수행 작업 |
|---|---|---|---|
| [AT-01](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L874) | 입력 조합 | [UC-01-07, UC-01-08, UC-01-09, UC-02-01](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1154) | [BL-006](backlog.md#bl-006) · [BL-007](backlog.md#bl-007) · [BL-008](backlog.md#bl-008) · [BL-010](backlog.md#bl-010) · [BL-041](backlog.md#bl-041) |
| [AT-02](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L875) | PC 폴더 탐색 | [UC-00-04, UC-01-08](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1155) | [BL-009](backlog.md#bl-009) |
| [AT-03](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L876) | 원본 식별 | [UC-01-10, UC-09-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1156) | [BL-008](backlog.md#bl-008) · [BL-011](backlog.md#bl-011) · [BL-034](backlog.md#bl-034) |
| [AT-04](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L877) | 원본 변경 영향 | [UC-01-11, UC-04-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1157) | [BL-011](backlog.md#bl-011) · [BL-031](backlog.md#bl-031) |
| [AT-05](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L878) | 시간대와 예약 | [UC-01-02, UC-01-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1158) | [BL-004](backlog.md#bl-004) · [BL-013](backlog.md#bl-013) · [BL-035](backlog.md#bl-035) |
| [AT-06](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L879) | 입력 실패 복구 | [UC-01-12, UC-03-01](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1159) | [BL-012](backlog.md#bl-012) |
| [AT-07](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L880) | 녹음 복구와 전사 | [UC-02-02, UC-02-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1160) | [BL-014](backlog.md#bl-014) · [BL-015](backlog.md#bl-015) · [BL-041](backlog.md#bl-041) |
| [AT-08](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L881) | AI 보고서 생성 | [UC-03-01, UC-03-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1161) | [BL-012](backlog.md#bl-012) · [BL-017](backlog.md#bl-017) · [BL-018](backlog.md#bl-018) · [BL-041](backlog.md#bl-041) |
| [AT-09](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L882) | 보고서 편집 | [UC-04-04](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1162) | [BL-019](backlog.md#bl-019) |
| [AT-10](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L883) | 편집과 독립 검토 | [UC-04-04, UC-04-07, UC-04-10, UC-04-11, UC-04-13](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1163) | [BL-019](backlog.md#bl-019) · [BL-020](backlog.md#bl-020) · [BL-034](backlog.md#bl-034) |
| [AT-11](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L889) | 공유 권한 | [UC-04-11, UC-04-20](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1169) | [BL-020](backlog.md#bl-020) · [BL-040](backlog.md#bl-040) |
| [AT-12](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L890) | 승인 무결성 | [UC-04-14, UC-04-20](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1170) | [BL-006](backlog.md#bl-006) · [BL-021](backlog.md#bl-021) |

### 전달·백업·알림

| 인수 ID | 검증 항목 | 관련 유스케이스 | 수행 작업 |
|---|---|---|---|
| [AT-13](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L891) | Gmail 전달 | [UC-04-16, UC-04-18](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1171) | [BL-022](backlog.md#bl-022) · [BL-041](backlog.md#bl-041) |
| [AT-14](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L892) | Drive 저장 | [UC-00-06, UC-04-17, UC-06-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1172) | [BL-023](backlog.md#bl-023) · [BL-030](backlog.md#bl-030) · [BL-041](backlog.md#bl-041) |
| [AT-15](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L893) | 보존 만료 | [UC-06-09](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1173) | [BL-032](backlog.md#bl-032) |
| [AT-16](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L894) | 백업 복원 | [UC-06-02, UC-06-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1174) | [BL-030](backlog.md#bl-030) · [BL-031](backlog.md#bl-031) |
| [AT-17](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L895) | 만료된 근거 | [UC-04-11, UC-04-20, UC-06-09](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1175) | [BL-011](backlog.md#bl-011) · [BL-032](backlog.md#bl-032) |
| [AT-18](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L896) | 증빙 판정 | [UC-05-01, UC-05-02, UC-05-04](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1176) | [BL-025](backlog.md#bl-025) |
| [AT-19](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L897) | 웹 알림 | [UC-00-08, UC-05-05, UC-05-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1177) | [BL-026](backlog.md#bl-026) |
| [AT-20](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L898) | 탈퇴와 자료 보호 | [UC-06-08](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1178) | [BL-033](backlog.md#bl-033) |
| [AT-21](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L904) | 첫 사용 안내 | [UC-00-02](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1184) | [BL-005](backlog.md#bl-005) |
| [AT-22](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L905) | 앱별 실행 | [기술 인수](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1185) | [BL-037](backlog.md#bl-037) · [BL-038](backlog.md#bl-038) |
| [AT-23](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L906) | 참조자 공개 범위 | [UC-04-08, UC-04-15, UC-04-20](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1186) | [BL-021](backlog.md#bl-021) · [BL-022](backlog.md#bl-022) · [BL-024](backlog.md#bl-024) |
| [AT-24](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L907) | 다운로드 워터마크 | [UC-04-14, UC-04-20](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1187) | [BL-021](backlog.md#bl-021) |
| [AT-25](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L908) | 외부 알림 | [UC-00-09, UC-05-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1188) | [BL-027](backlog.md#bl-027) · [BL-041](backlog.md#bl-041) |
| [AT-26](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L909) | 관리자 확인 기록 | [UC-05-10](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1189) | [BL-029](backlog.md#bl-029) |
| [AT-27](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L910) | 원본 비교 | [UC-04-05, UC-01-11](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1190) | [BL-011](backlog.md#bl-011) · [BL-019](backlog.md#bl-019) · [BL-031](backlog.md#bl-031) |

### 자료 관리·서비스 운영

| 인수 ID | 검증 항목 | 관련 유스케이스 | 수행 작업 |
|---|---|---|---|
| [AT-29](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L911) | 부재 관리 | [UC-00-03, UC-05-11](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1191) | [BL-028](backlog.md#bl-028) |
| [AT-30](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L912) | 업무와 전달 작업 | [UC-01-06, UC-04-13, UC-04-16](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1192) | [BL-007](backlog.md#bl-007) · [BL-035](backlog.md#bl-035) |
| [AT-31](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L918) | 삭제 미리보기 | [UC-06-06, UC-06-08](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1198) | [BL-033](backlog.md#bl-033) |
| [AT-33](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L919) | 복구와 데이터 보존 | [UC-06-02, UC-06-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1199) | [BL-030](backlog.md#bl-030) · [BL-038](backlog.md#bl-038) · [BL-039](backlog.md#bl-039) |
| [AT-34](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L920) | 팀 단어집 | [UC-05-13, UC-02-02](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1200) | [BL-015](backlog.md#bl-015) · [BL-016](backlog.md#bl-016) |
| [AT-35](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L921) | 통합 메인 | [UC-01-05, UC-01-06](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1201) | [BL-003](backlog.md#bl-003) · [BL-007](backlog.md#bl-007) |
| [AT-36](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L922) | 가입 전후 수신 권한 | [UC-00-01, UC-04-16, UC-04-20, UC-04-21](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1202) | [BL-002](backlog.md#bl-002) · [BL-022](backlog.md#bl-022) · [BL-024](backlog.md#bl-024) |
| [AT-37](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L923) | 운영자 접근 | [UC-07-01](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1203) | [BL-040](backlog.md#bl-040) · [BL-043](backlog.md#bl-043) |
| [AT-38](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L924) | 팀과 구성원 조회 | [UC-07-02, UC-07-03, UC-07-09](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1204) | [BL-034](backlog.md#bl-034) · [BL-043](backlog.md#bl-043) |
| [AT-39](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L925) | 팀 소속과 탈퇴 | [UC-06-08, UC-07-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1205) | [BL-033](backlog.md#bl-033) · [BL-043](backlog.md#bl-043) |
| [AT-40](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L926) | AI 비용과 저장량 | [UC-07-04, UC-07-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1206) | [BL-043](backlog.md#bl-043) |

### 고객 지원·개인화·기밀 정책

| 인수 ID | 검증 항목 | 관련 유스케이스 | 수행 작업 |
|---|---|---|---|
| [AT-43](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L932) | 고객 문의 | [UC-07-08](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1212) | [BL-045](backlog.md#bl-045) |
| [AT-44](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L933) | 닉네임 검색 | [UC-00-05, UC-04-07, UC-04-10](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1213) | [BL-003](backlog.md#bl-003) · [BL-020](backlog.md#bl-020) |
| [AT-45](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L934) | 개인 양식 | [UC-01-01, UC-01-02](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1214) | [BL-006](backlog.md#bl-006) |
| [AT-46](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L935) | 화면 개인화 | [UC-00-03](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1215) | [BL-003](backlog.md#bl-003) · [BL-004](backlog.md#bl-004) |
| [AT-47](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L936) | 팀원 부재 조회 | [UC-05-11, UC-07-09](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1216) | [BL-028](backlog.md#bl-028) · [BL-029](backlog.md#bl-029) · [BL-043](backlog.md#bl-043) |
| [AT-48](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L942) | 최초 등급과 기본값 | [UC-08-01, UC-01-09](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1222) | [BL-010](backlog.md#bl-010) · [BL-047](backlog.md#bl-047) |
| [AT-49](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L943) | 외부 AI 호출 제한 | [UC-03-01, UC-08-02, UC-08-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1223) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) |
| [AT-50](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L944) | 기밀 등급 상속 | [UC-02-02, UC-08-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1224) | [BL-047](backlog.md#bl-047) |
| [AT-51](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L945) | 등급 변경 승인 | [UC-08-03, UC-08-04, UC-08-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1225) | [BL-047](backlog.md#bl-047) |
| [AT-52](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L946) | 단일 열람 | [UC-08-02, UC-08-06](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1226) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) |
| [AT-53](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L947) | 정책 재평가 | [UC-08-03, UC-08-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1227) | [BL-047](backlog.md#bl-047) |
| [AT-54](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L948) | 출력과 전달 제한 | [UC-04-16, UC-06-01, UC-08-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1228) | [BL-023](backlog.md#bl-023) · [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) |
| [AT-55](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L949) | 감사와 동시 변경 | [UC-08-03, UC-08-04, UC-08-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1229) | [BL-034](backlog.md#bl-034) · [BL-047](backlog.md#bl-047) |
| [AT-56](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L950) | 조직 경계 | [UC-08-02, UC-09-03, UC-09-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1230) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) |
| [AT-57](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L951) | 기존 기능 회귀 | [UC-02-02, UC-03-01, UC-04-02, UC-04-16, UC-06-09, UC-09-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1231) | [BL-015](backlog.md#bl-015) · [BL-047](backlog.md#bl-047) |

### AI 예산·입력 역할·회사 업무

| 인수 ID | 검증 항목 | 관련 유스케이스 | 수행 작업 |
|---|---|---|---|
| [AT-58](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L957) | 개인 자료 본인 확인 | [UC-08-04, UC-08-06](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1237) | [BL-047](backlog.md#bl-047) |
| [AT-59](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L958) | 회사 AI 예산 | [UC-03-01, UC-04-01, UC-04-02, UC-09-04](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1238) | [BL-018](backlog.md#bl-018) |
| [AT-60](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L959) | 최초 AI 초안 | [UC-03-01, UC-04-04](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1239) | [BL-006](backlog.md#bl-006) · [BL-017](backlog.md#bl-017) |
| [AT-61](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L960) | 등급 결정 권한 | [UC-08-03, UC-08-04, UC-08-05](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1240) | [BL-047](backlog.md#bl-047) |
| [AT-62](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L961) | 백업 중 권한 변경 | [UC-06-01, UC-08-07](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1241) | [BL-030](backlog.md#bl-030) · [BL-032](backlog.md#bl-032) · [BL-047](backlog.md#bl-047) |
| [AT-63](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L962) | 민감 정보 경고 | [UC-04-11, UC-04-16, UC-04-17, UC-04-19](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1242) | [BL-020](backlog.md#bl-020) · [BL-021](backlog.md#bl-021) · [BL-022](backlog.md#bl-022) · [BL-023](backlog.md#bl-023) · [BL-035](backlog.md#bl-035) · [BL-047](backlog.md#bl-047) |
| [AT-64](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L968) | 입력 역할 | [UC-01-08, UC-01-09, UC-01-12, UC-03-01](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1248) | [BL-006](backlog.md#bl-006) · [BL-007](backlog.md#bl-007) · [BL-008](backlog.md#bl-008) · [BL-012](backlog.md#bl-012) · [BL-017](backlog.md#bl-017) |
| [AT-65](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L969) | 예약 회차 | [UC-01-02, UC-01-03, UC-09-04](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1249) | [BL-013](backlog.md#bl-013) |
| [AT-66](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L970) | 입력 역할 선택 | [UC-01-09, UC-01-10, UC-01-12](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1250) | [BL-007](backlog.md#bl-007) · [BL-012](backlog.md#bl-012) · [BL-034](backlog.md#bl-034) |
| [AT-67](https://github.com/clockout-tf/haejwo-docs/blob/1bd72fa6ee70e3c684eb05c9047e9fd30e715bc7/feature-specification.md#L971) | 회사 PC 자료 | [UC-08-08](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/use-cases.md#L1251) | [BL-007](backlog.md#bl-007) · [BL-009](backlog.md#bl-009) · [BL-047](backlog.md#bl-047) |

## 독립 수행 결과

| 작업 | 확인 범위 | 검증 근거 |
|---|---|---|
| [BL-001](backlog.md#bl-001) | API 설계 계약과 생성 기준 구분, 공용 양식 정의 대조, API 1.39·OpenAPI 1.25.0 대조와 ADR-041~048 추가 | [README](https://github.com/clockout-tf/haejwo-docs/pull/53) · [양식 정의 대조](https://github.com/clockout-tf/haejwo-docs/pull/54) · [계약 대조](https://github.com/clockout-tf/haejwo-docs/commit/0ad52e96ce99bb1f439b3b04991a08e1b60d0a4f) · [ADR 목록](adr/README.md) |
| [BL-036](backlog.md#bl-036) | SSE 오류 후 REST 인증 복구와 세션 종료 시 재연결 제한. 로컬 메뉴 이동 24회에서 연결은 16회에서 1회로 감소했다. 주소 직접 진입 63회 중 46회는 연결 제한이 발생했다. | [세션 시험](https://github.com/clockout-tf/haejwo-fe/blob/2d7d5393a0189f1cad87bec2cf9fa823dc5b1731/apps/user/tests/session-events.test.ts) · [사용자 앱 CI](https://github.com/clockout-tf/haejwo-fe/actions/runs/50724527830/job/156524168556) · [FE #265](https://github.com/clockout-tf/haejwo-fe/pull/265) |

## 설계 결정 연결

Docs는 HTTP 설계 계약을 관리한다. 두 앱은 [Backend OpenAPI](https://github.com/clockout-tf/haejwo-be/blob/dev/docs/openapi.yaml)로 클라이언트를 생성한다. ADR은 기술 선택의 근거이며 실행 결과는 해당 작업에서 확인한다.

| 결정 | 적용 범위 | 관련 작업 |
|---|---|---|
| [ADR-031](adr/ADR-031.md) | OpenAPI 계약과 생성 기준 | [BL-001](backlog.md#bl-001) · [BL-034](backlog.md#bl-034) · [BL-037](backlog.md#bl-037) |
| [ADR-032](adr/ADR-032.md) | AI 생성 출력 한도 | [BL-017](backlog.md#bl-017) · [BL-018](backlog.md#bl-018) |
| [ADR-033](adr/ADR-033.md) | 회사 범위 닉네임 검색 | [BL-003](backlog.md#bl-003) · [BL-020](backlog.md#bl-020) |
| [ADR-034](adr/ADR-034.md) | 서비스 운영 권한 | [BL-043](backlog.md#bl-043) · [BL-045](backlog.md#bl-045) |
| [ADR-035](adr/ADR-035.md) | PDF 워터마크와 승인 원본 | [BL-021](backlog.md#bl-021) · [BL-022](backlog.md#bl-022) · [BL-023](backlog.md#bl-023) |
| [ADR-036](adr/ADR-036.md) | 수동 동시 실행과 종료 제한 | [BL-007](backlog.md#bl-007) · [BL-013](backlog.md#bl-013) · [BL-035](backlog.md#bl-035) |
| [ADR-037](adr/ADR-037.md) | 입력 역할과 자료 할당 | [BL-006](backlog.md#bl-006) · [BL-007](backlog.md#bl-007) · [BL-012](backlog.md#bl-012) |
| [ADR-038](adr/ADR-038.md) | 회사 업무 인계와 PC 자료 접근 | [BL-007](backlog.md#bl-007) · [BL-009](backlog.md#bl-009) · [BL-047](backlog.md#bl-047) |
| [ADR-039](adr/ADR-039.md) | 전사 전용 Worker | [BL-015](backlog.md#bl-015) · [BL-035](backlog.md#bl-035) · [BL-038](backlog.md#bl-038) |
| [ADR-040](adr/ADR-040.md) | 사용자·운영자 앱 배포 분리 | [BL-037](backlog.md#bl-037) · [BL-038](backlog.md#bl-038) · [BL-040](backlog.md#bl-040) |
| [ADR-041](adr/ADR-041.md) | 권한 기반 업무 이력 요약 및 페이지 단위 조회 | [BL-003](backlog.md#bl-003) · [BL-034](backlog.md#bl-034) · [BL-043](backlog.md#bl-043) |
| [ADR-042](adr/ADR-042.md) | 공용 양식 변환·검증 캐시와 기동 시 사전 준비 | [BL-003](backlog.md#bl-003) · [BL-006](backlog.md#bl-006) |
| [ADR-043](adr/ADR-043.md) | 로그인 세션 단위 SSE 연결 및 계정별 조회 캐시 격리 | [BL-002](backlog.md#bl-002) · [BL-003](backlog.md#bl-003) · [BL-036](backlog.md#bl-036) |
| [ADR-044](adr/ADR-044.md) | 음성 전사의 무음 처리 및 발화 구간 유효성 판정 | [BL-015](backlog.md#bl-015) |
| [ADR-045](adr/ADR-045.md) | DEV·PROD 인프라 및 데이터 격리 | [BL-038](backlog.md#bl-038) · [BL-040](backlog.md#bl-040) |
| [ADR-046](adr/ADR-046.md) | 배포 전 검증 기반 DEV 자동 배포 | [BL-037](backlog.md#bl-037) · [BL-038](backlog.md#bl-038) |
| [ADR-047](adr/ADR-047.md) | OpenTelemetry 기반 관측성과 장애 알림 분리 | [BL-038](backlog.md#bl-038) · [BL-040](backlog.md#bl-040) |
| [ADR-048](adr/ADR-048.md) | EXAONE 시험 환경의 GPU 가용성과 자동 복구 | [BL-038](backlog.md#bl-038) · [BL-039](backlog.md#bl-039) |

## 합반 필수 목표

기존 설계 부합 판정을 유지한다. 수행 작업은 각 목표의 관련 증빙을 찾는 경로다. 목표 전체의 통과 여부는 해당 시험 기록에서 확인한다.

### 풀스택

| ID | 필수 목표 | 설계 근거 | 관련 작업 | 확인 범위 |
|---|---|---|---|---|
| FS-01-01 | 반복 보고 시나리오·목적·양식·주기·역할·수신자·채널 | [핵심 기능](core-features.md) · [유스케이스](use-cases.md) | [BL-006](backlog.md#bl-006) · [BL-013](backlog.md#bl-013) · [BL-024](backlog.md#bl-024) | 보고 주기·역할·전달 |
| FS-01-02 | 상태 흐름·핵심 API·데이터 모델 | [상태 전이](state-machine.md) · [API](api.md) · [ERD](erd.md) | [BL-001](backlog.md#bl-001) · [BL-034](backlog.md#bl-034) | API 계약·상태와 데이터 제약 |
| FS-02-01 | 문서 입력·관리·지원 형식·텍스트 추출 | [상세 기능](feature-specification.md) · [인터페이스](reporting-interfaces.md) | [BL-008](backlog.md#bl-008) · [BL-009](backlog.md#bl-009) · [BL-010](backlog.md#bl-010) | 자료 수집·추출 |
| FS-02-02 | LLM 요약·정보 추출·양식 생성·프롬프트 및 호출 실패 처리 | [상세 기능](feature-specification.md) · [기술 스택](tech-stack.md) | [BL-017](backlog.md#bl-017) · [BL-018](backlog.md#bl-018) | 생성·비용 제한 |
| FS-03-01 | 검토·수정·승인/반려·승인본 전달·결과 이력 | [유스케이스](use-cases.md) · [상태 전이](state-machine.md) | [BL-003](backlog.md#bl-003) · [BL-019](backlog.md#bl-019) · [BL-020](backlog.md#bl-020) · [BL-022](backlog.md#bl-022) | 편집·독립 검토·전달과 업무 이력의 요약 표시·기간 검색·상세 조회 |
| FS-03-02 | 인증·역할·문서/보고서/승인/수신자 권한 검증 | [소유권](reporting-ownership.md) · [API](api.md) | [BL-002](backlog.md#bl-002) · [BL-024](backlog.md#bl-024) · [BL-034](backlog.md#bl-034) · [BL-040](backlog.md#bl-040) | 가입 시점과 권한 경계 검증. 보고서 열람 권한이 없는 업무에는 요약을 반환하지 않는다. |
| FS-03-03 | 업로드·검토·승인·전달 결과 화면 | [유스케이스](use-cases.md) · [풀스택 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L8) | [BL-010](backlog.md#bl-010) · [BL-020](backlog.md#bl-020) · [BL-022](backlog.md#bl-022) | 화면별 시험 범위 |
| FS-04-01 | 실행법·환경 변수·OpenAPI·테스트 데이터·교체 가능한 모델 설정 | [풀스택 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L209) · [기술 스택](tech-stack.md) | [BL-037](backlog.md#bl-037) | 앱별 빌드·실행 |
| FS-04-02 | 서비스 상태 확인 엔드포인트 | [API](api.md) · [풀스택 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L209) | [BL-034](backlog.md#bl-034) · [BL-037](backlog.md#bl-037) | 상태 확인 경로와 실행 설정 |
| FS-04-03 | 서비스 취약점 1건 이상 개선 및 재검증 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) · [상세 기능](feature-specification.md) | [BL-037](backlog.md#bl-037) · [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) | 회원·운영자 폼의 동적 코드 생성을 끄고 두 앱의 테스트와 타입 검사를 통과했다. [DEV CSP 강제 전환](https://github.com/clockout-tf/haejwo-infra/pull/72)과 [로그인 화면 재검증](https://github.com/clockout-tf/haejwo-infra/issues/5#issuecomment-7993254339)은 진행 중이다. |
| FS-04-04 | 정상·권한·승인 오류 API 테스트·README | [API](api.md) · [풀스택 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L209) | [BL-034](backlog.md#bl-034) · [BL-037](backlog.md#bl-037) | API 시험·실행 기록 |

### 인프라

| ID | 필수 목표 | 설계 근거 | 관련 작업 | 확인 범위 |
|---|---|---|---|---|
| IF-01-01 | Docker 이미지·AWS CPU Kubernetes 배포 | [시스템 구조](system-architecture.md) · [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | [BL-038](backlog.md#bl-038) | CPU 이미지 빌드·발행 |
| IF-01-02 | 외부 API·CPU/Memory 설정·상태 확인 | [시스템 구조](system-architecture.md) · [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | [BL-038](backlog.md#bl-038) · [BL-041](backlog.md#bl-041) | 외부 연동과 자원 설정 |
| IF-02-01 | CI/CD 컨테이너 빌드·배포 자동화 | [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) · [시스템 구조](system-architecture.md) | [BL-037](backlog.md#bl-037) · [BL-038](backlog.md#bl-038) | 이미지 발행과 DEV 회원 FE의 조건부 배포 설정을 확인했다. BE는 사전 검사 구성과 API·Worker 자동 동기화 활성화를 확인했다. 실제 배포 성공은 실행별로 판정한다. |
| IF-02-02 | 서비스 배포·오류 롤백 | [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) · [시스템 구조](system-architecture.md) | [BL-038](backlog.md#bl-038) · [BL-039](backlog.md#bl-039) | 롤백 실행 근거 별도 확인 |
| IF-03-01 | 요청량·지연·오류·CPU/Memory Grafana 관측 | [인프라 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L1) · [시스템 구조](system-architecture.md) | [BL-038](backlog.md#bl-038) · [BL-039](backlog.md#bl-039) | [DEV 수집 기록](https://github.com/clockout-tf/haejwo-infra/issues/57#issuecomment-7983250304)에서 API·일반·제어 Worker 지표, P50·P95, 5xx, 대기열과 거절 요청 10건을 확인했다. CPU·메모리 측정값과 보고서·전사 작업 지표는 별도 확인한다. |
| IF-03-02 | Alertmanager 규칙 1개 이상 실제 동작 | [인프라 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L1) · [시스템 구조](system-architecture.md) | [BL-038](backlog.md#bl-038) · [BL-039](backlog.md#bl-039) | [Alertmanager](https://github.com/clockout-tf/haejwo-infra/pull/69) 경보 6종의 전달·제외 규칙과 복구 문안을 시험했다. 실제 채널 수신은 미확인이다. Argo CD 배포 실패 알림 수신은 별도 결과다. |
| IF-03-03 | 장애 1건 이상 재현·분석·Kubernetes 자동 복구 | [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) · [시스템 구조](system-architecture.md) | [BL-035](backlog.md#bl-035) · [BL-039](backlog.md#bl-039) | 워커 재기동과 볼륨 보존을 확인했다. DEV GPU에서 EXAONE StatefulSet 복구 구성을 확인했으며 장애 후 실제 추론 복구 시간은 추가 측정이 필요하다. |
| IF-04-01 | 인프라 취약점/보안 요구 1건 이상 개선·검증 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) · [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | [BL-038](backlog.md#bl-038) · [BL-040](backlog.md#bl-040) | 인프라 개선·검증 기록 |
| IF-04-02 | 배포·관측·알림·장애·복구 문서 | [인프라 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L1) · [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | [BL-038](backlog.md#bl-038) · [BL-039](backlog.md#bl-039) | 장애 분석과 복구 결과 기재 범위 |

### 보안

| ID | 필수 목표 | 설계 근거 | 관련 작업 | 확인 범위 |
|---|---|---|---|---|
| SE-01-01 | 보호 자산·데이터 흐름·신뢰 경계·위협·통제 지점 | [시스템 구조](system-architecture.md) · [보안 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L1) | [BL-040](backlog.md#bl-040) | 보호 자산·신뢰 경계 |
| SE-01-02 | 보안 요구·담당 과정·역할별 접근 통제 | [보안 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L1) · [소유권](reporting-ownership.md) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) | 역할과 접근 정책 |
| SE-02-01 | API·코드·Secret·컨테이너/배포 초기 취약점 리포트 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) · [시스템 구조](system-architecture.md) | [BL-040](backlog.md#bl-040) | 초기 진단 기록 |
| SE-02-02 | 필수 4유형 각 2건 이상 공격 및 정상 시나리오·방어율 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) | [BL-040](backlog.md#bl-040) | 시나리오별 실행 여부와 방어율 |
| SE-03-01 | 입력·출력·전달 가드레일 | [보안 3장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L440) · [상세 기능](feature-specification.md) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) | 외부 호출·출력·전달 차단 |
| SE-03-02 | 동일 시나리오 재검증·개선 전후 방어율 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) | 동일 조건의 재측정 여부 |
| SE-03-03 | 보안 이벤트 기록·탐지/차단 관제 | [보안 3장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L440) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) | 감사 기록과 [DEV Grafana 보안 화면](https://github.com/clockout-tf/haejwo-infra/issues/7#issuecomment-7983613645)의 등급·오류 코드별 집계 및 WAF 차단 표시를 확인했다. Worker 지표에 오류 코드가 없어 민감정보 차단과 발송 보류를 원인별로 구분할 수 없다. |
| SE-04-01 | 인프라 취약점 1건 이상 전달·개선 후 재검증 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) · [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | [BL-038](backlog.md#bl-038) · [BL-040](backlog.md#bl-040) | 인프라 조치 이력 |
| SE-04-02 | 풀스택 취약점 1건 이상 개선 요청·재검증 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) · [풀스택 3장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L407) | [BL-034](backlog.md#bl-034) · [BL-040](backlog.md#bl-040) | 서비스 개선·재검증 기록 |
| SE-04-03 | 결과 문서·잔여 위험 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) · [보안 3장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L440) | [BL-040](backlog.md#bl-040) · [BL-047](backlog.md#bl-047) | 잔여 위험과 검증 한계 |

## 최종 산출물

아래 경로는 산출물과 증빙의 확인 위치다. 9개 항목의 제출 상태는 별도 제출 기록에서 확인한다.

| ID | 담당 영역 | 산출물 | 확인 경로 | 확인 사항 |
|---|---|---|---|---|
| D-FS-01 | 풀스택 | 서비스 요구사항 정의서 | [풀스택 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L8) · [상세 기능](feature-specification.md) | 요구사항과 인수 결과 |
| D-FS-02 | 풀스택 | FE/BE 코드 저장소·환경 예시·README | [풀스택 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L209) · [FE](https://github.com/clockout-tf/haejwo-fe) · [BE](https://github.com/clockout-tf/haejwo-be) | 실행 문서와 환경 예시 |
| D-FS-03 | 풀스택 | API 명세서·입출력·권한·오류·변경 이력 | [풀스택 3장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-fullstack.md#L407) · [API](api.md) · [OpenAPI](openapi.yaml) | 입출력·권한·오류와 변경 이력 |
| D-IF-01 | 인프라 | 인프라 구성 코드·Docker/K8s/CI/CD/관측 설정 | [Infra](https://github.com/clockout-tf/haejwo-infra) · [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | 구성 코드와 배포 절차 |
| D-IF-02 | 인프라 | AI 서비스 통합 관측 대시보드 및 알림 증빙 | [인프라 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L1) | 대시보드 링크와 알림 결과 미기재 |
| D-IF-03 | 인프라 | 운영 및 장애 대응 보고서 | [인프라 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-infrastructure.md#L56) | 장애 분석과 복구 결과 미기재 |
| D-SE-01 | 보안 | 위협 모델링 및 보안 요구사항 정의서 | [보안 1장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L1) | 보호 자산과 접근 통제 |
| D-SE-02 | 보안 | 레드팀 검증 결과서·개선 전후 방어율 | [보안 2장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L148) | 시험별 결과·방어율·재검증 범위 |
| D-SE-03 | 보안 | 가드레일 정책 및 보안 관제 리포트 | [보안 3장](https://github.com/clockout-tf/haejwo-docs/blob/97391f99584fbbd7d31e797324434dba3e9ddea3/산출물/haejwo-security.md#L440) | 탐지·차단 기록과 잔여 위험 |

## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.15 | 2026-12-24 | 상세 기능 v3.29의 인수 근거 63개와 백로그 v3.8의 연결 130개를 대조하고 ADR-041~048 및 합반 목표별 검증 범위를 갱신했다. |
| 1.14 | 2026-12-21 | 인수 결과 63개와 수행 작업 44개 연결, 설계 결정과 합반 목표 30개 및 산출물 9개의 근거 정리 |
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
