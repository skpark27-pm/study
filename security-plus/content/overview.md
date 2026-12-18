# CompTIA Security+ (SY0-701 / SY0-801) 종합 학습 가이드

> 전 세계에서 가장 대중적인 실무 보안 표준 자격증 **CompTIA Security+ (`SY0-701` · 2026년 11월 신버전 `SY0-801` 연계)** 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![Security+ Zero Trust & PKI](images/01_secplus_zerotrust_pki.svg)

---

## 1. 시험 개요 및 출제 청사진 (`SY0-701` & `SY0-801`)

CompTIA Security+는 벤더 중립적(Vendor-Neutral) 사이버 보안 핵심 역량을 검증하는 글로벌 표준 자격증으로, 미국 국방부(DoD 8140 / 8570 IAT Level II) 및 국내외 금융·클라우드 보안 실무의 기본 인증으로 자리잡고 있습니다.

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험 코드 및 일정** | **`SY0-701`** (2023년 11월 출시, **2027년 6월 11일까지** 응시 가능) · 차기 버전 **`SY0-801`** (2026년 11월 출시 예정, AI/LLM 보안 및 PQC 강화) |
| **문항 수 및 유형** | 최대 **90문항** — 객관식(단일/다중 선택) + **PBQ(Performance-Based Questions, 실기형 시뮬레이션)** |
| **시험 시간 / 합격선** | **90분** · **750 / 900점** (약 83% 수준, 문항별 차등 배점) |
| **권장 선수 경력** | Network+ 수준 네트워크 지식 + 보안 실무 2년 권장 (공식 필수 선수 조건 없음) |
| **유효기간 / 갱신** | 취득 후 **3년** · CEU 50학점 이수 또는 상위 자격증(CySA+, PenTest+, SecurityX) 취득 시 자동 갱신 |

### 공식 5개 도메인 비중 vs 본 포털 4대 통합 매핑

| 공식 SY0-701 도메인 | 공식 비중 | 본 포털 통합 모듈 | 핵심 출제 키워드 |
| :--- | :---: | :--- | :--- |
| **1.0 General Security Concepts** | 12% | **Domain 1** (34% 통합) | CIA, Zero Trust(PE/PA/PEP), 보안 통제 유형, PKI·암호화, 변경 관리 |
| **2.0 Threats, Vulnerabilities, & Mitigations** | 22% | **Domain 1** (34% 통합) | 사회공학(BEC·Watering Hole), 악성코드, 공급망, CVE/CVSS, 취약점 완화 |
| **3.0 Security Architecture** | 18% | **Domain 2** (18%) | 클라우드/IaC, SASE/SSE, WAF/NGFW/NAC/CASB, RAID·백업(3-2-1), 복원력 |
| **4.0 Security Operations** | **28%** *(최다)* | **Domain 3** (28%) | SIEM/SOAR/XDR, IDS/IPS, 로그 상관분석, 사고 대응(PICERL), 디지털 포렌식 |
| **5.0 Security Program Management & Oversight** | 20% | **Domain 4** (20%) | GRC, 리스크 계산(ALE/SLE), 계약서(SLA/MSA/SOW/MOU/NDA), 규정 준수 |

> **🎯 시험 전략 핵심**: **Domain 4(Security Operations, 28%)** 와 **Domain 2(Threats & Mitigations, 22%)** 두 영역만으로 전체 배점의 **50%** 를 차지합니다. 단순 암기보다 "주어진 로그·네트워크 다이어그램·공격 시나리오에서 **가장 적절한 첫 번째 조치(FIRST)** 또는 **근본 원인(Root Cause)**"을 고르는 상황 판단력이 합격을 가릅니다.

---

## 2. 2025–2026 최신 보안 트렌드 및 `SY0-801` 연계 포인트

1. **Zero Trust Architecture (NIST SP 800-207) 심화**: 경계 기반(Perimeter) 방어의 종말과 **Control Plane(PE/PA) vs Data Plane(PEP)** 분리 구조, 지속적 적응형 신뢰 평가(CARTA), Device Attestation이 핵심입니다.
2. **AI / LLM 보안 위협 및 방어**: 프롬프트 인젝션(Direct/Indirect Prompt Injection), 모델 오염(Data Poisoning), Shadow AI 정보 유출, AI 기반 피싱·딥페이크 대응이 신버전(`SY0-801`)에서 대폭 강화됩니다.
3. **양자내성암호(PQC) 및 암호화 민첩성(Crypto-Agility)**: NIST 표준 PQC 알고리즘(ML-KEM/Kyber, ML-DSA/Dilithium) 전환 준비, TLS 1.3 및 mTLS 필수화, OCSP Stapling을 통한 프라이버시 보호가 강조됩니다.
4. **클라우드 네이티브 보안(CNAPP / SASE / IaC)**: CI/CD 파이프라인 내 SAST/DAST/SCA 통합, 컨테이너·서버리스 보안, SASE(SD-WAN + ZTNA/SWG/CASB) 아키텍처가 빈출됩니다.

---

## 3. 3단계 합격 학습 로드맵 (6~8주 완성)

| 단계 | 기간 | 학습 목표 | 실행 전략 및 CBT 활용 |
| :--- | :---: | :--- | :--- |
| **1단계: 개념 체계화** | 1~2주 | 5대 도메인 용어 및 아키텍처 구조 확립 | Domain 1~4 교재 정독 + `glossary.md` 핵심 용어 40선 암기, 유사 개념 비교표(예: `WAF vs NGFW`, `Due Diligence vs Due Care`) 정리 |
| **2단계: 시나리오·PBQ 숙달** | 3~5주 | 공격/방어 시나리오 및 로그·CLI 판독 훈련 | 방화벽 ACL, `nmap`/`tcpdump`/SIEM 로그, 인증서 체인 검증 등 PBQ 유형 집중 연습 + 도메인별 CBT 1차 회독 |
| **3단계: 실전 모의 및 약점 보완** | 6~8주 | 90분 시간 배분 및 함정 선지 제거 | 90문항 풀세트 모의고사(목표 85%+), 오답 노트로 `FIRST / BEST / MOST likely` 키워드 감각 완성 |

---

## 4. 공식 리소스 및 실무 레퍼런스

- **CompTIA 공식 시험 목표(Exam Objectives)**: [CompTIA Security+ SY0-701 Objectives PDF](https://www.comptia.org/certifications/security) — 시험에 출제되는 모든 약어(Acronym List)와 세부 항목의 공식 기준서입니다.
- **NIST Cybersecurity Framework (CSF 2.0) & SP 800-207**: Govern(GV) 기능이 추가된 CSF 2.0 6대 기능과 Zero Trust 표준 문서.
- **MITRE ATT&CK® Matrix**: 공격자 TTP(Tactics, Techniques, and Procedures) 및 Threat Hunting 실무 프레임워크.
- **OWASP Top 10 & API Security Top 10**: SQLi, XSS, SSRF, Broken Access Control(BOLA) 등 웹/API 취약점 표준.
