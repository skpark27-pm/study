# Domain 1 & 6: Cloud Concepts, Architecture & Legal, Risk, Compliance (30%)

> **CCSP 통합 Domain 1**은 ISC2 CBK의 **Domain 1 (Cloud Concepts, Architecture and Design — 17%)**과 **Domain 6 (Legal, Risk and Compliance — 13%)**을 하나로 묶어, 기술적 클라우드 설계가 법규·계약·리스크 거버넌스와 어떻게 맞물려야 하는지 심층 학습하는 챕터입니다.

<figure class="textbook-figure">
  <img src="images/01_ccsp_architecture_data_lifecycle.svg" alt="CCSP Architecture, Shared Responsibility & Data Security Lifecycle" />
  <figcaption><strong>[그림 1]</strong> ISO/IEC 17788 클라우드 모델 · IaaS/PaaS/SaaS 공유 책임 경계 · GDPR/eDiscovery/SOC 2 거버넌스 프레임워크</figcaption>
</figure>

---

## 1. ISO/IEC 17788 · 공유 책임 모델 · 클라우드 생태계 역할

### 1.1 클라우드 컴퓨팅 5대 필수 특성 (NIST SP 800-145 / ISO 17788)

어떤 IT 인프라를 "클라우드"라고 부르기 위해서는 다음 **5가지 필수 특성**을 모두 충족해야 합니다:
1. **On-demand Self-service**: CSP 인력의 수동 개입 없이 API/포털을 통해 즉시 컴퓨팅·스토리지를 프로비저닝.
2. **Broad Network Access**: 표준 프로토콜(HTTPS/REST)로 노트북·모바일·워크스테이션 등 이기종 클라이언트에서 접근 가능.
3. **Resource Pooling (Multi-tenancy)**: 물리 및 가상 자원을 풀링해 다수의 고객에게 동적 할당·재할당(사용자는 정확한 물리 호스트 위치를 모름 — 단, 리전 수준은 지정 가능).
4. **Rapid Elasticity**: 수요에 맞춰 자원이 즉각적이고 탄력적으로(외부에서는 무한한 것처럼) 확장 및 축소.
5. **Measured Service**: 사용량(vCPU, GB, 요청 수)을 미터링해 투명하게 측정·보고·과금.

* **4대 배포 모델**:
  - **Public Cloud**: 일반 대중/다수 기업에게 개방된 공유 인프라 (최고 탄력성·경제성, 다중 테넌트).
  - **Private Cloud**: 단일 조직 전용 인프라(온프레미스 또는 호스팅 전용 — 최고 통제권, 높은 CapEx/운영비).
  - **Community Cloud**: **공통의 보안·규제·미션 요구사항**을 공유하는 특정 집단(예: 정부 기관 전용 GovCloud, 의료 컨소시엄, 은행 공동망)이 공동 사용.
  - **Hybrid Cloud**: Private/온프레미스와 Public Cloud를 표준 기술·오케스트레이션으로 연결해 Cloud Bursting이나 데이터 주권 분리를 달성.

### 1.2 Shared Responsibility Matrix (IaaS · PaaS · SaaS 정밀 경계)

| 보안 계층 | **On-Premises** | **IaaS** (VM/네트워크) | **PaaS** (Managed DB/AppSvc) | **SaaS** (M365/Salesforce) |
| :--- | :---: | :---: | :---: | :---: |
| **데이터 분류 · 거버넌스 · 법적 책임** | 고객 | **고객** | **고객** | **고객** |
| **사용자 계정 · IAM 권한 · 엔드포인트** | 고객 | **고객** | **고객** | **고객** |
| **애플리케이션 로직 · 설정 (SSPM)** | 고객 | **고객** | **고객** | CSP (단, 테넌트 보안 설정은 **고객**) |
| **런타임 · 미들웨어 · DB 패치** | 고객 | **고객** | **CSP** | **CSP** |
| **게스트 OS 패치 · 호스트 방화벽** | 고객 | **고객** | **CSP** | **CSP** |
| **하이퍼바이저 · 물리 서버 · DC 물리보안** | 고객 | **CSP** | **CSP** | **CSP** |

> **🎯 실전/시험 함정**: "PaaS DB를 사용하므로 SQL Injection 방어나 DB 계정 권한 관리까지 CSP가 책임진다" → ❌ 오답! **데이터, 사용자 액세스(IAM), 애플리케이션 입력 검증, 그리고 최종 법적 책임(Accountability)**은 어떤 모델에서도 고객 책임입니다.

