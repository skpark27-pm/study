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


---

## 7. EVM 다기간(Multi-Period) 누적 사례 완주 Lab

단일 시점 스냅샷뿐 아니라 **시계열 추이에서 EAC 4대 공식과 TCPI 두 가지 변형**을 비교 판정하는 문제는 PMP 고난도 계산 문항의 핵심입니다.

### 7.1 월별 누적 진척 사례 (총 예산 $BAC = \$200,000$, 4개월 프로젝트)

| 시점 | 누적 계획가치 ($PV$) | 누적 획득가치 ($EV$) | 누적 실제원가 ($AC$) | $CV$ ($EV-AC$) | $SV$ ($EV-PV$) | $CPI$ ($EV/AC$) | $SPI$ ($EV/PV$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1개월 말** | \$40,000 | \$40,000 | \$42,000 | $-\$2,000$ | \$0 | 0.95 | 1.00 |
| **2개월 말** | \$100,000 | \$80,000 | \$100,000 | $-\$20,000$ | $-\$20,000$ | **0.80** | **0.80** |
| **3개월 말 (현재)** | \$150,000 | \$120,000 | \$160,000 | $-\$40,000$ | $-\$30,000$ | **0.75** | **0.80** |

* **3개월 말 상태 진단**: $CPI = 0.75 < 1.0$(예산 25% 초과 추세), $SPI = 0.80 < 1.0$(계획 대비 20% 지연). 즉 **예산 초과(Over Budget) + 일정 지연(Behind Schedule)** 의 이중 위기입니다.

### 7.2 상황에 따른 EAC 4가지 공식 비교 & ETC / VAC / TCPI 산출

현재 시점(3개월 말: $BAC = 200,000$, $EV = 120,000$, $AC = 160,000$, $CPI = 0.75$, $SPI = 0.80$)에서 시나리오별로 선택해야 하는 EAC 공식이 완전히 달라집니다.

| 시나리오 조건 (문제 단서) | 적용 공식 | 계산 과정 및 결과 ($EAC$) | $ETC = EAC - AC$ | $VAC = BAC - EAC$ |
| :--- | :--- | :--- | :---: | :---: |
| **1. 현재 원가 추세 지속 (Typical)** | $EAC = \frac{BAC}{CPI}$ | $200,000 / 0.75 = \mathbf{\$266,667}$ | \$106,667 | $-\$66,667$ |
| **2. 일회성 사고, 잔여는 계획대로 (Atypical)** | $EAC = AC + (BAC - EV)$ | $160,000 + (200,000 - 120,000) = \mathbf{\$240,000}$ | \$80,000 | $-\$40,000$ |
| **3. 원가와 일정 압박 모두 반영 (CPI × SPI)** | $EAC = AC + \frac{BAC - EV}{CPI \times SPI}$ | $160,000 + \frac{80,000}{0.75 \times 0.80} = 160,000 + 133,333 = \mathbf{\$293,333}$ | \$133,333 | $-\$93,333$ |
| **4. 기존 추정 신뢰 불가, 바닥부터 재추정** | $EAC = AC + \text{Bottom-up ETC}$ | 잔여 작업 재견적 결과 $\text{New ETC} = \$95,000$ → $\mathbf{\$255,000}$ | \$95,000 | $-\$55,000$ |

### 7.3 $\text{TCPI}_{BAC}$ vs $\text{TCPI}_{EAC}$ 판정 기준
* **원래 목표 예산($BAC = \$200,000$) 달성 시 필요한 잔여 효율**:
  $$\text{TCPI}_{BAC} = \frac{BAC - EV}{BAC - AC} = \frac{200,000 - 120,000}{200,000 - 160,000} = \frac{80,000}{40,000} = \mathbf{2.00}$$
  → 남은 기간 동안 지출 1달러당 2달러의 가치를 내야 하므로(현재 $CPI = 0.75$ 대비 2.67배 향상 필요) **사실상 $BAC$ 내 완료 불가능!**
* **수정된 목표 예산($EAC = \$266,667$)이 스폰서에게 승인되었을 때**:
  $$\text{TCPI}_{EAC} = \frac{BAC - EV}{EAC - AC} = \frac{200,000 - 120,000}{266,667 - 160,000} = \frac{80,000}{106,667} = \mathbf{0.75}$$
  → 현재 효율($0.75$)만 유지해도 수정된 예산은 달성 가능합니다.
* **시험 해석 원칙**: $TCPI > 1.0$이면 목표 달성이 **더 어려움(Harder to complete)**, $TCPI < 1.0$이면 **더 여유로움(Easier to complete)** 을 의미합니다.

---

## 8. CPM 전진·후진 계산, Float 3종 & Crashing Cost-Slope Lab

### 8.1 네트워크 다이어그램 전진/후진 패스 & Float 계산 예제

다음 6개 활동(A~F)으로 구성된 프로젝트 네트워크를 분석해 봅시다.

| 활동 | 선행 활동 | 정상 기간(일) | ES | EF | LS | LF | Total Float ($LS-ES$) | Free Float ($\min(ES_{\text{후행}})-EF$) | Critical Path 여부 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | — | 4 | 0 | 4 | 0 | 4 | **0** | 0 | **Yes** |
| **B** | A | 6 | 4 | 10 | 4 | 10 | **0** | 0 | **Yes** |
| **C** | A | 3 | 4 | 7 | 7 | 10 | **3** | 0 (D의 ES=7) | No |
| **D** | C | 2 | 7 | 9 | 10 | 12 | **3** | 3 (F의 ES=12) | No |
| **E** | B | 2 | 10 | 12 | 10 | 12 | **0** | 0 | **Yes** |
| **F** | D, E | 5 | 12 | 17 | 12 | 17 | **0** | 0 | **Yes** |

* **전진 계산 (Forward Pass)**: 합류점(Merge Node) `F`에서는 선행 활동 `D(EF=9)`와 `E(EF=12)` 중 **최댓값(`max`) = 12** 를 `ES`로 선택합니다. 프로젝트 총 기간은 **17일**, Critical Path는 **`A → B → E → F`** 입니다.
* **후진 계산 (Backward Pass)**: 분기점(Burst Node) `A`에서는 후행 활동 `B(LS=4)`와 `C(LS=7)` 중 **최솟값(`min`) = 4** 를 `LF`로 선택합니다.
* **Total Float vs Free Float vs Project Float**:
  - 활동 `C`는 **Total Float = 3일**이지만, 바로 뒤 활동 `D`의 $ES=7$이므로 `C`가 1일이라도 늦어지면 `D`의 시작이 밀립니다. 따라서 **`C`의 Free Float = 0일**입니다! 반면 `D`는 `F`의 $ES=12$에 영향을 주지 않고 3일 늦출 수 있으므로 **`D`의 Free Float = 3일**입니다.
  - **Project Float**: 고객 계약 마감일이 20일이고 네트워크 완료일이 17일이라면, 프로젝트 전체의 여분 **3일**이 Project Float입니다.

### 8.2 Crashing Cost-Slope 계산 & 최적 일정 단축

스폰서가 프로젝트 기간을 **17일 → 15일(2일 단축)** 로 줄이되 **추가 비용을 최소화**하라고 지시했습니다. 각 활동의 단축 데이터는 다음과 같습니다.

$$\text{Cost Slope (일당 추가 비용)} = \frac{\text{Crash Cost} - \text{Normal Cost}}{\text{Normal Time} - \text{Crash Time}}$$

| 활동 | CP 여부 | 정상 기간 → 최소 기간 | 최대 단축 가능 | 정상 원가 → 크래시 원가 | Cost Slope (1일당 비용) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **A** | **CP** | 4일 → 3일 | 1일 | \$4,000 → \$5,500 | **\$1,500 / 일** |
| **B** | **CP** | 6일 → 4일 | 2일 | \$6,000 → \$8,000 | **\$1,000 / 일** *(최저!)* |
| **C** | No | 3일 → 2일 | 1일 | \$3,000 → \$3,600 | \$600 / 일 |
| **E** | **CP** | 2일 → 1일 | 1일 | \$2,000 → \$4,000 | \$2,000 / 일 |
| **F** | **CP** | 5일 → 3일 | 2일 | \$5,000 → \$9,000 | \$2,000 / 일 |

* **실행 순서**:
  1. 비주공정(`C`)은 단축해도 총 기간이 줄지 않으므로 **절대 크래싱하지 않습니다!** (`$600` 함정 주의)
  2. 주공정(`A, B, E, F`) 중 Cost Slope가 가장 싼 **`B`(\$1,000/일)** 를 2일 단축하면, 경로 `A-B-E-F`는 15일이 되고 보조 경로 `A-C-D-F`는 14일이므로 새로운 크리티컬 패스 역전 없이 **총 추가 비용 \$2,000**으로 15일 달성 완료!
  3. **만약 두 경로가 동시에 15일로 같아져 추가 단축이 필요하다면**, 그 시점부터는 **두 경로를 동시에 1일씩 단축**하거나 공통 활동(`A` 또는 `F`)을 단축해야 총 기간이 줄어듭니다.

---

## 9. 품질 관리 7대 도구 심화 & CoQ 정량 손익 · Rule of 7

### 9.1 Control Chart(관리도) 경계선 해석 및 Rule of 7
* **Specification Limits (USL/LSL, 규격 한계선)**: 고객 또는 계약이 요구하는 허용 공차(Voice of the Customer). 이 선을 벗어나면 불량품(Defect)입니다.
* **Control Limits (UCL/LCL, 관리 한계선)**: 프로세스 자체의 평균($\mu$) 기준 보통 **$\pm 3\sigma$** 범위(Voice of the Process). **항상 규격 한계선(USL/LSL)보다 안쪽에 위치**해야 안전합니다.
* **Out of Control 판정 2대 조건**:
  1. 단 1개의 데이터라도 `UCL` 또는 `LCL` 바깥으로 벗어남.
  2. 한계선 안쪽에 있더라도 **연속 7개 이상의 점이 평균선(Mean) 한쪽(위 또는 아래)에 위치(`Rule of 7`)** → 무작위 변이(Common Cause)가 아닌 **특수 원인(Assignable/Special Cause)** 이 개입했으므로 즉시 작업을 멈추고 근본 원인을 조사해야 합니다!

### 9.2 Cost of Quality (CoQ) 트레이드오프 사례
* 사전 예방 비용(설계 리뷰, TDD 자동화 테스트 구축)에 **\$20,000**을 투자하지 않고 출시를 강행했다가 운영 중 결제 오류로 **외부 실패 비용(고객 보상 + 긴급 패치 + 신뢰 하락) \$180,000**이 발생했다면, 총 CoQ가 9배 폭증한 전형적 사례입니다.

---

## 10. 조달 계약 정산 비교 Lab & 통합 변경 통제(CCB) vs 백로그 정제

### 10.1 FPIF vs CPIF vs CPFF 실제 정산 금액 계산 비교

동일한 조건(**Target Cost = \$100,000**, **Target Fee = \$10,000**, **Target Price = \$110,000**, **Share Ratio = 80/20 [Buyer 80% / Seller 20%]**)에서 FPIF 계약(**Ceiling Price = \$122,000**, $\text{PTA} = \$115,000$)일 때 실제 원가별 최종 지불 금액은 다음과 같습니다.

| 실제 원가 (Actual Cost) | 원가 차이 (Target - Actual) | 구매자 분담 / 판매자 수수료 조정 | 구매자 최종 지불액 (Price) | 판매자 순이익 (Fee) | 핵심 판정 |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **\$90,000** *(절감)* | $+\$10,000$ | 판매자 20% 보너스 ($+\$2,000$) | \$90,000 + \$12,000 = **\$102,000** | **\$12,000** | 양측 모두 이익 (Win-Win) |
| **\$110,000** *(초과)* | $-\$10,000$ | 판매자 20% 페널티 ($-\$2,000$) | \$110,000 + \$8,000 = **\$118,000** | **\$8,000** | Ceiling(\$122k) 미만 구간 |
| **\$115,000** *(PTA 도달)* | $-\$15,000$ | 판매자 20% 페널티 ($-\$3,000$) | \$115,000 + \$7,000 = **\$122,000** | **\$7,000** | **Ceiling Price 도달!** |
| **\$125,000** *(PTA 초과)* | $-\$25,000$ | 구매자는 **Ceiling \$122,000** 한도만 지불! | **\$122,000** *(상한 고정)* | **-\$3,000** *(적자!)* | 초과분 100% 판매자 부담 |

### 10.2 통합 변경 통제(CCB) vs 애자일 백로그 정제(Backlog Refinement) 비교

| 비교 항목 | Predictive (통합 변경 통제 · CCB) | Agile (Product Backlog Refinement) | Hybrid (규제/계약 + 애자일 실행) |
| :--- | :--- | :--- | :--- |
| **변경에 대한 태도** | 기준선(Baseline) 보호, 엄격한 공식 통제 | 변화를 경쟁 우위로 환영, 지속적 재우선순위화 | 상위 계약/마일스톤은 CCB, 세부 기능은 Backlog |
| **요구사항 추가 요청 시** | Change Request 접수 → 영향 분석 → **CCB 승인** | **PO에게 전달** → Product Backlog 등록 및 가치 순위 조정 | 릴리스 예산/기한 영향 없으면 PO 조정, 초과 시 CCB |
| **긴급 변경 발생 시** | Emergency CCB 소집 후 사후 문서화 | 진행 중인 Sprint Goal 훼손 불가 시 다음 스프린트 배치 | 안전/보안 결함은 즉시 핫픽스(DoD 준수), 신기능은 다음 반복 |

---

## 11. 정량 리스크 분석 Lab: EMV 의사결정 트리 & Monte Carlo 해석

### 11.1 Decision Tree(의사결정 트리) & EMV 기대값 계산

신규 결제 모듈을 **사내 직접 개발(Build)** 할지 **기존 모듈 고도화(Upgrade)** 할지 결정해야 합니다.

1. **대안 A: 신규 사내 개발 (투자비 = \$120,000)**
   - 강한 수요(확률 60%): 수익 \$300,000
   - 약한 수요(확률 40%): 수익 \$100,000
   - 기대 총수익 = $(0.6 \times 300,000) + (0.4 \times 100,000) = \$180,000 + \$40,000 = \$220,000$
   - **순 EMV (Net EMV)** = $\$220,000 - \$120,000 = \mathbf{+\$100,000}$
2. **대안 B: 기존 모듈 고도화 (투자비 = \$50,000)**
   - 강한 수요(확률 60%): 수익 \$200,000
   - 약한 수요(확률 40%): 수익 \$90,000
   - 기대 총수익 = $(0.6 \times 200,000) + (0.4 \times 90,000) = \$120,000 + \$36,000 = \$156,000$
   - **순 EMV (Net EMV)** = $\$156,000 - \$50,000 = \mathbf{+\$106,000}$ *(우위!)*

→ 단순 매출 기댓값은 Build가 크지만 투자비를 차감한 **순 EMV는 Upgrade(+\$106,000)가 더 높으므로 대안 B를 선택**합니다! (**주의**: 트리 계산 시 초기 투자 비용 차감을 빠뜨리는 함정에 유의하세요.)

### 11.2 Monte Carlo 시뮬레이션 결과 해석과 예비비 산정
* 10,000회 무작위 시뮬레이션 결과:
  - **P50 (50% 신뢰 수준)**: 총 원가 \$1.00M / 완료일 180일 (단순 결정론적 합산과 유사하나 위험 수준 50%)
  - **P80 (80% 신뢰 수준)**: 총 원가 \$1.15M / 완료일 205일
* **실전 해석**: 조직의 위험 수용도가 낮아 80% 이상의 달성 확신을 원한다면, 기본 추정치 \$1.00M에 **Contingency Reserve \$0.15M(15%)** 과 **일정 버퍼 25일**을 반영해 기준선을 설정해야 합니다.

> **🎯 실전/시험 함정 4선 (Domain II 심화)**
> 1. **이슈와 리스크 혼동**: "핵심 서버 벤더가 어제 파산해 부품 납품이 중단되었다"는 이미 발생한 **Issue(Issue Log 기록 + 대응 실행)** 이지, 미래 확률의 Risk가 아닙니다.
> 2. **Gold Plating 유혹**: "개발자가 고객을 기쁘게 하려고 승인 없이 대시보드 다크모드와 엑셀 내보내기를 추가했다" → 고객 만족 활동이 아니라 **제거·통제해야 할 Gold Plating** 입니다.
> 3. **Contingency vs Management Reserve 오용**: 식별되지 않았던 돌발 규제 개정에 대응하기 위해 Management Reserve를 쓰려면 PM이 임의로 쓰지 말고 **스폰서 승인 및 공식 Change Request** 를 거쳐 Cost Baseline으로 이관해야 합니다.
> 4. **품질과 범위 검증 역전**: 고객이 데모 자리에서 산출물을 보고 서명하려 할 때, 내부 테스트(`Control Quality`)가 아직 안 끝났다면 **먼저 `Control Quality`를 완료한 뒤 `Validate Scope`** 로 넘겨야 합니다.


---

## 12. 프로젝트 종결(Closing) · 단계 게이트(Phase Gate) · 행정적 마감 완전 해부

PMP 시험에서 프로젝트/단계 종결(`Close Project or Phase`)은 단순히 "축하 파티 후 종료"가 아니라 **엄격한 법적·재무적·행정적 순서**를 따르는 핵심 프로세스입니다.

### 12.1 정상 종결 vs 조기 중단(Early Termination) 실행 순서

| 구분 | 정상 종결 (Normal Closure) | 조기 중단 / 취소 (Early Termination / Cancellation) |
| :--- | :--- | :--- |
| **발생 원인** | 모든 프로젝트 목표·인도물 달성 및 고객 최종 인수 완료 | 비즈니스 니즈 소멸(시장 변화), 예산 고갈, 규제 금지, 기술적 불가능성 판명 |
| **필수 1차 확인** | 모든 범위가 `Validate Scope`를 통과해 공식 서명(`Formal Acceptance`)을 받았는지 검증 | 중단 시점까지 완료된 작업과 미완료 작업의 수준·진척도를 공식 문서화 (`Close Project or Phase` 프로세스는 **중단 시에도 반드시 수행!**) |
| **조달 계약 정리** | **계약 종결(`Close Procurements`)을 프로젝트 종결보다 먼저 완료** (미지급 정산, 클레임 해소, 보증 조건 확정) | 계약상 해지 통보(Termination for Convenience vs Cause), 기성분 정산 및 산출물 반환 |
| **지식 & 자원** | `Final Report` 작성 → `Lessons Learned` OPA 이관 → `Project Charter`/기록 아카이빙 → **마지막에 팀 자원 해제(Release Team)** | 중단 사유와 교훈(`Lessons Learned`)을 철저히 기록해 향후 투자 실패 방지 → 계약 정리 → 팀 자원 해제 |

> **시험 절대 함정**: "프로젝트가 스폰서 지시로 중도 취소되었으므로 `Close Project or Phase` 프로세스를 생략하고 즉시 팀원을 다른 프로젝트로 재배치한다" → **오답!** 조기 취소일수록 완료된 부분의 인수와 사유 기록, 계약 정산, 교훈 축적, 공식 자원 해제를 반드시 수행해야 합니다.

### 12.2 Phase Gate (Stage-Gate / Kill Point) 의사결정 프레임워크

대규모 프로젝트나 불확실성이 큰 R&D 프로젝트는 단계별 전환 시점에 **Phase Gate(Kill Point)** 를 두어 비즈니스 타당성을 재검증합니다.
* **검토 투입물**: 현 단계 산출물, 업데이트된 `Business Case` 및 `Benefits Management Plan`, `Risk Register`, 잔여 예산·일정 예측(`EAC`, `TCPI`).
* **가능한 4가지 의사결정**: ① 다음 단계 진행(`Go`), ② 조건부 진행(`Proceed with Modifications`), ③ 추가 검증 보류(`Hold`), ④ 프로젝트 중단(`Kill / Terminate`).
* **Sunk Cost Fallacy(매몰 비용의 오류) 경계**: 이미 투입한 50억 원은 회수 불가능한 매몰 비용(`Sunk Cost`)입니다. Phase Gate에서는 "지금까지 얼마를 썼는가"가 아니라 **"앞으로 추가 투입할 비용 대비 향후 회수할 편익(`NPV`)이 양(+)인가"** 만으로 계속 여부를 결정해야 합니다.

---

## 13. 자원 평준화(Resource Leveling) vs 자원 평활화(Resource Smoothing) & 다중 프로젝트 자원 경합 Lab

일정 네트워크 분석(`CPM`)으로 계산된 이론적 최단 기간은 **무한한 자원(Unlimited Resources)** 을 가정합니다. 현실의 자원 한계(예: 시니어 보안 엔지니어 2명만 가용)를 반영할 때 사용하는 두 기법의 차이는 시험 단골 계산·개념 문제입니다.

### 13.1 Leveling vs Smoothing 수치 비교 Lab

**실전 예제 조건**:
* 작업 A(기간 4일, ES=0, EF=4, Critical Path, 인력 2명/일 필요)
* 작업 B(기간 2일, ES=0, EF=2, Total Float=2일, 인력 2명/일 필요)
* 작업 C(기간 2일, 선행=B, ES=2, EF=4, Total Float=2일, 인력 1명/일 필요)
* **현재 Day 1~2의 총 인력 수요**: 작업 A(2명) + 작업 B(2명) = **4명/일**. 하지만 회사가 보유한 최대 인력은 **3명/일**로 제한되어 있습니다.

| 기법 | 적용 로직 및 조건 | 이 예제에서의 실행 결과 | Critical Path / 종료일 변화 |
| :--- | :--- | :--- | :--- |
| **Resource Leveling (자원 평준화)** | 자원 제약(최대 3명)을 맞추기 위해 **Float를 초과하더라도** 작업을 뒤로 이동. 주간 투입 인력 변동폭도 최소화 | 작업 B를 작업 A가 끝난 Day 5~6으로 이동(또는 작업 A 자체 지연). Day 1~4는 A(2명)+C(불가, 선행 B 때문) 대신 구조 재조정 → 결과적으로 B가 Day 5~6, C가 Day 7~8에 수행 | **프로젝트 전체 종료일이 Day 4 → Day 8로 연장될 수 있음 (Critical Path 변경 가능!)** |
| **Resource Smoothing (자원 평활화)** | **프로젝트 종료일과 Critical Path를 절대 변경하지 않는 범위(각 작업의 Free/Total Float 이내)** 에서만 자원을 분산 | 작업 B와 C의 Total Float(2일) 범위 안에서만 이동 가능하므로 Day 1~2의 4명 초과를 완전히 해소할 수 없음 (부분 완화만 가능) | **Critical Path 및 프로젝트 종료일 불변 (절대 연장 안 됨)** |

### 13.2 Critical Chain Method (CCM) & 3대 버퍼 관리

* **개념**: 전통적 CPM이 개별 작업마다 불필요한 안전 여유(Padding)를 숨겨두는 **Student Syndrome(마감 임박 착수)** 과 **Parkinson's Law(주어진 시간만큼 작업 팽창)** 를 유발하는 문제를 해결하기 위해, 개별 작업 추정치에서 안전 여유를 제거(50% 신뢰도 추정)하고 이를 모아 **집중 버퍼(Buffer)** 로 관리하는 기법입니다.
* **3대 버퍼 구조**:
  1. **Project Buffer**: Critical Chain(자원 제약을 고려한 최장 경로)의 맨 끝에 배치해 전체 프로젝트 납기 보호.
  2. **Feeding Buffer**: 비핵심 경로(Non-Critical Chain)가 Critical Chain에 합류하는 지점 직전에 배치해 합류 지연 흡수.
  3. **Resource Buffer**: Critical Chain 상의 핵심 희소 자원 투입 직전에 배치하는 사전 경보(실제 시간 추가가 아닌 준비 알림).

---

## 14. 통계적 품질 관리(SPC) · Six Sigma(DMAIC) · 디자인 포 익스페리먼트(DOE) 심화

### 14.1 Six Sigma(DMAIC), 공정능력지수(Cp/Cpk) 및 샘플링 비교

| 개념 / 지표 | 핵심 원리 및 수치 기준 | PMP 시험 실전 해석 포인트 |
| :--- | :--- | :--- |
| **DMAIC 5단계** | **D**efine → **M**easure → **A**nalyze → **I**mprove → **C**ontrol | 기존 프로세스의 결함 제거·개선 프레임워크 (신규 설계는 **DMADV / DFSS**) |
| **Control Limit vs Spec Limit** | **관리 한계(UCL/LCL)** 는 공정 데이터의 $\pm 3\sigma$ (공정의 목소리); **규격 한계(USL/LSL)** 는 고객 계약 기준(고객의 목소리) | Control Limit이 Spec Limit **안쪽**에 있어야 정상 공정이 불량품을 내지 않음. Spec은 넘지 않았으나 Control Limit을 벗어나면 **Out of Control**로 조사 필요 |
| **$C_p$ vs $C_{pk}$** | $C_p = \frac{USL - LSL}{6\sigma}$ (산포 능력), $C_{pk}$는 평균 치우침(Centering)까지 반영한 실제 공정능력 | $C_p = 1.5$인데 $C_{pk} = 0.7$이라면 공정의 산포는 좁지만 **평균이 규격 한계 한쪽으로 심하게 쏠려 불량이 발생 중**임을 의미 |
| **Attribute vs Variable Sampling** | **계수형(Attribute)**: 합격/불합격(Pass/Fail) 이산 판정; **계량형(Variable)**: 길이·응답속도(ms)·무게 등 연속 척도 측정 | "결함 유무만 판정" → Attribute; "규격 중심에서 얼마나 떨어져 있는지 추세 파악" → Variable |
| **Design of Experiments (DOE)** | 한 번에 변수 하나씩 바꾸지 않고 **여러 변수(요인) 조합을 동시에 체계적으로 변경**해 최적 조건과 상호작용(Interaction) 도출 | 어떤 파라미터 조합이 품질과 원가를 동시에 최적화하는지 통계적으로 찾는 기법 (`Plan Quality Management`에서 활용) |

### 14.2 전통 7대 품질 도구 vs 신(New) 7대 품질 관리 및 계획 도구

시험에서 "정량적 수치 차트"와 "정성적 아이디어·우선순위 구조화 도구"를 구분해 묻는 경우가 많습니다.

* **기존 7대 기본 도구 (7 Basic Quality Tools — 수치·결함 추적 중심)**:
  * Cause-and-Effect(Fishbone), Flowchart, Check Sheet, Pareto Chart, Histogram, Control Chart, Scatter Diagram.
* **신 7대 품질 관리 도구 (7 Quality Management & Control Tools — 기획·관계·의사결정 중심)**:
  1. **Affinity Diagram (친화도법)**: 브레인스토밍으로 모은 수많은 아이디어를 유사 주제별로 그룹핑.
  2. **PDPC (Process Decision Program Chart)**: 목표 달성 경로에서 발생할 수 있는 **잠재적 장애와 비상 대응책**을 사전에 나무 구조로 예측.
  3. **Interrelationship Digraph (연관도법)**: 복잡하게 얽힌 문제들 간의 인과관계 화살표를 그려 핵심 근본 원인(화살표가 가장 많이 나가는 노드) 도출.
  4. **Tree Diagram (계통도)**: WBS, RBS처럼 상위 목표를 세부 실행 수단으로 계층 분해.
  5. **Prioritization Matrix (우선순위 매트릭스)**: 다수의 대안을 가중치 기준(비용, 효과, 위험)으로 점수화해 순위 결정.
  6. **Matrix Diagram (매트릭스 도표)**: 두 개 이상의 요소 그룹 간 상관 강도 표시 (예: 요구사항 vs 테스트 케이스 매핑).
  7. **Activity Network Diagram (화살표 도표)**: CPM/PERT와 유사한 작업 순서·경로 도식화.

---

## 15. 통합 실전 계산·문서 추적 종합 Lab (WBS · RTM · Change Log · Issue Log · Risk Register)

실전 시험에서는 하나의 복합 사건이 여러 지식 영역(범위·일정·원가·리스크·조달)에 연쇄 충격을 줄 때 **어떤 문서를 어떤 순서로 업데이트하는지**를 묻습니다.

### 15.1 복합 시나리오 완주 Lab: 규제 변경 + 벤더 지연 + 예산 압박

**상황 설정**:
* 총 예산 `BAC = $1,000,000`, 관리 예비비 `Management Reserve = $100,000` (총 프로젝트 자금 = `$1,100,000`).
* 6개월 시점 누적 성과: `PV = $500,000`, `EV = $450,000`, `AC = $520,000`.
* 이때 정부의 신규 개인정보 암호화 규제(사전 `Risk Register`에 **미등록된 Known-Unknown이 아닌 Unknown-Unknown** 사건)가 발효되어 필수 보안 모듈 추가(`+$80,000`, 기간 `+3주`)가 불가피해졌습니다. 동시에 핵심 API 벤더가 약속된 납기를 어겨(`Issue` 발생) 일정이 흔들리고 있습니다.

**단계별 정량 진단 및 문서 추적 해법**:
1. **현 시점 EVM 건전성 진단**:
   * $CV = 450,000 - 520,000 = -\$70,000$ (예산 초과), $SV = 450,000 - 500,000 = -\$50,000$ (일정 지연).
   * $CPI = \frac{450,000}{520,000} \approx 0.865$, $SPI = \frac{450,000}{500,000} = 0.90$.
2. **예비비 인출 규칙 & Change Request 처리**:
   * 신규 암호화 규제는 사전에 식별되지 않은 미지의 리스크(`Unknown-Unknown`)이자 **프로젝트 범위 변경**에 해당합니다.
   * 따라서 PM이 `Contingency Reserve`를 임의 사용할 수 없으며, ① 영향 분석 후 **통합 변경 통제(CCB)** 에 공식 `Change Request`를 제출해야 합니다.
   * CCB 및 스폰서 승인 시 `Management Reserve`에서 `$80,000`을 이관하여 **`Cost Baseline` (`BAC`)을 `$1,000,000 → $1,080,000`으로 상향 개정**합니다! (`Management Reserve` 잔액은 `$20,000`으로 감소).
3. **변경 승인 직후 문서 업데이트 연쇄 순서**:
   * `Change Log`에 승인 이력 기록 → `Scope Baseline` (Scope Statement, WBS, WBS Dictionary) 및 `RTM`(Requirements Traceability Matrix)에 새 보안 요구사항 추가 → `Schedule Baseline` · `Cost Baseline` 갱신 → 벤더 지연 건은 이미 발생한 문제이므로 `Risk Register`가 아닌 **`Issue Log`** 에 등록하고 담당자·기한 지정 → `Contract` 변경 필요 시 공식 조달 변경 절차(Contract Change Control System) 실행.
4. **변경 후 재산출된 목표 효율(`TCPI`) 점검**:
   * 만약 스폰서가 기존 `BAC`($1,000,000) 유지를 고집하고 `$80,000` 추가 자금을 안 준다면? $TCPI = \frac{1,000,000 - 450,000}{1,000,000 - 520,000} = \frac{550,000}{480,000} \approx 1.146$. 현재 $CPI = 0.865$인 팀이 남은 기간 `1.146`으로 효율을 32% 이상 급상승시키는 것은 비현실적이므로 스폰서에게 `EAC` 재승인 또는 범위 축소를 데이터로 설득해야 합니다.
   * 승인되어 `BAC = $1,080,000`이 된 경우(현재까지 추가 범위 EV는 아직 0, 추후 수행): $TCPI = \frac{1,080,000 - 450,000}{1,080,000 - 520,000} = \frac{630,000}{560,000} = 1.125$. 여전히 현재 효율(0.865)보다 높으므로, **원가 절감·리팩토링·일정 재조정 대책**을 함께 수립해야 합니다.
