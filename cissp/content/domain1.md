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

---

## 6. 리스크 관리 프레임워크 심화: NIST RMF & ISO/IEC 표준 정렬

### 6.1 NIST RMF (SP 800-37 Rev.2) 7단계 생명주기
NIST Risk Management Framework(RMF)는 조직의 정보시스템 구축부터 폐기까지 보안과 프라이버시 리스크를 통합 관리하는 7단계 순환 프로세스입니다.

```text
[0. Prepare (준비)]
  ↓ 조직 차원의 리스크 관리 전략·역할·공통 통제 식별
[1. Categorize (분류 — FIPS 199)]
  ↓ 시스템·정보 유형의 CIA 영향도 평가 (Low / Moderate / High)
[2. Select (선정 — NIST SP 800-53)]
  ↓ 분류 등급 기반 베이스라인 통제 선정 및 환경 맞춤형 조정(Tailoring)
[3. Implement (구현)]
  ↓ 선정된 보안·프라이버시 통제 구현 및 SSP(시스템 보안 계획) 문서화
[4. Assess (평가 — NIST SP 800-53A)]
  ↓ 독립 평가자(SCA)가 통제 설계·구현의 효과성 검증 (SAR 작성)
[5. Authorize (인가 — ATO)]
  ↓ 인가 책임자(AO)가 잔여 리스크 수용 여부 결정 및 운영 인가(ATO) 발급
[6. Monitor (지속 모니터링)]
  ↓ 변경 관리, 지속적 통제 평가, POA&M(조치 계획) 추적
```

- **FIPS 199 High-Water Mark 원칙**: 시스템이 처리하는 정보의 기밀성(C), 무결성(I), 가용성(A) 영향도 중 **가장 높은 등급(Maximum)** 이 해당 시스템의 전체 보안 등급이 됩니다. 예: `(C=Low, I=Moderate, A=High)` → 시스템 전체 등급은 **High**입니다.
- **핵심 역할 분리**: **System Owner**는 시스템 운영·보안 구현을 책임지고, **Security Control Assessor (SCA)** 는 독립적으로 통제를 평가하며, **Authorizing Official (AO)** 은 고위 경영진으로서 잔여 리스크를 공식 수용하고 운영 인가(**ATO: Authority to Operate**)를 부여할 최종 권한을 가집니다.

### 6.2 국제 리스크·거버넌스 프레임워크 비교
| 프레임워크 / 표준 | 핵심 목적 및 초점 | CISSP 시험 출제 포인트 |
| :--- | :--- | :--- |
| **ISO/IEC 27001** | 정보보호경영시스템(**ISMS**) 구축·인증 요구사항 | PDCA(Plan-Do-Check-Act) 및 지속적 개선, Annex A 통제 목록 |
| **ISO/IEC 27005** | 정보보안 리스크 관리 세부 지침 | ISO 27001의 리스크 평가·처리(Risk Assessment/Treatment) 방법론 제공 |
| **ISO 31000** | 전사적 범용 리스크 관리 표준 | 산업·분야 무관한 공통 리스크 원칙 및 프로세스 프레임워크 |
| **NIST CSF 2.0** | 사이버보안 역량 성숙도 및 소통 프레임워크 | **6대 기능**: **Govern**(최상위 거버넌스) · Identify · Protect · Detect · Respond · Recover |
| **COSO ERM / COBIT** | 기업 내부통제(COSO) 및 IT 거버넌스(COBIT) | 비즈니스 목표와 IT 프로세스 정렬, 재무·운영 감사(SOX 연계) |

### 6.3 리스크 수용 한계 지표 및 2차 리스크
- **Risk Appetite (위험 성향)**: 조직이 전략적 목표를 달성하기 위해 기꺼이 감수하고자 하는 **고수준의 광범위한 리스크 총량** (이사회·경영진 결정).
- **Risk Tolerance (위험 허용치)**: 특정 사업 단위나 프로젝트에서 위험 성향 대비 허용 가능한 **구체적 편차 범위** (예: "연간 가동률 목표 99.9%, 허용 편차 ±0.05%").
- **Risk Capacity (위험 수용 한계)**: 조직이 파산이나 생존 위협 없이 물리적·재무적으로 감당할 수 있는 **절대적 최대 한계치** (`Capacity ≥ Tolerance`).
- **Secondary Risk (2차 리스크)**: 기존 리스크를 완화하기 위해 새로운 보안 통제를 도입했을 때 **새롭게 파생되는 리스크** (예: 전사 암호화 도입 시 키 분실로 인한 가용성 상실 리스크).

---

## 7. 정량적 리스크 분석 다중 시나리오 & 보안 통제 3×7 매트릭스