### 1.3 클라우드 참조 아키텍처 역할 & Cloud Broker 3유형

* **Cloud Service Customer (CSC)**: 클라우드 서비스를 계약·소비하는 고객 조직.
* **Cloud Service Provider (CSP)**: 인프라·플랫폼·소프트웨어를 구축·운영·제공하는 사업자.
* **Cloud Service Partner / Broker**: CSC와 CSP 사이에서 가치를 부가하는 중개자:
  1. **Service Aggregation**: 여러 CSP의 서비스를 묶어 단일 통합 포털·청구서로 패키지 제공.
  2. **Service Intermediation**: 기존 클라우드 서비스 위에 **보안(SSO, 암호화, CASB)**이나 모니터링 같은 부가 기능을 덧씌워 제공.
  3. **Service Arbitrage**: 여러 CSP 간 가격·성능·가용성을 실시간 비교해 최적의 클라우드 사업자로 자동 라우팅(단, 유연한 선택·이동성 강조).
* **Cloud Auditor**: CSP의 보안 통제, 개인정보 보호, SLA 이행 여부를 독립적으로 객관 검증하는 제3자 감사인.

### 1.4 Vendor Lock-in 완화 · Portability vs Interoperability

* **Vendor Lock-in vs Vendor Lock-out**:
  - **Vendor Lock-in**: 특정 CSP의 독점 PaaS API(예: 독점 NoSQL/Serverless)나 높은 **데이터 Egress 비용** 때문에 타 CSP로 옮기기 어렵게 고착되는 현상.
  - **Vendor Lock-out**: CSP 파산, 자연재해, 계약 분쟁으로 인해 고객이 **자기 자신의 데이터와 시스템에 접근조차 못 하게 차단당하는 상태**.
* **이식성(Portability) vs 상호운용성(Interoperability)**:
  - **Portability**: 애플리케이션과 데이터를 최소한의 수정으로 A 클라우드에서 B 클라우드로 **통째로 옮길 수 있는 능력** (컨테이너/Kubernetes, Terraform, 표준 SQL/Parquet 채택).
  - **Interoperability**: 서로 다른 클라우드·온프레미스 시스템이 표준 프로토콜(REST/JSON, SAML, OIDC)로 **실시간 상호 연동·통신할 수 있는 능력**.
* **Exit Strategy (Reversibility)**: CSP 계약 체결 전 반드시 데이터 반환 포맷(오픈 포맷), 이관 유예 기간(예: 계약 종료 후 90일), Egress 비용 상한, 그리고 잔류 데이터 파기 인증서(`Certificate of Destruction`)를 명문화해야 합니다.

---

## 2. 클라우드 신뢰 경계 · Zero Trust · 경제성 & 리스크 거버넌스

### 2.1 Multi-Tenant Isolation & Zero Trust Architecture (NIST SP 800-207)

* **격리 3계층**:
  - **Logical Isolation**: 공유 DB/컨테이너 위에 `tenant_id` Row-Level Security(RLS) 및 IAM 토큰 클레임으로 분리(가장 저렴하나 코드 버그 시 Cross-tenant 노출 위험).
  - **Virtualized Isolation**: Type 1 하이퍼바이저 + SDN(VXLAN/Geneve) 오버레이로 VM/네트워크 분리.
  - **Physical Isolation**: 금융·국방 규제 시 동일 물리 서버 공유를 배제하는 **Dedicated Host / Bare-Metal**.
* **NIST SP 800-207 Zero Trust Architecture (ZTA)**: "사내/VPN 내부는 안전하다"는 성곽 모델(Castle-and-Moat)을 폐기하고, **PDP(Policy Engine + Policy Administrator)**가 매 요청마다 사용자 신원·기기 보안 상태·위험 점수를 평가해 **PEP(Policy Enforcement Point)**가 동적으로 최소 권한 세션을 허용합니다.

### 2.2 Cloud Economics (`CapEx` → `OpEx`, TCO, Shadow IT) & Risk Management

