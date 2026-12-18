# ISC2 CISSP (2024–2026 CAT) 종합 학습 가이드

> **2024–2026 최신 CAT 시험 기준(8대 도메인)** 을 반영한 글로벌 최고 권위 정보보안 관리자 교재 및 **2,000문항 고난도 CBT**입니다. 단순 기술 암기를 넘어 **CISO·보안 아키텍트 관점의 리스크 기반 의사결정** 역량을 완성하도록 설계되었습니다.

![CISSP Risk & BCP](images/01_cissp_risk_bcp.svg)

## 1. ISC2 CISSP CAT 시험 구조 및 합격 전략

ISC2 CISSP(Certified Information Systems Security Professional)는 2024년 4월 개정된 최신 시험 아웃라인(2024–2026 CAT 기준)을 따르며, 전 세계 모든 언어 시험이 **CAT(Computerized Adaptive Testing, 컴퓨터 적응형 테스트)** 방식으로 시행됩니다.

| 평가 항목 | 세부 시험 사양 (2024–2026 CAT) | 수험자 주의사항 |
| :--- | :--- | :--- |
| **문항 수** | **100 ~ 150문항** (채점 문항 75~125 + 미채점 연구 문항 25) | 100문항 시점에서 95% 신뢰구간 합격/불합격 확정 시 조기 종료 |
| **시험 시간** | **180분 (3시간)** | 문항당 평균 1.2분 배분, **이전 문제 되돌아가기(Review) 불가** |
| **합격 기준** | **700 / 1,000점** (Scaled Score) | 도메인별 과락은 없으나 전 도메인에서 기준선(Above Proficiency) 이상 필요 |
| **출제 방식** | 실시간 난이도 적응형 (IRT 기반) | 앞선 문제를 맞히면 다음 문제 난이도 상승, 틀리면 하락 |
| **핵심 마인드셋** | **Think Like a Manager (관리자처럼 생각하라)** | 직접 CLI 설정·패킷 차단보다 **정책·승인·리스크 평가·인명 안전** 우선 |

### 관리자(Manager) 의사결정 4대 우선순위
시험에서 "가장 먼저(FIRST)", "가장 좋은(BEST)", "가장 중요한(MOST)"을 물을 때는 반드시 아래의 계층적 우선순위를 적용합니다.
1. **인명 안전(Human Safety) 최우선**: 화재·재난·물리적 위협 상황에서는 데이터나 서버 복구보다 인명 대피와 생명 보호가 절대적 1순위입니다.
2. **비즈니스 목표 정렬 및 법적 준수**: 보안 통제는 비즈니스를 지원(Enable)해야 하며, 규제·법률·계약(SLA/NDA) 준수가 기술적 최적화보다 우선합니다.
3. **리스크 기반 판단(Risk-Based Decision)**: 모든 취약점을 즉시 패치하는 것이 아니라, 자산 가치(AV)와 위협 수준을 평가해 **수용·완화·전가·회피** 중 비용 효과적인 결정을 내립니다.
4. **절차·정책·승인 선행**: 기술적 변경(방화벽 룰 수정, 시스템 격리 해제 등) 전에는 반드시 **변경 관리(Change Management) 승인**과 경영진(Senior Management)의 책임 인수가 선행됩니다.

---

## 2. 8대 공식 도메인 가중치 및 4대 학습 모듈 매핑

2024년 4월 개정으로 Domain 1의 비중이 15%→16%로 상향되고, Domain 8이 11%→10%로 조정되었습니다. 본 포털은 연관성이 높은 두 개 도메인씩 묶어 4개의 심화 모듈로 구성했습니다.

| 포털 모듈 | 포함된 공식 ISC2 도메인 (가중치) | 합산 비중 | 핵심 출제 키워드 |
| :--- | :--- | :---: | :--- |
| **Module 1** (`domain1`) | **D1.** Security and Risk Management (**16%**) <br>**D2.** Asset Security (**10%**) | **26%** | CIA Triad, 거버넌스, ALE/SLE/ARO, BCP/DRP (`MTD ≥ RTO + WRT`), 데이터 분류·생명주기, NIST SP 800-88 |
| **Module 2** (`domain2`) | **D3.** Security Architecture and Engineering (**13%**) <br>**D4.** Communication and Network Security (**13%**) | **26%** | BLP/Biba/Clark-Wilson, 양자내성암호(PQC), PKI·전자서명 vs HMAC, Zero Trust, IPSec ESP/AH, SDN/SASE |
| **Module 3** (`domain3`) | **D5.** Identity and Access Management (**13%**) <br>**D6.** Security Assessment and Testing (**12%**) | **25%** | OIDC/OAuth 2.0/SAML/Kerberos, MAC/DAC/RBAC/ABAC, SOC 1/2/3(Type I/II), SAST/DAST/IAST, 모의해킹 |
| **Module 4** (`domain4`) | **D7.** Security Operations (**13%**) <br>**D8.** Software Development Security (**10%**) | **23%** | RFC 3227 휘발성 순서, IR 6단계, SOAR/SIEM, DB Inference/Aggregation, DevSecOps, SBOM, OWASP Top 10 |

