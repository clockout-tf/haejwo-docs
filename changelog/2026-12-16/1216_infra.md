# 2026-12-16 인프라 변경 기록

| 항목    | 내용                                                                                                                                                                                                                                                                                                                                                                |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 기록 범위 | 2026-12-16 한국 시간 · 일일 재기동 확인, 워커 SSM 접속, NAT 종료 점검 강화, 운영자 서비스 배포, 운영자 배포 설계·검증 협업, BE 조사용 RDS 터널 준비 6건                                                                                                                                                                                                                                                           |
| 기준 버전 | `haejwo-infra` `main` `b9fd0b9`(이날 PR [#9](https://github.com/clockout-tf/haejwo-infra/pull/9) 커밋 `7509514`·`151e2ec`·`6a0b595`·`9912c4e`·`8d6beee`, PR [#10](https://github.com/clockout-tf/haejwo-infra/pull/10) `4697552`), 운영자 이미지 `haejwo-operator@sha256:c13b04d3…`(FE `2e244c0`), 운영자 API는 회원과 같은 BE 이미지 `api-2963fe895aa4-49217724231-1`. RDS 터널은 미커밋·미적용 |
| 검증 기준 | "통과(직접 확인)"은 작업 중 Claude가 클러스터·AWS를 읽기 전용으로 조회한 결과. apply·Sync·Secret 생성·권한 부여는 관리자가 실행했다. 브라우저 접속·로그인은 관리자 실행 결과로 판정                                                                                                                                                                                                                                             |
| 관련 기록 | [전날 인프라 기록](../2026-12-15/1215_infra.md), [같은 날 Docs 기록](1216_docs.md)                                                                                                                                                                                                                                                                                            |

## [일일 재기동] 12/15 종료 뒤 `haejwo-ops.sh start`로 API·Worker 복구 확인

- **변경 전후** · 12/15 17:35 Worker 3종·Beat 0/0, 노드 종료 → 12/16 아침 노드 새로 기동, API·Redis·ES·Worker 3종·Beat 전부 Running
- **구현·작업 내용** · 관리자가 `haejwo-ops.sh start`를 실행했다. 새 노드 `ip-10-42-20-30`이 10:25에 생성됐고, Redis·ES는 10:35, Worker·Beat·API는 10:37에 기동했다. 전날 기록에서 `미실행`으로 남긴 재기동 확인을 이 결과로 판정한다. 아래 수치는 17:16(KST) 조회 기준이다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Worker Redis 재연결 | 3종 모두 TLS로 연결 후 ready | `worker`·`control`·`long` 10:37 `Connected to rediss://…` 후 ready, 재시작 0 | 통과(직접 확인) |
| Beat → Worker | 예약 작업 발행·처리 | 10:38부터 `dispatch-due`·`recover` 발행, Worker `succeeded` 로그 이어짐 | 통과(직접 확인) |
| 오류 로그 | 기동 이후 오류 없음 | Worker 3종·Beat 로그에 `ERROR`·`CRITICAL`·`Traceback` 0건 | 통과(직접 확인) |
| 전날 대기 작업 처리 여부 | 종료 중 쌓인 작업 재처리 확인 | 작업별 대조는 하지 않음 | 미실행 |

- **근거** · `kubectl get nodes/pods`, Worker·Beat 로그(12/16 조회)
- **남은 작업** · 종료→재기동 때 중단 중 쌓인 작업과 재기동 후 처리 결과를 작업 단위로 대조

## [워커 SSM] 노드 역할에 `AmazonSSMManagedInstanceCore` 추가 (`7509514`)

- **변경 전후** · SSM 관리 대상 0대, 비공개 워커 OS 진단 수단 없음 → 비공개 워커가 SSM에 등록되고 관리자가 Session Manager로 접속
- **구현·작업 내용** · `terraform/eks.tf`의 공유 노드 역할 정책 목록에 관리형 정책 1개를 추가했다. 같은 역할을 `general`·`general-private`·`gpu-spot`이 함께 쓰므로 세 그룹 모두에 적용된다. 정책에 포함된 Parameter Store 읽기 권한은 서울 파라미터 0개를 확인하고 진행했고, 민감값을 저장하기 전 범위를 다시 검토한다. Bastion·SSH 인바운드·VPC 엔드포인트·계정 단위 기본 호스트 관리 설정은 추가하지 않았다. 워커는 기존 NAT로 SSM에 연결한다. plan(추가 1) 후 관리자가 11:42 apply했다. Session Manager 자체 추가 요금은 $0이고 NAT 처리량만 늘어난다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| plan 범위 | 정책 연결 1개만 추가 | `1 to add, 0 to change, 0 to destroy` | 통과(직접 확인) |
| 워커 등록 | 현재 private 워커가 Online | 11:45 `i-077901872e7579162` Online, Agent 3.3.5828.0 | 통과(직접 확인) |
| 관리자 세션 | 세션 시작·호스트 확인·종료 | 플러그인 1.2.896.0, `ssm-user`·`ip-10-42-20-30` 확인 후 종료 | 통과(관리자 실행) |
| 워커 교체 후 자동 등록 | 새 인스턴스가 수동 조치 없이 Online | 다음 노드 기동 때 확인 | 미실행 |

- **근거** · `terraform/eks.tf`, [AmazonSSMManagedInstanceCore](https://docs.aws.amazon.com/aws-managed-policy/latest/reference/AmazonSSMManagedInstanceCore.html), [Session Manager 사용 조건](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-prerequisites.html)
- **남은 작업** · 다음 `haejwo-ops.sh start` 때 새 워커 ID로 등록·접속 재확인

## [NAT 종료 점검] `nat-off-check`가 조회 실패를 노드 0대로 오인하지 않도록 강화 (`151e2ec`)

- **변경 전후** · 노드 그룹 조회가 실패해도 0대로 판단할 수 있음 → 확인되지 않으면 NAT 종료 전 점검을 중단
- **구현·작업 내용** · `scripts/haejwo-ops.sh`에서 노드 그룹 조회는 `ResourceNotFound`만 0대로 보고 그 밖의 실패는 중단한다. NotReady를 포함해 Kubernetes 노드가 하나라도 있거나 `worker-private-a` 서브넷에 종료되지 않은 EC2가 남아 있으면 중단한다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 조회 실패·잔여 노드·잔여 EC2 | 각 경우 점검 중단 | 코드 검토만 했고 실제 NAT 종료 시험은 하지 않음 | 미실행 |

- **근거** · `scripts/haejwo-ops.sh`
- **남은 작업** · NAT 일일 운영 방식 결정 후 실제 종료 흐름에서 확인

## [운영자 서비스] `ops.haejwo.de5.net` 배포 — 전용 CloudFront, 기존 내부 ALB 공유 (#9·#10)

- **변경 전후** · 운영자(서비스 관리자) 배포 없음 → 운영자 전용 CloudFront → 기존 내부 ALB(VPC origin 재사용) → 운영자 Pod, 허용 IP 1개에서만 접근
- **구현·작업 내용** · 보안 담당자와 합의한 B안대로 ALB를 새로 만들지 않고 회원 API의 내부 ALB를 공유했다. 운영자 Pod는 Next.js standalone·Gateway·운영자 API 3개 컨테이너로 구성했다(`apps/haejwo-operator`). 내부 ALB Ingress에 운영자 Host 규칙과 서울 ACM 인증서를 SNI로 추가했다(`4697552`). `terraform/operator.tf`로 전용 CloudFront와 IP 허용 목록을 만들었고, 서울·버지니아 북부 ACM은 관리자가 신청해 DNS 검증했다. 운영자 이미지 digest는 `prepare-operator.py pin`으로 고정했다. 운영자 Secret `haejwo-operator-runtime`에는 회원과 다른 OAuth 클라이언트와 별도 세션 키를 넣었다. 관리자가 Argo `haejwo-operator` 등록·Sync, `haejwo-api` Sync, Terraform apply(추가 2), DNSHE `ops` CNAME 등록, js 계정 서비스 운영자 권한 부여(07:55 UTC)를 실행했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 운영자 Pod | 전부 Ready | 3/3 Ready | 통과(직접 확인) |
| 공유 ALB | 기존 ALB 유지, 대상 healthy, 회원 경로 영향 없음 | ALB ARN 변화 없음(`…/1de7cb9f05dfa9fe`), 인증서 2개(회원 기본·ops SNI), Host 규칙 2개, 대상 그룹 2개 healthy, 회원 health 200 | 통과(직접 확인) |
| Terraform | 운영자 자원만 추가 | `2 to add, 0 to change, 0 to destroy`, CloudFront `E37OGQQJHM94S3` Deployed | 통과(직접 확인) |
| 접근 제한 | 허용 IP만 접속, 우회 주소 차단 | 허용 IP `ops` 200, 기본 `*.cloudfront.net` 주소 403, 비허용 IP(LTE) 403 | 통과(관리자 실행) |
| 운영자 로그인 경계 | 비운영자는 거부, 운영자는 기능 사용 | 비운영자 계정 로그인 거부, js 계정으로 팀·구성원 조회와 소속 지정 성공, 감사 기록 `succeeded` | 통과(관리자 실행) |
| 종료→재기동 | 운영자 Pod 포함 복구 | 다음 stop·start 때 확인 | 미실행 |

- **근거** · PR [#9](https://github.com/clockout-tf/haejwo-infra/pull/9)·[#10](https://github.com/clockout-tf/haejwo-infra/pull/10), `apps/haejwo-operator/README.md`, `terraform/operator.tf`, [AWS VPC origin](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-vpc-origins.html)
- **남은 작업** · 종료→재기동 복구 시험. 운영자 FE(`operator/`)가 FE CI typecheck·build 대상에 없어 CI 편입 필요. **운영 주의:** 허용 IP 값 파일(`operator.auto.tfvars`)은 Git 제외라 apply한 PC에만 있다. 다른 PC에서 이 파일 없이 plan하면 운영자 자원 삭제 계획이 나오므로 destroy가 보이면 apply하지 않는다. 작업 PC 공인 IP가 바뀌면 값을 고쳐 다시 apply한다. BE 이미지가 바뀌면 `prepare-operator.py pin`으로 운영자 매니페스트를 다시 고정한다.

## [운영자 배포 설계·검증 협업] B안 코드 준비와 배포 후 검토

- **변경 전후** · 회원 S3 정적 배포만 준비된 상태 → 운영자 Next.js standalone·Gateway·운영자 API를 별도 이미지와 Pod로 구성하고, 기존 내부 ALB·VPC origin을 공유하는 B안의 적용 절차를 마련했다. 보안 담당자와 B안을 합의한 결정은 사용자가 전달했다.
- **구현·작업 내용** · Codex가 운영자 매니페스트, 전용 CloudFront·IP 제한 Terraform, 이미지 빌드·digest 고정 및 Ingress 전환 스크립트, 일일 운영 스크립트의 운영자 Pod 처리를 준비했다. 운영자 인증서는 관리자가 서울과 버지니아 북부에 직접 신청했다. DNS 검증 지연 시 공개 조회에서 CNAME 이름의 `.ops` 누락을 찾아 수정 위치를 안내했다. 두 인증서가 `ISSUED`가 된 뒤 등록할 수 있는 배포 자원이 CloudFront·Function 2개이고 기존 자원 변경·삭제는 0개임을 plan으로 확인했다. 최초 준비 커밋 `a3de471`을 `feat/gpu-spot-node-group`에 푸시했고, 후속 인증서 ARN·허용 IP·이미지 digest·절차 수정은 `feat/operator-service`의 `9b59901`에 커밋·푸시했다. 실제 배포와 접근 시험 결과는 위의 [운영자 서비스] 항목에 기록돼 있다.
- **검토 판단** · 회원 CloudFront의 응답 헤더 정책을 운영자 배포에 그대로 붙이면 Gateway가 설정하는 `no-referrer`와 HSTS 300초를 덮어쓴다. Gateway의 요청별 CSP nonce 및 보안 헤더를 유지하고, CloudFront 자체 403과 ALB 오류 응답은 별도 확인 대상으로 남겼다. `precondition` 안내 문구는 실제 검사 조건에 맞게 고쳤다. 한 공인 IPv4만 허용하도록 했으며, 로컬 `operator.tfvars`는 Git에서 제외했다.

| 검증 조건·환경               | 기대 결과                       | 실제 관찰 결과                                                                             | 판정     |
| ---------------------- | --------------------------- | ------------------------------------------------------------------------------------ | ------ |
| Terraform·매니페스트 정적 검사  | 운영자 설정과 이미지 고정이 유효          | `terraform fmt -check`·`validate` 통과, `kubectl kustomize`에서 운영자 FE와 BE 이미지 digest 확인 | 통과(로컬) |
| CloudFront 접근 함수 모의 시험 | 지정 Host·IP만 통과              | 허용 IP, 다른 IP, 다른 Host, Host 없음 네 경우 검사 통과                                            | 통과(로컬) |
| Gateway 보안 헤더 모의 시험    | 차단 응답에도 보안 헤더와 요청별 nonce 유지 | 세 차단 요청에서 HSTS·nosniff·DENY·no-referrer와 서로 다른 nonce 확인                              | 통과(로컬) |
| 실제 이미지 빌드·배포           | GHCR 이미지 생성과 운영자 접속         | Codex의 로컬 Docker 빌드는 미실행. 이후 이미지 발행·Sync·접속 시험은 위 운영자 서비스 항목에 기록                     | 별도 실행  |

- **근거** · `haejwo-infra` 커밋 `a3de471`·`9b59901`, [운영자 배포 절차](https://github.com/clockout-tf/haejwo-infra/blob/feat/operator-service/apps/haejwo-operator/README.md), 위 [운영자 서비스]의 실제 배포 기록
- **남은 작업** · FE 운영자 화면은 현재 회원 FE CI의 typecheck·build 대상이 아니다. 위험을 알고 1차 배포를 진행했으며 FE 담당자가 공용 코드를 분리할 예정이고, 이후 운영자 CI 검사를 검토한다. BE·FE 이미지 호환성은 담당자가 맞춘다. 운영자 Pod를 포함한 일일 stop→start 복구 시험은 미실행

## [BE 조사용 RDS 터널] 기간 한정 SSM 포트 포워딩과 조사 전용 DB 역할 준비 (미커밋·미적용)

- **변경 전후** · BE 담당자의 운영 DB 조회 경로 없음 → 공용 v1 템플릿 정리 전 영향 조사를 위한 읽기 전용 경로 초안 작성. 아직 AWS·DB에 만든 것은 없다.
- **구현·작업 내용** · BE 요청(공용 템플릿을 참조하는 행의 식별 열·건수만, 1영업일, 수정·삭제 없음)에 맞춰 두 부분을 준비했다.
  - `terraform/be-db-tunnel.tf` · `be_db_tunnel_expires_at`(UTC)을 넣을 때만 자원을 만든다. RDS 주소·5432로 고정한 전용 Session 문서, 작업 전용 IAM 사용자를 만들고, `general-private` 워커에서 이 문서로만 세션을 열 수 있게 했다. 셸 세션과 다른 문서는 허용하지 않는다. 시작·조회 권한은 `aws:CurrentTime`으로 만료되고, 자기 세션 종료는 만료 뒤에도 허용한다. 접근 키는 state에 비밀값이 남지 않도록 Terraform 밖에서 만들고 종료 때 삭제한다. 끝나면 변수를 null로 되돌려 apply해 삭제한다.
  - `scripts/db-investigation/` · `00_precheck`(필요 열·PUBLIC 권한·기존 역할 확인) → `01_create`(View 소유 NOLOGIN 역할과 `investigation` 스키마 View만 SELECT하는 로그인 역할, 읽기 전용·30초 제한) → `02_verify`(조회 성공, 원본 테이블·쓰기 거부) → `03_revoke`(로그인 차단·세션 종료·스키마·역할 삭제). 승인 스냅샷 원문, 보고서 제목·본문, 수신자, 파일 내용은 내보내지 않고 스냅샷 JSON은 공용 템플릿 ID 포함 여부만 계산한다. 앱·마스터 DB 계정은 전달하지 않는다.

| 검증 조건·환경             | 기대 결과                 | 실제 관찰 결과 | 판정  |
| -------------------- | --------------------- | -------- | --- |
| Terraform plan·apply | 터널 자원만 추가             | 미실행      | 미실행 |
| DB 역할 권한             | View 조회만 성공, 원본·쓰기 거부 | 미실행      | 미실행 |
| 종료·회수                | IAM·문서·DB 역할 모두 삭제    | 미실행      | 미실행 |

- **근거** · BE 요청, `erd.md`(템플릿·승인 관계), [Session Manager 포트 포워딩](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html), [세션 로그 한계](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-logging.html)
- **남은 작업** · 영향·원복·비용 검토 후 승인받아 커밋·적용. 포트 포워딩은 통신 내용이 기록되지 않으므로 감사 기록 방식 결정. BE 요청서의 `owner_company_id`는 ERD에 없어 View에서 제외했고, BE가 dev→main 병합 후 알려 주면 반영