* **CapEx vs OpEx**: 데이터센터·하드웨어 구매의 자본 지출(**CapEx**, 감가상각)에서 사용량 기반 운영 비용(**OpEx**)으로 전환됩니다.
* **Shadow IT 통제**: 부서 직원이 보안팀 승인 없이 법인카드로 SaaS나 AI 툴을 결제해 기밀 데이터를 업로드하는 Shadow IT를 막으려면, 무조건적인 차단보다 **CASB 탐지 + 승인된 대체 도구 제공 + FinOps Tagging Chargeback**이 효과적입니다.
* **ERM 리스크 4대 처리 옵션 (Risk Treatment)**:
  1. **Mitigate (완화/감소)**: 보안 통제(MFA, 암호화, WAF) 구현으로 잔여 리스크를 **Risk Appetite** 이내로 낮춤.
  2. **Transfer / Share (전가/공유)**: 사이버 보험 가입이나 CSP 계약 위임(**주의: 재무적 손실 일부만 전가될 뿐 최종 법적 책임 Accountability는 이전 불가!**).
  3. **Avoid (회피)**: 리스크가 너무 커서 해당 클라우드 서비스/기능 도입 자체를 포기.
  4. **Accept (수용)**: 통제 비용이 자산 가치/ALE보다 크거나 잔여 리스크가 Appetite 이내일 때 **경영진이 공식 서명 승인** (실무 엔지니어 임의 수용 절대 금지!).

---

## 3. 글로벌 프라이버시(GDPR) · 관할권 충돌 · eDiscovery · 제3자 감사

### 3.1 GDPR 역할 경계 & 국외 이전 (Cross-Border Data Transfer)

| 개념 | 정의 및 클라우드 역할 | 시험 핵심 포인트 |
| :--- | :--- | :--- |
| **Data Subject** | 개인정보의 주인인 자연인 (예: EU 거주 고객) | 열람권, 정정권, **삭제권(Right to Erasure)** 보유 |
| **Data Controller** | 개인정보 처리의 **목적(Why)과 수단(How)**을 결정하는 주체 (**클라우드 고객사 CSC**) | GDPR 위반 시 **최종 법적 책임 및 최대 전 세계 매출 4% 과징금** 대상 |
| **Data Processor** | Controller의 지시에 따라 데이터를 저장·처리하는 수탁자 (**CSP**) | DPA(Data Processing Addendum) 체결 필수, 임의 목적 사용 금지 |
| **국외 이전 3대 적법 수단** | ① **Adequacy Decision**(EU 적정성 결정 국가: 한국·일본·영국·EU-US DPF 등)<br>② **Standard Contractual Clauses (SCC)** (표준 계약 조항)<br>③ **Binding Corporate Rules (BCR)** (다국적 그룹사 내 구속력 있는 기업 규칙) | 미국 **CLOUD Act**는 미국 본사를 둔 CSP에게 해외(EU) 리전 데이터라도 영장 제출을 요구할 수 있으므로, Schrems II 판결 이후 SCC와 함께 **HYOK/고객 단독 암호화** 등 보완 조치가 중요 |

### 3.2 eDiscovery (EDRM) & Legal Hold in Cloud

소송이나 규제 기관 감사가 예상될 때 기업은 전자 증거를 보존·제출해야 할 법적 의무가 있습니다.

```
[ EDRM 6단계 핵심 흐름 ]
1. Identification (식별: 관련 데이터/계정 위치 파악)
2. Preservation (보존: Legal Hold 발동 → 자동 TTL/Lifecycle 삭제 중지!)  ◀ 시험 최빈출!
3. Collection (수집: 네이티브 포맷 + 메타데이터 + SHA-256 해시 무결성 유지)
4. Processing (처리: 중복 제거, 인덱싱)
5. Review (검토: 변호인 특권 필터링)
6. Production (제출: 합의된 전자 포맷으로 법원/상대방 제출)
```

> **🎯 실전/시험 함정**: "클라우드 스토리지 비용을 줄이기 위해 30일 후 자동 삭제되는 Lifecycle 정책이 켜져 있는데, 어제 전직 임원과 관련된 소송 통지서를 받았다. 가장 먼저 해야 할 일은?" → 즉시 **`Legal Hold(Litigation Hold)`**를 적용해 자동 삭제·덮어쓰기를 중단시켜야 합니다! 이를 어기면 법원으로부터 **증거 인멸(Spoliation)** 제재를 받습니다.

