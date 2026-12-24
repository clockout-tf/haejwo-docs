# 2026-12-23 인프라 변경 기록

| 항목 | 내용 |
|---|---|
| 기록 범위 | 12/23 KST · 접속 권한, GPU, 관측성, 배포 자동화, 보안 확인 8건 |
| 기준 버전 | 인프라 main `f08f29b` · DEV BE `2d73b34` · DEV 회원 FE `ca552eb` (당일 마지막 배포 기준) |
| 검증 기준 | Terraform plan, AWS·Argo CD·Prometheus 조회, 가상 입력 추론, 시험 알림의 Discord 수신 |
| 관련 기록 | [12/22 인프라 변경 기록](../2026-12-22/1222_infra.md) · 이날 시작한 STT CPU·GPU 비교는 [12/24 인프라 변경 기록](../2026-12-24/1224_infra.md)에 함께 정리 |

## [#46] PROD 노드에 Session Manager 접속 권한 추가

- **변경 전후** · PROD 노드에 SSH 포트를 열지 않고 Session Manager로 접속할 수 있게 했다.
- **구현·작업 내용** · PROD 노드 역할에 `AmazonSSMManagedInstanceCore` 정책을 추가했다. DEV는 바꾸지 않았다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Terraform plan | 정책 연결 1개만 추가 | 1 add, 0 change, 0 destroy | 통과 |
| PROD 노드 2대 | SSM 등록과 접속 | 2대 모두 Online, Session Manager 접속 확인 | 통과 |

