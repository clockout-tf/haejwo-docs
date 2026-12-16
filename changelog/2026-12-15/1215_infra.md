# 2026-12-15 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-15 한국 시간 · 앱 Secret·API 기동, KMS 권한, 내부 TLS 인증서, Worker 기동, 내부 ALB·CloudFront API 연결, ALB TLS 정책, GPU Spot 시험, 운영·비용 8건 |
| 기준 버전 | `haejwo-infra` `main` `3626b32`(이날 커밋 `e35ed98`·`7cb46f6`·`1ecafd2`·`3626b32`), GPU는 브랜치 `feat/gpu-spot-node-group` `fead72a`(main 미병합), `haejwo-be` `main` `2963fe8`, BE 배포 이미지 `api-2963fe895aa4-49217724231-1@sha256:2f036bf9…`(12/14 migration과 동일) |
| 검증 기준 | "통과(직접 확인)"은 작업 중 Claude가 클러스터·AWS를 읽기 전용으로 조회하거나 Pod 안에서 시험한 결과. apply·Sync·Secret 생성·재시작은 관리자가 실행했다. 브라우저 로그인·SSE는 관리자 실행 결과와 API 로그로 판정 |
| 관련 기록 | [전날 인프라 기록](../2026-12-14/1214_infra.md) |

## [앱 Secret·API 기동] `haejwo-be-runtime` 생성과 API 첫 Sync

- **변경 전후** · 앱 runtime Secret 없음, API·Worker 미배포 → Secret 11개 키 생성, `haejwo-api` Sync 후 Running·health 200
- **구현·작업 내용** · BE `config.py`·`bootstrap.py`와 대조해 infra README 목록에 없던 필수 키를 찾았다. `APP_ENV=staging` 회원 API는 `AI_DAILY_COST_LIMIT_MICROUSD`·`AI_MONTHLY_COST_LIMIT_MICROUSD`(일 $1·월 $10으로 결정)와 `S3_BUCKET`·`KMS_KEY_ID`가 없으면 기동을 거부한다. 처음에는 S3·KMS를 비워 두었다가 API가 `S3_BUCKET/KMS_KEY_ID 설정 필요`로 CrashLoop에 빠졌고, 기존 업무 버킷 `haejwo-be-1-…`·키 `alias/haejwo-be-test-files`를 추가한 뒤 재시작했다. Secret 생성은 관리자 PC의 비밀값 파일(`~/.haejwo-secrets/runtime`, Git 밖)에서 값을 읽는 스크립트로 했고, 값은 화면·채팅에 출력하지 않았다. 관리자용 OAuth와 문의 메일 인증서는 키 이름 충돌·파일 마운트 필요 때문에 이 Secret에 넣지 않았다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Secret 키 구성 | 필수 키 존재, URL은 TLS·인증 포함 | 키 11개. Redis `rediss://`·CA 옵션, ES `https://`, AI 한도·ORIGIN 값 확인. 비밀값은 길이만 확인 | 통과(직접 확인) |
| 이미지·migration 일치 | 12/14 migration 이미지와 같음 | infra origin/main tag·digest 동일, BE main 새 커밋 없음 → migration 재실행 불필요 | 통과(직접 확인) |
| API 기동 | Running, `/api/v1/health` 200 | 10:50 Running·재시작 0, Pod 안 health 200(DB `SELECT 1`) | 통과(직접 확인) |
| IRSA | Pod가 `haejwo-dev-be-app` 역할로 S3·KMS 접근 | `assumed-role/haejwo-dev-be-app`, KMS describe·S3 버전 목록 성공 | 통과(직접 확인) |

- **근거** · BE `app/core/config.py` `validate_runtime`, `app/bootstrap.py` `Runtime.__init__`(2963fe8)
- **남은 작업** · infra `apps/haejwo-api/README.md`의 Secret 키 목록에 AI 한도·S3·KMS 필수 여부 반영

## [KMS 권한] BE 앱 역할에 `kms:Encrypt` 추가 (`e35ed98`)

