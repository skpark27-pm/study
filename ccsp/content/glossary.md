# 📖 ISC2 CCSP (Cloud Security) 대백과 용어사전

> **70개 핵심 클라우드 아키텍처 · 공유 책임 · 데이터 수명주기/BYOK/Crypto-shredding · 가상화/IAM/SSDLC/STRIDE · 클라우드 SecOps/포렌식/BCP-DRP · 글로벌 법규/감사 개념을 정의 → 동작 원리 → 실전/시험 함정 순서로 총망라한 대백과 사전입니다.**

---

## 제1장. Cloud Architecture · Legal · Risk · Compliance (Domain 1 & 6)

### 1.1 Shared Responsibility Model (공유 책임 모델)
- **핵심 정의**: IaaS, PaaS, SaaS 클라우드 서비스 모델에 따라 CSP와 고객(CSC) 사이에 보안 운영 책임을 분배하는 기본 거버넌스 프레임워크입니다.
- **동작 원리**: IaaS에서는 고객이 OS 패치·호스트 방화벽·앱·데이터를, PaaS에서는 앱·IAM·데이터를, SaaS에서는 테넌트 설정(SSPM)·계정·데이터를 책임집니다.
- **실전/시험 함정**: 어떤 클라우드 모델을 선택하더라도 **데이터 분류, 계정 권한 관리, 그리고 최종 법적 책임(Accountability)**은 절대 CSP에 넘길 수 없는 고객 몫입니다.

### 1.2 ISO/IEC 17788 & NIST SP 800-145 (5대 필수 특성)
- **핵심 정의**: 클라우드 컴퓨팅을 정의하는 국제/미국 표준으로 On-demand self-service, Broad network access, Resource pooling, Rapid elasticity, Measured service 5대 특성을 규정합니다.
- **동작 원리**: 다섯 가지가 모두 충족되어야 진정한 클라우드이며, 셀프서비스와 탄력성 없는 원격 전용 서버 임대는 단순 Managed Hosting입니다.
- **실전/시험 함정**: 사내 데이터센터에 가상화만 올리고 셀프서비스 API와 자동 미터링이 없다면 Private Cloud라고 부를 수 없습니다.

### 1.3 Cloud Deployment Models (Public · Private · Community · Hybrid)
- **핵심 정의**: 클라우드 인프라의 물리적 소유권과 테넌트 접근 범위에 따른 4대 배포 모델입니다.
- **동작 원리**: **Community Cloud**는 공통 보안·규제 요건을 가진 특정 산업/정부 컨소시엄이 공유하며, **Hybrid Cloud**는 표준 오케스트레이션으로 Private과 Public을 결합합니다.
- **실전/시험 함정**: 규제 요건이 동일한 복수 은행이나 의료 연구 기관이 공동 구축하는 클라우드는 Public이나 Private이 아닌 **Community Cloud**입니다.

### 1.4 Cloud Service Broker (Aggregation · Intermediation · Arbitrage)
- **핵심 정의**: 클라우드 고객(CSC)과 다수 사업자(CSP) 사이에서 통합·부가가치·최적 라우팅을 제공하는 중개 역할입니다.
- **동작 원리**: **Aggregation**은 다수 서비스를 하나로 패키징, **Intermediation**은 SSO·암호화 등 보안 기능을 추가, **Arbitrage**는 실시간 최저가/고성능 CSP를 동적 선택합니다.
- **실전/시험 함정**: 기존 SaaS/IaaS 트래픽을 가로채 암호화나 IAM 보안을 덧붙여 제공하는 브로커 유형은 **Service Intermediation**입니다.

### 1.5 Vendor Lock-in vs Vendor Lock-out
- **핵심 정의**: 독점 API·과도한 Egress 비용 때문에 타 CSP로 옮기지 못하는 **Lock-in**과, CSP 파산·분쟁으로 내 데이터에 접근조차 막히는 **Lock-out**의 구분입니다.
- **동작 원리**: 컨테이너/K8s/Terraform/오픈 포맷 채택 및 계약서 내 Exit Strategy 명문화로 Lock-in/out 리스크를 동시에 완화합니다.
- **실전/시험 함정**: 가용성 저하가 아니라 "CSP가 파산하거나 계약을 끊어 고객이 자기 데이터에 접근 불능이 된 상태"는 **Vendor Lock-out**입니다.

### 1.6 Portability vs Interoperability (Reversibility)
- **핵심 정의**: 앱과 데이터를 다른 클라우드로 통째로 이전할 수 있는 능력(**Portability**)과, 서로 다른 시스템이 API·표준 프로토콜로 실시간 연동되는 능력(**Interoperability**)입니다.
- **동작 원리**: Reversibility(가역성)는 클라우드에 올린 데이터를 원할 때 온프레미스나 타사로 온전히 되돌릴 수 있는 계약·기술적 보장을 뜻합니다.
- **실전/시험 함정**: 시험에서 "앱 수정 없이 A 클라우드에서 B 클라우드로 마이그레이션"은 **Portability**, "A 클라우드 앱과 사내 온프레미스 DB 간 API 통신"은 **Interoperability**입니다.

### 1.7 Multi-Tenant Isolation (Logical · Virtualized · Physical)
- **핵심 정의**: 다수 고객이 자원을 공유하는 클라우드에서 테넌트 간 데이터·성능 침범을 막는 3단계 격리 아키텍처입니다.
- **동작 원리**: DB `tenant_id` 필터링(Logical), 하이퍼바이저+SDN(Virtualized), 단일 고객 전용 물리 호스트 할당(Dedicated Host/Physical)으로 계층화됩니다.
- **실전/시험 함정**: 금융/국방 규제에서 물리적 분리(Hardware Isolation)를 요구하면 논리적 RLS만으로는 감사 부적합 판정을 받습니다.

### 1.8 Zero Trust Architecture (NIST SP 800-207)
- **핵심 정의**: 네트워크 경계(사내망/VPN) 기반 암묵적 신뢰를 폐기하고 매 요청마다 신원·디바이스·맥락을 검증하는 보안 패러다임입니다.
- **동작 원리**: PDP(Policy Engine + Policy Administrator)가 실시간 신뢰 점수를 계산하면 PEP(Policy Enforcement Point)가 세션 접근을 허용/차단합니다.
- **실전/시험 함정**: ZTA는 특정 단일 제품이 아니라 아키텍처 원칙이며, VPN 내부 트래픽도 모두 검증·암호화해야 합니다.

### 1.9 CapEx vs OpEx & Cloud TCO / Shadow IT
- **핵심 정의**: 초기 자본 지출(**CapEx**)에서 사용량 기반 운영 비용(**OpEx**)으로 전환되는 클라우드 재무 모델과 미인가 SaaS 사용(**Shadow IT**) 거버넌스입니다.
- **동작 원리**: TCO 산정 시 컴퓨트 외에 Egress 네트워크 비용, 보안 도구(CASB/CSPM), 인력 교육비까지 포함해 FinOps Chargeback으로 통제합니다.
- **실전/시험 함정**: Shadow IT를 방화벽으로 무조건 막기만 하면 직원이 개인 폰/테더링으로 우회하므로 CASB 가시성 확보와 승인된 대안 제공이 정석입니다.

