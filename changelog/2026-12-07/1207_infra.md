# 2026-12-07 인프라 변경 기록

> **12월 7일 후속 확인:** 아래 첫 기록은 AZ 고정을 결정할 당시의 상태입니다. 이후 로컬 `haejwo-infra/terraform/eks.tf`의 `general` 노드 그룹은 public `2a` 서브넷 하나로 수정됐습니다. **새 AWS 계정에 적용되지 않았습니다.** AZ 배치의 현재 상태는 맨 아래 「후속 확인」을 기준으로 읽어 주세요.

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-07 한국 시간 · 공용 워커 AZ 결정, FE 최소 CI, BE GHCR 발행 CI 점검 |
| 기준 버전 | 로컬 인프라 Terraform·관측성 StorageClass, FE `6c37f77`, BE `3ff5c82`. AWS 실제 배포 상태는 확인하지 않음 |
| 검증 기준 | 설정 파일 대조와 FE·BE PR 검사 CI. Terraform plan·apply, GHCR 실제 발행 및 워커 재기동 시험은 미실행 |

## 초기 공용 워커를 `ap-northeast-2a`에 고정하기로 결정

- **결정 당시 문제** · 관측성 StorageClass는 EBS 볼륨을 `ap-northeast-2a`에 생성하도록 제한했다. 반면 당시 `haejwo-infra/terraform/eks.tf`는 공용 워커 1대를 `2a` 또는 `2c`의 public subnet에 생성할 수 있었다. 워커를 0대로 줄였다가 `2c`에 다시 만들면 기존 `2a` 볼륨을 연결할 수 없어 Prometheus·Grafana·Alertmanager Pod가 실행되지 않을 수 있었다.
- **결정** · 초기 운영에서는 공용 워커 노드 그룹의 생성 위치를 `ap-northeast-2a`로 제한한다. EKS·ALB와 RDS DB subnet group에 필요한 `2a`·`2c` 서브넷은 유지한다. STT 전용 워커의 배치와 다중 AZ 운영 방식은 별도로 결정한다.
- **적용 범위** · 이번 기록은 설계 결정이다. **Terraform의 `subnet_ids`는 아직 변경하지 않았으며 AWS 리소스도 변경하지 않았다.** 공용 워커를 0↔1대로 운영하기 전에 Terraform 수정·plan 검토·적용과 재기동 검증이 필요하다.
- **가용성 한계** · 공용 워커 1대와 `2a` EBS 볼륨만으로 AZ 장애 시 서비스 지속을 보장하지 않는다. 향후 `2c` 워커를 추가할 때는 관측성·Elasticsearch·Redis의 상태 저장과 복구 방식, RDS Multi-AZ 여부를 따로 설계한다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 로컬 Terraform과 `haejwo-infra/platform/kube-prometheus-stack/bootstrap/storage-class.yaml` 대조 | 공용 워커와 기존 관측성 볼륨의 AZ가 일치 | 결정 당시 StorageClass는 `2a` 고정, 노드 그룹은 `2a`·`2c` 모두 허용 | 수정 필요 |
| 변경 후 워커 0→1 재기동 | 워커가 `2a`에 생성되고 관측성 PVC·Pod가 다시 준비됨 | 아직 변경·시험하지 않음 | 미실행 |

- **비용·권한** · 기존 공용 워커의 AZ 선택 범위를 조정하는 결정으로, 추가 EC2·서브넷·NAT·Bastion을 만들지 않는다. 실제 적용 전에는 새 계정의 Free Tier credit 영향, 변경 계획과 원복 방법을 별도 확인한다. AZ 간 전송량과 실제 청구액은 미확인이다.
- **남은 작업** · 인프라 Terraform에서 공용 노드 그룹을 `2a` public subnet으로 제한하고, `terraform plan`에서 노드 그룹 교체 여부와 영향 범위를 확인한다. 적용 후 워커 배치, EBS 연결, 관측성 Pod Ready 및 재기동 시간을 측정한다.

## 애플리케이션 이미지 저장소 GHCR 채택