---

## 3. 2024–2026 최신 개정 핵심 트렌드 (Key Exam Updates)

최근 CISSP CAT 시험은 전통적인 온프레미스 네트워크·암호학뿐만 아니라 현대 엔터프라이즈 환경의 핵심 위협을 집중적으로 다룹니다.

- **제로 트러스트 아키텍처 (Zero Trust Architecture, NIST SP 800-207)**: 경계 기반(Perimeter) 신뢰를 폐기하고 "절대 신뢰하지 말고 항상 검증하라(Never Trust, Always Verify)" 원칙을 적용합니다. PDP(Policy Decision Point)와 PEP(Policy Enforcement Point) 분리, 마이크로세그멘테이션, 지속적 적응형 신뢰 평가가 핵심입니다.
- **클라우드·컨테이너 및 AI 보안**: 공유 책임 모델(Shared Responsibility Model)에 따른 IaaS/PaaS/SaaS 통제 범위 구분, CASB·CSPM·CWPP 활용, 생성형 AI/LLM 환경의 **프롬프트 인젝션(Prompt Injection)**, 학습 데이터 중독(Data Poisoning), 모델 도난 및 AI 거버넌스(NIST AI RMF)가 출제됩니다.
- **공급망 보안(SCRM) 및 SBOM**: SolarWinds, Log4j 이후 제3자 벤더 리스크 관리가 대폭 강화되었습니다. **SBOM(Software Bill of Materials)** 을 통한 오픈소스/서드파티 컴포넌트 투명성 확보, SLSA 프레임워크, 코드 서명 검증이 중요합니다.
- **NIST CSF 2.0 (2024년 2월 발표)**: 기존 5대 기능(Identify, Protect, Detect, Respond, Recover)의 최상위에 **Govern(거버넌스)** 기능이 추가되어 6대 기능 체계로 확장되었습니다. 거버넌스는 조직 전체의 사이버보안 리스크 전략과 정책을 총괄합니다.
- **양자내성암호 (Post-Quantum Cryptography, PQC)**: 쇼어 알고리즘(Shor's Algorithm)에 의한 RSA/ECC 무력화 위협("Harvest Now, Decrypt Later")에 대비해 **NIST FIPS 203 (ML-KEM / Kyber)**, **FIPS 204 (ML-DSA / Dilithium)** 등 격자 기반(Lattice-based) 암호 표준 전환 전략이 다뤄집니다.

---

## 4. 3단계 합격 로드맵 및 공식 학습 리소스

### 3단계 마스터 플랜
1. **1단계: 개념 체계화 (4주)** — 본 포털의 `Module 1 ~ 4` 정독을 통해 도메인 간 연결고리(예: D1 리스크 평가 → D6 감사 검증 → D7 운영 모니터링)를 이해하고, `용어사전`의 40여 개 핵심 개념과 함정 포인트를 숙지합니다.
2. **2단계: 관리자 관점 문제 풀이 (4주)** — 2,000문항 CBT에서 오답 노트를 작성할 때 "왜 기술적 답안이 오답이고 정책/절차적 답안이 정답인가?"를 역추적합니다. 특히 4지선다 중 2개의 그럴듯한 보기에서 **더 포괄적이고 선행되는 관리적 통제**를 고르는 훈련을 반복합니다.
3. **3단계: CAT 실전 모의고사 (2주)** — 100~150문항 연속 풀이로 180분 집중력을 유지하고, 앞선 문제로 돌아갈 수 없는 CAT 특성에 맞춰 **소거법(Elimination)** 과 **문장 키워드 분석(MOST/FIRST/BEST/LEAST)** 속도를 완성합니다.

### 공식 ISC2 참고 자료
- **ISC2 CISSP Exam Outline (2024)**: [isc2.org/certifications/cissp](https://www.isc2.org/certifications/cissp) — 8대 도메인 공식 세부 항목 및 시험 정책
- **ISC2 Official Study Guide (OSG 10th Edition)** & **CBK (6th Edition)** — 공식 기본서 및 백과사전
- **NIST Special Publications**: SP 800-37(RMF), SP 800-53(보안 통제), SP 800-61(사고 대응), SP 800-88(미디어 삭제), SP 800-207(제로 트러스트)
