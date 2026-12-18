# Domain 1 & 2: 보안·리스크 관리 및 자산 보안 (26%)

> **Domain 1 (16%)** 은 CISSP 전체 시험에서 가장 비중이 높은 도메인으로, 보안 거버넌스·리스크 관리·비즈니스 연속성(BCP)·법규 준수의 토대를 다룹니다. **Domain 2 (10%)** 는 데이터와 자산의 생명주기 전반에 걸친 분류, 소유권, 보호 및 안전한 폐기 절차를 검증합니다.

---

## 1. 보안 거버넌스, 정책 계층 및 CIA Triad

### 정보보안의 3대 핵심 목표 (CIA Triad) + α
- **기밀성 (Confidentiality)**: 인가되지 않은 주체에게 정보가 노출되지 않도록 보호 (암호화, 접근통제, 마스킹).
- **무결성 (Integrity)**: 데이터가 인가되지 않은 방식으로 변경·훼손되지 않았음을 보장 (해시, 전자서명, HMAC, 직무분리).
- **가용성 (Availability)**: 인가된 사용자가 필요한 시점에 적시에 시스템과 데이터에 접근 가능 (이중화, RAID, 백업, DDoS 방어).
- **확장 개념**: **진정성(Authenticity)** 과 **부인방지(Non-repudiation)** 는 전자서명·감사 로그를 통해 행위 주체를 증명합니다.

### 보안 문서 계층 구조 (Governance Hierarchy)
| 문서 유형 | 성격 및 구속력 | 작성 주체 및 특징 |
| :--- | :---: | :--- |
| **Policy (정책)** | **최상위 · 강제(Mandatory)** | 경영진(CISO/이사회) 승인. 조직의 보안 방향과 경영 의지 선언 (기술 비의존적, 고수준). |
| **Standard (표준)** | **강제(Mandatory)** | 정책을 구체화한 필수 기술·절차 기준 (예: "비밀번호는 최소 14자 이상, AES-256 사용"). |
| **Baseline (기준선)** | **강제(Mandatory)** | 모든 시스템에 공통 적용되는 최소 보안 설정 요구사항 (예: CIS Benchmark 기반 OS 하드닝). |
| **Guideline (지침)** | **권고(Advisory/Optional)** | 유연한 모범 사례(Best Practice). 환경에 따라 조정 가능하며 강제성이 없음. |
| **Procedure (절차/SOP)** | **강제(단계별 지침)** | 특정 작업을 수행하기 위한 구체적·순차적 실행 매뉴얼 (Step-by-step). |

> **🎯 실전/시험 함정**: 시험에서 "특정 벤더나 OS에 종속되지 않고 경영진의 의지를 반영하며 모든 직원이 의무적으로 따라야 하는 최상위 문서"를 물으면 **Policy**가 정답입니다. 반면 "상황에 따라 예외 적용이 가능한 권고 사항"은 **Guideline**입니다.

---

## 2. 정량적·정성적 리스크 분석 및 리스크 대응 전략

리스크(Risk)는 **위협(Threat)이 취약점(Vulnerability)을 악용하여 자산(Asset)에 피해를 입힐 가능성과 영향도**(`Risk = Threat × Vulnerability × Impact`)로 정의됩니다.

### 정량적 리스크 분석 핵심 공식 (Quantitative Risk Analysis)
```text
1. 단일 예상 손실 (SLE: Single Loss Expectancy)
   SLE = AV (Asset Value, 자산 가치) × EF (Exposure Factor, 노출 계수 0~100%)

2. 연간 예상 손실 (ALE: Annualized Loss Expectancy)
   ALE = SLE × ARO (Annualized Rate of Occurrence, 연간 발생 빈도)

3. 보안 통제 가치 (Safeguard Value / Cost-Benefit Analysis)
   Safeguard Value = (ALE_before - ALE_after) - ACS (Annualized Cost of Safeguard)
   * Safeguard Value > 0 인 경우에만 경제적 투자 타당성 성립!
```