- **결정** · EKS에 배포할 애플리케이션 컨테이너 이미지는 GHCR에 발행한다. FE 정적 파일은 S3에 둔다.
- **현재 상태** · 로컬 인프라 Terraform에는 ECR 리소스 정의가 없다. BE CI의 GHCR 변경은 PR #189에 반영됐으나 `main` 병합·실제 GHCR 발행은 미확인이다. GHCR 이미지 공개 범위, EKS의 private image pull 인증·갱신, Argo CD 매니페스트의 이미지 주소를 검증해야 한다.
- **비용 경계** · GitHub의 현행 정책상 Container registry 이미지 저장·전송은 $0이다. GitHub Actions 사용량과 인증 운영은 별도이며, 정책 변경 가능성이 있다. [GitHub 요금](https://docs.github.com/en/billing/concepts/product-billing/github-packages)

## FE `main` 기준 최소 CI 검증

- **변경 전후** · FE 저장소에 검사 워크플로가 없던 상태 → PR #67에 Node `26.13.1`·npm `12.2.3` 고정, `npm ci`·Biome·TypeScript·기존 standalone 빌드를 추가했다.
- **구현·작업 내용** · FE 이슈 #66의 범위만 반영했다. `dev` 기능 테스트, 정적 export의 `out/` 생성, S3·CloudFront 배포는 포함하지 않는다. 기존 별도 FE CI 초안은 실제 워크플로와 범위가 달라 중복 자료로 정리했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| FE PR #67, `6c37f77`의 GitHub Actions | `main` 기준 설치·Biome·TypeScript·빌드 성공 | 최초 포맷 오류를 수정한 재실행 `47802826572`에서 성공 | 통과 |
| 정적 export·S3 배포 | `out/` 산출물과 실제 정적 경로 확인 | 현재 CI에 해당 단계 없음 | 미실행 |

- **근거** · [FE PR #67](https://github.com/clockout-tf/haejwo-fe/pull/67), [성공한 CI 실행](https://github.com/clockout-tf/haejwo-fe/actions/runs/47802826572), [정적 export 이슈 #65](https://github.com/clockout-tf/haejwo-fe/issues/65)
- **남은 작업** · 조회 시 PR #67은 열려 있다. 병합 후 `main` 실행 결과를 확인하고, 정적 export 호환성 해결 뒤 `out/` 검사와 배포 단계를 추가한다.

## BE 이미지 발행 CI의 GHCR 전환 PR

- **변경 전후** · 이전 AWS 계정 ECR 로그인·이미지 경로 → GHCR 로그인과 `ghcr.io/clockout-tf/haejwo-be` 경로. PR에서는 기존 CPU 빌드·Ruff·pytest 검사를 유지한다.
- **구현·작업 내용** · BE 이슈 #188의 CI 부분을 PR #189로 제출했다. 발행 Job에만 `packages: write`를 두고 `GITHUB_TOKEN`으로 인증한다. `main` push에서 검증 성공 후 발행하도록 했으며 이미지 태그 규칙은 유지했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| BE PR #189, `3ff5c82`의 GitHub Actions | 기존 CPU 이미지 빌드·Ruff·pytest 성공 | 실행 `47803877262`의 검증 Job 성공 | 통과 |
| PR에서 GHCR 발행 | `main` push가 아니면 발행하지 않음 | 발행 Job `skipped` | 통과 |
| `main` 발행·EKS pull | GHCR 이미지 발행 후 클러스터에서 pull | PR은 조회 시 미병합; 이미지 발행·EKS pull 미실행 | 미실행 |

- **근거** · [BE 이슈 #188](https://github.com/clockout-tf/haejwo-be/issues/188), [BE PR #189](https://github.com/clockout-tf/haejwo-be/pull/189), [CI 실행](https://github.com/clockout-tf/haejwo-be/actions/runs/47803877262)
- **남은 작업** · GHCR 패키지 공개 범위·실제 요금 확인, 병합 후 발행 검증, EKS pull 인증과 인프라 매니페스트 이미지 주소 변경. 이슈 #188 전체 완료로 표시하지 않는다.

## 후속 확인: 새 계정·Terraform State·배치 코드

- **계정:** 사용자가 해줘 프로젝트 계정 ID `208905719663`, CLI 프로필 `haejwo`, Management account의 크레딧 $200 확인, Credit sharing 항목 확인, 서울 리전 사용 가능을 보고했습니다. 공유 설정의 활성화 값·크레딧 만료일·프로젝트 계정에 실제 적용된 금액은 조회하지 않았습니다. 이전 계정의 State나 계획 파일을 새 계정에 재사용하지 않습니다.
- **AZ 배치 코드:** 현재 로컬 `eks.tf`의 `general` 노드 그룹 `subnet_ids`는 `aws_subnet.public["a"].id`입니다. 관측성 StorageClass의 `2a` 고정과 코드상 일치합니다. 위의 “아직 변경하지 않음”과 “수정 필요”는 결정 당시 기록이며, **현시점 남은 검증은 새 계정의 `terraform plan`·`apply` 및 워커 재기동 결과**입니다.
- **State:** `haejwo-infra/terraform/backend.tf`는 기존 S3 버킷에 연결하며 버킷을 생성하지 않습니다. 새 계정 State 버킷은 사용자가 생성했다고 보고했으나 이 기록에서는 AWS API로 재조회하지 않았습니다. 원격 State와 잠금을 쓰려면 버킷·계정 ID를 확인하고 backend·provider에 새 계정 값을 지정해야 합니다. Workspace 추가는 보류합니다.
- **GHCR 전환 확인:** 현재 로컬 Terraform에는 ECR 리소스 정의가 없습니다. BE CI의 GHCR 변경은 PR #189에 있으나 실제 발행·EKS pull·새 AWS 계정의 ECR 잔존 여부는 검증하지 않았습니다.
- **실행 상태:** 문서 갱신과 코드 대조만 했습니다. AWS 자원·권한·배포 설정 변경, Terraform `plan/apply` 및 과금 발생 작업은 수행하지 않았습니다.
