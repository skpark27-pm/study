# Domain III: Agile · Kanban · Hybrid 테일러링 (13%)

> **핵심 목표**: 2026 ECO에서 60% 이상으로 비중이 커진 Agile(Scrum/Kanban/XP) 및 Hybrid 실전 테일러링 역량—WIP 제한, Little's Law, Burn-up vs Burn-down, MVP/Spike, 하이브리드 수명주기 결합—을 정복합니다.

![PMI PMP Agile Hybrid](images/02_pmp_agile_hybrid.svg)

---

## 1. Predictive vs Iterative vs Incremental vs Agile vs Hybrid

| 접근 방식 | 요구사항 불확실성 | 변경 빈도 | 인도(Delivery) 방식 | 적합 프로젝트 예시 |
| :--- | :---: | :---: | :--- | :--- |
| **Predictive (Waterfall)** | 낮음 (초기 명확) | 낮음 | 종료 시 **단일 1회 인도** | 교량 건설, 원자력, 규제 준수 하드웨어 |
| **Iterative (반복형)** | 높음 | 높음 | 피드백을 통한 **정확성 점진 개선** | 프로토타입, R&D 신약/알고리즘 |
| **Incremental (증분형)** | 중간 | 중간 | **작동하는 부분 기능을 빈번히 인도** | 모듈별 순차 오픈 ERP/결제 기능 |
| **Agile (애자일)** | 매우 높음 | 매우 높음 | **반복 + 증분** (가치 중심 빈번한 인도) | SaaS 웹/모바일 앱, AI 프로덕트 |
| **Hybrid (하이브리드)** | 혼합 | 혼합 | **예측형 + 애자일 조합** | 하드웨어/규제(Predictive) + 펌웨어/UI(Agile) |

---

## 2. Scrum 프레임워크 핵심 요소 (3-5-3 구조)

### 2.1 Scrum 5대 이벤트 & 타임박스 (2주 스프린트 기준)

| 이벤트 | 타임박스 | 핵심 목적 및 참석자 | 시험 핵심 포인트 |
| :--- | :---: | :--- | :--- |
| **Sprint Planning** | 최대 4~8시간 | **What(PO) + How(Developers)** 결정, Sprint Goal 확정 | 완료 조건(DoD) 및 팀 Velocity 기반으로 용량 결정 |
| **Daily Scrum** | **매일 15분** | **개발자(Developers) 간의 일일 계획 동기화** & 장애물 식별 | **PM/SM에게 진척 보고하는 자리가 아님!** |
| **Sprint Review** | 최대 2~4시간 | 작동하는 **Increment 시연(Demo)** 및 이해관계자 피드백 수집 | 백로그 조정; 단순 슬라이드 발표 금지 |
| **Sprint Retrospective** | 최대 1.5~3시간 | **팀의 프로세스·도구·협업 방식** 자체를 개선하는 회고 | 액션 아이템 1~2개를 **다음 스프린트에 즉시 반영** |
| **Backlog Refinement** | 지속 (용량 ~10%) | 다음 스프린트를 위한 스토리 분할·구체화·추정 (INVEST) | 공식 이벤트가 아닌 지속적 활동 |

### 2.2 Definition of Ready (DoR) vs Definition of Done (DoD)
- **DoR (준비 완료 정의)**: 스토리가 Sprint Planning에 들어올 수 있는 최소 조건 (예: 인수 기준 명확, 의존성 해소).
- **DoD (완료 정의)**: 제품 증분(Increment)이 **출시 가능(Potentially Shippable)** 하다고 인정되는 팀 공통 품질 체크리스트 (예: 코드 리뷰 + 단위 테스트 80%+ + 보안 스캔 통과).

---

## 3. Kanban · Flow 지표 & Burn Charts

