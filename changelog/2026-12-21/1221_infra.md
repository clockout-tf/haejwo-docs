# 2026-12-21 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 12/21 KST · PROD 기반 구축, CloudWatch, 앱 IAM, Argo CD 4건 |
| 기준 버전 | [haejwo-infra main `cd3a930`](https://github.com/clockout-tf/haejwo-infra/commit/cd3a930) · PROD Argo CD v3.6.3 |
| 검증 기준 | Terraform plan과 적용 후 AWS·Kubernetes 조회, Argo CD HTTPS 응답 검사 |
| 관련 기록 | [12/20 인프라 변경 기록](../2026-12-20/1220_infra.md) |

## [#43] 독립 PROD 기반 구축

- **변경 전후** · 기존 환경에서 공식 서비스를 제공하는 동안, 별도 VPC와 Terraform 상태를 쓰는 PROD를 추가했다.
- **구현·작업 내용** · 서울의 두 가용 영역에 비공개 서비스 노드와 NAT를 각 1개씩 배치했다. 별도 PostgreSQL Multi-AZ, KMS, 업무 S3와 연속 백업을 구성했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| PROD EKS 및 네트워크 | 두 가용 영역에 노드와 통신 경로 준비 | 노드 2대 Ready, NAT 2개 available, S3 엔드포인트 경로 active | 통과 |
| PROD 데이터 계층 | DB 가용, KMS 활성, 버킷 암호화와 버전 관리 | RDS available 및 Multi-AZ, KMS 키 4개 Enabled, 업무 버킷 SSE-KMS 및 버전 관리 확인 | 통과 |
| 업무 S3 연속 백업 | PROD 버킷의 복구 지점 생성 | 최초 조회 시 복구 지점 0건 | 확인 보류 |

- **근거** · [infra #43](https://github.com/clockout-tf/haejwo-infra/pull/43)
- **남은 작업** · 첫 PROD 복구 지점을 확인한다. PROD 노드와 DB는 수동으로 종료·재개한다.

## [#44] PROD CloudWatch와 앱 이벤트 수집기 설치

- **변경 전후** · PROD 전용 Console 대시보드와 앱 이벤트 수집 경로를 추가했다.
- **구현·작업 내용** · Container Insights, 보안 이벤트 집계와 로그 수집 구성을 환경별로 분리했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 서울 CloudWatch `haejwo-prod-team` | PROD CPU·메모리 지표 표시 | PROD CPU·메모리 지표 확인 | 통과 |
| PROD 수집기 | 노드 2대에 수집기 배치 | CloudWatch Agent와 앱 이벤트 Fluent Bit 각각 2/2 Ready | 통과 |
| 앱 로그 및 보안 지표 | 가상 요청이 PROD에서 집계 | 앱 배포 후 확인 예정 | 미실행 |

- **근거** · [infra #44](https://github.com/clockout-tf/haejwo-infra/pull/44)

## [#45] PROD 앱 매니페스트와 AWS 실행 권한 분리

- **변경 전후** · PROD용 앱 매니페스트와 전용 역할을 준비했다.
- **구현·작업 내용** · BE IRSA와 Load Balancer Controller IAM을 적용했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| PROD 역할 및 정책 | PROD 서비스 계정과 지정한 S3·KMS에 권한 연결 | 역할·정책 연결과 권한 범위 확인 | 통과 |
| 앱에서 S3·KMS 및 ALB 연동 | PROD Pod에서 업무 동작 성공 | PROD 앱 배포 후 확인 예정 | 미실행 |

- **근거** · [infra #45](https://github.com/clockout-tf/haejwo-infra/pull/45)

## [PROD Argo CD] 설치와 관리자 접속 확인

- **변경 전후** · PROD에 Argo CD를 설치하고 EKS 관리자 허용 주소를 현재 접속 주소에 맞췄다.
- **구현·작업 내용** · PROD 로컬 포워딩 포트는 8081을 사용한다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Helm 및 Pod | 릴리스 배포 완료, Pod Ready | Argo CD v3.6.3 deployed, Pod 5개 Ready | 통과 |
| 로컬 HTTPS | UI와 상태 경로 응답 | `/`, `/healthz`, `/api/version` 모두 HTTP 200 | 통과 |
| 기본 PROD Terraform plan | 관리자 접근 설정과 실제 상태 일치 | No changes | 통과 |
| Git 접근·Application | 저장소 연결 및 앱 등록 | 후속 작업 | 미실행 |

- **남은 작업** · PROD 읽기 전용 Git 연결과 AppProject·Application을 등록한 뒤 배포를 진행한다.
