# Domain II: Process — 범위 · 일정 · 원가(EVM) · 품질 · 리스크 · 조달 (41%)

> **핵심 목표**: PMP 시험에서 가장 높은 출제 비중(41%, 구 ECO 50%)을 차지하는 프로세스 실행 역량—범위 기준선과 WBS, PDM/CPM/PERT 일정 계산과 단축 기법, EVM 정량 공식 10종, 품질 통제(7대 도구)→범위 확인 순서, 리스크(EMV/예비비) 및 통합 변경 통제(CCB)—을 완벽히 정복합니다.

---

## 1. 범위 관리 (Scope Management) & 통합 변경 통제 (CCB)

### 1.1 제품 범위 vs 프로젝트 범위 & WBS 계층 구조
* **Product Scope (제품 범위)**: 제품·서비스·결과물이 갖추어야 할 기능과 특성 (요구사항 충족 여부로 측정).
* **Project Scope (프로젝트 범위)**: 지정된 제품 범위를 인도하기 위해 수행해야 하는 **모든 작업** (PM Plan 대비 완료 여부로 측정).
* **Scope Baseline (범위 기준선) 3대 구성 요소**:
  1. **Project Scope Statement**: 포함 범위, **명시적 제외 범위(Exclusions)**, 인수 기준, 제약/가정 사항.
  2. **WBS (Work Breakdown Structure)**: 인도물 중심의 계층적 분해(100% Rule: 하위 작업 합 = 전체 범위). 최하위 레벨은 **Work Package** (원가·일정 추정의 최소 단위).
  3. **WBS Dictionary**: 각 Work Package의 상세 작업 명세, 담당자, 마일스톤, 품질 기준.

### 1.2 Scope Creep vs Gold Plating vs 통합 변경 통제(CCB)
* **Scope Creep (범위 잠식)**: 공식 변경 통제 절차(Change Request → CCB) 없이 고객이나 이해관계자의 요구로 범위가 조금씩 무분별하게 늘어나는 현상.
* **Gold Plating (도금 / 과잉 품질)**: 고객이 요청하지도 않은 추가 기능을 개발자/PM이 선의로 임의 추가하는 행위 (**절대 금지! 리스크·비용·테스트 부담만 증가**).
* **통합 변경 통제 (Perform Integrated Change Control) 6단계 표준 절차**:
  1. 변경 요청서(**Change Request**) 공식 접수 및 **Change Log** 기록
  2. PM과 팀이 범위·일정·원가·품질·리스크에 미치는 **영향 분석(Impact Analysis)** 수행
  3. **CCB (Change Control Board)** 또는 스폰서에게 분석 결과 제출 및 **승인/반려** 획득 (단, PM 권한 내의 비중대한 변경은 PM이 승인 가능)
  4. 승인 시 **PM Plan 및 기준선(Baseline) 업데이트**
  5. 변경 결과를 영향받는 모든 이해관계자에게 통지
  6. 변경 작업 실행 및 추적

> **🎯 실전/시험 함정**: "고객이 회의 중에 작은 버튼 하나만 추가해 달라고 구두 요청했다. 일정에 1시간밖에 안 걸린다." → **1시간짜리라도 기준선 변경은 반드시 공식 Change Request 제출 → 영향 분석 → CCB 승인**을 거쳐야 합니다!

---

## 2. 일정 관리 (Schedule Management): PDM · PERT · CPM · 단축 기법

### 2.1 선후행 관계 도식화 (PDM: Precedence Diagramming Method) 4종
1. **FS (Finish-to-Start)**: 선행 작업이 끝나야 후행 작업 시작 (**가장 일반적, 기본값**). 예: 기초 콘크리트 양생 완료 후 골조 시작.
2. **SS (Start-to-Start)**: 선행 작업이 시작해야 후행 작업 시작 가능. 예: 설계 시작 1주 후 개발 착수 (`SS + 1w Lag`).
3. **FF (Finish-to-Finish)**: 선행 작업이 끝나야 후행 작업 완료 가능. 예: 문서 작성 완료와 검토 완료 일치.
4. **SF (Start-to-Finish)**: 선행 작업이 시작해야 후행 작업 종료 가능 (**가장 드묾**). 예: 신시스템 가동 시작 후 구시스템 종료.