### 7.1 복합 정량적 리스크 계산 워크스루 (대안 비교)
단일 자산에 여러 위협이 존재하거나 두 가지 통제 대안을 비교할 때는 각 위협별 $ALE$ 를 산출한 뒤 **Safeguard Value(순편익)** 가 가장 큰 대안을 선택합니다.

- **전제 조건**: 핵심 ERP 데이터센터 서버군 자산 가치 $AV = \$1,200,000$.
- **위협 A (랜섬웨어 감염)**: 발생 시 업무 데이터 50% 손실($EF = 0.50$), 연간 발생률 $ARO = 0.25$ (4년에 1회).
  - $SLE_A = \$1,200,000 \times 0.50 = \$600,000$
  - $ALE_{A,\text{before}} = \$600,000 \times 0.25 = \$150,000/\text{year}$
- **통제 대안 비교**:
  - **대안 1 (EDR + 불변 백업)**: 연간 통제 비용 $ACS_1 = \$35,000$. 도입 후 $EF$가 10%($0.10$)로, $ARO$가 $0.10$으로 감소.
    - $SLE_{A,\text{after1}} = \$1,200,000 \times 0.10 = \$120,000$
    - $ALE_{A,\text{after1}} = \$120,000 \times 0.10 = \$12,000/\text{year}$
    - **Safeguard Value 1** $= (\$150,000 - \$12,000) - \$35,000 = +\$103,000/\text{year}$ ✅ (최적 투자!)
  - **대안 2 (고가 전용 하드웨어 이중 격리망)**: $ACS_2 = \$160,000$. 도입 후 $ALE_{A,\text{after2}} = \$0$ (완전 차단 가정).
    - **Safeguard Value 2** $= (\$150,000 - \$0) - \$160,000 = -\$10,000/\text{year}$ ❌ (통제 비용이 기대 손실보다 크므로 **경제적 타당성 없음**)

> **핵심 원칙**: Total Risk = Threats × Vulnerabilities × Asset Value 이며, `Residual Risk = Total Risk - Controls Gap`입니다. 리스크가 완전히 0이 되는 대안이라도 $ACS > ALE_{\text{before}}$ 이면 경영진은 해당 통제를 도입해서는 안 됩니다.

### 7.2 보안 통제 기능(7종) × 구현 방식(3종) 심화 매트릭스
| 통제 기능 (Function) | 목적 및 시점 | 관리적 (Administrative) | 기술적/논리적 (Technical) | 물리적 (Physical) |
| :--- | :--- | :--- | :--- | :--- |
| **Preventive (예방)** | 사고 발생 **사전 차단** | 직무분리(SoD), 보안 교육, 신원조회 | 방화벽, MFA, 암호화, IPS 차단 | 출입통제 배지, 볼라드, Mantrap |
| **Detective (탐지)** | 진행 중/발생 후 **발견** | 감사 로그 리뷰, 의무 휴가(Mandatory Vacation) | IDS, SIEM 경보, FIM(무결성 감시) | CCTV, 동작 감지기(Motion Sensor) |
| **Corrective (교정)** | 사고 피해 **수정·복원** | IR 사고 대응 절차 실행 | 자동 백신 치료, 패치 적용, 계정 잠금 | 소화기 분사, 예비 발전기 자동 가동 |
| **Deterrent (억제)** | 공격 의도 **심리적 단념** | 징계 정책 공지, 법적 경고 배너 | 로그인 경고 배너(Warning Banner) | 경고 표지판, 가시적 감시 카메라, 경비견 |
| **Recovery (복구)** | 정상 운영 **상태 재개** | DRP/BCP 발동, 대체 사이트 전환 | 클린 백업 복원, 클러스터 페일오버 | Hot/Warm Site 이전, 하드웨어 교체 |
| **Compensating (보상)** | 표준 통제 불가 시 **대체 완화** | 레거시 앱 미패치 시 수동 모니터링 강화 | 패치 불가 서버 앞단 가상 패치(WAF/IPS) | 구형 서버실 잠금장치 대신 전담 경비 배치 |
| **Directive (지시)** | 바람직한 행위 **명시적 안내** | 보안 정책(Policy), SOP 배포 | "비밀번호 14자 이상" 입력 안내 UI | "출입증 패용 의무"·"비상구" 표지판 |

---

## 8. 공급망 리스크 관리(SCRM), 제3자 계약 및 법률·프라이버시

