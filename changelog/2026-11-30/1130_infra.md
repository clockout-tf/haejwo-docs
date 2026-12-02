# 2026-11-30 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-11-30 한국 시간 · AWS·EKS 초기 구축, Argo CD 접속·권한·Git 연결 |
| 기준 버전 | `haejwo-infra` 로컬 Terraform·Argo CD 설정. 당시 변경은 미커밋 상태였으며 검증 커밋은 없음 |
| 검증 기준 | Terraform 적용 결과, AWS·Kubernetes 조회 및 사용자 접속 확인 기록. 이후 현재 상태를 재조회한 결과는 아님 |

## AWS 기본 인프라와 EKS 구축

- **변경 전후** · AWS 초기 인증과 네트워크를 준비하고 EKS에 공용 워커 1대를 구성했다.
- **작업 내용** · IAM Identity Center SSO와 Terraform S3 Remote State를 사용했다. 서울 리전에 전용 VPC와 public·private subnet 각 2개를 구성하고 BE용 private ECR 저장소를 만들었다. EKS `haejwo-dev`에는 `m6i.xlarge` 공용 워커 1대를 배치하고 관리자 IP로 API 접근을 제한했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Terraform 네트워크·ECR·EKS 적용 | 계획한 기본 리소스 생성 | 각각 13개·2개·17개 리소스 추가 완료를 보고했다. | 통과 |
| EKS 노드 및 기본 애드온 | 워커 Ready, 기본 Pod 정상 | 워커 Ready와 VPC CNI·CoreDNS·kube-proxy Running을 확인했다. | 통과 |

- **남은 작업** · BE 서비스 배포·운영 연동은 별도 진행한다. 11월 30일에는 RDS와 STT 전용 노드를 생성하지 않았다.

## Argo CD HTTPS 접속과 Git 연결

- **변경 전후** · EKS 내부에 Argo CD를 설치하고 관리 도메인과 private 인프라 저장소를 연결했다.
- **작업 내용** · AWS Load Balancer Controller와 공유 ALB를 구성하고 ACM 인증서·DNSHE CNAME을 연결했다. GitHub의 `haejwo-infra`에는 읽기 전용 SSH Deploy Key를 등록했다. Organization의 Deploy Key 등록 정책도 활성화했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| `argocd.haejwo.de5.net` HTTPS 접속 | 관리 화면 접속 | 사용자 접속 성공을 확인했다. 비허용 IP 차단은 별도 실측 기록이 없다. | 접속 통과·차단 미검증 |
| Argo CD에서 private 저장소 조회 | Git 연결 성공 | 저장소 상태 `Successful`을 확인했다. | 통과 |

- **남은 작업** · Git 저장소 연결은 서비스 배포를 의미하지 않는다. BE Application 구성과 실제 배포는 후속 작업이다.

## 팀원 계정과 배포 권한 분리

- **변경 전후** · 팀원 계정의 전체 프로젝트 Sync 권한을 서비스 프로젝트로 제한했다.
- **작업 내용** · 팀원 4개 Local Account와 서비스·인프라 AppProject를 구성했다. 계정·RBAC를 Helm values로 관리하도록 반영했다. 서비스 Application은 조회·Sync, 인프라 Application은 조회를 허용하고 인프라 Sync는 제한했다.
- **장애 대응** · 기존 `kubectl edit`의 `policy.csv` 필드 소유권과 Helm 적용이 충돌했다. 기존 설정을 확인하고 Helm의 `--force-conflicts`로 검토한 정책을 적용했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Helm 및 Argo CD 상태 | 적용 성공, 주요 Pod 정상 | Helm revision 4 `deployed`, 상시 Pod 5개 Running을 확인했다. | 통과 |
| 실제 RBAC ConfigMap의 팀원 4명 권한 | 서비스 Sync 허용, 인프라·default Sync와 Application 삭제 차단 | 계정별 6개씩 총 24개 정책 평가가 기대 결과와 일치했다. | 통과 |

- **남은 작업** · 위 결과는 정책 평가이며, 모든 동작을 팀원별 UI 로그인으로 재현한 결과는 아니다. 인프라 AppProject의 배포 대상·리소스 권한은 도구 선정 후 추가한다.

## 워커 비용 관리

- **작업 내용** · 근무 시간 외 비용 절감을 위해 Terraform에서 관리형 노드 그룹의 desired size를 0으로 조절하는 절차를 사용했다. 적용 중 SSO 갱신과 IAM DNS 조회 오류가 발생했고, 재인증·재시도 안내 후 사용자가 apply 완료를 보고했다.
- **확인 범위** · 당시 EC2의 최종 종료 상태는 별도 확인하지 않았다. 워커를 0으로 줄여도 EKS control plane과 ALB 비용은 계속 발생한다.
- **남은 작업** · 워커 재생성 후 Ready·Argo CD 상태를 확인하고, BE 실행 환경과 CI·첫 배포를 준비한다.
