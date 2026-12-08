# 2026-12-08 인프라 변경 기록 (261208)

| 항목 | 내용 |
|---|---|
| 기록 범위 | Bastion 검토, 관측성 이름·라벨 정리, 새 계정 접근 기록, 인프라 이슈 #4와 Ingress 배포 방식 검토 |
| 기준 버전 | `haejwo-infra` 로컬 Terraform 및 [보안 이슈 #3 답변](https://github.com/clockout-tf/haejwo-sec/issues/3#issuecomment-7508219477) |
| 이슈 상태 | [보안 이슈 #3](https://github.com/clockout-tf/haejwo-sec/issues/3)는 Bastion 도입 필요 여부 검토 완료로 종료. 새 계정의 실제 노출 검증은 [인프라 이슈 #1](https://github.com/clockout-tf/haejwo-infra/issues/1)에 남음 |
| 검증 기준 | Terraform 코드 대조와 보안팀 의견 확인. 새 AWS 계정의 보안 그룹·실제 접속 시험은 미실행 |

## 오늘 작업 요약

- 관측성 네임스페이스·배포 이름을 `observability`로 정리하고, 알림 규칙 선택 라벨을 `app.kubernetes.io/name: haejwo-alert-rules`로 분리했다.
- 새 AWS 계정 `208905719663` 기준의 접근 예시를 정리하고, 이전 계정의 ACM ARN·설정을 그대로 재사용하지 않도록 문서에 명시했다.
- 인프라 이슈 #4에 보안팀 검토 결과와 SSE·엣지 제한의 검증 순서를 반영했다. 제한 수단과 임계값은 아직 확정하지 않았다.
- 서비스 API Ingress는 우선 기존 `haejwo-api` Argo CD Application에 포함하는 방식을 검토한다. Sync 권한 분리가 필요해지면 별도 `edge` Application을 재검토한다. 두 방식 모두 새 계정에 적용하지 않았다.

## 초기 관리 접속: Bastion 제외

- **변경 전후** · Bastion 도입 여부 검토 중 → 보안팀이 현재 설계에서는 불필요하다고 판단. 별도 공개 SSH 진입점과 키·패치·로그 관리 부담을 만들지 않는 방향을 유지한다.
- **코드 확인** · EKS API는 `eks_admin_cidrs`의 `/32`와 IAM Access Entry를 사용한다. 공용 워커 Launch Template에는 SSH 키를 지정하지 않았으며 IMDSv2를 필수로 한다. 현재 노드 역할에는 `AmazonSSMManagedInstanceCore`가 없어 SSM 접속을 이미 사용할 수 있는 구성은 아니다.
- **검토 범위** · 보안팀 답변은 이전 인프라 커밋 `f95870c` 기준이다. 새 AWS 계정에서 실제 노드·클러스터 보안 그룹과 관리 CIDR은 조회하지 않았다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 로컬 `haejwo-infra/terraform/eks.tf` | EKS API 접근 제한과 SSH 키 미지정 | 코드에서 `/32` 검증·Access Entry·Launch Template 확인 | 코드 확인 |
| 새 계정 SG·관리 CIDR | 노드 공개 인바운드와 API `0.0.0.0/0` 허용 없음 | AWS 실측 미수행 | 미실행 |

- **남은 작업** · 새 계정에 적용한 뒤 워커·클러스터 SG 인바운드와 `eks_admin_cidrs`를 확인한다. 내부 관리 접속이 실제 필요해지면 SSM Session Manager의 권한·연결 경로·비용을 별도 검토한다.
- **비용·영향** · 이번 문서 반영은 AWS 설정을 바꾸지 않아 시간당·하루당·12월 28일까지 추가 `$0`이며 크레딧 자격·잔액에 영향이 없다. Bastion을 제외하면 추가 인스턴스·공인 IP 비용과 운영 부담을 피하지만, 관리 IP 변경 때 허용 목록을 갱신해야 하고 내부 접속 필요 시 새 경로를 설계해야 한다. 실제 변경 전에는 별도 비용·크레딧·원복 검토가 필요하다.

## 엣지 제한 이슈 #4: 보안팀 검토 반영

- [보안팀 댓글](https://github.com/clockout-tf/haejwo-infra/issues/4#issuecomment-7509768172)과 [인프라 답변](https://github.com/clockout-tf/haejwo-infra/issues/4#issuecomment-7509821538)을 확인했다. 서비스 AppProject의 `namespaceResourceWhitelist`에 `Ingress`가 없고, Argo CD 관리 화면의 Ingress 파일에는 이전 계정 ACM ARN이 남아 있다. 서비스 Ingress를 Argo CD로 배포할 때만 허용 목록 추가가 필요하다. 새 계정에서 Argo CD HTTPS 접속을 구성할 때는 해당 계정의 인증서 필요 여부를 확인해야 한다. 새 계정의 실제 ACM·클러스터 상태를 조회한 결과는 아니다.
- `namespaceResourceWhitelist`는 Argo CD 프로젝트를 통한 네임스페이스 리소스 동기화 허용 목록이며, `kubectl` 직접 적용과는 별개다. 기존 ARN은 이전 계정 `792068516191`의 기록이므로 새 계정 `208905719663`에 그대로 쓰지 않는다. 새 계정에서 필요한 호스트·인증서 보유 여부와 Argo CD 외부 공개 필요성을 먼저 확인한다.
- 초기 순서는 CloudFront → ALB → BE/Redis와 정상 SSE·재연결 검증이다. WAF·Nginx는 처음에 올리지 않는다. Suricata·Fail2ban은 이번 운영 적용 범위에서 제외한다. 정상 부하 측정 후 WAF 필요성을 판단하고, 채택 시 Count 관찰 → 과차단 확인 → Block+429 검토 순서로 진행한다.
- 이번 문서 반영은 AWS 변경이 없어 추가 비용과 크레딧 차감이 시간당·하루당·12월 28일까지 `$0`이다. 실제 설정 변경에는 새 계정의 크레딧 적용·비용·원복 검토와 별도 승인이 필요하다.

## 관측성 네임스페이스 이름 정리

- `monitoring`은 이전 프로젝트에서 가져온 네임스페이스 이름이었다. 해줘의 공용 워커에는 시스템·서비스·관측성 Pod가 함께 배치될 계획이므로, 관측성 리소스의 **논리적 네임스페이스**를 `observability`로 통일했다. 별도 관측성 EC2 또는 단일 Pod를 뜻하지 않는다.
- 로컬 `haejwo-infra`의 Namespace·AppProject 목적지·두 Argo CD Application 목적지·알림 시험 규칙과 관련 설치 문서를 함께 갱신했다. 이후 사용자 결정에 따라 Helm release, Argo CD Application 이름과 파일명도 `observability`로 통일했다. 이전 EKS 환경은 삭제돼 해당 환경의 Secret·PVC 이전은 필요 없다. 새 계정 클러스터의 배포 상태는 조회하지 않았다.
- 로컬 파일 수정만 수행했다. AWS 자원·권한·크레딧 자격은 변경하지 않았으며 추가 사용량은 시간당·하루당·12월 28일까지 `$0`이다. 클러스터 배포·이전은 별도 검토와 승인 대상이다.

## 알림 규칙 선택 라벨 분리

- `observability`는 네임스페이스·Helm release·Argo CD Application 이름으로 사용하고, PrometheusRule 선택에는 `app.kubernetes.io/name: haejwo-alert-rules`를 사용하기로 했다. `monitoring`처럼 범위가 좁은 이름도 규칙 선택 라벨에 사용하지 않는다.
- 로컬 `values.yaml`의 `ruleSelector`, 차트 생성 규칙의 `additionalLabels`, 수동 알림 시험 규칙을 같은 값으로 맞췄다. ServiceMonitor의 `release: observability` 수집 대상 선택은 별개이며 변경하지 않았다.
- 새 계정 클러스터에 적용하지 않았고, 고정 Helm chart의 새 설정 렌더링은 네트워크 DNS 오류로 미검증이다. 이번 로컬 변경의 AWS 추가 사용량은 시간당·하루당·12월 28일까지 `$0`이다.