### 1.10 Enterprise Risk Management (`Appetite` · `Tolerance` · 4대 처리)
- **핵심 정의**: 조직이 감수할 수 있는 총 리스크 수준(**Risk Appetite**)과 허용 편차(**Tolerance**)를 기준으로 Mitigate·Transfer·Avoid·Accept 중 선택하는 프레임워크입니다.
- **동작 원리**: `Transfer`(사이버 보험/CSP 위탁)를 택해도 재무적 보상만 넘길 뿐 규제 위반 시 최종 법적 책임(**Accountability**)은 고객에게 남습니다.
- **실전/시험 함정**: 실무 엔지니어나 아키텍트가 독단적으로 고위험을 `Accept` 처리할 수 없으며, 반드시 **고위 경영진(Senior Management/Risk Owner)**의 공식 승인이 필요합니다.

### 1.11 GDPR `Data Controller` vs `Data Processor`
- **핵심 정의**: 개인정보 처리의 목적과 수단을 결정하는 주체(**Controller — 클라우드 고객사**)와 그 지시에 따라 위탁 처리하는 주체(**Processor — CSP**)입니다.
- **동작 원리**: GDPR 제28조에 따라 반드시 DPA(Data Processing Addendum)를 체결해야 하며, 위반 시 매출 최대 4%의 과징금 최종 책임은 Controller에게 부과됩니다.
- **실전/시험 함정**: CSP(Processor)가 해킹당했더라도 고객에게 통지하고 적법한 수탁자를 선정·감독할 책임이 있던 Controller가 법적 제재를 면하기 어렵습니다.

### 1.12 GDPR 국외 이전 (`Adequacy` · `SCC` · `BCR`) & `CLOUD Act`
- **핵심 정의**: EU/EEA 역외로 개인정보를 전송할 때 필요한 3대 적법 수단(적정성 결정, 표준계약조항 SCC, 구속력 있는 기업규칙 BCR)과 미국 역외 영장법(CLOUD Act)의 충돌입니다.
- **동작 원리**: 미국계 CSP가 해외(EU/한국) 데이터센터에 데이터를 두더라도 CLOUD Act 영장 대상이 될 수 있으므로 HYOK/고객 단독 키 관리 같은 보완 통제(TIA)가 필요합니다.
- **실전/시험 함정**: "데이터가 EU 리전 서버에만 저장되어 있으므로 미국법 영향을 전혀 받지 않는다"는 보기는 CLOUD Act를 간과한 오답입니다.

### 1.13 eDiscovery (EDRM) & `Legal Hold`
- **핵심 정의**: 소송이나 규제 조사 시 전자 증거를 식별·보존·수집·검토·제출하는 EDRM 절차와 자동 삭제/TTL을 정지시키는 **Legal Hold** 통제입니다.
- **동작 원리**: 소송 인지 즉시 Legal Hold를 발동해 스토리지 Lifecycle 삭제와 백업 덮어쓰기를 멈추고, 수집 시 네이티브 포맷·메타데이터·해시 무결성을 보존합니다.
- **실전/시험 함정**: 자동 삭제 정책이 돌도록 방치해 관련 로그나 파일이 지워지면 고의가 아니더라도 법원에서 **증거 인멸(Spoliation)** 제재를 받습니다.

### 1.14 `SOC 1` / `SOC 2` / `SOC 3` & `Type I` vs `Type II`
- **핵심 정의**: AICPA 기준 CSP 제3자 감사 보고서로 재무보고 통제(`SOC 1`), Trust Services Criteria 상세(`SOC 2`), 대외 공개 요약(`SOC 3`)으로 나뉩니다.
- **동작 원리**: 단일 시점 설계만 보는 `Type I`이 아니라 **6~12개월 운영 실효성을 검증한 `SOC 2 Type II`**와 고객 측 보완 통제(**CUEC**)를 반드시 검토해야 합니다.
- **실전/시험 함정**: 공개 웹사이트에 걸려 있는 `SOC 3` 배지나 보고서만으로는 실제 통제 결함 상세를 알 수 없어 CSP 실사(Due Diligence) 증적으로 불충분합니다.

### 1.15 `CUEC` (Complementary User Entity Controls)
- **핵심 정의**: CSP가 SOC 2 보고서에서 "우리(CSP)의 통제가 유효하려면 고객(CSC) 쪽에서도 이 통제를 직접 구현해야 한다"고 명시한 고객 의무 사항입니다.
- **동작 원리**: 예컨대 CSP가 KMS 인프라를 안전하게 운영하더라도 고객이 루트 계정 MFA와 IAM 최소 권한을 적용하지 않으면 전체 보안이 무너집니다.
- **실전/시험 함정**: SOC 2 Type II 보고서 읽을 때 `Unqualified(적정)` 의견만 보지 말고 반드시 **CUEC 섹션**을 추출해 사내 보안팀과 이행 매핑해야 합니다.

### 1.16 `ISO/IEC 27017` vs `ISO/IEC 27018`
- **핵심 정의**: 클라우드 서비스 특화 보안 통제 지침(**27017**)과 퍼블릭 클라우드 내 PII 수탁자 개인정보 보호 지침(**27018**) 국제 표준입니다.
- **동작 원리**: 27017은 가상 머신 격리·공유 책임·계약 종료 시 자산 처리를, 27018은 고객 PII의 광고/마케팅 무단 사용 금지 및 사법기관 요청 통지 의무를 다룹니다.
- **실전/시험 함정**: 일반 ISO 27001 인증만으로는 부족하며, **클라우드 PII 보호**가 문제에 나오면 **`ISO/IEC 27018`**, **클라우드 보안 통제 일반**은 **`ISO/IEC 27017`**입니다.

### 1.17 CSA `CCM` & `CSA STAR` (Level 1 · 2 · 3)
- **핵심 정의**: Cloud Security Alliance의 클라우드 통제 매트릭스(**CCM**)와 이에 기반한 3단계 투명성 인증 프로그램(**STAR**)입니다.
- **동작 원리**: **Level 1**은 CAIQ(Consensus Assessments Initiative Questionnaire) 자가평가 공개, **Level 2**는 제3자 인증(SOC 2/ISO 결합), **Level 3**는 지속적 모니터링입니다.
- **실전/시험 함정**: CAIQ 자가평가는 비용 없이 빠른 벤더 1차 스크리닝에 유용하지만 Level 2 이상의 제3자 독립 감사를 대체하지는 못합니다.

### 1.18 Intellectual Property (`Trade Secret` · `Copyright` · `Patent`) & Copyleft
- **핵심 정의**: 클라우드 소프트웨어/데이터의 법적 보호 수단(영업비밀·저작권·특허)과 오픈소스 라이선스(GPL/AGPL 전염성) 리스크입니다.
- **동작 원리**: **Trade Secret**은 등록이 필요 없으나 합리적 비밀 유지 노력(NDA/암호화/접근통제)을 입증해야 하며, **AGPL**은 클라우드 SaaS 네트워크 서비스만으로도 소스코드 공개 의무를 유발합니다.
- **실전/시험 함정**: 기존 GPL과 달리 **AGPL(Affero GPL)**은 바이너리를 배포하지 않고 클라우드 SaaS 웹 API로만 제공해도 소스 공개 조항이 발동하므로 SCA 검증이 필수입니다.