* **Lead (리드, `-`)**: 후행 작업을 앞당겨 중첩 실행 (`FS - 2d`).
* **Lag (래그, `+`)**: 선행 작업 완료 후 의도적 대기 시간 부여 (`FS + 3d`, 예: 페인트 건조 시간).

### 2.2 3점 추정 (Three-Point Estimating / PERT) 공식
낙관치($O$), 최빈치($M$), 비관치($P$)를 이용해 불확실성을 반영한 기대 기간($E$)과 표준편차($\sigma$)를 계산합니다.
- **Triangular Distribution (삼각 분포)**: $E = \frac{O + M + P}{3}$
- **Beta / PERT Distribution (베타 분포 — 기본 표준!)**:
  $$E = \frac{O + 4M + P}{6}, \quad \sigma = \frac{P - O}{6}, \quad \text{Variance} = \left(\frac{P - O}{6}\right)^2$$
- **신뢰 구간 암기**: $\pm 1\sigma$ (**68.26%**), $\pm 2\sigma$ (**95.46%**), $\pm 3\sigma$ (**99.73%**).

### 2.3 Critical Path Method (CPM) & Float (여유시간) 계산
* **Critical Path (주공정)**: 네트워크 다이어그램에서 시작부터 끝까지 **가장 긴 기간(Longest Path)** 을 차지하는 경로로, **프로젝트 최소 완료 기간**을 결정합니다.
* **Total Float (총 여유시간)**: 프로젝트 최종 종료일을 지연시키지 않고 활동을 미룰 수 있는 시간 (`LS - ES` 또는 `LF - EF`). **Critical Path 위 활동의 Total Float = 0** (일정이 이미 밀렸다면 음수 `-`도 가능!).
* **Free Float (자유 여유시간)**: 바로 다음 후행 활동의 조기 시작(ES)을 지연시키지 않고 미룰 수 있는 시간.

### 2.4 일정 단축(Schedule Compression) & 자원 최적화

| 기법 구분 | 동작 방식 | 부작용 / 트레이드오프 |
| :--- | :--- | :--- |
| **Crashing (크래싱)** | 크리티컬 패스(CP) 활동에 **추가 자원/인력/비용을 투입**해 기간 단축 | **비용(Cost) 급증** (단위 기간당 비용 증가가 가장 적은 활동부터 적용) |
| **Fast-Tracking (패스트 트래킹)** | 원래 **순차(FS)** 로 진행할 작업을 **병렬/중첩(SS)** 으로 동시 실행 | **재작업(Rework) & 리스크 급증** (비용 추가는 적음) |
| **Resource Leveling (자원 평준화)** | 자원 가용량 한도를 넘지 않도록 작업 일정을 이동 | **크리티컬 패스 변경 및 프로젝트 종료일 연장 가능** |
| **Resource Smoothing (자원 스무딩)** | **여유시간(Free/Total Float) 범위 내에서만** 자원 사용량을 고르게 조정 | **종료일과 크리티컬 패스 불변** (일정 지연 불가 시 사용) |

---

## 3. 원가 관리 & Earned Value Management (EVM) 완전 정복

### 3.1 원가 추정 4대 기법 (정확도 및 비용 순서)
1. **Rough Order of Magnitude (ROM)**: 초기 개시 단계 (**-25% ~ +75%**).
2. **Analogous (유사 추정)**: 과거 유사 프로젝트 실적 기반 하향식 추정 (가장 빠르고 저렴, 정확도 낮음).
3. **Parametric (모수 추정)**: 통계적 회귀/단가 모델 활용 (예: 평당 건축비 × 면적, 코드 라인당 공수).
4. **Bottom-Up (상향식 추정)**: WBS Work Package 단위까지 쪼개어 합산 (**가장 정확하지만 시간·비용 최대**, Definitive Estimate **-5% ~ +10%**).

### 3.2 Earned Value Management (EVM) 핵심 공식 10종