- **변경 전후** · 파일 키에 `GenerateDataKey`·`Decrypt`·`DescribeKey`만 허용 → `kms:Encrypt` 추가
- **구현·작업 내용** · BE 코드의 KMS·S3 호출을 전수 대조한 결과 Google·채널 OAuth 토큰을 `kms.encrypt`로 직접 암호화하는 경로에 권한이 없었다. 같은 파일 키 하나로 범위를 유지했다. plan(변경 1) 후 관리자가 apply했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| apply 전 Pod에서 Encrypt | 거부 | `AccessDeniedException` | 통과(직접 확인) |
| apply 후 Encrypt·Decrypt 왕복 | 원문 복원 | 왕복 결과 일치 | 통과(직접 확인) |
| Google 로그인 토큰 저장 | 로그인 완료 | 13:39 `completeGoogleLogin` 303 | 통과(API 로그) |

- **근거** · `terraform/be-irsa.tf`, plan `0 to add, 1 to change, 0 to destroy`

## [내부 TLS] 서버 인증서에 SKI·AKI 추가 (`7cb46f6`)

- **변경 전후** · Redis·ES 서버 인증서에 Authority Key Identifier 없음 → SKI·AKI 포함해 재발급(CA·비밀번호 유지)
- **구현·작업 내용** · Workers Sync 직후 Worker 3종·Beat가 `CERTIFICATE_VERIFY_FAILED: Missing Authority Key Identifier`로 Redis에 연결하지 못했다. BE 이미지의 Python 3.14 기본 검증(`VERIFY_X509_STRICT`)이 원인이다. 12/14 `redis-cli`·`curl` 시험은 이 검증을 하지 않아 드러나지 않았다. `internal-tls.sh` 서버 인증서 확장에 `subjectKeyIdentifier=hash`·`authorityKeyIdentifier=keyid`를 넣고, 관리자가 `renew-certs` 후 Redis·ES·앱을 재시작했다. Redis 내용은 초기화됐다(결정된 A안과 같음).

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 로컬 재현(Python 3.15, STRICT) | 기존 방식 실패, 수정 방식 통과 | 기존 `Missing Authority Key Identifier`, 수정 통과 | 통과(직접 확인) |
| 재발급 인증서 | AKI가 CA 키 ID와 일치 | Redis·ES 모두 AKI `B2:7F:…:BF` = CA SKI | 통과(직접 확인) |
| API → Redis·ES | 연결 성공 | Redis `ping` True, ES green·`analysis-nori` | 통과(직접 확인) |

- **근거** · `apps/haejwo-data/internal-tls.sh`
- **남은 작업** · 인증서 만료 2027-02-13 이전 갱신은 프로젝트 종료 후라 해당 없음

## [Worker 기동] Celery Worker 3종·Beat Sync

- **변경 전후** · Worker 미배포 → `haejwo-workers` Synced/Healthy, 예약 작업 처리
- **구현·작업 내용** · 관리자가 Argo에서 Sync했다. 인증서 재발급 뒤 재시작했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Worker Redis 연결 | 3종 모두 ready | `worker`·`control`·`long` `Connected to rediss://…` 후 ready | 통과(직접 확인) |
| Beat → Worker | 예약 작업 발행·처리 | `recover`·`dispatch` 발행, Worker `succeeded` | 통과(직접 확인) |
| 노드 자원 | 단일 m6i.xlarge에 수용 | 요청 기준 CPU 약 74%·메모리 약 43% 예상, 전부 Running | 통과(직접 확인) |
| 작업 drain(`haejwo-ops.sh stop`) | 진행 중 작업 대기 후 Worker 0 | 17:28 stop 실행, 17:35 Worker 3종·Beat 0/0. 대기 중 처리된 작업 수는 로그가 노드와 함께 사라져 확인 못 함 | 부분 확인 |
| 다음 날 재기동(`haejwo-ops.sh start`) | Worker 정상 재연결 | 12/16 시작 시 확인 예정 | 미실행 |

## [서비스 경로] 내부 ALB와 CloudFront `/api/v1/*` VPC origin 연결 (`1ecafd2`)

