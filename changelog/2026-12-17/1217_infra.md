# 2026-12-17 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-17 한국 시간 · BE 새 이미지 장애 롤백, DB 마이그레이션·AI 설정 반영, 운영자 이미지 교체 2회, 회원 FE 재배포, `worker-long` Recreate 전환, GPU Spot 코드 main 반영, 미병합 브랜치 3건 총 7건 |
| 기준 버전 | `haejwo-infra` `main` `277e71a`(이날 PR [#12](https://github.com/clockout-tf/haejwo-infra/pull/12) `9dbcb78`, [#13](https://github.com/clockout-tf/haejwo-infra/pull/13) `ba9e223`, [#14](https://github.com/clockout-tf/haejwo-infra/pull/14) `59c70cd`), BE 이미지 `api-c067b6f09ca5-49956541969-1`, 운영자 이미지 `haejwo-operator@sha256:3c80a33b…`(FE `b5e1057`), 회원 FE S3 정적 빌드 FE `b5e1057`, RDS `alembic_version` `0043_merge_0042_heads` |
| 검증 기준 | "통과(직접 확인)"은 작업 중 Claude가 클러스터·AWS를 읽기 전용으로 조회한 결과다. 롤백·Sync·마이그레이션·Secret 반영·PR 머지는 관리자가 실행했다. 이미지 GHCR 푸시와 S3 반영은 관리자 승인 후 Claude가 실행했다. 보고서 생성 성공은 보안팀 측정 결과로 판정했다 |
| 관련 기록 | [전날 인프라 기록](../2026-12-16/1216_infra.md), [같은 날 Docs 기록](1217_docs.md), [Infra #11](https://github.com/clockout-tf/haejwo-infra/issues/11) |


## [Infra #11 · 장애] BE 새 이미지가 마이그레이션 없이 Sync되어 추출 작업 미소비 → 직전 이미지로 롤백

- **변경 전후** · 09:42께 BE 이미지 `api-7b5d6d7ba625`(자동 이미지 커밋 `e101db4`)가 Sync됨 → control 워커의 dispatch가 `company_purge_tasks` 테이블이 없어 매번 실패했고, `extract_document`가 long 큐에 한 번도 올라가지 않음. 새 API Pod는 런타임 의존성 `pypdf` 누락으로 기동 실패 → 관리자가 Argo에서 직전 이미지 `api-2963fe895aa4`로 롤백
- **구현·작업 내용** · 보안팀이 "워커가 추출 작업을 소비하지 않는다"고 신고했다. 노드 용량 문제가 아님을 Pod·이벤트·로그 조회로 확인했고, 원인을 DB 스키마 불일치(RDS `0019` ↔ 이미지 head `0043`, 24단계 미적용)로 좁혔다. 롤백 직후 health 200을 보안팀에 공유했고, 10:38에 dispatch·recover 성공을 확인했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 롤백 후 API | health 200 | 200 | 통과(직접 확인) |
| 롤백 후 작업 분배 | dispatch·recover 성공, 추출 작업 소비 | 10:38 dispatch·recover `succeeded` | 통과(직접 확인) |

- **근거** · [Infra #11](https://github.com/clockout-tf/haejwo-infra/issues/11), control 워커·API Pod 로그
- **남은 작업** · 이미지 자동 커밋은 마이그레이션 자동 실행을 뜻하지 않는다. BE 이미지에 새 migration이 있으면 **migration → API·Workers Sync** 순서를 지킨다. 이 순서를 적은 배포 문서는 로컬 브랜치 `docs/deploy-migration-order`(`54eb42f`)에만 있고 원격에 푸시하지 않았다

## [Infra #11] DB 마이그레이션 `0019 → 0043`, BE `c067b6f` 반영, 워커 AI 설정 6개 추가

- **변경 전후** · RDS `0019_workflow_preference_index`, 롤백 이미지, 보고서 생성이 `AI_PROVIDER_CONFIG_UNAVAILABLE`로 종료 → RDS `0043_merge_0042_heads`, `pypdf`를 고친 BE `api-c067b6f09ca5-49956541969-1`, 보고서 생성 성공
- **구현·작업 내용** · 새 이미지로 API를 먼저 Sync하자 `report_templates.owner_company_id` 열이 없어 새 Pod가 Ready가 되지 않았다. 이전 Pod가 계속 응답했고, Workers Sync는 보류했다. 관리자가 `haejwo-db.sh`로 `image → snapshot → migrate → verify`를 실행했다(스냅샷 `haejwo-dev-pre-migration-20261217-112935`). 이어서 API·Workers를 Sync했다. 워커 설정을 조회해 보니 `AI_ADAPTER=auto`·테스트 어댑터 꺼짐으로 실제 OpenAI 경로는 맞았다. 하지만 비용 한도 계산에 필요한 컨텍스트 한도와 입력·출력 단가 값이 0이어서 호출 전 검사에서 막혔다. 관리자가 `haejwo-be-runtime` Secret에 `AI_CONTEXT_LIMIT`, `AI_INPUT_PRICE_MICROUSD_PER_MILLION`, `AI_OUTPUT_PRICE_MICROUSD_PER_MILLION`과 같은 세 값의 `REVIEW_` 항목을 추가했다(컨텍스트 한도 32000은 임시값). 비밀값은 출력하지 않고 설정 여부만 확인했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| DB 버전 | `alembic_version` = 이미지 head | `0043_merge_0042_heads` | 통과(직접 확인) |
| 앱 Pod | API·Worker 3종·Beat가 같은 이미지로 Ready | 모두 `c067b6f09ca5`, Ready | 통과(직접 확인) |
| Secret | AI 설정 6개 존재 | 17개 키, 6개 추가 확인 | 통과(직접 확인) |
| 보고서 생성 | 새 run에서 `generate_report` 성공 | 보안팀 새 run 성공 보고 | 통과(보안팀 측정) |

- **근거** · [Infra #11](https://github.com/clockout-tf/haejwo-infra/issues/11), `scripts/haejwo-db.sh`, 워커 Pod 안의 `Config()` 조회(11:2x)
- **남은 작업** · 컨텍스트 한도 32000 확정(BE). 회사 소유 작업의 AI 차단 정책 확인(BE). 마이그레이션 전 스냅샷과 12/14 스냅샷의 정리 여부 결정(보관 기간만큼 스냅샷 저장 비용 발생 가능)

## [운영자 이미지] FE 앱 격리(`b6f7604`)와 운영 콘솔 디자인(`b5e1057`) 반영, 운영자 API를 BE `c067b6f`로 맞춤 (#12·#14)

- **변경 전후** · 운영자 이미지 `sha256:c13b04d3…`(FE `2e244c0`), 운영자 API는 롤백 전 BE `2963fe` → 13:0x `sha256:a42a1e64…`(FE `b6f7604`) → 오후 `sha256:3c80a33b…`(FE `b5e1057`). 운영자 API는 회원 API와 같은 `c067b6f`
- **구현·작업 내용** · FE #108로 `apps/user`·`apps/operator`가 분리되어 `scripts/build-operator.sh`를 새 구조에 맞게 고쳤다(빌드 단계 `runner`, 실행 파일 `/app/server.js`). linux/amd64로 로컬 빌드하고 점검한 뒤 GHCR에 푸시했다. `prepare-operator.py pin`은 `origin/main` 기준 브랜치에서 실행해야 회원 API와 같은 BE로 고정된다. 처음 오래된 브랜치에서 실행해 BE가 `2963fe`로 고정됐고, 다시 실행해 바로잡았다. 관리자가 PR을 머지하고 `haejwo-operator`를 Sync했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 이미지 경계(FE CI와 같은 `verify-app-image.mjs operator`) | 회원 전용 소스·계약 미포함 | 두 이미지 모두 `PASS` | 통과(로컬) |
| 이미지 내 비밀값 | 0건 | `.env*`·`*.pem`·`*.key`·자격 증명·소스맵 0건 | 통과(로컬) |
| 네트워크 차단 실행 | Next·Gateway 응답, 보안 헤더, 경로 우회 거부 | 200, CSP nonce·HSTS 300·no-referrer, `/%2e%2e/etc/passwd` 404 | 통과(로컬) |
| 배포 후 Pod·이미지 | 3/3 Ready, api `c067b6f` | #12 `…-9nfgq`, #14 `…-w58sk` 3/3, 재시작 0, 이미지 일치 | 통과(직접 확인) |
| 운영자 로그인·기능 | 로그인 후 운영자 API 200 | 로그인 전 401, 로그인 후 `getMe`·`getOpsUsage` 200, 관리자 기능 확인 | 통과(관리자 실행) |
| 취약점 스캔 | — | 스캐너 미설치, 외부 전송형 스캔은 미실행 | 미실행 |

- **근거** · PR [#12](https://github.com/clockout-tf/haejwo-infra/pull/12)·[#14](https://github.com/clockout-tf/haejwo-infra/pull/14), FE `Frontend app isolation` CI(main `b6f7604`·`b5e1057` success)
- **남은 작업** · 운영자 이미지 GHCR 발행이 아직 수동(`build-operator.sh`)이다. 이미지 취약점 스캔 미도입. 운영자 Pod를 포함한 stop→start 복구 시험은 미실행

## [회원 FE] S3 정적 빌드가 12/14 그대로라 계약 오류 → FE `b5e1057` 재빌드·반영

- **변경 전후** · 회원 화면에 "서버 데이터 형식이 계약과 다릅니다" 오류가 났다. S3 `index.html`이 12/14 10:59 빌드였고, BE `c067b6f`가 보내는 새 필드(템플릿 5개 필드, `company_contexts`)를 옛 계약(`additionalProperties: false`)이 거부함 → FE `b5e1057` 정적 빌드 반영 후 오류 해소
- **구현·작업 내용** · 회원 FE S3는 CI가 자동으로 배포하지 않고 수동 sync로만 바뀐다는 것을 확인했다. FE `b5e1057`의 회원 앱 API 계약이 BE `c067b6f`와 맞는지, FE CI가 전부 success인지 확인했다. 그다음 `apps/user` Dockerfile의 `static-export` 타깃으로 빌드했다(파일 3,007개). 버킷 버전 관리가 꺼져 있어 기존 객체 3,001개를 관리자 로컬에 백업한 뒤, 12/14 배포 절차의 3단계 sync로 반영했다(`--delete` 미사용).

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| S3 반영 | 새 `index.html` | last-modified 05:40:46 UTC(14:40 KST) | 통과(직접 확인) |
| 주요 경로 | 200 | 주요 10개 경로 200, 배포 JS에 새 계약 필드 포함 | 통과(직접 확인) |
| 화면 오류 | 계약 오류 해소 | 새로고침 후 오류 없음 | 통과(관리자 실행) |

- **근거** · S3 객체 메타데이터, FE `b5e1057` CI 결과
- **남은 작업** · 회원 FE 배포 자동화 없음. BE 이미지가 바뀌면 S3 `index.html` 빌드 시점을 확인해 함께 반영한다. 버킷 버전 관리 여부는 미정이며 그때까지 반영 전 백업한다. 업로드 요청·저장 증가분은 1센트 수준으로 추정한다

## [Infra #11] `worker-long` 배포 방식을 Recreate로 변경 (#13)

- **변경 전후** · `RollingUpdate` 때문에 단일 노드에서 새 Pod가 이전 Pod의 CPU 요청(500m)이 풀릴 때까지 Pending → 이전 Pod가 완전히 종료된 뒤 새 Pod를 만드는 `Recreate`(`haejwo-beat`와 같은 방식)
- **구현·작업 내용** · `apps/haejwo-workers/workers.yaml`에서 전략만 바꿨다(`1706c4f`). Pod 템플릿은 그대로라 Sync할 때 재시작되지 않는다. 관리자가 머지·Sync한 뒤, 진행 중인 long 작업이 0건일 때 13:56 `rollout restart`로 교체를 시험했다. 단일 replica라 long 큐 공백은 두 방식이 같고, Recreate는 소비자가 겹치지 않는다. 노드 증설이 없어 비용은 $0이다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Sync | 전략만 변경, 재시작 없음 | `spec.strategy = Recreate`, Synced·Healthy, 재시작 없음 | 통과(직접 확인) |
| 교체 순서 | 이전 Pod 종료 뒤 새 Pod 생성, Pending 없음 | 13:56:27 종료 시작 → :29 새 Pod 스케줄 → :37 Redis 연결, `Insufficient cpu` 0건 | 통과(직접 확인) |
| long 큐 공백·구독 | 진행 작업이 없을 때 수십 초 이내, long 큐 구독 | 약 11초, `inspect active_queues`에서 `long` 구독 확인 | 통과(직접 확인) |
| 진행 중 작업이 있을 때 | 최대 300초 대기 후 재전달, 중복 없음 | 시험하지 않음 | 미실행 |

- **근거** · PR [#13](https://github.com/clockout-tf/haejwo-infra/pull/13), Pod 이벤트·`celery inspect`
- **남은 작업** · 진행 중인 작업이 있을 때의 종료 대기와 재전달·중복 시험. 새 Pod의 실제 `extract_document` 처리 확인

## [GPU Spot] 노드 그룹 코드와 `gpu-up`·`gpu-down` 운영 명령을 main에 반영 (`277e71a`)

- **변경 전후** · 12/15 시험에 쓴 GPU Spot 코드가 기능 브랜치에만 있음 → `main`에 반영. AWS의 `gpu-spot` 노드 그룹은 기존대로 0대
- **구현·작업 내용** · `terraform/gpu-spot.tf`(SPOT, g4dn.xlarge·g6.xlarge·g4dn.2xlarge·g5.xlarge, AL2023 NVIDIA AMI, gp3 80GiB, `workload=gpu` 라벨, `nvidia.com/gpu` NoSchedule taint, `enable_gpu_spot_node_group` 기본 false, 대수는 `ignore_changes`)를 추가했다. `scripts/haejwo-ops.sh`에는 `gpu-up`·`gpu-down`을 추가하고 `status`에 `gpu-spot`을 표시하게 했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 현재 대수 | 0대(요금 없음) | `gpu-spot` desired=0, Ready 0(09:37 조회) | 통과(직접 확인) |
| main 기준 plan | 기존 노드 그룹과 차이 없음 | 이날 실행하지 않음 | 미실행 |

- **근거** · `haejwo-infra` `277e71a`
- **남은 작업** · STT 워커의 CPU/GPU 전환 방식은 별도로 검토한다

## [미병합 브랜치] RDS 조사 터널·API 보안 헤더·임시 CloudWatch 로그 (커밋·푸시만, PR·적용 없음)

- **변경 전후** · 12/16 미커밋 초안 → 각 브랜치에 커밋·푸시. AWS·클러스터에는 적용하지 않음
- **구현·작업 내용**
  - `feat/be-db-tunnel` `721ffc3` · 12/16 기록의 BE 조사용 RDS 전용 SSM 포트 포워딩과 조사 DB 역할 스크립트
  - `fix/5-api-security-headers` `fdabbc9` · 회원 API CloudFront 응답에 보안 헤더를 추가하고 `Server` 헤더를 제거
  - `feat/temp-cloudwatch-logs` `91ade8e` · 임시 CloudWatch 컨테이너 로그 수집. 14:10부터 보안팀 측정으로 회원 API에 `getMe` 401이 분당 2천 건 넘게 쌓였고, 로그가 Pod 안에만 있어 10분 안에 이전 기록이 밀려나는 것을 확인해 준비했다

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| plan·적용·동작 확인 | 브랜치별 영향·비용 검토 후 적용 | 이날 실행하지 않음 | 미실행 |

- **근거** · `haejwo-infra` 브랜치 `feat/be-db-tunnel`·`fix/5-api-security-headers`·`feat/temp-cloudwatch-logs`
- **남은 작업** · 브랜치마다 AWS 사전검토(크레딧 영향·비용·장단점)를 거쳐 PR·plan·적용 여부를 결정한다. CloudWatch 로그는 수집·보관량에 따라 과금되므로 보관 기간과 종료 시점을 함께 정한다