| 분석 방식 | 장점 | 단점 | 적합한 상황 |
| :--- | :--- | :--- | :--- |
| **정량적 (Quantitative)** | 화폐 가치($)로 ROI/비용편익 명확히 산출, 경영진 설득 용이 | 자산가치(AV)·ARO 산정 주관적, 계산 시간·비용 과다 | 대규모 자본 투자 결정, 보험 가입 산정 |
| **정성적 (Qualitative)** | 직관적(상/중/하), 빠른 수행, 무형 자산(평판·사기) 평가 가능 | 객관적 화폐 수치 부재, 비용편익 분석(CBA) 불가 | 델파이 기법, 시나리오 기반 워크숍, 초기 리스크 식별 |

### 리스크 대응 4대 전략 (Risk Treatment)
1. **완화 (Mitigation / Reduction)**: 보안 통제(방화벽, MFA, 암호화)를 구현하여 리스크를 수용 가능 수준 이하로 낮춤. (통제 후 남는 리스크가 **잔여 리스크(Residual Risk)**).
2. **전가 (Transference / Sharing)**: 사이버 보험 가입, 아웃소싱을 통해 재무적 손실 책임을 제3자에게 이전. (**주의: 법적·규제적 최종 책임(Accountability)은 전가 불가!**)
3. **회피 (Avoidance)**: 리스크가 너무 커서 해당 사업·기능·서비스 자체를 중단하거나 철수.
4. **수용 (Acceptance)**: 통제 비용(ACS)이 예상 손실(ALE)보다 크거나 리스크가 허용 범위(Risk Appetite) 내일 때 공식 승인 하에 감수.

---

## 3. 비즈니스 연속성(BCP) 및 재해 복구(DRP)

**BCP(Business Continuity Planning)** 는 재해 시에도 핵심 비즈니스가 중단되지 않도록 유지하는 상위 전략이며, **DRP(Disaster Recovery Planning)** 는 IT 인프라와 시스템을 정상 복구하는 기술적 하위 계획입니다.

### 핵심 연속성 지표 및 부등식
- **RPO (Recovery Point Objective)**: 허용 가능한 최대 데이터 손실 시점(시간). 백업 주기를 결정함 (예: RPO 1시간 = 최소 1시간마다 백업).
- **RTO (Recovery Time Objective)**: 중단 후 시스템·서비스를 목표 수준까지 복구하는 데 걸리는 최대 허용 시간.
- **WRT (Work Recovery Time)**: 시스템 복구(RTO) 완료 후 데이터 무결성 검증 및 실제 업무를 재개하기까지 걸리는 시간.
- **MTD / MTPD (Maximum Tolerable Downtime)**: 조직이 치명적 손실 없이 버틸 수 있는 절대적 최대 중단 허용 시간.

```text
핵심 부등식:  MTD (MTPD)  ≥  RTO  +  WRT
예시: MTD = 8시간, RTO = 5시간이라면, WRT는 최대 3시간 이내여야 비즈니스 생존 가능!
```

### 재해 복구 사이트 및 테스트 유형 비교
| 복구 사이트 유형 | 구축 상태 | 복구 속도 (RTO) | 비용 | 특징 |
| :--- | :--- | :---: | :---: | :--- |
| **Hot Site** | 하드웨어·SW·실시간 데이터 완벽 구비 | 수 분 ~ 수 시간 | 최고 | 즉시 전환 가능, 실시간 미러링 |
| **Warm Site** | 하드웨어·네트워크 구비, 최신 데이터 백업 복원 필요 | 수 시간 ~ 수 일 | 중간 | 비용과 속도의 균형 |
| **Cold Site** | 공간·전력·냉방만 존재 (장비 없음) | 수 일 ~ 수 주 | 최저 | 장기 재해 대비, 장비 조달 시간 필요 |

**DRP 테스트 5단계 (낮은 위험 → 높은 위험 순)**:
1. **Checklist (체크리스트 검토)** → 2. **Structured Walk-through / Tabletop (도상 훈련)** → 3. **Simulation (모의 훈련)** → 4. **Parallel Test (병행 테스트: 백업 사이트 가동, 운영계 유지)** → 5. **Full Interruption Test (전면 중단 테스트: 실제 운영계 중단 후 전환, 가장 현실적이나 위험 최대)**.

> **🎯 실전/시험 함정**: BCP/DRP 프로세스에서 가장 먼저 수행해야 하는 것은 **BIA(Business Impact Analysis, 비즈니스 영향 분석)** 이며, BIA의 핵심 산출물이 바로 **핵심 자산 식별과 RPO/RTO/MTD 산정**입니다. 또한 전면 중단 테스트(Full Interruption)는 경영진의 명시적 승인 없이 절대 단독 실행해서는 안 됩니다.