### 8.1 공급망 리스크 관리 (SCRM, NIST SP 800-161)
현대 기업은 자체 시스템보다 **제3자(Third-party) 벤더와 제4자(Fourth-party, 벤더의 하위 공급업체)** 를 통한 연쇄 침해에 크게 노출되어 있습니다.
- **SBOM (Software Bill of Materials)**: 소프트웨어에 포함된 모든 오픈소스·상용 라이브러리, 버전, 의존성 트리를 표준 포맷(**SPDX**, **CycloneDX**)으로 기록한 명세서입니다. 신규 CVE 발생 시 영향 범위를 즉시 추적할 수 있습니다.
- **하드웨어·펌웨어 무결성**: 신뢰할 수 있는 공급업체 선정, 위변조 방지 봉인(Tamper-evident Seal), 출고 시 펌웨어 해시 검증, 단일 벤더 종속(Vendor Lock-in) 회피가 필수입니다.
- **벤더 생명주기 관리**: 사전 실사(SOC 2 Type II 검토·보안 질의서) → 계약 내 보안 조항(침해 통지 시간, 감사권) 명시 → 지속 모니터링 → **계약 종료 시 데이터 반환 및 NIST SP 800-88 Purge/Crypto-shredding 인증서 수령**.

### 8.2 제3자 계약 및 거버넌스 문서 비교
| 문서 약어 | 정식 명칭 | 법적 구속력 및 핵심 용도 |
| :--- | :--- | :--- |
| **SLA** | Service Level Agreement | 가용성(예: 99.95%), MTTR, 장애 배상 기준 등 **측정 가능한 서비스 품질 및 페널티** 명시 (법적 구속력 있음) |
| **OLA** | Operational Level Agreement | 동일 조직 **내부 부서 간** 지원 수준 합의 (예: 네트워크팀 ↔ 보안관제팀 간 티켓 처리 시간) |
| **MOU / MOA** | Memorandum of Understanding / Agreement | 양측의 협력 의향과 공동 목표·책임을 기술. **MOU는 통상 비구속적(Non-binding) 의향서**이나, MOA는 조건에 따라 구속력을 가질 수 있음 |
| **ISA** | Interconnection Security Agreement | 두 조직의 IT 시스템/네트워크를 상호 연결할 때 적용할 **기술적 보안 요구사항**(포트, 암호화, 방화벽) 명시 (주로 MOU와 한 쌍) |
| **BPA** | Business Partnership Agreement | 합작 투자·전략적 제휴 시 손익 분배, 책임, 종료 조건을 규정한 **법적 구속력 있는 상업 계약** |
| **NDA** | Non-Disclosure Agreement | 기밀 정보(영업비밀, 감사 결과 등)의 외부 유출 금지 계약 (일방향/쌍방향) |
| **DPA** | Data Processing Agreement | GDPR 등에서 **Controller(위탁자)와 Processor(수탁자)** 간 개인정보 처리 범위·보안 의무·재위탁 제한을 명시한 법적 계약 |

### 8.3 법 체계 3분류 및 글로벌 프라이버시·규제
| 법 분류 | 주체 및 목적 | 입증 기준 (Standard of Proof) | 처벌 및 구제 수단 |
| :--- | :--- | :--- | :--- |
| **Criminal Law (형법)** | 국가(검찰) vs 개인/법인 — 사회 질서 파괴 범죄 처벌 | **Beyond a reasonable doubt** (합리적 의심의 여지 없음, 가장 엄격) | 징역형, 벌금, 사회봉사 |
| **Civil / Tort Law (민법/불법행위)** | 개인/법인 vs 개인/법인 — 계약 위반·과실 손해 배상 | **Preponderance of the evidence** (증거의 우월성, 50% 초과 개연성) | 손해배상(보상적/징벌적), 가처분 명령 |
| **Administrative Law (행정/규제법)** | 정부 규제기관(FTC, SEC, GDPR 감독기구) vs 규제 대상 기업 | 합리적 근거 및 규정 위반 입증 | 과징금(행정벌), 영업 정지, 시정 명령 |

- **글로벌 프라이버시 & 컴플라이언스 핵심**:
  - **GDPR (EU)**: 개인정보 침해 인지 후 **72시간 이내** 감독기구 통지, DPO(정보보호책임자) 지정, 역외 이전 시 **적정성 결정(Adequacy Decision)** 또는 **SCC(표준계약조항)** 필수, 정보주체 권리(열람, 정정, 삭제/잊힐 권리, 이동권).
  - **CCPA / CPRA (캘리포니아)**: 개인정보 판매·공유 거부권(Opt-out), 삭제권, 민감정보 처리 제한권 부여.
  - **HIPAA (미국 의료)**: PHI(보호대상 건강정보) 보호. **Covered Entity**(병원·보험사)가 외부 업체(**Business Associate**)에 위탁 시 **BAA(Business Associate Agreement)** 체결 필수.
  - **PCI-DSS v4.0**: 카드소지자 데이터 환경(**CDE**) 네트워크 격리, 저장 시 PAN 암호화/토큰화, CVV/CVC(인증값)는 **승인 후 절대 저장 금지**.

