# 2026-12-14 인프라 변경 기록

| 항목    | 내용                                                                                                                                                                                                                                                                         |
| ----- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 기록 범위 | 2026-12-14 한국 시간 · 기반 설치, 이미지 배포 흐름, 데이터 서비스, 회원 FE, DB 초기화, 운영, AI 서비스 검토 7건                                                                                                                                                                                              |
| 기준 버전 | `haejwo-infra` `main` `a07f2b1`(이날 커밋 `512c0d0`·`b511514`·`c2b3148`·`eb88e3c`·`9fcd6a3`·`a07f2b1`), `haejwo-be` `main` `98318c5`(#216 병합)·`2963fe8`(#219, #217 포함), `haejwo-docs` `main` `d8cfba3`(이 문서는 미커밋), BE 배포 이미지 `api-2963fe895aa4-49217724231-1@sha256:2f036bf9…` |
| 검증 기준 | `배포 추적 기록`의 관리자 실행·사용자 보고 결과. "통과(직접 확인)"은 작업 중 Claude가 클러스터·AWS를 읽기 전용으로 조회하거나 임시 Pod로 확인한 결과(임시 Pod는 확인 후 삭제). 종료 상태는 20:39·작성 직전 AWS 재조회                                                                                                                                |
| 관련 기록 | [전날 인프라 기록](../2026-12-13/1213_infra.md)                                                                                                                                                                                                                                   |

## [기반 설치] LBC·Argo CD와 스토리지 경로 준비

- **변경 전후** · 전날 생성한 EKS 기반만 있음 → LBC 3.7.0·Argo CD 10.20.0 설치, `haejwo-storage` Sync로 gp3 StorageClass 생성
- **구현·작업 내용** · 이전 계정을 가리키던 로컬 kubeconfig 컨텍스트를 새 계정 클러스터로 바로잡고, Argo 저장소와 수동 Sync Application을 연결했다. BE main의 ES 사용자 지정 CA 변경이 포함된 이미지를 확인했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 새 계정 EKS·Argo 연결 | 새 클러스터 접근, StorageClass 생성 | 운영 기록상 kubeconfig가 새 계정 ARN을 가리키고 `haejwo-storage`가 Synced/Healthy였다. `haejwo-data-gp3` 생성 확인 | 통과(운영 기록) |
| 서비스 Ingress | 내부 ALB 생성 | 이날 Ingress·LoadBalancer는 아직 없었다 | 미실행 |

- **근거** · 배포 추적 기록 2026-12-14 LBC·Argo CD 설치 항목, BE [#215](https://github.com/clockout-tf/haejwo-be/issues/215)
- **남은 작업** · API·Worker Sync 뒤 내부 ALB와 CloudFront API origin 연결

## [이미지 배포 흐름] BE main CI가 infra 이미지 태그를 자동 커밋 (D20, BE #216)

- **변경 전후** · BE 이미지 태그를 사람이 infra 매니페스트에 옮겨 적어야 함 → BE `main` CI가 GHCR 발행 직후 `haejwo-infra` `apps/haejwo-api`·`apps/haejwo-workers`의 `kustomization.yaml` `newTag`·`digest`를 자동 커밋. Argo CD Sync는 수동 유지. 이미지 보안 스캔은 보안팀 담당
- **구현·작업 내용** · infra 매니페스트의 이미지를 `images:` 블록으로 모으고, BE [#216](https://github.com/clockout-tf/haejwo-be/issues/216)에서 BE 담당자 승인('b') 후 publish 단계 뒤에 갱신 단계를 추가했다(`216-ci-infra-image-tag-main` → main `--no-ff` 병합 `98318c5`). 쓰기 권한 Deploy key `haejwo-be-ci`(infra), BE Secret `HAEJWO_INFRA_DEPLOY_KEY`, GitHub 호스트 키 고정, tag·digest 형식 검사, 푸시 충돌 시 rebase 재시도 3회. GHCR 패키지가 비공개라 `haejwo` namespace에 pull Secret `ghcr-pull`(관리자가 `read:packages` 토큰으로 직접 생성, Git 미포함)을 만들었다. Argo CD는 읽기 전용 Deploy key로 infra 저장소를 읽는다

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| BE main CI 1차 실행 | 이미지 발행 후 infra 자동 커밋 | 실행 49201515093 성공 → infra `512c0d0` | 통과(직접 확인) |
| #217(ES CA) 포함 main 실행 | 새 이미지와 infra 커밋 | 실행 49217724231 성공 → infra `c2b3148`, 이미지 안에 `ca_certs` 코드 포함을 임시 Pod로 확인 | 통과(직접 확인) |
| 비공개 이미지 pull | 클러스터에서 pull 성공 | `ghcr-pull`로 임시 Pod pull·실행 성공 | 통과(직접 확인) |
| 자동 Sync | 하지 않음 | Argo Application 자동 Sync 꺼짐 유지 | 통과 |

- **근거** · BE [#216](https://github.com/clockout-tf/haejwo-be/issues/216)(완료 댓글 후 닫음), 결정 D20
- **남은 작업** · 이미지가 바뀌면 Sync 전에 새 migration revision 여부 확인(`haejwo-db.sh image`). 토큰·Deploy key 회전 절차

## [데이터 서비스] Redis TLS와 Elasticsearch nori·PVC 기동

- **변경 전후** · Redis·ES 매니페스트와 내부 TLS 절차만 준비됨 → Redis TLS·인증 동작, ES 9.5.7의 `analysis-nori`와 20GiB PVC 기동 확인
- **구현·작업 내용** · 내부 TLS `init`으로 Secret 4개·CA ConfigMap 1개를 만들었다. infra Actions [실행 49225201291](https://github.com/clockout-tf/haejwo-infra/actions/runs/49225201291)에서 nori 이미지를 발행하고 매니페스트에 고정했다. 처음에는 자리표시자 이미지의 실패 Pod가 StatefulSet 교체를 막아, 해당 Pod를 삭제한 뒤 같은 PVC로 재기동했다. 20GiB PVC·EBS(gp3, 2a, Retain)는 ES 이미지 발행 전 `haejwo-data`를 **실수로 전체 Sync**했을 때 생성됐다(ES는 `ErrImagePull`, Argo에서 replicas 0으로 내림). 계획된 볼륨이라 유지했고, 이후 Redis만 골라 Sync하는 절차를 매뉴얼에 남겼다. ES 이미지는 infra `images/elasticsearch/Dockerfile`(9.5.7 + `analysis-nori`)과 `es-image.yml` workflow(`eb88e3c`)로 만들고 `9fcd6a3`에서 tag@digest로 고정했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Redis 인증·TLS | 인증된 TLS만 연결 | 인증 시 `PONG`, 무인증 `NOAUTH`, 평문 연결 거부 | 통과(직접 확인) |
| ES 분석기·저장소 | nori 분석, PVC 연결 | ES green, 9.5.7, `analysis-nori`, 한국어 형태소 분석 동작, 기존 20GiB PVC 재사용(EBS CSI 동적 생성 확인) | 통과(직접 확인) |
| ES 접근 제한 | 무인증·잘못된 TLS 거부 | 무인증 401, CA 없는 TLS(curl exit 60)·평문 HTTP 거부 | 통과(직접 확인) |
| ES 이미지 발행 | nori 포함 이미지 | infra Actions 49225201291 성공, 네트워크 차단 상태에서 `analysis-nori` 확인, 클러스터 pull 확인 | 통과(직접 확인) |
| 노드 재생성 뒤 데이터 보존 | ES 색인 유지, Redis 초기화 | 실제 `1→0→1` 복구 시험 기록 없음 | 미실행 |

- **근거** · 배포 추적 기록 2026-12-14 내부 TLS·ES 이미지·기동 항목
- **남은 작업** · 노드 재생성 후 ES 색인 보존 확인. Redis는 결정된 초기화 방식(A안)을 따른다.

## [회원 FE] CloudFront HTTPS 공개 경로 연결

- **변경 전후** · CloudFront 기본 주소에서 정적 파일 시험 → `https://haejwo.de5.net`으로 9개 경로 제공
- **구현·작업 내용** · 서울·us-east-1 ACM 인증서 발급 확인 후 CloudFront 별칭과 DNSHE 레코드를 연결했다. FE 정적 빌드(3,001개 파일)를 캐시 헤더를 나눠 S3에 올렸다(`index` 계열 `no-cache`, 폰트 `font/woff2`). 해당 빌드는 로컬 Node·npm 버전 차이 때문에 격리 사본에서 만든 임시 산출물이다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 회원 페이지·TLS | 9개 경로 200, HTTP→HTTPS | 9개 경로 200, 인증서 `CN=haejwo.de5.net`(만료 2027-06-30), HTTP 요청 301, CloudFront `Deployed` | 통과(직접 확인) |
| Google 소유 확인 TXT | 소유 확인 유지 | DNSHE ALIAS가 루트 CNAME으로 응답해 같은 이름의 Google TXT가 조회되지 않음. 팀장 확인 결과 이미 소유 확인을 마친 도메인이라 유지 위험 낮음 | 해당 없음(팀장 확인) |
| `/api/v1/*` | 내부 ALB를 거쳐 API 응답 | API origin 미연결로 `/api/v1/me`가 403 | 미실행 |

- **근거** · 배포 추적 기록 2026-12-14 FE 업로드·CloudFront 별칭 항목
- **남은 작업** · FE CI 정식 빌드로 교체, API origin 연결. Google 재확인 요구가 오면 HTML 파일 확인 방식으로 대체. 전역 CloudFront 오류 페이지가 API JSON 오류를 바꾸지 않도록 별도 검토

## [DB 초기화] 앱·migration 역할과 스키마 준비

- **변경 전후** · `haejwo` DB에 관리자 계정만 있음 → `haejwo_app`·`haejwo_migrator` 역할 생성, BE migration 적용
- **구현·작업 내용** · infra `scripts/haejwo-db.sh`·`rds-bootstrap.py`(`a07f2b1`)를 만들고 Codex 검토 3회를 반영했다: 비밀번호를 로컬 사본(600)→Secret 순으로 먼저 저장, `prepare` 부분 상태 이어서 완료와 URL·`PASSWORD` 일치 검사, `bootstrap resume`(로그인 확인 후 멱등 설정만, 자동 역할 삭제 없음), `BE_IMAGE` 고정과 매 단계 origin/main 대조, `SNAPSHOT_ID`(같은 DB·2시간 이내·`be-image` 태그) 필수, verify의 시퀀스 권한·alembic head 확인. 실행 전 Job 매니페스트 서버 dry-run, 모의 DB·가짜 kubectl 시험을 통과했다. 관리자 실행 기록에 따르면 `image` → `prepare` → `check` → `bootstrap create` → migration 전 스냅샷 → `migrate` → `verify`를 수행했다. 실행 중 `BE_IMAGE`·`SNAPSHOT_ID` 미지정 단계는 안전장치로 시작 전에 멈췄고, migrate 전에 돌린 verify는 `alembic_version` 없음으로 실패해 남은 Job을 지운 뒤 재실행했다. 스냅샷 `haejwo-dev-pre-migration-20261214-171132`는 보관 중이다. DB URL은 Secret `haejwo-db-app`에 저장하며 API·Worker가 직접 참조한다. 비밀값 확인 위치와 값 비노출 점검법을 운영 매뉴얼에 추가했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| TLS·역할 권한 | 두 역할 `verify-full`, 앱의 public CREATE 거부 | 관리자 제공 실행 결과: TLSv1.3 `verify-full`, 앱 public CREATE 거부, migrator CREATE 허용 | 통과(관리자 보고) |
| migration·앱 권한 | Alembic head 일치, 테이블 접근 가능 | 관리자 제공 실행 결과: 테이블 73개, `0019_workflow_preference_index` = head, 앱의 73개 테이블 DML 권한 누락 없음 | 통과(관리자 보고) |
| 임시 자원 정리 | 관리자 임시 Secret·Job 제거 | 남은 Job 없음, 수동 스냅샷 1개 `available`(20GiB) | 통과(직접 확인) |

- **근거** · 배포 추적 기록 2026-12-14 17:08~17:21 DB 실행 항목, 운영 매뉴얼 11절
- **남은 작업** · API 연결 확인 뒤 migration 전 수동 스냅샷의 보존 여부 결정. 실제 백업 저장량·크레딧 차감은 미확인

## [운영] 수동 시작·종료와 미배포 Secret 상태 확인

- **변경 전후** · 첫날 종료 시 단일 노드 PDB로 drain 지연 → stop 스크립트에 drain 보완. 12/14에는 관리자 시작·종료 절차를 실행
- **구현·작업 내용** · 운영 기록상 10:48 시작, 20:38 종료로 9시간 50분 가동했다. 앱 runtime Secret은 OAuth 값이 준비되지 않아 클러스터에 저장하지 않았다. Redis·ES를 0, 노드를 0으로 내리고 RDS를 중지했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 아침 시작 | RDS available, 노드 Ready | 운영 기록상 RDS available, 노드 Ready까지 약 4분 40초 | 통과(운영 기록) |
| 저녁 종료 | 노드 0, RDS stopped, ES 볼륨 유지 | 노드 그룹 desired 0(변경 20:34:02), 인스턴스 종료 시작 20:34:42, Redis·ES 0/0, ES 볼륨 `available` 보존, NAT·EIP·ALB 0. RDS는 20:39 `stopping` → 작성 직전 `stopped` | 통과(직접 확인) |
| API·Worker 시작·종료 | 작업 drain 및 정상 재기동 | 앱 Secret과 Sync가 아직 없어 시험 불가 | 미실행 |

- **근거** · 배포 추적 기록 2026-12-14 가동·종료 항목
- **남은 작업** · OAuth 값을 확보해 `haejwo-be-runtime` 입력, API·Worker Sync 후 작업 drain과 재시작 시험. 가동 시간은 비용 작업안 "가동 기록" 표에 누적(12/14: 계획 9시간 대비 50분 초과, 가동분 추정 약 $3.41)

## [AI 서비스 검토] GPU 할당 요청과 Bedrock Workbench 시험

- **변경 전후** · GPU Spot 한도와 Bedrock 서비스 사용 여부 미확정 → 서울 리전 G·VT Spot 8 vCPU 한도 증액 승인(사용자 확인), Nova Lite·Nova 2 Lite 콘솔 시험 기록. GPU 인스턴스와 BE 연동은 없음
- **구현·작업 내용** · 두 대의 `g6.xlarge`까지 고려해 Service Quotas에 한도 증액을 요청했고, 사용자가 승인 완료를 확인했다. 사용자는 Bedrock Workbench에서 두 모델의 응답을 확인했다고 보고했다. Bedrock은 현재 서비스에 연결하지 않기로 했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| GPU Spot 한도 | 서울 리전 G·VT Spot 8 vCPU 승인 | 사용자 확인: 증액 승인 완료. 이 문서 수정 중 Service Quotas API 재조회는 네트워크 연결 실패로 수행하지 못함. GPU 인스턴스는 생성하지 않음 | 통과(사용자 확인) |
| Bedrock 콘솔 호출 | 모델 응답 | 사용자 보고: Nova Lite·Nova 2 Lite 모두 Workbench에서 응답 | 통과(사용자 보고) |
| BE 서비스 연동 | 앱에서 Bedrock 호출 | 이번 범위에서 진행하지 않음 | 미실행 |

- **근거** · 배포 추적 기록 Bedrock 시험 항목, GPU 한도 승인에 대한 사용자 확인
- **남은 작업** · GPU 사용 전 Service Quotas의 적용 한도 재조회. Bedrock 실제 호출 비용·크레딧 차감은 청구 내역에서 확인
