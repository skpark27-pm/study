# ISC2 CCSP (Certified Cloud Security Professional) 종합 가이드

> **ISC2 Certified Cloud Security Professional (CCSP)**는 벤더 중립적(Vendor-Neutral) 엔터프라이즈 클라우드 보안 최고 권위 자격으로, **클라우드 아키텍처·거버넌스·법규/리스크(30%) · 클라우드 데이터 수명주기·암호화·DLP/CASB(20%) · 가상화·인프라·애플리케이션·DevSecOps 보안(34%) · 클라우드 보안 운영·포렌식·BCP/DRP·물리 데이터센터 보증(16%)**을 CISO 및 수석 보안 아키텍트 관점에서 총망라한 심층 교재 및 **2,000문항 무중복 CBT**입니다.

<figure class="textbook-figure">
  <img src="images/01_ccsp_architecture_data_lifecycle.svg" alt="CCSP Architecture, Shared Responsibility & Data Security Lifecycle" />
  <figcaption><strong>[그림 1]</strong> ISC2 CCSP 통합 아키텍처 — ISO/IEC 17788 클라우드 모델 · 공유 책임 경계 · 6단계 데이터 보안 수명주기(Create→Destroy) · 플랫폼/앱 보안</figcaption>
</figure>

---

## 1. ISC2 CCSP 시험 구조 · 공식 6대 도메인 매핑

CCSP 시험은 **ISC2 Common Body of Knowledge (CBK)** 기반 6개 도메인으로 출제되며, 단순 암기보다 **"경영진/보안 아키텍트로서 주어진 비즈니스·규제·멀티테넌트 제약 조건 하에 가장 적절한 첫 번째/최선 통제는 무엇인가?"**를 묻는 시나리오 문항이 주류를 이룹니다.

| ISC2 공식 CCSP 6대 도메인 | 공식 비중 | 본 포털 매핑 도메인 | 핵심 CBK 토픽 & 표준 |
| :--- | :---: | :--- | :--- |
| **D1. Cloud Concepts, Architecture and Design** | **17%** | **Domain 1 (30% · 600문항)** | ISO/IEC 17788, NIST 800-145, Shared Responsibility, Broker, Vendor Lock-in |
| **D6. Legal, Risk and Compliance** | **13%** | **Domain 1 (30% · 600문항)** | GDPR(Controller/Processor/SCC), CLOUD Act, **eDiscovery(EDRM)/Legal Hold**, SOC 1/2/3, ISO 27017/27018, CSA STAR |
| **D2. Cloud Data Security** | **20%** | **Domain 2 (20% · 400문항)** | Data Lifecycle 6단계, **Crypto-shredding**, BYOK/HYOK, Tokenization/FPE, DLP, **CASB**, Object/Block/Ephemeral |
| **D3. Cloud Platform and Infrastructure Security** | **17%** | **Domain 3 (34% · 680문항)** | Type 1 Hypervisor, SDN/NFV, **SAML/OAuth2/OIDC**, Dedicated Cloud HSM, **Confidential Computing(TEE)** |
| **D4. Cloud Application Security** | **17%** | **Domain 3 (34% · 680문항)** | SSDLC (**SAST/DAST/IAST/SCA/RASP**), **STRIDE**, OWASP API(BOLA)/LLM Top 10, Serverless/CNAPP |
| **D5. Cloud Security Operations** | **16%** | **Domain 4 (16% · 320문항)** | CIS/STIG Golden Image, Traffic Mirroring, **EDoS**, **Cloud Forensics(Snapshot/RAM/Chain of Custody)**, Tier I–IV DC, BCP/DRP |

* **시험 파라미터**: 150문항 (CAT 형식 영어 시험 기준 100~150문항 가변 / 선형 4시간) · **합격 점수 700 / 1000점 (약 70%)** · 공식 모의고사(150문항 240분) 완벽 지원.

---

## 2. 4대 통합 도메인 학습 로드맵

<figure class="textbook-figure">
  <img src="images/02_ccsp_secops_compliance_matrix.svg" alt="CCSP Cloud Security Operations, Forensics & Governance Control Matrix" />
  <figcaption><strong>[그림 2]</strong> CCSP 클라우드 보안 운영(SecOps), 포렌식 채증, BCP/DRP, 그리고 글로벌 제3자 감사(CSA STAR · SOC 2 · ISO 27017/27018) 거버넌스 매트릭스</figcaption>
</figure>

### Domain 1: Cloud Concepts, Architecture & Legal, Risk, Compliance (30% · 600문항)
- **ISO 17788 5특성 · 4배포 모델 · 공유 책임 모델**: `On-demand`, `Broad network`, `Resource pooling`, `Rapid elasticity`, `Measured service` 검증 및 IaaS/PaaS/SaaS 고객-CSP 책임 경계(최종 Accountability는 항상 고객!).
- **클라우드 생태계 & Lock-in 완화**: CSC/CSP/Broker(`Aggregation`/`Arbitrage`/`Intermediation`)/Auditor, `Portability` vs `Interoperability`, 계약 Exit Strategy.
- **글로벌 법규 · 프라이버시 · 제3자 감사**: GDPR `Data Controller` vs `Processor` 및 `SCC`/적정성 결정, CLOUD Act 역외 관할권 충돌, **eDiscovery(EDRM) & Legal Hold**, `SOC 1/2/3`(Type I vs II, CUEC), `ISO 27017/27018`, `CSA STAR Level 1~3`, Risk Appetite vs Tolerance.