### 3.1 Kanban 핵심 메커니즘
* **WIP (Work In Progress) Limit**: 각 컬럼(`In Progress`, `Code Review`, `QA`)에 동시에 머무를 수 있는 작업 수를 엄격히 제한합니다.
* **병목 해결 원칙 ("Stop Starting, Start Finishing")**: 특정 단계가 WIP Limit에 도달하면 팀원들은 새 일을 시작하지 않고 **협업(Swarming)하여 막힌 작업을 먼저 완료**시킵니다.
* **Little's Law (리틀의 법칙)**: **$\text{Lead Time} = \frac{\text{WIP}}{\text{Throughput}}$** → WIP를 줄이면 평균 리드 타임이 즉시 단축됩니다!

### 3.2 Burn-Down vs Burn-Up Chart

| 차트 구분 | 시각화 대상 | 결정적 장점 / 시험 출제 포인트 |
| :--- | :--- | :--- |
| **Burn-Down Chart** | 남은 작업량(Y축) vs 시간(X축) | 잔여량 직관 파악 가능하나 **범위 추가(Scope Creep)와 속도 저하를 구분하기 어려움** |
| **Burn-Up Chart** | 누적 완료량 선 + **총 범위(Total Scope) 선** | **총 범위가 중간에 늘어나는(Scope Creep) 현상을 상단 선 상승으로 명확히 시각화!** |

---

## 4. Hybrid 테일러링 & 리스크 탐색 기법

* **Spike (스파이크)**: 기술적 불확실성 해소(Technical Spike) 또는 요구사항 검증(Architectural/Functional Spike)을 위해 **고정된 짧은 타임박스**로 수행하는 탐색 작업.
* **MVP (Minimum Viable Product)**: 최소한의 노력으로 고객 가설을 검증·학습하기 위한 최소 기능 제품 (단순 미완성 제품이 아님!).
* **하이브리드 전환 시 PM의 첫 행동**: 기존 전통적(Waterfall) 조직에 애자일을 도입할 때는 한 번에 전면 교체하지 말고 **1) 팀/조직의 애자일 준비도(Readiness) 평가 → 2) 파일럿 프로젝트 또는 리스크가 높은 영역부터 점진적 하이브리드 적용 → 3) 경영진·이해관계자 교육** 순으로 진행합니다.

> **🎯 실전/시험 함정**: 스크럼 팀이 예측(Velocity)을 계속 놓치고 있다면? Velocity는 팀 간 비교나 성과 평가 도구가 아니라 **팀 내부의 계획 수립용 참고 지표**입니다. PM이 "Velocity를 20% 강제로 올리라"고 지시하면 스토리 포인트 인플레이션만 발생하므로, 회고(Retrospective)를 통해 장애물과 추정 정확도를 함께 개선해야 합니다.


---

## 5. 실전 PMP Agile & Hybrid 지표 · 테일러링 심화 비교표

| 지표 / 산출물 | 목적 및 계산/해석 | 실전/시험 함정 |
| :--- | :--- | :--- |
| **Lead Time vs Cycle Time** | **Lead Time**: 고객 요청 ~ 최종 인도 / **Cycle Time**: 팀 작업 착수 ~ 완료 | Kanban 보드에서 WIP를 줄이면 두 시간 모두 단축됨 |
| **Cumulative Flow Diagram (CFD)** | 각 단계별 누적 작업량 시각화 (대역 폭 = WIP, 수평 거리 = Cycle Time) | 특정 대역 폭이 계속 넓어지면 그 단계에 **병목(Bottleneck)** 발생! |
| **Throughput** | 단위 시간(주/일)당 완료된 작업 항목 수 | Story Point가 아닌 실제 완료 카드 수 기준 |
| **Sprint Goal vs Sprint Backlog** | **Sprint Goal**은 스프린트 동안 불변의 북극성, **Sprint Backlog**는 목표 달성을 위해 개발자가 조정 가능 | PO도 진행 중 Sprint Goal을 훼손하는 범위 추가 강제 불가 |