---

## 제2장. Cloud Data Security (Domain 2)

### 1.19 Cloud Data Lifecycle (`Create → Store → Use → Share → Archive → Destroy`)
- **핵심 정의**: 클라우드 환경에서 데이터가 생성되어 최종 파기될 때까지 거쳐가는 6단계 수명주기와 각 단계별 보안 통제 프레임워크입니다.
- **동작 원리**: 생성(`Create`) 직후 분류/라벨링을 해야 저장(`Store`: 암호화), 사용(`Use`: DLP/RBAC), 공유(`Share`: CASB/E-DRM), 보관(`Archive`: WORM), 폐기(`Destroy`: Crypto-shredding)가 자동 연동됩니다.
- **실전/시험 함정**: 데이터 분류(Classification)가 `Create` 단계에서 빠지면 어떤 데이터에 높은 암호화와 유출 차단(DLP)을 걸지 결정할 수 없습니다.

### 1.20 `Crypto-Shredding` (Cryptographic Erasure / NIST SP 800-88 Purge)
- **핵심 정의**: 물리 디스크 파쇄가 불가능한 멀티테넌트 클라우드 환경에서, 데이터를 암호화했던 **키(KEK/DEK)와 모든 키 백업을 영구 파기**해 데이터를 복구 불가능하게 만드는 소거 기법입니다.
- **동작 원리**: 분산 복제본·백업 스냅샷에 암호문이 남아 있더라도 AES-256 키가 완벽히 삭제되면 수학적으로 해독이 불가능해 NIST 800-88 Purge 기준을 충족합니다.
- **실전/시험 함정**: 클라우드에서 단순히 `Delete Object` API나 `rm`만 실행하면 스냅샷과 공유 블록에 잔여 데이터가 남으므로 Crypto-shredding이 표준 해법입니다.

### 1.21 `BYOK` (Bring Your Own Key) vs `HYOK` (Hold Your Own Key)
- **핵심 정의**: 고객 HSM에서 생성한 키를 CSP HSM으로 가져와 수명주기와 철회권을 제어하는 **BYOK**와, 키를 절대 클라우드로 올리지 않고 고객 온프레미스 HSM에만 두는 **HYOK**입니다.
- **동작 원리**: HYOK는 외부 키 저장소(External Key Store) API로 암복호화를 요청해 CSP조차 평문 키에 닿지 못하지만, 클라우드 서버 측 검색·인덱싱 기능 제한과 지연이 따릅니다.
- **실전/시험 함정**: 역외 영장(CLOUD Act)이나 CSP 내부자로부터 절대적인 키 주권 격리가 요구되면 BYOK(CSP 메모리에 일시 적재 가능)보다 HYOK가 강제됩니다.

### 1.22 Database `TDE` vs `Client-Side` / `Always Encrypted`
- **핵심 정의**: DB 스토리지 파일과 백업을 암호화하는 **TDE(Transparent Data Encryption)**와, 클라이언트 앱에서 직접 암호화해 DB 엔진/DBA도 평문을 못 보는 **Client-Side/Always Encrypted**의 구분입니다.
- **동작 원리**: TDE는 디스크나 백업 테이프 탈취만 방어할 뿐 인증된 DBA나 SQL Injection을 통한 메모리 내 `SELECT` 결과는 평문으로 노출됩니다.
- **실전/시험 함정**: "권한 있는 클라우드 DBA가 고객 주민번호 컬럼을 보지 못하게 하라"는 문제에서 TDE는 오답이며 Client-Side/Always Encrypted가 정답입니다.

### 1.23 `Tokenization` vs `FPE` (Format-Preserving Encryption)
- **핵심 정의**: 민감 값을 무작위 참조 토큰으로 치환하고 원본을 분리 Vault에 격리하는 **Tokenization**과, 원래 자리수/형식을 유지한 채 암호화하는 **FPE**입니다.
- **동작 원리**: Tokenization은 클라우드 DB에 원본 데이터가 전혀 없으므로 **PCI-DSS 감사 범위 축소**에 최강이며, FPE는 레거시 DB 스키마 수정 없이 16자리 숫자 형식을 유지합니다.
- **실전/시험 함정**: 토큰과 원본 사이에는 수학적 복호화 관계가 없으며 오직 Token Vault 매핑 조회로만 복원된다는 점이 암호화(FPE)와의 결정적 차이입니다.

### 1.24 `Anonymization` vs `Pseudonymization` (GDPR 경계)
- **핵심 정의**: 추가 정보와 결합해도 영구히 개인을 재식별할 수 없게 만드는 **익명화(Anonymization)**와, 별도 매핑 테이블 결합 시 재식별 가능한 **가명화(Pseudonymization)**입니다.
- **동작 원리**: GDPR은 재식별 가능성이 남아 있는 가명화 데이터도 여전히 개인정보로 간주해 엄격히 규제하며, 완전한 익명화 데이터만 규제 범위에서 제외됩니다.
- **실전/시험 함정**: 클라우드 분석 레이크에 가명화한 고객 데이터를 올렸다고 해서 GDPR 동의/보존/국외이전 규제가 면제되는 것이 아닙니다.

### 1.25 `DLP` (Data Loss Prevention) 3대 배치 모델
- **핵심 정의**: 민감 데이터 패턴(정규식/지문/ML)을 탐지해 무단 반출을 차단하는 **Endpoint DLP**, **Network/Proxy DLP**, **Cloud API/Storage Discovery DLP**입니다.
- **동작 원리**: 사내망 경계 프록시만으로는 재택근무자가 집에서 SaaS에 직접 접속하는 경로를 볼 수 없으므로, **SaaS API 직접 연동 DLP(CASB)**를 결합해야 합니다.
- **실전/시험 함정**: 이미 클라우드 스토리지(S3/SharePoint)에 방치된 미분류 기밀 파일(Dark Data)을 찾아내려면 **Storage Discovery API DLP**가 필요합니다.

### 1.26 `CASB` (Cloud Access Security Broker) 4대 기둥 & 3모드
- **핵심 정의**: 클라우드 소비자와 다수 CSP/SaaS 사이에 위치해 **Visibility · Compliance · Data Security · Threat Protection**을 강제하는 보안 중개 계층입니다.
- **동작 원리**: **Forward Proxy**(사내/에이전트 필요), **Reverse Proxy**(IdP SSO 연계로 **에이전트 없는 비관리 BYOD 제어**), **API Mode**(저장 데이터 비동기 스캔)로 동작합니다.
- **실전/시험 함정**: 개인 소유 노트북(BYOD)에 에이전트를 깔 수 없는 상황에서 실시간 SaaS 다운로드를 차단하려면 **CASB Reverse Proxy** 모드가 정답입니다.

