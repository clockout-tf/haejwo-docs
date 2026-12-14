# 2026-12-12 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-12 한국 시간 · 설계 문서 갱신 1건 |
| 기준 버전 | `haejwo-docs` `main`의 미커밋 변경 · `haejwo-infra` `main` 로컬 코드 대조 |
| 검증 기준 | 문서와 Terraform·GitOps 코드의 대조. AWS 적용·실행 시험은 하지 않음 |

## [ARCH-04] 시스템 구조도에 인프라 배포 구조 추가

- **변경 전후** · 시스템 구조도에 AWS 배포 구조가 없고 ARCH-04는 "인프라팀 위임"으로만 표시됨 → [시스템 구조도 5절](../../system-architecture.md#5-인프라-배포-구조-arch-04)에 배포 구조도·구성 요소 배치·네트워크와 접근 경계·배포·복구 흐름·구현 상태를 추가함
- **구현·작업 내용** · 기존 5·6절을 6·7절로 옮기고 목차·추적표·버전 이력을 갱신함. 계정 ID·관리자 IP·ARN 같은 운영 값은 넣지 않음

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| `haejwo-infra` 로컬 코드와 문서 대조 | 문서의 "코드 정의" 표기가 실제 파일과 일치 | VPC·EKS·RDS·LBC IAM·흐름 로그는 Terraform에 있고, NAT·STT 노드 그룹·FE S3/CloudFront는 없음을 확인 | 통과 |
| 새 AWS 계정의 실제 자원 | 문서 내용이 적용 상태와 일치 | 이번 작업에서 조회하지 않음 | 미실행 |

- **근거** · `haejwo-infra/terraform/*.tf`, `haejwo-infra/platform/`, `haejwo-infra/apps/haejwo-api/`
- **남은 작업** · CloudFront→ALB 오리진 보호 방식, 워커 비공개 전환, STT 노드 그룹, 회원 FE S3·CloudFront 정의, ARCH-05 보안·관측 구조도
