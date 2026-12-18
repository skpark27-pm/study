# Domain II: Process — EVM, 일정 단축, 품질 및 리스크 (41%)

> **핵심 목표**: PMP 시험에서 가장 높은 비중(41%)을 차지하는 프로세스 실행 역량—EVM 정량 계산, 일정 단축/자원 최적화, 품질→범위 검증 순서, 통합 변경 통제(CCB), 리스크 및 예비비 관리—을 완벽히 정복합니다.

---

## 1. Earned Value Management (EVM) 핵심 공식 8종 완전 정복

| 지표 / 공식 | 의미 | 판정 기준 (반드시 암기!) |
| :--- | :--- | :--- |
| **`CV = EV - AC`** (원가 차이) | 계획 가치 대비 실제 지출 차이 | `> 0` 예산 절감 (양호) / `< 0` 예산 초과 |
| **`SV = EV - PV`** (일정 차이) | 계획 일정 대비 실제 진척 차이 | `> 0` 일정 앞섬 (양호) / `< 0` 일정 지연 |
| **`CPI = EV / AC`** (원가 효율 지수) | 지출 1원당 얻은 가치 | **`> 1.0` 양호**, `< 1.0` 예산 초과 (가장 중요한 지표!) |
| **`SPI = EV / PV`** (일정 효율 지수) | 계획 대비 진행 속도 | **`> 1.0` 양호**, `< 1.0` 일정 지연 |
| **`EAC = BAC / CPI`** (현재 추세 지속 시) | 현재 원가 효율이 끝까지 유지될 때 총 예상 비용 | 전형적(Typical) 편차일 때 기본 공식 |
| **`EAC = AC + (BAC - EV)`** (일회성 편차 시) | 이번 초과가 일회성이며 남은 작업은 계획대로 진행 | 비전형적(Atypical) 편차일 때 |
| **`EAC = AC + (BAC - EV) / (CPI × SPI)`** | 원가와 일정 효율이 모두 향후 비용에 영향 | 일정 압박(Fast-tracking/Crashing) 동반 시 |
| **`TCPI = (BAC - EV) / (BAC - AC)`** | 목표 예산(`BAC`)을 맞추기 위해 남은 기간에 달성해야 할 효율 | `> 1.0` 이면 남은 기간 효율을 더 높여야 달성 가능 |

> **🎯 실전/시험 함정**: `CPI = 0.85, SPI = 1.15`라면 **"일정은 앞서고 있으나(Ahead of schedule), 예산은 초과(Over budget)"** 상태입니다! 숫자만 보고 둘 다 좋거나 나쁘다고 착각하지 마세요.

---

## 2. 일정 단축(Schedule Compression) & 자원 최적화

| 기법 구분 | 동작 방식 | 부작용 / 트레이드오프 |
| :--- | :--- | :--- |
| **Crashing (크래싱)** | 크리티컬 패스(CP) 활동에 **추가 자원/인력/비용을 투입**해 기간 단축 | **비용(Cost) 급증** (단위 기간당 비용 증가가 가장 적은 활동부터 적용) |
| **Fast-Tracking (패스트 트래킹)** | 원래 **순차(FS)** 로 진행할 작업을 **병렬/중첩(SS)** 으로 동시 실행 | **재작업(Rework) & 리스크 급증** (비용 추가는 적음) |
| **Resource Leveling (자원 평준화)** | 자원 가용량 한도를 넘지 않도록 작업 일정을 이동 | **크리티컬 패스 변경 및 프로젝트 종료일 연장 가능** |
| **Resource Smoothing (자원 스무딩)** | **여유시간(Free/Total Float) 범위 내에서만** 자원 사용량을 고르게 조정 | **종료일과 크리티컬 패스 불변** (일정 지연 불가 시 사용) |

---

## 3. 품질(Quality) vs 범위(Scope) 검증 순서 & 변경 통제

```
[인도물 생성 (Direct & Manage Project Work)]
       │
       ▼
[1단계: Control Quality (품질 통제)] ── 내부 팀이 산출물 정확성·결함 여부 검증 (Verified Deliverables)
       │
       ▼
[2단계: Validate Scope (범위 확인)] ── 고객/스폰서가 공식 인수·서명 (Accepted Deliverables)
       │
       ▼
[3단계: Close Project or Phase]
```

* **Preventive Action (예방 조치)**: 미래의 잠재적 결함 발생 확률을 낮추는 조치 (예: 교육, 체크리스트 도입).
* **Corrective Action (시정 조치)**: 현재 발생한 편차를 다시 프로젝트 계획(기준선)에 맞추는 조치.
* **Defect Repair (결함 수정)**: 품질 기준을 충족하지 못한 인도물 자체를 수리/교체하는 조치.

> **🎯 실전/시험 함정**: 고객이 인도물 인수를 거부하거나 기능 누락을 지적했다면, `Validate Scope` 전에 **`Control Quality`에서 내부 검증이 제대로 수행되었는지** 먼저 확인해야 합니다. 또한 기준선(Baseline)에 영향을 주는 모든 변경은 **구두 합의가 아닌 공식 Change Request → CCB 승인**을 거쳐야 합니다.

---

## 4. 리스크(Risk) vs 이슈(Issue) & 예비비(Reserves)

| 구분 | Risk (리스크 — 미래 불확실성) | Issue (이슈 — 현재 이미 발생) |
| :--- | :--- | :--- |
| **기록 문서** | **Risk Register (리스크 등록부)** | **Issue Log (이슈 로그)** |
| **예비비 사용** | **Contingency Reserve (우발 예비비)** | Workaround / 시정 조치 실행 |
| **대응 전략 (위협)** | **Escalate / Avoid / Transfer / Mitigate / Accept** | 즉시 책임자 지정, 해결 기한 설정 및 실행 |

* **Contingency Reserve (우발 예비비)**: 식별된 리스크(**Known-Unknowns**) 대응용. **Cost Baseline에 포함**되며, **PM이 직접 승인·집행** 가능.
* **Management Reserve (관리 예비비)**: 미식별 리스크(**Unknown-Unknowns**) 대응용. Cost Baseline에는 미포함(Project Budget에는 포함)되며, **스폰서/경영진 승인 + Change Request**가 필요.
* **Residual Risk (잔여 리스크)**: 리스크 대응 후에도 여전히 남아 있는 리스크.
* **Secondary Risk (2차 리스크)**: 리스크 대응 조치의 결과로 **새롭게 파생**된 리스크 (예: 클라우드 백업 서버 증설 후 동기화 지연 리스크 발생).