| 지표 / 공식 | 의미 | 판정 기준 (반드시 암기!) |
| :--- | :--- | :--- |
| **`PV` (Planned Value)** | 현재 시점까지 계획된 작업의 예산 가치 | 기준선(Performance Measurement Baseline) |
| **`EV` (Earned Value)** | 현재 시점까지 **실제로 완료된 작업**의 예산 가치 | `BAC × 실제 완료율(%)` |
| **`AC` (Actual Cost)** | 현재 시점까지 실제로 지출한 총 비용 | 실제 영수증/인건비 합계 |
| **`CV = EV - AC`** (원가 차이) | 계획 가치 대비 실제 지출 차이 | `> 0` 예산 절감 (양호) / `< 0` 예산 초과 |
| **`SV = EV - PV`** (일정 차이) | 계획 일정 대비 실제 진척 차이 | `> 0` 일정 앞섬 (양호) / `< 0` 일정 지연 |
| **`CPI = EV / AC`** (원가 효율 지수) | 지출 1원당 얻은 가치 | **`> 1.0` 양호**, `< 1.0` 예산 초과 (가장 중요한 지표!) |
| **`SPI = EV / PV`** (일정 효율 지수) | 계획 대비 진행 속도 | **`> 1.0` 양호**, `< 1.0` 일정 지연 |
| **`EAC = BAC / CPI`** (현재 추세 지속 시) | 현재 원가 효율이 끝까지 유지될 때 총 예상 비용 | 전형적(Typical) 편차일 때 기본 공식 |
| **`EAC = AC + (BAC - EV)`** (일회성 편차 시) | 이번 초과가 일회성이며 남은 작업은 계획대로 진행 | 비전형적(Atypical) 편차일 때 |
| **`EAC = AC + (BAC - EV) / (CPI × SPI)`** | 원가와 일정 효율이 모두 향후 비용에 영향 | 일정 압박(Fast-tracking/Crashing) 동반 시 |
| **`ETC = EAC - AC`** | 앞으로 완료까지 추가로 필요한 예상 비용 | — |
| **`VAC = BAC - EAC`** | 완료 시점 예상 예산 차이 | `> 0` 예산 내 완료 예상 |
| **`TCPI = (BAC - EV) / (BAC - AC)`** | 목표 예산(`BAC`) 달성을 위해 남은 기간 필요한 효율 | `> 1.0` 이면 남은 효율을 더 높여야 달성 가능 |

> **🎯 실전/시험 함정**: `CPI = 0.85, SPI = 1.15`라면 **"일정은 앞서고 있으나(Ahead of schedule), 예산은 초과(Over budget)"** 상태입니다! 또한 **`EV`가 항상 4대 차이/지수 공식의 앞(왼쪽/분자)** 에 온다는 점을 기억하세요 (`EV - AC`, `EV - PV`, `EV / AC`, `EV / PV`).

---

## 4. 품질 관리 (Quality Management) & 검증 순서

### 4.1 Quality Assurance (Manage Quality) vs Control Quality vs Validate Scope

```
[인도물 생성 (Direct & Manage Project Work)]
       │
       ├── [Manage Quality (품질 보증, QA)] ── 프로세스 감사(Quality Audit) & 예방 개선!
       ▼
[1단계: Control Quality (품질 통제, QC)] ── 내부 팀이 산출물 정확성·결함 여부 검사 (Verified Deliverables)
       │
       ▼
[2단계: Validate Scope (범위 확인)] ── 고객/스폰서가 공식 인수·서명 (Accepted Deliverables)
       │
       ▼
[3단계: Close Project or Phase]
```

### 4.2 7 Basic Quality Tools (품질 7대 도구) 시험 매칭표
1. **Cause-and-Effect (Ishikawa / Fishbone) Diagram**: 결함의 **근본 원인(Root Cause)** 추적.
2. **Flowchart (Process Map)**: 프로세스 단계별 병목·실패 지점 시각화.
3. **Checksheet (Tally Sheet)**: 결함 유형별 빈도 데이터 현장 수집표.
4. **Pareto Chart**: **80/20 법칙** — 전체 결함의 80%를 일으키는 상위 20% 핵심 원인 집중 해결.
5. **Histogram**: 데이터 분포 형태(막대그래프) 파악.
6. **Control Chart (관리도)**: 프로세스 안정성 감시 (**UCL/LCL 관리 한계선** vs 고객 **Specification Limits 규격 한계선**!). 한계선 안이라도 **연속 7개 점이 평균 한쪽에 몰리면 `Rule of 7` (Out of Control — 즉시 원인 조사!)**.
7. **Scatter Diagram (산점도)**: 두 변수 간의 상관관계(양/음/무상관) 파악.

