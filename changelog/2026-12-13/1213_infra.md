# 2026-12-13 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-13 한국 시간 · 설계 결정 반영 1건, 기반 인프라 생성 1건 |
| 기준 버전 | `haejwo-docs` `main`·`haejwo-infra` `main`의 미커밋 문서 변경 · `haejwo-be` 로컬 코드 대조 |
| 검증 기준 | 보안 산출물 3부(가드레일 정책 및 보안 관제 리포트)와 BE 계측 코드 대조. AWS 적용·실행 시험은 하지 않음 |

## [보안 대시보드] 배포 환경의 보안 대시보드를 ELK 대신 Grafana로 결정

- **변경 전후** · 보안 화면은 Kibana, 운영 화면은 Grafana로 나누는 ELK 도입 계획 → 같은 Grafana에 보안 전용 Organization을 두고 Prometheus 지표·Alertmanager Discord 알림으로 구성. 배포 환경에 ELK/Kibana는 두지 않고 Elasticsearch는 문서 검색 전용. 운영 지표 조회 권한까지 분리할지는 [인프라 #7](https://github.com/clockout-tf/haejwo-infra/issues/7)에서 보안팀 확인 중이며, 답을 받기 전에는 보안팀에 공용 Prometheus 데이터 소스 접근을 주지 않음
- **구현·작업 내용** · [시스템 구조도 5절](../../system-architecture.md)의 관측성 행과 ARCH-05 안내, [기술 스택 3.3절](../../tech-stack.md)에 메모 추가. `haejwo-infra`의 kube-prometheus-stack README와 네임스페이스 기준 문서에도 같은 내용을 기록

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 보안 산출물 요구와 대조 | 보안팀이 원하는 집계·알림 경로와 일치 | 3부 3절·8절이 Alertmanager→비공개 Discord, Prometheus 기반 지표를 명시. 보안팀은 도구와 무관하게 인프라·서비스 대시보드와의 분리를 요구(사용자 보고) | 통과 |
| BE 계측 코드 대조 | 대시보드에 필요한 필드가 기록됨 | 보안 이벤트는 stdout JSON `security/http.denied`에 `operation`·`status`·`error_code`·`request_id` 포함. OTel 지표 `haejwo.http.count`에는 `error_code` 없음. 규칙 ID·위험 등급 필드 없음. G-02·G-04 탐지 이벤트 없음 | 실패(선행 작업 필요) |
| 실제 Grafana·Alertmanager 구성 | 보안 Organization과 알림 동작 | 관측성 스택 미설치로 시험하지 않음 | 미실행 |

- **근거** · 보안 산출물 3부, `haejwo-be/app/platform/observability/__init__.py`의 `Telemetry.event()`·`measure()`
- **남은 작업** · 보안팀 답변([인프라 #7](https://github.com/clockout-tf/haejwo-infra/issues/7))에 따른 조회 경계 설계, 실제 가드레일 판정 지점의 규칙별 지표 설계(HTTP 거부 건수만으로는 부족, `request_id`는 지표 라벨에 넣지 않음), BE 지표에 `error_code` 속성 추가 요청, `error_code`→규칙(G-xx)·위험 등급 매핑을 BE·보안팀과 확정, BE OTLP→Prometheus 연결, Grafana 보안 Organization·보안팀 접속 경로, 상·중 등급 알림 규칙, ARCH-05 작성

## [기반 인프라] 새 AWS 계정에 VPC·EKS·RDS·회원 FE 배포 기반 생성

- **변경 전후** · Terraform 코드만 있고 새 계정(`208905719663`)에는 자원 없음 → VPC·서브넷, EKS 1.36(`general` `m6i.xlarge` 1대, 애드온 vpc-cni·coredns·kube-proxy·aws-ebs-csi-driver), IAM 역할(LB Controller·EBS CSI·BE 앱 IRSA), RDS PostgreSQL Multi-AZ, 회원 FE S3·CloudFront, EKS·VPC 흐름 로그 그룹 생성. NAT·내부 ALB·STT 노드는 아직 없음
- **구현·작업 내용** · `haejwo-infra` `terraform/`의 `ebs-csi.tf`·`be-irsa.tf`·`frontend.tf` 추가, 노드 그룹 대수는 `ignore_changes`로 Terraform 관리에서 빼고 `scripts/haejwo-ops.sh`가 시작·종료 관리. Worker·Redis·ES 매니페스트와 내부 TLS 스크립트는 작성만 하고 배포하지 않음. [시스템 구조도 5.5절](../../system-architecture.md) 상태 갱신

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| `terraform apply`(관리자 직접 실행) | 62개 생성 | 60개 생성 후 Access Entry 2개 실패: 역할 ARN에 경로(`role/managed/…`) 누락. ARN 수정 후 2개 생성 | 통과(수정 후) |
| `kubectl get nodes` | 노드 Ready | 처음엔 응답 없음: EKS 공개 API 허용 `/32`와 현재 공인 IP 불일치. 허용 IP 갱신 후 노드 1대 Ready | 통과(수정 후) |
| 관리형 애드온 | 4종 ACTIVE, kube-system Pod Running | 4종 ACTIVE, Pod 7개 Running | 통과 |
| 회원 FE S3→CloudFront | 테스트 객체 200, 경로 `index.html` 변환, 보안 헤더, S3 직접 접근 차단 | `/x/`·`/x` 모두 200, HSTS·X-Frame-Options·nosniff·Referrer-Policy 확인, S3 직접 403. 테스트 객체 삭제 | 통과 |
| BE 앱 IRSA | 업무 S3·파일 KMS 허용, 다른 버킷 거부 | 임시 Pod에서 S3 쓰기·읽기·버전 삭제, KMS 데이터 키 성공. FE 버킷 읽기·서명 키 공개키 조회 거부. 임시 Pod·네임스페이스 삭제 | 통과 |
| 클러스터→RDS | 5432 연결, 외부 차단 | 클러스터 `pg_isready` accepting connections, 사설 IP만 존재해 관리자 PC에서 접속 불가 | 통과 |
| 노드·RDS 시작·종료 스크립트 | 1→0→1, RDS 중지·시작 | 실제 실행 전 | 미실행 |

- **근거** · `terraform apply` 출력, `kubectl get nodes`·`aws eks describe-addon`, 임시 점검 Pod 로그
- **남은 작업** · 시작·종료 스크립트 실제 검증, FE 정적 빌드 업로드, ACM 인증서(us-east-1·서울)와 DNSHE 루트 이름 연결 방식 확인, LB Controller·Argo CD·내부 TLS 설치, ES 사용자 지정 CA([BE #215](https://github.com/clockout-tf/haejwo-be/issues/215)), DB 역할·migration(별도 승인), STT 2차 배포