### 3.3 제3자 감사 보고서 완벽 비교 (`SOC 1/2/3` · `ISO 27017/27018` · `CSA STAR`)

| 보고서 / 표준 | 발행/기준 | 핵심 검증 대상 | CCSP 시험 핵심 구분 포인트 |
| :--- | :--- | :--- | :--- |
| **SOC 1** | AICPA (SSAE 18) | **재무보고 내부통제(ICFR)** | 급여·회계 SaaS 등 재무제표에 영향을 미치는 서비스 감사 전용 |
| **SOC 2** | AICPA (Trust Services Criteria) | **보안·가용성·처리무결성·기밀성·프라이버시** | 상세 통제 테스트 결과 포함(**NDA 하에 고객에게 제공**). **`CUEC`**(고객이 직접 구현해야 할 보완 통제) 필수 확인! |
| **SOC 3** | AICPA | SOC 2의 대외 공개 요약본 | 상세 결함/테스트 결과 없음(**웹사이트 마케팅/배지 공개용**). 실사 증적으로 불충분! |
| **Type I vs Type II** | SOC 보고서 기간성 | **Type I**: 특정 **단일 시점** 통제 설계 검증<br>**Type II**: **6~12개월 기간** 실제 운영 실효성 검증 | CSP 실사 시 반드시 **SOC 2 Type II**를 요구해야 함 |
| **ISO/IEC 27017** | ISO/IEC | **클라우드 특화 정보보안 통제 지침** | ISO 27002 기반에 클라우드 특화(멀티테넌트, VM 격리, CSP·CSC 양측 책임) 추가 |
| **ISO/IEC 27018** | ISO/IEC | **퍼블릭 클라우드 내 PII 보호 지침** | CSP가 고객 PII를 **동의 없이 광고/마케팅에 활용 금지**, 사법기관 요청 시 통지 의무 |
| **CSA STAR** | Cloud Security Alliance | **CSA CCM (Cloud Controls Matrix)** 기반 보증 | **Level 1**: CAIQ 자가평가 공개 · **Level 2**: 제3자 감사 인증(SOC2/ISO 결합) · **Level 3**: 지속적 실시간 모니터링 |

### 3.4 클라우드 계약 & 지식재산권 (IP) 관리

* **SLA & 계약 필수 조항**: 가용성(99.95%+)과 보상 크레딧(Remedies) 외에도 **침해 사고 통지 시한(Breach Notification)**, **Right-to-Audit**(직접 현장 감사 불가 시 제3자 SOC 2 Type II 대체 명문화), **데이터 소유권(고객 단독 소유)**, **Exit/삭제 인증**이 필수입니다.
* **지식재산권 4대 유형 & 오픈소스**:
  - **Trade Secret (영업비밀)**: 알고리즘, 고객 DB, 레시피 (등록 불필요, 단 **합리적 비밀 유지 노력—NDA/암호화/접근통제—을 못 입증하면 보호권 상실**).
  - **Copyright (저작권)**: 소스코드, 문서 표현 보호.
  - **Patent (특허)**: 신규 기술 발명 독점 보호.
  - **오픈소스 라이선스 리스크**: 상용 클라우드 SaaS 코드에 **GPL/AGPL(Copyleft)** 라이브러리를 SCA 검사 없이 섞으면 전체 소스코드를 공개해야 하는 법적 분쟁에 휘말립니다(SaaS 네트워크 제공까지 전염되는 **AGPL** 특히 주의!).

### 3.5 [실전 아키텍처 & 거버넌스 랩] 클라우드 벤더 실사(Due Diligence) · 국외 이전 TIA · SLA 계약 체크리스트

CCSP 시험에서 경영진 보고 및 벤더 선정 시나리오가 출제되면 아래의 **정량적 거버넌스 매트릭스와 정책 코드** 기준으로 판단해야 합니다.

```json
// [Lab 1.1] 클라우드 거버넌스 리전 제한(Data Residency) + 태그 기반 소유권 강제 정책 예시
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyUnapprovedRegionsForGDPRResidency",
      "Effect": "Deny",
      "NotAction": ["iam:*", "organizations:*", "sts:*"],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": ["eu-central-1", "eu-west-1"]
        }
      }
    }
  ]
}
```

#### 글로벌 클라우드 법규 · 감사 · 계약 의사결정 매트릭스

