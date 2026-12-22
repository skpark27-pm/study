# Domain IV: Business Environment — 가치 전달, 재무, 조달 계약, OCM 및 AI/ESG 거버넌스 (13%)

> **핵심 목표**: 2026년 7월 신 ECO에서 비중이 **8% → 26%로 3배 이상 확대**된 비즈니스 환경 도메인—전략적 정렬, 재무 타당성(NPV/IRR/BCR/Sunk Cost), Benefits Realization Management, 3대 조달 계약(FFP/CR/T&M + PTA), 조직 변화 관리(ADKAR/Kotter), 컴플라이언스·PMI 윤리 강령, 그리고 2026 AI·ESG 거버넌스—을 완벽히 정복합니다.

---

## 1. 전략적 정렬 · 가치 전달(Value Delivery) & 문서 계층 구조

```
[조직 전략 (Portfolio / Program)]
       │
       ├── [Business Case] ─── "왜 투자해야 하는가? (ROI, NPV, IRR, Payback)"
       ├── [Benefits Management Plan] ─── "편익(Benefits)을 언제, 누가, 어떻게 측정·유지할 것인가?"
       ▼
[Project Charter] ── 스폰서가 발행! PM 공식 권한 부여, 고수준 범위·예산·마일스톤
       │
       ▼
[Project Management Plan] ── PM이 주도해 작성! 기준선(Scope/Schedule/Cost) + 보조 계획서 통합
```

### 1.1 재무 타당성 지표 5종 & 매몰 비용(Sunk Cost) 함정

| 지표 | 정의 | 의사결정 기준 (시험 필수 암기!) |
| :--- | :--- | :--- |
| **NPV (순현재가치)** | 미래 현금흐름의 현재가치 합 - 초기 투자비 | **`NPV > 0`** 이면 채택, 여러 대안 중 **가장 큰 NPV** 선택 (**최우선 지표!**) |
| **IRR (내부수익률)** | `NPV = 0`이 되게 하는 할인율 | 자본비용보다 **높은 IRR** 선택 |
| **BCR (편익비용비)** | 총 편익 / 총 비용 | **`BCR > 1.0`** 이면 수익성 있음 (`BCR = 1.5` = 비용 1원당 1.5원 편익) |
| **Payback Period (회수기간)** | 초기 투자금을 회수하는 데 걸리는 기간 | **가장 짧은 기간** 선호 (단, 화폐의 시간가치 미반영 한계) |
| **Opportunity Cost (기회비용)** | 프로젝트 A를 선택함으로써 포기해야 하는 차선 프로젝트 B의 가치 | 예: 프로젝트 A(NPV \$50k) 선택 시 B(NPV \$40k) 포기 → 기회비용 = **\$40k** |
| **Sunk Cost (매몰 비용)** | 이미 지출되어 회수 불가능한 과거 비용 | **향후 프로젝트 지속/중단 의사결정 시 절대 고려하지 않음!** |

> **🎯 실전/시험 함정**: "이미 10억 원을 투입했는데 시장 변화로 프로젝트의 NPV가 음수(-)가 되었다. PM은 어떻게 해야 하는가?" → 매몰 비용(Sunk Cost)에 연연해 계속 진행하면 안 되며, **스폰서에게 변경된 비즈니스 케이스와 데이터를 보고해 프로젝트 조기 종료 또는 피벗(Pivot)을 권고**해야 합니다.

---

## 2. 조달 계약 유형 3대 분류 & 리스크 분담 · PTA 공식

| 계약 유형 | 세부 종류 | 비용 리스크 부담 | 적합한 상황 |
| :--- | :--- | :--- | :--- |
| **FFP (고정가격 계약)** | Firm Fixed Price (FFP), FPIF, FP-EPA | **판매자(Vendor) 부담** | 범위(Scope)가 초기부터 100% 명확하고 변경이 거의 없을 때 |
| **CR (원가정산 계약)** | CPFF, CPIF, CPAF | **구매자(Buyer) 부담** | 범위가 불확실하거나 R&D·신기술 개발처럼 변경이 빈번할 때 |
| **T&M (시간 및 자재)** | Time & Material | **공동 부담** (상한선 `NTE` 설정 권장) | 긴급 인력 보강, 초기 범위 미확정 단기 자문/스태핑 |

