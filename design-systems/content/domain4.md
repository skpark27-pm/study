# Domain 4: 거버넌스, 기여 모델 및 성과 지표 (25%)

아무리 완벽한 토큰과 컴포넌트를 만들어도, 조직이 그것을 쓰지 않거나 제각각 포크(Fork)해 수정한다면 디자인 시스템은 실패합니다. Domain 4는 시스템의 **생명주기, 조직 모델, 버전 관리, ROI 측정**을 다룹니다.

---

## 1. 디자인 시스템 조직 및 기여 모델 (Governance Models)

조직의 규모와 성숙도에 따라 3가지 거버넌스 모델 중 하나를 선택합니다.

| 모델 | 구조 및 의사결정 | 장점 | 단점 및 리스크 |
| :--- | :--- | :--- | :--- |
| **Solitary (고립형)** | 특정 제품팀 하나가 자기 필요에 의해 만들고 공유 | 초기 구축 속도 매우 빠름 | 타 팀 니즈 반영 불가, 문서화·유지보수 부실 |
| **Centralized (중앙집중형)** | 전담 Core Team이 모든 컴포넌트 설계·개발·배포 독점 | **일관성·품질 최고 수준**, 명확한 책임 소재 | **병목(Bottleneck)** 발생 — 제품팀 요청 대기 시간 증가 |
| **Federated (연합형)** | 전담팀 없이 각 제품팀 대표자들이 돌아가며 기여·승인 | 제품 현장 니즈 즉각 반영 | 일관성 저하, 우선순위 충돌, 본업에 밀려 방치 위험 |
| **Hybrid (혼합형, 권장)** | **Core Team**(아키텍처·리뷰·배포 전담) + **제품팀 기여(Contribution)** | **일관성(Core) + 확장성(제품팀 기여)** 동시 달성 | 명확한 Contribution 가이드라인 및 PR 리뷰 SLA 필요 |

### Hybrid 모델 기여(Contribution) 5단계 워크플로우
1. **Proposal (RFC)**: 제품팀이 신규 컴포넌트/패턴 필요성 제안 (기존 시스템으로 해결 불가 사유 증빙).
2. **Design & Tech Review**: Core Team과 구조·토큰·접근성 검토 (1회성 특화 UI라면 시스템 편입 거절 → 로컬 컴포넌트로 유지).
3. **Build & Document**: 제안팀(또는 페어링)이 Figma + 코드 + Storybook + Code Connect 작성.
4. **QA & Accessibility Audit**: WCAG 2.2 AA 및 시각적 회귀 테스트 통과.
5. **Release & Changelog**: 버전 태그 배포 및 사내 공지.

---

## 2. Semantic Versioning (SemVer) & Breaking Change 관리

디자인 시스템 패키지(`@company/ui`)는 **MAJOR.MINOR.PATCH** 규칙을 엄격히 따릅니다.

| 버전 단위 | 변경 유형 | 구체적 예시 | 마이그레이션 전략 |
| :--- | :--- | :--- | :--- |
| **MAJOR** (`2.0.0`) | **Breaking Change** (하위 호환 깨짐) | `variant="default"` 삭제, 필수 prop 추가, CSS 변수명 변경 | **Codemod(자동 변환 스크립트)** 제공 + Migration Guide |
| **MINOR** (`1.4.0`) | 하위 호환 가능한 **신규 기능 추가** | `Button`에 `size="xl"` 추가, 신규 `DatePicker` 컴포넌트 출시 | 기존 코드 수정 없이 즉시 업데이트 가능 |
| **PATCH** (`1.4.1`) | 하위 호환 가능한 **버그 수정** | 포커스 링 대비 버그 수정, 오타 수정, 내부 리팩토링 | 자동 패치 권장 |

### Deprecation (폐기) 정책
기존 컴포넌트를 삭제할 때는 **최소 1~2개 마이너/메이저 사이클 동안 `@deprecated` 경고(Console Warning + Figma 이름 `[DEPRECATED]` 접두사)**를 먼저 띄우고, 사용처가 0에 수렴할 때 다음 Major 버전에서 제거합니다.

---

## 3. 디자인 시스템 성과 지표 (Metrics & ROI)

경영진과 이해관계자에게 디자인 시스템의 가치를 입증하려면 **"우리가 컴포넌트를 50개 만들었다"(Output)**가 아니라 **"제품팀의 속도와 품질이 얼마나 올랐는가"(Outcome)**를 측정해야 합니다.

| 지표명 | 측정 방법 | 해석 및 목표 |
| :--- | :--- | :--- |
| **Adoption Rate (채택률)** | 프로덕션 코드 내 시스템 컴포넌트 사용 비중 / 전체 UI 요소 (또는 Figma 라이브러리 삽입률) | 핵심 플로우 기준 75~85%+ 목표 (100%는 비현실적 — 실험적 UI 예외 필요) |
| **Detachment Rate (이탈률)** | Figma에서 디자이너가 시스템 컴포넌트 인스턴스를 `Detach`한 비율 | **높다면 경고 신호!** (시스템 컴포넌트가 유연하지 않거나 Slot이 부족하다는 증거) |
| **Token Coverage** | 하드코딩된 Hex/px 값 대비 Semantic Design Token 사용 비율 | 다크모드·브랜드 확장 준비도 지표 (90%+ 권장) |
| **Time-to-Market / Dev Velocity** | 신규 페이지 개발 소요 시간 단축, UI 관련 QA 버그 감소율 | 시스템 도입 전후 스프린트 리드타임 비교 |

> **🎯 실전/시험 함정**: "디자인 시스템 채택률(Adoption Rate) 100%를 강제해야 한다"는 목표는 **오류**입니다. 모든 비즈니스 실험, 데이터 시각화 차트, 일회성 프로모션 배너까지 시스템에 억지로 우겨넣으면 **System Bloat(시스템 비대화)**가 발생합니다. **"3개 이상의 제품/화면에서 반복 사용되는가?(Rule of Three)"**를 기준으로 시스템 편입 여부를 결정해야 합니다.


---

## 6. 실전 Design Systems 마이그레이션 · 채택률(Adoption) 측정 & Figma Code Connect

### 6.1 디자인 시스템 성공 지표(KPI)
- **Component Adoption Rate**: 전체 프로덕션 UI 화면 중 디자인 시스템 컴포넌트를 사용한 비율 (`Figma Analytics` + 코드베이스 AST 스캔으로 측정).
- **Detached Instance Rate**: 디자이너가 Figma 컴포넌트를 깨고(Detach) 수동 수정한 비율 — 이 수치가 높은 컴포넌트는 **API 유연성 부족이나 실무 요구사항 미반영 신호**이므로 즉시 개선 대상!
- **Figma Code Connect**: Figma의 컴포넌트/Variant와 실제 GitHub React/SwiftUI/Compose 코드 스니펫을 1:1로 연결해 개발자가 Dev Mode에서 실제 프로덕션 props 코드를 즉시 복사할 수 있게 합니다.
