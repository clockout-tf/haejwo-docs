# 개발 협업 및 에이전트 규칙

## 문서 정보

| 항목 | 내용 |
|---|---|
| 현재 버전 | 1.1 |
| 갱신일 | 2026-11-30 |
| 책임 | 개발자·에이전트의 협업, 구현 및 완료 규칙 |
| 기준 | [상세 기능 명세](feature-specification.md), [유스케이스](use-cases.md), [ERD](erd.md), [OpenAPI](openapi.yaml), [ADR 목록](adr/README.md) |
| 상태 | 현행 설계 기준 |

---

## 작업 기준

- 담당 이슈를 먼저 확인하고 [요구사항](feature-specification.md), [유스케이스](use-cases.md), [ERD](erd.md), [OpenAPI](openapi.yaml) 및 [ADR](adr/README.md)을 읽는다. 문서의 책임을 넘겨 재정의하지 않는다.
- FE/BE/인프라/보안은 각 저장소에서 독립 개발한다. 같은 기술·계약 기준에서 병행하고 API 변경 시 타입·마이그레이션·관련 테스트를 함께 변경한다. 기존 업무 API와 보존·권한·승인 계약을 임의 확대하지 않는다.
- 구현·테스트·실행법은 각 코드 저장소 README/AGENTS/CONVENTIONS를 따른다. 별도 로컬 테스트 저장소를 가정하지 않는다. 실제 비밀은 커밋하지 않고 테스트 계정/가상 데이터로 실행한다. 모의 시험과 실제 연동 시험은 구별한다.
- 서비스 관리자 권한은 서버에서 독립 확인한다. 사용자 업무·원문·증빙·자격증명과 운영 집계 경계를 지킨다. 데이터 삭제/권한 변경/외부 효과는 기존 안전한 트랜잭션·멱등성 규칙을 따른다.

## 백로그 및 협업

GitHub Issues·Projects가 상태·담당·우선순위의 원본이다. [backlog.md](backlog.md)는 BL/요구/AT/이슈 연결과 계획을 유지한다. 팀 단위(기획, FE, BE, 인프라, 보안)로 담당하고 개인 배정은 GitHub에서 한다. 이슈 제목은 `[feat]`, `[fix]`, `[refactor]`, `[test]`, `[docs]`, `[chore]`, `[ci]`, `[design]`을 사용한다. 3일 이내 검토 가능한 하위 이슈로 나눈다. 상태는 Backlog/Ready/In Progress/Review/Done, Blocked는 별도 표시. Jira는 단방향 보조, Figma는 UI 협업. 연동이 완료되기 전에는 동기화 성공으로 표시하지 않는다.

| 저장소 | 소유 책임 |
|---|---|
| [FE](https://github.com/clockout-tf/haejwo-fe/issues) | UI·브라우저·타입·Vitest/Playwright |
| [BE](https://github.com/clockout-tf/haejwo-be/issues) | API·도메인·DB·Job·연동·테스트 |
| [Infra](https://github.com/clockout-tf/haejwo-infra/issues) | 배포·CI/CD·관측·복구·런북 |
| [Security](https://github.com/clockout-tf/haejwo-sec/issues) | 위협 모델·검증·가드레일·관제·재검증 |
| [Docs](https://github.com/clockout-tf/haejwo-docs/issues) | 기획·설계 기준·ADR·추적 |

## 완료 조건

1. 이슈에 BL/요구/UC/AT, 선행 조건, 변경 계약과 검증 절차를 연결한다.
2. 구현은 기존 코드 구조를 유지하고 정상·오류·권한·경합 회귀 테스트를 추가한다.
3. 동일 커밋의 실제 실행 결과와 환경·CI/PR 링크를 이슈에 기록한다. 테스트 코드 존재만으로 완료 처리하지 않는다.
4. 전문 팀 인계는 [시스템 구조](system-architecture.md) 및 [합반 추적표](requirements-traceability.md)를 기준으로 한다. 별도 중복 인계·공개 검증 현황 문서를 작성하지 않는다.
5. 변경된 계약과 코드·테스트·문서를 함께 검토 후 병합한다. 범위 변경은 ADR 및 요구사항을 갱신한다.


## 버전 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.1 | 2026-11-30 | 개발 협업 문서를 AGENTS.md로 통합; 정적 backlog 역할 재정의 |
| 1.0 R1 | 2026-11-30 | 직전 기준선 유지 |