### 8.4 지식재산권 (Intellectual Property) 4대 분류
| IP 유형 | 보호 대상 | 핵심 요건 및 등록 여부 | 보호 기간 및 시험 함정 |
| :--- | :--- | :--- | :--- |
| **Patent (특허)** | 새로운 발명, 장치, 공정, 비즈니스 로직 | 신규성·진보성·산업상 이용가능성. **상세 기술 공개(Public Disclosure) 필수** | 출원일로부터 **20년** 독점. 기술 공개 후 만료 시 누구나 사용 가능 |
| **Copyright (저작권)** | 아이디어의 **구체적 표현물** (소스코드, 문서, 음악, UI 디자인) | 창작 즉시 자동 발생 (등록 시 소송·손해배상 유리). **아이디어·알고리즘 자체는 보호 불가** | 개인 사후 70년 / 법인 95년(미국 기준) |
| **Trademark (상표권)** | 브랜드명, 로고, 슬로건 등 출처 식별 표지 | 상거래 내 지속 사용 및 식별력 (등록 기호 `®`, 미등록 `™`) | 10년 단위 **계속 갱신 시 영구 보호** 가능 |
| **Trade Secret (영업비밀)** | 비공개 독점 정보 (알고리즘, 고객 목록, 제조 레시피) | ① 비밀성(비공개), ② 경제적 가치, ③ **비밀 유지를 위한 합리적 보호 노력(NDA/접근통제)** | 비밀이 유지되는 한 **무기한(영구)** 보호. 역공학(Reverse Engineering)이나 독립 발명에는 무력 |

---

## 9. BCP/DRP 심화 & 자산 생명주기·데이터 역할 확장

### 9.1 BIA 6단계 및 고가용성·백업 전송 기법
BCP 프로젝트는 ① **프로젝트 착수 및 범위 설정** → ② **BIA(비즈니스 영향 분석)** → ③ **복구 전략 수립** → ④ **계획 개발** → ⑤ **테스트·훈련·교육** → ⑥ **유지관리 및 지속 개선** 순으로 진행됩니다.

- **데이터 복제 및 백업 전송 기법**:
  - **Electronic Vaulting (전자 금고)**: 배치(Batch) 단위로 변경된 파일이나 백업 데이터를 원격 오프사이트 스토리지로 전송 (일정 지연 존재).
  - **Remote Journaling (원격 저널링)**: 트랜잭션 로그(Journal)만 실시간 또는 준실시간으로 원격지에 전송하여 **RPO를 수 분 이내로 단축**.
  - **Database Shadowing (DB 섀도잉)**: 두 개 이상의 원격 사이트 DB에 데이터를 **실시간 동시 기록(Mirroring)** 하여 RPO≈0에 가깝게 유지 (비용 최고).
- **Reciprocal Agreement (상호 협정)의 함정**: 두 회사가 재해 시 서로의 전산실 자원을 빌려주기로 합의하는 가장 저렴한 전략이나, **① 하드웨어/SW 구성 불일치, ② 지역적 대규모 재해 시 동시 피해 발생, ③ 용량 부족** 때문에 실무·시험에서 최선의 대안으로 거의 인정되지 않습니다.

### 9.2 자산 생명주기 및 데이터 역할 세분화
| 역할 | 정의 및 권한 범위 | 실무 예시 |
| :--- | :--- | :--- |
| **Data Owner** | 데이터 자산에 대한 **최종 법적·경영적 책임(Accountability)** 보유자 | 부사장·사업본부장 — 데이터 기밀 등급 지정, 접근 기준 승인 |
| **Data Controller** | 개인정보 처리의 **목적(Why)과 수단(How)** 을 결정하는 법인/주체 | 고객 정보를 수집하는 핀테크·이커머스 기업 본사 |
| **Data Processor** | Controller의 지시에 따라 데이터를 **위탁 처리**하는 제3자 | AWS, Azure, 외부 급여 대행 SaaS 업체 |
| **Data Custodian** | Owner의 정책에 따라 **기술적 보호(백업·암호화·권한 설정)** 를 수행 | DBA, 클라우드 인프라 엔지니어, 보안 운영자 |
| **Data Steward** | 데이터의 **품질·정확성·메타데이터·표준화·규정 준수**를 일상 관리 | 데이터 거버넌스 매니저 (데이터 포맷·품질 검증) |