- **변경 전후** · `/api/v1/me` 403(API origin 없음) → CloudFront → 내부 ALB(VPC origin) → API Pod
- **구현·작업 내용** · Ingress에 서울 ACM 인증서(`haejwo.de5.net`)를 넣어 활성화했다. Codex 검토를 반영해 ALB 출처를 LBC 기본 `0.0.0.0/0` 대신 CloudFront origin-facing 관리형 prefix list(`pl-22a6434b`)로 제한했다. 관리자 Sync로 LBC가 ALB를 만들었고(13:09), ALB ARN·DNS를 Git 제외 tfvars에 넣어 plan(추가 1·변경 1)을 만든 뒤 관리자가 apply했다(13:23 반영). 요금제는 관리자가 콘솔에서 종량제임을 확인했다(Free 플랜은 VPC origin 미지원).

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| ALB 생성 | Active, 대상 healthy | 13:11 Active, 대상 `:8000` healthy, HTTPS 443 리스너 | 통과(직접 확인) |
| ALB 보안 그룹 | 0.0.0.0/0 없음 | 인바운드 443 ← `pl-22a6434b` 1건뿐 | 통과(직접 확인) |
| CloudFront 반영 | 배포·VPC origin Deployed | 둘 다 Deployed, 서비스 SG 자동 생성 | 통과(직접 확인) |
| 공개 API 응답 | health 200, 오류는 API JSON 유지 | health 200, `/me`·`/events` 미인증 401 JSON, 없는 경로 404 JSON, POST 전달(405), HTTP 403(https-only) | 통과(직접 확인) |
| 회원 FE 회귀 | 기존 9개 경로 200 | 9개 경로 200 | 통과(직접 확인) |
| Google 로그인 | 콜백 완료·세션 생성 | 13:39 303, 이후 대시보드·설정·문서 API 200. 그 전 `OAUTH_STATE_INVALID` 400 2건은 관리자 재시도로 확인 | 통과(관리자 실행·API 로그) |
| SSE | 30초 응답 대기 넘어 유지 | `state_changed` 수신 후 heartbeat 7회(약 105초) 유지 | 통과(관리자 실행) |

- **근거** · [AWS VPC origin](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html), `terraform/frontend.tf`
- **남은 작업** · ALB 출처를 CloudFront 서비스 SG로 더 좁힐지 결정. 롤백 순서는 CloudFront 연결 제거(tfvars 두 줄 삭제 후 apply) → Ingress 제거

## [ALB TLS 정책] 리스너 정책을 TLS 1.2·1.3으로 상향 (`3626b32`)

- **변경 전후** · LBC 기본 `ELBSecurityPolicy-2016-08`(TLS 1.0·1.1·1.2, 암호 18종) → `ELBSecurityPolicy-TLS13-1-2-2021-06`(TLS 1.2·1.3, 암호 11종)
- **구현·작업 내용** · Ingress에 `alb.ingress.kubernetes.io/ssl-policy`를 추가하고 관리자가 Sync했다. Codex 검토를 반영해 prefix list가 CloudFront 전체 주소라는 범위를 주석에 명시했다(배포 단위 제한은 VPC origin 서비스 SG 지정이 필요, 미적용). CloudFront → ALB는 Terraform에 `TLSv1.2`만 지정돼 있으며 실제 협상 버전은 확인하지 않았다. 추가 자원이 없어 추가 비용 예상 $0, 크레딧 잔액·만료는 미확인

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 리스너 정책 | 새 정책 적용 | `ELBSecurityPolicy-TLS13-1-2-2021-06` | 통과(직접 확인) |
| 재생성 여부 | ALB·리스너 ARN 유지 | 적용 전(14:57)과 동일 → CloudFront 재적용 불필요 | 통과(직접 확인) |
| 서비스 응답 | 대상 healthy, health 200 | 대상 healthy, 공개 health 200, 미인증 401 | 통과(직접 확인) |
| TLS 1.1 이하 거부 | 핸드셰이크 거부 | 내부 ALB·SG 제한으로 직접 시험 경로 없음 | 미실행 |

