# 해줘 기술 스택

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.19 |
| 갱신일 | 2026-12-24 |
| 책임 | 선정 기술·버전·모델 ID·적용 범위 |
| 기준 | [회원 앱 package.json](https://github.com/clockout-tf/haejwo-fe/blob/dev/apps/user/package.json), [운영자 앱 package.json](https://github.com/clockout-tf/haejwo-fe/blob/dev/apps/operator/package.json), [FE production Compose](https://github.com/clockout-tf/haejwo-fe/blob/dev/compose.production.yaml), [BE dev pyproject.toml](https://github.com/clockout-tf/haejwo-be/blob/dev/pyproject.toml), [BE uv.lock](https://github.com/clockout-tf/haejwo-be/blob/dev/uv.lock), [BE Compose](https://github.com/clockout-tf/haejwo-be/blob/dev/compose.yaml), [BE production Compose](https://github.com/clockout-tf/haejwo-be/blob/dev/compose.production.yaml), [BE model configuration](https://github.com/clockout-tf/haejwo-be/blob/dev/app/core/config.py), [BE 배포 빌드](https://github.com/clockout-tf/haejwo-be/blob/main/.github/workflows/ci.yml), [DEV 관측 구성](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/argocd/applications/observability.yaml) |
| 상태 | 현행 설계 기준 |

---

**목차**

- [1. 프런트엔드](#1-프런트엔드)
- [2. 백엔드](#2-백엔드)
- [3. 인프라](#3-인프라)
- [4. 테스트](#4-테스트)
- [5. 보안](#5-보안)
- [6. 버전 없는 도구](#6-버전-없는-도구)
- [부록. 공식 문서 결함 및 버전별 참조 링크](#부록-공식-문서-결함-및-버전별-참조-링크)

## 1. 프런트엔드

각 앱은 자체 `package.json`과 `package-lock.json`으로 의존성을 관리한다. 아래 수는 개발 도구를 포함한 직접 의존성 수다.

| 앱 | 경로와 잠금 파일 | 직접 의존성 |
|---|---|---|
| 회원 | [apps/user/package-lock.json](https://github.com/clockout-tf/haejwo-fe/blob/dev/apps/user/package-lock.json) | 공통 18개와 회원 전용 10개 |
| 운영자 | [apps/operator/package-lock.json](https://github.com/clockout-tf/haejwo-fe/blob/dev/apps/operator/package-lock.json) | 공통 18개 |

두 앱은 Next.js, React, TanStack Query, Axios, Tailwind CSS, React Hook Form, Zod와 개발 도구를 공유한다. 회원 앱만 `driver.js`, `zustand`와 3.4절의 계측 패키지 8개를 직접 선언한다.

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 런타임 | `Node.js` | **26.13.1** | R01 |
| 의존성 관리 | `npm` | **12.2.3** | R02 |
| 프레임워크(App Router·CSR 중심) | `next` | **16.4.6** | F08, v1.2 변경 이력 |
| UI | `react` | **19.3.1** | F01 |
| UI | `react-dom` | **19.3.1** | F02 |
| 회원 앱의 단계별 실습 가이드 | `driver.js` | **1.14.0** | F28, ADR-030 |
| 언어·타입 | `typescript` | **7.0.2** | F17 |
| 서버 데이터 조회 상태·캐시·갱신(Axios로 HTTP 요청) | `@tanstack/react-query` | **5.108.4** | F03 |
| 브라우저 → FastAPI HTTP 요청·공통 오류 처리·파일 업로드(v1.4 추가 선정) | `axios` | **1.21.1** | F27 |
| 회원 앱의 공유 UI 상태 | `zustand` | **5.1.0** | F04 |
| 스타일 | `tailwindcss` | **4.3.5** | F20 |
| 스타일 | `@tailwindcss/postcss` | **4.3.5** | F24 |
| CSS 처리 | `postcss` | **8.5.33** | F25 |
| 폼 | `react-hook-form` | **7.92.0** | F05 |
| 검증 | `zod` | **4.6.7** | F06 |
| 폼 연계 | `@hookform/resolvers` | **7.0.9** | F07 |
| 타입 정의 | `@types/react` | **19.3.3** | F18 |
| 타입 정의 | `@types/react-dom` | **19.3.0** | F19 |
| 타입 정의 | `@types/node` | **26.6.11** | F23 |

**앱별 실행 설정**

| 적용 범위 | 기술 | 설정과 용도 |
|---|---|---|
| 회원·운영자 | Zod | 두 앱의 폼 검증에서 `z.config({ jitless: true })`로 동적 코드 생성을 끈다. CSP에서 `unsafe-eval`을 허용할 필요가 없다. [회원 설정](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/user/src/shared/api/schema.ts) · [운영자 설정](https://github.com/clockout-tf/haejwo-fe/blob/main/apps/operator/src/shared/api/schema.ts) |
| 회원 | EventSource · SSE | 로그인 세션의 공통 영역에서 실시간 알림 연결을 관리한다. 메뉴 이동 시 기존 연결을 유지한다. [fe #265](https://github.com/clockout-tf/haejwo-fe/pull/265) |
| 회원 | TanStack Query | 화면에 필요한 데이터를 미리 조회하고 같은 계정에서만 결과를 재사용한다. 로그아웃·계정 전환 시 이전 계정 캐시를 정리한다. [fe #263](https://github.com/clockout-tf/haejwo-fe/pull/263) [fe #265](https://github.com/clockout-tf/haejwo-fe/pull/265) |
| 회원 | 서비스 워커 | 현재 정적 빌드와 일치하는 공개 HTML을 최대 120초 재사용한다. API 응답은 저장하지 않는다. [fe #265](https://github.com/clockout-tf/haejwo-fe/pull/265) |

## 2. 백엔드

`pyproject.toml`은 직접 의존성 41개를 다음과 같이 구분한다. 설치 버전은 `uv.lock`으로 고정한다.

| 설치 범위 | 선언 위치 | 개수 | 용도 |
|---|---|---:|---|
| 기본 런타임 | `project.dependencies` | 26 | API, 데이터 처리, 인증, 작업 실행과 보고서 출력 |
| 선택 설치 | `models` | 1 | 전사 전용 이미지의 음성 인식 |
| 선택 설치 | `observability` | 8 | Python 서버와 작업자 계측 |
| 개발·테스트 | `dependency-groups.dev` | 5 | 테스트 실행, 영향 분석, HTTP 테스트와 코드 검사 |
| 보안 감사 | `dependency-groups.audit` | 1 | Python 패키지 취약점 조회 |

### 2.1 API·데이터 접근·작업 실행

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 런타임 | `CPython` | **3.14.10** | R03 |
| 의존성 관리 | `uv` | **0.13.10** | R04 |
| 업무 API·인증·인가·업무 규칙 | `fastapi` | **0.165.0** | B01 |
| ASGI 기반 | `starlette` | **1.10.0** | B02 |
| ASGI 서버 | `uvicorn` | **0.54.0** | B03 |
| 검증 | `pydantic` | **2.14.4** | B04 |
| 설정 | `pydantic-settings` | **2.16.3** | B05 |
| ORM | `SQLAlchemy[asyncio]` | **2.0.58** | B19 |
| DB 변경 | `alembic` | **1.20.1** | B06 |
| DB 드라이버 | `psycopg[binary]` | **3.3.9** | B20 |
| 비동기 작업·예약(Worker·Beat) | `celery[redis]` | **5.7.0** | B21, ADR-005 |
| 메시징 | `kombu` | **5.7.0** | B08 |
| Redis 클라이언트 | `redis` | **8.2.0** | B07 |
| 업로드 | `python-multipart` | **0.0.34** | B09 |

### 2.2 인증·외부 API·문서 처리

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| Google 로그인 ID 토큰 검증과 저장 데이터 암호화 | `joserfc` | **1.8.0** | B10, C14 |
| 인증 보조 | `itsdangerous` | **2.2.0** | B12 |
| Python 서버 측 외부 API HTTP 통신 | `httpx2` | **2.16.2** | B11 |
| Python 서버 측 OpenAI SDK(보고서 생성·검수) | `openai` | **3.60.0** | B13 |
| Python 서버 측 AWS SDK | `boto3` | **1.44.12** | B14 |
| Elasticsearch Python 클라이언트 | `elasticsearch` | **9.5.1** | B15 |
| DOCX 처리·출력 양식 필드 및 반복 행 매핑 | `python-docx` | **1.2.0** | B17 |
| 보고서 PDF 생성(양식별 DOCX 매핑 결과와 한글 레이아웃 대조 필요) | `reportlab` | **5.1.2** | B18 |
| OpenAPI YAML 처리 | `PyYAML` | **6.0.3** | B36 |
| 요청·응답 스키마 검증 | `jsonschema[format]` | **4.26.0** | B37 |
| 정형 데이터 처리와 보고서 계산 | `polars` | **1.44.2** | B39 |
| 차트 글꼴 분석과 SVG 경로 생성 | `fonttools` | **4.69.1** | B40 |
| PDF 워터마크 처리와 양식 후보 PDF 검증 | `pypdf` | **7.2.0** | B16 |

`app/modules/auth/oauth.py`는 `joserfc`로 ID 토큰의 서명과 클레임을 검증한다. `app/core/local_credentials.py`와 `app/modules/support/address.py`는 JWE로 각각 개인 자격증명과 고객 문의 답변의 수신 주소를 암호화하고 복호화한다.

`pdfplumber`는 원문을 추출한다. `pypdf`는 런타임에 PDF 사본의 워터마크와 양식 후보를 처리하며 출력 무결성 테스트에도 사용한다.

### 2.3 음성 인식·문서 변환·생성·검수

| 구분 | 기술·모델 | 선정 버전·모델 ID | 참조 |
|---|---|---|---|
| 전사 실행기(`models` 선택 설치) | `faster-whisper` | **1.2.1** | B34, ADR-003 |
| STT 기본 모델 | Whisper `large-v3-turbo` | `large-v3-turbo` · 기본 `cpu` · `int8` | M01, ADR-003, BE `stt_model` 기본값 |
| STT 조건부 전환 대안(ADR-003) | Whisper 다국어 `small` | `small` · CPU INT8 | M02, ADR-003 |
| 텍스트 PDF 본문·문단·표·원문 위치 추출 | `pdfplumber` | **0.11.11** | B35, ADR-017 |
| 보고서 생성·검수 코드 기본 모델 | GPT-5.4 mini | **`gpt-5.4-mini`** | M04, BE `generation_model`·`review_model` 기본값 |
| 보고서 생성·검수 후속 목표 모델 | GPT-6 Luna | **`gpt-6-luna`** | M03, ADR-004 |
| DEV 보안 시험 | EXAONE 3.5 7.8B Instruct AWQ · vLLM | `LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-AWQ` · **0.10.2** | M05, I18 |

**전사 실행 설정**

| 항목 | 지원 값 | 기본값 또는 적용 방식 |
|---|---|---|
| `STT_DEVICE` | `cpu`, `cuda` | `cpu` |
| `STT_COMPUTE_TYPE` | `int8`, `float16`, `int8_float16` | `int8` |
| 음성 활동 감지 | `vad_filter=True` | 무음 구간을 걸러 낸다. |
| 이전 구간 참조 | `condition_on_previous_text=False` | 이전 전사문을 다음 구간에 전달하지 않아 반복 전사를 줄인다. |

[장치·연산 설정](https://github.com/clockout-tf/haejwo-be/blob/main/app/core/config.py)의 허용 값과 [전사 실행기](https://github.com/clockout-tf/haejwo-be/blob/main/app/platform/speech_recognition.py)의 옵션을 구분한다. 장치별 연산 형식 호환성은 실행 환경에서 확인한다. DEV의 EXAONE은 보안 시험용이며 보고서 생성·검수의 기본 모델은 GPT-5.4 mini다.

### 서비스 운영 기능 적용 범위

서비스 관리자 UI와 `service_ops` 모듈은 FE Next.js·BE FastAPI를 사용한다. 팀별 사용량은 PostgreSQL의 Job·시도 및 논리 파일 참조·예약을 집계한다. 권한·감사·귀속은 [ERD](erd.md)와 [API](api.md), 설계 근거는 [ADR-014](adr/ADR-014.md)를 따른다.

## 3. 인프라

### 3.1 데이터 저장·검색

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 로컬·통합 Compose 데이터베이스 | `PostgreSQL` | **18.7** | I01 |
| 로컬·통합 Compose 작업 브로커 | `Redis Open Source` | **8.2.11** | I02 |
| 로컬·통합 Compose 검색 | `Elasticsearch` | **9.5.7** | I03 |
| 로컬·통합 Compose 검색 플러그인 | `analysis-nori` | **9.5.7** | I06 |

검색 클라이언트는 Python 패키지 `elasticsearch` 9.5.1이다. 로컬·통합 Compose와 EKS 데이터 매니페스트의 검색 서버와 `analysis-nori`는 9.5.7이다. BE 운영 Compose는 PostgreSQL·Redis·Elasticsearch의 연결 정보를 외부에서 받으며 서버 버전을 고정하지 않는다.

### 3.2 실행·배포

| 구분 | 기술·패키지 | 버전·설정 | 참조 |
|---|---|---|---|
| FE 운영 Gateway | `Node.js` | **26.13.1** | R01 |
| BE 운영 런타임 | `CPython` | **3.14.10** | R03 |
| FE·BE 앱 실행 구성 | Docker Compose | Compose 파일에서 버전 미고정 | FE·BE `compose*.yaml` |
| HTTPS 종료·공개 라우팅 | 외부 Ingress | 배포 환경에서 설정 | FE·BE production Compose 설명 |

**배포 환경별 실행 방식**

- 운영 Compose는 회원과 운영자 앱에 각각 Gateway와 Next.js 서버를 둔다.
- AWS 배포 정의에서 회원 앱의 정적 빌드 결과는 S3와 CloudFront로 제공한다. 운영자 앱은 별도 CloudFront를 거쳐 EKS의 운영자 Pod로 연결한다. 이 Pod는 Gateway, Next.js 서버와 운영자 API를 함께 실행한다.
- DEV 회원 API와 Worker는 Argo CD가 자동 동기화한다. API 교체 전에 의존성·DB 버전·OpenAPI 계약을 검사한다. Worker는 동일 이미지의 API 교체와 진행 중인 작업 종료를 기다린다. [infra #68](https://github.com/clockout-tf/haejwo-infra/pull/68) [infra #71](https://github.com/clockout-tf/haejwo-infra/pull/71)
- DEV 회원 FE는 [GitHub Actions](https://github.com/clockout-tf/haejwo-fe/blob/main/.github/workflows/deploy-member-static.yml)가 `main` push 후 필수 검사 4개를 확인한다. 최신 커밋에 회원 화면 변경이 있고 직전 배포가 성공했으며 API 계약이 같을 때 자동 배포한다. 계약 변경·직전 배포 실패·기록 누락 시 수동 확인이 필요하다. [fe #262](https://github.com/clockout-tf/haejwo-fe/pull/262)
- DEV 보안 시험은 기존 Spot 그룹 외에 온디맨드 `gpu-ondemand` 그룹을 선택할 수 있다. NVIDIA T4 기반 `g4dn.xlarge` 0~1대를 사용한다. [StatefulSet](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/exaone-dev/inference.yaml)이 EXAONE Pod를 다시 생성한다. [infra #58](https://github.com/clockout-tf/haejwo-infra/pull/58)
- PROD 회원 FE 배포 설정은 GitHub OIDC와 `prod-member-fe` 환경을 사용하는 전용 IAM 역할로 S3 업로드와 CloudFront 캐시 무효화 권한을 제한한다. PROD 노드 역할에는 SSM 진단용 `AmazonSSMManagedInstanceCore` 정책을 Terraform으로 정의했다. 실제 권한 적용과 접속은 별도 확인한다. [infra #55](https://github.com/clockout-tf/haejwo-infra/pull/55) [infra #56](https://github.com/clockout-tf/haejwo-infra/pull/56)
- [FE #268](https://github.com/clockout-tf/haejwo-fe/pull/268)의 수동 OIDC 시험은 PROD 배포 역할로 `_deploy-checks/oidc/`에 시험 객체를 쓰고 다시 읽는다. [Infra #73](https://github.com/clockout-tf/haejwo-infra/pull/73)의 `enable_prod_frontend_write_guard`는 기본값이 `false`다. 배포 역할을 구성하고 시험 성공과 객체 삭제를 확인한 뒤 켠다. 긴급 수동 쓰기 예외는 `prod_frontend_manual_write_allowed`로 관리한다. 병합만으로 시험 성공이나 운영 적용을 판정하지 않는다.

자동 배포 범위와 환경별 검증 결과는 [시스템 구조도 v2.36 §5](system-architecture.md#5-인프라-배포-구조-arch-04)를 따른다.

**Celery 작업 큐**

| 큐 | 처리 대상 | 소비 Worker |
|---|---|---|
| `control` | 작업 전달·복구와 예약 검사 | `worker-control`, `worker` |
| `short` | 전사와 문서 추출을 제외한 일반 업무 작업 | `worker` |
| `long` | 문서 추출(`extract_document`) | `worker-long` |
| `stt` | 음성 전사(`transcribe`) | `worker-stt` |

[BE Dockerfile](https://github.com/clockout-tf/haejwo-be/blob/dev/Dockerfile)은 `INSTALL_MODELS=1`일 때 `models`를 설치한다. 운영 Compose는 전사 전용 이미지에 이 설정을 적용한다. EKS의 전사 Worker는 전용 CPU 노드와 모델 캐시를 사용하며 기본 복제본 수는 0이다.

### 3.3 계측·모니터링

| 구분 | 기술·패키지 | 버전·설정 | 참조 |
|---|---|---|---|
| 회원 앱의 Next.js 서버 계측 | `@vercel/otel`과 OpenTelemetry JS | §3.4 | `apps/user/package.json` |
| BE 계측 | OpenTelemetry Python SDK·자동 계측 | §3.5절 버전 | `pyproject.toml`의 `observability` 선택 그룹 |
| DEV 지표 전송 | OTLP/HTTP · Prometheus | `OTEL_EXPORTER_OTLP_ENDPOINT` · `enableOTLPReceiver: true` | [회원 API](https://github.com/clockout-tf/haejwo-infra/blob/main/apps/haejwo-api/deployment.yaml) · [Worker 4종](https://github.com/clockout-tf/haejwo-infra/blob/main/apps/haejwo-workers/workers.yaml) · I11 |
| DEV 관측 배포 | kube-prometheus-stack | **94.4.0** | I16 |
| DEV 관측 구성 요소 | Prometheus · Alertmanager · Grafana OSS | **3.13.5** · **0.35.1** · **13.3.2** | I11~I13 · [이미지 태그](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/kube-prometheus-stack/values.yaml) |
| DEV GPU 지표 | NVIDIA DCGM · vLLM 보조 컨테이너 | T4 장치 및 EXAONE 추론 지표를 Prometheus로 수집 | [infra #59](https://github.com/clockout-tf/haejwo-infra/pull/59) [infra #60](https://github.com/clockout-tf/haejwo-infra/pull/60) |
| DEV GPU 로그·추적 | CloudWatch Logs · AWS X-Ray | 운영 로그는 CloudWatch로, 추론 트레이스는 OTLP/gRPC 수신기를 거쳐 X-Ray로 전송 | [infra #60](https://github.com/clockout-tf/haejwo-infra/pull/60) [infra #62](https://github.com/clockout-tf/haejwo-infra/pull/62) |
| DEV 트레이스 조회 | Grafana X-Ray 데이터 소스 플러그인 | **2.17.9** | I17 · [infra #63](https://github.com/clockout-tf/haejwo-infra/pull/63) |
| DEV 운영 경보 | Alertmanager → Discord | API 중단, 상태 지표 누락, 계획 정지 만료, GPU·EXAONE 지표 누락 각 1종, GPU XID 오류의 발생·복구 | I12 · [infra #69](https://github.com/clockout-tf/haejwo-infra/pull/69) |
| DEV 배포 경보 | Argo CD Notifications → Discord | 동기화·사전 검사·리소스 생성 실패와 지속되는 비교 오류·명세 오류·비정상 상태를 알린다. 운영 경보와 웹훅을 분리한다. | [infra #70](https://github.com/clockout-tf/haejwo-infra/pull/70) [infra #71](https://github.com/clockout-tf/haejwo-infra/pull/71) |

Grafana에서 전체·서비스·노드·보안 차단 현황을 구분한다. 위 표는 저장소 설정 기준이다. 지표 수신과 경보 전달의 검증 범위는 [시스템 구조도 §6.5](system-architecture.md#65-구현-상태와-남은-결정)를 따른다.

보안 대시보드는 Grafana 보안 전용 Organization으로 분리하도록 설계했다. 데이터 소스 조회 권한은 별도로 검증한다. 부록 B.4의 `Kibana`(I04)·`Logstash`(I05)는 배포 환경에서 사용하지 않고 로컬 실습 용도로만 버전 기준을 유지한다. `Elasticsearch`(I03)는 문서 검색 전용이다.

### 3.4 Next.js 서버 계측

회원 앱의 `instrumentation.ts`가 서버 계측을 초기화한다. S3에서 제공하는 정적 페이지에는 Next.js 서버 프로세스가 없다. 운영자 앱은 아래 패키지를 직접 선언하지 않는다.

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 서버 계측 | `@vercel/otel` | **2.3.0** | F09 |
| 서버 계측 | `@opentelemetry/api` | **1.9.1** | F10 |
| 서버 계측 | `@opentelemetry/api-logs` | **0.223.2** | F11 |
| 서버 계측 | `@opentelemetry/sdk-logs` | **0.223.2** | F12 |
| 서버 계측 | `@opentelemetry/instrumentation` | **0.223.2** | F13 |
| 서버 계측 | `@opentelemetry/resources` | **2.12.1** | F14 |
| 서버 계측 | `@opentelemetry/sdk-metrics` | **2.12.1** | F15 |
| 서버 계측 | `@opentelemetry/sdk-trace-base` | **2.12.1** | F16 |

### 3.5 Python 서버·작업 계측 (`observability` 선택 그룹)

[BE Dockerfile](https://github.com/clockout-tf/haejwo-be/blob/main/Dockerfile)의 `INSTALL_OBSERVABILITY` 기본값은 `0`이다. [CI 워크플로](https://github.com/clockout-tf/haejwo-be/blob/main/.github/workflows/ci.yml)는 API·STT 배포 이미지를 빌드할 때 `INSTALL_OBSERVABILITY=1`로 지정해 `observability` 선택 그룹을 설치한다. [be #408](https://github.com/clockout-tf/haejwo-be/pull/408)

프로세스마다 `service.instance.id`를 부여해 같은 서비스에서 발생한 지표를 구분한다. DEV 회원 API와 `short`, `control`, `long`, `stt` Worker는 Prometheus의 OTLP 수신 주소를 사용한다. 로컬 Compose의 주소 설정만으로는 패키지가 설치되지 않는다. [infra #64](https://github.com/clockout-tf/haejwo-infra/pull/64)

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 계측 | `opentelemetry-api` | **1.45.2** | B22 |
| 계측 | `opentelemetry-sdk` | **1.45.2** | B23 |
| 계측 전송 | `opentelemetry-exporter-otlp-proto-http` | **1.45.2** | B24 |
| 자동 계측 | `opentelemetry-instrumentation-fastapi[instruments]` | **0.66b2** | B25 |
| 자동 계측 | `opentelemetry-instrumentation-celery[instruments]` | **0.66b2** | B26 |
| 자동 계측 | `opentelemetry-instrumentation-sqlalchemy[instruments]` | **0.66b2** | B27 |
| 자동 계측 | `opentelemetry-instrumentation-redis[instruments]` | **0.66b2** | B28 |
| Python HTTP 호출 관측(HTTP 클라이언트 아님) | `opentelemetry-instrumentation-httpx` | **0.66b2** | B29, C07 |

## 4. 테스트

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 프런트엔드 린트·포맷 | `@biomejs/biome` | **2.6.9** | F26 |
| Python 린트·포맷 | `ruff` | **0.17.6** | B32 |
| 프런트엔드 테스트 | `vitest` | **5.1.2** | F21 |
| 브라우저 E2E 테스트 | `@playwright/test` | **1.65.1** | F22 |
| BE 개발·테스트 HTTP 클라이언트 | `httpx` | **0.28.1** | B38 |
| Python 테스트 | `pytest` | **9.2.0** | B30 |
| Python 비동기 테스트 | `pytest-asyncio` | **1.5.0** | B31 |
| 변경 영향 기반 Python 테스트 선택 | `pytest-testmon` | **2.4.2** | B41 |

`be` 저장소의 `scripts/run_isolated_tests.py`에서 `--record-testmon`은 전체 테스트를 실행하며 영향 정보를 기록한다. `--testmon`은 변경의 영향을 받는 테스트를 선택한다.

## 5. 보안

| 구분 | 기술·패키지 | 고정 버전 | 참조 |
|---|---|---|---|
| 보안 조회 | `pip-audit` | **2.10.1** | B33 |

## 6. 버전 없는 도구

| 구분 | 도구·서비스 |
|---|---|
| 저장소·협업 | GitHub |
| 이슈·일정 | GitHub Issues · GitHub Projects (기준) / Jira Cloud·Jira REST API (보조 연동) |
| 디자인·협업 | Figma |
| CI/CD | GitHub Actions |
| 업무 파일 바이트 저장(증빙 원본 제외)·암호화·권한·백업 서명 | AWS S3, KMS, IAM |
| Google 인증 | Google OAuth 2.0, OIDC 1.0 |
| Google 문서·발송 | Drive API **v3**, Gmail API **v1** |
| 서버 측 전체 선택 입력 준비 후 보고서 생성·검수 API(증빙 AI 제외) | OpenAI Responses API, Structured Outputs |
| 외부 알림(인증 링크·마스코트 공개 HTTPS 이미지) | Slack·Discord 등 메시지 API |
| 브라우저 파일·저장 | File System Access API, IndexedDB |
| 브라우저 녹음·오디오 | MediaRecorder, Web Audio |
| 브라우저 확정 상태 갱신 신호 수신(Axios로 대체하지 않음) | EventSource·SSE |
| 브라우저 탭 간 상태 동기화 | BroadcastChannel |
| API 명세·조회 | OpenAPI, Swagger UI |

## 부록. 공식 문서 결함 및 버전별 참조 링크

### A. 공식 문서에서 발견된 결함·표기 불일치

2026년 11월 27일 검증 기록이다. 이전 보안 확인·PoC 기록은 보존하며, 아래 세 건의 해결 여부는 이번 개정에서 재판정하지 않는다.

| 번호 | 대상·유형 | 확인 내용 | 적용 판단 | 공식 근거 |
|---|---|---|---|---|
| A01 | **Next.js 개발 서버 MCP**(수정 버전 표기 불완전) | GHSA-39w2-rjm5-chcv의 affected 범위는 >=16.0.0이지만 patched version은 16.3.?로 기재되어 정확한 수정 패치를 확정할 수 없다. | Next 16.4.6을 사용하되 이 공지를 npm audit 0건으로 해결 완료 처리하지 않는다. 공식 공지의 적용 범위는 next dev이며 production에는 해당 endpoint가 없다. | [근거 1](https://github.com/vercel/next.js/security/advisories/GHSA-39w2-rjm5-chcv) |
| A02 | **uv ZIP 처리**(같은 공지 안의 수정 버전 모순) | GHSA-vjvj-3m3f-fgmm의 patched 표는 >0.13.10이지만, 본문은 0.13.10으로 수정됐다고 안내한다. 0.13.10 릴리스도 해당 공지 수정을 명시한다. | 본문과 릴리스 근거로 uv 0.13.10을 선택했다. 표의 범위와 본문이 일치하지 않는 사실을 유지한다. | [근거 1](https://github.com/astral-sh/uv/security/advisories/GHSA-vjvj-3m3f-fgmm), [근거 2](https://github.com/astral-sh/uv/releases/tag/0.13.10) |
| A03 | **Kubernetes 1.36 계열**(공식 요약 페이지 갱신 지연) | 검증 당시 공식 releases 요약 페이지는 1.36.6을 표시했지만 공식 GitHub 릴리스에는 2026년 11월 25일에 공개된 1.36.7이 존재했다. | 실제 공개 릴리스 태그와 API를 기준으로 1.36.7을 선택했다. | [근거 1](https://kubernetes.io/releases/), [근거 2](https://github.com/kubernetes/kubernetes/releases/tag/v1.36.7) |

### B. 선택 버전별 참조 링크

고정 버전은 사용할 기술의 선정 기준이다. 실제 설치·호환성·보안·운영 검증 완료를 의미하지 않는다. 조건부 기술은 적용 조건에 따라 사용한다. 6절의 외부 서비스와 브라우저 API 규격은 고정 버전 집계에서 제외한다.

| 분류 | 기존 참조 | 이번 추가 | 부록 참조 합계 |
|---|---:|---:|---:|
| 런타임·관리 도구 | 4 | 0 | 4 |
| npm 패키지 | 28 | 0 | 28 |
| Python 패키지 | 41 | 0 | 41 |
| 인프라·보안 제품 | 15 | 3(I16~I18) | 18 |
| OS 계열 | 1 | 0 | 1 |
| 버전·계열 선정 항목 합계 | **89** | **3** | **92** |
| 모델 ID(별도 집계) | 4 | 1(M05) | 5 |

npm 패키지는 두 앱의 공통 의존성을 한 번만 집계한다. Python 참조 B10은 `joserfc`로 교체하고 B16은 런타임으로 분류한다. PDF 본문 추출은 [ADR-017](adr/ADR-017.md)을 따른다. `docling`과 PDF 추출용 모델은 사용하지 않는다. 음성 전사 모델과 생성·검수 모델은 기본값, 대안과 후속 목표를 구분한다.

참조 링크는 패키지 배포 정보, 지원 정책, 공식 릴리스 또는 저장소의 버전 고정 설정을 가리킨다.

#### B.1 런타임·의존성 관리 도구

| 참조 ID | 기술·패키지 | 선택 버전 | 본문 분류 | 공식 참조 |
|---|---|---|---|---|
| R01 | `Node.js` | **26.13.1** | 프런트엔드 | [버전·릴리스](https://nodejs.org/en/blog/release/v26.13.1), [배포·지원 정보](https://nodejs.org/dist/index.json) |
| R02 | `npm` | **12.2.3** | 프런트엔드 | [버전·릴리스](https://registry.npmjs.org/npm/12.2.3) |
| R03 | `CPython` | **3.14.10** | 백엔드 | [버전·릴리스](https://www.python.org/downloads/release/python-31410/), [배포·지원 정보](https://devguide.python.org/versions/) |
| R04 | `uv` | **0.13.10** | 백엔드 | [버전·릴리스](https://github.com/astral-sh/uv/releases/tag/0.13.10), [배포·지원 정보](https://pypi.org/project/uv/0.13.10/) |

#### B.2 프런트엔드 npm 패키지

| 참조 ID | 기술·패키지 | 선택 버전 | 본문 분류 | 공식 참조 |
|---|---|---|---|---|
| F01 | `react` | **19.3.1** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/react/19.3.1) |
| F02 | `react-dom` | **19.3.1** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/react-dom/19.3.1) |
| F03 | `@tanstack/react-query` | **5.108.4** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/@tanstack/react-query/5.108.4) |
| F04 | `zustand` | **5.1.0** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/zustand/5.1.0) |
| F05 | `react-hook-form` | **7.92.0** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/react-hook-form/7.92.0) |
| F06 | `zod` | **4.6.7** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/zod/4.6.7) |
| F07 | `@hookform/resolvers` | **7.0.9** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/@hookform/resolvers/7.0.9) |
| F08 | `next` | **16.4.6** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/next/16.4.6) |
| F09 | `@vercel/otel` | **2.3.0** | 인프라 | [버전 metadata](https://registry.npmjs.org/@vercel/otel/2.3.0) |
| F10 | `@opentelemetry/api` | **1.9.1** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/api/1.9.1) |
| F11 | `@opentelemetry/api-logs` | **0.223.2** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/api-logs/0.223.2) |
| F12 | `@opentelemetry/sdk-logs` | **0.223.2** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/sdk-logs/0.223.2) |
| F13 | `@opentelemetry/instrumentation` | **0.223.2** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/instrumentation/0.223.2) |
| F14 | `@opentelemetry/resources` | **2.12.1** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/resources/2.12.1) |
| F15 | `@opentelemetry/sdk-metrics` | **2.12.1** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/sdk-metrics/2.12.1) |
| F16 | `@opentelemetry/sdk-trace-base` | **2.12.1** | 인프라 | [버전 metadata](https://registry.npmjs.org/@opentelemetry/sdk-trace-base/2.12.1) |
| F17 | `typescript` | **7.0.2** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/typescript/7.0.2), [호환성·변경 이력](https://nextjs.org/docs/app/api-reference/config/typescript) |
| F18 | `@types/react` | **19.3.3** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/@types/react/19.3.3) |
| F19 | `@types/react-dom` | **19.3.0** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/@types/react-dom/19.3.0) |
| F20 | `tailwindcss` | **4.3.5** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/tailwindcss/4.3.5) |
| F21 | `vitest` | **5.1.2** | 테스트 | [버전 metadata](https://registry.npmjs.org/vitest/5.1.2) |
| F22 | `@playwright/test` | **1.65.1** | 테스트 | [버전 metadata](https://registry.npmjs.org/@playwright/test/1.65.1) |
| F23 | `@types/node` | **26.6.11** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/@types/node/26.6.11) |
| F24 | `@tailwindcss/postcss` | **4.3.5** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/@tailwindcss/postcss/4.3.5) |
| F25 | `postcss` | **8.5.33** | 프런트엔드 | [버전 metadata](https://registry.npmjs.org/postcss/8.5.33) |
| F26 | `@biomejs/biome` | **2.6.9** | 테스트 | [버전 metadata](https://registry.npmjs.org/@biomejs/biome/2.6.9), [호환성·변경 이력](https://biomejs.dev/internals/changelog/version/2-6-9/) |
| F27 | `axios` | **1.21.1** | 프런트엔드(v1.4 추가 선정) | [npm 공개 페이지](https://www.npmjs.com/package/axios), [공식 릴리스](https://github.com/axios/axios/releases/tag/v1.21.1), [보안 공지](https://github.com/advisories/GHSA-mrwp-f3q8-3g9p), [릴리스 기록](https://newreleases.io/project/github/axios/axios/release/v1.21.1) |
| F28 | `driver.js` | **1.14.0** | 프런트엔드·가이드 UI | [npm 1.14.0](https://www.npmjs.com/package/driver.js/v/1.14.0), [공식 설치](https://driverjs.com/docs/installation), [React·Next.js](https://driverjs.com/docs/react-and-vue), [키보드·focus·popover 설정](https://driverjs.com/docs/configuration), [공식 변경 이력](https://driverjs.com/docs/changelog), [MIT 라이선스](https://github.com/nilbuild/driver.js/blob/master/license) |

#### B.3 백엔드·Python 개발·감사 패키지

| 참조 ID | 기술·패키지 | 선택 버전 | 본문 분류 | 공식 참조 |
|---|---|---|---|---|
| B01 | `fastapi` | **0.165.0** | 백엔드 | [버전 페이지](https://pypi.org/project/fastapi/0.165.0/), [요구 조건 JSON](https://pypi.org/pypi/fastapi/0.165.0/json) |
| B02 | `starlette` | **1.10.0** | 백엔드 | [버전 페이지](https://pypi.org/project/starlette/1.10.0/), [요구 조건 JSON](https://pypi.org/pypi/starlette/1.10.0/json) |
| B03 | `uvicorn` | **0.54.0** | 백엔드 | [버전 페이지](https://pypi.org/project/uvicorn/0.54.0/), [요구 조건 JSON](https://pypi.org/pypi/uvicorn/0.54.0/json) |
| B04 | `pydantic` | **2.14.4** | 백엔드 | [버전 페이지](https://pypi.org/project/pydantic/2.14.4/), [요구 조건 JSON](https://pypi.org/pypi/pydantic/2.14.4/json) |
| B05 | `pydantic-settings` | **2.16.3** | 백엔드 | [버전 페이지](https://pypi.org/project/pydantic-settings/2.16.3/), [요구 조건 JSON](https://pypi.org/pypi/pydantic-settings/2.16.3/json) |
| B06 | `alembic` | **1.20.1** | 백엔드 | [버전 페이지](https://pypi.org/project/alembic/1.20.1/), [요구 조건 JSON](https://pypi.org/pypi/alembic/1.20.1/json) |
| B07 | `redis` | **8.2.0** | 백엔드 | [버전 페이지](https://pypi.org/project/redis/8.2.0/), [요구 조건 JSON](https://pypi.org/pypi/redis/8.2.0/json) |
| B08 | `kombu` | **5.7.0** | 백엔드 | [버전 페이지](https://pypi.org/project/kombu/5.7.0/), [요구 조건 JSON](https://pypi.org/pypi/kombu/5.7.0/json) |
| B09 | `python-multipart` | **0.0.34** | 백엔드 | [버전 페이지](https://pypi.org/project/python-multipart/0.0.34/), [요구 조건 JSON](https://pypi.org/pypi/python-multipart/0.0.34/json) |
| B10 | `joserfc` | **1.8.0** | 백엔드 런타임 | [PyPI 버전](https://pypi.org/project/joserfc/1.8.0/), [요구 조건 JSON](https://pypi.org/pypi/joserfc/1.8.0/json) |
| B11 | `httpx2` | **2.16.2** | 백엔드 | [버전 페이지](https://pypi.org/project/httpx2/2.16.2/), [요구 조건 JSON](https://pypi.org/pypi/httpx2/2.16.2/json) |
| B12 | `itsdangerous` | **2.2.0** | 백엔드 | [버전 페이지](https://pypi.org/project/itsdangerous/2.2.0/), [요구 조건 JSON](https://pypi.org/pypi/itsdangerous/2.2.0/json) |
| B13 | `openai` | **3.60.0** | 백엔드 | [버전 페이지](https://pypi.org/project/openai/3.60.0/), [요구 조건 JSON](https://pypi.org/pypi/openai/3.60.0/json) |
| B14 | `boto3` | **1.44.12** | 백엔드 | [버전 페이지](https://pypi.org/project/boto3/1.44.12/), [요구 조건 JSON](https://pypi.org/pypi/boto3/1.44.12/json) |
| B15 | `elasticsearch` | **9.5.1** | 백엔드 | [버전 페이지](https://pypi.org/project/elasticsearch/9.5.1/), [요구 조건 JSON](https://pypi.org/pypi/elasticsearch/9.5.1/json) |
| B16 | `pypdf` | **7.2.0** | 백엔드 런타임·테스트 | [버전 페이지](https://pypi.org/project/pypdf/7.2.0/), [요구 조건 JSON](https://pypi.org/pypi/pypdf/7.2.0/json), [릴리스](https://github.com/py-pdf/pypdf/releases/tag/7.2.0) |
| B17 | `python-docx` | **1.2.0** | 백엔드 | [버전 페이지](https://pypi.org/project/python-docx/1.2.0/), [요구 조건 JSON](https://pypi.org/pypi/python-docx/1.2.0/json) |
| B18 | `reportlab` | **5.1.2** | 백엔드 | [버전 페이지](https://pypi.org/project/reportlab/5.1.2/), [요구 조건 JSON](https://pypi.org/pypi/reportlab/5.1.2/json) |
| B19 | `SQLAlchemy[asyncio]` | **2.0.58** | 백엔드 | [버전 페이지](https://pypi.org/project/SQLAlchemy/2.0.58/), [요구 조건 JSON](https://pypi.org/pypi/SQLAlchemy/2.0.58/json) |
| B20 | `psycopg[binary]` | **3.3.9** | 백엔드 | [버전 페이지](https://pypi.org/project/psycopg/3.3.9/), [요구 조건 JSON](https://pypi.org/pypi/psycopg/3.3.9/json) |
| B21 | `celery[redis]` | **5.7.0** | 백엔드 | [버전 페이지](https://pypi.org/project/celery/5.7.0/), [요구 조건 JSON](https://pypi.org/pypi/celery/5.7.0/json) |
| B22 | `opentelemetry-api` | **1.45.2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-api/1.45.2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-api/1.45.2/json) |
| B23 | `opentelemetry-sdk` | **1.45.2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-sdk/1.45.2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-sdk/1.45.2/json) |
| B24 | `opentelemetry-exporter-otlp-proto-http` | **1.45.2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-exporter-otlp-proto-http/1.45.2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-exporter-otlp-proto-http/1.45.2/json) |
| B25 | `opentelemetry-instrumentation-fastapi[instruments]` | **0.66b2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-instrumentation-fastapi/0.66b2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-instrumentation-fastapi/0.66b2/json) |
| B26 | `opentelemetry-instrumentation-celery[instruments]` | **0.66b2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-instrumentation-celery/0.66b2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-instrumentation-celery/0.66b2/json) |
| B27 | `opentelemetry-instrumentation-sqlalchemy[instruments]` | **0.66b2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-instrumentation-sqlalchemy/0.66b2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-instrumentation-sqlalchemy/0.66b2/json) |
| B28 | `opentelemetry-instrumentation-redis[instruments]` | **0.66b2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-instrumentation-redis/0.66b2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-instrumentation-redis/0.66b2/json) |
| B29 | `opentelemetry-instrumentation-httpx` | **0.66b2** | 인프라 | [버전 페이지](https://pypi.org/project/opentelemetry-instrumentation-httpx/0.66b2/), [요구 조건 JSON](https://pypi.org/pypi/opentelemetry-instrumentation-httpx/0.66b2/json) |
| B30 | `pytest` | **9.2.0** | 테스트 | [버전 페이지](https://pypi.org/project/pytest/9.2.0/), [요구 조건 JSON](https://pypi.org/pypi/pytest/9.2.0/json) |
| B31 | `pytest-asyncio` | **1.5.0** | 테스트 | [버전 페이지](https://pypi.org/project/pytest-asyncio/1.5.0/), [요구 조건 JSON](https://pypi.org/pypi/pytest-asyncio/1.5.0/json) |
| B32 | `ruff` | **0.17.6** | 테스트 | [버전 페이지](https://pypi.org/project/ruff/0.17.6/), [요구 조건 JSON](https://pypi.org/pypi/ruff/0.17.6/json), [릴리스](https://github.com/astral-sh/ruff/releases/tag/0.17.6) |
| B33 | `pip-audit` | **2.10.1** | 보안 | [버전 페이지](https://pypi.org/project/pip-audit/2.10.1/), [요구 조건 JSON](https://pypi.org/pypi/pip-audit/2.10.1/json) |

**음성 전사 및 PDF 추출 선정 패키지**

B34는 v1.1에서 추가했다. B35는 v1.14에서 PDF 추출 기술을 교체한 참조다. 실제 잠금 및 감사 결과는 별도 확인한다.

| 참조 ID | 기술·패키지 | 선택 버전 | 본문 분류 | 공식 참조 |
|---|---|---|---|---|
| B34 | `faster-whisper` | **1.2.1** | 전사 전용 선택 설치 | [PyPI 버전](https://pypi.org/project/faster-whisper/1.2.1/), [공식 저장소](https://github.com/SYSTRAN/faster-whisper) |
| B35 | `pdfplumber` | **0.11.11** | 백엔드 | [PyPI 버전](https://pypi.org/project/pdfplumber/0.11.11/), [공식 저장소](https://github.com/jsvine/pdfplumber) |

**현행 선언 패키지**

| 참조 ID | 기술·패키지 | 선택 버전 | 본문 분류 | 공식 참조 |
|---|---|---|---|---|
| B36 | `PyYAML` | **6.0.3** | 백엔드 | [PyPI 버전](https://pypi.org/project/PyYAML/6.0.3/), [요구 조건 JSON](https://pypi.org/pypi/PyYAML/6.0.3/json) |
| B37 | `jsonschema[format]` | **4.26.0** | 백엔드 | [PyPI 버전](https://pypi.org/project/jsonschema/4.26.0/), [요구 조건 JSON](https://pypi.org/pypi/jsonschema/4.26.0/json) |
| B38 | `httpx` | **0.28.1** | 테스트 | [PyPI 버전](https://pypi.org/project/httpx/0.28.1/), [요구 조건 JSON](https://pypi.org/pypi/httpx/0.28.1/json) |
| B39 | `polars` | **1.44.2** | 백엔드 런타임 | [PyPI 버전](https://pypi.org/project/polars/1.44.2/), [요구 조건 JSON](https://pypi.org/pypi/polars/1.44.2/json) |
| B40 | `fonttools` | **4.69.1** | 백엔드 런타임 | [PyPI 버전](https://pypi.org/project/fonttools/4.69.1/), [요구 조건 JSON](https://pypi.org/pypi/fonttools/4.69.1/json) |
| B41 | `pytest-testmon` | **2.4.2** | 개발·테스트 | [PyPI 버전](https://pypi.org/project/pytest-testmon/2.4.2/), [요구 조건 JSON](https://pypi.org/pypi/pytest-testmon/2.4.2/json) |

#### B.4 인프라·보안 제품·운영체제

| 참조 ID | 기술·패키지 | 선택 버전 | 본문 분류 | 참조 근거 |
|---|---|---|---|---|
| I01 | `PostgreSQL` | **18.7** | 인프라 | [공식 근거](https://www.postgresql.org/support/versioning/), [추가 근거 2](https://www.postgresql.org/docs/18/release-18-7.html) |
| I02 | `Redis Open Source` | **8.2.11** | 인프라 | [공식 근거](https://redis.io/docs/latest/operate/oss_and_stack/install/version-mgmt/), [추가 근거 2](https://github.com/redis/redis/releases/tag/8.2.11) |
| I03 | `Elasticsearch` | **9.5.7** | 인프라 | [공식 근거](https://www.elastic.co/blog/elastic-stack-9-5-7-released), [추가 근거 2](https://discuss.elastic.co/t/elasticsearch-9-5-7-security-update-esa-2026-j72g-whpg/391844) |
| I04 | `Kibana` | **9.5.7** | 인프라 | [공식 근거](https://www.elastic.co/blog/elastic-stack-9-5-7-released), [추가 근거 2](https://discuss.elastic.co/c/announcements/security-announcements/31) |
| I05 | `Logstash` | **9.5.7** | 인프라 | [공식 근거](https://www.elastic.co/blog/elastic-stack-9-5-7-released), [추가 근거 2](https://discuss.elastic.co/c/announcements/security-announcements/31) |
| I06 | `analysis-nori` | **9.5.7** | 인프라 | [공식 근거](https://www.elastic.co/blog/elastic-stack-9-5-7-released), [추가 근거 2](https://www.elastic.co/docs/reference/elasticsearch/plugins/analysis-nori), [추가 근거 3](https://www.elastic.co/docs/reference/elasticsearch/plugins/listing-removing-updating) |
| I07 | `Kubernetes` | **1.36.7** | 인프라 | [공식 근거](https://github.com/kubernetes/kubernetes/releases/tag/v1.36.7), [추가 근거 2](https://kubernetes.io/releases/), [추가 근거 3](https://containerd.io/releases/) |
| I08 | `containerd` | **2.3.7** | 인프라 | [공식 근거](https://containerd.io/releases/), [추가 근거 2](https://github.com/containerd/containerd/releases/tag/v2.3.7) |
| I09 | `Docker Engine` | **29.10.1** | 인프라 | [공식 근거](https://docs.docker.com/engine/release-notes/29/), [추가 근거 2](https://github.com/moby/moby/releases/tag/docker-v29.10.1) |
| I10 | `OTel Collector Contrib` | **0.166.0** | 인프라 | [공식 근거](https://github.com/open-telemetry/opentelemetry-collector-contrib/releases/tag/v0.166.0), [추가 근거 2](https://github.com/open-telemetry/opentelemetry-collector-contrib/security/advisories/GHSA-c35f-chp7-9chr), [추가 근거 3](https://github.com/open-telemetry/opentelemetry-collector-contrib/security/advisories/GHSA-6qvg-78vr-vgm7) |
| I11 | `Prometheus` | **3.13.5** | 인프라 | [공식 근거](https://prometheus.io/download/), [추가 근거 2](https://prometheus.io/docs/introduction/release-cycle/), [추가 근거 3](https://github.com/prometheus/prometheus/releases/tag/v3.13.5) |
| I12 | `Alertmanager` | **0.35.1** | 인프라 | [공식 근거](https://prometheus.io/download/), [추가 근거 2](https://github.com/prometheus/alertmanager/releases/tag/v0.35.1) |
| I13 | `Grafana OSS` | **13.3.2** | 인프라 | [공식 근거](https://github.com/grafana/grafana/releases/tag/v13.3.2), [추가 근거 2](https://grafana.com/grafana/download/13.3.2?edition=oss) |
| I14 | `Trivy` | **0.76.2** | 보안 | [공식 근거](https://github.com/aquasecurity/trivy/releases/tag/v0.76.2) |
| I15 | `OWASP ZAP` | **2.17.0** | 보안 | [공식 근거](https://www.zaproxy.org/download/), [추가 근거 2](https://github.com/zaproxy/zaproxy/releases/tag/v2.17.0) |
| I16 | `kube-prometheus-stack` | **94.4.0** | 인프라 | [Argo CD 차트 버전](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/argocd/applications/observability.yaml) |
| I17 | `grafana-x-ray-datasource` | **2.17.9** | 인프라 | [Grafana 플러그인 설정](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/kube-prometheus-stack/values.yaml) |
| I18 | `vLLM` | **0.10.2** | DEV 보안 시험 | [이미지 digest와 추적 설정](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/exaone-dev/inference.yaml) |
| OS01 | `Ubuntu` | **24.04 LTS** | 인프라 | [공식 근거](https://ubuntu.com/about/release-cycle) |

#### B.5 모델 ID 및 공식 참조(immutable revision은 별도 검증)

| 참조 ID | 기술·모델 | 선택 ID | 적용 상태 | 참조 근거 |
|---|---|---|---|---|
| M01 | Whisper large-v3-turbo | `large-v3-turbo` | 기본 음성 전사 모델 | [실행기 1.2.1](https://pypi.org/project/faster-whisper/1.2.1/), [Whisper 원본](https://github.com/openai/whisper) |
| M02 | Whisper 다국어 small | `small` | ADR-003 조건부 전환 대안 | [Whisper 원본](https://github.com/openai/whisper), [실행기 1.2.1](https://pypi.org/project/faster-whisper/1.2.1/) |
| M03 | GPT-6 Luna | `gpt-6-luna` | 보고서 생성·검수 목표 모델(API 접근 승인 즉시 전환) | [OpenAI 모델 문서](https://developers.openai.com/api/docs/models/gpt-6-luna) |
| M04 | GPT-5.4 mini | `gpt-5.4-mini` | 보고서 생성·검수 코드 기본값 | [OpenAI 모델 문서](https://developers.openai.com/api/docs/models/gpt-5.4-mini) |
| M05 | EXAONE 3.5 7.8B Instruct AWQ | `LGAI-EXAONE/EXAONE-3.5-7.8B-Instruct-AWQ` | DEV 보안 시험 전용 | [모델 revision 고정 설정](https://github.com/clockout-tf/haejwo-infra/blob/main/platform/exaone-dev/inference.yaml) |

M01~M04의 외부 문서는 2026년 11월 28일 조회 기록이다. M05는 2026년 12월 24일 DEV 매니페스트의 고정 revision을 확인했다. 모델 접근 가능 여부와 품질·보안 검증은 별도다.

STT는 large-v3-turbo를 기본으로 하고, ADR-003의 AWS CPU 환경 시간·메모리 감소 재현 조건을 충족하지 못할 경우 small로 전환하는 대안을 검토한다. small의 핵심값 품질 미달은 별도 보완·검토 사항이다. 보고서 생성·검수의 공통 기본 모델은 GPT-5.4 mini이며, GPT-6 Luna는 ADR-004의 전환 조건을 충족한 뒤 적용한다. 모델을 병행 실행하도록 정한 것이 아니다.

### C. 설정·호환성·외부 연동 규격 및 문장 부호 참조

| 참조 ID | 항목 | 확인 용도 | 공식 참조 |
|---|---|---|---|
| C01 | Next 설치·Biome 선택·TypeScript 7 | 공식 린터 선택지와 프로젝트 로컬 tsc 연동 | [문서 1](https://nextjs.org/docs/app/getting-started/installation), [문서 2](https://nextjs.org/docs/app/api-reference/config/typescript) |
| C02 | Biome 설정·규칙 범위 | formatter·assist, React·Next domain과 규칙 대응 | [문서 1](https://biomejs.dev/reference/configuration/), [문서 2](https://biomejs.dev/linter/domains/), [문서 3](https://biomejs.dev/linter/javascript/sources/) |
| C03 | Ruff 설정·역할 | TOML 설정·py314 대상·린트와 타입 검사의 구분 | [문서 1](https://docs.astral.sh/ruff/configuration/), [문서 2](https://docs.astral.sh/ruff/settings/), [문서 3](https://docs.astral.sh/ruff/faq/) |
| C04 | uv 잠금·설치·설정 | locked 설치·의존성 그룹·no-build 설정 | [문서 1](https://docs.astral.sh/uv/concepts/projects/sync/), [문서 2](https://docs.astral.sh/uv/reference/settings/) |
| C05 | SSR 상태 및 사용자별 캐시 격리 | CSR 우선 구성에서도 QueryClient·Zustand의 요청 또는 Provider 범위 관리 유지 | [문서 1](https://tanstack.com/query/latest/docs/framework/react/guides/advanced-ssr), [문서 2](https://zustand.docs.pmnd.rs/learn/guides/nextjs.html) |
| C06 | Celery·Redis | 브로커 연동·visibility timeout·재전달 조건 | [문서 1](https://docs.celeryq.dev/en/stable/getting-started/backends-and-brokers/redis.html) |
| C07 | OpenTelemetry 대응 버전·계측 | Python SDK와 계측의 대응, SQLAlchemy 지원 범위, Next 계측과 JS SDK 2 유지 기준. HTTP 계측은 관측용이며 httpx2·SDK 내부 HTTP 의존성과의 호환성 및 실제 계측 여부는 통합 검증에서 확인 | [문서 1](https://github.com/open-telemetry/opentelemetry-python/releases/tag/v1.45.2), [문서 2](https://github.com/open-telemetry/opentelemetry-python-contrib/blob/main/instrumentation/README.md), [문서 3](https://nextjs.org/docs/app/guides/open-telemetry), [문서 4](https://opentelemetry.io/blog/2026/otel-js-sdk-3-0/) |
| C08 | Elastic 구성 일치 | Elastic 구성과 Nori의 서버 버전 정합성 | [문서 1](https://www.elastic.co/docs/deploy-manage/deploy/self-managed/install-kibana), [문서 2](https://www.elastic.co/docs/reference/elasticsearch/plugins/listing-removing-updating) |
| C09 | Google Drive API v3 | REST API 규격 v3, 서비스 보안 patch 번호와 별도 | [문서 1](https://developers.google.com/workspace/drive/api/reference/rest/v3) |
| C10 | Gmail API v1 | REST API 규격 v1, 서비스 보안 patch 번호와 별도 | [문서 1](https://developers.google.com/workspace/gmail/api/reference/rest) |
| C11 | OAuth 2.0 | OAuth 2.0 기본 프로토콜 규격 | [문서 1](https://www.rfc-editor.org/info/rfc6749/) |
| C12 | OpenID Connect 1.0 | OpenID Connect Core 1.0 규격 | [문서 1](https://openid.net/specs/openid-connect-core-1_0.html) |
| C13 | Next 실행 위치·배포 | CSR 우선 구성의 Client Component와 선택적 Server Component, standalone 출력·자체 호스팅 | [문서 1](https://nextjs.org/docs/app/getting-started/server-and-client-components), [문서 2](https://nextjs.org/docs/app/api-reference/config/next-config-js/output), [문서 3](https://nextjs.org/docs/app/guides/self-hosting) |
| C14 | 인증·브라우저 권한 | 인증 연동·세션 책임과 브라우저 폴더 접근 조건 | [joserfc JWT](https://jose.authlib.org/en/guide/jwt/), [joserfc JWE](https://jose.authlib.org/en/guide/jwe/), [Next.js 인증](https://nextjs.org/docs/app/guides/authentication), [브라우저 폴더 선택](https://developer.mozilla.org/en-US/docs/Web/API/Window/showDirectoryPicker) |
| C15 | 국립국어원 문장 부호 | 문장 종결, 열거, 쌍점, 빗금, 따옴표, 소괄호 및 날짜 표기의 기준 | [국립국어원 『문장 부호 해설』](https://www.korean.go.kr/front/etcData/etcDataView.do?etc_seq=431) |
| C16 | Responses API·Structured Outputs | 보고서 구조화 생성·검수 및 모델별 추론 설정 | [Responses API](https://developers.openai.com/api/docs/guides/responses), [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs), [모델 설정](https://developers.openai.com/api/docs/models/gpt-6-luna) |


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.19 | 2026-12-24 | PROD 회원 앱 OIDC 시험과 쓰기 제한 조건 명시 |
| 1.18 | 2026-12-24 | 회원·운영자 폼 검증, 회원 앱 연결·캐시, STT 실행 설정, 배포 이미지 계측, DEV 자동 배포·GPU·관측, PROD 권한과 I16~I18·M05 반영 |
| 1.17 | 2026-12-21 | 앱별 의존성, 인증과 PDF 처리, 선택 설치, 전사 큐, AWS 배포 경로 및 B10·B16·B39~41·C14 갱신 |
| 1.16 | 2026-12-18 | FE 가이드 실습 UI용 `driver.js` 1.14.0을 ADR-030에 따라 선정 |
| 1.15 | 2026-12-02 | DOCX 출력 양식 필드 매핑과 PDF 검증의 기술 적용 범위 명시 |
| 1.14 | 2026-11-30 | PDF 추출을 pdfplumber로 변경하고 pypdf를 출력 검증 테스트로 한정 |
| 1.13 | 2026-11-30 | 현재 채택 기술·버전과 Compose 구성을 반영하고 공식 버전 참조를 보강 |
| 1.12 | 2026-11-30 | ADR-001~005 및 모델 승인 시 전환 정책 반영; 기존 기술·버전 유지 |
| 1.11 R1 | 2026-11-30 | 직전 설계·R1 문서 편집 기준 |