---

## 4. 자산 보안 (Domain 2): 데이터 역할, 분류 및 안전한 폐기

### 데이터 보안 핵심 역할 (Data Roles)
| 역할 | 핵심 책임 |
| :--- | :--- |
| **Data Owner (데이터 소유자)** | 일반적으로 **고위 경영진(Senior Management)**. 데이터 분류 등급 결정, 접근 정책 승인, 최종 법적 책임(**Accountability**). |
| **Data Custodian / Steward (관리자)** | 소유자의 정책에 따라 실제 백업, 암호화, 패치, 접근 권한 부여를 수행하는 **IT/보안 담당자**. |
| **Data Processor vs Controller (GDPR)** | **Controller**는 개인정보 처리 목적과 수단을 결정(발주사), **Processor**는 Controller를 대신해 데이터를 처리(클라우드/아웃소싱 업체). |

### NIST SP 800-88 미디어 삭제 (Media Sanitization) 3단계
1. **Clear (삭제)**: 논리적 기법(0 또는 난수 덮어쓰기)으로 일반 사용자 도구를 통한 복구 차단. **동일 보안 등급 내 매체 재사용 시** 적합.
2. **Purge (정화)**: 실험실 수준의 고급 포렌식 기법으로도 복구 불가능하게 만드는 물리/논리 기법. **매체를 조직 외부로 반출하거나 다른 보안 등급으로 재사용 시** 필수.
   - HDD(자기 매체): **Degaussing (탈자)** 가능.
   - **SSD / 플래시 메모리 / 클라우드**: 자기장이 통하지 않으므로 Degaussing 무효! **Cryptographic Erasure (암호화 키 파기)** 또는 블록 소거(Secure Erase)가 유일한 Purge 수단.
3. **Destroy (파기)**: 소각(Incineration), 분쇄(Shredding), 용해, 천공 등 매체를 물리적으로 완전히 파괴하여 재사용 불가.

> **🎯 실전/시험 함정**: "기밀 데이터가 저장된 **SSD**를 폐기 또는 외부 반납할 때 가장 적절한 방법은?"이라는 문제에서 **Degaussing**을 고르면 오답입니다. SSD는 자기 매체가 아니므로 **Cryptographic Erasure(Crypto-shredding)** 또는 물리적 분쇄(Shredding/Pulverizing)가 정답입니다.


---

## 5. 실전 CISSP 정량 위험 계산 & 암호화·접근통제 심화 요약표

### 5.1 정량적 위험 분석(ALE) 실전 계산 예제
- **시나리오**: 자산 가치($AV$) = \$500,000, 화재 발생 시 40% 손실($EF = 0.40$), 연간 발생률($ARO$) = 0.1(10년에 1회).
  1. $SLE = AV \times EF = \$500,000 \times 0.40 = \$200,000$
  2. $ALE_{\text{before}} = SLE \times ARO = \$200,000 \times 0.1 = \$20,000/\text{year}$
  3. 연간 유지비 \$8,000인 스프링클러 도입 후 $ARO$가 0.02로 감소 → $ALE_{\text{after}} = \$200,000 \times 0.02 = \$4,000$
  4. **통제 가치(Value of Safeguard)** = $\$20,000 - \$4,000 - \$8,000 = +\$8,000$ (도입 타당!)

### 5.2 접근 통제 모델(DAC · MAC · RBAC · ABAC) 비교
| 모델 | 권한 결정 주체 | 핵심 특징 및 대표 구현 |
| :--- | :--- | :--- |
| **DAC** (임의적) | 리소스 소유자(Owner) | ACL, POSIX `chmod` — 유연하나 트로이 목마 공격에 취약 |
| **MAC** (강제적) | 시스템 중앙 정책(Labels) | **Bell-LaPadula (기밀성: No Read Up, No Write Down)** / **Biba (무결성: No Read Down, No Write Up)** |
| **RBAC** (역할 기반) | 직무 역할(Role) | 기업 조직도 매핑, 직무 분리(SoD) 구현 용이 |
| **ABAC** (속성 기반) | 주체·객체·환경 속성 | 시간, 위치, 디바이스 상태, 부서 태그 동적 평가 (Zero Trust 표준) |