### 1.27 `E-DRM` / `IRM` (Enterprise Digital Rights Management)
- **핵심 정의**: 파일이 클라우드 경계를 떠나 외부 이메일이나 USB로 다운로드된 이후에도 파일 자체에 암호화와 사용 정책을 결합하는 지속적 보호(Persistent Protection) 기술입니다.
- **동작 원리**: 문서 열람 시마다 권한 서버에 라이선스를 확인해 인쇄·복사·캡처 금지, 만료일 제한, 그리고 **계약 종료 시 원격 접근 철회(Revocation)**를 수행합니다.
- **실전/시험 함정**: DLP가 조직을 나가는 문턱에서 막는다면, E-DRM은 이미 나간 문서의 생명주기와 권한을 사후에도 계속 통제합니다.

### 1.28 Cloud Storage Threat Surfaces (`Object` · `Block` · `File` · `Ephemeral`)
- **핵심 정의**: 클라우드 스토리지 아키텍처 유형별로 완전히 다른 침해 경로와 전용 방어 통제를 매핑하는 모델입니다.
- **동작 원리**: Object는 퍼블릭 ACL/버킷 정책(`Public Access Block`), Block은 퍼블릭 스냅샷 공유 및 암호화, File은 SMB/NFS ACL, Ephemeral은 VM 종료 시 Object Reuse 차단이 핵심입니다.
- **실전/시험 함정**: 클라우드 대규모 데이터 유출 사고의 가장 흔한 원인은 제로데이 해킹이 아니라 **Object Storage 버킷 정책 오설정(`AllUsers` 읽기 허용)**입니다.

### 1.29 `Dark Data` & Automated Data Discovery
- **핵심 정의**: 조직이 클라우드 어디에 무엇을 저장했는지 파악하지 못한 채 방치된 미분류 비정형 데이터(Dark Data)를 자동 스캔·태깅하는 거버넌스입니다.
- **동작 원리**: 데이터 발견 엔진이 버킷·DB·공유 폴더를 크롤링해 PII/PHI/PCI 패턴을 식별하고 분류 라벨을 붙여 암호화·DLP·만료 폐기 정책과 연결합니다.
- **실전/시험 함정**: 알지 못하는 데이터는 보호할 수 없으므로 클라우드 데이터 보안의 첫 단추는 항상 **Discovery & Classification**입니다.

### 1.30 `WORM` Compliance Lock & Data Disposition
- **핵심 정의**: 법적 보존 기간 동안 수정·삭제가 불가능한 **Write-Once, Read-Many(WORM)** 불변 잠금과, 보존 만료 시 데이터 부채를 줄이기 위한 즉시 자동 폐기(Disposition)입니다.
- **동작 원리**: Compliance Mode WORM은 루트 계정이나 CSP 관리자도 잠금 기간을 줄일 수 없으나, 소송 발생 시 **Legal Hold**는 일반 만료 삭제보다 항상 우선합니다.
- **실전/시험 함정**: "모든 데이터를 영구 보관한다"는 것은 침해 시 피해 규모와 GDPR 보관 제한 위반 과태료를 키우므로 보존 기간 만료 후 즉시 폐기가 원칙입니다.

### 1.31 `Data Residency` · `Data Sovereignty` · `Geofencing`
- **핵심 정의**: 데이터의 물리적 저장 국가(**Residency**), 그 국가 법률의 적용을 받는 주권(**Sovereignty**), 그리고 리전 경계 이탈을 막는 기술적 통제(**Geofencing**)입니다.
- **동작 원리**: 주 스토리지뿐 아니라 백업, DR 페어 리전, CDN 엣지 캐시, 중앙 SIEM 로그, CSP 지원 티켓 첨부파일까지 지정 국가를 벗어나지 않게 정책으로 차단합니다.
- **실전/시험 함정**: 프로덕션 DB만 자국 리전에 두고 GRS/DR 백업이나 SIEM 로그를 해외 리전으로 넘기면 데이터 현지화 규정을 위반하게 됩니다.

### 1.32 `Row/Column-Level Security` & `ABAC` in Lakehouse
- **핵심 정의**: 데이터 레이크하우스에서 분석가별 테이블 사본을 복제하지 않고 단일 원본 위에 속성(`ABAC`) 태그 기반으로 행과 열 접근을 동적 제어하는 기법입니다.
- **동작 원리**: 사용자의 부서·등급 속성과 데이터 컬럼 태그(`pii=true`)를 매칭해 허용된 행만 반환하고 민감 컬럼은 마스킹합니다.
- **실전/시험 함정**: 하위 오브젝트 스토리지(S3/ADLS) 직접 읽기 권한을 열어둔 채 카탈로그에서만 Row/Column 제어를 걸면 사용자가 우회해 원본 파일을 읽을 수 있습니다.

### 1.33 `Homomorphic Encryption` (FHE) & `SMPC`
- **핵심 정의**: 암호문을 복호화하지 않은 상태에서 덧셈·곱셈 연산을 수행하는 **동형암호(FHE)**와, 여러 기관이 원본을 공개하지 않고 공동 연산하는 **다자간 보안 연산(SMPC)**입니다.
- **동작 원리**: 병원·은행 간 기밀 공동 AI 연구 시 평문 공유 없이 결과를 도출하지만, FHE는 연산 지연이 매우 커 실시간 대용량 처리에는 TEE(Confidential Computing)가 실용적입니다.
- **실전/시험 함정**: 밀리초 응답이 필요한 실시간 결제 사기 탐지에 순수 완전 동형암호(FHE)를 쓰면 성능 병목으로 서비스가 마비됩니다.

### 1.34 `Log Scrubbing` & `Hash Chaining` (SIEM 무결성)
- **핵심 정의**: 로그 수집 파이프라인에서 비밀번호·주민번호·JWT가 평문 저장되지 않게 마스킹하는 **Log Scrubbing**과, 이전 로그 해시를 연결해 변조를 탐지하는 **Hash Chaining**입니다.
- **동작 원리**: 로그 저장소는 워크로드와 분리된 계정에 Append-only WORM으로 두고, 직무 분리(Separation of Duties)로 시스템 관리자가 자신의 행위 로그를 지우지 못하게 합니다.
- **실전/시험 함정**: 디버깅 편의를 위해 HTTP 요청 바디 전체를 SIEM에 적재하면 SIEM 자체가 2차 대규모 PII 유출 표적이 됩니다.

### 1.35 `DAM` (Database Activity Monitoring) & Git Secret Scanning
- **핵심 정의**: 클라우드 DB 내부의 비정상 쿼리(`SELECT *` 대량 추출, SQLi)를 실시간 감시하는 **DAM**과, Git/컨테이너 내 노출 시크릿을 탐지하는 **Secret Scanning**입니다.
- **동작 원리**: DAM은 방화벽이 못 막는 합법 계정의 대량 추출(Insider Threat)을 포착하며, Git에 키가 노출됐을 때는 커밋 삭제가 아니라 **즉시 키 폐기(Revoke)**가 필수입니다.
- **실전/시험 함정**: 저장 암호화(TDE)나 네트워크 방화벽만으로는 정상 DB 계정을 탈취한 공격자의 비정상 대량 조회를 탐지할 수 없습니다.

---

## 제3장. Platform, Infrastructure & Application Security (Domain 3 & 4)

