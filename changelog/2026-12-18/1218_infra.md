# 2026-12-18 인프라 변경 기록

| 항목    | 내용                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 기록 범위 | 2026-12-18 한국 시간 09:34~22:16 · NAT apply 부분 삭제 사고, 서비스 데이터 보존 검증, AI 컨텍스트 한도, 회원 FE·운영자 이미지 재배포, DB 마이그레이션, 백업 서명 키 설정, 보안 헤더·CSP Report-Only, EKS Secret KMS, KMS 키 보호 검토, Flow Logs·Trivy 점검, Argo 워커 PVC 허용, 회원 FE 배포 권한 분리, 운영 종료 총 13건                                                                                                                                                                                                                                                                                                      |
| 기준 버전 | `haejwo-infra` `main` `53ca2e6`(이날 PR [#19](https://github.com/clockout-tf/haejwo-infra/pull/19)·[#20](https://github.com/clockout-tf/haejwo-infra/pull/20)·[#21](https://github.com/clockout-tf/haejwo-infra/pull/21)·[#25](https://github.com/clockout-tf/haejwo-infra/pull/25), `feat/5-csp-report-only`·`fix/argocd-service-allow-pvc`·`feat/24-fe-deploy-oidc` 병합), BE 실행 이미지 `api-313fb473e52c`, RDS `alembic_version` `0045_support_ticket_parity`, 회원 FE S3 정적 빌드 FE `d7f9886`, 운영자 이미지 `haejwo-operator@sha256:c49f2df5…`(FE `d7f9886`) |
| 검증 기준 | "통과(직접 확인)"은 작업 중 Claude가 클러스터·AWS·GitHub를 읽기 전용으로 조회한 결과다. Terraform apply, Argo Sync, DB 마이그레이션, 노드 start/stop, ruleset 변경은 관리자가 실행했다. Terraform plan은 apply 전에 Claude가 실행해 결과를 확인했다. S3 반영·GHCR 발행·FE 저장소 변수 등록·PR 생성은 관리자 승인 후 Claude가 실행했다                                                                                                                                                                                                                                                                                                  |
| 관련 기록 | [전날 인프라 기록](../2026-12-17/1217_infra.md), [같은 날 Docs 기록](1218_docs.md)                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |


## [사고] NAT 켜기 apply에서 미병합 브랜치 자원 5개가 함께 삭제됨

- **변경 전후** · 12/17에 미병합 브랜치에서 apply한 RDS 조사 터널·임시 CloudWatch 로그 자원이 클라우드에 남아 있었음 → 09:34 main 기준 NAT 켜기 apply가 이 자원을 코드에 없는 자원으로 보고 삭제(`2 add·6 destroy`). 임시 로그 그룹의 로그도 함께 삭제됨. 터널 IAM 사용자 1개는 활성 액세스 키 때문에 삭제 실패
- **구현·작업 내용** · plan 결과를 확인하지 않은 채 apply 명령을 안내한 것이 원인이다. 관리자가 터널 액세스 키를 삭제하고 다시 apply해 IAM 사용자를 정리했다. 클러스터에 남은 `haejwo-temp-fluent-bit` Helm 릴리스도 제거했다. `admin.auto.tfvars`의 미사용 변수 `be_db_tunnel_expires_at`을 지웠다. NAT·경로는 정상 생성됐다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 정리 후 main 기준 plan | 변경 없음 | `No changes` | 통과(직접 확인) |
| 서비스 영향 | 앱·DB 무관 | 삭제 자원은 조사·임시 로그용. 앱 경로 영향 없음 | 통과(직접 확인) |

- **근거** · 09:34 apply 출력, 정리 후 plan
- **남은 작업** · 재발 방지: apply 명령을 안내하기 전에 반드시 main 기준 plan을 먼저 확인한다. 브랜치에서 apply한 자원은 병합하거나 즉시 정리한다. RDS 조사 터널 브랜치는 재요청 대비로 남겨 두었다

## [Infra #6] 워커 노드 1→0→1 후 Elasticsearch 색인 보존·Redis 초기화 확인 (C단계)

- **변경 전후** · B단계까지 확인(노드 0대 상태에서 ES 볼륨 보존) → C단계: 노드 기동 후 같은 EBS 볼륨이 다시 붙고 ES 색인이 그대로 남는지 확인
- **구현·작업 내용** · 09:55 노드·RDS 기동 뒤 노드, PV, Pod, ES 색인 목록·문서 수, Redis keyspace를 조회했다. ES 전체 재색인 명령은 BE에 별도로 요청했다([BE #286](https://github.com/clockout-tf/haejwo-be/issues/286)).

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 노드 0대 동안 | ES 볼륨 보존 | EBS 20GiB `available`로 남음(2a) | 통과(직접 확인) |
| 볼륨 재연결 | 같은 볼륨이 새 노드에 붙음 | 같은 볼륨, PVC `Bound` | 통과(직접 확인) |
| ES 색인 | 색인이 새로 만들어지지 않음 | 문서 33건, 색인 생성 시각(12/16) 그대로. 종료 직전 문서 수 기준값이 없어 생성 시각으로 판단 | 통과(직접 확인) |
| Redis | 초기화(보안팀 A안) | 재기동 뒤 비워짐 | 통과(직접 확인) |
| 검색·업로드·알림 | 정상 동작, 업로드 후 색인 +1 | 화면 정상, ES 34건 | 통과(관리자 화면 확인) |
| 용량 | 12/28까지 여유 | ES 20GiB 중 16.5MB, Redis 200MB 한도 중 2MB | 통과(직접 확인) |

- **근거** · [Infra #6](https://github.com/clockout-tf/haejwo-infra/issues/6) 정리 댓글
- **남은 작업** · 완료 조건 5개 중 Redis 선택·EBS CSI·1→0→1 검증은 충족. ES 전체 재색인 경로는 BE #286(미착수)이 구현돼야 충족되고, 원복·복구 절차도 그 명령 이름을 채워야 끝난다. 이슈는 열어 둔다. 보안팀이 요청한 Redis Pod 재생성 횟수 지표는 관제 스택 배포 때 반영. 12/28 정리 때 ES 볼륨 삭제

## [Infra #17] AI 컨텍스트 한도 32000 → 1000000

- **변경 전후** · `haejwo-be-runtime` Secret의 `AI_CONTEXT_LIMIT`·`REVIEW_AI_CONTEXT_LIMIT`가 임시값 32000이라 긴 문서의 생성·검수가 호출 전 검사에서 막힘 → 두 값 1000000
- **구현·작업 내용** · 10:41 관리자가 Secret 두 값을 patch하고 API·워커 3종·Beat 5개 Deployment를 재시작했다. 값은 출력하지 않고 설정 여부만 확인했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 재시작 후 Pod | 5개 모두 새 값 | 5개 Pod 환경 변수 반영, health 200 | 통과(직접 확인) |
| 생성·검수 | 새 실행에서 성공 | 12:15 생성·검수 성공 | 통과(BE 확인) |

- **근거** · [Infra #17](https://github.com/clockout-tf/haejwo-infra/issues/17)(13:06 BE가 닫음)
- **남은 작업** · 없음. 클러스터를 다시 만들 때 Secret 재생성 스크립트가 두 값을 포함하도록 반영함

## [회원 FE·운영자 이미지] S3 정적 빌드와 운영자 이미지를 FE `d7f9886`으로 교체 (#20)

- **변경 전후** · 회원 화면 입력 목록에서 "서버 데이터 형식이 계약과 다릅니다" 오류. S3가 FE `b5e1057` 빌드로 남아 있어 BE가 보내는 `classification` 필드를 옛 계약(`additionalProperties: false`)이 거부함 → FE `d7f9886` 정적 빌드 반영 후 오류 해소. 운영자 이미지도 `b5e1057` → `d7f9886`
- **구현·작업 내용** · 버킷 버전 관리가 꺼져 있어 기존 산출물 3,024개(74MB)를 관리자 로컬에 백업했다. 그다음 `apps/user` `static-export` 빌드를 3단계 sync로 반영했다(`--delete` 미사용, 10:46). 운영자 이미지는 linux/amd64로 빌드·검사해 GHCR에 발행했고(`sha256:c49f2df5…`), PR #20으로 digest를 고정했다. 관리자가 병합 후 Sync했다(10:58).

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 정적 빌드 계약 | `InputItem`에 `classification` 포함 | 포함 | 통과(로컬) |
| 산출물 | 비밀값·소스맵 0건 | 0건 | 통과(로컬) |
| 운영자 이미지 경계(`verify-app-image.mjs operator`) | 회원 전용 소스·계약 미포함 | `PASS` | 통과(로컬) |
| 배포 후 | 입력 목록 정상 표시, 운영자 Pod Ready | 오류 해소, Pod Ready | 통과(관리자 확인) |

- **근거** · PR [#20](https://github.com/clockout-tf/haejwo-infra/pull/20), FE CI(main `d7f9886` success)
- **남은 작업** · 회원 FE 수동 배포는 Infra #24로 GitHub Actions 전환 중(아래)

## [보안팀 요청] 보고서 생성 불가 → DB 마이그레이션 `0043 → 0045`

- **변경 전후** · BE 이미지 `313fb47` Sync 때 마이그레이션이 빠져 `extract_document`가 `ProgrammingError`(→ `INTERNAL_ERROR`)로 실패 → `0045_support_ticket_parity` 반영 후 정상
- **구현·작업 내용** · 이미지 head(`0045`)와 DB(`0043_merge_0042_heads`)가 다른 것을 확인했다. 빠진 revision은 `0043_classification_policy`(기밀 등급 테이블 4개·감사 trigger), `0044_owner_confirmation`, `0045_support_ticket_parity`다. 관리자가 `haejwo-db.sh`로 `image → snapshot → migrate → verify`를 실행했다(스냅샷 `haejwo-dev-pre-migration-20261218-110816`, 11:12 완료). 이후 보안팀 측정에서 `attachInputUpload` 422가 계속됐다. BE #271부터 본문에 `initial_classification`이 필수인데 측정 요청에 없어서였다. 보안팀에 이 판단을 전달했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| DB 버전 | `alembic_version` = 이미지 head | `0045_support_ticket_parity`, `classification_*` 테이블 4개 | 통과(직접 확인) |
| 워커 오류 | `ProgrammingError` 0건 | 마이그레이션 후 0건 | 통과(직접 확인) |
| 보안팀 재측정 | 업로드·추출·생성 진행 | 13:05 업로드 정상, `generate_report`가 민감정보 차단(`SENSITIVE_DATA_BLOCKED`)으로 정상 동작 | 통과(보안팀 측정) |

- **근거** · `scripts/haejwo-db.sh` 실행 결과, 워커 로그, API 접근 로그
- **남은 작업** · 같은 실수를 막기 위해 "migration → Sync" 순서를 PR [#21](https://github.com/clockout-tf/haejwo-infra/pull/21)로 문서화하고 병합함. 마이그레이션 전 RDS 수동 스냅샷 3개(12/14·12/17·12/18) 정리 여부 결정

## [BE 런타임] 백업 서명 KMS 키 ARN을 Secret에 추가

- **변경 전후** · 12:49 `prepare_backup`이 `INTEGRATION_UNAVAILABLE`("별도 백업 서명 KMS 키 ARN을 설정하세요")로 실패. 키와 IRSA 권한은 있었지만 Secret에 `BACKUP_SIGNING_KEY_ID`·`BACKUP_VERIFY_KEY_IDS`가 없었음 → 13:15 두 값 추가
- **구현·작업 내용** · BE 서명 코드가 요구하는 조건(ARN 형식, 파일 암호화 키와 다른 키)을 확인했다. 그다음 키(`SIGN_VERIFY`, `RSA_2048`, Enabled)와 IRSA `BackupSigning` 정책 연결을 조회했다. 관리자가 Secret에 두 값을 넣고 5개 Pod를 재시작했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 재시작 후 Pod | 5개 모두 두 값 존재 | 존재, health 200 | 통과(직접 확인) |
| 백업 재실행 | `prepare_backup` 성공 | 아직 재실행하지 않음 | 미실행 |

- **근거** · 실패 Job 오류 정보, KMS·IAM 조회
- **남은 작업** · 화면에서 백업 재실행 후 성공 확인

## [Infra #19·#5] 보안 헤더 적용 확인, 회원 FE CSP Report-Only 반영

- **변경 전후** · 보안 헤더 PR #19 병합 후 적용 여부 미확인 → 13:2x 전체 plan `No changes`, 실제 응답에서 페이지·API 보안 헤더와 API `Server: CloudFront` 확인. 회원 FE CSP는 기본 정책만 있음 → 페이지별 인라인 스크립트 해시를 S3 메타데이터 `csp`로 받아 `Content-Security-Policy-Report-Only`로 내보내는 CloudFront Function 반영(B'안, `feat/5-csp-report-only` 병합)
- **구현·작업 내용** · 관리자가 Report-Only 브랜치를 apply하고 main에 병합했다. HTML 11개·URL 30개 응답과 비로그인 Chrome 흐름을 점검해 결과를 #5에 공유했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| #19 헤더 | 페이지·API 응답에 보안 헤더 | 확인 | 통과(직접 확인) |
| Report-Only 헤더 | 페이지마다 해시가 그 페이지의 인라인 스크립트와 일치 | `/`·`/support/`·`/privacy/`·`/terms/` 일치 | 통과(직접 확인) |
| 로그인 후 흐름 | 위반 보고 관찰 | 아직 하지 않음 | 미실행 |

- **근거** · PR [#19](https://github.com/clockout-tf/haejwo-infra/pull/19), [Infra #5](https://github.com/clockout-tf/haejwo-infra/issues/5) 결과 댓글
- **남은 작업** · 로그인 후 관찰, 스타일 허용 범위를 보안팀과 확정. 강제 적용은 Infra #24 완료 뒤(배포 권한을 좁힌 다음)

## [Infra #2] EKS Secret 봉투 암호화에 전용 고객 관리 KMS 키 연결 (#25)

- **변경 전후** · EKS Secret은 AWS 기본 봉투 암호화만 사용(Trivy AWS-0039) → 전용 키 `alias/haejwo-dev-eks-secrets`(자동 회전, 삭제 대기 30일) 연결, 기존 Secret 재암호화
- **구현·작업 내용** · 스위치 변수 `enable_eks_secrets_cmk`(기본 false)로 키·alias·클러스터 역할 정책을 추가했다. 클러스터에는 `encryption_config`만 바뀐다. 관리자 apply 후 14:59 연결이 시작돼 15:15에 `Successful`이 됐다. 이어서 기존 Secret 16개에 annotation을 붙여 새 키로 다시 썼다. 이 연결은 AWS 제약상 되돌릴 수 없다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| plan | 클러스터 교체 없음 | `3 add·1 change·0 destroy`, 클러스터 in-place | 통과(직접 확인) |
| 연결 | `encryptionConfig`에 새 키 | 15:15 `Successful`, 키 ARN 일치 | 통과(직접 확인) |
| 재암호화 | 전체 Secret | 16/16 | 통과(직접 확인) |
| 서비스 | 무중단 | 클러스터 `ACTIVE`, Pod 전부 Running, health 200 | 통과(직접 확인) |
| Trivy AWS-0039(`--tf-vars`로 실제 변수값) | PASS | PASS | 통과(로컬) |

- **근거** · PR [#25](https://github.com/clockout-tf/haejwo-infra/pull/25), [Infra #2](https://github.com/clockout-tf/haejwo-infra/issues/2)(15:29 보안팀 종결). 같은 이슈에서 BE 배포 키가 조직 단위 secret에 없고 `haejwo-be` 저장소에만 있음을 확인함
- **남은 작업** · 12/28 정리 순서: 클러스터 삭제 → 키 삭제 예약(반대로 하면 클러스터 복구 불가)

## [KMS 키 보호] 삭제 방지·삭제 시도 알림 요청 검토 → `prevent_destroy` 추가, 알림은 #26

- **변경 전후** · 보안 담당 구두 요청 "키가 삭제되면 복구가 안 되니 삭제를 막고 삭제 시도를 알려 달라" → 검토 결과 세 가지로 정리
- **구현·작업 내용** · AWS 문서로 확인한 사실: KMS 키는 즉시 삭제되지 않는다(7~30일 대기, 그 사이 취소 가능). 실제 위험은 비활성화·삭제 예약 순간 클러스터가 장애 상태가 되는 것이다. 키 정책 Deny는 같은 관리자가 풀 수 있고, SCP는 이 계정에서 쓸 수 없다. 그래서 "삭제 불가" 설정은 하지 않았다. 대신 ① Terraform `prevent_destroy`로 실수 삭제를 막았다(브랜치 `feat/2-kms-prevent-destroy`) ② 키를 잃었을 때를 대비해 수동 Secret 11개의 재생성 경로를 정리하고 Secret 생성 스크립트를 실제 19개 키와 맞췄다 ③ 알림은 CloudTrail trail이 새로 필요해 별도 이슈로 분리했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| `prevent_destroy` plan | 변경 없음 | `No changes` | 통과(직접 확인) |
| 키 삭제 시도 plan(스위치 false) | 거부 | `Instance cannot be destroyed` | 통과(직접 확인) |
| 알림 | — | 수신 채널·시점 미정 | 미실행 |

- **근거** · [Infra #26](https://github.com/clockout-tf/haejwo-infra/issues/26), [Infra #7](https://github.com/clockout-tf/haejwo-infra/issues/7) 링크 댓글
- **남은 작업** · K1 브랜치 PR·병합(12/28에는 이 줄을 먼저 뺌). #26 보안팀 의견 후 trail 비용 확정

## [Infra #3] VPC Flow Logs 검증 결과 공유, Trivy 설정 검사 8건 공유

- **변경 전후** · 이전 VPC에서 Flow Log `ACTIVE`·전달 `SUCCESS`까지만 확인 → 현재 VPC Flow Log `ACTIVE`·보관 7일, `REJECT` 기록 실제 조회, Trivy AWS-0178 PASS
- **구현·작업 내용** · Trivy 0.77.0을 설치해 `terraform/`을 검사했다. 실패 8건은 CRITICAL AWS-0040(EKS 공개 엔드포인트, 관리자 IP 2개로 제한), HIGH AWS-0039(이날 #2로 해소)·AWS-0164 ×2, MEDIUM AWS-0038 ×2, LOW AWS-0017 ×2다. 각각 이유를 붙여 12/28까지 유지하겠다고 보안팀 2명을 태그해 #3에 공유했다. 검사 중 `gpu-spot` 노드 그룹이 public 서브넷을 쓰는 것을 발견해 함께 공유했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Flow Log | `ACTIVE`, 거부 트래픽 기록 | 확인(외부 스캔 `REJECT` 기록) | 통과(직접 확인) |
| Trivy AWS-0178 | PASS | PASS | 통과(로컬) |

- **근거** · [Infra #3](https://github.com/clockout-tf/haejwo-infra/issues/3) 댓글 2개
- **남은 작업** · 보안팀 직접 조회·관제 연동(SR-12) 확인 후 닫기. `gpu-spot` private 서브넷 이동은 GPU 사용 전에 검토. 실제 변수값으로 검사하면 CloudFront·RDS 항목이 추가로 보여 별도 검토

## [Argo CD] `haejwo-service` 프로젝트에 PersistentVolumeClaim 허용

- **변경 전후** · STT 모델 캐시 PVC `haejwo-stt-model-cache`가 들어간 뒤 `haejwo-workers` Sync가 `resource :PersistentVolumeClaim is not permitted in project haejwo-service`로 실패했고, 관리자 롤백이 12/17 리비전으로 돌아가 워커 이미지가 API·DB보다 뒤처짐 → AppProject에 PVC 허용, workers를 main으로 Sync
- **구현·작업 내용** · Argo 컨트롤러 로그에서 원인을 찾았다. AppProject는 Argo가 관리하지 않는 파일이라 관리자가 `kubectl apply`로 먼저 적용했다. Git(`platform/argocd/projects/service.yaml`)도 같은 내용으로 맞췄다(`fix/argocd-service-allow-pvc` 병합).

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Git과 실제 AppProject | 차이 없음 | `kubectl diff` 차이 없음 | 통과(직접 확인) |
| workers Sync | Synced, 워커 4개 같은 이미지 | Synced, 4개 모두 `313fb47` | 통과(직접 확인) |
| PVC | Bound | `Pending`(쓰는 Pod가 생겨야 볼륨 생성, STT 워커 0대) → Argo health `Progressing` | 예상대로(STT 기동 시 해소) |

- **근거** · Argo 컨트롤러 로그, Argo 동기화 이력
- **남은 작업** · STT 워커를 켤 때 PVC Bound·EBS 생성 확인

## [Infra #24] 회원 FE 배포를 GitHub Actions OIDC 전용 역할로 분리

- **변경 전후** · 회원 FE는 관리자 전체 권한으로 노트북에서 수동 sync → GitHub Actions가 1시간짜리 임시 권한으로 배포하는 구조 준비. 역할 `haejwo-dev-fe-deploy`는 FE 저장소 main만 신뢰한다. 권한은 회원 버킷 목록·읽기·쓰기와 회원 CloudFront 무효화뿐이다(삭제·CloudFront 설정 변경 불가)
- **구현·작업 내용** · `terraform/frontend-deploy.tf`를 추가했다(GitHub OIDC 공급자, 역할, 인라인 정책, 스위치 기본 false). FE 저장소는 GitHub 불변 subject를 써서 신뢰 조건을 `repo:clockout-tf@360479863/haejwo-fe@1476996430:ref:refs/heads/main`으로 맞췄다. 역할 설명은 영어로 바꿨다(IAM 제약). 관리자 apply 후 FE 저장소 변수 `AWS_FE_DEPLOY_ROLE_ARN`·`FE_DISTRIBUTION_ID`를 등록했다. FE PR [#157](https://github.com/clockout-tf/haejwo-fe/pull/157)에는 수동 배포 워크플로, CSP 매니페스트 스크립트, CODEOWNERS를 넣었다. 워크플로 순서는 빌드 → 점검 → 덮어쓸 파일 백업(HTML 메타데이터 포함) → 자산 → HTML(`csp` 메타데이터)을 마지막에 → 페이지별 해시 검증이다. 관리자가 FE ruleset `protect-push`에서 Code Owners 리뷰를 켰다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| plan | 추가만, 삭제 없음 | `3 add·0 change·0 destroy` | 통과(직접 확인) |
| apply 후 역할 | 신뢰 조건·권한이 설계와 같음 | sub·aud 일치, 인라인 정책 3문장, 관리형 정책 0 | 통과(직접 확인) |
| 잘못된 subject 형식 | plan에서 거부 | `Invalid value for variable` | 통과(직접 확인) |
| 워크플로 검증 단계(운영 사이트) | 해시 일치 시 통과, 헤더 없으면 실패 | Report-Only 4페이지 일치 / 강제 헤더 기준 4개 실패(exit 1) | 통과(로컬) |
| FE PR CI | 필수 검사 통과 | 6개 통과 | 통과(직접 확인) |
| ruleset | Code Owners 리뷰 필수 | `require_code_owner_review=true` | 통과(직접 확인) |
| 실제 배포·원복 | 워크플로로 배포 후 원복 | PR 병합 전 | 미실행 |

- **근거** · [Infra #24](https://github.com/clockout-tf/haejwo-infra/issues/24), FE PR [#157](https://github.com/clockout-tf/haejwo-fe/pull/157)
- **남은 작업** · #157 승인(작성자 본인 승인 불가)·병합 → 첫 수동 배포·원복 시험 → 사람의 회원 S3 직접 쓰기 권한 회수 범위 결정 → #5에 공유 후 강제 CSP 검토. 배포 버튼은 FE 저장소 Write 권한자 누구나 누를 수 있어, BE 연동 배포를 인프라가 실행하는 것은 운영 규칙이다. actionlint 미실행

## [운영] 퇴근 종료 — 노드 0대, NAT 삭제, RDS 중지

- **변경 전후** · 09:55~22:07 가동(노드 `general-private`·`stt-cpu`, RDS, NAT) → 노드 0대, NAT 삭제, RDS 중지
- **구현·작업 내용** · 관리자가 `stt-cpu-down` → `NODE_GROUP=general-private stop` → `nat-off-check`를 실행하고, `enable_worker_nat = false`로 바꿨다. Claude가 plan(`2 destroy`: NAT 게이트웨이·경로)을 확인한 뒤 관리자가 apply했다. 첫 apply는 관리자 PC의 일시적 DNS 오류로 변경 없이 멈췄고, 재실행해 완료했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 노드 | 0대 | 노드 그룹 3개 desired 0, 실행 중 EC2 0 | 통과(직접 확인) |
| NAT | 삭제, EIP 유지 | 22:15:39 삭제, EIP 미연결 유지 | 통과(직접 확인) |
| RDS | 중지 | 22:16 `stopping` | 통과(직접 확인) |
| 종료 후 plan | 변경 없음 | `No changes` | 통과(직접 확인) |

- **근거** · `haejwo-ops.sh` 실행 결과, EC2·NAT·RDS 조회
- **남은 작업** · 이날 가동 12h 12m으로 계획(9h)보다 3h 12m 초과