### 9.3 SSD 잔존 데이터(Data Remanence)와 Crypto-Shredding 원리
- **SSD에서 Clear(덮어쓰기)가 실패하는 이유**: 플래시 메모리(NAND)는 **Wear Leveling(수명 균등화)** 과 **Over-provisioning(예비 영역)** 알고리즘 때문에 OS가 특정 논리 블록(LBA)을 덮어쓰더라도 실제 물리적 셀(PBA)에는 이전 기밀 데이터가 그대로 잔존합니다.
- **Degaussing이 실패하는 이유**: Degaussing은 강한 자기장으로 자기 디스크(HDD, 자기 테이프)의 자성 배열을 파괴하는 기술이므로, 전기적 전하(Floating Gate)를 사용하는 **SSD/NVMe/USB 플래시에는 전혀 효과가 없습니다.**
- **유일한 안전 해결책**: 저장 시점부터 데이터를 강력한 대칭키(AES-256)로 암호화하고 폐기 시 해당 **암호화 키(DEK/KEK)만 완전히 소거하는 Cryptographic Erasure (Crypto-shredding)** 를 수행하거나, 제조사 표준 **NVMe Format / ATA Secure Erase(Purge)** 또는 **물리적 파쇄(Destroy, 2mm 이하 미세 분쇄)** 를 적용해야 합니다. 클라우드 멀티테넌시 환경에서는 물리적 디스크 파쇄가 불가능하므로 **Crypto-shredding이 사실상의 표준 Purge 기법**입니다.

### 9.4 ISC2 윤리강령 (Code of Ethics) 4대 원칙 (우선순위 순)
ISC2 회원은 시험 및 실무 윤리 딜레마에서 **반드시 아래 번호 순서대로 우선순위**를 적용합니다.
1. **Protect society, the common good, necessary public trust and confidence, and the infrastructure** (사회, 공익, 공공의 신뢰, 핵심 인프라 보호 — 최우선!)
2. **Act honorably, honestly, justly, responsibly, and legally** (명예롭고 정직하며 공정하고 책임감 있고 합법적으로 행동)
3. **Provide diligent and competent service to principals** (의뢰인·고용주에게 성실하고 유능한 서비스 제공)
4. **Advance and protect the profession** (보안 전문직의 발전 및 명예 보호)

---

## 10. 🎯 실전/시험 함정: Domain 1 & 2 고난도 함정 10선

1. **윤리강령 충돌**: 상사(Principal)가 불법적인 해킹이나 심각한 공공 안전 결함 은폐를 지시했다면, **3번(의뢰인에 대한 성실)** 보다 **1번(사회·공익 보호)** 및 **2번(합법적 행동)** 이 절대 우선합니다.
2. **인수합병(M&A) 시 가장 먼저 할 일**: 두 기업이 합병할 때 기술적 네트워크 연동이나 방화벽 통합보다 **법적·규제적 요구사항 검토 및 보안 정책·위험 성향(Risk Appetite) 정렬(Due Diligence)** 이 최우선입니다.
3. **리스크 전가(Transference)의 한계**: 사이버 보험으로 금전적 배상은 전가할 수 있지만, **법적·규제적 최종 책임(Accountability)과 기업 평판 손실은 절대 제3자에게 전가할 수 없습니다.**
4. **FIPS 199 시스템 분류**: 기밀성(Low), 무결성(Low), 가용성(High)인 시스템의 전체 보안 등급은 평균인 Moderate가 아니라 **High-Water Mark 원칙에 따라 High**입니다.
5. **BCP/DRP 첫 단계**: 경영진 후원(Sponsorship)과 프로젝트 범위 승인 직후, 실질적 연속성 계획에서 가장 먼저 수행하는 분석은 **BIA (Business Impact Analysis)** 입니다.
6. **MTD 계산 함정**: `RTO = 4시간`, `WRT = 2시간`이면 서비스가 실제로 업무를 재개할 수 있는 최소 시간은 `6시간`이므로, `MTD`는 반드시 **6시간 이상**이어야 합니다 (`MTD >= RTO + WRT`).
7. **SSD 및 클라우드 폐기**: 클라우드 스토리지 볼륨이나 SSD를 반납·폐기할 때 **Degaussing**이나 단순 **0 덮어쓰기(Clear)** 를 선택하면 오답이며, **Cryptographic Erasure (Crypto-shredding)** 가 정답입니다.
8. **Data Owner vs Custodian**: 데이터베이스 백업 스크립트 오류로 복구가 실패했을 때 **운영 책임(Responsibility)** 은 Custodian에게 있으나, **최종 책임(Accountability)** 은 여전히 Data Owner(경영진)에게 있습니다.
9. **Trade Secret vs Patent**: 소스코드나 알고리즘을 외부에 **공개하지 않고 영구적으로 독점**하려면 Patent(20년 후 공개/만료)나 Copyright(표현만 보호)가 아니라 **Trade Secret(영업비밀)** + NDA로 보호해야 합니다.
10. **보안 문서 계층**: "모든 서버에 TLS 1.3 이상을 적용해야 한다"는 구체적·강제적 기술 기준은 Policy가 아니라 **Standard**이며, "클라우드 구축 시 2FA 적용을 권장한다"는 선택적 권고는 **Guideline**입니다.


---

## 11. 보안 거버넌스 프레임워크 심화: COBIT · SABSA · TOGAF · PCI-DSS & GDPR 실전 매핑