### 1.36 `Type 1` vs `Type 2` Hypervisor
- **핵심 정의**: 하드웨어 바로 위에서 구동되는 베어메탈 하이퍼바이저(**Type 1**: KVM/Xen/Nitro/ESXi)와 호스트 OS 위에서 도는 하이퍼바이저(**Type 2**: VirtualBox)의 구분입니다.
- **동작 원리**: Type 1은 호스트 OS 공격 표면이 없고 하드웨어 가상화 명령을 직접 제어해 멀티테넌트 클라우드 프로덕션에 필수적입니다.
- **실전/시험 함정**: Type 2는 호스트 OS의 보안 취약점과 오버헤드를 그대로 떠안으므로 클라우드 데이터센터 프로덕션에는 절대 사용하지 않습니다.

### 1.37 `VM Escape` · `Side-Channel` · `Noisy Neighbor`
- **핵심 정의**: 게스트 VM이 하이퍼바이저를 뚫고 호스트를 장악하는 **VM Escape**, 공유 CPU 캐시로 비밀을 엿보는 **Side-Channel**, 타 테넌트 자원을 고갈시키는 **Noisy Neighbor**입니다.
- **동작 원리**: 하이퍼바이저/마이크로코드 패치, 가상 디바이스 공격면 축소(Nitro), QoS 스로틀링, 그리고 고보안 규제 시 **Dedicated Host**로 완화합니다.
- **실전/시험 함정**: 물리 호스트를 공유하는 한 캐시 기반 부채널 리스크가 완전히 0은 아니므로 극고보안 워크로드는 Dedicated Host나 TEE를 씁니다.

### 1.38 `SDN` (Software-Defined Networking) & `NFV`
- **핵심 정의**: 네트워크 제어 평면과 데이터 평면을 분리해 VXLAN/Geneve 오버레이로 테넌트를 동적 격리하는 **SDN**과, 방화벽/IDS를 가상 어플라이언스(VNF)로 배포하는 **NFV**입니다.
- **동작 원리**: 물리 스위치 4,094 VLAN 한계를 극복하고 API로 마이크로세그멘테이션을 자동화하되, **SDN Controller** 자체의 망분리와 강력한 접근통제가 생명입니다.
- **실전/시험 함정**: SDN 환경에서 네트워크 구성을 바꾸는 권한(SDN Controller API)이 탈취되면 물리 스위치 접속 없이도 전체 가상 네트워크 경로가 조작됩니다.

### 1.39 `SAML 2.0` vs `OAuth 2.0` vs `OpenID Connect (OIDC)`
- **핵심 정의**: XML 기반 엔터프라이즈 웹 SSO(**SAML 2.0**), API 권한 위임용 인가 프레임워크(**OAuth 2.0**), OAuth 2.0 위에 JWT `ID Token` 인증을 올린(**OIDC**) 3대 연합 프로토콜입니다.
- **동작 원리**: SAML은 IdP가 서명한 XML Assertion을 SP로 전달하고, OIDC는 `ID Token`(인증)과 `Access Token`(인가)을 분리 발행합니다.
- **실전/시험 함정**: `OAuth 2.0`만으로는 사용자 인증(Authentication) 프로토콜이 아니므로 신원 확인이 필요하면 반드시 `OIDC` 또는 `SAML`을 써야 합니다.

### 1.40 `Dedicated Cloud HSM` (FIPS 140-2/3 Level 3)
- **핵심 정의**: 멀티테넌트 공유 KMS와 달리 클라우드 내부에 단일 고객 전용 물리 하드웨어 보안 모듈 파티션을 할당받아 고객만 키를 제어하는 서비스입니다.
- **동작 원리**: 물리적 변조 탐지/제로화(Tamper-responsive) 하드웨어 위에서 PKCS#11/JCE 표준으로 루트 CA 및 최고 기밀 마스터 키를 보관합니다.
- **실전/시험 함정**: 규제 요건이 "단일 테넌트 전용 물리 HSM(FIPS Level 3)"을 명시할 때 일반 공유 CSP KMS는 요구사항을 충족하지 못합니다.

### 1.41 `Confidential Computing` (TEE · AMD SEV-SNP · Intel TDX) & `Remote Attestation`
- **핵심 정의**: 저장·전송 암호화를 넘어 **연산 중인 메모리(In-use RAM)까지 CPU 하드웨어로 암호화**해 하이퍼바이저/CSP 접근조차 차단하는 기술입니다.
- **동작 원리**: KMS가 비밀 복호화 키를 내주기 전 **Remote Attestation**으로 TEE 하드웨어 서명과 이미지 해시 무결성을 검증합니다.
- **실전/시험 함정**: Remote Attestation(원격 증명) 절차가 빠지면 공격자가 가짜 일반 VM에서 TEE인 척 속여 키를 받아낼 수 있습니다.

### 1.42 `ZTNA` (Zero Trust Network Access) vs Traditional VPN
- **핵심 정의**: 내부 네트워크 IP 대역 전체를 열어주는 전통 VPN과 달리, 사용자·단말 상태를 매번 검증해 **승인된 특정 L7 애플리케이션 1개만** 연결하는 제로 트러스트 접속입니다.
- **동작 원리**: 인바운드 포트를 인터넷에 열지 않고(Dark Cloud) 아웃바운드 커넥터 브로커를 통해 앱 단위 세션을 중개하므로 횡적 스캔을 원천 차단합니다.
- **실전/시험 함정**: 감염된 원격 노트북이 사내 VPN에 붙어 내부 클라우드 서브넷 전체를 스캔하는 사고를 막으려면 ZTNA + 마이크로세그멘테이션이 필수입니다.

### 1.43 `SSDLC` Testing (`SAST` · `DAST` · `IAST` · `SCA` · `RASP`)
- **핵심 정의**: 소프트웨어 개발 전 주기에 걸쳐 보안 결함을 탐지·방어하는 5대 테스트/보호 기법입니다.
- **동작 원리**: 코딩 시 `SAST`(소스 정적) & `SCA`(오픈소스 의존성), 스테이징 실행 시 `DAST`(블랙박스) & `IAST`(하이브리드 계측), 프로덕션 실행 중 `RASP`(실시간 자기방어)를 적용합니다.
- **실전/시험 함정**: SAST와 DAST만으로는 서드파티 오픈소스 라이브러리(Log4j 등) 취약점과 GPL 라이선스 오염을 못 잡으므로 **SCA**가 필수입니다.

### 1.44 `STRIDE` Threat Modeling & Trust Boundary
- **핵심 정의**: 앱 설계 단계에서 데이터 흐름도(DFD)의 신뢰 경계(Trust Boundary)별로 **Spoofing · Tampering · Repudiation · Information Disclosure · DoS · Elevation of Privilege**를 도출하는 방법론입니다.
- **동작 원리**: 코딩 시작 전 설계 단계에서 인증 우회나 SSRF 같은 아키텍처 논리 결함을 식별해 수정 비용을 최소화합니다.
- **실전/시험 함정**: 위협 모델링은 구현/배포 이후가 아니라 반드시 **설계(Design/Architecture) 단계**에서 수행해야 재설계 비용을 아낍니다.