- **근거** · [PR #56](https://github.com/clockout-tf/haejwo-infra/pull/56) · [plan 결과](https://github.com/clockout-tf/haejwo-infra/pull/56#issuecomment-7973215156)

## [#34] EXAONE을 온디맨드 GPU와 StatefulSet으로 전환

- **변경 전후** · 12/22에 9번 회수된 Spot GPU 대신 온디맨드 `g4dn.xlarge`(T4)에서 EXAONE을 실행한다. 사람이 다시 만들던 단독 Pod는 자동으로 다시 만들어지는 StatefulSet으로 바꿨다.
- **구현·작업 내용** · 0~1대로 조절하는 온디맨드 노드 그룹을 추가했다. 응답이 멈추면 다시 시작하도록 상태 검사도 넣었다. Spot 노드 그룹은 남겨 두었다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| Terraform plan | 노드 그룹과 시작 템플릿만 추가 | 2 add, 0 change, 0 destroy | 통과 |
| DEV 기동 | GPU 인식, 모델 서버 준비 | 노드 1대 Ready, T4 인식, 모델 서버 Ready | 통과 |
| Pod 삭제 후 자동 복구 시간 | 자동 재생성 | 복구는 확인했으나 원자료를 남기지 못해 다시 측정. [12/24 시험](../2026-12-24/1224_infra.md)에서 153초 확인 | 후속 확인 |

- **근거** · [EXAONE #34](https://github.com/clockout-tf/haejwo-infra/issues/34) · [PR #58](https://github.com/clockout-tf/haejwo-infra/pull/58)
- **남은 작업** · 노드 장애 때의 복구는 시험하지 않았다.

## [GPU 관측] GPU·EXAONE 지표, 로그, 추론 트레이스 연결

- **변경 전후** · DEV Grafana에서 GPU 상태와 EXAONE 추론 지표를 보고, X-Ray에서 요청별 지연을 확인할 수 있게 했다.
- **구현·작업 내용** · GPU 지표 수집기, 모델 지표, 기동 이벤트 로그, 트레이스 수신기를 설치했다. 처음 설치한 GPU 수집기는 기본 수집 항목 때문에 종료돼, 권한을 늘리지 않고 필요한 항목 6개만 읽게 고쳤다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 가상 추론 중 GPU 지표 | 사용률 변화 표시 | 0% → 96%. 온도·전력·메모리 정상 수집 | 통과 |
| GPU 오류(XID) 지표 | 값 수집 | 오류가 없던 상태에서 값이 나타나지 않음. 0으로 채우지 않음 | 미확인 |
| 추론 트레이스 17건 | 모두 도착, 원문 없음 | 17건 도착. 프롬프트와 요청 ID 미기록 | 통과 |
| 기동 이벤트 로그 시각 | 발생 시각 유지 | 컨테이너 로그와 CloudWatch 시각이 밀리초 단위로 일치 | 통과 |

- **근거** · [모델 지표 #59](https://github.com/clockout-tf/haejwo-infra/pull/59) · [수집 구성 #60](https://github.com/clockout-tf/haejwo-infra/pull/60) · [수집기 수정 #61](https://github.com/clockout-tf/haejwo-infra/pull/61) · [트레이스 #62](https://github.com/clockout-tf/haejwo-infra/pull/62) · [Grafana 조회 #63](https://github.com/clockout-tf/haejwo-infra/pull/63)

## [#57·#7] API·워커 지표 수집과 DEV Grafana 화면 추가

- **변경 전후** · API와 워커의 운영 지표가 Prometheus에 들어온다. Grafana에 전체 현황, 서비스, 노드, 보안 화면 4개를 추가했다.
- **구현·작업 내용** · Prometheus의 OTLP 수신을 켜고 API와 워커의 전송 주소를 연결했다. 보안 화면은 보안팀의 오류 코드 매핑표로 만들었다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 통제된 거절 요청 10건 | 오류 코드별 건수 일치 | `AUTH_REQUIRED` 9건, `RESOURCE_NOT_FOUND` 1건으로 일치 | 통과 |
| API·워커 지표 구분 | 프로세스별 수집 | API, 일반 워커, 제어 워커가 구분돼 수신 | 통과 |
| 실제 작업 지표, 워커 중지, 수신기 장애 | 정상 집계와 복귀 | 이날은 시험하지 않음. [12/24](../2026-12-24/1224_infra.md)에 확인 | 후속 확인 |

- **근거** · [지표 #57](https://github.com/clockout-tf/haejwo-infra/issues/57#issuecomment-7983250304) · [수집 #64](https://github.com/clockout-tf/haejwo-infra/pull/64) · [보안 화면 #65](https://github.com/clockout-tf/haejwo-infra/pull/65) · [인프라 화면 #66](https://github.com/clockout-tf/haejwo-infra/pull/66) · [배치 개선 #67](https://github.com/clockout-tf/haejwo-infra/pull/67)
- **남은 작업** · 보고서 생성 중 차단은 작업 지표에 오류 코드가 없어 원인별로 구분되지 않는다. 화면에서 드러난 느린 조회 API는 [BE #417](https://github.com/clockout-tf/haejwo-be/issues/417)로 넘겼다.

## [DEV BE 배포] 배포 전 검사와 자동 Sync 적용

- **변경 전후** · 사람이 누르던 DEV BE 배포를 검사 통과 후 자동으로 진행하게 했다. PROD는 사람의 승인을 유지한다.
- **구현·작업 내용** · 교체 전에 이미지 의존성, DB 버전, API 계약을 확인한다. 워커는 새 API가 준비되고 진행 중인 작업이 끝날 때까지 기다린다. 검사에 실패하면 기존 Pod를 유지한다. DB migration은 사람이 실행한다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| BE `2d73b34` 수동 Sync | 검사 통과 후 교체 | API와 워커 교체 성공, STT 1대 유지 | 통과 |
| 자동 Sync 켜기(19:12) | 불필요한 재배포 없음 | 두 앱 Synced·Healthy, Pod 재시작 없음 | 통과 |
| 배포 실패 알림 3종 | Discord 도착 | 첫 실패, 같은 커밋 재실패, 비교 오류 알림 수신 | 통과 |
| 새 커밋의 자동 배포 | 검사 후 자동 교체 | 이날은 새 커밋이 없어 미확인. 12/24 09:56 첫 자동 배포 성공 | 후속 확인 |
| 버전이 다른 이미지 차단 | Sync 중단 | 검사 로직만 시험. 실제 배포에서는 시험하지 않음 | 미실행 |

- **근거** · [배포 전 검사 #68](https://github.com/clockout-tf/haejwo-infra/pull/68) · [실패 알림 #70](https://github.com/clockout-tf/haejwo-infra/pull/70) · [자동 Sync #71](https://github.com/clockout-tf/haejwo-infra/pull/71)

## [DEV FE 배포] 회원 화면 자동 배포 추가

- **변경 전후** · `main`에 병합한 뒤 수동으로 배포하던 DEV 회원 화면을 필수 검사 후 자동으로 배포하게 했다.
- **구현·작업 내용** · 회원 화면이 바뀌고 API 계약이 같을 때만 배포한다. 계약이 바뀌었거나 직전 배포가 실패했으면 멈춘다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 과거 배포로 판정 재현 | 계약이 같으면 배포, 다르면 중단 | 두 경우 모두 기대대로 판정 | 통과 |
| `main` 병합 후 워크플로 | 자동 실행, 화면 변경이 없으면 생략 | 자동 실행. 회원 화면 변경이 없어 빌드와 배포는 건너뜀 | 통과 |
| 화면 변경의 첫 자동 배포 | 자동 업로드 | 해당 변경이 없어 확인하지 못함 | 미실행 |

- **근거** · [FE #262](https://github.com/clockout-tf/haejwo-fe/pull/262) · [FE #267](https://github.com/clockout-tf/haejwo-fe/pull/267) · [실행 기록](https://github.com/clockout-tf/haejwo-fe/actions/runs/51312047578)
- **남은 작업** · 실행 중인 BE의 계약은 직접 확인하지 않는다. BE를 이전 버전으로 되돌릴 때는 자동 배포를 꺼야 한다.

## [운영 경보] 서비스·GPU 경보 6종을 Discord로 전달

- **변경 전후** · 화면에서만 보이던 DEV 경보 가운데 6종의 발생과 복구를 Discord로 보낸다.
- **구현·작업 내용** · API 중단, 상태 지표 누락, 예정된 중지 시간 초과, GPU 지표 누락, EXAONE 지표 누락, GPU 오류를 연결했다. 메시지에는 원문과 내부 링크를 넣지 않는다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 시험 경보 발생·복구 | Discord에 각각 도착 | 각 1건 도착, 전송 실패 0건 | 통과 |
| 경보별 전달 경로 | 6종만 전달 | 로컬 시험에서 전달 6건, 제외 6건 일치 | 통과 |
| 실제 장애로 발생한 경보 | Discord 도착 | 이날은 시험하지 않음. [12/24 API 장애 시험](../2026-12-24/1224_infra.md)에서 확인 | 후속 확인 |

- **근거** · [PR #69](https://github.com/clockout-tf/haejwo-infra/pull/69)
- **남은 작업** · 클러스터나 외부 통신이 멈추면 이 경로로 알릴 수 없다.

## [#5] CSP 위반 수정본 배포와 강제 전환 전 확인

- **변경 전후** · `/mypage`에서 CSP 위반을 일으키던 폼 검증 코드를 고친 화면을 DEV에 배포했다. CSP는 이날 Report-Only를 유지했다.
- **구현·작업 내용** · 회원 FE `65b678c`를 배포하고, 시험 쿠키로 강제 정책을 적용해 보안팀과 확인했다. 강제 전환 PR도 준비했다.

| 검증 조건·환경 | 기대 결과 | 실제 관찰 결과 | 판정 |
|---|---|---|---|
| 강제 정책에서 화면 8개(보안팀) | 위반 0건 | `/mypage`를 포함해 위반 0건 | 통과 |
| 강제 정책에서 Google 로그인(보안팀) | 로그인 후 복귀 | 로그인과 세션 생성 정상 | 통과 |
| 이후 배포된 `ca552eb`의 로그인 화면 | 위반 0건 | 재확인을 요청했고 [12/24](../2026-12-24/1224_infra.md)에 확인 | 후속 확인 |

- **근거** · [CSP #5](https://github.com/clockout-tf/haejwo-infra/issues/5) · [배포 기록](https://github.com/clockout-tf/haejwo-fe/actions/runs/51267153297) · [보안팀 확인](https://github.com/clockout-tf/haejwo-infra/issues/5#issuecomment-7983580757) · [강제 전환 #72](https://github.com/clockout-tf/haejwo-infra/pull/72)