CISSP Domain 1에서는 보안이 기술 부서의 고립된 활동이 아니라 **비즈니스 목표(Business Objectives)를 가능하게 하는 거버넌스 기능**임을 검증합니다.

### 11.1 4대 엔터프라이즈 거버넌스·아키텍처 프레임워크 비교

| 프레임워크 | 핵심 초점 및 철학 | CISSP 시험 출제 포인트 |
| :--- | :--- | :--- |
| **COBIT (ISACA)** | IT 거버넌스와 경영(Management)을 분리하고 비즈니스 목표와 IT 프로세스를 정렬 | 거버넌스("평가·지시·모니터링", EDM)와 관리("계획·구축·실행·모니터링", PBRM)의 명확한 역할 분리 |
| **SABSA** | **비즈니스 요구사항에서 출발하는 리스크 기반 보안 아키텍처** (6계층: Contextual → Conceptual → Logical → Physical → Component → Operational) | "기술 솔루션을 먼저 고르지 않고 비즈니스 속성(Business Attributes)부터 도출하는 톱다운(Top-Down) 보안 아키텍처" |
| **TOGAF (ADM)** | 전사 엔터프라이즈 아키텍처(EA) 개발 방법론 (Business · Data · Application · Technology 계층) | IT 아키텍처 변경 수명주기(ADM) 전 단계에 보안을 내재화 |
| **COSO** | 전사적 내부 통제(Internal Control) 및 사기 방지, 재무 보고 신뢰성 프레임워크 | SOX 컴플라이언스 및 경영진의 내부 통제 환경 평가 기준 |

### 11.2 GDPR & PCI-DSS 실무 거버넌스 핵심 통제

* **GDPR (EU 일반 개인정보보호법)**:
  * **72시간 침해 통지 의무**: 개인정보 침해 인지 후 지체 없이, 늦어도 **72시간 이내**에 감독기관(Supervisory Authority)에 보고해야 하며, 정보주체에게 고위험이 예상되면 당사자에게도 통지해야 합니다.
  * **정보주체 권리(DSR)**: 열람권, 정정권, **삭제권(Right to Erasure / Forgotten)**, 처리 제한권, 데이터 이동권(Data Portability). 백업·아카이브에 담긴 데이터 삭제 요청 시 `Crypto-shredding`(키 파기)이 현실적 해법이 됩니다.
  * **DPIA (Data Protection Impact Assessment)**: 대규모 민감정보 처리나 신기술(AI 프로파일링) 도입 전 필수 수행하는 개인정보 영향평가.
* **PCI-DSS v4.0 (지불카드 산업 보안 표준)**:
  * **CDE(Cardholder Data Environment) 범위 축소(Scope Reduction)**: 모든 기업 서버를 PCI-DSS 감사를 받게 하는 대신, 네트워크 망분리(Segmentation), **Tokenization**, P2PE(Point-to-Point Encryption)를 적용해 카드번호(PAN)가 저장·처리·전송되는 영역만 격리하는 것이 최우선 전략입니다.

---

## 12. 인력 보안(Personnel Security) · 사회공학 방어 & 비우호적 퇴직(Hostile Termination) 플레이북

기술적 방화벽보다 사람의 실수와 악의적 내부자(Insider Threat)가 조직에 훨씬 치명적인 리스크를 가합니다.

### 12.1 고용 수명주기 4단계 보안 통제

1. **채용 전 (Pre-Employment Screening)**:
   * 지원자의 동의 하에 경력·학력·신원 조회(Background Check) 수행, 이해충돌 확인, 권한 수준이 높은 직무(시스템 관리자, 보안팀)일수록 더 엄격한 검증(Vetting) 적용.
2. **온보딩 및 재직 중 (Onboarding & Ongoing)**:
   * **NDA(비밀유지협약)** 및 **AUP(허용 가능 사용 정책)** 서명 의무화.
   * **직무 분리(Separation of Duties, SoD)** 로 단일 인원이 사기를 완결하지 못하게 차단(예: 개발자 ≠ 프로덕션 배포 승인자, 발주자 ≠ 대금 지급 승인자).
   * **최소 권한(Least Privilege)** + 정기적 **접근권한 재인증(Access Recertification)** + **강제 휴가(Mandatory Vacation) 및 직무 순환(Job Rotation)** 으로 은닉된 횡령·백도어 적발.