### 2.1 세부 계약 유형 비교 & PTA(총인수시점) 공식
- **FP-EPA (경제적 가격 조정 고정가격)**: 수년 이상 장기 계약 시 인플레이션/원자재 가격 지수 연동 허용.
- **CPPC (원가 가산 원가 비율 수수료)**: 원가가 오를수록 판매자 수수료도 오르는 최악의 구조 → **대부분의 국가/공공 조달에서 불법/금지!**
- **FPIF & PTA (Point of Total Assumption)**: 판매자가 원가 초과분의 **100%를 단독으로 떠안기 시작하는 비용 지점**입니다.
  $$\text{PTA} = \frac{\text{Ceiling Price} - \text{Target Price}}{\text{Buyer Share Ratio}} + \text{Target Cost}$$
- **분쟁 해결 순서 (Claims Administration)**: Negotiation(당사자 협상 — 최우선!) → ADR(Mediation 조정 / Arbitration 중재) → Litigation(소송 — 최후의 수단).

---

## 3. 조직 거버넌스 · EEF vs OPA · PMO · 조직 변화 관리(OCM)

### 3.1 EEF vs OPA & PMO 3대 유형
* **EEF (Enterprise Environmental Factors)**: PM이 통제할 수 없는 내·외부 제약 (법규, 시장 금리, 조직 문화, 기존 IT 인프라).
* **OPA (Organizational Process Assets)**: 조직이 축적한 활용 자산 (표준 템플릿, 과거 교훈 저장소 Lessons Learned, 변경 통제 절차).
* **PMO 3유형**: **Supportive**(템플릿 제공, 통제 낮음) / **Controlling**(표준·감사 준수 요구, 통제 중간) / **Directive**(직접 PM 배정 및 프로젝트 지휘, 통제 높음).

### 3.2 조직 변화 관리 (OCM: Organizational Change Management)
기술적으로 완벽한 시스템을 만들어도 현업 사용자가 저항해 쓰지 않으면 편익 실현(Benefits Realization)은 **0**입니다.
- **ADKAR 모델 (Prosci)**: **A**wareness(변화 필요성 인식) → **D**esire(참여 의지) → **K**nowledge(방법 학습) → **A**bility(실무 적용 능력) → **R**einforcement(유지·강화).
- **Kotter 8단계**: 긴박감 조성 → 선도 연합 구성 → 비전 수립 → 비전 전파 → 장애물 제거 → 단기 성과(Quick Wins) 창출 → 변화 가속화 → 조직 문화 정착.

---

## 4. 컴플라이언스 · PMI 윤리 강령 & 2026 ECO AI/ESG 거버넌스

### 4.1 PMI Code of Ethics (윤리 강령) 4대 핵심 가치
1. **Responsibility (책임)**: 자신의 결정과 행동, 자원 관리에 대한 책임, 실수 인정 및 즉각 보고.
2. **Respect (존중)**: 타인, 문화적 다양성, 지식재산권 존중 및 공정한 협상.
3. **Fairness (공정)**: 객관성 유지, **이해상충(Conflict of Interest) 발견 시 즉시 공개**, 편향/차별 배제.
4. **Honesty (정직)**: 진실한 상태 보고, 허위 수치·일정 조작 거부, 약속 이행.

> **🎯 실전/시험 함정**: "고객이 일정 단축을 위해 필수 안전/보안 컴플라이언스 테스트를 생략하자고 요청했다" 또는 "현지 관행이라며 관공서 담당자에게 급행료(뇌물)를 주자고 한다" → 어떤 경우에도 **법규·안전·윤리는 타협 불가**이며 정중히 거부하고 리스크와 법적 결과를 설명해야 합니다.

### 4.2 2026 ECO 신규 핵심: AI 프로젝트 & ESG 지속가능성 거버넌스
* **AI 거버넌스**: 데이터 편향성(Bias), 개인정보(GDPR/PII), 설명 가능성(XAI), 모델 드리프트 모니터링을 품질·리스크 계획에 통합하고, **AI가 생성한 일정/리스크 분석 결과라도 최종 책임은 PM과 인간에게 귀속**됩니다.
* **ESG & Green PM**: 탄소 배출 최소화, 클라우드 자원 최적화(FinOps + GreenOps), 공급망 윤리를 프로젝트 편익 실현(Benefits Realization) 지표에 포함합니다.

### 4.3 프로젝트 공식 종료(Close Project or Phase) 필수 순서
1. **인도물 공식 인수 확인 (`Validate Scope`)**: 고객/스폰서 서명(Formal Acceptance) 확보.
2. **조달 계약 종료 (`Close Procurements`)**: 미결 클레임 해결, 납품 검수 및 서면 완료 통지.
3. **최종 성과 보고서 & 교훈 아카이빙**: **Lessons Learned Register** 를 조직 프로세스 자산(**OPA**)에 영구 저장.
4. **자원 공식 해제 (Release Resources)**: 팀원·장비 해산 및 다음 배치 (**가장 마지막 단계!**).
