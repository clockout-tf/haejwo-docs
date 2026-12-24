# 해줘 인프라 산출물

2026-12-24 기준
[코드 저장소](#1-인프라-구성-코드-저장소)
[통합 관측 대시보드](#2-ai-서비스-통합-관측-대시보드)
[운영 및 장애 대응 보고서](#3-운영-및-장애-대응-보고서)

> 측정 환경은 따로 적지 않으면 DEV(`haejwo-dev`)다. 현재 공식 회원 서비스가 DEV에서 운영된다. **[시험 후 기록]** 표시는 아직 측정하지 않은 항목이다.

# 1. 인프라 구성 코드 저장소

| 저장소 | 담는 내용 |
| --- | --- |
| [haejwo-infra](https://github.com/clockout-tf/haejwo-infra) | Terraform(네트워크·EKS·RDS·S3·CloudFront·WAF·KMS), Kubernetes 매니페스트, Argo CD, Prometheus·Grafana·Alertmanager 설정과 README |
| [haejwo-be](https://github.com/clockout-tf/haejwo-be) | API·Worker Dockerfile, 이미지 검사·빌드·발행 GitHub Actions |
| [haejwo-fe](https://github.com/clockout-tf/haejwo-fe) | 회원 화면 정적 빌드와 S3·CloudFront 배포 GitHub Actions |

`haejwo-infra` 안의 주요 위치는 다음과 같다.

| 위치 | 내용 |
| --- | --- |
| `terraform/`, `terraform/prod/` | DEV와 PROD의 AWS 자원. 상태 파일을 따로 둔다. |
| `apps/` | API·Worker·운영자·Redis·Elasticsearch 매니페스트 |
| `platform/argocd/` | 배포 설정, 배포 전 검사, 배포 실패 알림 |
| `platform/kube-prometheus-stack/` | 지표 수집, 경보 규칙, Discord 전달 설정 |
| `platform/infra-dashboard/`, `platform/security-dashboard/`, `platform/gpu-observability/` | Grafana 화면과 GPU 지표·로그·트레이스 수집 |

---

# 2. AI 서비스 통합 관측 대시보드

## 1. 대시보드 개요

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| 관측 대상 | 회원 API, 비동기 Worker 4종(일반·제어·장시간·음성 전사), EKS 노드와 Pod, RDS, CloudFront·WAF, GPU와 EXAONE 모델 서버 |
| 활용 도구 | Prometheus, Grafana, Alertmanager, OpenTelemetry(OTLP), CloudWatch, X-Ray, NVIDIA DCGM |
| 대시보드 링크 | 화면 캡처로 제출한다(3절). Grafana는 보안을 위해 공개 주소를 두지 않고 관리자 PC에서만 접속한다. |

## 2. 주요 관측 지표

| 관측 영역 | 주요 지표 | 확인 목적 |
| --- | --- | --- |
| 서비스 상태 | API 요청 수, 응답 시간 P50·P95, 5xx 비율, 4xx 건수 | 처리량, 지연, 서버 오류 확인 |
| 자원 사용량 | 노드·Pod CPU와 메모리, 자원 예약률, 재시작 횟수, 볼륨 사용률 | 자원 부족과 비정상 재시작 확인 |
| AI 서비스 | 보고서 생성·검수 작업의 처리 시간, 전사 처리량, EXAONE 응답 시간·토큰 수·대기 요청, GPU 사용률·VRAM | 생성·전사 지연과 모델 서버 상태 확인 |
| 비동기 작업 | 대기 작업 수, 가장 오래 기다린 시간, 실패·보류 건수 | API는 정상인데 보고서가 늦어지는 상황 구분 |
| 데이터·입구 | RDS CPU·연결 수·남은 공간, CloudFront 요청·5xx, 내부 ALB 5xx | DB와 외부 진입 경로의 문제 구분 |
| 장애·알림 | API 중단, 상태 지표 누락, 예정된 중지 시간 초과, GPU·EXAONE 지표 누락, GPU 오류 | 이상 발생과 복구를 Discord로 전달 |

회원 API와 Worker는 OpenTelemetry로 지표를 보낸다. 문서 원문, 파일명, 이메일, 토큰은 지표와 알림에 넣지 않는다.

## 3. 대시보드 화면

**전체 현황** (2026-12-23 16:00~20:00 KST, 내부 주소는 가림)

![DEV 전체 현황 대시보드](assets/infrastructure/grafana-1223-overview.jpg)

**서비스**

![DEV 서비스 대시보드](assets/infrastructure/grafana-1223-service.jpg)

**노드와 CPU**

![DEV 노드 대시보드](assets/infrastructure/grafana-1223-nodes.jpg)

### 주요 패널 설명

| 패널명 | 관측 내용 |
| --- | --- |
| API 요청 수 | 2xx·3xx·4xx·5xx 응답 건수. 요청이 몰린 시각과 오류가 늘어난 시각을 비교한다. |
| API 응답 시간 | P50과 P95. 평소 속도와 느린 요청의 속도를 구분한다. |
| API별 요청과 속도 | API마다 요청 수, 오류 수, 평균, P95. 느린 API를 바로 찾는다. |
| 클러스터 CPU·메모리 | 사용량, 예약, 한도의 비율. 실제 사용량이 낮아도 예약이 차면 새 Pod를 배치할 수 없으므로 함께 본다. |
| 작업 대기열 | 대기 작업 수와 가장 오래 기다린 시간. Worker가 멈추거나 밀린 상황을 찾는다. |
| 노드 CPU·메모리 사용률 | 서비스·전사·GPU·관측 노드를 나눠 어느 노드에 부하가 있는지 본다. |

## 4. 관측 및 알림 검증 결과

**① 성능·자원 관측**

- **서비스 평상시** (12/23 16:00~20:00, DEV)

  | 지표 | 결과 |
  | --- | --- |
  | API 요청 | 약 2,000건 |
  | 5xx 비율 | 0.00% |
  | 응답 시간 | P50 106.5ms, **P95 4.4초** |
  | 느린 API(P95) | `getReport` 10.0초, `listWorkflows` 9.0초, `getDashboard` 7.1초 |
  | 노드 CPU 사용률 | 구간 끝 기준 2~7% |
  | 클러스터 CPU 예약률 | 74% |

- **동시 요청 변화** (12/24, 10분 22초 가상 회의 음성 1개를 전사)

  | 조건 | 전사 시간 |
  | --- | --- |
  | CPU 전용 | 416초 |
  | GPU(T4) 단독 | 18초 |
  | 같은 GPU에서 EXAONE이 동시에 응답 | 74초 |

- **해석:** 서비스 지연은 노드 CPU가 부족해서 생긴 것이 아니다. 특정 조회 API가 느린 것으로 좁혀졌다. GPU는 CPU보다 훨씬 빠르지만, 두 모델이 함께 쓰면 전사 시간이 약 4배로 늘어난다.
- **근거:** 3절 화면, [12/24 인프라 변경 기록](../changelog/2026-12-24/1224_infra.md)

**② 장애 알림 확인**

- **알림 대상:** 회원 API 중단(`HaejwoApiUnavailable`)
- **발생 조건:** 사용할 수 있는 API Pod가 0개인 상태가 2분 이상 이어질 때. 미리 표시한 예정된 중지는 제외한다.
- **전달 경로 검증** (12/23 18:52): 시험용 경보의 발생과 복구가 Discord에 각각 1건 도착했고 전송 실패는 0건이었다. ([infra #69](https://github.com/clockout-tf/haejwo-infra/pull/69))
- **실제 장애 검증** (12/24, 3부 3절): 경보 조건이 처음 관측된 13:40:15부터 2분 뒤인 13:42:15에 경보가 발생했고, 13:42:36에 만들어진 알림이 Discord에 도착했다. API가 복구된 뒤 경보가 해제됐고, 13:47:36에 만들어진 복구 알림도 Discord에 도착했다. 전송 실패는 0건이다.

![Discord에 도착한 API 중단 경보](assets/infrastructure/outage-1224-discord-firing.jpg)

![Discord에 도착한 API 복구 알림](assets/infrastructure/outage-1224-discord-resolved.jpg)

## 5. 주요 확인 사항

12/23 관측 구간에서 5xx 오류는 없었지만 P95 응답 시간이 4.4초로 길었다. 대시보드의 API별 표에서 `getReport`와 `listWorkflows`가 원인 후보로 드러나 백엔드 이슈([be #417](https://github.com/clockout-tf/haejwo-be/issues/417))로 넘겼고, 백엔드에서 조회 성능을 고쳤다. 개선 배포 후 같은 지표: **[시험 후 기록]**

---

# 3. 운영 및 장애 대응 보고서

## 1. 운영 환경 개요

| 항목 | 내용 |
| --- | --- |
| 프로젝트명 | 해줘 — 지능형 문서 요약 및 딜리버리 앱 |
| 팀명 | 칼퇴추진위원회 |
| 운영 환경 | AWS 서울 리전 EKS. 비공개 서브넷에 서비스·음성 전사(CPU)·관측·GPU 시험 노드를 나눠 둔다. DB는 RDS PostgreSQL Multi-AZ, 파일은 S3를 쓴다. |
| 환경 분리 | DEV는 현재 공식 서비스, PROD는 분리해 구축한 전환 전 환경이다. VPC·EKS·DB·파일·암호화 키를 공유하지 않는다. |
| 배포 방식 | GitHub Actions(검사·이미지 빌드) → GHCR → Argo CD(EKS 반영). 회원 화면은 GitHub Actions → S3·CloudFront |
| 주요 관측 도구 | Prometheus, Grafana, CloudWatch, X-Ray |
| 장애 알림 방식 | Alertmanager → Discord, Argo CD 배포 실패 → Discord, KMS 키 위험 조작 → 이메일·Discord |

```mermaid
flowchart TB
    U[회원] --> CF[CloudFront · WAF]
    CF -->|화면| S3[(S3)]
    CF -->|API| ALB[내부 ALB]
    ALB --> API[회원 API]
    API --> DB[(RDS)]
    API --> R[(Redis)]
    R --> W[Worker 4종]
    W --> DB
    W --> AI[OpenAI]
    API -->|지표| P[Prometheus]
    W -->|지표| P
    P --> G[Grafana]
    P --> A[Alertmanager]
    A --> D[Discord]
```

상세 구성은 [시스템 구조도 5절](../system-architecture.md#5-인프라-배포-구조-arch-04)에 있다.

### 주요 운영 기준

- **서비스 정상 동작 기준:** `/api/v1/health`가 HTTP 200을 반환하고, 모든 Deployment가 목표한 수만큼 준비되어 있으며, 보고서 생성이 끝까지 성공한다. health만으로는 외부 AI 연결을 확인할 수 없어 보고서 생성까지 본다.
- **모니터링 기준:** 요청량·P95·5xx를 먼저 보고, 작업 대기열과 노드·Pod 자원으로 원인을 좁힌다.
- **장애 대응 기준:** 알림을 받으면 Pod 상태와 이전 컨테이너 로그, 최근 배포를 확인한다. 컨테이너 문제는 Kubernetes 자동 재시작을 확인하고, 배포 문제는 직전 정상 이미지로 되돌린다.

회원 API의 자원과 상태 확인 설정은 다음과 같다.

| 항목 | 설정 |
| --- | --- |
| CPU / 메모리 | 요청 250m / 512Mi, 한도 1 vCPU / 2Gi |
| 기동 확인 | 8000 포트 연결을 5초마다 최대 12회 확인 |
| 트래픽 수신 준비 | `/api/v1/health`를 10초마다 확인, 3회 실패하면 트래픽 제외 |
| 생존 확인 | 8000 포트 연결을 10초마다 확인, 3회 실패하면 재시작 |

## 2. 배포 및 운영 절차

| 구분 | 주요 절차 |
| --- | --- |
| 서비스 배포(API·Worker) | ① `main` 병합 → 이미지 검사와 전체 회귀 시험 ② GHCR에 이미지 발행, 매니페스트의 태그·digest 갱신 ③ Argo CD가 의존성·DB 버전·API 계약을 검사 ④ API 교체 후 진행 중인 작업이 끝나면 Worker 교체 ⑤ health와 보고서 생성 확인 |
| DB 변경 | 자동으로 실행하지 않는다. 스냅샷 → 마이그레이션 → 버전 확인 → 배포 순서로 관리자가 진행한다. |
| 회원 화면 배포 | 필수 검사 4개 통과 → S3 업로드 → CloudFront 캐시 무효화 → 화면과 보안 정책(CSP) 일치 확인 |
| PROD 배포 | 관리자가 변경 내용을 확인하고 수동으로 승인한다. |
| 모니터링 | Grafana 전체 현황 → 서비스 → 노드 순서로 확인한다. |
| 장애 알림 | Discord의 `[DEV] 발생`·`복구` 메시지에서 경보 이름과 시각을 확인하고 Grafana에서 같은 시간대를 연다. |
| 장애 복구 | 컨테이너 중단: 자동 재시작을 확인한다. 배포 오류: 매니페스트를 직전 정상 이미지로 되돌린다. DB 버전이 맞지 않으면 배포 전 검사가 막으므로 DB 상태를 먼저 맞춘다. |

**배포 자동화 실행 예:** [BE CI 12/24 실행](https://github.com/clockout-tf/haejwo-be/actions/runs/51466934851) — `main` 병합부터 이미지 발행과 매니페스트 갱신까지 24분 20초, 성공. 이 이미지는 12/24 09:56에 Argo CD 자동 동기화로 DEV에 반영됐고 상태는 Synced / Healthy였다.

**롤백 검증 (12/17 실제 장애)**

| 단계 | 내용 |
| --- | --- |
| 현상 | 새 이미지 배포 후 문서 추출 작업이 처리되지 않았고, 새 API Pod가 기동하지 못했다. |
| 원인 | DB 마이그레이션 24단계가 적용되지 않아 필요한 테이블이 없었고, 새 이미지에는 `pypdf` 패키지가 빠져 있었다. |
| 조치 | Argo CD에서 직전 이미지로 롤백했다. |
| 확인 | 롤백 후 health 200, 10:38에 작업 분배와 복구 작업 성공을 확인했다. |
| 재발 방지 | 12/23부터 배포 전 검사가 DB 버전과 의존성을 확인하고, 맞지 않으면 배포를 멈춘 뒤 기존 Pod를 유지한다. |

이 롤백은 수동 배포를 쓰던 때의 기록이다. 자동 배포로 바꾼 뒤의 롤백은 아직 시험하지 않았다. 근거: [infra #11](https://github.com/clockout-tf/haejwo-infra/issues/11), [12/17 변경 기록](../changelog/2026-12-17/1217_infra.md), [infra #68](https://github.com/clockout-tf/haejwo-infra/pull/68)

## 3. 장애 재현 및 원인 분석

### 3-1. 장애 시나리오

| 항목 | 내용 |
| --- | --- |
| 장애 유형 | 회원 API 서버 반복 중단 |
| 재현 목적 | 장애 탐지, Discord 알림, Kubernetes 자동 복구가 한 사건에서 이어지는지 검증 |
| 재현 방법 | DEV API 컨테이너의 주 프로세스를 종료한다. 재시작될 때마다 다시 종료해 Kubernetes의 재시작 대기 시간을 늘리고, API가 2분 넘게 중단된 상태를 만든다. 이후 더 개입하지 않고 스스로 복구되는지 본다. |
| 예상 영향 | 시험하는 동안 로그인과 모든 API 요청 실패. Worker와 DB는 건드리지 않는다. |

### 3-2. 장애 분석 결과

2026-12-24 13:39~13:47 KST에 DEV에서 1회 실행했다. 대상 이미지는 `api-c47e8e242726`이고, 외부 상태는 인터넷에서 `/api/v1/health`를 5초마다 호출해 확인했다.

**① 장애 발생 현상**

API 프로세스를 7번 종료했다. 외부 요청은 502와 503으로 실패했고, 중단 시간은 **약 7분 30초**였다.

| 시각(KST) | 사건 |
| --- | --- |
| 13:39:24 | API 프로세스 첫 종료 |
| 13:39:29 | 외부 health 첫 실패(502) |
| 13:40:22~13:43:23 | 재시작된 프로세스를 6번 더 종료. 재시작 대기 시간이 10 → 20 → 40 → 80 → 160초로 증가 |
| 13:42:15 | 경보 `HaejwoApiUnavailable` 발생 |
| 13:42:36 | Discord 발생 알림 생성 |
| 13:43:28 | 종료를 멈춤. **이후 사람의 개입 없음** |
| 13:46:25 | Kubernetes가 컨테이너를 자동으로 다시 시작 |
| 13:46:57 | API 준비 완료 |
| 13:46:59 | 외부 health 200 |
| 13:47:15 이전 | 경보 해제 |
| 13:47:36 | Discord 복구 알림 생성 |

**② 로그·메트릭 분석**

- **사용 가능한 API 수:** 13:40:00에 1에서 0으로 떨어졌고 13:47:00에 1로 돌아왔다(15초 간격 조회).
- **외부 요청:** 내부 ALB가 직접 보낸 5xx가 13:45까지 74건이고, API가 보낸 5xx는 0건이었다. 요청이 API에 도달하지 못했다는 뜻이다.
- **Kubernetes 이벤트:** `Liveness probe failed: connection refused`, `Back-off restarting failed container`가 기록됐다. 종료 코드는 1이었다.
- **자원:** 같은 시간 클러스터 사용량은 CPU 7%, 메모리 30%였다. 자원 부족이 아니라 프로세스 종료가 원인이다.
- **첫 종료가 오래 걸린 이유:** 첫 종료 신호 뒤 새 요청은 바로 거절됐지만 컨테이너가 교체되기까지 약 1분이 걸렸다. 생존 확인이 실패한 뒤 Kubernetes가 강제로 재시작했다. 열려 있던 연결이 끝나기를 기다린 것으로 추정하며, 확정하지는 않았다.
- **API 5xx 패널의 한계:** API가 죽으면 스스로 지표를 보낼 수 없어 이 패널은 0%로 남는다. 완전 중단은 ALB·CloudFront 5xx와 사용 가능한 API 수로 판단해야 한다.

**③ 장애 대응 및 복구**

마지막 종료 뒤에는 아무 조치도 하지 않았다. Kubernetes가 약 3분을 기다린 뒤 같은 Pod 안에서 컨테이너를 다시 시작했고, 마지막 종료부터 준비 완료까지 **3분 32초**가 걸렸다. 이 시간의 대부분은 반복 종료로 늘어난 재시작 대기 시간이다. 한 번만 중단됐을 때의 복구 시간은 따로 재지 않았다.

시험 중 Worker의 자동 배포가 시작됐지만, 배포 전 검사가 API가 정상으로 돌아올 때까지 기다렸다가 진행했다. API 이미지와 Pod는 바뀌지 않아 복구 결과에 영향을 주지 않았다.

**④ 검증 결과**

- 장애 탐지 여부: **성공** — 경보 조건 관측 2분 뒤 발생
- 알림 동작 여부: **성공** — 발생·복구 알림의 Discord 도착 확인
- 복구 동작 여부: **성공** — 사람의 개입 없이 컨테이너 자동 재시작
- 서비스 정상화 여부: **성공** — 외부 health 200, 로그인과 보고서 조회 정상 확인

**주요 로그 또는 대시보드 화면**

장애 중 전체 현황 (13:30~13:45). 준비되지 않은 Pod 1개, 재시작 7회, CloudFront 5xx 비율 100%

![장애 중 전체 현황 대시보드](assets/infrastructure/outage-1224-overview.jpg)

장애 중 내부 ALB 5xx (13:45 기준)

![장애 중 내부 ALB 5xx 건수](assets/infrastructure/outage-1224-alb-5xx.jpg)

복구 후 전체 현황 (13:30~13:50). 준비되지 않은 Pod 0개. 실제 재시작은 7회이며, 대시보드는 구간 증가량을 추정해 올림하므로 8로 표시됐다.

![복구 후 전체 현황 대시보드](assets/infrastructure/outage-1224-overview-recovered.jpg)

## 4. 운영 환경 개선 결과

| 구분 | 발견한 문제 또는 개선 사항 | 개선 내용 | 검증 결과 |
| --- | --- | --- | --- |
| 장애 대응 | 12/22 GPU Spot 서버가 하루에 9번 회수됐다. 모델 서버는 사람이 다시 만들어야 했고, 복구를 확인한 3건에서만 합계 약 59분 동안 쓸 수 없었다. | 온디맨드 GPU로 바꾸고, Pod가 사라지면 Kubernetes가 다시 만드는 StatefulSet으로 전환했다. ([infra #58](https://github.com/clockout-tf/haejwo-infra/pull/58)) | 12/23 온디맨드 노드와 모델 서버 기동 확인. 자동 재생성 시간: [시험 후 기록] |
| 장애 대응 | DB 마이그레이션이 빠진 이미지가 배포되어 작업 처리가 멈췄다(12/17). | 배포 전 검사와 배포 실패 Discord 알림 추가 ([infra #68](https://github.com/clockout-tf/haejwo-infra/pull/68), [#70](https://github.com/clockout-tf/haejwo-infra/pull/70)) | 12/23 배포 실패 알림의 Discord 수신 확인([infra #71](https://github.com/clockout-tf/haejwo-infra/pull/71)). 12/24 09:56 새 이미지의 첫 자동 배포 성공. 실제로 버전이 다른 이미지를 막는 상황은 아직 시험하지 않았다. |
| 성능·자원 관리 | 관측 도구가 서비스 노드의 자원을 나눠 쓰고, 서비스 노드를 끄면 관측도 멈추는 구조였다. | Prometheus·Grafana·Alertmanager를 전용 노드로 분리했다. | 12/22 Grafana 수집 대상 25개 정상 |
| 성능·자원 관리 | 보고서·업무 목록 조회가 느렸다(P95 9~10초). | 대시보드에서 느린 API를 찾아 백엔드에서 조회 방식을 개선했다. ([be #417](https://github.com/clockout-tf/haejwo-be/issues/417)) | 개선 배포 후 P95: [시험 후 기록] |
| 인프라 보안 | 일반 API에 요청 횟수 제한이 없었다(VUL-02, 레드팀 N-7·N-8). | CloudFront WAF에 IP별 제한 적용: 실시간 알림 연결 150회/5분, API 3,000회/5분. 넘으면 429로 차단한다. ([infra #4](https://github.com/clockout-tf/haejwo-infra/issues/4)) | 보안팀이 실시간 알림 연결 규칙을 재현: 200건 전송 후 약 55초 만에 429 전환, 요청을 멈춘 뒤 약 6분 후 확인했을 때 해제됨. 사용자별 제한은 남은 과제다. |
| 인프라 보안 | 보안 응답 헤더가 빠지고 서버 종류가 노출됐다(VUL-04·VUL-11). | CloudFront 응답 헤더 정책 적용, API의 `Server` 헤더 제거 ([infra #19](https://github.com/clockout-tf/haejwo-infra/pull/19)) | 12/18 보안팀 재검증에서 `uvicorn` 미노출을 확인해 VUL-11 종결. CSP는 12/23 시험 쿠키 조건에서 8개 경로 적용, 위반 0건 |

※ 보안 항목의 상세 판정은 [보안 산출물](haejwo-security.md)의 취약점 목록을 따른다.

## 5. 최종 결과 및 회고

**① 주요 구현 성과**

- AI 문서 서비스를 EKS에 배포하고, 코드 병합부터 DEV 반영까지 자동화했다. PROD는 별도 환경으로 나누고 승인 배포를 유지했다.
- 서비스·자원·작업 대기열·GPU 지표를 Grafana에서 함께 보고, 운영 경보 6종의 발생과 복구를 Discord로 받도록 연결했다. API 중단 경보는 실제 장애 시험에서 도착을 확인했다.
- 보안팀이 찾은 요청 제한과 응답 헤더 문제를 인프라에서 고치고 재검증을 받았다.

**② 문제 해결 및 개선 효과**

- 사람이 배포 순서를 기억해야 했던 문제를 배포 전 자동 검사로 바꿨다. DB 버전이 맞지 않는 이미지는 서비스에 반영하기 전에 멈추도록 했다.
- 대시보드로 "서버 자원 부족"이 아니라 "특정 API의 지연"임을 구분해, 서버를 늘리지 않고 원인 코드를 고치는 쪽으로 대응했다.
- API 중단 시험에서 첫 종료 3분 12초 뒤 Discord 알림이 만들어졌고, 사람의 개입 없이 서비스가 돌아왔다.

**③ 한계 및 향후 개선 사항**

- API와 Worker가 각각 1개이고 DEV 서비스 노드도 1대다. 재시작이나 노드 장애 중에는 서비스가 중단된다. 복제본을 늘리고 자동 확장(HPA)을 적용해야 하며, 이번에는 구현하지 않았다.
- API 중단 경보는 2분 이상 이어진 장애만 알린다. 그보다 짧은 재시작은 Discord로 오지 않는다.
- GPU 노드를 끄면 노드 정보가 잠시 남아 `HaejwoGpuTelemetryMissing` 오경보가 울릴 수 있다. 12/24에 1건 발생했다.
- 작업 대기열이 쌓이는 상황은 화면으로만 확인하고 경보는 없다.
