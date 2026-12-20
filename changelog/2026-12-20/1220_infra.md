# 2026-12-20 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 2026-12-20(일, 주말 계속 가동) 한국 시간 08:44~23:00 · AWS 누적 비용 기록, 관측 전용 노드·WAF 관측 준비(미병합), 업무 S3 연속 백업 적용(Infra PR #33), GPU Spot 비공개 서브넷 이전과 2c NAT 추가(Infra PR #35), GPU 1대 EXAONE 단독 추론 검증(Infra #34), DEV·PROD 환경 분리 검토(보류) 총 6건 |
| 기준 버전 | `haejwo-infra` `main` [`14338a4`](https://github.com/clockout-tf/haejwo-infra/commit/14338a4)(이날 PR [#33](https://github.com/clockout-tf/haejwo-infra/pull/33)·[#35](https://github.com/clockout-tf/haejwo-infra/pull/35) 병합), 관측 브랜치 `feat/observability-node-group` `30d3481`(미병합). 같은 날 BE CI가 main 이미지 참조를 5회 갱신했다(최종 `api-96163c53ea93`, 17:24). 실제 Pod 동기화·DB 마이그레이션 여부는 이 기록에서 확인하지 않았다 |
| 검증 기준 | 이날 인프라 작업은 주로 Codex와 진행했다. "통과(Codex 확인)"은 Codex가 Terraform plan·AWS 조회·Pod 실행 결과로 확인한 것이다. Terraform apply와 GPU 희망 대수 변경은 관리자가 실행했다. 비용은 서울(WAF는 버지니아 북부) AWS Price List 12/20 조회 단가 기준 세전 USD, 환율 미적용이다 |
| 관련 기록 | [전날 인프라 기록](../2026-12-19/1219_infra.md) |

## [운영] AWS 누적 비용 기록 — 12/20 아침 $54.31

- **변경 전후** · 12/19 13:55 누적 $44.09 → 12/20 08:44 누적 $54.31(+$10.22)
- **구현·작업 내용** · 콘솔 누적 비용을 매일 아침 기록한다. 12/15~12/20 하루 평균 증가는 약 $8.79다. 12/18부터 하루 증가가 $10을 넘었다. STT CPU 노드 기동, 퇴근 종료 미실행, 주말 계속 가동이 겹친 시기다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 예산 알림 기준 대비 | $400 이내 | 남은 금액 $345.69 | 통과(직접 확인) |
| Free Tier 크레딧 잔액·만료·차감 | 조회 가능 | Free Tier 조회가 Missing data 반환 | 미확인 |

- **근거** · AWS Billing 콘솔 누적 금액(청구 집계 시차 있음)
- **남은 작업** · 크레딧 잔액·만료일 확인. 확인 전까지 예산에서 크레딧을 차감하지 않는다

## [관측] 관측 전용 노드 분리와 WAF 차단·Anti-DDoS 관측 준비 (미병합)

- **변경 전후** · 업무 노드를 내리면 관측 스택도 함께 꺼짐, WAF 신호가 팀 대시보드에 없음 → 관측 전용 노드·스케줄링·종료 절차, CloudWatch 팀 수집·경보, WAF 허용·차단·Anti-DDoS event-detected 대시보드와 경보를 브랜치에 준비
- **구현·작업 내용** · 커밋 [`f683459`](https://github.com/clockout-tf/haejwo-infra/commit/f683459)(전용 노드 분리와 수집 구성 중간 저장), [`30d3481`](https://github.com/clockout-tf/haejwo-infra/commit/30d3481)(WAF 관측)을 `feat/observability-node-group`에 올렸다. 버지니아 북부 WAF 지표를 팀 대시보드에 추가하고, 허용·차단 합계가 양수인 5분 구간을 CloudWatch 경보로 표시한다. 활성화 변수는 모두 기본값(꺼짐)으로 두었다. 계획된 중단 중 API 가용성 경보를 유예하는 Prometheus 규칙 시험 파일을 함께 넣었다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 기본값 상태 | 기존 자원 변경 없음 | 브랜치 커밋만 존재, PR·병합·적용 없음 | 미실행 |
| 전용 노드 유지 중 업무 노드 종료 | 관측·경보 계속 동작 | 적용 전 | 미실행 |

- **근거** · 브랜치 [`feat/observability-node-group`](https://github.com/clockout-tf/haejwo-infra/tree/feat/observability-node-group)
- **남은 작업** · 최신 main 기준 rebase와 전체 plan, 비용 사전검토, PR·병합 후 적용. 12/19 검토의 상시 관측 포함 예상액은 12/28까지 약 $155.07이며 #35 반영 전 기준이라 다시 계산해야 한다

## [Infra PR #33] 업무 S3 연속 백업 적용 — 7일 보존, 전용 KMS 키

- **변경 전후** · 업무 파일 버킷 백업 없음 → AWS Backup 연속 백업(KST 자정 규칙, 7일 보존), 전용 Vault와 별도 대칭 키 `alias/haejwo-dev-be-s3-backup`
- **구현·작업 내용** · 12/19 준비한 브랜치에 백업 실행 역할의 `cloudwatch:GetMetricData` 읽기 권한을 추가했다([`269c44f`](https://github.com/clockout-tf/haejwo-infra/commit/269c44f)). AWS의 S3 백업 관리형 정책과 대조해 빠진 권한이다. 백업 역할에는 원본 객체 쓰기·삭제와 복원 권한을 주지 않았다. 14:40 병합 후 관리자가 적용했다. RDS·CloudFront·EKS와 회원 FE 버킷은 대상이 아니다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 업무 버킷 사전 상태 | 버전 관리 활성, 기존 알림 없음 | 버전 관리 활성, 119개·16,439,278바이트, 알림 설정 비어 있음 | 통과(Codex 확인) |
| 최신 main 전체 plan | 백업 구성만 추가, 삭제 없음 | 생성 8개, 변경·삭제 0개. 스위치를 끈 plan은 변경 없음 | 통과(Codex 확인) |
| 적용 직후(14:54) 복구 지점 | 첫 예약 전이므로 0개 | 0개 | 통과(Codex 확인) |
| 12/21 00시 첫 예약 후 최초 전체 백업 | 복구 지점 사용 가능 | 이 기록 시점 이후 | 미실행 |
| 격리 복원 | 빈 시험 버킷에 복원, 해시 일치 | 별도 승인 대기 | 미실행 |

- **비용** · 12/20 13:00~12/28 24:00 203시간 가정 약 $0.28(하루 약 $0.033). 주말·휴무에도 키와 백업은 계속 과금된다
- **근거** · PR [#33](https://github.com/clockout-tf/haejwo-infra/pull/33), [운영안](https://github.com/clockout-tf/haejwo-infra/blob/main/docs/261219_S3_%EC%97%B0%EC%86%8D_%EB%B0%B1%EC%97%85.md)
- **남은 작업** · 첫 복구 지점과 EventBridge 알림·백업 규칙 활성 확인, RDS와 공통 시점 격리 복원 검증. 백업 키 ARN을 KMS 알림(Infra #26) 감시 대상에 추가

## [Infra PR #35] GPU Spot을 비공개 서브넷으로 이전하고 2c NAT 추가

- **변경 전후** · GPU Spot 그룹이 public 서브넷 2개에 걸침(desired 0), 2c worker private 라우팅에 외부 경로 없음 → GPU 그룹을 worker private 2a·2c로 이전, AZ마다 같은 AZ의 NAT로 나가도록 2c NAT·EIP 추가, 기존 S3 Gateway Endpoint를 2c 라우팅 테이블에도 연결
- **구현·작업 내용** · 세 가지 배치를 비교했다. A는 2a private과 기존 NAT만 쓰는 안, B는 2a·2c가 2a NAT를 공유하는 안, C는 AZ별 NAT를 두는 안이다. 비용만 보면 B가 유리하다. 그러나 2c가 2a 인터넷 경로에 의존하지 않고, 이후 서비스 이중화·AZ 장애 실습의 기반이 되도록 C를 골랐다. 12/20 조회에서 2a·2c 모두 g4dn.xlarge·g4dn.2xlarge·g5.xlarge·g6.xlarge를 지원했다(실제 Spot 재고는 보장하지 않음). `haejwo-ops.sh`에 GPU 기동 전 서브넷·NAT 경로 확인과 NAT 종료 전 Spot 대기 요청·두 AZ 잔여 인스턴스 확인을 추가했다([`4d5e08f`](https://github.com/clockout-tf/haejwo-infra/commit/4d5e08f)). 15:34 병합, 관리자가 18:18에 적용했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 운영 변수 전체 plan | 2c NAT·경로 추가, GPU 그룹만 교체, 서비스 노드·RDS·S3 백업 변경 없음 | 생성 4·변경 1·삭제 1. 삭제 1·생성 1은 같은 이름의 gpu-spot 교체(전후 desired 0) | 통과(Codex 확인) |
| 적용 후 GPU 그룹 | ACTIVE, desired 0, 이상 없음 | ACTIVE, desired 0, health 이상 없음 | 통과(Codex 확인) |
| private 2a·2c 서브넷 | 자동 공인 IP 비활성 | 비활성 | 통과(Codex 확인) |
| AZ별 NAT·기본 경로 | 2a·2c NAT available, 기본 경로 active | 모두 확인 | 통과(Codex 확인) |
| S3 Gateway Endpoint | 두 라우팅 테이블에 연결 | 연결 확인 | 통과(Codex 확인) |
| 2c에서 실제 GPU 기동 | 공인 IP 없이 2c NAT로 외부 통신 | 2a에서만 기동(아래 #34) | 미실행 |

- **비용** · 2c NAT $0.059/h + EIP $0.005/h = $0.064/h(하루 $1.536). 12/20 16시~12/28 24시 200시간 가정 고정비 $12.80, 외부 처리량은 $0.059/GB 별도. S3 경로 추가는 $0. NAT만 끄면 EIP 2개 보유 비용이 남는다
- **근거** · Issue [#34](https://github.com/clockout-tf/haejwo-infra/issues/34), PR [#35](https://github.com/clockout-tf/haejwo-infra/pull/35), [AWS NAT 가용성 지침](https://docs.aws.amazon.com/vpc/latest/userguide/nat-gateway-basics.html)
- **남은 작업** · 2c 배치 GPU 기동 검증. 원복은 GPU 0대 유지와 2c 사용자 부재 확인 후 역방향 plan으로 검토한다. 공통 NAT 스위치로 2a까지 내리지 않는다. 일반 서비스 노드(`general-private`)는 여전히 2a 전용 최대 1대라 2c NAT가 있어도 서비스 이중화는 되지 않는다

## [Infra #34] GPU 1대에서 EXAONE 3.5 7.8B 단독 추론 검증

- **변경 전후** · GPU 노드 그룹만 생성, 모델 추론 미검증 → private 2a에서 GPU Spot 1대로 드라이버·장치 플러그인·Pod GPU 할당과 EXAONE 가상 입력 추론 확인 후 0대 복귀
- **구현·작업 내용** · 관리자가 GPU 희망 대수를 1로 올려 `g4dn.xlarge` Spot이 private 2a에 기동됐다. 임시 NVIDIA Device Plugin `v0.17.4`를 시험 네임스페이스에 배포했다. 이미지는 `vllm/vllm-openai:v0.10.2`(digest `sha256:607442e4…71ec2db`)를 썼다. EXAONE 3.5 7.8B Instruct AWQ 최신 리비전 `e502608`은 Transformers v5용 코드에서 `RopeParameters`를 가져오지 못했다. 그래서 공식 이전 리비전 `f2699f35d5b4ba511ab93826c22bd07370296b5c`로 고정했다. 가중치를 먼저 받은 뒤 오프라인 설정으로 Pod 안에서 실행했다. 실제 사용자 입력과 상설 서비스 주소는 쓰지 않았다. 시험 후 네임스페이스와 임시 플러그인을 삭제했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 노드 네트워크 | 공인 IPv4 없음 | EC2·ENI에 공인 IPv4 없음 | 통과(Codex 확인) |
| GPU 할당 | `nvidia.com/gpu: 1` 등록, Pod에서 GPU 확인 | Tesla T4, 드라이버 `580.196.11`, 15,360 MiB | 통과(Codex 확인) |
| 외부 이미지 다운로드 | NAT 경유 성공 | 11,465,580,467바이트, 5분 3.8초 | 통과(Codex 확인) |
| 최신 모델 리비전 | 로딩 성공 | `RopeParameters` import 오류 | 실패 → 리비전 고정 |
| 고정 리비전 추론 | 가상 입력 응답 | 로딩 50.47초, 9토큰 0.568초, 가중치 GPU 메모리 4.96 GiB, Pod `Succeeded` | 통과(Codex 확인) |
| 종료 | GPU 0대, EC2 종료 | 22:54 희망 대수 0, EC2 `terminated` | 통과(Codex 확인) |
| 내부 호출자 제한·추론 중 송신 차단·원문 로그 미기록 | 허용 호출자만 접근, 외부 통신 차단 | VPC CNI `--enable-network-policy=false`라 네임스페이스 분리만으로 송신 차단 불가 | 미실행 |

- **비용** · Spot·루트 볼륨 약 22분과 22:33~22:55 공유 NAT 유입 약 23.2GB를 단순 합산하면 약 $1.49(NAT 지표에 다른 워크로드 사용량 포함 가능, 기존 NAT 고정비 제외)
- **근거** · Issue [#34](https://github.com/clockout-tf/haejwo-infra/issues/34), [모델 리비전](https://huggingface.co/LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-AWQ/tree/f2699f35d5b4ba511ab93826c22bd07370296b5c), 보안 [#6](https://github.com/clockout-tf/haejwo-sec/issues/6)
- **남은 작업** · 내부 주소·호출 형식·시간 제한·Spot 중단 시 동작을 정리해 보안 #6에 공유. 송신 차단 인수 시험 범위 결정, 성능 반복 측정, 2c 기동. 보안팀 dev 시험은 운영 DB·Secret·IAM 역할을 연결하지 않은 당일용 네임스페이스와 관리자 포트 포워딩 경로를 우선 검토. 루트 EBS가 노드 종료 시 삭제되므로 기동할 때마다 이미지·모델 다운로드가 반복된다

## [검토] DEV·PROD 환경 분리 — 보류

- **변경 전후** · 서울 EKS `haejwo-dev` 하나에서 회원·운영자 서비스와 보안팀 측정을 함께 운영 → 인프라 담당자가 장애 대응·복구를 따로 연습할 환경 분리안을 비교(선택·구현 미승인)
- **구현·작업 내용** · 12/28까지 추가 비용 기준으로 세 안을 비교했다. A안은 EKS 1개에 Namespace를 나누는 안($23.11, EKS·VPC·NAT 공유)이다. B안은 VPC·EKS를 각각 둘씩 두는 안($65.09)이다. B안에 새 환경 서비스 노드를 2a·2c 2대로 두면 $75.88이다. 관측성 구축과 부하 시험이 남아 있어 분리를 먼저 할지 정하지 않았다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 분리안 결정 | 팀 합의 | 검토 보류 | 미실행 |

- **근거** · 비용 비교는 12/20 AWS Price List 단가 기준
- **남은 작업** · 관측성·부하 시험 일정과 함께 다시 검토

## 12/28까지 예상 비용 (12/20 main 기준)

12/20 아침 누적 $54.31에서 출발한다. 12/20 남은 시간은 계속 가동, 21~24일·28일은 09~18시, 25일·주말은 휴무, 야근은 없다고 가정한다. 2a NAT는 상시 유지하고 GPU는 0대로 둔다.

| 항목 | 금액 |
|---|---:|
| 누적 사용액(12/20 08:44) | $54.31 |
| 12/20 남은 시간 + 12/21~28 기본 구성 | $62.56 |
| 2a NAT 연장, WAF 고정비·요청, 업무 S3 백업, KMS 알림 | $17.11 |
| **#35 적용 전 소계** | **$133.98** |
| **#35 적용 후(2c NAT·EIP 200시간 추가)** | **$146.78** |

GPU·추가 NAT 처리량·관측성·서비스 이중화·복원 시험·외부 AI와 로그 수집·CloudFront 등 변동분은 포함하지 않았다. 크레딧은 차감하지 않았다.