| 규제 / 비즈니스 시나리오 | 핵심 법적·거버넌스 리스크 | CCSP 아키텍트 최우선 통제 및 해법 |
| :--- | :--- | :--- |
| **미국 본사 CSP의 EU 리전에 EU 시민 PII를 저장·운영해야 하는 다국적 기업** | **CLOUD Act 역외 영장**과 **GDPR 제5장(Schrems II)** 충돌 위험 | **SCC(표준 계약 조항)** + **TIA(Transfer Impact Assessment)** 수행 + **HYOK / 고객 단독 KMS 키 제어(보완 통제)** |
| **급여·회계 처리를 담당하는 SaaS 벤더의 재무 보고 내부통제 검증** | 재무제표 오기 및 부정 회계 통제 결함 | **`SOC 1 Type II`** 보고서 검토 (단순 보안 일반은 `SOC 2 Type II`) |
| **클라우드 벤더가 자사 웹사이트에 올린 인증만으로 계약 체결을 재촉함** | `SOC 3` 요약본 또는 `Type I` 단일 시점만으로는 연간 통제 작동 여부 불명 | NDA 체결 후 **`SOC 2 Type II` + `CUEC(고객 보완 통제)`** + **`ISO 27017/27018`** 증적 요구 |
| **전직 임원의 영업비밀 유출 소송 통지 접수 + 30일 자동 삭제 버킷 운영 중** | 자동 Lifecycle 삭제 스크립트가 이메일/스토리지 증거를 지워 **Spoliation** 제재 | 즉시 **`Legal Hold (Litigation Hold)`** 발동 → TTL/Lifecycle 중지 → EDRM 수집 + 해시 보존 |
| **계약 종료 또는 CSP 파산 시 다른 클라우드로 업무 중단 없이 탈출해야 함** | 독점 DB API 고착(**Lock-in**) 또는 데이터 인질(**Lock-out**) | 계약 전 **Exit Strategy(이관 유예기간·오픈 포맷·Egress 상한·파기 인증서)** + 컨테이너/Terraform **Portability** 확보 |

#### 클라우드 계약 & SLA 협상 6대 필수 조항 (Click-Through 약관의 함정 극복)
1. **데이터 소유권 & 2차 활용 금지**: 고객이 업로드·생성한 모든 데이터와 메타데이터, 그리고 AI 추론 입력의 단독 소유권은 고객에게 있으며 CSP는 광고·모델 학습에 임의 사용할 수 없음(`ISO/IEC 27018` 준수).
2. **침해 사고 통지 시한(Breach Notification SLA)**: GDPR의 72시간 감독기구 신고 의무를 고객(Controller)이 지키려면 CSP 계약상 통지 시한을 **24시간~48시간 이내**로 명문화해야 함.
3. **Right-to-Audit 대체 조항**: 하이퍼스케일 CSP 서버실 직접 방문이 불가하므로, 매년 독립 감사인이 발행한 **SOC 2 Type II / ISO 27001 / CSA STAR Level 2** 보고서 열람권과 **CUEC 이행 책임** 명확화.
4. **가용성(Availability) & 보상(Remedies)**: 99.95%~99.99% 목표와 다운타임 계산 방식(계획 정비 포함 여부) 및 서비스 크레딧 외 중과실 손해배상 예외.
5. **관할권 & 데이터 거주지(Jurisdiction & Residency)**: 주 데이터·백업·DR·지원 로그까지 지정 국가/리전을 벗어나지 않는다는 보장.
6. **Exit Assistance & Certificate of Destruction**: 계약 해지 시 최소 60~90일 데이터 추출 유예기간 및 종료 후 모든 복제본에 대한 **Crypto-shredding / 파기 완료 공식 인증서** 발급.

#### 클라우드 거버넌스 실패 RCA 사례 (시험 대비)
* **사례 1**: 기업이 사이버 보험에 가입해 클라우드 침해 리스크를 `Transfer`했다고 판단하고 MFA와 암호화 투자를 중단했다가 대량 PII 유출이 발생함.
  - **교훈**: 리스크 `Transfer`(보험/CSP 위탁)는 재무적 손실의 일부만 보전할 뿐, **법적 책임(Accountability), 규제 과징금, 고객 신뢰 상실**은 절대 이전되지 않으며 보험사도 기본 보안 통제(Due Care) 미이행 시 면책을 주장합니다.
