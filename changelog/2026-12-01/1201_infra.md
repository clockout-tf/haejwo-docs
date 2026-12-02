# 2026-12-01 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-01 한국 시간 · BE 이미지·배포 준비, RDS·비용 검토, FE CI 착수 |
| 기준 버전 | FE `dev` 기준 `3bd04ec`, 작업 브랜치 `21-ci-01`의 미커밋 변경 · 인프라 `infra/be-gitops-draft`의 로컬 초안 |
| 검증 기준 | 로컬 명령과 ECR 스캔 확인 결과. 원격 CI 실행과 실제 배포는 별도 검증 필요 |

## BE 이미지와 배포 준비

- BE Dockerfile·Compose를 검토하고 운영 API의 CPU 실행과 CUDA·docling 의존성 분리 방향을 정리했다.
- GitHub Actions의 AWS 인증 문제를 Terraform 재적용으로 해결했다. BE 이미지에서 불필요한 `curl`을 제거한 뒤 ECR 스캔 결과를 확인했다. 기존 `cyrus-sasl2` HIGH 항목은 새 이미지에서 발견되지 않았으며, 새 이미지의 스캔은 HIGH 0건, MEDIUM 1건, LOW 1건이었다.
- BE 이미지 및 인프라 변경을 각각 브랜치에 정리하고 Argo CD 배포 매니페스트 초안을 준비했다. 실제 서비스 배포와 의존 서비스 연결은 아직 진행하지 않았다.

## RDS·AZ 및 비용 결정

- RDS는 `ap-northeast-2a`의 Single-AZ로 배치하고, EKS 워커 노드 그룹은 기존 2a·2c 서브넷을 유지하기로 결정했다. 워커가 2c에 배치되면 DB 통신에 AZ 간 전송료가 발생할 수 있고, 단일 DB는 가용성 제약으로 남는다.
- 2개 AZ의 워커와 Multi-AZ RDS는 향후 비용과 장애 대응을 비교할 실험 후보로 남겼다. RDS Terraform 초안은 `terraform fmt -check`와 `terraform validate`를 통과했다. **RDS 생성과 적용은 진행하지 않았다.**
- 앱 암호화 키와 백업 서명 키 2개를 12월 2일~28일 유지하는 가정으로 KMS 보관료 약 **$1.74**를 예산표에 추가했다. KMS API 요청 비용과 실제 생성 시각에 따른 차이는 별도다.

## FE CI 및 정적 빌드 준비

- FE `dev`에서 분리한 작업 폴더와 `21-ci-01` 브랜치에서 GitHub Actions 검사와 선택적인 Next.js 정적 export 설정을 작성했다. 기존 Compose용 `standalone` 설정도 유지하도록 했다.
- Node `26.13.1`, npm `12.2.3` 기준으로 의존성 설치, TypeScript, Vitest 계약 테스트 2건, npm 취약점 검사와 정적 빌드를 확인했다. Biome은 오류 없이 통과했고 기존 경고 25건이 남았다. `actionlint` 검사도 통과했다.
- 로컬 HTTP 서버에서 정적 페이지 6개와 참조 JS·CSS 자산 18개의 응답을 확인했다. 이는 S3·CloudFront 및 실제 BE 연동 검증이 아니다.
- **남은 작업:** 변경 검토와 커밋·PR, GitHub Actions 원격 실행 확인, FE용 S3·CloudFront 및 OIDC 배포 연결, 로그인·승인 등 실제 통합 E2E 검증. 작업 시점의 FE 변경은 미커밋 상태였다.
