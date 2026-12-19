# 해줘 개발 백로그

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 3.6 |
| 갱신일 | 2026-12-19 |
| 책임 | BL 작업 묶음·담당 팀·3일 실행 계획·요구사항/이슈/인수 연결 |
| 기준 | [상세 기능 명세](feature-specification.md), [유스케이스](use-cases.md), [요구사항 추적](requirements-traceability.md), [AGENTS.md](AGENTS.md) |
| 상태 | 현행 설계 기준 |

---

GitHub Issues·Projects가 실제 상태·담당자·일정의 기준이다. 이 문서는 고정 BL 식별자와 작업·요구·인수 연결만 관리한다. 아래 계획은 팀별 작업 분해안이며 완료 판정이나 개인 배정이 아니다. 모든 구현·검증 증빙은 담당 이슈/PR/CI에 연결한다. [AGENTS](AGENTS.md), [요구사항 추적](requirements-traceability.md), [상세 명세](feature-specification.md).

## 작업 목록

| ID | 작업 | 담당 팀 | 계획 | 우선 |
|---|---|---|---|---|
| [BL-001](#bl-001) | 설계 기준선·문서/계약 동기화 | 기획/BE/FE | S1 | P0 |
| [BL-002](#bl-002) | 인증·세션·Google 동의 | BE/FE/보안 | S1 | P0 |
| [BL-003](#bl-003) | 통합 메인·역할 겸임·이력 | FE/BE | S2 | P0 |
| [BL-004](#bl-004) | 마이페이지·설정·기본값 | FE/BE | S2 | P0 |
| [BL-005](#bl-005) | 5단계 선택형 온보딩 | FE/기획 | S2 | P0 |
| [BL-006](#bl-006) | 공용 보고서 양식 4종 등록·버전별 생성 및 출력 | 기획/BE/FE | S1 | P0 |
| [BL-007](#bl-007) | 원클릭 업무 시작·입력 분기·설정 고정 | FE/BE | S2 | P0 |
| [BL-008](#bl-008) | Drive 자동 탐색·색인·실제 수집 | BE/FE/인프라 | S3 | P0 |
| [BL-009](#bl-009) | PC 승인 폴더·기기·브라우저 명령 | FE/BE | S3 | P0 |
| [BL-010](#bl-010) | 직접 업로드·형식 추출·용량/중복 관리 | BE/FE/보안 | S3 | P0 |
| [BL-011](#bl-011) | 원본 버전·중요 문서 변경 추적 | BE/FE | S4 | P0 |
| [BL-012](#bl-012) | 전체 입력 준비 게이트·실패 복구 | BE/FE | S3 | P0 |
| [BL-013](#bl-013) | 정기 보고·시간대·활성 슬롯·대기열 | BE/FE | S4 | P0 |
| [BL-014](#bl-014) | 녹음 5초 조각·오프라인 복구 | FE/BE | S3 | P0 |
| [BL-015](#bl-015) | STT·읽기 전용 근거·음성 압축 | BE/FE/인프라 | S4 | P0 |
| [BL-016](#bl-016) | 팀 단어집·팀 권한·버전 적용 | FE/BE | S4 | P0 |
| [BL-017](#bl-017) | 구조화 AI 초안·근거·후속 후보 | BE/FE | S4 | P0 |
| [BL-018](#bl-018) | AI 비용·한도·오류·재검수 | BE/인프라/보안 | S4 | P0 |
| [BL-019](#bl-019) | 보고서 직접 편집·5초 임시 저장·정식 버전 | FE/BE | S4 | P0 |
| [BL-020](#bl-020) | 독립 검토 요청·승인/반려·경합 | BE/FE | S5 | P0 |
| [BL-021](#bl-021) | 결재·참조 수동 필터·승인 PDF 고정 | BE/FE/보안 | S5 | P0 |
| [BL-022](#bl-022) | Gmail 승인본 실제 전달·결과 대조 | BE/FE/보안 | S5 | P0 |
| [BL-023](#bl-023) | 외부 승인본 저장·목적지 독립 복구 | BE/FE/인프라 | S5 | P0 |
| [BL-024](#bl-024) | 가입 시점 고정·수신 보고서·명시 확인 | FE/BE | S5 | P0 |
| [BL-025](#bl-025) | 증빙 활성화·규칙 A/B/C·독립 판정 | BE/FE/보안 | S6 | P0 |
| [BL-026](#bl-026) | 독립 요청·웹 마스코트 반복 알림 | FE/BE | S6 | P0 |
| [BL-027](#bl-027) | Slack·Discord 실제 다중 채널 연동 | BE/FE/인프라/보안 | S6 | P0 |
| [BL-028](#bl-028) | 전체 제외·부재·복귀 및 정정 | BE/FE | S6 | P0 |
| [BL-029](#bl-029) | 관리자 확인 현황·사실 검토·정정 | FE/BE/보안/기획 | S6 | P0 |
| [BL-030](#bl-030) | 백업 패키지·동일성·외부 재등록 | BE/FE/보안 | S4 | P0 |
| [BL-031](#bl-031) | 버전 조회·Diff·명시 내부 복원 | BE/FE | S5 | P0 |
| [BL-032](#bl-032) | 보존 만료·PDF/복구 경고·삭제 작업 | BE/FE/인프라 | S6 | P0 |
| [BL-033](#bl-033) | 삭제 범위 기억·연동 해제·탈퇴 | BE/FE/보안 | S6 | P0 |
| [BL-034](#bl-034) | 공통 API·스키마·DB 무결성·권한 | BE/FE/보안 | S1 | P0 |
| [BL-035](#bl-035) | 영속 Job·장애 재시작·안전 재시도 | BE/인프라 | S4 | P0 |
| [BL-036](#bl-036) | SSE 상태 동기화·계정/탭 격리 | FE/BE | S4 | P0 |
| [BL-037](#bl-037) | 코드 저장소 통합 실행·lock·CI 테스트 | BE/FE/인프라 | S1 | P0 |
| [BL-038](#bl-038) | AWS CPU·Kubernetes 배포·CI/CD·롤백 | 인프라/BE/FE | S2–S5 | P0 |
| [BL-039](#bl-039) | 관측·장애 대응·부하·재해 복구 | 인프라/BE | S5–S7 | P0 |
| [BL-040](#bl-040) | 보안 위협 모델·공격 시험·가드레일 | 보안/BE/FE/인프라 | S2–S7 | P0 |
| [BL-041](#bl-041) | 실제 외부 API·브라우저·AI 인수 및 최종평가 | 전 팀/QA | S7–S9 | P0 |
| [BL-042](#bl-042) | 실사용 출시 정책·인사평가/외부 데이터 정책 검토 | 기획/보안/운영 | S8–S9 | P0 (출시 전) |
| [BL-043](#bl-043) | 서비스 관리자 팀 관리·개인별 AI 사용량·서비스·개인 저장량과 팀 필터 | FE/BE/보안 | S2~S6 | P0 |
| [BL-044](#bl-044) | API 상한·비용·실제 운영 부하 2차 검토 | BE/인프라/보안 | S1~S4 | P0 |
| [BL-045](#bl-045) | 서비스 운영 상세 화면 및 공개 지원 확장 | FE/BE/인프라 | 후속 | P2 |
| [BL-046](#bl-046) | FE/BE 작업 지침·컨벤션 현행성 검토 | FE/BE | 후속, 2일 | P2 |
| [BL-047](#bl-047) | 문서 기밀 등급·정책 전파·승인·보안 재검증 | 기획/Docs/FE/BE/인프라/보안 | S6~S8 | P0 |

## 작업별 수용 기준 및 이슈 연결

<a id="bl-001"></a>
### BL-001 | 설계 기준선·문서/계약 동기화

**담당 팀:** 기획/BE/FE · **스프린트 계획:** S1 · **선행:** — · **우선:** P0

**목표:** 현행 요구사항과 설계·API·ERD·상태·테스트를 동기화한다.

**수용 기준:** 승인된 설계 원본을 고정 파일명으로 관리하고 변경 영향 계약 및 AT를 추적한다.

- [ ] `BL-001-T01` 최신 원본 확정·등록(1일).
- [ ] `BL-001-T02` 계약/요구사항 ID 교차 검증(1일).

**인수 연결:** AT-22 · **GitHub:** [FE #1](https://github.com/clockout-tf/haejwo-fe/issues/1), [FE #21](https://github.com/clockout-tf/haejwo-fe/issues/21), [BE #1](https://github.com/clockout-tf/haejwo-be/issues/1), [BE #2](https://github.com/clockout-tf/haejwo-be/issues/2), [BE #9](https://github.com/clockout-tf/haejwo-be/issues/9), [BE #10](https://github.com/clockout-tf/haejwo-be/issues/10)

<a id="bl-002"></a>
### BL-002 | 인증·세션·Google 동의

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S1 · **선행:** BL-001 · **우선:** P0

**목표:** 사용자는 Google 로그인과 필요한 Drive/Gmail 동의를 단일 흐름에서 선택한다. 로그인과 동의는 별도 상태이며 미사용 권한 강제 금지. 세션·계정 전환·권한 회수·재연결과 공개 개인정보처리방침을 제공한다.

**수용 기준:** state/nonce/PKCE 일회용 10분, OIDC 검증, 세션 24h 절대/2h 유휴, 쿠키 HttpOnly/Secure/SameSite=Lax, Origin/CSRF 검사. 로그아웃·계정 전환·회수 시 기존 세션/SSE/사용자 캐시 정리. 실제 사용자 활동만 유휴 연장. refresh token 암호화, 권한별 동의·만료·철회·갱신 구분. Google 테스트 계정 정상/거절/회수 재현.

- [ ] `BL-002-T01` 인증 계약 및 교차 탭 시험(1일).
- [ ] `BL-002-T02` 실제 Google 동의·갱신·철회 검증(2일).

**인수 연결:** AT-11, AT-20, AT-22, AT-35, AT-36 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [BE #4](https://github.com/clockout-tf/haejwo-be/issues/4), [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-003"></a>
### BL-003 | 통합 메인·역할 겸임·이력

**담당 팀:** FE/BE · **스프린트 계획:** S2 · **선행:** BL-002 · **우선:** P0

**목표:** 작성자·검토자가 같은 메인에서 새 업무/내 체크리스트/검토 대기/현재 기본값을 사용한다. 개인 소유, 업무별 역할과 이력 접근을 유지한다.

**수용 기준:** 배정된 검토만 표시, 없으면 빈 목록; 승인·반려 시 제외, 재요청 시 재표시; 내 업무 중에도 타인 검토 가능. 검토 상세에 최신 정식본·근거·수정 중·변경·공개 범위·승인/반려·복귀. 전체 업무/원본/보고서/버전/승인/발송 이력 접근. 미배정 직접 URL/API 거절.

PC·모바일에서 카드 크기 조절, 10종 테마, 날짜별 스티커·월별 낙서와 8종 마스코트 선택·비행을 제공한다. 새로고침 후 설정을 유지하고 카드 배치·달력 꾸미기는 같은 브라우저의 계정별로 구분한다. 마스코트가 조작을 가리지 않으며 동작 줄이기 설정을 따른다.

- [ ] `BL-003-T01` 역할별 실제 화면 E2E(1일).
- [ ] `BL-003-T02` 목록·권한·오류 보완(1일).
- [ ] `BL-003-T03` 프런트 개편 화면의 개인화·접근성과 실제 API 연동을 검증한다.

**인수 연결:** AT-11, AT-35 · **GitHub:** [FE #29](https://github.com/clockout-tf/haejwo-fe/issues/29), [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [BE #132](https://github.com/clockout-tf/haejwo-be/issues/132), [BE #136](https://github.com/clockout-tf/haejwo-be/issues/136)

<a id="bl-004"></a>
### BL-004 | 마이페이지·설정·기본값

**담당 팀:** FE/BE · **스프린트 계획:** S2 · **선행:** BL-002 · **우선:** P0

**목표:** 사용자는 계정/시간대/연동, 읽기·쓰기 폴더, 추적 문서, 양식·검토자·수신자, 일정/알림/부재, 버전 표시, 삭제 선택 및 가이드를 설정한다.

**수용 기준:** 설정 버전 충돌 시 최신 상태 재조회. 실행 시 스냅샷 고정, 변경은 다음 실행부터. 시간대 IANA 직접 선택, 브라우저/Google 국가 후보만 사용. 삭제 기본 항상 묻기. 알림·표시 설정 변경이 기존 승인/기한에 영향을 주지 않는다.

- [ ] `BL-004-T01` 설정 저장·충돌·계정 격리 검증(1일).
- [ ] `BL-004-T02` 접근성/재연결 UX 확인(1일).

**인수 연결:** AT-05, AT-09, AT-19, AT-20, AT-29, AT-31 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32)

<a id="bl-005"></a>
### BL-005 | 5단계 선택형 온보딩

**담당 팀:** FE/기획 · **스프린트 계획:** S2 · **선행:** BL-003 · **우선:** P0

**목표:** 최초 자동 안내 및 건너뛰기·다시 보기·이전/다음/원하는 단계 이동. 시작→입력→생성·검수→버전·승인→정기 보고·알림. 실제 업무와 체험 데이터 분리.

**수용 기준:** 신규 계정 가이드 자동 노출, 건너뛰기 후 즉시 업무 가능, 진행 저장 및 다시 보기. 샘플 안내/체험에서 실제 파일 수정·AI·승인·메일 호출이 발생하지 않는다.

메인 카드 사이에 첫 사용 가이드 안내를 추가하지 않으며 상단 버튼에서 가이드를 열고 종료·다시 볼 수 있다.

- [ ] `BL-005-T01` 가이드 동작·부수효과 테스트(1일).
- [ ] `BL-005-T02` 샘플 상호작용 수준 기획 확인/필요 시 보완(1일).

**인수 연결:** AT-21 · **GitHub:** [FE #12](https://github.com/clockout-tf/haejwo-fe/issues/12), [FE #20](https://github.com/clockout-tf/haejwo-fe/issues/20), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32)

<a id="bl-006"></a>
### BL-006 | 공용 보고서 양식 4종 등록·버전별 생성 및 출력

**담당 팀:** 기획/BE/FE · **스프린트 계획:** S1 · **선행:** BL-001 · **우선:** P0

**목표:** 주간보고서(개인), 정기보고서(제출), 회의록, 지출결의서의 제공 원본 8개를 기준으로 업무 시작 시 고정한 버전의 본문과 PDF를 생성한다. 진행 상태와 실행 증빙은 [BE #87](https://github.com/clockout-tf/haejwo-be/issues/87)에 기록한다.

**구현 확인:** 공용 양식 [BE PR #118](https://github.com/clockout-tf/haejwo-be/pull/118)·[#120](https://github.com/clockout-tf/haejwo-be/pull/120), 개인 양식 [#139](https://github.com/clockout-tf/haejwo-be/pull/139)가 dev에 병합됐다. 실제 S3·KMS와 원본 이관 검증은 [BE #130](https://github.com/clockout-tf/haejwo-be/issues/130)에서 진행한다.

**수용 기준:** 검증된 MD·DOCX 쌍만 활성화한다. 신규 버전 등록에 백엔드 재배포가 필요 없어야 한다. 이전 회차의 양식 ID 및 승인 PDF·해시는 보존한다. 일반·`flow_v2` 양식의 입력 역할 ID·표시명·안내·허용 형식/열·필수 여부는 작성자만 버전별로 정하며 실행자·일정은 변경할 수 없다. 계산 필수 의존성은 선택화할 수 없다. flow_v2 최초 초안 범위와 계산·원본 보호는 [BL-017](#bl-017) 및 AT-60을 따른다. 실제 S3 연동 결과와 격리 어댑터 시험을 구분한다.

- [ ] `BL-006-T01` Alembic으로 소유자 FK·소유 범위별 유일 제약과 자산 관계를 추가한다. 기존 공용 버전 ID가 유지되는지 확인한다. 운영 스크립트로 원본 8개를 등록해 해시를 대조하고 중복·동시 등록·부분 실패를 시험한다.
- [ ] `BL-006-T02` 4종의 JSON Schema·DOCX 필드와 반복 행을 대조한다. 주간 비고 보존, 지출 행·총액 서버 계산, 실제 생성 PDF와 정기 예약 회차를 검증한다.
- [ ] `BL-006-T03` S3 조회 실패·변조 시 차단, 공용 원본의 개인 만료·탈퇴·용량 산정 제외, 기존 선택 API·수신자별 미리보기·독립 승인·전달 회귀를 검증한다.
- [ ] `BL-006-T04` 시험용 다섯 번째 공용 양식을 등록한다. FE·BE 코드 변경 없이 목록·상세 조회, 즉시·예약 실행, PDF 출력까지 확인한다. 격리된 개인 소유 시험 데이터로 같은 키·버전의 소유자 간 공존과 타인 ID 직접 조회·선택 차단을 검증한다.

- [ ] `BL-006-T05` 개인 양식의 원본·매핑 검증, 소유권, 활성 상태 응답, 버전 고정, 공유 blob·소유자별 저장량 및 삭제·탈퇴 처리를 구현·검증한다. 원본 만료 회차의 재선택 안내, 사용자 동의에 따른 미실행 회차 양식만 갱신, 시작·갱신 경합과 기존 승인본 보존을 검증한다. [BE #134](https://github.com/clockout-tf/haejwo-be/issues/134)

**인수 연결:** AT-01, AT-08, AT-12, AT-30, AT-33, AT-35, AT-60, AT-64 · **GitHub:** [BE #87](https://github.com/clockout-tf/haejwo-be/issues/87), [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25), [Docs #26](https://github.com/clockout-tf/haejwo-docs/issues/26)

<a id="bl-007"></a>
### BL-007 | 원클릭 업무 시작·입력 분기·설정 고정

**담당 팀:** FE/BE · **스프린트 계획:** S2 · **선행:** BL-002,BL-004 · **우선:** P0

**목표:** 양식 선택 후 녹음/자동 수집/직접 입력 단독·병행을 지원. 원클릭은 시작 간소화이며 사람 승인·권한·선택 종료를 생략하지 않는다.

**수용 기준:** 녹음 단독·자료 단독·병행, Drive/PC 자동 수집, 직접 파일 및 권한 있는 회사 라이브러리 입력. 사용자가 직접/라이브러리 자료를 역할에 연결하고 자동 수집은 역할별 source·검색 조건을 고정한다. 회사 업무에서 개인 PC 출처는 owner가 회사를 지정한 경우에만 사용하며 안전한 별칭·지정 ID만 표시하고 기존 source/device 권한을 claim·결과 확정에서 재검사한다. 회사 default 미설정 자료는 L2 미확정으로 유지한다. 마이크는 녹음 시만. 시작 당시 양식/기간/출처/검색/검토자·수신자 후보/설정 버전 고정. 동일 시작 키 중복 금지, 진행·오류·재개 표시. 파일명과 역할명 일치 및 AI 임의 배정은 요구하지 않는다.

- [ ] `BL-007-T01` 입력 조합·스냅샷·중복 시작 시험(1–2일).
- [ ] `BL-007-T02` 회사별 개인 PC 출처의 지정·최소 공개·회사 등급 default·미확정 문서 결정과 membership/권한 경합을 AT-67 기준으로 구현·검증한다. legacy default 이관과 in-flight 명령 상태가 정해지기 전 자동 이관·재시도를 금지한다(2–3일).

**인수 연결:** AT-01, AT-05, AT-06, AT-35, AT-64, AT-65, AT-67 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #20](https://github.com/clockout-tf/haejwo-fe/issues/20), [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-008"></a>
### BL-008 | Drive 자동 탐색·색인·실제 수집

**담당 팀:** BE/FE/인프라 · **스프린트 계획:** S3 · **선행:** BL-002,BL-007 · **우선:** P0

**목표:** 승인한 Drive 폴더를 읽기 전용으로 탐색하고 Elasticsearch에 사용자별 허용 메타데이터를 임시 색인한다. 제목 후보와 실제 바이트/본문 확보를 분리한다.

**수용 기준:** 깊이 0~5, 숨김·시스템·외부 바로가기 제외; 기간·폴더·역할별 제목으로 검색. 매번 다운로드/공유 권한 재확인, Docs export 구분. 사용자 격리·회수/삭제 반영·색인만으로 접근 금지; 역할별 유효 후보 1개만 자동 연결하고 0건·모호 후보는 선택 요청. Google 실제 읽기와 색인 검증.

- [ ] `BL-008-T01` 실계정 Drive/검색 격리(1–2일).
- [ ] `BL-008-T02` 권한 회수·깊이·0건 시험(1일).

**인수 연결:** AT-01, AT-02, AT-03, AT-04, AT-06, AT-64 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23), [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-009"></a>
### BL-009 | PC 승인 폴더·기기·브라우저 명령

**담당 팀:** FE/BE · **스프린트 계획:** S3 · **선행:** BL-002,BL-007 · **우선:** P0

**목표:** Chrome/Edge 우선 HTTPS/localhost 환경에서 사용자가 승인한 일반 PC 폴더를 읽고 필요한 파일만 서버 제출한다. 입력 읽기와 출력 쓰기를 분리한다.

**수용 기준:** IndexedDB 핸들 계정·기기별 저장, 서버는 식별자만. 복수 폴더·권한 재검사·재승인 사용자 조작·깊이 제한. 미접속/미지원/철회/이동/실패 구분. 오프라인이면 가능한 출처를 먼저 수집하고 필수 PC 역할만 대기시켜 같은 Run에서 재접속 후 재개한다. 브라우저 종료 시 신규 수집/감시 불가이며 상주 앱 없음. 명령 claim/epoch/결과 대조로 지연 결과 차단.

- [ ] `BL-009-T01` 실제 Chrome/Edge 폴더 승인·복구 검증(2일).
- [ ] `BL-009-T02` 잘못된 기기·오래된 claim 시험(1일).

**인수 연결:** AT-01, AT-02, AT-04, AT-06, AT-14, AT-64, AT-65 · **GitHub:** [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [BE #20](https://github.com/clockout-tf/haejwo-be/issues/20), [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-010"></a>
### BL-010 | 직접 업로드·형식 추출·용량/중복 관리

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S3 · **선행:** BL-007 · **우선:** P0

**목표:** Docs export/DOCX 문단·표/텍스트 PDF/TXT와 권한 있는 회사 라이브러리 원본을 같은 확보·검증 경로로 처리. 직접 파일 입력은 외부 연동 없이 지원.

**수용 기준:** MIME/실제 파싱/빈 본문/손상/암호화/초과 구분. 20개/보고서, 50 MB/파일, 2 GiB/사용자 논리 참조. 50MB×독립 참조3=150MB, 재사용은 재계량 없음. 같은 Run의 SHA-256 동일 raw bytes는 계산에 1회만 포함하되 각 source·owner·권한·근거를 보존한다. 다른 바이트는 별도 자료/버전이다. 다른 파일의 겹친 업무 레코드는 고정 키·계산 규칙으로 중복 제거하고 모호하면 계산을 보류한다. SHA-256 물리 중복 제거 시 타인 존재 노출 금지, 동시 예약 원자 검사. OCR 사용자 기능 제외.

- [ ] `BL-010-T01` 형식별 표/한글/실패 fixture(1일).
- [ ] `BL-010-T02` 동시 quota·중복·권한 시험(1–2일).

PDF 추출은 [ADR-017](adr/ADR-017.md) 기준으로 문단·표·위치, 반복 문자열, 빈 셀·병합 범위와 페이지별 구조 불확실성을 검증한다. 선 없는 표·복잡한 중첩 표·회전·다단 문서와 스캔 PDF는 별도 검증이 필요하다. [BE PR #45](https://github.com/clockout-tf/haejwo-be/pull/45)의 PoC는 제공된 두 자료에 한정되며 인수 완료를 뜻하지 않는다.

**인수 연결:** AT-01, AT-03, AT-06, AT-64 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [BE #21](https://github.com/clockout-tf/haejwo-be/issues/21), [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-011"></a>
### BL-011 | 원본 버전·중요 문서 변경 추적

**담당 팀:** BE/FE · **스프린트 계획:** S4 · **선행:** BL-008,BL-009,BL-010 · **우선:** P0

**목표:** 사용한 원본의 버전과 출처를 보존. 지정 중요 문서는 Drive 60초·활성 PC 30초 목표 검사, AI 없이 변경만 확인하고 실제 변경분만 수집한다.

**수용 기준:** 같은 제목/동일 바이트/변경을 구분, 동일 재검사 중복 버전 없음. 변경 영향 보고서·항목 후보 안내; 사람 수정/필요 재검수만. 권한 철회/미접속/중간 변경 감지 불가 표시. 이전 승인본·발송 이력 불변.

- [ ] `BL-011-T01` 실제 Drive/PC 변경·회수 시나리오(2일).
- [ ] `BL-011-T02` 영향 연결·중복 시험(1일).

**인수 연결:** AT-03, AT-04, AT-17, AT-27 · **GitHub:** [FE #3](https://github.com/clockout-tf/haejwo-fe/issues/3), [BE #7](https://github.com/clockout-tf/haejwo-be/issues/7), [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22)

<a id="bl-012"></a>
### BL-012 | 전체 입력 준비 게이트·실패 복구

**담당 팀:** BE/FE · **스프린트 계획:** S3 · **선행:** BL-007,BL-010 · **우선:** P0

**목표:** 선택 종료와 자동 탐색/실제 선택 목록 확정 후 필수 역할의 유효 입력·서버 계산을 준비하고 모든 필수 조건이 충족된 경우에만 최초 생성·검수를 실행한다.

**수용 기준:** 필수 역할 누락·필수 입력 실패·전사 진행 중·선택 미종료면 같은 Run을 알림과 함께 대기시키고 사용자 보완 후 재개한다. 선택 역할 누락·실패는 표시 후 진행한다. 양식 역할이 없는 기존 계약은 기존 전체 비제외 선택 입력 gate를 유지한다. 모두 제외/무효면 차단한다. 검색 0건과 AI 근거 부족 후보를 구분한다. 전달 전용 첨부는 생성 게이트와 구분하되 승인 전 확보한다. 성공 단계 중복 없이 실행 잠금·effect_key로 최초 생성 1회.

- [ ] `BL-012-T01` 경쟁 조건·실패/제외/0건·녹음 조합 테스트(2일).
- [ ] `BL-012-T02` 오류·재개 UI 확인(1일).

**인수 연결:** AT-01, AT-06, AT-08, AT-64 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [BE #23](https://github.com/clockout-tf/haejwo-be/issues/23)

<a id="bl-013"></a>
### BL-013 | 정기 보고·시간대·활성 슬롯·대기열

**담당 팀:** BE/FE · **스프린트 계획:** S4 · **선행:** BL-007,BL-012 · **우선:** P0

**목표:** 권한 있는 활성 공용·개인·독립 팀·회사·회사 소속 팀의 일반/계산형 양식을 예약한다. 회차 snapshot에 schedule/template version·digest·scope·source·role mapping을 고정하고 자동 수집→준비→서버 계산→초안/최초 검수→사용자 수정·기존 완료/승인으로 진행한다.

**수용 기준:** IANA→UTC·기존 말일/공휴일/DST·기간 정책을 유지한다. 일정 변경은 신규 회차에 적용하며 기존 회차 snapshot은 무단 변경하지 않는다. 기존 명시 `apply_template_to_pending`만 미실행 회차 적용 경로로 유지한다. 필수 입력 누락은 같은 회차 대기·보완·재개, 선택 누락은 표시 후 진행한다. 예약 자동 녹음 0건. 원본/계산 변경은 통지하고 반영 선택 시 별도 버전·재검토하며 수정본을 덮어쓰지 않는다. 예약/수정 재개 공통 대기 순서, 기존 슬롯·발송/저장·취소 경계를 유지한다. Q4 경고 확인·기밀·독립 승인·최신 권한 재검사와 owner별 예산/실패·unknown 정책 회귀.

- [ ] `BL-013-T01` 시간대/DST/누락 회차 시험(1일).
- [ ] `BL-013-T02` 동시 슬롯/승인·재개/취소 시험(2일).

**인수 연결:** AT-05, AT-30, AT-65 · **GitHub:** [FE #20](https://github.com/clockout-tf/haejwo-fe/issues/20), [BE #31](https://github.com/clockout-tf/haejwo-be/issues/31)

<a id="bl-014"></a>
### BL-014 | 녹음 5초 조각·오프라인 복구

**담당 팀:** FE/BE · **스프린트 계획:** S3 · **선행:** BL-007 · **우선:** P0

**목표:** 개인·회의 모드에서 마이크 승인 후 5초 조각 로컬 임시 저장/서버 전송. 전송되지 않은 조각과 저장된 구간을 복구한다.

**수용 기준:** 120분/256 MiB와 실제 허용량 중 낮은 값, 80% 경고(설계 기본값) 및 안전 중단. 조각 ID/seq/hash 중복·누락 검사, 수신 ACK 후 로컬 정리. 단절 재전송, 브라우저 강제 종료 후 저장 구간 복구 및 누락 안내. 마이크 거절·무음·장치·전사 실패 구분, 외부 처리 안내. 녹음/STT는 보고서 근거이며 계산 필수 입력 역할을 대체하지 않는다. 일정은 녹음을 자동 시작하지 않는다. 종료 후 녹음 불가.

- [ ] `BL-014-T01` 브라우저 실제 녹음/권한/단절·강제종료(2일).
- [ ] `BL-014-T02` 상한·저장 부족·중복 시험(1일).

**인수 연결:** AT-01, AT-07, AT-64, AT-65 · **GitHub:** [FE #16](https://github.com/clockout-tf/haejwo-fe/issues/16), [BE #24](https://github.com/clockout-tf/haejwo-be/issues/24)

<a id="bl-015"></a>
### BL-015 | STT·읽기 전용 근거·음성 압축

**담당 팀:** BE/FE/인프라 · **스프린트 계획:** S4 · **선행:** BL-014 · **우선:** P0

**목표:** 전사 원문·자동 보정·발화 시간 구간을 분리해 읽기 전용 제공. 관련 자료·단어집 활용 및 불확실 핵심값 표시.

**수용 기준:** 전사 편집/화자 구분 금지; 보고서 이름/금액/날짜/담당자만 사람이 수정. 음성 전사는 근거 입력이며 필수 계산 역할을 만족시키지 않는다. 무손실 원천 FLAC 우선, 손실 Opus 원형 유지, 압축/복원 결과·저장량 기록. large-v3-turbo CPU INT8 기준, ADR 조건 미충족 시 small 검토. 실제 개인/회의 음성 품질·CPU·메모리·시간 측정.

- [ ] `BL-015-T01` 음성 표본·압축·구간 검증(1일).
- [ ] `BL-015-T02` CPU 모델 벤치마크(2일).

**인수 연결:** AT-07, AT-08, AT-34, AT-64 · **GitHub:** [FE #16](https://github.com/clockout-tf/haejwo-fe/issues/16), [BE #24](https://github.com/clockout-tf/haejwo-be/issues/24)

<a id="bl-016"></a>
### BL-016 | 팀 단어집·팀 권한·버전 적용

**담당 팀:** FE/BE · **스프린트 계획:** S4 · **선행:** BL-002,BL-015 · **우선:** P0

**목표:** 관리자가 배정 팀의 업계 용어/약어/고유명사/표준 표기/발음·별칭을 등록·수정·비활성화한다.

**수용 기준:** 팀 범위·관리자만 변경, 변경자/시각/버전 기록. 전사 작업에 버전 고정; 과거 전사/승인본 자동 수정 금지. 단어집 효과는 후속 측정이며 권한·연결은 MVP 인수.

- [ ] `BL-016-T01` 팀 격리·버전 충돌/적용 시험(1일).
- [ ] `BL-016-T02` 실제 STT 표본 비교(1일, 효과는 후속).

**인수 연결:** AT-34, AT-35 · **GitHub:** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19), [BE #24](https://github.com/clockout-tf/haejwo-be/issues/24)

<a id="bl-017"></a>
### BL-017 | 구조화 AI 초안·근거·후속 후보

**담당 팀:** BE/FE · **스프린트 계획:** S4 · **선행:** BL-006,BL-012,BL-015 · **우선:** P0

**목표:** 허용 본문·전사를 OpenAI에 전달해 양식 JSON 초안 및 최초 AI 검수를 생성. 입력/원본/추출/전사/양식/모델/프롬프트/단어집 버전 고정.

**수용 기준:** 업무 요약·결정·후속 업무·확인 필요, 안정적 항목 ID/근거 문단·페이지·표 셀·시간. 활성 공용·자사 `flow_v2` 양식의 편집 가능 작성 영역 전체를 개인·회사 업무에서 최초 초안 대상으로 삼고 기존 사용자 작성 전용 내용, 표·반복 행·사용자 정의 영역, 분석·계획을 포함한다. `declarative`·`domain` 계산값은 서버가 검증해 read-only facts와 근거로 제공하고, 근거 부족은 확인 후보로 둔다. 과거 형식만 참고. 후보/불확실 값 허용하되 UUID·날짜·사실 지어내지 않음. 계산값·수식·고정 원본·승인·서명·검토 이력을 변경하지 않는다. 승인 필수값은 사람 확정, 선택값 강제 금지. 문서 프롬프트 인젝션으로 권한/승인/수신자 변경 금지. 생성 성공 후 재생성 금지. 최초 생성 후 사용자 직접 편집만 허용하고 검수·재검수는 본문을 덮어쓰지 않는다.

- [ ] `BL-017-T01` 구조화 스키마/후속 후보·근거 검증(1일).
- [ ] `BL-017-T02` 실제 OpenAI 호출·정상/악성 문서 회귀(2일).

**인수 연결:** AT-01, AT-06, AT-08, AT-60, AT-64, AT-65 · **GitHub:** [Docs #26](https://github.com/clockout-tf/haejwo-docs/issues/26), [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17), [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25), [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-018"></a>
### BL-018 | AI 비용·한도·오류·재검수

**담당 팀:** BE/인프라/보안 · **스프린트 계획:** S4 · **선행:** BL-017 · **우선:** P0

**목표:** AI 실패를 업무 상태에 반영하고 정해진 비용/컨텍스트 내에서 생성/검수한다. 검수는 중복·누락·모순·불확실 후보와 근거만 반환하고 본문을 덮어쓰지 않는다.

**수용 기준:** 설계 한도: 64k 입력/8k 출력 및 제공자 실제 제한 중 엄격한 값, Job별 모든 시도·복구 합 USD 0.30, 사용자 동시 LLM 1개. 개인 owner 비용은 개인 예산, 회사 및 회사 소속 팀 owner 비용은 해당 회사 UTC 일간·월간 공용 예산에 한 번만 귀속한다. 각 생성·최초 검수·재검수 호출 직전 확정 실비와 예약·unknown을 포함해 원자 검사·예약하고 실제 토큰·검증 단가로 한 번 정산한다. 확인된 미호출만 해제하고 unknown은 대조 전 유지한다. `AI_POLICY_BLOCKED`, `AI_PROVIDER_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_CONFIG_UNAVAILABLE`, `COMPANY_AI_BUDGET_EXCEEDED`를 구분한다. 금액은 운영 설정이며 회사 전체 집계만 제공하고 팀·직원별 비용 분배는 하지 않는다. 예약/실사용/불명 비용 구분, 미확인 0 금지. 모델·단가 미검증 시 호출 보류. BM25 축소와 핵심 근거 누락 시 전체 유효 본문 fallback; 조용한 누락 금지. 인증/요청 제한/시간초과/파싱/검수 실패 구분. SDK 숨은 재시도 금지.

- [ ] `BL-018-T01` 예산·동시성·응답 유실/스키마 오류 시험(2일).
- [ ] `BL-018-T02` 실제 단가·품질 보고(1일).

**인수 연결:** AT-08, AT-22, AT-59, AT-60 · **GitHub:** [Docs #26](https://github.com/clockout-tf/haejwo-docs/issues/26), [BE #259](https://github.com/clockout-tf/haejwo-be/issues/259), [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17), [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25), [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-019"></a>
### BL-019 | 보고서 직접 편집·5초 임시 저장·정식 버전

**담당 팀:** FE/BE · **스프린트 계획:** S4 · **선행:** BL-017 · **우선:** P0

**목표:** 작성자는 보고서만 직접 수정하고 정식 확정. 임시 저장과 정식 JSON 버전은 별개, AI 재검수만 허용한다.

**수용 기준:** 5초 autosave·성공/실패, expected_draft_version 충돌 방지. 최초 생성/확정/실제 제목/수신·첨부 등 승인 대상 변경 시 새 정식 버전. 변경자·시각·근거/이력 기록, 메모 선택. 숫자형 기본; 문자형 최 반복/최 x N 축약 및 신규 출력 파일명 적용. 표시 변경 시 기존 UUID/번호/제목/본문/승인/권한/고정 바이트 불변.

- [ ] `BL-019-T01` 편집/충돌/버전 표시 및 파일명 테스트(2일).
- [ ] `BL-019-T02` 재검수·이력 검증(1일).

**인수 연결:** AT-09, AT-10, AT-27 · **GitHub:** [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17), [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22), [BE #28](https://github.com/clockout-tf/haejwo-be/issues/28)

<a id="bl-020"></a>
### BL-020 | 독립 검토 요청·승인/반려·경합

**담당 팀:** BE/FE · **스프린트 계획:** S5 · **선행:** BL-019,BL-021 · **우선:** P0

**목표:** 가입 독립 검토자 1명(1/1)이 검토 요청의 고정된 최신 버전과 허용 근거·출력·첨부를 확인해 승인/반려한다.

**수용 기준:** 반려 항목·비어 있지 않은 사유 및 재요청. 자기 승인·오래된 버전·미확정 변경·필수값·첨부 미확보 차단. 수정 신호 10초 갱신/30초 만료; 수정 선행 차단, 승인 선행이면 수정·관련 AI 중단/계속·중단 선택. 계속 슬롯 재확보/대기, 기존 유효 승인 발송 유지. 승인 자체 버전 불변, 승인/후속 Job/슬롯 해제 같은 TX.

- [ ] `BL-020-T01` 동시 편집/승인·반려/재검토 E2E(2일).
- [ ] `BL-020-T02` 트랜잭션·권한 검증(1일).

**인수 연결:** AT-10, AT-11, AT-12, AT-30, AT-35 · **GitHub:** [FE #17](https://github.com/clockout-tf/haejwo-fe/issues/17), [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [FE #74](https://github.com/clockout-tf/haejwo-fe/issues/74), [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27), [BE #28](https://github.com/clockout-tf/haejwo-be/issues/28), [BE #201](https://github.com/clockout-tf/haejwo-be/issues/201), [Docs #10](https://github.com/clockout-tf/haejwo-docs/issues/10)

<a id="bl-021"></a>
### BL-021 | 결재·참조 수동 필터·승인 PDF 고정

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S5 · **선행:** BL-019 · **우선:** P0

**목표:** 작성자가 결재/To/CC와 대상별 공개 항목/후속 업무/담당자/기한/근거/첨부를 수동 선택·미리보기. 기본 비공개, 결재 라인 기본 비공개. 서버가 필터링한 출력물을 검토 요청 때 고정한다.

**수용 기준:** 동일 공개 범위와 수신자 목록 공개 범위가 같을 때만 MIME 공유. 숨김정보 API/PDF 텍스트·메타·파일명/검색/캐시/링크 누출 금지. 참조자 승인 불가. 모든 PDF 우측 하단 인증 작성자 워터마크, A4/한글·표·페이지 나눔. 검토·승인·실발송 출력 SHA-256 동일; 구성 변경 재승인.

- [ ] `BL-021-T01` 대상별 PDF/첨부·해시 검증(1–2일).
- [ ] `BL-021-T02` 필터 우회/한글 레이아웃 회귀(1일).

**인수 연결:** AT-11, AT-12, AT-23, AT-24 · **GitHub:** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [BE #26](https://github.com/clockout-tf/haejwo-be/issues/26), [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27)

<a id="bl-022"></a>
### BL-022 | Gmail 승인본 실제 전달·결과 대조

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S5 · **선행:** BL-020,BL-021,BL-002 · **우선:** P0

**목표:** 업무 연동 Gmail 계정으로 고정 승인 PDF와 허용 첨부 실제 발송. 메일 초안/발송 접수/도착/열람/명시 확인을 구분한다.

**수용 기준:** 승인 ID/수신·첨부/권한/만료/해시/기존 결과 재검사. 첨부 합 20 MB, 최근24h 100통 및 MIME/provider 한도. 수신자별 메시지/접수 ID·결과·시간, 확정 일시 실패만 재시도; 불명 자동 재발송 금지. 새 버전 작업으로 기존 유효 승인 발송 취소 금지. 삭제/회수/만료 시 신규 발송 차단. gmail.send만 사용, 메일함 읽기 금지.

- [ ] `BL-022-T01` 실계정 발송→수신함 PDF/첨부 검증(1일).
- [ ] `BL-022-T02` 실패·불명·부분 접수·회수 회귀(2일).

**인수 연결:** AT-12, AT-13, AT-23, AT-24 · **GitHub:** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5), [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27), [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-023"></a>
### BL-023 | 외부 승인본 저장·목적지 독립 복구

**담당 팀:** BE/FE/인프라 · **스프린트 계획:** S5 · **선행:** BL-020,BL-009,BL-030 · **우선:** P0

**목표:** 별도 쓰기 승인 Drive/PC 폴더에 승인본 PDF·JSON·서명 manifest 저장. 입력 폴더 읽기 전용, 저장 동의 거절은 업무/발송 차단 아님.

**수용 기준:** 목적지/구성 파일별 대기·성공·실패·미승인·불명확 분리, 발송과 독립. 성공 항목 반복 금지, ID/해시 대조 후 복구. 활성 PC 쓰기·미접속 안내, Drive 제한적 drive.file. 미승인/이전 버전 수동 백업.

- [ ] `BL-023-T01` 실제 Drive/PC 쓰기 및 권한/해시 시험(2일).
- [ ] `BL-023-T02` 저장/발송 상호 부분 실패 시험(1일).

**인수 연결:** AT-14, AT-16, AT-22 · **GitHub:** [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5), [BE #20](https://github.com/clockout-tf/haejwo-be/issues/20), [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35)

<a id="bl-024"></a>
### BL-024 | 가입 시점 고정·수신 보고서·명시 확인

**담당 팀:** FE/BE · **스프린트 계획:** S5 · **선행:** BL-022 · **우선:** P0

**목표:** 전달 당시 가입한 인증 수신자에게만 해당 승인본/허용 첨부 조회 및 명시 수신 확인을 제공. 미가입자는 이메일만 받고 이후 가입해도 소급 연결 금지.

**수용 기준:** 발송 시도 직전 가입 자격 고정·실제 접수와 연결. 열람과 명시 수신 확인 분리, 본인만 확인, 다른 수신자의 보고서/첨부 접근 금지. 가입 이후 전달 건부터 가능. 후속 담당/독립 판정자/보고서 결재자는 유효 가입자만 지정.

- [ ] `BL-024-T01` 가입 전후·본인/타인 접근·명시 확인 E2E(1–2일).

**인수 연결:** AT-11, AT-18, AT-35, AT-36 · **GitHub:** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27)

<a id="bl-025"></a>
### BL-025 | 증빙 활성화·규칙 A/B/C·독립 판정

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S6 · **선행:** BL-020,BL-022,BL-024 · **우선:** P0

**목표:** 핵심 대상 Gmail 접수 후 후속 조치의 전달·송신·수신 조건을 관리한다. 실제 업무 수행/품질 보증 아님. 증빙은 링크·설명·필수값·인증된 시스템 이벤트만 사용.

**수용 기준:** 결재자/후속 담당자 메시지 중 1개 이상 접수; 둘 다 이메일 대상 없으면 고정 일반 필수 수신 대상 접수. 참조자만 성공/불명확이면 대기; 참조 실패가 활성/충족 증빙 취소 금지. A: 배정 담당·업무·승인 버전·필수값/링크/설명 검증. B: 지정 대상·버전·해줘 Gmail 실제 접수 기록. C: 당시 가입 수신자 본인 명시 확인·전달 건/버전/접수 검사. 외부 링크·일반 알림 확인은 B/C 아님. 독립 가입 검토자 수동 판정/자기 금지, 대기·검토중·충족·미충족·미검증 및 근거·시각/주체. 중복 이벤트 금지, 파일 원본/임시 업로드·다운로드·AI 판정·범용 규칙 엔진 제외.

- [ ] `BL-025-T01` A/B/C·활성화·미가입·중복/자기판정 테스트(2일).
- [ ] `BL-025-T02` 링크/값 제한 및 SSRF 검증(1일).

**인수 연결:** AT-18, AT-35, AT-36 · **GitHub:** [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [BE #27](https://github.com/clockout-tf/haejwo-be/issues/27)

<a id="bl-026"></a>
### BL-026 | 독립 요청·웹 마스코트 반복 알림

**담당 팀:** FE/BE · **스프린트 계획:** S6 · **선행:** BL-020,BL-024,BL-025 · **우선:** P0

**목표:** 검토/반려 수정/수신 확인/증빙/입력복구/백업/삭제 요청마다 종료 조건을 별도 유지. 웹 마스코트·경고·허용 알림음을 제공한다.

**수용 기준:** 일반 확인·닫기·음소거·단순 열람과 업무 완료 분리. 일반 명시 확인 후에도 반복. 수신자 본인 기본30분/5~120분, 업무별 자기 간격. 제외>부재>임박>개인 업무>기본. 임박 10~5분 60초, 5~3분30초, 3~1분15초, 1분~30초8초, 마지막30초4초. 삭제 임박→가까운 마감→일반 한 경고; 완료 시 소리/표시/예약 종료. 활성 웹앱 기준, 재접속 및 다중 탭 대표권·접근성/자동 재생 제한. 이미지 실패 시 본문 유지.

- [ ] `BL-026-T01` 가상 시계 경계·대표탭/재연결/종료(2일).
- [ ] `BL-026-T02` 마스코트·음향 접근성 시험(1일).

**인수 연결:** AT-19, AT-25, AT-26, AT-28, AT-29 · **GitHub:** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19), [BE #29](https://github.com/clockout-tf/haejwo-be/issues/29), [BE #30](https://github.com/clockout-tf/haejwo-be/issues/30)

<a id="bl-027"></a>
### BL-027 | Slack·Discord 실제 다중 채널 연동

**담당 팀:** BE/FE/인프라/보안 · **스프린트 계획:** S6 · **선행:** BL-026,BL-002 · **우선:** P0

**목표:** 승인된 비공개 Slack/Discord 목적지에 같은 요청의 최소 정보·인증 링크·공개 HTTPS 마스코트 이미지 발행. 추가 채널은 검증된 어댑터로만 활성화.

**수용 기준:** 인증/허용 목적지 검증, 미연결/거절 미발송. 채널별 독립 결과, 실패 채널만 복구, unknown 자동 재전송 금지. 최소 5분/시간당 12회/제공자 한도. 외부 콜백/열람 확인 금지, 해줘 인증 링크에서 명시 확인. 이미지 오류 시 텍스트·링크 유지. 완료/제외/부재 시 예약 취소 또는 전송 직전 차단.

- [ ] `BL-027-T01` 실제 Slack/Discord 비공개 목적지 인증·발송(2일).
- [ ] `BL-027-T02` rate/이미지 실패/회수(1일).

**인수 연결:** AT-19, AT-25, AT-26 · **GitHub:** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19), [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5), [BE #30](https://github.com/clockout-tf/haejwo-be/issues/30)

<a id="bl-028"></a>
### BL-028 | 전체 제외·부재·복귀 및 정정

**담당 팀:** BE/FE · **스프린트 계획:** S6 · **선행:** BL-026 · **우선:** P0

**목표:** 관리자는 명시 지정 사용자 전체 채널 제외, 사용자는 정상/휴가/연차/월차/반차 시간 구간을 설정한다. 정책은 업무/권한/마감/보존과 독립.

**수용 기준:** 제외 최우선, 예약/발행/음향/집계 모두 제외, Gmail 보고서 전달 별개. 유효 부재 구간 및 종일/DST·겹침 합집합; 복귀/해제 시 새 확인 기회. 소급 정정 변경자/시각/근거·재집계. 민감 휴가 사유 미수집. 마감/90일 불변.

- [ ] `BL-028-T01` 부재/반차/겹침/재시도 직전 정책·복귀 시험(1–2일).

**인수 연결:** AT-28, AT-29, AT-32 · **GitHub:** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19), [BE #29](https://github.com/clockout-tf/haejwo-be/issues/29), [BE #30](https://github.com/clockout-tf/haejwo-be/issues/30)

<a id="bl-029"></a>
### BL-029 | 관리자 확인 현황·사실 검토·정정

**담당 팀:** FE/BE/보안/기획 · **스프린트 계획:** S6 · **선행:** BL-028 · **우선:** P0

**목표:** 관리자가 배정 팀 내 요청·사용자별 확인/미확인/전송 실패/확인 불가/제외/완료를 조회하고 사실을 정정한다. 사용자는 본인 기록 및 정정 요청 가능.

**수용 기준:** 요청 ID+대상 1건 집계, 채널/반복은 별개. 명시 기한 또는 최초 확인 가능 시각+24h. 발송 성공만으로 확인 기회 확정 금지. 확인 기회 없음·접근성·부재·제외·실패 제외. 타 팀/일반 타인 접근 차단. 태만·업무 미수행 추정, 점수/감점/순위/자동 인사조치 금지. 식별 기록 90일.

- [ ] `BL-029-T01` 팀 권한/집계/정정 E2E(2일).
- [ ] `BL-029-T02` 전체 데이터 페이지/누락/사실 검토 UX 확인(1일).

**인수 연결:** AT-26, AT-32 · **GitHub:** [FE #19](https://github.com/clockout-tf/haejwo-fe/issues/19), [BE #29](https://github.com/clockout-tf/haejwo-be/issues/29)

<a id="bl-030"></a>
### BL-030 | 백업 패키지·동일성·외부 재등록

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S4 · **선행:** BL-019 · **우선:** P0

**목표:** PDF 존재, 개별 바이트 SHA-256 일치, PDF+JSON+서명 manifest 패키지 확보, 복원 가능을 별도 상태로 관리한다.

**수용 기준:** manifest 문서/버전 ID·번호·부모·생성 시각·해시·형식, 서명·필수 파일·권한 검증. PDF만으로 복원 가능 판정 금지. v5 재등록 관계/번호 유지·새 보존기간, 확인된 최대+1. 삭제된 최대번호 모르면 UUID 구분, 동일 번호 다른 UUID 충돌 표시 및 선택 새 버전. 없는 이력/승인/권한 재생성 금지. 복구용 백업은 비공개·암호화된 서비스 S3에 임시 객체를 쓸 수 있으며, 허용된 내부 S3 임시 저장을 이유로 백업을 거부하거나 실패 처리하지 않는다. 임시 객체는 사용자 접근·다운로드·공유 URL을 제공하지 않고 원본 기밀·접근 제한을 유지한다. 시작 시 권한·정책을 검사하고 최종 DB 확정 직전 원본·상속 원본·파생 자료의 최신 정책과 권한을 공통 잠금으로 재검증한다. 네트워크 호출 중 장시간 DB 잠금을 유지하지 않는다. 재검증 실패·권한 회수·정책 변경 시 패키지 및 사용자 접근 가능 참조 0건, 정리 예약 및 삭제 실패 재처리를 보장한다. 외부 저장 차단 시 외부 호출 0건이며 Drive·다운로드·이메일 정책은 완화하지 않는다.

- [ ] `BL-030-T01` 패키지 서명·누락·조작·권한·충돌 시험(2일).
- [ ] `BL-030-T02` 재등록 및 외부 복원(1일).
- [ ] `BL-030-T03` AT-62 정책·권한 경합, 외부 호출 0건, 참조 0건·삭제 재처리 회귀; 전체 회귀·필수 CI 통과 뒤 BE PR #271 Ready 전환(3일).

**인수 연결:** AT-14, AT-15, AT-16, AT-33, AT-62 · **GitHub:** [FE #3](https://github.com/clockout-tf/haejwo-fe/issues/3), [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [BE #19](https://github.com/clockout-tf/haejwo-be/issues/19), [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22), [BE PR #271](https://github.com/clockout-tf/haejwo-be/pull/271)

<a id="bl-031"></a>
### BL-031 | 버전 조회·Diff·명시 내부 복원

**담당 팀:** BE/FE · **스프린트 계획:** S5 · **선행:** BL-019,BL-011 · **우선:** P0

**목표:** 보고서와 확보 원본의 이력·비교·다운로드·내부 복원 제공. 외부 원본은 읽기 전용 유지.

**수용 기준:** 안정 항목 ID 및 문장/줄 fallback, 순서·숫자·기호·의미 공백 추가/삭제/수정. 원본 문단/표셀, 추출 실패 시 해시·크기·시각과 이유. 둘 다 권한·존재 검증. 최신본 만료 자동 승격 금지, 명시 복원은 새 정식 버전/슬롯/재검토·승인. 이전 승인 불변.

- [ ] `BL-031-T01` 문장/표/숫자/순서/권한 fixture(1일).
- [ ] `BL-031-T02` 최신 만료·복원·재승인 회귀(2일).

**인수 연결:** AT-09, AT-16, AT-17, AT-27 · **GitHub:** [FE #3](https://github.com/clockout-tf/haejwo-fe/issues/3), [BE #22](https://github.com/clockout-tf/haejwo-be/issues/22)

<a id="bl-032"></a>
### BL-032 | 보존 만료·PDF/복구 경고·삭제 작업

**담당 팀:** BE/FE/인프라 · **스프린트 계획:** S6 · **선행:** BL-030,BL-026 · **우선:** P0

**목표:** 각 서버 업무 데이터·버전 최초 UTC 저장+90×24h 접근 차단/삭제. 임시본 마지막 저장+24h 및 최초+90일 상한. 비식별 최소 감사 180일. 팀 데이터는 별도 `team_purge_tasks`로 계정 삭제와 독립 정리한다.

**수용 기준:** 상위 만료에도 유효 하위 보존 및 최소 관계 행만 유지, 마지막 참조 종료 후 제거. 논리 참조별 접근/기한, 물리 참조 0 후 바이트 삭제. 7/3/1일·10분 경고, 두 저장소 확인 후 부재/미확인 구분. 검증 PDF는 PDF 경고만 종료; 복구 패키지 확보 또는 버전별 PDF 단독 보존+예정 삭제 수용 시 복구 경고 종료(즉시 삭제 아님). 무응답에도 기한 불변. 늦은 결과 재노출 차단, 삭제 실패 재처리/사고 기록. 팀 삭제 작업은 기한·실행권·재시도·완료 상태를 유지하고 다른 사용자의 개인 저장량을 보존한다.

- [ ] `BL-032-T01` 시계 이동·최소 관계·다중 참조·경고 테스트(2일).
- [ ] `BL-032-T02` 저장소별 물리 정리/늦은 결과(1일).
- [ ] `BL-032-T03` 팀 삭제 Worker·사용량 귀속 정리·계정 삭제 뒤 재시도(3일).

**인수 연결:** AT-15, AT-17, AT-20, AT-33, AT-39, AT-40 · **GitHub:** [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [FE #18](https://github.com/clockout-tf/haejwo-fe/issues/18), [BE #3](https://github.com/clockout-tf/haejwo-be/issues/3), [BE #19](https://github.com/clockout-tf/haejwo-be/issues/19)

<a id="bl-033"></a>
### BL-033 | 삭제 범위 기억·연동 해제·탈퇴

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S6 · **선행:** BL-002,BL-032 · **우선:** P0

**목표:** 연동 해제/원본 명시 삭제/자동 만료/탈퇴를 분리. 원본만 또는 파생 포함 삭제 및 기본값 기억, 항상 영향 조회와 명시 확인. 마지막 관리자 탈퇴에는 팀별 백업·삭제 시점 선택을 제공한다.

**수용 기준:** 영향받은 보고서/버전·승인/발송/잔존 인용·변경된 범위 재검사. 원본만 삭제 시 독립 유효 승인본 유지, 첨부/근거 우회 금지·새 발송 차단, 필요한 검토만 재확보. 계정/토큰/공유/색인/캐시/큐/브라우저 정리, 미접속 기기 다음 접속 정리. 탈퇴자 개인 소유·관련 사본만 제거, 타인 독립 소유 유지·이관 금지. 마지막 관리자는 탈퇴를 막지 않고 팀 접근 즉시 차단·팀 삭제 작업 등록을 계정 삭제와 같은 TX에서 확정한다. 백업 실패·건너뛰기는 탈퇴를 막지 않는다. 외부 사본 임의 회수 없음.

- [ ] `BL-033-T01` 삭제 영향·범위 변경·탈퇴 교차 사용자(2일).
- [ ] `BL-033-T02` 실제 토큰 회수·브라우저 정리(1일).
- [ ] `BL-033-T03` 마지막 관리자 팀별 백업/보존 선택·revision 경합 검증(3일).

**인수 연결:** AT-11, AT-17, AT-20, AT-31, AT-33, AT-38, AT-39 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #15](https://github.com/clockout-tf/haejwo-fe/issues/15), [BE #3](https://github.com/clockout-tf/haejwo-be/issues/3), [BE #4](https://github.com/clockout-tf/haejwo-be/issues/4), [BE #19](https://github.com/clockout-tf/haejwo-be/issues/19)

<a id="bl-034"></a>
### BL-034 | 공통 API·스키마·DB 무결성·권한

**담당 팀:** BE/FE/보안 · **스프린트 계획:** S1 · **선행:** BL-001 · **우선:** P0

**목표:** FastAPI가 업무별 권한·상태·버전 기준. PostgreSQL 기준 저장소, S3 바이트, Elasticsearch 메타데이터, Redis 전달만. OpenAPI 동일 출처 계약과 기존 11개 업무 모듈과 서비스 운영 모듈의 공개 기능 경계를 유지.

**수용 기준:** 전체 operationId/DTO/오류/권한·UC 대비. 성공 envelope/request_id/server_time, 202는 접수, 401/403/404 구분; Idempotency-Key 1~128자/내용 충돌 409, expected revision/draft/settings version. 민감 no-store. UUID/UTC/IANA, FK/UQ/CHECK/보존 및 migration 신규/업그레이드 테스트. 다른 모듈 private ORM 직접 접근 금지; 승인/Job/슬롯 TX, 외부 호출 TX 밖.

- [ ] `BL-034-T01` OpenAPI 대조·마이그레이션 회귀(1–2일).
- [ ] `BL-034-T02` 인가·멱등·경합 테스트(1일).

**인수 연결:** AT-03, AT-08, AT-10, AT-11, AT-12, AT-22, AT-23, AT-35 · **GitHub:** [FE #1](https://github.com/clockout-tf/haejwo-fe/issues/1), [FE #4](https://github.com/clockout-tf/haejwo-fe/issues/4), [FE #21](https://github.com/clockout-tf/haejwo-fe/issues/21), [BE #1](https://github.com/clockout-tf/haejwo-be/issues/1), [BE #2](https://github.com/clockout-tf/haejwo-be/issues/2), [BE #9](https://github.com/clockout-tf/haejwo-be/issues/9), [BE #10](https://github.com/clockout-tf/haejwo-be/issues/10), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32)

<a id="bl-035"></a>
### BL-035 | 영속 Job·장애 재시작·안전 재시도

**담당 팀:** BE/인프라 · **스프린트 계획:** S4 · **선행:** BL-034 · **우선:** P0

**목표:** Celery Beat/Worker + Redis Job ID 전달, DB Job·시도·lease/epoch가 기준. 장애 후 실패 지점만 복구.

**수용 기준:** 외부 효과 전 기록, 이전 epoch 결과 거절, 만료/권한 재검사. 일시 오류 최초 포함3회 5/15초+jitter·Retry-After 우선; 확정 권한/입력 오류 즉시 해결. 성공 반복 금지, unknown 접수 불명 자동 재실행 금지. 허용 ID/조회권한으로 30초/2분/10분 대조 최대3회, 없으면 운영 확인. 프로세스 kill/Redis 장애/DB 재시작 및 외부 효과 경합 시험.

- [ ] `BL-035-T01` lease/중복/실패 주입 시험(2일).
- [ ] `BL-035-T02` 실제 복구 기록(1일).

**인수 연결:** AT-05, AT-06, AT-13, AT-14, AT-22, AT-30, AT-33 · **GitHub:** [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22), [BE #5](https://github.com/clockout-tf/haejwo-be/issues/5), [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6), [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34)

<a id="bl-036"></a>
### BL-036 | SSE 상태 동기화·계정/탭 격리

**담당 팀:** FE/BE · **스프린트 계획:** S4 · **선행:** BL-034 · **우선:** P0

**목표:** 서버 확정 state_version을 SSE로 받아 REST 재조회, UI 역행/계정 캐시 누출/중복음 방지.

**수용 기준:** SSE 2초 DB 확인, 15초 heartbeat; 재연결 /sync, Last-Event-ID 영구 이력 아님. 낮은/중복 번호·지연 응답 무시. BroadcastChannel 상태 번호/대표권 공유, IndexedDB 계정/기기 대표권 6초/2초 갱신/1초 획득 검사. 사용자 UUID별로 전체 인스턴스를 합쳐 동시 연결 최대 3개, 입장 요청 분당 10개·burst 5개. Redis lease TTL 60초·15초 갱신, 30분 최대 연결 시간, 송신 정체 30초 종료. 제한 초과 429는 Retry-After 정수 초, Redis 입장 저장소 장애는 503. EventSource 오류 시 닫고 /sync로 동기화; 로그아웃/회수/숨김 탭 중단, 캐시 격리; SSE가 유휴 세션 연장 금지.

- [ ] `BL-036-T01` 다중 탭 계정 전환, BroadcastChannel 상태 번호·대표권 공유와 IndexedDB 대표권 획득·갱신, SSE 단절·지연 이벤트와 연결·요청 상한, Redis 장애 복구 검증(1–2일).

**인수 연결:** AT-19, AT-22, AT-35 · **GitHub:** [FE #14](https://github.com/clockout-tf/haejwo-fe/issues/14), [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32), [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34), [BE #112](https://github.com/clockout-tf/haejwo-be/issues/112)

<a id="bl-037"></a>
### BL-037 | 코드 저장소 통합 실행·lock·CI 테스트

**담당 팀:** BE/FE/인프라 · **스프린트 계획:** S1 · **선행:** BL-001 · **우선:** P0

**목표:** 각 코드 저장소의 실행 방법과 기존 Compose를 활용해 통합 실행 및 CI 테스트를 재현한다. 별도 로컬 테스트 저장소는 전제하지 않는다.

**수용 기준:** 정확한 커밋·lock·환경 및 설치 버전, 테스트 목록/실행 명령·결과·로그·실패/skip 기록. 가상 환경에 실제 비밀 금지. 격리 E2E와 smoke 실행, lint/typecheck/build, pytest, schema upgrade/recovery 검사. CI에서 재현 가능한 테스트 및 결과 artifact.

- [ ] `BL-037-T01` 격리 Compose 실행·smoke/FE E2E/pytest(2일).
- [ ] `BL-037-T02` 결과 등록 및 CI 파이프라인 연결(1일).

**인수 연결:** AT-22 · **GitHub:** [FE #2](https://github.com/clockout-tf/haejwo-fe/issues/2), [FE #21](https://github.com/clockout-tf/haejwo-fe/issues/21), [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22), [BE #17](https://github.com/clockout-tf/haejwo-be/issues/17), [BE #18](https://github.com/clockout-tf/haejwo-be/issues/18), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32), [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34)

<a id="bl-038"></a>
### BL-038 | AWS CPU·Kubernetes 배포·CI/CD·롤백

**담당 팀:** 인프라/BE/FE · **스프린트 계획:** S2–S5 · **선행:** BL-037 · **우선:** P0

**목표:** 기존 운영 Compose 책임을 기반으로 AWS EC2 CPU Kubernetes 환경·외부 API/자원·안전 배포/롤백을 구성한다.

**수용 기준:** 재현 가능한 배포 manifest/IaC, ingress HTTPS/HSTS 및 크기 제한, PostgreSQL/Redis/ES TLS·S3/KMS/IAM 최소권한, secrets runtime 주입, 비root/read-only 이미지, Worker/Beat 및 모델 캐시/자원 설정. CI/CD 빌드·검증·배포·실패 롤백 실증, test login 차단.

- [ ] `BL-038-T01` S2: 클러스터·네트워크/스토리지(3일).
- [ ] `BL-038-T02` S3: workload/ingress/secrets(3일).
- [ ] `BL-038-T03` S5: CI/CD·롤백/런북(3일).

**인수 연결:** AT-22, AT-33 · **GitHub:** [FE #4](https://github.com/clockout-tf/haejwo-fe/issues/4), [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6), [BE #33](https://github.com/clockout-tf/haejwo-be/issues/33)

<a id="bl-039"></a>
### BL-039 | 관측·장애 대응·부하·재해 복구

**담당 팀:** 인프라/BE · **스프린트 계획:** S5–S7 · **선행:** BL-035,BL-038 · **우선:** P0

**목표:** OTel·Prometheus/Grafana·Alertmanager 기반 추적/메트릭/경고 및 장애 복구·비용/CPU/부하 측정. 로그와 복구 환경에서도 보존·인가 준수.

**수용 기준:** 요청/Job 상관 ID, 지연/실패/queue/lease/AI 토큰·비용/CPU·메모리/스토리지 지표 및 민감정보 제거. 장애 원인 분석/복구, 배포 롤백, 복구 환경 외부 효과 차단. DB/S3/ES/cache/queue/물리 백업에서 90일 지난 내용 복원 불가 증명. 측정 후 SLO/RTO/RPO 목표 팀 확정(현재 수치 미정).

- [ ] `BL-039-T01` S5: collector/dashboard(3일).
- [ ] `BL-039-T02` S6: 알림·장애 주입/부하(3일).
- [ ] `BL-039-T03` S7: 격리 복구·삭제 검증(3일).

**인수 연결:** AT-22, AT-33 · **GitHub:** [FE #23](https://github.com/clockout-tf/haejwo-fe/issues/23), [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6), [BE #33](https://github.com/clockout-tf/haejwo-be/issues/33), [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34)

<a id="bl-040"></a>
### BL-040 | 보안 위협 모델·공격 시험·가드레일

**담당 팀:** 보안/BE/FE/인프라 · **스프린트 계획:** S2–S7 · **선행:** BL-034,BL-037 · **우선:** P0

**목표:** 보호 자산·신뢰 경계·위협·권한 요구를 문서화하고 합반 보안 목표에 맞춰 가상 환경에서 검증/개선한다.

**수용 기준:** 초기 취약점, 필수 공격 4유형 각 2건 이상+정상 시나리오(문서 접근 권한 우회, 직접·간접 프롬프트 인젝션, 민감정보·내부 문서 유출, 승인·전달 우회). 추가 시험: 인증/인가, 입력·파일·SSRF, LLM 프롬프트/출력, 전달/공개·정보 노출, 인증 계정의 SSE 연결·요청 제한 및 Redis 입장 장애 처리. 최소권한·CSRF/OIDC·비밀/공급망·TLS·취약점 개선 및 재시험. 방어율 분모/결과·오탐·잔여 위험·감사 관제 기록. 인프라/풀스택 개선 1건 이상 및 회귀.

- [ ] `BL-040-T01` S2: 위협 모델/공격 목록(3일).
- [ ] `BL-040-T02` S4: 정상·공격 가드레일(3일).
- [ ] `BL-040-T03` S7: Trivy/ZAP/pip-audit·재검증/잔여 위험(3일).

**인수 연결:** AT-08, AT-11, AT-12, AT-20, AT-22, AT-23, AT-33 · **GitHub:** [FE #4](https://github.com/clockout-tf/haejwo-fe/issues/4), [FE #13](https://github.com/clockout-tf/haejwo-fe/issues/13), [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22), [BE #8](https://github.com/clockout-tf/haejwo-be/issues/8), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32), [BE #33](https://github.com/clockout-tf/haejwo-be/issues/33)

<a id="bl-041"></a>
### BL-041 | 실제 외부 API·브라우저·AI 인수 및 최종평가

**담당 팀:** 전 팀/QA · **스프린트 계획:** S7–S9 · **선행:** BL-008~036,BL-038~040 · **우선:** P0

**목표:** 가상 어댑터 시험과 실제 연동 시험을 구분하여 AT-01~42 전수 인수, 2026-12-28 평가 준비.

**수용 기준:** 실제 Google External/Testing 계정·권한/Drive/Gmail, Chrome·Edge 마이크/PC, STT/pdfplumber/OpenAI, PDF·Slack/Discord, 삭제/복원·권한·성능/비용·CI/보안 결과를 커밋과 환경별 증적 연결. Google 테스트 사용자 100명·7일 만료는 평가 전 재확인, 공개 OAuth 심사 완료는 평가 선행 조건 아님. 모든 AT 통과/승인 또는 명시된 실패·보류 보고; 테스트 가상 데이터만.

- [ ] `BL-041-T01` S7: 실제 Google·브라우저·AI 증적(3일).
- [ ] `BL-041-T02` S8: 통합 AT 전수 및 결함 수정(3일).
- [ ] `BL-041-T03` S9: 회귀/최종 시연 및 평가 자료(3일).

**인수 연결:** AT-01~42 · **GitHub:** [FE #22](https://github.com/clockout-tf/haejwo-fe/issues/22), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32), [BE #34](https://github.com/clockout-tf/haejwo-be/issues/34), [BE #35](https://github.com/clockout-tf/haejwo-be/issues/35), [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-042"></a>
### BL-042 | 실사용 출시 정책·인사평가/외부 데이터 정책 검토

**담당 팀:** 기획/보안/운영 · **스프린트 계획:** S8–S9 · **선행:** BL-029,BL-040,BL-041 · **우선:** P0 (출시 전)

**목표:** 실사용 전 이용/개인정보 고지·접근성·정정·이의제기 및 내부 인사 정책·법률 적합성, 외부 서비스 데이터 처리/삭제 정책을 검토한다. 승인된 공개 개인정보처리방침 및 이용약관 화면을 완성한다.

**수용 기준:** 권한자 독립 판단 및 사용자 고지/정정·이의제기 절차 승인 전 실제 인사평가 사용 금지. 2027-02-01 이후 Workspace AI 접근/공식 MCP 요구 및 정책은 운영 전 최신 공식 자료로 확인(현행 사실로 단정하지 않음). 공개 OAuth 운영 심사·데이터 이용/보존·탈퇴·접근성 승인 및 위험 소유자 명시.

- [ ] `BL-042-T01` 개인정보/HR/접근성·출시 체크리스트(2일).
- [ ] `BL-042-T02` 정책 승인/잔여 위험 정리(1일).

**인수 연결:** AT-26, AT-32, AT-33, AT-42 · **GitHub:** [FE #10](https://github.com/clockout-tf/haejwo-fe/issues/10)

<a id="bl-043"></a>
### BL-043 | 서비스 관리자 팀 관리·개인별 AI 사용량·서비스·개인 저장량과 팀 필터

**담당 팀:** FE/BE/보안 · **스프린트 계획:** S2~S6 · **우선:** P0

**목표:** 독립 운영 권한으로 팀 등록·제거·소속 관리, 특정 팀의 소속 상태 조회, 정확한 이메일 가입자 조회, 개인별 AI 사용량, 서비스·개인 저장량과 팀 필터를 제공한다.

**구현 확인:** [BE PR #157](https://github.com/clockout-tf/haejwo-be/pull/157)에서 서비스 물리 저장량 조회를 dev에 반영하고 S3 에뮬레이터로 버전 합산·오류·권한 회수를 검증했다. 실제 AWS IAM·버킷 정책·KMS는 [BE #130](https://github.com/clockout-tf/haejwo-be/issues/130)에서 검증한다.

**수용 기준:** OPS-01~06 및 UC-07-01~06 전수 검증. 개요의 전체 팀 수는 `listOpsTeams.total_count`를 사용한다. 활성·삭제 대기 팀을 포함하고 영구 삭제 팀을 제외하며 0건과 다중 페이지에서 검증한다. 팀별 구성원 행과 현재 상태(`inactive/member/admin`)를 조회하고 `absent`는 행으로 만들지 않는다. 이메일은 POST 본문 완전 일치로만 조회하며 전역 목록·부분 검색·본문 로그를 금지한다. 개인 업무와 운영 집계 분리, 감사 실패 차단, 회수 시 캐시 정리. 운영 권한 변경의 승인·실행 기록과 OPS-06의 감사 점검 주기를 운영 절차로 확인한다.

- [ ] `BL-043-T01` 독립 권한·ERD·API(3일)
- [ ] `BL-043-T02` 팀 관리 UI·API 및 전체 팀 수 계약·표시·페이지네이션 회귀(3일)
- [ ] `BL-043-T03` 개인 AI·서비스 및 개인 저장량 조회와 팀 필터 API 및 화면(3일)
- [ ] `BL-043-T04` 감사·회수·경합 검증(3일)
- [ ] `BL-043-T05` 팀 소속 목록·정확 이메일 가입자 조회 API/화면(2일)
- [ ] `BL-043-T06` 팀 관리자의 정확한 이메일 가입자 조회와 해당 팀 일반 멤버 등록, 타 팀·권한 회수·중복 이메일·동시 변경·기존 관리자 보호를 구현하고 검증한다.

**인수 연결:** AT-37, AT-38, AT-39, AT-40, AT-41 · **GitHub:** [FE #5](https://github.com/clockout-tf/haejwo-fe/issues/5), [FE #6](https://github.com/clockout-tf/haejwo-fe/issues/6), [FE #8](https://github.com/clockout-tf/haejwo-fe/issues/8), [FE #9](https://github.com/clockout-tf/haejwo-fe/issues/9), [BE #11](https://github.com/clockout-tf/haejwo-be/issues/11), [BE #12](https://github.com/clockout-tf/haejwo-be/issues/12), [BE #13](https://github.com/clockout-tf/haejwo-be/issues/13), [BE #15](https://github.com/clockout-tf/haejwo-be/issues/15), [BE #16](https://github.com/clockout-tf/haejwo-be/issues/16), [BE #111](https://github.com/clockout-tf/haejwo-be/issues/111)

<a id="bl-044"></a>
### BL-044 | API 상한·비용·실제 운영 부하 2차 검토

**담당 팀:** BE/인프라/보안 · **스프린트 계획:** S1~S4 · **우선:** P0

**목표:** 요청 수·크기·AI 비용의 설계 상한과 운영 처리량을 구분한다.

**수용 기준:** ADR-016 정적 검토 결과를 기준으로 p95 요청/문서 크기·메모리·지연·동시성·실제 비용/429를 측정하고, 총 예산/서비스 한도를 승인한다. SSE 사용자별 3개 연결·분당 10개/burst 5개 입장 한도의 구현 동작과 정상 heartbeat 처리량도 측정한다. 변경은 ADR·계약 및 회귀에 반영한다.

- [ ] `BL-044-T01` 최대·경계 요청 및 SSE admission/스트리밍 부하 시험(2일)
- [ ] `BL-044-T02` 모델 토큰·단가·예산 검증(2일)
- [ ] `BL-044-T03` 운영 총 한도·경보 결정(1일)

**인수 연결:** AT-08, AT-22, AT-40 · **GitHub:** [BE #1](https://github.com/clockout-tf/haejwo-be/issues/1), [BE #6](https://github.com/clockout-tf/haejwo-be/issues/6), [BE #25](https://github.com/clockout-tf/haejwo-be/issues/25), [BE #32](https://github.com/clockout-tf/haejwo-be/issues/32), [BE #36](https://github.com/clockout-tf/haejwo-be/issues/36)

<a id="bl-045"></a>
### BL-045 | 서비스 운영 상세 화면 및 공개 지원 확장

**담당 팀:** FE/BE/인프라 · **스프린트 계획:** 고객 지원은 착수, 운영 상세·공개 상태는 후속 · **우선:** P2

**구현 확인:** [BE PR #143](https://github.com/clockout-tf/haejwo-be/pull/143)이 dev에 병합됐다. 실제 운영 Gmail·자격증명과 브라우저 연동은 별도 인수 범위다.

**목표:** 로그인 사용자의 문의 접수와 운영자 답변·Gmail 전달을 지원한다. 비로그인 사용자는 문의 이메일만 확인한다. Job·연동 상세 화면 및 공개 상태 페이지는 후속 확장으로 관리한다.

**수용 기준:** 본인 문의와 운영 권한을 구분하고 문의 내용·자격증명을 보호한다. 운영용 Gmail의 결과가 불명확하면 성공으로 처리하거나 자동 중복 발송하지 않는다. 기존 이슈 번호를 보존한다.

- [ ] `BL-045-T01` 확장 요구·보안 경계 재검토(후속)
- [ ] `BL-045-T02` 고객 문의 접수·운영자 답변·Gmail 전달 및 접근 권한을 검증한다. 최초 등록 90일 기한과 만료 직전 답변 등록·발송 경합, 탈퇴 시 답변·수신 주소·발송 작업 삭제, 만료 목록 제외·상세 404를 검증한다.
- [ ] `BL-045-T03` 기존 고객 문의의 팀 생성 요청과 작성자 UUID 확인, 활성 계정 검사, 팀·초기 관리자 소속 등록 및 결과 답변을 검증한다.

**인수 연결:** 고객 지원 및 후속 확장 · **GitHub:** [FE #7](https://github.com/clockout-tf/haejwo-fe/issues/7), [FE #11](https://github.com/clockout-tf/haejwo-fe/issues/11), [BE #14](https://github.com/clockout-tf/haejwo-be/issues/14), [BE #135](https://github.com/clockout-tf/haejwo-be/issues/135)

<a id="bl-046"></a>
### BL-046 | FE/BE 작업 지침·컨벤션 현행성 검토

**담당 팀:** FE/BE · **스프린트 계획:** 후속, 2일 · **우선:** P2

**목표:** 프런트엔드와 백엔드 `dev` 루트의 `AGENTS.md`와 `CONVENTIONS.md`를 현재 코드·실행 절차와 대조하고 유지할 이슈를 연결한다.

**확인 기록:** 2026-11-30 GitHub `dev` 루트에서 FE·BE 각각 `AGENTS.md`와 `CONVENTIONS.md`를 확인했다. 이 백로그에서는 파일 내용을 코드와 대조하지 않았다.

**수용 기준:** 네 파일의 적용 범위와 현재 실행·검증 절차를 확인한다. 빠진 규칙이나 오래된 지침이 있으면 담당 저장소에서 수정한다. 실제 생성한 이슈와 PR만 이 백로그에 연결한다.

- [ ] `BL-046-T01` FE/BE 네 파일의 적용 범위와 현재 경로 검토(0.5일)
- [ ] `BL-046-T02` 실제 코드·실행 절차와 문서 규칙 대조(1일)
- [ ] `BL-046-T03` 필요한 문서 수정 이슈·PR 연결(0.5일)

**GitHub:** 이 작업의 이슈는 아직 연결하지 않았다.

<a id="bl-047"></a>
### BL-047 | 문서 기밀 등급·정책 전파·승인·보안 재검증

**담당 팀:** 기획/Docs/FE/BE/인프라/보안 · **스프린트 계획:** S6~S8 · **선행:** 승인된 분류 정책 문서와 API·ERD 계약 · **우선:** P0

**목표:** 기존 owner·업무 배정·역할·grant에 L1~L3 제한을 추가하고 입력, 보고서, 검색, 출력, 백업 및 외부 효과에서 최신 정책을 일관되게 적용한다.

**수용 기준:** L1~L3, L2 외부 AI 조건, L3 내부 열람·내보내기 금지, 단일 열람, 180일 감사, VUL-01 및 파생물 제한을 실제 정책 버전 기준으로 검사한다. 서버가 개인 전용으로 판정한 자료는 owner 확인으로 자기 등급을 즉시 변경하며, 불변 `work_context`·공유·입력 lineage를 확인할 수 없는 자료는 이 경로를 사용할 수 없다. 팀 가입만으로 맥락이나 권한을 바꾸지 않는다. 팀·회사·공유·혼합 자료는 기존 독립 승인과 상속 제한을 유지한다. 모든 `ClassificationRequest` 응답은 현재 호출자 기준 서버 판정 필수 boolean `can_decide`를 반환하며, 결정 시 상태·권한·독립성·자기 승인 금지를 다시 확인한다. 개인 보고서 완료와 등급 변경은 별도 처리하고, 외부 전달·보안·기존 grant 정책을 유지한다. `approver_user_id`는 추가하지 않는다. 문서 반영은 구현 완료로 표시하지 않는다. 하위 이슈와 실제 증빙은 GitHub Issues/Projects에 연결한다.

- [ ] BL-047-T01 정책·UC·API·ERD·상태·검증 계약 동기화 및 공유 자료 승인자·기존 맥락 판정 기준을 BE와 합의(1일)
- [ ] BL-047-T02 BE 등급 저장·기본값·상속·승인·추가 전용 감사와 동시 변경 보호(3일)
- [ ] BL-047-T03 FE 업로드·목록·영향 미리보기·요청·승인 상태 표시 및 L3 출력 차단(3일)
- [ ] BL-047-T04 검색·비동기 Job·렌더·송신·복원·백업의 실행 시점 재검사와 fail-closed 적용(3일)
- [ ] BL-047-T05 기존 자료 이행, 정상·오류·권한·경합 인수, VUL-01 동일 시나리오 재측정(3일)

**인수 연결:** AT-48~58, AT-61 · **GitHub:** [Docs #25](https://github.com/clockout-tf/haejwo-docs/issues/25) · [BE #248](https://github.com/clockout-tf/haejwo-be/issues/248) · FE 우선 PR [#111](https://github.com/clockout-tf/haejwo-fe/pull/111). 하위 구현 이슈와 실제 증빙은 각 저장소에서 별도로 관리한다.

## 3일 스프린트 계획

기준 2026-11-30, 최종평가 2026-12-28. 기존 S1~S9 계획을 팀 용량에 맞춰 GitHub Projects에서 조정한다. 아래 순서는 의존 관계에 대한 계획이다.

| 스프린트 | 날짜 | 핵심 작업 |
|---|---|---|
| S1 | 11/30~12/02 | 기준선·인증·양식·공통 계약·통합 실행·상한 검토 시작 |
| S2 | 12/03~12/05 | 메인·설정·온보딩·입력·운영 권한·인프라·위협 모델 |
| S3 | 12/06~12/08 | 자료/녹음·입력 게이트·운영 팀 API |
| S4 | 12/09~12/11 | STT/AI·일정·편집·백업·Job/SSE·사용량/부하 |
| S5 | 12/12~12/14 | 승인·전달·저장·복원·운영 UI·배포/관측 |
| S6 | 12/15~12/17 | 증빙·알림·삭제·운영 권한/감사 |
| S7 | 12/18~12/20 | 외부 연동·복구·보안 재검증 |
| S8 | 12/21~12/23 | AT-01~42 전수 통합·결함 수정 |
| S9 | 12/24~12/26 | 회귀·시연·평가 준비 |
| 버퍼 | 12/27~12/28 | 변경 동결·최종 평가 |


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 3.6 | 2026-12-19 | BL-007에 회사별 개인 PC 출처·기밀 기본값·미확정 문서 AT-67 구현·검증 연결 |
| 3.5 | 2026-12-18 | 화면 개인화 테마 수를 FE 코드(10종)에 맞춰 정정 |
| 3.4 | 2026-12-18 | 입력 역할 필수 정책·업무키 중복 제거·회차 snapshot·Q5/Q6 인수 연결 추가 |
| 3.3 | 2026-12-17 | BL-030 내부 S3 임시 백업 경계·AT-62·PR #271 검증 기준 연결 |
| 3.2 | 2026-12-17 | BL-047에 서버 판정 can_decide 및 AT-61 연결 |
| 3.1 | 2026-12-17 | 회사 AI 공용 예산과 flow_v2 최초 초안 수용 기준 연결 |
| 3.0 | 2026-12-17 | 개인 전용 owner 확인·맥락 판정 정책과 AT-58 추적 추가 |
| 2.9 | 2026-12-16 | BL-047 기밀 등급·정책 전파·승인·보안 재검증 작업 추가 |
| 2.8 | 2026-12-03 | 프런트 개편과 닉네임·개인 양식·고객 지원 착수 범위 반영 |
| 2.7 | 2026-12-02 | BL-006에 기본·추가 공용 양식의 등록·생성·출력, 개인 소유 격리 검증 및 BE #87 연결 |
| 2.6 | 2026-12-01 | 서비스·개인 저장량과 팀 필터 기준 갱신 |
| 2.5 | 2026-12-01 | 개인 AI 사용량·팀 저장량 계약 분리 및 USD 표시 |
| 2.4 | 2026-11-30 | pdfplumber 추출 및 별도 검증 범위를 백로그에 연결 |
| 2.3 | 2026-11-30 | FE/BE dev 루트의 AGENTS.md·CONVENTIONS.md 현황을 반영하고 BL-046을 현행성 검토로 조정 |
| 2.2 | 2026-11-30 | FE/BE 코딩 컨벤션 파일 복구 작업과 확인 범위 추가 |
| 2.1 | 2026-11-30 | 마지막 관리자 탈퇴·팀 삭제와 소속 조회 인수 작업 연결 |
| 2.0 | 2026-11-30 | 기존 BL-001~042 유지·정리; 운영/상한/후속 확장 추가; GitHub 이슈 연결 |
| 1.0 | 2026-11-30 | 직전 기준선 |