### Domain 2: Cloud Data Security (20% · 400문항)
- **데이터 수명주기 & 암호화 키 양육권**: `Create → Store → Use → Share → Archive → Destroy` 전 주기 통제, 클라우드 표준 소거 기법 **`Crypto-shredding`(NIST 800-88 Purge)**, `CSP-Managed` vs `BYOK` vs `HYOK`(External Key Store), TDE vs Client-side/Always Encrypted.
- **비식별화 · 유출 방지 · 스토리지**: `Tokenization`(PCI 범위 축소) vs `FPE` vs `Masking` vs `Anonymization`/`Pseudonymization`, Endpoint/Network/API `DLP`, `CASB` 4대 기둥(Forward/Reverse Proxy/API), `Object/Block/File/Ephemeral` 스토리지 보안, `E-DRM/IRM`, Row/Column ABAC & Confidential AI.

### Domain 3: Cloud Platform, Infrastructure & Application Security (34% · 680문항)
- **가상화 · 네트워크 · 연합 인증**: `Type 1 vs Type 2 Hypervisor` & VM Escape, `SDN` vs `NFV`, **`SAML 2.0` vs `OAuth 2.0`(인가) vs `OIDC`(인증)**, `Dedicated Cloud HSM`(FIPS Level 3), `Confidential Computing(TEE)` + Remote Attestation, `ZTNA` vs VPN.
- **SSDLC · 위협 모델링 · API/AI 보안**: `SAST`/`DAST`/`IAST`/`SCA`/`RASP`, **STRIDE**, OWASP API **`BOLA/IDOR`**(WAF로 못 막는 인가 결함) & **OWASP LLM Top 10**(Prompt Injection/Excessive Agency), Serverless Per-function IAM, `CNAPP`, IaC Policy-as-Code.

### Domain 4: Cloud Security Operations (16% · 320문항)
- **불변 운영 · 네트워크 가시성 · DDoS/EDoS**: `CIS/STIG Golden Image` Immutable 교체, `VPC Flow Logs` vs `Traffic Mirroring(Virtual TAP)`, Anycast Scrubbing & **`EDoS`(Economic Denial of Sustainability)** 방어, 중앙 격리 SIEM/SOAR + **NTP 동기화**.
- **클라우드 포렌식 · BCP/DRP · 물리 데이터센터**: 멀티테넌트 제약 하 **`Snapshot + RAM 덤프 + 해시 + Chain of Custody`**, BCP/DRP Failback Egress 비용, **Uptime Tier I–IV(N+1 vs 2N+1)**, `Mantrap`/Biometrics, `Clean Agent` 소화, **HDD(Degaussing 유효) vs SSD(Degaussing 무효 → 파쇄/Crypto-erase)**, 모의해킹 Rules of Engagement.

---

## 3. CCSP ISC2 시험 5대 아키텍트 의사결정 원칙

1. **최종 법적 책임(Accountability)은 절대 아웃소싱 불가**: IaaS/PaaS/SaaS 어느 모델을 쓰든, 또는 리스크 처리 옵션 중 `Transfer`(보험/위탁)를 선택하더라도, 데이터 침해와 규제 위반의 최종 법적 책임은 항상 **Cloud Service Customer (Data Controller)**에게 남습니다.
2. **클라우드 물리 폐기 불가 → `Crypto-shredding`**: 멀티테넌트 클라우드 디스크에 물리 파쇄나 Degaussing을 할 수 없으므로, 고객 데이터 완전 폐기(GDPR 삭제권/계약 해지)는 **암호화 키의 영구 파기(Crypto-shredding)**가 정답입니다.
3. **법원 소송 시 `Legal Hold` 최우선**: 소송이나 조사 인지 즉시 클라우드 자동 보존 만료/TTL 삭제 정책을 멈추는 **`Legal Hold`**가 작동해야 증거 인멸(Spoliation) 제재를 피합니다.
4. **인증(OIDC/SAML) vs 인가(OAuth 2.0) 혼동 금지**: OAuth 2.0만으로는 사용자 신원 인증이 아니며, 반드시 **OIDC(ID Token JWT)** 또는 **SAML 2.0**을 선택해야 합니다.
5. **실사(Due Diligence)는 `SOC 2 Type II + CUEC`**: 마케팅용 `SOC 3`나 단일 시점 `Type I`이 아니라, 운영 실효성을 입증한 **`SOC 2 Type II` 보고서와 고객 보완 통제(`CUEC`)**를 확인하는 것이 감사 정석입니다.

---

## 4. 공식 1차 문서 레퍼런스 (Primary Sources)

- [ISC2 Official CCSP Exam Outline & Certification Guide](https://www.isc2.org/certifications/ccsp)
- [Cloud Security Alliance (CSA) Security Guidance v5 & CCM / STAR](https://cloudsecurityalliance.org/research/cloud-controls-matrix)
- [NIST SP 800-145 (Definition of Cloud Computing) & SP 800-88 (Media Sanitization)](https://csrc.nist.gov/publications/detail/sp/800-145/final)
- [ISO/IEC 17788 · 27017 · 27018 Cloud Security & Privacy Standards](https://www.iso.org/standard/43757.html)