* **사례 2**: 타 부서 팀장이 보안팀과 협의 없이 법인카드로 신규 AI SaaS를 구독하고 고객 계약서를 업로드함(**Shadow IT**).
  - **교훈**: 단순 방화벽 차단만 하면 모바일/재택으로 우회하므로 **CASB를 통한 Shadow IT 가시성 확보 → 리스크 평가 → 승인된 사내 엔터프라이즈 대안 제공**이 정석입니다.

---

### 3.6 [심화 Case Study] 다국적 금융 SaaS 기업의 클라우드 도입 거버넌스·법적 실사 워크플로우

유럽과 한국, 미국 고객 데이터를 동시에 처리하는 엔터프라이즈 핀테크 기업이 신규 클라우드 CRM SaaS와 멀티리전 IaaS/PaaS 플랫폼을 도입할 때, CISO 및 CCSP 아키텍트가 순서대로 수행해야 하는 의사결정 시나리오입니다.

```
[1단계: 비즈니스/데이터 분류 & 배포 모델]
  • 규제 요건 확인 → 고객 PII/금융원장 분리 → Public Cloud(전용 KMS/HYOK) vs Community Cloud 평가
[2단계: 공급자 실사 (Due Diligence & Assurance)]
  • CSA STAR Level 2(CCM 매트릭스) + SOC 2 Type II (CUEC 전수 매핑) + ISO/IEC 27017 & 27018 검증
[3단계: 국외 이전 & 관할권 충돌 완화]
  • GDPR Art.28 DPA + SCC 체결 + Transfer Impact Assessment(TIA) → CLOUD Act 대비 HYOK / EU Sovereign Cloud
[4단계: 계약 & Exit Strategy 확정]
  • 24~48시간 침해 통지 SLA + Legal Hold 기능 검증 + Exit(오픈 포맷 추출 · Egress 상한 · 파기 인증서) 명문화
```

* **CCSP 시험 빈출 용어 미묘한 구분 3종 세트**:
  1. **`CSA CAIQ` vs `CSA CCM`**: **CCM(Cloud Controls Matrix)**은 클라우드 보안 통제 항목 기준표(17개 도메인)이고, **CAIQ(Consensus Assessments Initiative Questionnaire)**는 CSP가 CCM을 얼마나 준수하는지 Yes/No로 답하는 자가평가 설문서(STAR Level 1)입니다.
  2. **`Responsibility` vs `Accountability`**: 운영 실행 책임(**Responsibility**)은 CSP나 관리형 보안 서비스(SECaaS)에 위탁할 수 있으나, 침해 사고 시 법적·규제적 최종 책임(**Accountability**)은 언제나 Data Controller(고객사)에 귀속됩니다.
  3. **`BCP`(비즈니스 연속성) vs `DRP`(재해 복구) 법적 연계**: 클라우드 벤더 장애로 고객 서비스가 중단되더라도 SLA 크레딧(보통 월 요금의 10~25%)만으로는 기업의 영업 손실과 규제 보고 의무를 보상받지 못하므로, 계약에 **다중 리전 복제·이식성(Portability)·데이터 에스크로**를 포함해야 진정한 연속성이 성립합니다.

---

## 4. Domain 1 실전 시험 함정 Top 5 요약

1. **"CSP의 SOC 3 보고서를 확인했으므로 클라우드 보안 실사를 완료했다"** → ❌ `SOC 3`는 공개 요약본! 반드시 NDA 하에 **`SOC 2 Type II` 보고서와 `CUEC`(고객 보완 통제)**를 검토해야 합니다.
2. **"IaaS에서 SaaS로 전환하면 보안 책임이 모두 CSP에게 넘어간다"** → ❌ SaaS에서도 **데이터 분류, 사용자 계정/권한(IAM), 테넌트 설정, 최종 법적 책임(Accountability)**은 고객 몫입니다.
3. **"EU 고객 PII를 미국계 CSP의 프랑크푸르트 리전에 저장하면 미국 법적 영장 대상이 되지 않는다"** → ❌ 미국 **CLOUD Act**는 데이터 물리 위치가 아닌 CSP의 관할권(미국 기업 여부)을 따르므로 **HYOK/고객 단독 키 관리** 등 보완 통제가 필요합니다.
4. **"소송 개시 통보를 받았으나 스토리지 비용 절감용 자동 삭제 스크립트가 데이터를 지웠다"** → ❌ **Legal Hold** 미발동에 따른 증거 인멸(Spoliation) 위반입니다.
5. **"영업비밀(Trade Secret)로 보호받으려면 특허청에 정식 등록해야 한다"** → ❌ 등록은 특허/상표이며, 영업비밀은 등록 대신 **암호화·NDA·접근통제 같은 지속적 비밀 유지 조치**가 법적 보호 요건입니다.

