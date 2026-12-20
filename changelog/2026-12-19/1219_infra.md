# 2026-12-19 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-19(토, 예외 운영일) 한국 시간 09:46~20:10 · 운영 시작, BE `4f91e2c` 반영(migration 0046), 회원 FE 재배포 2회, 녹음 전사 실패 조사, 회원 FE 배포 권한 분리 완료(첫 워크플로 배포·원복 시험·사람의 S3 쓰기 차단), CSP 검증 현황 공유, 회원 화면 피드백 전달, EKS KMS 키 삭제 방지와 알림(Infra #26), 업무 S3 연속 백업 준비, 관측·주말 운영 결정 총 11건. BE `79bf864` 반영은 이 기록에 포함하지 않음 |
| 기준 버전 | `haejwo-infra` `main` `fe3c130`(이날 PR [#27](https://github.com/clockout-tf/haejwo-infra/pull/27) 병합), 인프라 PR [#31](https://github.com/clockout-tf/haejwo-infra/pull/31)·[#32](https://github.com/clockout-tf/haejwo-infra/pull/32)(병합), S3 백업 브랜치 `feat/s3-continuous-backup` `0902d71`(미병합), FE PR [#163](https://github.com/clockout-tf/haejwo-fe/pull/163)(배포 워크플로를 기본 브랜치 `dev`에 등록), 회원 FE S3 정적 빌드 FE `main` `d460c18`(20:10 기준), BE 실행 이미지 `api-79bf864375fd`, RDS `alembic_version` `0047_concurrent_workflows` |
| 검증 기준 | "통과(직접 확인)"은 Claude가 클러스터·AWS·GitHub·사이트 응답을 조회한 결과다. Terraform apply, Argo Sync, DB 마이그레이션, 노드 start/stop은 관리자가 실행했다. Terraform plan은 apply 전에 Claude가 실행해 결과를 확인했다. 회원 FE 워크플로 실행·S3 수동 반영·이슈 댓글·PR 생성은 관리자 승인 후 Claude가 실행했다. "통과(Codex 확인)"은 Codex가 Terraform plan·모의 이벤트 시험·Lambda 실행 결과로 확인한 것이다(Infra #26, S3 백업 블록) |
| 관련 기록 | [전날 인프라 기록](../2026-12-18/1218_infra.md), [같은 날 Docs 기록](1219_docs.md) |

## [운영] 예외 운영일 시작 — NAT 켜기, 노드·RDS 기동

- **변경 전후** · 12/18 퇴근 종료 상태(노드 0대, NAT 삭제, RDS 중지) → 서비스 가동
- **구현·작업 내용** · main 기준 NAT 켜기 plan을 먼저 확인(`2 add·0 destroy`)한 뒤 관리자가 apply하고 노드·RDS를 기동했다. 12/18 사고 이후 정한 "plan 확인 후 apply 안내" 순서를 지켰다. 첫 plan 시도는 DNS 조회 오류로 실패해 다시 실행했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| NAT 켜기 plan | 삭제 없음 | `2 to add, 0 to change, 0 to destroy` | 통과(직접 확인) |
| 기동 | NAT·노드·RDS 정상 | NAT 09:47, 노드 10:34, RDS 10:39 | 통과(직접 확인) |
| 앱 | Pod Ready, health 200 | 앱 8개 Ready, `/api/v1/health` 200 | 통과(직접 확인) |

- **근거** · apply 출력, 노드·RDS·Pod 조회
- **남은 작업** · 퇴근 종료 미실행. 12/19~20 주말에도 가동 중인 자원(NAT·`general-private` 노드·RDS·STT CPU 노드)을 계속 켜 두기로 결정했다(아래 [운영] 관측·주말 운영 블록). 실제 종료 시각과 청구 금액은 미확인

## [BE 반영] `4f91e2c` 이미지 반영과 DB 마이그레이션 `0045 → 0046`

- **변경 전후** · DB `0045_support_ticket_parity`, BE `api-313fb473e52c` → DB `0046_warning_ack`, api·워커·beat `api-4f91e2c225ed`
- **구현·작업 내용** · 관리자가 Argo `haejwo-api`를 마이그레이션보다 먼저 Sync해, 새 API가 약 10분간 0045 DB에서 돌았다. 0046이 새 테이블 `report_warning_acknowledgements` 1개만 추가하고 기존 테이블을 바꾸지 않는 것을 확인한 뒤, 관리자가 `snapshot`(`haejwo-dev-pre-migration-20261219-104803`) → `migrate` → `verify` → `haejwo-workers` Sync 순서로 반영했다. operator는 별도 매니페스트라 `api-313fb473e52c`를 유지했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 마이그레이션 전 API 단독 가동 구간 | 새 테이블 관련 오류 없음 | 해당 시간 API 로그 오류 0건 | 통과(직접 확인) |
| DB 버전 | head | `0046_warning_ack (head)` | 통과(직접 확인) |
| 이미지 | api·워커·beat 같은 커밋 | 모두 `api-4f91e2c225ed`, Ready | 통과(직접 확인) |
| 로그·health | `does not exist`·`ProgrammingError` 0건, 200 | 0건, 200 | 통과(직접 확인) |

- **근거** · `alembic current`, Deployment 이미지, Argo 상태, API 로그
- **남은 작업** · 이미지 커밋이 마이그레이션을 실행하지 않아 순서가 어긋나기 쉽다. 순서는 "migration → API Sync → workers Sync". 수동 스냅샷 1개 추가(12/28 정리 후보)

## [회원 FE] 대시보드 "서버 데이터 형식이 계약과 다릅니다" → FE `6b691a6` 수동 재배포

- **변경 전후** · BE는 계약 v1.22.2인데 S3 회원 FE가 계약 v1.20.0 빌드여서 응답 검증 실패 → FE `main` `6b691a6`(계약 v1.22.2) 빌드로 교체
- **구현·작업 내용** · 요청 ID로 API 로그를 찾아 BE 응답은 정상이고 FE 빌드의 계약 버전이 낮은 것을 확인했다. 새 배포 워크플로는 FE `main`에만 있고 기본 브랜치 `dev`에는 없어 실행할 수 없었다(HTTP 404). 그래서 기존 수동 절차(로컬 빌드 → 백업 → S3 반영)로 배포했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 반영 | `index.html` `no-cache`, CSP 메타데이터 포함 | 반영됨 | 통과(직접 확인) |
| 화면 | 대시보드 계약 오류 해소 | 관리자 화면 확인, 운영자 콘솔 정상 | 통과(관리자 화면 확인) |

- **근거** · API 로그, S3 객체 메타데이터
- **남은 작업** · 워크플로 404는 아래 Infra #24 블록에서 해결

## [녹음 전사] STT CPU 노드 기동 후 녹음 전사 결과가 `RESULT_UNKNOWN`으로 실패 → BE [#326](https://github.com/clockout-tf/haejwo-be/issues/326)

- **변경 전후** · STT 노드 0대(12/18 녹음 미처리) → 11:16 STT CPU 노드(m6i.large) 기동, `haejwo-worker-stt` 1대
- **구현·작업 내용** · 12/18 녹음은 재시도해도 전사 작업이 다시 등록되지 않았다. 새 녹음 2건은 전사가 끝난 뒤 결과 저장 단계에서 `RESULT_UNKNOWN`으로 실패했다. STT 워커와 API 로그로 원인 범위를 좁혀 BE에 이슈를 올렸다. BE 재현 결과, 녹음 길이(48,770ms)보다 긴 구간을 서버가 거부했는데 워커가 그 원인을 `RESULT_UNKNOWN`으로 덮어쓴 것으로 확인됐다. 수정 PR [haejwo-be#330](https://github.com/clockout-tf/haejwo-be/pull/330)이 dev에 병합됐다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| STT 노드·워커 | Ready, 모델 로드 | Ready, 전사 수행 | 통과(직접 확인) |
| 새 녹음 전사·저장 | 전사 결과 저장 | 2건 모두 `RESULT_UNKNOWN` | 실패 → BE #326 |
| 기존 녹음 재시도 | 전사 작업 재등록 | 입력 상태만 바뀌고 재등록 없음 | 실패 → BE #326 |
| 수정본 스테이징 실측 | 실제 발화·무음 녹음 모두 원인이 남음 | BE `79bf864` 반영 이후 시험 안 함 | 미실행 |

- **근거** · BE [#326](https://github.com/clockout-tf/haejwo-be/issues/326), PR [#330](https://github.com/clockout-tf/haejwo-be/pull/330)
- **남은 작업** · 실제 발화·무음 녹음 시험, 로그에서 원인 코드·녹음 길이·구간 수 확인. 전사가 안 돼 보고서를 만들지 못해, 백업(`prepare_backup`) 재실행 확인도 보류됨. STT 노드는 관리자 요청으로 켜 둠

## [Infra #24] 회원 FE 배포 권한 분리 완료 — 첫 워크플로 배포, 원복 시험, 사람의 S3 쓰기 차단

- **변경 전후** · 회원 FE는 사람이 로컬 빌드를 S3에 직접 올림, 워크플로는 기본 브랜치에 없어 실행 불가 → FE `main` 워크플로(OIDC 역할 `haejwo-dev-fe-deploy`)만 버킷에 쓰고, 사람은 읽기만 가능. 비상 스위치를 켤 때만 프로젝트 콘솔 역할 `AccountFullAccessRole` 하나를 추가 허용
- **구현·작업 내용**
  - FE [#163](https://github.com/clockout-tf/haejwo-fe/pull/163)으로 워크플로 파일을 기본 브랜치 `dev`에 등록했다(워크플로는 `main` ref로만 실행).
  - 첫 배포(실행 [50435544594](https://github.com/clockout-tf/haejwo-fe/actions/runs/50435544594)) 뒤, 이 실행의 백업 아티팩트로 이전 배포본 원복을 시험했다.
  - [#27](https://github.com/clockout-tf/haejwo-infra/pull/27)로 회원 버킷 정책에 거부 문장 `OnlyAllowedWritersObjects`를 추가했다. Put·Delete·ACL·태그 변경을 배포 역할이 아닌 모든 주체에게 거부한다.
  - 검토에서 두 가지를 고쳤다. 첫째, 비상 해제가 거부 문장을 통째로 지워 모든 기존 쓰기 주체(미사용 `admin` 사용자 포함)를 다시 여는 구조였다. 그래서 허용 목록에 콘솔 역할 하나만 추가하도록 바꿨다. 둘째, 배포 역할을 끄면 차단도 풀리는 구조였다. 그래서 차단 스위치를 `enable_frontend_write_guard`로 분리했다.
  - 12/28 정리 시 버킷을 비우려면 먼저 비상 스위치를 켜거나 차단을 꺼야 한다(버킷에 `force_destroy` 없음). 이 내용을 코드 주석에 남겼다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 첫 워크플로 배포(12:06) | 배포 전 HTML 백업, 페이지별 CSP 해시 일치 | 백업 HTML 11/11, `/`·`/support/`·`/privacy/`·`/terms/` 해시 일치 | 통과(직접 확인) |
| 원복 시험(12:14, 백업 아티팩트 사용) | 이전 배포본과 CSP 복원 | 4개 페이지 응답 해시가 백업 메타데이터와 일치, 참조 정적 파일 23개 200, 객체 삭제 없음 | 통과(직접 확인) |
| #27 plan | 버킷 정책 1건만 변경 | `0 to add, 1 to change, 0 to destroy`, 허용 대상 배포 역할 1개 | 통과(직접 확인) |
| 적용 후 사람 세션(`AccountFullAccessRole`) | PUT·DELETE 거부, 읽기 허용 | `AccessDenied`(리소스 정책의 명시적 거부), 시험 객체 생성 안 됨, `index.html` 조회 정상 | 통과(직접 확인) |
| 차단 후 워크플로 재배포(실행 [50442255143](https://github.com/clockout-tf/haejwo-fe/actions/runs/50442255143)) | 배포 역할로 업로드 성공 | 성공, CSP 해시 4페이지 일치, 페이지 11개 200 | 통과(직접 확인) |
| 비상 스위치 켜기 | 허용 대상에 콘솔 역할만 추가, 사람 쓰기 가능 | 허용 2개, `_guard-test/` 시험 객체 올리기·조회·삭제 성공(정리 후 비어 있음) | 통과(직접 확인) |
| 비상 스위치 끄기 | 다시 거부 | `AccessDenied`, 페이지 11개 200, 재plan `No changes` | 통과(직접 확인) |
| 정책 변경 감사 기록 | CloudTrail `PutBucketPolicy` | 13:11, 13:20 확인. 끄기 이벤트는 확인 시점에 전달 지연으로 미표시 | 통과(직접 확인, 1건 지연) |

- **근거** · [Infra #24 결과 댓글](https://github.com/clockout-tf/haejwo-infra/issues/24#issuecomment-7860944976), PR [#27](https://github.com/clockout-tf/haejwo-infra/pull/27), FE [#163](https://github.com/clockout-tf/haejwo-fe/pull/163). #24는 완료 처리(close)
- **보안 범위 메모** · OIDC 신뢰는 특정 워크플로 파일이 아니라 FE `main`의 모든 워크플로가 대상이다. 통제는 CODEOWNERS(워크플로 폴더·CODEOWNERS·CSP 해시 스크립트)와 FE ruleset이 맡는다. ruleset에는 항상 우회할 수 있는 사용자 1명이 있다. 원래 완료 조건은 "일반 작업 계정 읽기 전용 전환"이었다. 계정 전체를 읽기 전용으로 바꾸지 않고 버킷 정책으로 쓰기를 막는 쪽으로 범위를 조정했다. 프로젝트 관리자는 버킷 정책 자체를 바꿀 수 있다.
- **남은 작업** · 사용 기록이 없는 IAM `admin` 장기 액세스 키를 비활성화한 뒤 삭제한다. 로컬 자격 증명과 GitHub Secret에 이 키를 쓰는 곳이 없음은 확인했다. 실제 처리는 별도 승인 후 진행

## [Infra #5] 권한 분리 결과와 CSP 검수 현황 공유

- **변경 전후** · 보안팀 12/18 조건(배포 권한 분리 후 enforce 검토) → 권한 분리 결과와 검수 9개 항목 현황 공유, enforce 실험 방향 제시
- **구현·작업 내용** · 메타데이터 검증 범위를 나눠 설명했다. CloudFront 함수는 메타데이터의 형식과 길이만 검사하고, 누락되거나 형식이 잘못되면 기본 CSP를 유지한다. 304 응답은 브라우저가 캐시한 페이지별 정책을 지키려고 CSP 헤더를 붙이지 않는다. 실제 HTML과 해시의 일치는 배포 워크플로가 검증한다. 메타데이터 누락·변조 시험에는 비상 스위치를 쓰지 않는다. 함수 단위 시험을 먼저 하고, 그다음 운영과 분리된 경로에서 CI로 통합 시험을 한다. 운영 배포에 바로 enforce를 적용하지 않는다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 403(`/design/`)·HTTP 301 응답 | 기본 보안 헤더·CSP | 기본 Report-Only CSP 적용, `server: CloudFront` | 통과(직접 확인) |
| S3 직접 익명 접근 | 거부 | 403 | 통과(직접 확인) |
| 메타데이터 누락·변조 시 기본 CSP 차단 | enforce에서 차단 | 실험 환경 미정 | 미실행 |

- **근거** · [Infra #5 댓글](https://github.com/clockout-tf/haejwo-infra/issues/5#issuecomment-7861696988)
- **남은 작업** · 보안팀에 오류 응답의 `Server: CloudFront`를 기준 충족으로 볼지 확인 요청함(회신 대기). enforce 실험 환경과 일정 결정(CloudFront 함수 테스트 비용 사전검토 포함)

## [Infra #26] EKS KMS 키 삭제 방지와 운영자 알림

- **변경 전후** · EKS Secret 암호화 키에 삭제 방지·변경 알림 없음 → Terraform 삭제 방지 추가, 키 비활성화·삭제 예약·정책 변경·별칭 삭제 시도를 이메일과 비공개 Discord로 알림
- **구현·작업 내용** · Codex가 PR 두 건을 올렸고 관리자가 병합·적용했다. 서울 리전에서 CloudTrail → EventBridge → SNS를 연결하고, Discord는 Lambda로 전달하도록 구성했다. 웹훅은 Secrets Manager에 등록했다. 감사 버킷의 강제 삭제(`force_destroy`)를 꺼 철거 시 보존할 수 있게 했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 규칙과 전달 코드 | 대상 이벤트만 매칭하고 허용된 정보만 전송 | EventBridge 가상 이벤트 16건, Discord 모의 시험 5건 통과 | 통과(Codex 확인) |
| 준비·활성화 plan | 기존 자원 변경 없이 알림 자원 생성 | 준비 단계 15개, Discord 활성화 6개 생성. 두 plan 모두 변경·삭제 0개, 관리자 적용 완료 | 통과(Codex 확인) |
| SNS → Lambda → Discord | 비공개 채널에 시험 메시지 전달 | Lambda 정상 처리, 관리자가 채널에서 시험 메시지 확인 | 통과(관리자 화면 확인) |
| SNS 이메일 | 운영자 두 명의 구독 승인 및 수신 | 마지막 AWS 조회에서 두 건 모두 승인 대기 | 미완료 |
| CloudTrail → EventBridge → Discord | 실제 KMS 관리 이벤트에서 알림까지 전달 | 전체 경로 시험 보류. 운영 키 변경은 실행하지 않음 | 미실행 |

- **근거** · [삭제 방지 PR #31](https://github.com/clockout-tf/haejwo-infra/pull/31), [알림 PR #32](https://github.com/clockout-tf/haejwo-infra/pull/32), [운영 절차](https://github.com/clockout-tf/haejwo-infra/blob/main/docs/26-kms-alert.md)
- **남은 작업** · 이메일 구독 승인과 수신, CloudTrail을 포함한 전체 경로 검증. 업무 S3 백업 키 생성 후 실제 키 ARN을 감시 대상에 추가

## [S3 백업] 업무 파일 버킷 연속 백업 준비

- **변경 전후** · 업무 파일 버킷 백업 없음 → AWS Backup 연속 백업, 백업 전용 KMS 키, 7일 보존 구성을 별도 브랜치에 준비(미적용)
- **구현·작업 내용** · Codex가 업무 버킷의 EventBridge 알림, 백업 저장소·정책과 필요한 권한을 `feat/s3-continuous-backup` 브랜치에 구성해 중간 커밋 `0902d71`로 저장했다. 기능 스위치를 끈 기본값에서는 아무 자원도 바뀌지 않는다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 기본값 전체 plan | 변경 0개 | 변경 0개 | 통과(Codex 확인) |
| 기능 활성화 전체 plan | 업무 버킷 백업 구성만 추가 | 생성 8개, 변경·삭제 0개 | 통과(Codex 확인) |
| 실제 백업과 복원 | 복구 지점 생성과 격리 복원 확인 | 적용·백업·복원 미실행 | 미실행 |

- **근거** · 브랜치 `feat/s3-continuous-backup` `0902d71`, Terraform plan 출력
- **남은 작업** · 병합 후 새 plan 확인, 실제 적용, 최초 복구 지점 생성과 격리 복원 검증

## [운영] 관측 노드 분리와 주말 운영 결정

- **변경 전후** · 서비스 종료 시 관측 스택도 함께 꺼짐, 주말 가동 여부 미정 → 관측 전용 노드를 분리해 24시간 유지하기로 결정, 12/19~20 주말은 가동 중인 AWS 자원을 계속 켜 두기로 결정
- **구현·작업 내용** · 서비스 종료와 관측 유지를 분리하는 절차를 검토했다. WAF는 IPv6를 유지하고 로그의 민감 필드를 가리는 방향으로 검토했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 관측 노드 분리와 복구 | 서비스 중단 중 관측 유지, 격리 복원 확인 | 운영 결정·검토 단계 | 미실행 |
| 12/19~20 주말 운영 | 주말 가동과 비용 기록 | 계속 가동하기로 결정. 실제 종료 시각과 청구 미확인 | 확인 대기 |
| WAF Block 전환 | 제한 응답과 정상 요청 동작 검증 | 전환을 12/20 새벽까지 보류 | 미실행 |

- **근거** · [WAF 이슈 #4](https://github.com/clockout-tf/haejwo-infra/issues/4), [WAF PR #28](https://github.com/clockout-tf/haejwo-infra/pull/28)
- **남은 작업** · 관측 노드 분리 적용과 복구 검증, WAF Block 전환 검증, 주말 가동 비용 기록

## [회원 화면] 스테이징 사용 중 막힌 화면 피드백을 FE [#164](https://github.com/clockout-tf/haejwo-fe/issues/164)에 전달

- **변경 전후** · 화면 문제를 개별로 메모만 함 → FE 화면 개선 이슈에 화면별로 정리해 전달
- **구현·작업 내용** · 업무 데스크(새 업무 시작 위치, 진행 중 업무 분리), 업무 화면(입력 방식별 안내, "입력 선택 종료"·"미승인 실행 종료" 설명, 기밀 등급 선택 방식), 처리 상태 배지(색 대비, `RESULT_UNKNOWN`이 사용자 잘못처럼 보이는 문구), 검토 대기함 배치, 마이페이지 구성으로 나눠 정리했다. 스크린샷 2장을 첨부했다. 동시 진행 1건 제한처럼 API·BE 정책과 관련된 항목은 따로 표시했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 전달 | 이슈 댓글 게시, 이미지 표시 | 게시, 이미지 2장 표시 | 통과(직접 확인) |

- **근거** · [FE #164 댓글](https://github.com/clockout-tf/haejwo-fe/issues/164#issuecomment-7862509172)
- **남은 작업** · 이후 FE `main`(#165~#172)에 업무 데스크와 진행 중 업무 분리 등 일부가 반영됨. 반영 확인은 아래 배포 이후 화면에서

## [회원 FE] FE `main` `d460c18` 워크플로 배포 (계약 v1.22.3)

- **변경 전후** · S3 회원 FE `6b691a6`(오전 수동 배포본, 계약 v1.22.2) → `d460c18`(#165~#172, 계약 v1.22.3)
- **구현·작업 내용** · 배포 전에 BE가 먼저 반영됐는지 확인했다. 실행 중인 BE는 `79bf864`, DB는 `0047_concurrent_workflows (head)`였다. FE가 참조하는 계약 원본은 BE `main` `docs/openapi.yaml`과 SHA-256까지 같았다. 확인 후 워크플로를 실행했다(실행 [50479875884](https://github.com/clockout-tf/haejwo-fe/actions/runs/50479875884), 20:08~20:10). Argo `haejwo-workers` OutOfSync는 STT 워커를 직접 1대로 올린 차이뿐이다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| BE 선반영 | 계약 v1.22.3 BE 실행 중 | `api-79bf864375fd`, DB 0047 head, 최근 3시간 API 오류 0건 | 통과(직접 확인) |
| 배포 전 백업 | HTML 전부 CSP 포함 | 11/11 | 통과(직접 확인) |
| 배포 후 | CSP 해시 일치, 응답 200 | 4페이지 해시 일치, 페이지 11개·health 200, 새 계약 필드가 든 청크 제공 확인 | 통과(직접 확인) |
| 화면 동작 | 업무 데스크·업무 화면 정상 | 미확인 | 미실행 |
| 원복 | — | 같은 날 원복 시험 통과(위 #24 블록). 이번 배포에서는 실행하지 않음 | 미실행 |

- **근거** · 워크플로 실행 로그, S3 객체 메타데이터, 사이트 응답
- **남은 작업** · 화면 확인. BE 반영은 아직 관리자가 직접 해야 한다(Argo 자동 Sync 꺼짐, 마이그레이션 수동). FE는 FE 팀이 같은 워크플로를 직접 실행할 수 있다