- **근거** · `apps/haejwo-api/ingress.internal.yaml`, [AWS 정책 표](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/describe-ssl-policies.html)

## [GPU Spot] 노드그룹 `gpu-spot` 생성과 1회 시험 (`fead72a`, 브랜치)

- **변경 전후** · GPU 노드 없음 → 관리형 노드그룹 `gpu-spot`(Spot, 후보 `g4dn.xlarge`·`g6.xlarge`·`g4dn.2xlarge`·`g5.xlarge`, 공개 서브넷 2a·2c, min 0/desired 0/max 1, taint `nvidia.com/gpu=true:NoSchedule`)
- **구현·작업 내용** · 다른 팀이 도쿄에서 GPU Spot을 잡지 못했다는 이야기를 듣고 서울에서 용량부터 확인했다. 관리자가 브랜치 `feat/gpu-spot-node-group` 기준 plan(추가 2)을 apply하고 `gpu-up`→`gpu-down`을 실행했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 노드그룹 생성 | 0대로 ACTIVE | 15:57 ACTIVE, desired 0 | 통과(직접 확인) |
| Spot 확보 | 1대 Launch | 15:58 첫 시도 `UnfulfillableCapacity`, 11초 뒤 재시도로 `g4dn.2xlarge`(2c) 확보 | 통과(ASG 기록) |
| 종료 | 0대, 과금 중지 | 16:09 `instance-terminated-by-user`, 현재 desired 0 | 통과(직접 확인) |
| 모델 추론(Qwen 3B·STT) | GPU에서 실행 | 기록 없음, NVIDIA device plugin 미설치 | 미실행 |

- **근거** · Auto Scaling 활동 기록, EKS `describe-nodegroup`
- **남은 작업** · 브랜치 main 병합 여부 결정(현재 클러스터는 main에 없는 코드로 만든 자원이 있음), device plugin 설치, G·VT 온디맨드 할당량(0) 증가 요청

## [운영·비용] 가동 기록과 ALB 상시 과금 시작

- **변경 전후** · 상시 과금 항목: EKS 제어 영역·RDS 저장소·EBS·S3 등 → 내부 ALB 추가
- **구현·작업 내용** · 10:03 관리자 시작. 12/15 09:49 콘솔 기준 12월 누적 청구 $7.18, 12/14 일별 $1.57(청구 반영 지연으로 미확정). 내부 ALB는 `haejwo-ops.sh stop`으로 내려가지 않아 13:09부터 24시간 과금된다(서울 $0.0225/h + LCU $0.008/LCU-h, AWS Pricing API 2026-12-15 조회). 12/28 24:00까지 기본료 약 $7.31, 근무 시간 1 LCU 가정 시 합계 약 $7.94(부분 시간 올림 반영, 세금·환율 제외). LCU·CloudFront 요청료 $0은 실측이 아닌 가정이며 크레딧 차감은 미확인이다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 아침 시작 | RDS available, 노드 Ready, Redis·ES Ready | 관리자 실행, Redis·ES Running 확인 | 통과(직접 확인) |
| 저녁 종료 | 노드 0, RDS stopped, ALB만 유지 | 17:28 stop, 17:30:43 노드 종료 시작. 17:35 노드그룹 desired 0, 앱 전부 0/0, ALB active, ES 볼륨 `available`, NAT·EIP 없음, RDS `stopping`(stopped 전환은 미확인) | 통과(직접 확인) |

- **근거** · EC2 LaunchTime·종료 기록, AWS Price List API(2026-12-15 조회)
- **가동 결과** · 10:03:42 → 17:30:43, 7시간 27분(계획 대비 −1시간 33분). 가동분 약 $2.59, 상시분·ALB 포함 하루 약 $5.58(추정, 1 LCU 가정). stop 뒤 야간 상시 시간당 약 $0.141(ALB 포함). GPU 시험 약 $0.1 별도
- **남은 작업** · 12/16 아침 12/15 청구액 재확인, NAT 전환 방식(상시 유지 / 근무시간만) 결정
