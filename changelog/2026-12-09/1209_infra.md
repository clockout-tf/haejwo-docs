# 2026-12-09 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-09 한국 시간 · FE·BE CI 점검, 새 계정 Terraform 사전 점검, 인프라 이슈 #1 검토 및 #4 후속 과제 정리 |
| 기준 버전 | 인프라 `main` [`9978994`](https://github.com/clockout-tf/haejwo-infra/commit/9978994ec5583a101d0a45cfa7824a9a98c2a696) · FE `main` [`9b44a1b`](https://github.com/clockout-tf/haejwo-fe/commit/9b44a1bbdda3f21d1b586d71cc7fc8983c0bbffb) · BE `main` [`5e34316`](https://github.com/clockout-tf/haejwo-be/commit/5e343165135ce88752cdea093f3f5ef51da6f096) |
| 검증 기준 | FE·BE `main` push Actions 결과, 로컬 Terraform `fmt`·`validate`·`plan`, 인프라 이슈 댓글과 Terraform 코드 대조 |
| 관련 기록 | [12-08 인프라](../2026-12-08/1208_infra.md) · [12-09 프런트엔드](1209_fe.md) |

## FE·BE `main` CI 병합과 결과 확인

- **변경 전후** · 기존 CI의 제한된 검증 → FE는 테스트와 정적 export 빌드를, BE는 전체 격리 회귀 후 GHCR 발행 조건을 `main`에 반영했다. 이어 BE의 `dev` 대상 PR 선택 테스트도 복구해 `main`에 반영했다.
- **구현·작업 내용** · FE `9b44a1b`, BE `d2e5621` 및 후속 BE `5e34316`을 `main`에 no-ff로 병합했다. BE의 선택 테스트는 `dev` 대상 PR에서만 실행되므로 `main` push 성공만으로 해당 경로의 실행을 검증했다고 보지 않는다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| FE `main` push, `9b44a1b` | 설치·Biome·TypeScript·테스트·일반 빌드·정적 export 빌드 성공 | [Actions 실행 48256944909](https://github.com/clockout-tf/haejwo-fe/actions/runs/48256944909) 완료, `success` | 통과 |
| BE `main` push, `5e34316` | CPU 이미지 검사·전체 격리 회귀 후 GHCR 발행 Job 성공 | [Actions 실행 48263846592](https://github.com/clockout-tf/haejwo-be/actions/runs/48263846592) 완료, `success` | 통과 |
| BE `dev` 대상 PR 선택 테스트 | PR 본문에 명시한 관련 테스트 실행 | 이번 `main` push에서는 실행 조건에 해당하지 않음 | 미실행 |
| FE 정적 파일의 S3 배포·BE 이미지의 EKS 실행 | 실제 서비스에서 요청 처리 | CI와 별도 배포 절차이며 오늘 실행하지 않음 | 미실행 |

- **근거** · 각 `main` 병합 커밋과 위 Actions 실행. BE GHCR 이미지의 클러스터 pull 및 서비스 동작은 별도 검증 대상이다.
- **남은 작업** · FE 정적 산출물 배포, BE 배포 매니페스트의 실제 이미지 주소·접근 방식, `dev` PR 선택 테스트 실행 결과 확인.

## 새 AWS 계정 Terraform 적용 전 점검

- **변경 전후** · 새 계정용 Terraform 설정의 적용 범위가 미확인 → 로컬 인증과 구성 검사를 마치고 생성 계획을 확인했다. 실제 AWS 자원은 변경하지 않았다.
- **구현·작업 내용** · `haejwo-terraform` 프로필은 `haejwo` 로그인 세션을 `credential_process`로 사용하는 구성이며, STS에서 계정 `208905719663`의 `AccountFullAccessRole`을 확인했다. Terraform `fmt -check`, `validate`를 통과했고, `plan`은 **37개 추가·변경 0개·삭제 0개**였다. 계획에는 EKS와 `general` 노드 그룹(희망 수 0), VPC·서브넷, VPC REJECT Flow Logs 등이 포함된다. `enable_rds=false`이므로 RDS는 포함되지 않는다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 새 계정 CLI 인증 | 의도한 계정·역할 사용 | `208905719663` 및 `AccountFullAccessRole` 확인 | 통과 |
| Terraform 형식·구성 | 형식과 선언 검증 성공 | `fmt -check`·`validate` 통과 | 통과 |
| Terraform 적용 전 계획 | 추가·변경·삭제 범위 확인 | `37 to add, 0 to change, 0 to destroy` | 통과 |
| 실제 AWS 자원 생성 및 동작 | 계획대로 생성되고 접속·로그 수집 확인 | `apply` 미실행 | 미실행 |

- **ECR 검토** · Terraform에는 ECR **저장소 생성 리소스**가 없다. 노드 역할의 `AmazonEC2ContainerRegistryPullOnly`는 EKS 기본 구성 요소의 이미지 pull에 필요해 유지했다. 애플리케이션 이미지 저장소로 GHCR을 쓰는 결정과 구분한다. [EKS 노드 역할 안내](https://docs.aws.amazon.com/eks/latest/userguide/create-node-role.html)
- **중단 상태** · 사용자의 지시에 따라 EKS 관련 작업을 중단했다. 추가 워커 1대 비교용 `plan`은 중단됐으며 결과로 사용하지 않는다. `terraform apply`나 AWS 리소스 생성·배포는 수행하지 않았다.
- **비용·크레딧** · 오늘의 읽기 전용 점검과 문서 작업으로 새 AWS 리소스를 생성하지 않아 추가 리소스 시간당·하루당·12월 28일까지 사용료는 **$0**이다. 계획된 37개 리소스의 향후 사용료가 $0이라는 뜻은 아니다.

## 인프라 이슈 #1 · 공개 워커와 NAT 전환 시점 검토

- **변경 전후** · 공개 워커를 유지하는 설계의 노출·비용·관리 경로가 미결 → [A~F 비교](https://github.com/clockout-tf/haejwo-infra/issues/1#issuecomment-7538501255)를 기록하고, [보안팀 의견](https://github.com/clockout-tf/haejwo-infra/issues/1#issuecomment-7540091587)을 받아 **프라이빗 워커 + 관리형 NAT Gateway(C안)**를 검토 방향으로 정했다. 실제 전환과 생성 시점은 확정하지 않았다.
- **구현·작업 내용** · 비용을 고려해 NAT Gateway를 마지막 주 또는 보안 재검증에 필요한 시점에 생성하는 방안을 [이슈에 제안](https://github.com/clockout-tf/haejwo-infra/issues/1#issuecomment-7540789038)했다. 보안팀에 더 이른 검증이 필요한 날짜를 요청했다. Bastion을 두지 않는 판단은 워커 공개 배치 문제의 해결을 뜻하지 않는다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 설계·비용·보안 의견 | 후보와 선행 검증 항목 정리 | 비교안, 보안팀 의견, 전환 시점 제안이 이슈에 기록됨 | 기록 완료 |
| 실제 노드 SG·공인 IP 노출 | 인터넷 인바운드 허용 범위 확인 | EKS·워커 미생성, 실측 불가 | 미실행 |
| 프라이빗 워커와 NAT 전환 | GHCR·외부 LLM·AWS API, ALB/API/SSE, 2a EBS, 관리자 접속 확인 | 전환·검증 미실행 | 미실행 |

- **비용·크레딧** · 비교 댓글의 12월 21~28일 상시 NAT 가정은 **약 $16.32 + 처리료**이나 서울 리전 실단가와 생성 시각 확인 전의 추정이다. 크레딧 적용 가능성은 확인했지만 **NAT 사용료의 실제 크레딧 차감은 아직 확인하지 않았다**. 오늘 NAT 자원은 만들지 않았다.
- **남은 작업** · 보안팀의 필요 시점 답변, 실제 SG 확인, 전환·복구 시험 일정과 비용 재확인. [이슈 #1](https://github.com/clockout-tf/haejwo-infra/issues/1)은 열린 상태다.

## 인프라 이슈 #4 및 다른 열린 이슈

- **이슈 #4** · 전날 합의한 **CloudFront → ALB → BE/Redis**의 기본 경로와 API·SSE를 먼저 검증하는 순서를 유지한다. Suricata·Fail2ban은 이번 운영 적용 범위에서 제외한다. Ingress 관리 방식·새 계정 인증서, 정상 부하와 SSE 재연결, WAF 필요성·임계값은 미결이다. [이슈 #4](https://github.com/clockout-tf/haejwo-infra/issues/4)는 닫지 않았고 오늘 해당 경로를 배포하지 않았다.
- **이슈 #2** · EKS Secret용 고객 관리 KMS 키 암호화는 후순위 검토이며 적용하지 않았다. [이슈 #2](https://github.com/clockout-tf/haejwo-infra/issues/2)는 열린 상태다.
- **이슈 #3** · VPC Flow Logs는 Terraform **계획에 포함**됐지만 생성·실제 REJECT 로그 수집·보안팀 조회 검증은 하지 않았다. [이슈 #3](https://github.com/clockout-tf/haejwo-infra/issues/3)는 열린 상태다.
- **이슈 #5** · FE 정적 export CI는 통과했지만 S3·CloudFront 배포와 CSP의 실제 브라우저 검증은 남아 있다. [이슈 #5](https://github.com/clockout-tf/haejwo-infra/issues/5)는 열린 상태다.

오늘 인프라 이슈 중 완료로 닫은 건은 없다. AWS 자원·권한·배포 설정 변경도 수행하지 않았다.