3. **퇴직 및 직무 이동 (Termination & Transfer)**:
   * **우호적 퇴직(Friendly Termination)**: 사전 고지, 인수인계, 자산 반납, 퇴직 면담(Exit Interview), 계정 비활성화.
   * **비우호적 해고(Hostile / Involuntary Termination) 필수 순서**:
     1. 인사팀 통보 **직전 또는 동시**에 IT/보안팀이 모든 계정(AD, VPN, Cloud, SSO, 배지 출입권한)을 **즉시 비활성화(Disable, 감사 추적 보존을 위해 Delete 금지!)**.
     2. 통보 즉시 보안/인사 담당자가 동석해 **사내 시스템 접근을 차단**한 상태에서 회사 노트북·토큰·출입증 회수 및 에스코트 퇴장.
     3. 공유 계정·서비스 비밀번호·API 키 교체 및 퇴직 전 대량 파일 다운로드/외부 메일 전송 DLP 로그 사후 감사.

---

## 13. 자산 보안(Domain 2) 실전 아키텍처 Lab: 데이터 분류 · DLP · 프라이버시 공학

### 13.1 정부/군사(Military) vs 민간/상업(Commercial) 데이터 분류 4계층

| 보안 등급 | 정부 · 군사 분류 (Government/Military) | 민간 · 기업 분류 (Commercial/Private) | 필수 처리 및 폐기 기준 |
| :--- | :--- | :--- | :--- |
| **최고 기밀** | **Top Secret** (국가 안보에 극도로 중대한 피해) | **Confidential / Proprietary / Restricted** (영업비밀, M&A, 소스코드, PII) | 저장·전송 암호화(AES-256), MFA + JIT 접근, 폐기 시 Purge/Destroy |
| **기밀** | **Secret** (국가 안보에 중대한 피해) | **Private** (인사/급여, 의료·개인정보 등 내부 한정 민감 정보) | 부서 내 최소 권한 접근, DLP 외부 반출 차단 |
| **대외비** | **Confidential** (국가 안보에 피해) | **Sensitive / Internal Use Only** (사내 매뉴얼, 조직도) | 외부 공개 금지, 사내 인증 사용자 열람 |
| **공개** | **Unclassified** (공개 가능) | **Public** (마케팅 자료, 공식 홈페이지) | 무결성(변조 방지) 중심 보호 |

### 13.2 DLP(Data Loss Prevention) 3대 배치 유형 & 프라이버시 강화 기술(PET)

* **DLP 3계층 배치**:
  * **Network DLP**: 게이트웨이/프록시에서 SMTP, HTTP/S(TLS 복호화 시), FTP 아웃바운드 트래픽의 정규식·키워드·문서 핑거프린트 검사.
  * **Endpoint DLP**: 노트북 OS 에이전트가 USB 저장장치 복사, 화면 캡처, 클립보드, 인쇄, 로컬 암호화 전 단계를 직접 통제 (**Network DLP가 못 보는 오프라인 반출 및 TLS 우회 차단 가능!**).
  * **Storage / Cloud DLP (CASB)**: 파일 서버, SharePoint, S3, Google Drive에 저장된 Resting Data를 주기적 스캔해 과도하게 공유된 민감 파일 자동 격리.
* **데이터 비식별화 구분**:
  * **Pseudonymization (가명화)**: 직접 식별자를 토큰/가명으로 치환하되 별도 매핑 테이블로 **재식별 가능** (GDPR상 여전히 개인정보로 분류되나 안전조치 인정).
  * **Anonymization (익명화)**: 매핑 키를 파기하거나 일반화/노이즈 추가로 **영구적으로 재식별 불가능**하게 처리 (GDPR 적용 제외).

---

## 14. BIA · 복구 사이트 4종 비교 & 정량 리스크 투자 ROI(CBA) 계산 Lab

### 14.1 재해 복구 사이트(Recovery Sites) 4종 트레이드오프 비교

| 사이트 유형 | 구축 준비 상태 | RTO (복구 목표 시간) | 비용 | 시험 핵심 판단 포인트 |
| :--- | :--- | :--- | :--- | :--- |
| **Hot Site** | 서버·네트워크·OS·실시간/준실시간 데이터 복제 완료 | **수 분 ~ 수 시간** | 매우 높음 | 금융 거래·의료·전자상거래처럼 **MTD가 극도로 짧은** 핵심 업무 |
| **Warm Site** | 전력·공조·랙·서버 하드웨어 구비, 데이터 백업은 미적재 | **수 시간 ~ 수 일** | 중간 | 백업 미디어/클라우드 스냅샷 복원 시간이 허용되는 업무 |
| **Cold Site** | 건물·전력·공조·통신 배선만 확보(장비 없음) | **수 주 ~ 수 개월** | 낮음 | 비용 최소화가 최우선이며 장기간 수작업 대체 가능한 비핵심 업무 |
| **Mobile / Cloud DR** | 트레일러 모듈형 또는 클라우드 IaC 온디맨드 프로비저닝 | **수 분 ~ 수 일** (구성 따라 다름) | 사용량 기반 탄력적 | 물리적 임대 고정비를 줄이고 대규모 재해 시 빠른 탄력 복구 |