* **Cost of Quality (CoQ)**: 적합 비용(**예방 비용** 교육/설계 + **평가 비용** 테스트/검사) vs 부적합 비용(**내부 실패** 재작업/폐기 + **외부 실패** 보증 수리/리콜/평판 손실 — 가장 치명적!).
* **Preventive Action (예방)** / **Corrective Action (시정: 기준선 복귀)** / **Defect Repair (결함 수리)**.

---

## 5. 리스크(Risk) vs 이슈(Issue) · 예비비(Reserves) · 조달(Procurement)

### 5.1 리스크 정량 분석(EMV) & 5대 대응 전략

* **Risk vs Issue**: 미래의 불확실한 사건은 **Risk (Risk Register 기록, Contingency Reserve 사용)**, 이미 현재 발생한 문제는 **Issue (Issue Log 기록, Workaround/시정 조치 실행)**.
* **Expected Monetary Value (EMV) 계산**: $\text{EMV} = \text{Probability} \times \text{Impact}$
  - 예: 20% 확률로 \$100,000 손실 발생 위험($-\$20,000$) vs 30% 확률로 \$50,000 이익 기회($+\$15,000$).
* **위협(Threats) 5전략**: `Escalate`(권한 밖 상위 보고) / `Avoid`(원인 자체 제거 — 범위/일정 변경) / `Transfer`(보험·외주 계약으로 재무 책임 이전) / `Mitigate`(발생 확률·영향 감소 — 이중화/프로토타입) / `Accept`(Active: 예비비 확보 vs Passive: 무조치).
* **기회(Opportunities) 5전략**: `Escalate` / `Exploit`(반드시 실현 — 최고 인재 투입) / `Share`(파트너십/JV) / `Enhance`(확률·영향 증대) / `Accept`.
* **Contingency Reserve vs Management Reserve**:
  - `Cost Baseline = 작업 패키지 원가 + Contingency Reserve` (식별된 **Known-Unknowns** 대비, **PM 권한** 사용).
  - `Project Budget = Cost Baseline + Management Reserve` (미식별 **Unknown-Unknowns** 대비, **스폰서 승인 + Change Request** 필수).
  - **Residual Risk (잔여 리스크)**: 대응 조치 후에도 남은 리스크 / **Secondary Risk (2차 리스크)**: 대응 조치로 새로 파생된 리스크.

---

## 6. 실전 PMP 정량 계산 Lab: EVM 종합 진단 & FPIF PTA 계산

### 예제 1: EVM 상태 진단 및 EAC/TCPI 산출
- **주어진 값**: 총 예산($BAC$) = \$100,000, 현재 시점 계획 진척($PV$) = \$50,000, 실제 완료 가치($EV$) = \$40,000, 실제 지출($AC$) = \$50,000.
  1. $CV = EV - AC = 40,000 - 50,000 = -\$10,000$ (**예산 초과**)
  2. $SV = EV - PV = 40,000 - 50,000 = -\$10,000$ (**일정 지연**)
  3. $CPI = EV / AC = 40,000 / 50,000 = \mathbf{0.80}$ (1원 지출당 0.8원 가치 획득)
  4. $SPI = EV / PV = 40,000 / 50,000 = \mathbf{0.80}$ (계획 속도의 80%)
  5. **현재 추세 지속 시 예상 총 비용($EAC$)**: $EAC = BAC / CPI = 100,000 / 0.80 = \mathbf{\$125,000}$
  6. **목표 예산($BAC$) 달성을 위한 잔여 효율($TCPI$)**: $TCPI = (100,000 - 40,000) / (100,000 - 50,000) = 60,000 / 50,000 = \mathbf{1.20}$

### 예제 2: FPIF 계약 PTA (Point of Total Assumption)
- **조건**: Target Cost = \$100,000, Target Fee = \$10,000 (Target Price = \$110,000), Ceiling Price = \$122,000, Share Ratio = 80/20 (Buyer 80%, Seller 20%).
- **계산**: $\text{PTA} = \frac{122,000 - 110,000}{0.80} + 100,000 = 15,000 + 100,000 = \mathbf{\$115,000}$ (실제 원가가 \$115,000를 넘기면 초과분 100%를 판매자가 단독 부담!)