### 1.45 `OWASP API` `BOLA` (IDOR) & `SSRF`
- **핵심 정의**: 정상 인증 토큰을 가진 사용자가 객체 ID만 변조해 타인 데이터를 조회하는 **BOLA(Broken Object Level Authorization)**와, 서버가 내부 메타데이터 IP를 대신 조회하게 만드는 **SSRF**입니다.
- **동작 원리**: WAF는 정상 HTTPS 포맷의 BOLA 요청을 구분할 수 없으므로 반드시 **백엔드 코드 내부에서 요청자의 객체 소유권(Ownership)을 검증**해야 합니다.
- **실전/시험 함정**: "WAF와 API Gateway JWT 서명 검증을 켰으니 BOLA가 막힌다"는 보기는 대표적 함정 오답입니다.

### 1.46 `OWASP Top 10 for LLM` (`Prompt Injection` · `Excessive Agency`)
- **핵심 정의**: 클라우드 생성형 AI(RAG/에이전트) 앱에서 외부 문서/입력에 악성 지시를 심는 **Prompt Injection**과, AI 에이전트에게 과도한 실행 API 권한을 주는 **Excessive Agency**입니다.
- **동작 원리**: 시스템 프롬프트 경고 문구만으로는 간접 인젝션을 막지 못하므로 결정론적 코드 레벨의 도구 권한(RBAC/Human-in-the-loop)과 출력 검증이 필수입니다.
- **실전/시험 함정**: LLM 에이전트에 사용자 권한 검증 없는 DB 쓰기/결제 API를 연결하면 RAG 문서 내 숨은 텍스트 한 줄로 데이터 파괴가 일어납니다.

### 1.47 `Serverless` Security & `CNAPP`
- **핵심 정의**: FaaS 함수별 단일 최소 권한 IAM Role 및 **비-HTTP 이벤트(S3/Queue) 페이로드 검증**, 그리고 **CSPM + CWPP + CIEM**을 통합한 **CNAPP** 플랫폼입니다.
- **동작 원리**: 서버리스에서는 OS 패치나 호스트 에이전트를 깔 수 없으므로 함수 단위 IAM 격리, 의존성 SCA, API 스로틀링, 이벤트 입력 검증에 집중합니다.
- **실전/시험 함정**: 모든 서버리스 함수가 하나의 공용 관리자 IAM Role을 공유하면 단일 함수의 이벤트 인젝션으로 전체 클라우드 계정이 털립니다.

### 1.48 `IaC Security Scanning` & `Policy-as-Code` (OPA / Checkov)
- **핵심 정의**: Terraform/Bicep/K8s YAML을 클라우드에 배포하기 전 Git PR 단계에서 퍼블릭 스토리지·미암호화 DB·`0.0.0.0/0` 포트를 정적 차단하는 Shift-Left 거버넌스입니다.
- **동작 원리**: `Checkov`/`tfsec`와 `OPA(Rego)`를 CI 파이프라인 게이트로 묶고, 배포 후 수동 콘솔 드리프트는 CSPM으로 지속 탐지·자동 교정합니다.
- **실전/시험 함정**: 사후 CSPM 감시만 두면 취약한 리소스가 이미 생성되어 몇 분간 인터넷에 노출된 뒤에야 탐지되므로 사전 IaC 게이트가 필수입니다.

---

## 제4장. Cloud Security Operations & Physical/DR (Domain 5)

### 1.49 `CIS Benchmarks` / `DISA STIG` Golden Image & `Immutable Infrastructure`
- **핵심 정의**: 보안 기준선(CIS/STIG)으로 하드닝된 마스터 이미지를 빌드하고, 운영 중 패치 대신 새 이미지로 인스턴스를 통째 교체하는 불변 인프라 운영 패턴입니다.
- **동작 원리**: Auto-Scaling 환경에서 실행 중 VM만 수동 패치하면 새로 뜨는 노드가 취약 상태로 부팅되므로 반드시 Golden Image 자체를 갱신·교체합니다.
- **실전/시험 함정**: 장수명 서버에 SSH로 들어가 수동 패치하는 Mutable 관행은 구성 드리프트(Drift)와 장애 롤백 불능을 초래합니다.

### 1.50 `VPC Flow Logs` vs `Traffic Mirroring` (`Virtual TAP`)
- **핵심 정의**: 5-tuple 네트워크 세션 메타데이터(IP/포트/허용여부)를 기록하는 **Flow Logs**와, 실제 패킷 페이로드 전체를 IDS로 복제하는 **Virtual TAP(Traffic Mirroring)**입니다.
- **동작 원리**: 클라우드에서는 물리 스위치 SPAN/TAP 연결이 불가능하므로 패킷 본문(DPI) 침입 탐지가 필요할 때 Virtual TAP을 사용합니다.
- **실전/시험 함정**: Flow Logs만 켜고 HTTP 패킷 내부의 SQL 인젝션 페이로드를 복원하거나 시그니처 매칭(Suricata)을 시도하면 페이로드가 없어 불가능합니다.

### 1.51 `EDoS` (Economic Denial of Sustainability)
- **핵심 정의**: 클라우드의 Auto-Scaling 탄력성을 악용해 대량의 고비용 L7 요청을 쏴서 서버를 다운시키는 대신 **막대한 클라우드 과금 폭탄을 유발해 사업 지속성을 마비**시키는 공격입니다.
- **동작 원리**: Edge CDN 캐싱, WAF Rate Limiting, Bot 차단, Auto-Scaling 최대치 상한(Max Cap), 그리고 CSP DDoS 비용 보호 정책을 결합해 방어합니다.
- **실전/시험 함정**: Auto-Scaling 상한 없이 무한 확장을 열어두면 DDoS 공격 시 가용성은 유지되더라도 월말 청구서로 기업이 도산할 수 있습니다.

### 1.52 `NTP` / `PTP` Time Synchronization in Cloud SIEM
- **핵심 정의**: 다중 리전 클라우드 리소스, 온프레미스 서버, 방화벽의 시스템 시계를 중앙 신뢰 시간원(NTP/PTP)에 정밀 동기화하는 운영 통제입니다.
- **동작 원리**: 분산 로그 타임스탬프가 일관되어야 SIEM 상관분석과 침해 타임라인 재구성이 가능하며 법정 증거로 인정받습니다.
- **실전/시험 함정**: 리전/서버 간 시계가 수 분씩 어긋난 로그는 공격 인과관계가 뒤섞여 포렌식 증거 능력(Admissibility)을 잃습니다.

### 1.53 Cloud Digital Forensics & `Chain of Custody`
- **핵심 정의**: 멀티테넌트 제약으로 물리 디스크 압수가 불가능한 클라우드에서 **네트워크 격리 → 디스크 스냅샷 & RAM 덤프 → SHA-256 해시 → 증거 연속성 이력(Chain of Custody)**을 수행하는 절차입니다.
- **동작 원리**: 침해 VM을 바로 종료하면 RAM 내 파일리스 악성코드와 키가 소멸하므로, 격리 후 스냅샷·메모리를 뜬 뒤 포렌식 전용 계정에서 복제 분석합니다.
- **실전/시험 함정**: 사전에 CSP의 허가 및 타 테넌트 비침범 원칙을 지키지 않고 공유 호스트 물리 디스크 접근을 시도하면 안 됩니다.