### 14.2 정량적 리스크 & 보안 통제 비용편익분석(CBA: Cost-Benefit Analysis) Lab

**실전 계산 문제**:
* 한 전자상거래 기업의 웹 애플리케이션 자산 가치(`AV`) = `$500,000`.
* 랜섬웨어/SQLi 침해 시 한 번에 자산 가치의 `40%`가 손실됨 (`EF = 0.40`).
* 현재 통제 미비 상태에서 이 공격은 **2년에 1번** 발생함 (`ARO = 0.5`).
* 연간 `$35,000` 비용이 드는 차세대 WAF + RASP 솔루션(`ACS = $35,000`)을 도입하면 발생 빈도가 **10년에 1번** (`ARO_after = 0.1`)으로 감소합니다. 이 통제를 도입해야 하는가?

**단계별 풀이**:
1. **도입 전 SLE**: $SLE = AV \times EF = \$500,000 \times 0.40 = \$200,000$.
2. **도입 전 ALE (`ALE_before`)**: $ALE_{\text{before}} = SLE \times ARO_{\text{before}} = \$200,000 \times 0.5 = \$100,000/\text{년}$.
3. **도입 후 ALE (`ALE_after`)**: $ALE_{\text{after}} = \$200,000 \times 0.1 = \$20,000/\text{년}$.
4. **비용편익분석 (`CBA`)**:
   $$CBA = ALE_{\text{before}} - ALE_{\text{after}} - ACS = \$100,000 - \$20,000 - \$35,000 = +\$45,000/\text{년}$$
* **결론**: 매년 `$45,000`의 순리스크 감소 편익(`CBA > 0`)이 발생하므로 **도입하는 것이 경제적으로 정당화**됩니다! (단, 만약 `CBA < 0`이더라도 법적 규제 준수나 인명 안전 문제라면 경영진 수용 또는 규제 준수 차원에서 도입할 수 있음을 기억하세요.)


---

## 15. ISC2 윤리 강령 4대 규범(Canons) & 거버넌스·리스크·연속성 통합 체크리스트

CISSP 시험에서 기술적 선택지보다 우선하는 최상위 기준 중 하나가 **ISC2 Code of Ethics 4대 규범(우선순위 순서 포함!)** 입니다.

### 15.1 ISC2 Code of Ethics 4대 규범 우선순위 (순서 암기 필수!)

1. **Protect society, the common good, necessary public trust and confidence, and the infrastructure.** (사회, 공익, 공공 신뢰 및 인프라 보호 — **최우선!**)
2. **Act honorably, honestly, justly, responsibly, and legally.** (명예롭고 정직하며 공정하고 책임감 있고 적법하게 행동)
3. **Provide diligent and competent service to principals.** (고용주·의뢰인에게 성실하고 유능한 서비스 제공)
4. **Advance and protect the profession.** (정보보안 전문직의 발전 및 명예 보호)

> **시험 충돌 해결 원칙**: 3번(회사·상사 이익)과 1번(사회·공익·안전)이 충돌하거나, 4번(동료 전문가 보호)과 2번(법적·정직 의무)이 충돌할 경우 **반드시 상위 번호(1 > 2 > 3 > 4)를 우선**해야 합니다! 예: 상사가 개인정보 대규모 유출을 은폐하라고 지시하면 3번보다 1·2번을 따라 거부 및 적법한 보고 절차를 밟아야 합니다.

### 15.2 Domain 1 & 2 고빈출 판단 기준 최종 요약

| 판단 주제 | 시험에서 자주 틀리는 함정 | 올바른 CISSP 관리자 판단 |
| :--- | :--- | :--- |
| **문서 계층 순서** | Guideline이 Standard보다 강제력이 있다고 착각 | **Policy (최상위 전략) → Standard (강제 기술 기준) → Baseline (최소 보안 수준) → Guideline (권고) → Procedure (단계별 절차)** |
| **리스크 소유자 vs 관리 책임** | CISO나 보안팀이 모든 비즈니스 리스크를 수용·서명함 | **비즈니스 오너(Senior Management / Risk Owner)** 만이 Residual Risk 수용 여부를 최종 결정·서명 가능 |
| **BCP vs DRP 범위** | BCP를 IT 서버 백업 복구 계획으로 축소 해석 | **BCP**는 재해 중에도 핵심 비즈니스 업무를 지속하기 위한 전사 전략; **DRP**는 IT/시스템을 정상 상태로 복구하는 하위 기술 계획 |
| **데이터 소유자 vs 관리자** | DB 관리자(DBA)가 데이터 분류 등급을 결정함 | **Data Owner (임원/비즈니스 리더)** 가 분류·보존 기간을 결정하고, **Data Custodian (IT/DBA)** 은 그 기준에 따라 백업·암호화·접근통제를 구현 |