---

## 5. CCSP Domain 1 & 6 고난도 시나리오 오답 소거 드릴 (Decision Drills)

* **Drill 1 (Cloud Broker 3유형 구분)**: 한 기업이 여러 CSP의 IaaS 서비스 위에 자사 통합 SSO 인증과 자동 DLP 암호화 레이어를 얹어 고객에게 재판매한다. 이는 Aggregation인가, Intermediation인가, Arbitrage인가?
  - **정답**: **Service Intermediation**. Aggregation은 여러 서비스를 묶어 단일 청구/포털로 제공하는 것이고, Arbitrage는 실시간 가격/성능에 따라 CSP를 스위칭하는 것이며, **기존 서비스에 보안·ID·성능 부가가치를 덧씌우는 중개**는 Intermediation입니다.
* **Drill 2 (정량 리스크 ROI 계산 — `ALE` & `Safeguard Value`)**: 자산 가치(`AV`)가 \$500,000인 클라우드 DB에 노출 계수(`EF`) 40% 사고가 연 0.5회(`ARO`) 발생한다. 연간 예상 손실(`ALE_before`)은 `$500,000 × 0.4 × 0.5 = $100,000`이다. 연간 운영비(`ACS`) \$30,000짜리 CASB/DLP 통제를 도입하면 `ARO`가 0.05로 감소(`ALE_after = $10,000`)한다. 통제 가치는?
  - **정답**: `(ALE_before - ALE_after) - ACS = ($100,000 - $10,000) - $30,000 = +$60,000/년` 순이익이므로 즉시 도입 정당화! (반대로 연간 통제 비용이 감소액을 초과하면 `Avoid` 또는 타 통제 검토).
* **Drill 3 (ISO/IEC 27017 vs 27018 vs 27701)**: 퍼블릭 클라우드 SaaS 벤더가 고객사의 EU 일반 사용자 PII를 동의 없이 타겟 광고 프로필링에 활용하지 않는다는 보증을 확인하려면 어떤 표준 준수를 우선 검토해야 하는가?
  - **정답**: **`ISO/IEC 27018`** (퍼블릭 클라우드 내 PII 수탁자 보호 전용 표준 — 동의 없는 광고/마케팅 목적 PII 사용 엄격 금지 명시).
* **Drill 4 (PII 국외 이전과 Edge Computing 주권)**: IoT 스마트 시티 센서 데이터를 지역 Edge 게이트웨이에서 1차 필터링·집계하고 비식별 통계만 중앙 클라우드로 올릴 때의 거버넌스 이점은?
  - **정답**: **Data Minimization & Residency 준수** — 원본 PII가 국경을 넘기 전에 Edge 노드에서 즉시 익명화·집계되어 국외 이전 규제 부담과 대역폭 Egress 비용이 동시에 감소합니다.
* **Drill 5 (SLA Credit vs Availability Architecture)**: 클라우드 벤더가 99.95% 가용성 SLA를 위반해 월 10% 크레딧을 보상하더라도 금융 결제 회사의 실제 영업 손실을 보전할 수 없다. 아키텍트의 올바른 대응은?
  - **정답**: SLA 보상 크레딧에 의존하지 않고 **Multi-Region Active-Active 및 멀티클라우드 이식성(Portability)**으로 자체 고가용성(99.99%+)을 설계해야 합니다.

---

## 6. 공식 문서 레퍼런스
- [NIST SP 800-145 — The NIST Definition of Cloud Computing](https://csrc.nist.gov/publications/detail/sp/800-145/final)
- [CSA Cloud Controls Matrix (CCM) & STAR Registry](https://cloudsecurityalliance.org/star)
- [EDRM (Electronic Discovery Reference Model) Framework](https://edrm.net/edrm-model/)
- [GDPR Official Text (Controller/Processor Art. 28 & Transfers Ch. V)](https://gdpr-info.eu/)