### 1.54 `Cloud-as-DR` & `Failback Egress Cost`
- **핵심 정의**: 평상시 온프레미스에서 운영하고 재해 시 클라우드로 페일오버하는 DR 전략과, 복구 완료 후 다시 온프레미스로 대용량 데이터를 되돌릴 때 발생하는 **Egress 비용** 고려사항입니다.
- **동작 원리**: BIA 기반 RTO/RPO에 따라 Cold/Pilot Light/Warm Standby를 선택하며, 랜섬웨어 대비 백업은 반드시 **별도 격리 계정 + WORM Lock**으로 분리합니다.
- **실전/시험 함정**: 클라우드로 데이터 업로드(Ingress)는 대개 무료이지만 재해 복구 후 본사로 되돌리는 **Failback(Egress)** 시 엄청난 송신 요금이 청구될 수 있습니다.

### 1.55 Uptime Institute `Tier I–IV` Data Center Redundancy
- **핵심 정의**: 데이터센터의 물리적 가용성 및 중복성 등급(Tier I `N`, Tier II `N+1` 부품, Tier III `N+1` 동시 유지보수 가능, Tier IV **`2N`/`2N+1` 내결함성 99.995%**)입니다.
- **동작 원리**: **Tier III**는 계획된 정비 시 무중단이나 단일 사고에 취약할 수 있고, **Tier IV**는 예기치 않은 단일 물리 장애가 터져도 완전 무중단 동작합니다.
- **실전/시험 함정**: "계획된 유지보수(Planned Maintenance)뿐만 아니라 예기치 않은 단일 설비 장애 시에도 무중단(Fault Tolerant)"을 요구하면 **Tier IV (2N+1)**입니다.

### 1.56 Physical Access Controls (`Mantrap` · `Biometrics` · `Separation of Duties`)
- **핵심 정의**: 클라우드 데이터센터 내부 서버실로의 무단 침입과 내부자 하드웨어 탈취를 막는 다층 물리 보안 통제입니다.
- **동작 원리**: 이중문 인터록(`Mantrap`)으로 꼬리물기(Tailgating)를 막고 뱃지+생체 다중 인증을 적용하며, 고객 현장 감사는 불가하므로 SOC 2 Type II/ISO 27001 보고서로 대체 검증합니다.
- **실전/시험 함정**: 생체인증 오류율 중 보안 침해 위험은 오수락률(**FAR**)이고 정상인 불편은 오거부율(**FRR**)이며 둘이 교차하는 지점이 **CER(EER)**입니다.

### 1.57 Environmental & Fire Controls (`ASHRAE` · `Hot/Cold Aisle` · `Clean Agent`)
- **핵심 정의**: 데이터센터의 적정 온습도(정전기·결로 방지), 냉열 통로 분리 공조, 그리고 IT 장비와 인명을 보호하는 가스계 청정 소화(`Clean Agent`) 및 `Pre-action` 스프링클러입니다.
- **동작 원리**: 습도가 너무 낮으면 정전기(ESD)가, 너무 높으면 결로·부식이 발생하며, `FM-200`/`Novec 1230` 같은 Clean Agent는 물 피해 없이 인체 안전하게 진화합니다.
- **실전/시험 함정**: CO₂ 소화 설비는 산소를 빼앗아 질식 위험이 있으므로 사람이 상주할 수 있는 구역에 쓰지 말아야 하며, 서버실 위에 일반 Wet-pipe 스프링클러는 오작동 침수 위험이 큽니다.

### 1.58 `HDD` vs `SSD` Sanitization (`Degaussing` 불가 제약)
- **핵심 정의**: 자기 디스크(HDD/테이프)와 플래시 메모리(SSD/NVMe)의 물리적 특성 차이에 따른 NIST SP 800-88 폐기 방법 구분입니다.
- **동작 원리**: 강력한 자기장으로 데이터를 지우는 **Degaussing**은 오직 자기 매체(HDD)에만 유효하며, 전자 전하(NAND 플래시)를 쓰는 **SSD에는 전혀 효과가 없습니다**.
- **실전/시험 함정**: 고장 난 클라우드 SSD를 Degaussing만 하고 외부 RMA 수리업체로 반출하면 데이터가 고스란히 유출되므로 반드시 **Crypto-erase 또는 물리 파쇄(Destroy)**해야 합니다.

### 1.59 Cloud Penetration Testing (`Rules of Engagement` & Scope)
- **핵심 정의**: 클라우드에서 모의 해킹이나 취약점 스캔을 수행할 때 CSP 약관과 허용 범위(Customer-controlled Scope 한정)를 준수하는 법적·운영적 절차입니다.
- **동작 원리**: 자사 소유 VM·앱·API 테스트는 가능하지만 CSP 공유 인프라(하이퍼바이저, 타 테넌트, DNS) 공격 및 사전 미승인 볼류메트릭 DDoS 테스트는 엄격히 금지됩니다.
- **실전/시험 함정**: 클라우드 모의해킹 문제에서 "사전 확인 없이 클라우드 로드밸런서에 대규모 DDoS 부하를 가한다"는 선택지는 무조건 오답입니다.

### 1.60 `STIX` / `TAXII` & `MITRE ATT&CK` Cloud Matrix
- **핵심 정의**: 사이버 위협 인텔리전스를 구조화해 표현(**STIX**)하고 자동 전송(**TAXII**)하는 표준과, 클라우드 특화 공격 전술/기술을 분류한 **MITRE ATT&CK Cloud Matrix**입니다.
- **동작 원리**: 단순 IP/해시(IOC) 차단을 넘어 공격자의 클라우드 행위 패턴(TTP: IAM 토큰 탈취, 스냅샷 외부 공유 등)을 SIEM 헌팅 규칙으로 자동화합니다.
- **실전/시험 함정**: 온프레미스 악성 파일 해시만 막고 클라우드 제어 평면 API 이상 행위(Cloud Account Discovery 등)를 감시하지 않으면 클라우드 침해를 놓칩니다.

---

## 제5장. 심화 클라우드 보안 거버넌스 · 아키텍처 보충 (61~70)

### 1.61 `SECaaS` (Security-as-a-Service) & CSA Enterprise Architecture
- **핵심 정의**: IAM, SIEM, DLP, WAF, Email Security, BCDR 같은 보안 기능을 온프레미스 어플라이언스 대신 클라우드 구독형 서비스로 소비하는 모델과 CSA 전사 아키텍처입니다.
- **동작 원리**: 빠른 글로벌 확장성과 탄력성을 제공하되, 로그 표준화(OCSF/CEF) 및 벤더 잠금 완화 전략을 함께 설계해야 합니다.
- **실전/시험 함정**: SECaaS를 도입하더라도 알림 트리아지·정책 수립·오탐 튜닝 및 최종 거버넌스 책임은 고객 보안팀에 남습니다.

