# 2026-12-22 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 12/22 KST · PROD 회원 배포, 보안·배포 권한, DEV 운영 검증 3건 |
| 기준 버전 | 회원 FE `4081186`, PROD BE `5e44d16`, PROD DB 리비전 `0048_company_pc_sources` |
| 검증 기준 | Terraform plan과 AWS·Argo CD 조회, 공개 HTTPS 응답, 브라우저 로그인, DB 검증 Job |
| 관련 기록 | [12/21 인프라 변경 기록](../2026-12-21/1221_infra.md) |

## [PROD 배포] 회원 FE와 API를 별도 도메인에서 기동

- **변경 전후** · 독립 PROD 기반에 회원 FE와 API를 배포했다. 공식 서비스와 기존 사용자 데이터는 DEV에 유지했다.
- **구현·작업 내용** · PROD Git 읽기 전용 연결, 수동 Argo Sync, S3·CloudFront, 서울 ACM·내부 ALB·VPC origin, GHCR·내부 TLS·앱 Secret을 구성했다. PROD에서 DB 역할을 만들고 수동 스냅샷 후 migration을 실행했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| RDS 스냅샷과 migration | 스냅샷 가용, 고정 이미지와 DB 리비전 일치 | 스냅샷 available, Alembic head 일치, public 테이블 86개, 앱 계정 TLS 1.3과 public CREATE 거부 확인 | 통과 |
| Argo 및 데이터 계층 | data → API → workers 순서로 기동 | Redis·ES·API·일반 워커 3종·Beat Ready. STT 0대, 캐시 PVC는 소비자 대기 | 통과 |
| 공개 PROD·OAuth | FE·health 200, 로그인 후 세션 유지 | Google 콜백 303, /api/v1/me 200, 새로고침 후 로그인 유지 | 통과 |

- **근거** · [PROD 엣지 #50](https://github.com/clockout-tf/haejwo-infra/pull/50) · [BE 승격 #53](https://github.com/clockout-tf/haejwo-infra/pull/53)
- **남은 작업** · PROD의 실제 보고서 생성·재검수와 STT는 별도 시험한다.

## [#46] PROD 보안 설정과 FE 배포 권한 분리

- **변경 전후** · PROD 응답 보안 헤더와 WAF 요청 제한을 적용하고, 운영 중인 Ingress를 Git에서 관리하도록 했다. PROD 회원 FE 전용 OIDC 역할을 생성했다.
- **구현·작업 내용** · GitHub Environment의 배포 브랜치를 main으로 제한했다. IAM 역할은 PROD 회원 S3 읽기·쓰기와 해당 CloudFront 캐시 무효화 권한을 가진다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| PROD 보안 헤더·WAF 구성 | 헤더 응답 및 WAF 연결 | 보안 헤더와 WAF의 규칙·로그 설정, CloudFront 연결 확인. PROD에서 실제 429는 미시험 | 구성 통과 · 차단 미실행 |
| 운영 Ingress 인수 | ALB 유지, API health 200 | #54 Sync 후 Argo Synced / Healthy, ALB ARN·DNS와 VPC origin 유지, health 200 | 통과 |
| PROD OIDC 설정 | 새 역할과 Environment의 범위 확인 | IAM 정책과 main 제한 확인, 후속 plan No changes | 통과 |
| OIDC 역할 인수·임시 업로드 | 임시 객체 업로드 후 같은 내용 조회 | 로컬 워크플로 준비와 문법 검사 완료 | 미실행 |

- **근거** · [보안 헤더 #51](https://github.com/clockout-tf/haejwo-infra/pull/51) · [WAF #52](https://github.com/clockout-tf/haejwo-infra/pull/52) · [Ingress #54](https://github.com/clockout-tf/haejwo-infra/pull/54) · [OIDC #55](https://github.com/clockout-tf/haejwo-infra/pull/55)
- **남은 작업** · 실제 OIDC 업로드를 검증한 뒤 S3 쓰기 제한을 준비한다. PROD CSP Report-Only는 별도 단계다.

## [DEV 운영] CSP 미리보기, 관측성, STT·GPU 시험

- **변경 전후** · DEV CSP 시험에서 PDF 미리보기 동작을 확인하고, Grafana를 전용 관측 노드에 설치했다. STT 수정 이미지와 GPU Spot 실험을 점검했다.
- **구현·작업 내용** · PDF 미리보기용 `blob:` 허용을 DEV 시험 정책에 반영하고, EKS 거부 경보의 내부 이벤트 필터를 수정했다. GPU Spot 회수 이후 모델 서버를 다시 기동했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| DEV CSP 시험 쿠키 | PDF 미리보기와 새 탭 열기 | 강력 새로고침 후 두 동작 확인. 304 응답에서 이전 정책이 남는 조건 확인 | 시험 통과 |
| Grafana·경보 | 수집 대상 정상, 내부 이벤트 오경보 완화 | Grafana 수집 대상 25개 정상, 필터 수정 후 DEV·PROD 경보 OK 확인 | 통과 |
| STT 재시험 | 긴 녹음과 낮은 음량 처리 | 긴 녹음 전사 성공, 작은 소리는 무음 처리 | 일부 확인 |
| GPU Spot | 회수 후 추론 복구 확인 | 수동 재기동 후 가상 요청 6건의 출력 형식 검증 통과. 회수를 동반한 지속 가용성은 확인하지 못함 | 복구 통과 |

- **근거** · [CSP #5](https://github.com/clockout-tf/haejwo-infra/issues/5) · [경보 #49](https://github.com/clockout-tf/haejwo-infra/pull/49) · [STT #16](https://github.com/clockout-tf/haejwo-infra/issues/16) · [STT 전사 오류 BE #397](https://github.com/clockout-tf/haejwo-be/issues/397) · [GPU #34](https://github.com/clockout-tf/haejwo-infra/issues/34)
- **남은 작업** · STT 후속 과제: 작은 뉴스 음성과 1분 무음을 녹음한 96.3초 파일이 전부 무음으로 제외됐다. 무음 감지(VAD)가 지나치게 거른 것인지 녹음 음량이 너무 작았던 것인지는 확인하지 못했다. 같은 음성을 음량별로 녹음하고 VAD 켬·끔을 비교해 원인을 확인한다.