### 1.62 `CSPM` · `CWPP` · `CIEM` · `SSPM` (클라우드 보안 4대 축)
- **핵심 정의**: 인프라 설정 오류(**CSPM**), VM/컨테이너/서버리스 런타임(**CWPP**), 클라우드 IAM 과다 권한(**CIEM**), SaaS 테넌트 설정(**SSPM**)을 통합 관리하는 카테고리입니다.
- **동작 원리**: 현대 CNAPP 플랫폼이 이 네 가지를 통합해 "퍼블릭 노출 + 취약한 패키지 + 과다 IAM Admin Role"이 연결된 실제 **공격 경로(Attack Path)**를 최우선 제거합니다.
- **실전/시험 함정**: SaaS(M365/Salesforce)의 외부 공유·API 연동 설정 오류는 일반 인프라 CSPM이 못 잡으므로 **SSPM** 또는 **CASB**가 필요합니다.

### 1.63 `Confused Deputy` Problem in Cross-Tenant Cloud APIs
- **핵심 정의**: 권한이 높은 서비스(Deputy)가 권한이 낮은 공격자의 요청을 받아 자신의 높은 권한으로 타 테넌트의 리소스를 대신 접근·유출해 주는 클라우드 취약점입니다.
- **동작 원리**: 제3자 SaaS 벤더에 클라우드 Role을 위임할 때 반드시 고유한 **`ExternalId`** 조건이나 리소스 소유자(`aws:SourceAccount` 등) 조건을 검증해야 방어됩니다.
- **실전/시험 함정**: 멀티테넌트 SaaS 연동 역할(Trust Policy)에 테넌트 식별자 검증(`ExternalId`)을 빠뜨리면 공격자가 자기 계정에 그 SaaS를 연결해 피해자 데이터에 접근할 수 있습니다.

### 1.64 `Object Reuse` & Cloud Memory/Disk Scrubbing
- **핵심 정의**: 이전 사용자/테넌트가 사용하다 반납한 메모리 페이지나 가상 디스크 블록에 남아 있던 잔여 데이터가 다음 테넌트에 노출되는 위협(**Object Reuse / Data Remanence**)입니다.
- **동작 원리**: CSP 하이퍼바이저와 스토리지 컨트롤러가 새로운 VM/볼륨 할당 전 모든 메모리/블록을 반드시 0으로 초기화(Zeroing)하고 암호화 키를 격리합니다.
- **실전/시험 함정**: 고객 측에서도 VM 내부 임시 디스크(Ephemeral)나 볼륨에 민감 데이터를 쓸 때는 OS 레벨 암호화와 폐기 시 Crypto-shredding을 병행해야 안전합니다.

### 1.65 `Chaos Engineering` & `Game Days`
- **핵심 정의**: 클라우드 가용성과 자동 복구 설계가 실제 재해에서도 작동하는지 통제된 환경에서 의도적 결함 주입으로 검증하는 실전 복원력 엔지니어링입니다.
- **동작 원리**: 정상 상태 가설(Steady State)과 즉시 중단(Abort) 조건을 세운 뒤 인스턴스 종료, 네트워크 지연, AZ 단절 실험을 정기 수행합니다.
- **실전/시험 함정**: 문서상 DR 계획(Paper Exercise)만으로는 DNS 캐싱, 만료된 스크립트 토큰, 오토스케일링 쿼터 제한 같은 실전 실패 요인을 찾지 못합니다.

### 1.66 `API Gateway` Rate Limiting · Schema Validation · mTLS
- **핵심 정의**: 클라우드 백엔드 마이크로서비스 앞단에서 인증·인가·속도 제한(Throttling)·JSON 스키마 검증을 중앙 집중 수행하는 L7 진입 게이트웨이입니다.
- **동작 원리**: 비정상 페이로드와 무차별 호출(DDoS/Brute-force)을 백엔드 도달 전 차단하고, 백엔드와는 mTLS/사설망으로만 통신합니다.
- **실전/시험 함정**: API Gateway가 스키마와 JWT 서명은 검증해 주지만, 앞서 본 것처럼 객체 소유권 인가(BOLA)는 백엔드 비즈니스 로직이 직접 검사해야 합니다.

### 1.67 `Change Management` (GitOps IaC & Separation of Duties)
- **핵심 정의**: 클라우드 인프라 및 애플리케이션 변경 시 무단 수정과 구성 드리프트를 막고 감사 추적성(Auditability)을 보장하는 변경 통제 프로세스입니다.
- **동작 원리**: 작성자(Developer)와 승인자(Peer Reviewer)의 직무 분리(Separation of Duties)가 강제된 Git PR → 자동 정책/보안 스캔 → CI/CD 자동 배포로 증적을 남깁니다.
- **실전/시험 함정**: 긴급 장애 대응 시 Break-glass로 콘솔을 직접 고쳤더라도 사후 즉시 IaC 코드 동기화와 감사 리뷰를 거치지 않으면 변경 통제 위반입니다.

### 1.68 `Breach Notification` & `Right-to-Audit` Clauses
- **핵심 정의**: 클라우드 벤더 계약에서 침해 사고 발생 시 CSP가 고객에게 통지해야 할 최대 시한과 고객의 통제 검증 권리를 규정하는 핵심 법적 조항입니다.
- **동작 원리**: GDPR은 72시간 내 감독기구 통지 의무를 고객(Controller)에게 지우므로, CSP 계약서에는 그보다 훨씬 짧은 **24~48시간 이내 통지 의무**를 협상해야 합니다.
- **실전/시험 함정**: 표준 온라인 약관(Click-through Agreement)에는 통지 시한이 "상업적으로 합리적인 기간 내"처럼 모호하게 적혀 있어 엔터프라이즈 계약 협상 시 구체화가 필수입니다.

### 1.69 `SLSA` & `SBOM` in Cloud Application Supply Chain
- **핵심 정의**: 클라우드 앱·컨테이너에 포함된 모든 서드파티 라이브러리 목록(**SBOM**: SPDX/CycloneDX)과 빌드 출처 무결성 증명(**SLSA Provenance**) 결합 체계입니다.
- **동작 원리**: 제로데이 취약점 발표 시 SBOM 조회로 영향 서비스를 즉시 식별하고, CI에서 서명·증명되지 않은 코드의 클라우드 배포를 차단합니다.
- **실전/시험 함정**: 클라우드 앱 코드의 80% 이상이 오픈소스 패키지이므로 소스코드 스캔(SAST)만으로는 공급망 침투를 막을 수 없습니다.

### 1.70 `NIST RMF` (Risk Management Framework) & `ISO/IEC 27001` in Cloud
- **핵심 정의**: 시스템 생애주기에 맞춰 보안 통제를 선정·구현·평가·인가·지속 모니터링하는 미국 연방/글로벌 표준(**NIST SP 800-37 RMF**)과 정보보호경영시스템(**ISO 27001**)입니다.
- **동작 원리**: 클라우드의 동적 변경 특성 때문에 3년마다 1번 심사하는 정적 인가 대신 **지속적 모니터링(Continuous Monitoring — ISCM)**을 통한 실시간 위험 관리가 강조됩니다.
- **실전/시험 함정**: 클라우드에서는 리소스가 분 단위로 생성·소멸되므로 연 1회 수동 감사 대신 자동화된 지속적 태세 평가(CSPM/Config Rules)로 RMF Monitor 단계를 구현해야 합니다.
