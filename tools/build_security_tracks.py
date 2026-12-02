#!/usr/bin/env python3
"""
Build Security & Privacy category tracks (3 tracks, 2,000 Qs each = 6,000 Qs):
  1. /cissp          (ISC2 CISSP 2024-2026 CAT)
  2. /security-plus  (CompTIA Security+ SY0-701 / SY0-801)
  3. /aws-security   (AWS Certified Security - Specialty SCS-C03)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

# ==============================================================================
# 1. ISC2 CISSP (2024-2026 CAT)
# ==============================================================================
CISSP_CFG = {
    "slug": "cissp",
    "prefix": "CISSP",
    "title": "ISC2 CISSP (2024–2026 CAT)",
    "short_title": "ISC2 CISSP",
    "subtitle": "8대 보안 도메인 · 리스크 거버넌스(ALE/BCP/DRP) · 보안모델(BLP/Biba)·암호학 · IAM·네트워크 · SOC·DevSecOps 심층 교재 & 2,000문항 CBT",
    "badge_text": "ISC2 · CISSP CAT",
    "accent": "#0f766e",
    "accent_dark": "#115e59",
    "accent_light": "#f0fdfa",
    "grad_end": "#134e4a",
    "passing_pct": 70,
    "passing_label": "700/1000점 (70%) 합격",
    "official_count": 100,
    "official_min": 180,
    "glossary_placeholder": "키워드 검색 (예: Bell-LaPadula, Biba, ALE, MTD, RTO, RPO, NIST 800-88, Kerberos, SOC 2, RFC 3227)...",
    "seed": 20261221,
    "svgs": [
        (
            "01_cissp_risk_bcp.svg",
            "CISSP Risk Governance, BCP/DRP & Asset Lifecycle",
            "인명 안전 최우선 · 정량 리스크(ALE = AV×EF×ARO) · MTD ≥ RTO + WRT · NIST SP 800-88",
            [
                ("1. Risk & Governance", "DOMAIN 1 (16%)", [
                    ("인명 안전 최우선", "Human Safety > 비즈니스 > 기술 통제"),
                    ("ALE = SLE × ARO", "Safeguard Value > 0일 때만 투자"),
                    ("Owner vs Custodian", "최종 책임(경영) vs 실무 통제(IT)"),
                    ("Deterrent / Preventive", "억제·예방·탐지·교정·보상 통제"),
                ]),
                ("2. BCP / DRP Metrics", "RESILIENCE", [
                    ("RPO (데이터 손실)", "백업 주기 결정 기준"),
                    ("RTO + WRT ≤ MTD", "복구시간 + 검증시간 ≤ 최대허용중단"),
                    ("Mirrored / Hot / Warm", "비용 vs 복구속도 DR 사이트 선택"),
                    ("Parallel vs Full Test", "무중단 병행검증 vs 최고현실성 전면중단"),
                ]),
                ("3. Asset & Crypto", "DOMAIN 2 & 3 (23%)", [
                    ("NIST SP 800-88", "Clear(재사용) / Purge(Crypto-shred) / Destroy"),
                    ("BLP vs Biba 모델", "기밀성(No Read Up) vs 무결성(No Write Up)"),
                    ("전자서명 vs 암호화", "송신자 개인키 서명 vs 수신자 공개키 암호화"),
                    ("HMAC vs Digital Sig", "공유키 무결성·인증(부인방지 X) vs 부인방지 O"),
                ]),
            ],
        ),
        (
            "02_cissp_iam_soc.svg",
            "CISSP Network, IAM Federation, Testing & SOC Operations",
            "IPSec ESP/AH · SAML/OAuth/OIDC/Kerberos · SAST/DAST/SOC 2 · RFC 3227 포렌식",
            [
                ("4. Network & IAM", "DOMAIN 4 & 5 (26%)", [
                    ("IPSec ESP vs AH", "ESP 암호화+NAT-T vs AH 무결성만(NAT 깨짐)"),
                    ("SAML / OAuth / OIDC", "XML SSO / 인가(Authorization) / 인증(ID Token)"),
                    ("Kerberos (Port 88)", "대칭키 KDC(AS+TGS)·5분 시계 동기화"),
                    ("MAC / DAC / RBAC / ABAC", "레이블 강제 vs 소유자 vs 직무 vs 속성 동적"),
                ]),
                ("5. Assessment & Audit", "DOMAIN 6 (12%)", [
                    ("SOC 1 / SOC 2 / SOC 3", "재무보고 / 신뢰기준(NDA) / 공개요약"),
                    ("Type I vs Type II", "특정 시점 설계 vs 6~12개월 운영 실효성"),
                    ("SAST / DAST / IAST", "화이트박스 정적 / 블랙박스 동적 / 런타임 통합"),
                    ("FAR vs FRR vs CER", "오수락(보안위협) vs 오거부(편의저하)"),
                ]),
                ("6. SOC & SDLC", "DOMAIN 7 & 8 (23%)", [
                    ("RFC 3227 휘발성 순서", "레지스터 → RAM → 네트워크 → 디스크 → 백업"),
                    ("Chain of Custody", "디지털 증거 법정 효력 무결성 이력 관리"),
                    ("Inference / Aggregation", "간접 추론·결합 기밀 노출 → Polyinstantiation"),
                    ("DevSecOps & SBOM", "SDLC 전 주기 보안 게이트·공급망 관리"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "⚖️", "D1: 리스크 · 거버넌스 · 자산보안", 26, 520, "Domain 1 & 2: 보안·리스크 관리 및 자산 보안 (26%)", [
            ("리스크 분석, BCP/DRP 및 미디어 폐기 (NIST SP 800-88)", [
                {
                    "name": "정량적 리스크 분석 (`ALE = AV × EF × ARO` & Safeguard Value)",
                    "option": "자산가치(AV)·노출계수(EF)·연간발생률(ARO)로 연간예상손실(ALE)을 산출하고 `(ALE_before - ALE_after) - ACS > 0`인 통제에만 투자한다",
                    "best_for": "경영진에게 보안 통제 투자의 비용 대비 효과(ROI)를 객관적 화폐 단위로 정당화",
                    "constraint": "통제 연간 운영비(ACS)가 위험 감소액을 초과하는 과잉 보안 투자 방지",
                    "limit": "정성적 리스크 분석(High/Med/Low)은 빠르고 주관적 우선순위에 유리하지만 정확한 예산 ROI 계산에는 정량적 ALE 공식이 필요함",
                    "diff": "기술적 최신성만으로 보안 장비를 구매하는 대신 비즈니스 가치 기반의 합리적 리스크 의사결정을 보장합니다.",
                },
                {
                    "name": "BCP/DRP 복구 지표 (`MTD ≥ RTO + WRT` 및 `RPO`)",
                    "option": "비즈니스 영향분석(BIA)으로 최대허용중단시간(MTD)을 산정하고, 시스템 복구(RTO)와 데이터 검증·업무재개(WRT) 합이 MTD 이내이며 RPO를 충족하도록 백업·DR을 설계한다",
                    "best_for": "인프라 복구(RTO) 직후 정합성 검증 시간(WRT)을 누락해 실제 업무 재개가 MTD를 초과하는 DR 실패 방지",
                    "constraint": "RPO(최대 허용 데이터 손실량)에 맞춰 스냅샷·복제 주기를 역산 설계",
                    "limit": "RTO만 MTD에 맞추고 WRT(무결성 검증·업무 전환 시간)를 빠뜨리면 실제 재해 시 회복 불가능한 비즈니스 피해가 발생함",
                    "diff": "단순 백업 주기(RPO)나 서버 기동 시간(RTO)을 넘어 `MTD ≥ RTO + WRT` 공식으로 전사 연속성을 보장합니다.",
                },
                {
                    "name": "NIST SP 800-88 미디어 삭제 (Clearing vs Purging vs Destruction)",
                    "option": "재사용 SSD·클라우드 스토리지에는 암호화 삭제(Cryptographic Erasure, Purging)를, 폐기 기밀 매체에는 물리적 파쇄(Destruction)를 적용하며 SSD에 자기 소거(Degaussing)를 쓰지 않는다",
                    "best_for": "SSD 웨어레벨링·클라우드 공유 스토리지에서 데이터 잔류(Data Remanence)로 인한 기밀 유출 원천 차단",
                    "constraint": "매체 재사용 여부와 데이터 기밀 등급에 따른 적정 삭제 수준 선택",
                    "limit": "Degaussing은 자기 매체(HDD/테이프)에만 유효하며 플래시 메모리 기반 SSD에는 전혀 효과가 없음",
                    "diff": "단순 논리 덮어쓰기(Clearing)나 SSD 대상 무효한 Degaussing 대비 암호화 파기(Crypto-shredding)가 현대 표준입니다.",
                },
                {
                    "name": "DR 테스트 유형 (Parallel vs Simulation vs Full Interruption)",
                    "option": "운영 시스템 중단 없이 DR 사이트의 실제 트랜잭션 처리 능력을 검증하려면 Parallel(병행) 테스트를 수행하고, Full Interruption은 최고 리스크를 감수할 승인 하에만 실시한다",
                    "best_for": "프로덕션 서비스 중단 리스크 제로로 보조 DR 사이트의 실제 가동 및 데이터 정합성을 입증",
                    "constraint": "단순 탁상 검토(Checklist/Walk-through)의 한계를 넘어 실제 보조 시스템 기동 검증",
                    "limit": "Full Interruption 테스트는 실제 주 센터를 끄므로 가장 현실적이지만 프로덕션 장애 위험이 가장 크며, Walk-through는 실제 장비를 구동하지 않음",
                    "diff": "프로덕션 무중단과 실제 DR 가동 검증을 동시에 달성하는 실무 최적 균형점은 Parallel 테스트입니다.",
                },
            ]),
        ]),
        ("domain2", "🔐", "D2: 보안 아키텍처 · 모델 · 암호학", 26, 520, "Domain 3 & 4: 보안 아키텍처·엔지니어링 및 네트워크 보안 (26%)", [
            ("보안 모델, 암호학 키 사용 및 IPSec 프로토콜", [
                {
                    "name": "Bell-LaPadula (기밀성) vs Biba (무결성) vs Clark-Wilson vs Brewer-Nash",
                    "option": "군사 기밀 유출 방지에는 Bell-LaPadula(No Read Up / No Write Down), 데이터 무결성 오염 방지에는 Biba(No Read Down / No Write Up), 상용 직무분리에는 Clark-Wilson을 적용한다",
                    "best_for": "기밀성 중심(BLP)·무결성 중심(Biba)·상용 트랜잭션(Clark-Wilson)·이해충돌 방지(Brewer-Nash/Chinese Wall) 모델의 정확한 매핑",
                    "constraint": "상위 기밀 문서를 하위 등급으로 써서 유출하는 `*`-Property 위반 방지",
                    "limit": "Bell-LaPadula는 기밀성만 다루므로 무결성 보호가 없으며, 반대로 Biba는 기밀성을 보장하지 않음",
                    "diff": "시험 최다 출제 4대 보안 모델의 핵심 규칙 방향(Read/Write Up vs Down)을 정확히 구분합니다.",
                },
                {
                    "name": "전자서명(송신자 개인키) vs 비대칭 암호화(수신자 공개키) vs HMAC",
                    "option": "부인방지(Non-repudiation)·무결성·인증이 필요하면 메시지 해시를 송신자 개인키로 서명(Digital Signature)하고, 기밀성 전송은 수신자 공개키로 대칭 세션키를 암호화한다",
                    "best_for": "법적 효력이 있는 계약·감사 로그에서 송신자가 발송 사실을 부인할 수 없도록 암호학적으로 입증",
                    "constraint": "대용량 평문 자체를 RSA로 암호화하지 않고 하이브리드 암호화(AES 대칭키 + RSA 키 교환) 적용",
                    "limit": "HMAC은 대칭 공유키를 양쪽이 모두 알고 있으므로 무결성·인증은 제공하지만 부인방지(Non-repudiation)는 제공할 수 없음",
                    "diff": "HMAC(공유키, 부인방지 불가)과 전자서명(송신자 개인키, 부인방지 가능) 및 기밀성 암호화(수신자 공개키)를 명확히 분리합니다.",
                },
                {
                    "name": "IPSec ESP vs AH & Tunnel vs Transport Mode",
                    "option": "NAT 환경을 통과하는 Site-to-Site VPN에서 전체 원본 IP 패킷을 암호화하려면 IPSec ESP(프로토콜 50) + Tunnel Mode + NAT-T(UDP 4500)를 구성한다",
                    "best_for": "공용 인터넷 구간에서 내부 사설 IP 헤더까지 은닉하고 NAT 게이트웨이와 호환되는 안전한 게이트웨이 간 VPN 구축",
                    "constraint": "기밀성(암호화)과 무결성·인증을 동시에 제공",
                    "limit": "AH(프로토콜 51)는 암호화를 제공하지 않으며 IP 헤더까지 해시하므로 NAT 통과 시 패킷이 깨짐; Transport Mode는 페이로드만 암호화해 호스트 간 통신용임",
                    "diff": "AH의 무암호화·NAT 비호환 한계를 ESP Tunnel Mode로 완벽히 해결합니다.",
                },
                {
                    "name": "생체인증 지표 (`FAR` vs `FRR` vs `CER/EER`)",
                    "option": "고보안 시설에서는 권한 없는 침입자가 통과하는 오수락률(FAR, Type II Error)을 최소화하도록 민감도를 높이고, 벤더 간 시스템 정확도 비교는 교차오류율(CER)이 낮은 제품을 선택한다",
                    "best_for": "보안 사고(FAR)와 사용자 불편(FRR) 간 트레이드오프 조정 및 생체인증 장비의 객관적 성능 비교",
                    "constraint": "CER(FAR = FRR 지점)이 낮을수록 전반적 인식 정확도가 우수함",
                    "limit": "FRR(Type I, 정상 사용자 거부)을 0으로 낮추려 민감도를 느슨하게 하면 침입을 허용하는 FAR(Type II)이 급증해 보안이 붕괴함",
                    "diff": "사용성 지표(FRR)보다 보안 치명도가 높은 FAR 통제와 객관적 비교 기준(CER)을 명확히 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "🪪", "D3: IAM · 페더레이션 · 보안 감사", 25, 500, "Domain 5 & 6: IAM, 접근통제 모델 및 보안 평가·감사 (25%)", [
            ("페더레이션 인증, 접근통제 모델 및 SOC/애플리케이션 테스트", [
                {
                    "name": "SAML 2.0 vs OAuth 2.0 vs OIDC vs Kerberos",
                    "option": "엔터프라이즈 웹 SSO에는 XML 기반 SAML 2.0, API 위임 인가에는 OAuth 2.0, 모바일/웹 현대적 사용자 인증에는 OIDC(ID Token), 사내 AD 티켓 SSO에는 Kerberos(포트 88)를 선택한다",
                    "best_for": "인증(Authentication: OIDC/SAML/Kerberos)과 인가(Authorization: OAuth 2.0) 프로토콜의 정확한 아키텍처 매칭",
                    "constraint": "Kerberos 환경에서 리플레이 공격 방지를 위해 KDC와 클라이언트 간 5분 이내 시간 동기화(NTP) 유지",
                    "limit": "OAuth 2.0 단독은 인가(Authorization) 프레임워크일 뿐 사용자 신원 인증(Authentication) 프로토콜이 아니므로 OIDC 레이어가 필요함",
                    "diff": "OAuth 2.0과 OIDC, SAML과 Kerberos의 프로토콜 계층·토큰 형식 차이를 정확히 구분합니다.",
                },
                {
                    "name": "접근통제 모델 (MAC vs DAC vs RBAC vs ABAC)",
                    "option": "기밀 등급 레이블 기반 강제 격리는 MAC, 직무 기반 대규모 조직 관리는 RBAC, 사용자·리소스·시간·위치 속성을 실시간 평가하는 제로 트러스트에는 ABAC을 채택한다",
                    "best_for": "조직 보안 정책(강제 격리 vs 직무 관리 vs 동적 문맥 제어)에 맞는 접근통제 아키텍처 선택",
                    "constraint": "소유자 재량(DAC)에서 발생하는 트로이목마 권한 전파 위험 차단",
                    "limit": "DAC는 파일 소유자가 임의로 권한을 변경할 수 있어 기밀 유출에 취약하며, RBAC은 조건이 많아질수록 역할 폭발(Role Explosion)이 발생함",
                    "diff": "정적 역할(RBAC)의 한계를 넘어 동적 문맥 기반(ABAC) 및 시스템 강제(MAC) 모델의 용도를 명확히 구분합니다.",
                },
                {
                    "name": "SOC 1 vs SOC 2 vs SOC 3 & Type I vs Type II",
                    "option": "클라우드 벤더의 보안·가용성·기밀성 통제가 지난 12개월간 실제로 지속 작동했는지 NDA 하에 상세 검증하려면 SOC 2 Type II 보고서를 요청한다",
                    "best_for": "B2B 클라우드·SaaS 벤더의 보안 통제 운영 실효성을 제3자 공인 감사 보고서로 정밀 검증",
                    "constraint": "재무보고 통제는 SOC 1, 대중 공개용 요약본은 SOC 3, 특정 시점 설계만 검증하는 것은 Type I으로 구분",
                    "limit": "SOC 2 Type I은 특정 하루의 설계 상태만 증명하므로 연중 운영 실효성(Type II)을 보장하지 않으며, SOC 3에는 상세 테스트 결과가 누락됨",
                    "diff": "감사 목적(재무 vs 신뢰기준)과 검증 기간(시점 Type I vs 기간 Type II)을 정확히 매칭합니다.",
                },
                {
                    "name": "SAST vs DAST vs IAST vs Fuzzing",
                    "option": "개발 초기 소스코드 정적 결함은 SAST, 실행 중 앱의 블랙박스 환경·인증 취약점은 DAST, 런타임 에이전트 정밀 추적은 IAST, 비정상 입력 크래시 탐지는 Fuzzing으로 조합한다",
                    "best_for": "SDLC 전 단계(코딩→빌드→스테이징)에서 화이트박스·블랙박스 보안 결함을 상호 보완적으로 탐지",
                    "constraint": "SAST의 높은 오탐(False Positive)을 DAST/IAST 실증 결과로 교차 검증",
                    "limit": "SAST는 소스코드만 보므로 실행 시점 설정 오류·인증 우회를 놓치며, DAST는 소스코드 라인 위치를 직접 지목하지 못함",
                    "diff": "단일 도구에 의존하지 않고 각 테스트 기법의 강점과 SDLC 적용 시점을 최적화합니다.",
                },
            ]),
        ]),
        ("domain4", "🛡️", "D4: 보안 운영 · 포렌식 · SDLC 보안", 23, 460, "Domain 7 & 8: 보안 운영, 디지털 포렌식 및 소프트웨어 개발 보안 (23%)", [
            ("디지털 포렌식, 사고 대응 및 DB/SDLC 보안", [
                {
                    "name": "RFC 3227 휘발성 순서(Order of Volatility) & Chain of Custody",
                    "option": "침해 서버에서 CPU 레지스터·캐시 → 메모리(RAM) → 네트워크 연결·프로세스 → 디스크 순으로 가장 휘발성이 높은 증거부터 수집하고 Chain of Custody로 해시·인계 이력을 기록한다",
                    "best_for": "메모리 상주 파일리스 악성코드·복호화 키를 소실하지 않으면서 법정 증거 능력을 완벽히 보존",
                    "constraint": "원본 디스크 직접 분석 금지(쓰기 방지 장치 + Bit-stream 복제본 분석)",
                    "limit": "침해 서버 전원을 먼저 끄거나 재부팅하면 RAM의 핵심 공격 증거가 영구 소실되며, Chain of Custody 누락 시 법정 증거가 기각됨",
                    "diff": "일반 장애 복구(즉시 재부팅)와 정반대인 포렌식 증거 보전 원칙(휘발성 우선 수집)을 준수합니다.",
                },
                {
                    "name": "데이터베이스 Inference(추론) & Aggregation(결합) 공격 방어",
                    "option": "비민감 개별 질의 조합으로 기밀을 역추론(Inference)하거나 소량 데이터를 모아 기밀화(Aggregation)하는 공격을 Polyinstantiation과 셀 억제·질의 제한으로 방어한다",
                    "best_for": "다중 보안 등급 DB에서 권한 없는 사용자가 간접 통계 질의만으로 연봉·기밀 정보를 유추하는 우회 유출 차단",
                    "constraint": "동일 기본키에 보안 등급별 서로 다른 행을 유지(Polyinstantiation)해 기밀 존재 자체를 은닉",
                    "limit": "단순 테이블 단위 RBAC만으로는 허용된 집계(AVG/COUNT) 질의를 반복해 특정 개인 값을 역산하는 Inference 공격을 막지 못함",
                    "diff": "접근 통제 우회형 DB 추론·결합 공격에 특화된 고급 데이터베이스 보안 통제입니다.",
                },
                {
                    "name": "위협 모델링 (STRIDE vs PASTA vs DREAD)",
                    "option": "설계 단계에서 스푸핑·변조·부인·정보유출·DoS·권한상승 6대 위협을 체계적으로 도출하려면 STRIDE를, 공격자 중심 리스크 기반 심층 분석에는 PASTA를 적용한다",
                    "best_for": "코딩 전 아키텍처 데이터 흐름도(DFD) 단계에서 구조적 보안 결함을 Shift-Left로 사전 제거",
                    "constraint": "주관적 점수 편향이 큰 DREAD 대신 체계적 분류 모델(STRIDE/PASTA) 활용",
                    "limit": "배포 후 침투 테스트만으로 설계 결함을 찾으면 아키텍처 전면 재작업 비용이 수십 배로 폭증함",
                    "diff": "구현 버그가 아닌 아키텍처 설계 결함을 초기에 구조적으로 식별하는 위협 모델링 표준입니다.",
                },
                {
                    "name": "사고 대응(IR) 7단계 & Containment 우선순위",
                    "option": "사고 탐지·분류 후 섣불리 시스템을 포맷(Eradication)하지 않고 먼저 네트워크 격리(Containment)로 확산 차단·증거 보전 후 근본 원인 제거(Eradication)·복구·교훈 도출(Lessons Learned)을 수행한다",
                    "best_for": "랜섬웨어·측면 이동 확산을 즉각 봉쇄하면서도 재침입 경로(백도어)를 완전히 제거해 재발 방지",
                    "constraint": "모든 사고 대응은 사전 수립된 플레이북과 경영진·법무 보고 절차에 따라 수행",
                    "limit": "원인 분석과 격리 없이 바로 백업 복구만 하면 공격자가 남겨둔 백도어로 즉시 재감염됨",
                    "diff": "성급한 재부팅/포맷의 함정을 피하고 체계적 IR 생명주기(격리→근절→복구→회고)를 완수합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# ISC2 CISSP (2024–2026 CAT) 종합 학습 가이드

> **2024–2026 최신 CAT 시험 기준(8대 도메인)** 을 반영한 글로벌 최고 권위 정보보안 관리자 교재 및 **2,000문항 고난도 CBT**입니다.

![CISSP Risk & BCP](images/01_cissp_risk_bcp.svg)

## 1. CISSP CAT 시험 구조 & "Think Like a Manager" 원칙

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험 형식** | **CAT (컴퓨터 적응형 테스트)** · 100~150문항 · 180분 · **이전 문제 되돌아가기 불가** |
| **합격 기준** | 700 / 1,000점 (70%) |
| **핵심 의사결정 원칙** | ① **인명 안전(Human Safety) 최우선** → ② **비즈니스 정렬·리스크 기반 판단** → ③ **기술적 수정은 정책·승인 이후** |

## 2. 8대 공식 도메인 통합 학습 로드맵

1. **D1: 리스크·거버넌스 & 자산 보안 (26%)** — Domain 1(16%) + Domain 2(10%): ALE/SLE/ARO, BCP/DRP(`MTD ≥ RTO + WRT`), NIST SP 800-88
2. **D2: 보안 아키텍처·모델 & 네트워크 (26%)** — Domain 3(13%) + Domain 4(13%): BLP/Biba/Clark-Wilson, 전자서명 vs HMAC, IPSec ESP/AH
3. **D3: IAM·페더레이션 & 보안 감사 (25%)** — Domain 5(13%) + Domain 6(12%): SAML/OAuth/OIDC/Kerberos, MAC/DAC/RBAC/ABAC, SOC 1/2/3, SAST/DAST
4. **D4: 보안 운영·포렌식 & SDLC 보안 (23%)** — Domain 7(13%) + Domain 8(10%): RFC 3227 휘발성 순서, IR, Inference/Aggregation, STRIDE
""",
    "domain_mds": {
        "domain1": """# Domain 1 & 2: 보안·리스크 관리 및 자산 보안 (26%)

## 핵심 정량 공식 및 DR 지표
- **단일 예상 손실**: `SLE = AV(자산가치) × EF(노출계수)`
- **연간 예상 손실**: `ALE = SLE × ARO(연간발생률)`
- **통제 가치**: `Safeguard Value = (ALE_before - ALE_after) - ACS` (양수일 때만 투자)
- **연속성 부등식**: **`MTD(MTPD) ≥ RTO + WRT`** (복구 + 무결성 검증/업무재개 시간 합이 최대허용중단 이내)
- **NIST SP 800-88**: **Clear**(논리 덮어쓰기·재사용) / **Purge**(Degaussing=자기매체만, **SSD는 Cryptographic Erasure**) / **Destroy**(물리 파쇄).
""",
        "domain2": """# Domain 3 & 4: 보안 아키텍처·암호학 및 네트워크 (26%)

| 보안 모델 | 보호 목표 | 핵심 규칙 |
| :--- | :---: | :--- |
| **Bell-LaPadula (BLP)** | **기밀성 (Confidentiality)** | No Read Up / No Write Down (`*`-Property) |
| **Biba** | **무결성 (Integrity)** | No Read Down / No Write Up (`*`-Integrity) |
| **Clark-Wilson** | **상용 무결성** | Well-formed Transaction, 직무분리(SoD), Access Triple |
| **Brewer-Nash (Chinese Wall)** | **이해충돌 방지** | 경쟁 고객사 데이터셋 간 동적 접근 차단 |

- **전자서명**: 송신자 **개인키**로 해시 암호화 → 무결성 + 인증 + **부인방지(Non-repudiation)**. (HMAC은 공유키라 부인방지 불가!)
- **IPSec**: **ESP(50)** = 암호화+NAT-T 가능 / **AH(51)** = 암호화 없음+NAT 깨짐.
""",
        "domain3": """# Domain 5 & 6: IAM, 페더레이션 및 보안 평가·감사 (25%)

![CISSP IAM & SOC](images/02_cissp_iam_soc.svg)

- **인증 vs 인가**: **OAuth 2.0**은 위임 **인가(Authorization)**, **OIDC**는 OAuth 위 JWT **인증(Authentication)**, **SAML 2.0**은 XML 웹 SSO, **Kerberos**는 대칭키 티켓(포트 88, 5분 시간동기화).
- **SOC 보고서**: **SOC 1**(재무보고) / **SOC 2**(신뢰서비스 5대 기준, NDA 제한) / **SOC 3**(공개 요약). **Type I**(특정 시점 설계) vs **Type II**(6~12개월 운영 실효성).
""",
        "domain4": """# Domain 7 & 8: 보안 운영, 디지털 포렌식 및 SDLC 보안 (23%)

- **RFC 3227 휘발성 수집 순서**: `CPU 레지스터/캐시 → RAM(메모리) → 네트워크 상태/프로세스 → 디스크 → 원격 로그/백업`. (절대 전원부터 끄지 않음!)
- **DB Inference vs Aggregation**: 허용된 질의로 기밀을 간접 유추(Inference)하거나 소량 데이터를 모아 기밀화(Aggregation) → **Polyinstantiation**·셀 억제로 방어.
- **사고 대응(IR)**: 탐지 → **격리(Containment)** → 근절(Eradication) → 복구(Recovery) → 회고(Lessons Learned).
""",
    },
    "glossary_md": """# 📖 ISC2 CISSP 대백과 용어사전

### ALE / SLE / ARO
정량적 리스크 분석 공식. `SLE = AV × EF`, `ALE = SLE × ARO`. 연간 보안 통제 비용(ACS)이 ALE 감소액보다 작아야 투자 타당성이 성립합니다.

### Bell-LaPadula (BLP) vs Biba
BLP는 기밀성 모델(No Read Up, No Write Down), Biba는 무결성 모델(No Read Down, No Write Up)입니다.

### MTD / RTO / WRT / RPO
`MTD ≥ RTO + WRT`. RPO는 최대 허용 데이터 손실량(백업 주기), RTO는 시스템 복구 시간, WRT는 복구 후 검증·업무 재개 시간입니다.

### NIST SP 800-88 (Clear / Purge / Destroy)
미디어 삭제 표준. Degaussing은 HDD 등 자기 매체에만 작동하며, SSD·클라우드에는 **Cryptographic Erasure(암호화 키 파기)** 가 필수입니다.

### SOC 2 Type I vs Type II
SOC 2는 보안·가용성·기밀성 등 신뢰 기준 감사 보고서로, Type I은 특정 시점의 설계, Type II는 6~12개월간의 실제 운영 실효성을 증명합니다.

### RFC 3227 Order of Volatility
디지털 포렌식 증거 수집 시 레지스터·RAM처럼 전원이 꺼지면 즉시 소멸하는 휘발성 데이터부터 우선 확보해야 하는 원칙입니다.
""",
}

# ==============================================================================
# 2. CompTIA Security+ (SY0-701 / SY0-801)
# ==============================================================================
SECPLUS_CFG = {
    "slug": "security-plus",
    "prefix": "SECPLUS",
    "title": "CompTIA Security+ (SY0-701 / SY0-801)",
    "short_title": "CompTIA Security+",
    "subtitle": "Zero Trust · 위협/취약점 · 보안 아키텍처(PKI/TLS 1.3/SASE) · SOC 운영(SIEM/SOAR/XDR) · GRC 심층 교재 & 2,000문항 CBT",
    "badge_text": "COMPTIA · SY0-701 / 801",
    "accent": "#dc2626",
    "accent_dark": "#b91c1c",
    "accent_light": "#fef2f2",
    "grad_end": "#7f1d1d",
    "passing_pct": 83,
    "passing_label": "750/900점 (83%) 합격",
    "official_count": 90,
    "official_min": 90,
    "glossary_placeholder": "키워드 검색 (예: Zero Trust, PEP, OCSP Stapling, SIEM, SOAR, XDR, TLS 1.3, Salting, SASE, Differential)...",
    "seed": 20261222,
    "svgs": [
        (
            "01_secplus_zerotrust_pki.svg",
            "CompTIA Security+ Zero Trust & Modern PKI / TLS Architecture",
            "Control Plane(PE/PA) vs Data Plane(PEP) · OCSP Stapling · TLS 1.3 & mTLS",
            [
                ("1. Zero Trust Planes", "DOMAIN 1 (12%)", [
                    ("Policy Engine (PE)", "컨텍스트 기반 최종 접근 허용/거부 결정"),
                    ("Policy Admin (PA)", "세션 토큰·경로 생성 및 즉시 종료"),
                    ("Policy Enforcement (PEP)", "데이터 플레인에서 실제 트래픽 강제"),
                    ("Adaptive Identity", "기기 태세·위치·행위 지속 재검증"),
                ]),
                ("2. PKI & Cryptography", "TRUST & PRIVACY", [
                    ("OCSP Stapling", "서버가 CA 서명 폐지응답을 TLS에 첨부"),
                    ("TLS 1.3 (1-RTT + PFS)", "필수 ECDHE 순방향 비밀성·취약암호 제거"),
                    ("mTLS (Mutual TLS)", "서버·클라이언트 양방향 X.509 인증"),
                    ("Salting + Argon2/bcrypt", "레인보우테이블·무차별대입 동시 방어"),
                ]),
                ("3. Network Defense", "DOMAIN 3 (18%)", [
                    ("WAF vs NGFW", "L7 웹공격(SQLi/XSS) vs L3-L7 DPI/IPS"),
                    ("NAC (802.1X)", "네트워크 접속 전 단말 보안 태세 검사"),
                    ("SASE / CASB", "클라우드 SD-WAN+ZTNA / SaaS DLP 통제"),
                    ("Jump Server (Bastion)", "관리망 접근용 단일 강화 경유 호스트"),
                ]),
            ],
        ),
        (
            "02_secplus_soc_grc.svg",
            "Security Operations (SIEM/SOAR/XDR) & GRC Oversight",
            "Domain 4 (28% 최다 비중) 탐지·자동화 대응 및 Domain 5 계약·리스크 거버넌스",
            [
                ("Threat & Social Eng", "DOMAIN 2 (22%)", [
                    ("Spear / Whaling / BEC", "표적·경영진·이메일 사칭 송금 사기"),
                    ("Watering Hole", "표적 집단 자주 방문 사이트 사전 침해"),
                    ("Credentialed Scan", "인증 기반 내부 취약점 정밀 탐지(오탐↓)"),
                    ("Pen Test vs Vuln Scan", "실제 악용 증명 vs 알려진 취약점 목록화"),
                ]),
                ("SOC Stack", "DOMAIN 4 (28%)", [
                    ("SIEM (수집·상관분석)", "전사 로그 중앙 수집 및 경보 생성"),
                    ("SOAR (플레이북 자동화)", "경보 수신 시 격리·차단 워크플로우 자동화"),
                    ("EDR vs XDR vs MDR", "단말 전용 / 다계층 통합 / 24/7 외주운영"),
                    ("DLP vs FIM", "기밀 유출 차단 vs 시스템 파일 해시 변조탐지"),
                ]),
                ("GRC & Contracts", "DOMAIN 5 (20%)", [
                    ("SLA / MSA / SOW / MOU", "가용성 지표 / 기본계약 / 범위 / 비구속 의향"),
                    ("Full / Diff / Inc Backup", "차등(빠른복구) vs 증분(빠른백업)"),
                    ("MTTR vs MTBF", "평균 복구시간(↓) vs 평균 무고장시간(↑)"),
                    ("Due Diligence vs Care", "위험 사전조사(알기) vs 보호 실행(행하기)"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🧭", "D1: 보안 기초 · Zero Trust · 위협", 34, 680, "Domain 1 & 2: 일반 보안 개념, Zero Trust 및 위협·취약점 (34%)", [
            ("Zero Trust 아키텍처, 위협 행위자 및 사회공학 공격", [
                {
                    "name": "Zero Trust Control Plane (PE/PA) vs Data Plane (PEP)",
                    "option": "컨트롤 플레인의 Policy Engine(PE)이 접근을 결정하고 Policy Administrator(PA)가 세션을 제어하며, 데이터 플레인의 Policy Enforcement Point(PEP)가 실제 트래픽을 강제한다",
                    "best_for": "경계 기반 신뢰(Implicit Trust)를 폐기하고 모든 요청마다 신원·단말 태세를 동적으로 검증·강제",
                    "constraint": "정책 결정(PE)과 트래픽 집행(PEP)의 계층 분리로 확장성과 보안성 동시 확보",
                    "limit": "PEP는 데이터 플레인에서 PA의 지시를 집행할 뿐 스스로 신뢰 점수나 정책 결정을 계산하지 않음",
                    "diff": "전통적 VPN 경계 보안과 달리 내부망 트래픽까지 매 세션 단위로 검증하는 Zero Trust 핵심 컴포넌트입니다.",
                },
                {
                    "name": "사회공학 구분 (Spear Phishing vs Whaling vs BEC vs Watering Hole)",
                    "option": "임원 사칭 이메일로 재무팀 송금을 유도하는 공격은 BEC(Business Email Compromise), 표적 집단이 자주 방문하는 합법 사이트를 미리 감염시키는 공격은 Watering Hole로 식별·대응한다",
                    "best_for": "공격 벡터별 정확한 위협 분류와 맞춤형 기술 통제(DMARC/DKIM, 대역외 송금 확인, 웹 격리) 적용",
                    "constraint": "Whaling(경영진 표적)과 BEC(이메일 사칭 금융 사기), Vishing(음성)/Smishing(문자)의 명확한 구분",
                    "limit": "단순 스팸 필터링만으로는 실제 침해된 거래처 계정에서 발송되는 BEC 송금 사기를 차단하기 어려워 대역외(Out-of-Band) 전화 확인 절차가 필수임",
                    "diff": "피싱 유형별 공격 메커니즘을 정확히 구분해 효과적인 다계층 방어책을 매칭합니다.",
                },
                {
                    "name": "PKI 폐지 검증 (OCSP Stapling vs OCSP vs CRL)",
                    "option": "웹 서버가 CA의 서명된 OCSP 응답을 주기적으로 캐싱해 TLS 핸드셰이크에 직접 첨부하는 OCSP Stapling을 활성화해 지연 시간과 클라이언트 프라이버시 노출을 동시에 해결한다",
                    "best_for": "브라우저가 매 접속마다 CA 서버에 직접 질의하지 않고도 최신 인증서 폐지 상태를 고속·안전하게 검증",
                    "constraint": "CRL의 거대한 파일 크기·갱신 지연과 일반 OCSP의 프라이버시 누출·CA 병목 제거",
                    "limit": "CRL은 갱신 주기 사이 폐지 공백이 크고, 일반 OCSP는 클라이언트가 방문하는 모든 사이트 목록이 CA에 노출됨",
                    "diff": "CRL과 일반 OCSP의 단점을 모두 보완한 현대 TLS 표준 폐지 검증 메커니즘입니다.",
                },
                {
                    "name": "패스워드·데이터 보호 (Salting + Key Stretching vs Tokenization vs Masking)",
                    "option": "비밀번호 저장에는 사용자별 랜덤 Salt와 Argon2/bcrypt(Key Stretching)를 적용하고, 결제 카드번호(PAN)는 볼트 매핑 기반 Tokenization으로 PCI-DSS 범위를 축소한다",
                    "best_for": "레인보우 테이블·GPU 무차별 대입 방어(Salt+Key Stretching) 및 민감 결제정보 비가역 치환(Tokenization)",
                    "constraint": "화면 표시/테스트 환경용 부분 가림(Masking: `****-1234`)과 볼트 기반 Tokenization 구분",
                    "limit": "단순 SHA-256 해시만 쓰면 연산이 너무 빨라 GPU 무차별 대입과 레인보우 테이블에 즉시 뚫림",
                    "diff": "비밀번호 해싱(Salt+Stretching), 규제 범위 축소(Tokenization), UI 가림(Masking)의 용도를 정확히 분리합니다.",
                },
            ]),
        ]),
        ("domain2", "🏗️", "D2: 보안 아키텍처 · 네트워크 · 클라우드", 18, 360, "Domain 3: 보안 아키텍처 (18%)", [
            ("네트워크 보안 장비, 프록시, TLS 1.3 및 백업 전략", [
                {
                    "name": "WAF vs NGFW vs NAC (802.1X) vs CASB vs SASE",
                    "option": "L7 웹 앱 SQLi/XSS 방어는 WAF, L3-L7 심층 패킷·앱 식별은 NGFW, 사내 LAN 접속 전 단말 태세 검증은 NAC(802.1X), SaaS 가시성·DLP는 CASB, 통합 클라우드 엣지는 SASE를 배치한다",
                    "best_for": "공격 계층(단말 접속 / 네트워크 / 웹 앱 / SaaS)에 정확히 일치하는 보안 통제 배치",
                    "constraint": "단일 장비로 모든 계층을 대체하려는 오설계 방지(심층 방어, Defense in Depth)",
                    "limit": "일반 L3/L4 방화벽이나 NGFW만으로는 복잡한 HTTP/JSON API 페이로드 기반 SQLi/XSS(WAF 영역)나 Shadow SaaS 파일 유출(CASB 영역)을 완벽히 막지 못함",
                    "diff": "유사한 약어의 5대 핵심 보안 아키텍처 컴포넌트를 트래픽 위치와 계층 기준으로 명확히 구분합니다.",
                },
                {
                    "name": "Forward Proxy vs Reverse Proxy vs Jump Server (Bastion)",
                    "option": "내부 직원 아웃바운드 웹 필터링은 Forward Proxy, 외부 인바운드 TLS 종료·원본 서버 은닉은 Reverse Proxy, 관리자 격리망 접속 경유는 강화된 Jump Server(Bastion)를 사용한다",
                    "best_for": "트래픽 방향(아웃바운드 vs 인바운드 vs 관리 접속)에 따른 정확한 프록시/중계 아키텍처 설계",
                    "constraint": "내부 서버 IP 직접 노출 차단 및 관리자 세션 중앙 로깅",
                    "limit": "Forward Proxy는 클라이언트 대리용이므로 외부 공격자로부터 백엔드 웹 서버를 보호하는 Reverse Proxy 역할을 대신하지 못함",
                    "diff": "보호 대상이 클라이언트(Forward), 서버(Reverse), 관리자 세션(Jump Server)인지에 따라 정확히 선택합니다.",
                },
                {
                    "name": "TLS 1.3 (1-RTT + Mandatory PFS) vs mTLS",
                    "option": "외부 웹 구간에는 1-RTT 핸드셰이크와 순방향 비밀성(ECDHE)이 강제되는 TLS 1.3을 적용하고, 내부 마이크로서비스 간 양방향 신원 검증에는 mTLS(Mutual TLS)를 구성한다",
                    "best_for": "장기 서버 개인키가 미래에 탈취되어도 과거 캡처 트래픽 복호화를 막는 PFS 보장 및 양방향 서비스 인증",
                    "constraint": "TLS 1.3에서 제거된 취약 암호(RSA 키 교환, CBC, RC4, SHA-1) 원천 배제",
                    "limit": "단방향 TLS는 클라이언트가 서버만 검증하므로 내부 API 호출 클라이언트의 위조를 막으려면 mTLS가 필요함",
                    "diff": "성능·보안이 대폭 향상된 TLS 1.3과 제로 트러스트 양방향 인증(mTLS)의 적용 지점을 정확히 구분합니다.",
                },
                {
                    "name": "백업 전략 (Full vs Differential vs Incremental)",
                    "option": "복구 시간 단축(RTO 최소화)이 최우선이면 Full + Differential(최신 차등 1개만 적용), 야간 백업 창 단축과 스토리지 절감이 최우선이면 Full + Incremental 백업을 선택한다",
                    "best_for": "백업 속도/용량과 장애 복구 속도(RTO) 간 비즈니스 요구에 맞는 백업 아키텍처 최적화",
                    "constraint": "3-2-1 백업 원칙(3개 사본, 2종 매체, 1개 오프사이트/불변 사본) 준수",
                    "limit": "Incremental 백업은 복구 시 Full + 이후 모든 증분 체인이 순서대로 필요해 중간 파일 1개만 손상돼도 복구가 중단됨",
                    "diff": "Differential(마지막 Full 이후 전체 변경분)과 Incremental(직전 백업 이후 변경분)의 복구 체인 차이를 명확히 이해합니다.",
                },
            ]),
        ]),
        ("domain3", "🚨", "D3: 보안 운영 · SIEM/SOAR · XDR", 28, 560, "Domain 4: 보안 운영 (28% — 최다 출제 비중)", [
            ("SOC 탐지·자동화 대응, 취약점 관리 및 침입 차단", [
                {
                    "name": "SIEM vs SOAR vs EDR vs XDR vs MDR",
                    "option": "중앙 로그 상관분석은 SIEM, 반복 사고 대응 플레이북 자동화는 SOAR, 단말 행위 탐지는 EDR, 단말·네트워크·이메일·클라우드 통합 상관 탐지는 XDR, 24/7 외주 관제는 MDR을 선택한다",
                    "best_for": "알람 피로도(Alert Fatigue)를 줄이고 탐지(SIEM/XDR)에서 자동 격리(SOAR)까지 MTTR을 단축",
                    "constraint": "내부 24/7 SOC 인력이 부족한 중견 조직은 MDR로 전문 관제 역량 보완",
                    "limit": "SIEM은 로그 수집·경보 생성에 강점이 있지만 자체적으로 방화벽 차단·계정 잠금 같은 다중 도구 자동화 실행(SOAR 역할)을 대체하지 않음",
                    "diff": "보안 운영 스택 5종(SIEM/SOAR/EDR/XDR/MDR)의 정확한 책임 경계를 구분합니다.",
                },
                {
                    "name": "IDS vs IPS & Signature vs Anomaly 탐지",
                    "option": "대역 외(SPAN/TAP) 수동 감시는 IDS, 인라인 실시간 패킷 차단은 IPS를 배치하며, 알려진 공격은 Signature(저오탐), 제로데이 이상 행위는 Anomaly/Heuristic 기반으로 보완한다",
                    "best_for": "프로덕션 가용성 영향 없는 모니터링(IDS) vs 즉각적 공격 차단(IPS) 선택 및 제로데이 탐지력 확보",
                    "constraint": "인라인 IPS 장애 시 Fail-Open(가용성 우선) vs Fail-Close(보안 우선) 정책 사전 결정",
                    "limit": "Signature 기반 탐지만으로는 시그니처가 없는 제로데이 공격을 탐지하지 못하며, IDS는 수동 방식이라 악성 패킷을 직접 드롭할 수 없음",
                    "diff": "배치 위치(수동 vs 인라인)와 탐지 방식(시그니처 vs 이상행위)의 트레이드오프를 정확히 설계합니다.",
                },
                {
                    "name": "Credentialed vs Non-Credentialed 취약점 스캔 vs Pen Test",
                    "option": "정기 패치 누락·내부 설정 결함을 낮은 오탐으로 깊이 점검할 때는 Credentialed Vulnerability Scan을, 외부 공격자 관점 노출 점검은 Non-Credentialed Scan을, 실제 침투 가능성 증명은 Pen Test를 수행한다",
                    "best_for": "운영 중단 없는 지속적 취약점 가시성 확보(Credentialed Scan)와 실제 익스플로잇 영향 입증(Pen Test) 구분",
                    "constraint": "스캔용 계정은 최소 읽기 권한으로 제한하고 CVE/CVSS 점수와 실제 자산 중요도(Exploitability)를 결합해 패치 우선순위화",
                    "limit": "Non-Credentialed 스캔은 외부 포트·배너만 보므로 OS 내부 미패치 패키지나 레지스트리 설정 취약점을 놓침",
                    "diff": "단순 취약점 목록화(Scan)와 실제 악용 검증(Pen Test), 인증/비인증 스캔의 차이를 정확히 활용합니다.",
                },
                {
                    "name": "DLP (유출 방지) vs FIM (파일 무결성 모니터링)",
                    "option": "이메일·USB·웹을 통한 주민번호·소스코드 무단 반출 차단에는 DLP를, 중요 시스템 설정 파일(`/etc/passwd`, 웹루트)의 무단 변조 탐지에는 해시 기반 FIM을 적용한다",
                    "best_for": "기밀 데이터 외부 유출 차단(DLP)과 침해 후 시스템 파일 변조 조기 탐지(FIM)의 역할 분리",
                    "constraint": "FIM 기준선(Baseline) 해시는 패치·변경 관리 승인 시 정상 갱신해 오탐 억제",
                    "limit": "FIM은 파일 내용 변경 여부만 해시로 감지할 뿐 직원이 합법적으로 접근한 고객 CSV를 외부 메일로 첨부 전송하는 유출(DLP 영역)은 막지 못함",
                    "diff": "데이터 이동 통제(DLP)와 파일 위변조 감시(FIM)의 목적 차이를 명확히 구분합니다.",
                },
            ]),
        ]),
        ("domain4", "📋", "D4: 거버넌스 · 리스크 · 계약·감사", 20, 400, "Domain 5: 보안 프로그램 관리 및 감독 (20%)", [
            ("계약 문서, 리스크 대응 전략 및 신뢰성·거버넌스 지표", [
                {
                    "name": "제3자 계약 문서 구분 (SLA / MSA / SOW / MOU / NDA)",
                    "option": "가용성 수치·위약금은 SLA, 장기 기본 거래 조건은 MSA, 개별 프로젝트 산출물 범위는 SOW, 비구속 협력 의향은 MOU, 기밀 유지 의무는 NDA로 명확히 계약화한다",
                    "best_for": "벤더 온보딩·아웃소싱 시 법적 구속력과 성과 측정 기준의 공백 방지",
                    "constraint": "SLA에 보안 사고 통지 기한(예: 24시간 이내)과 RPO/RTO 위약 조항 명시",
                    "limit": "MOU(양해각서)는 일반적으로 법적 구속력이 없는 의향 표명이므로 가용성 보장이나 손해배상 근거(SLA/MSA)로 사용할 수 없음",
                    "diff": "유사한 영문 약어 계약서 5종의 법적 성격과 적용 시점을 정확히 구분합니다.",
                },
                {
                    "name": "Due Diligence (실사·조사) vs Due Care (선관주의·실행)",
                    "option": "위험 평가·벤더 보안 감사·법규 조사를 수행하는 것은 Due Diligence(알기), 그 결과에 따라 MFA·패치·암호화를 실제 구현·유지하는 것은 Due Care(행하기)로 구분한다",
                    "best_for": "보안 사고 발생 시 경영진이 합리적 주의 의무를 다했음을 법적·규제 감사에서 입증",
                    "constraint": "조사(Due Diligence)만 하고 실제 통제(Due Care)를 방치하면 중과실 책임 발생",
                    "limit": "Due Diligence와 Due Care를 혼동하면 감사 지적 사항(조사 미비 vs 통제 이행 미비)에 잘못된 증적을 제출하게 됨",
                    "diff": "Due Diligence = Research/Verify(알기), Due Care = Act/Protect(실행하기)로 명확히 구분합니다.",
                },
                {
                    "name": "신뢰성 지표 (MTTR vs MTBF) 및 리스크 4대 대응 전략",
                    "option": "장애 복구 효율은 MTTR(낮을수록 우수), 장비 신뢰성은 MTBF(높을수록 우수)로 측정하며, 리스크는 회피(Avoid)·전가(Transfer: 보험/외주)·완화(Mitigate)·수용(Accept) 중 선택한다",
                    "best_for": "보안 운영 성과 KPI 정립 및 잔여 리스크(Residual Risk)에 대한 경영진 공식 승인 관리",
                    "constraint": "사이버 보험(Transfer) 가입 시에도 법적 책임(Accountability)과 평판 피해까지 완전 전가되지 않음을 인지",
                    "limit": "MTBF는 평균 무고장 시간(높을수록 좋음)이고 MTTR은 평균 복구 시간(낮을수록 좋음)이므로 최적화 방향이 정반대임",
                    "diff": "운영 KPI의 방향성과 리스크 처리 전략 4종의 한계를 정확히 구분합니다.",
                },
                {
                    "name": "문서 계층 (Policy vs Standard vs Procedure vs Guideline)",
                    "option": "경영진의 상위 방향성은 Policy(강제), 구체적 기술 수치(AES-256·14자 암호)는 Standard(강제), 단계별 작업 지침은 Procedure(강제), 권고 모범사례는 Guideline(선택)으로 체계화한다",
                    "best_for": "감사 기준을 충족하면서도 운영 현장이 따를 수 있는 명확한 보안 거버넌스 문서 체계 구축",
                    "constraint": "강제성(Mandatory: Policy/Standard/Procedure)과 권고성(Advisory: Guideline)의 명확한 분리",
                    "limit": "Policy 문서에 특정 방화벽 모델의 CLI 명령어(Procedure 영역)를 넣으면 장비 교체 때마다 이사회 정책 승인을 다시 받아야 하는 비효율이 발생함",
                    "diff": "보안 거버넌스 4계층 문서의 강제성 여부와 추상화 수준을 정확히 설계합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# CompTIA Security+ (SY0-701 / SY0-801) 종합 학습 가이드

> 전 세계에서 가장 대중적인 실무 보안 표준 자격증 **CompTIA Security+ (`SY0-701` · 2026년 11월 신버전 `SY0-801` 연계)** 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![Security+ Zero Trust & PKI](images/01_secplus_zerotrust_pki.svg)

## 1. 시험 개요 (`SY0-701` & `SY0-801`)

| 항목 | 세부 내용 |
| :--- | :--- |
| **시험 코드** | **`SY0-701`** (2027년 6월 11일까지 응시 가능) · 신버전 **`SY0-801`** (2026년 11월 출시, AI/LLM 보안 추가) |
| **문항 / 시간 / 합격** | 최대 90문항 (객관식 + PBQ 실기형) · 90분 · **750 / 900점** |
| **최다 비중 영역** | **Domain 4: Security Operations (28%)** — SIEM, SOAR, EDR/XDR, 취약점 관리, 사고 대응 |

## 2. 4대 통합 학습 로드맵

1. **D1: 보안 기초 · Zero Trust · 위협/취약점 (34%)** — PE/PA/PEP, 사회공학(BEC/Watering Hole), OCSP Stapling, Salting/Tokenization
2. **D2: 보안 아키텍처 · 네트워크 · 클라우드 (18%)** — WAF/NGFW/NAC/CASB/SASE, Forward/Reverse Proxy, TLS 1.3/mTLS, 백업 전략
3. **D3: 보안 운영 · SIEM/SOAR · XDR (28%)** — SIEM/SOAR/EDR/XDR/MDR, IDS/IPS, Credentialed Scan vs Pen Test, DLP vs FIM
4. **D4: 보안 프로그램 관리 · GRC · 계약 (20%)** — SLA/MSA/SOW/MOU/NDA, Due Diligence vs Care, MTTR/MTBF, Policy/Standard/Procedure
""",
    "domain_mds": {
        "domain1": """# Domain 1 & 2: 보안 기초, Zero Trust 및 위협·취약점 (34%)

- **Zero Trust 2대 플레인**: Control Plane(**Policy Engine** 결정 + **Policy Administrator** 세션 제어) vs Data Plane(**Policy Enforcement Point** 실제 강제).
- **PKI 폐지 검증**: **CRL**(주기 다운로드, 지연) vs **OCSP**(실시간 CA 조회, 프라이버시 노출) vs **OCSP Stapling**(웹 서버가 CA 서명 응답을 TLS 핸드셰이크에 첨부 — 최선).
- **비밀번호 & 결제정보**: 비밀번호는 **Salt + Key Stretching(Argon2/bcrypt)**, 카드번호(PAN)는 볼트 기반 **Tokenization**, 화면 표시 가림은 **Masking**.
""",
        "domain2": """# Domain 3: 보안 아키텍처 (18%)

- **WAF**(L7 HTTP/S SQLi·XSS) vs **NGFW**(L3-L7 DPI/IPS) vs **NAC**(802.1X 단말 접속 전 태세 검사) vs **CASB**(SaaS 가시성·DLP) vs **SASE**(클라우드 SD-WAN + ZTNA/SSE).
- **백업 비교**: **Differential**(마지막 Full 이후 누적 → 복구 빠름: Full + 최신 Diff 1개) vs **Incremental**(직전 백업 이후 → 백업 빠름, 복구 시 전체 체인 필요).
""",
        "domain3": """# Domain 4: 보안 운영 (28% — 최다 비중)

![Security+ SOC & GRC](images/02_secplus_soc_grc.svg)

- **SIEM**(로그 중앙 수집·상관분석) + **SOAR**(플레이북 자동 대응) + **EDR**(단말) / **XDR**(단말+네트워크+이메일+클라우드 통합) / **MDR**(24/7 외주 관제).
- **IDS**(대역 외 수동 탐지) vs **IPS**(인라인 능동 차단) | **DLP**(데이터 반출 차단) vs **FIM**(핵심 파일 해시 변조 감시).
""",
        "domain4": """# Domain 5: 보안 프로그램 관리 및 감독 (20%)

- **계약서 5종**: **SLA**(가용성 수치·위약금) / **MSA**(장기 기본계약) / **SOW**(프로젝트 범위·산출물) / **MOU**(비구속 협력 의향) / **NDA**(기밀 유지).
- **Due Diligence vs Due Care**: **Due Diligence** = 위험 조사·검증(알기), **Due Care** = 보호 통제 실행(행하기).
- **문서 강제성**: **Policy · Standard · Procedure** = 강제(Mandatory) / **Guideline** = 권고(Advisory).
""",
    },
    "glossary_md": """# 📖 CompTIA Security+ (SY0-701) 대백과 용어사전

### Zero Trust (PE / PA / PEP)
Control Plane의 Policy Engine(PE)·Policy Administrator(PA)가 접근을 결정·세션 관리하고, Data Plane의 Policy Enforcement Point(PEP)가 트래픽을 강제하는 아키텍처입니다.

### OCSP Stapling
웹 서버가 CA로부터 서명된 인증서 상태 응답을 주기적으로 받아 캐싱한 뒤 TLS 핸드셰이크 시 클라이언트에 직접 전달해 속도와 프라이버시를 모두 확보하는 방식입니다.

### SIEM vs SOAR vs XDR
SIEM은 로그 수집·상관분석, SOAR는 대응 플레이북 자동화, XDR은 단말·네트워크·클라우드·이메일 텔레메트리를 통합 분석하는 플랫폼입니다.

### Tokenization vs Masking
Tokenization은 원본 민감 데이터를 볼트에 보관하고 무의미한 토큰으로 치환해 규제 범위를 축소하며, Masking은 화면/테스트용으로 일부 문자(`****-1234`)만 가립니다.

### Due Diligence vs Due Care
Due Diligence는 리스크 사전 조사 및 검증(알기), Due Care는 합리적 보안 통제의 실제 구현 및 유지(행하기)를 뜻합니다.
""",
}

# ==============================================================================
# 3. AWS Certified Security - Specialty (SCS-C03)
# ==============================================================================
AWS_SEC_CFG = {
    "slug": "aws-security",
    "prefix": "SCS",
    "title": "AWS Certified Security – Specialty (SCS-C03)",
    "short_title": "AWS Security Specialty",
    "subtitle": "IAM 정책평가·SCP/RCP · KMS/CloudHSM/S3 Object Lock · GuardDuty/Security Hub/Detective · Network Firewall/VPC Lattice 심층 교재 & 2,000문항 CBT",
    "badge_text": "AWS SPECIALTY · SCS-C03",
    "accent": "#be123c",
    "accent_dark": "#9f1239",
    "accent_light": "#fff1f2",
    "grad_end": "#4c0519",
    "passing_pct": 75,
    "passing_label": "750/1000점 (75%) 합격",
    "official_count": 65,
    "official_min": 170,
    "glossary_placeholder": "키워드 검색 (예: RCP, SCP, GuardDuty, Detective, Macie, KMS Grants, CloudHSM, Object Lock, VPC Lattice, Confused Deputy)...",
    "seed": 20261223,
    "svgs": [
        (
            "01_aws_sec_iam_gov.svg",
            "AWS SCS-C03 IAM Policy Evaluation & Org Guardrails (SCP + RCP)",
            "Explicit Deny → SCP → RCP(신규) → Resource Policy → Permission Boundary → Identity Policy",
            [
                ("1. Org Guardrails", "DOMAIN 4 & 6 (34%)", [
                    ("SCP (Principal 경계)", "멤버 계정 IAM 주체의 최대 권한 제한"),
                    ("RCP (Resource 경계)", "외부/익명 주체 포함 S3·KMS·STS 리소스 통제"),
                    ("Permission Boundary", "위임된 IAM 생성 시 권한 상승 차단"),
                    ("Confused Deputy 방어", "aws:SourceArn · sts:ExternalId 필수"),
                ]),
                ("2. Detection & IR", "DOMAIN 1 & 2 (30%)", [
                    ("GuardDuty (위협 탐지)", "CloudTrail·VPC Flow·DNS·EKS ML 탐지"),
                    ("Security Hub (CSPM)", "ASFF 통합·CIS/FSBP 컴플라이언스"),
                    ("Detective (원인 그래프)", "GuardDuty 경보의 인터랙티브 RCA 분석"),
                    ("Inspector / Macie", "EC2·ECR·Lambda CVE / S3 PII 탐지"),
                ]),
                ("3. Data & KMS", "DOMAIN 5 (18%)", [
                    ("KMS Key Policy + Grants", "Key Policy 필수 위임 · 서비스 임시 Grants"),
                    ("S3 Bucket Keys", "SSE-KMS API 호출·비용·쓰로틀링 대폭 절감"),
                    ("S3 Object Lock (WORM)", "Compliance 모드(루트도 삭제 불가)"),
                    ("Secrets Manager vs SSM", "자동 로테이션(RDS) vs 무료/저비용 파라미터"),
                ]),
            ],
        ),
        (
            "02_aws_sec_network.svg",
            "AWS SCS-C03 Infrastructure & Perimeter Defense Architecture",
            "Shield Advanced · WAF · AWS Network Firewall · VPC Lattice · Endpoint Policy",
            [
                ("Edge & L7 Defense", "NORTH-SOUTH", [
                    ("Shield Standard / Adv", "L3/L4 무료 DDoS vs 24/7 SRT·비용 보호"),
                    ("AWS WAF + Firewall Mgr", "CloudFront·ALB L7 규칙 전 계정 일괄 배포"),
                    ("ACM vs ACM Private CA", "무료 퍼블릭(키 추출불가) vs 사설 PKI(추출가능)"),
                ]),
                ("VPC & Inspection", "EAST-WEST", [
                    ("AWS Network Firewall", "Suricata IPS·아웃바운드 FQDN 도메인 필터"),
                    ("SG vs NACL", "Stateful(Allow만) vs Stateless(특정 IP Deny)"),
                    ("VPC Endpoint Policy", "PrincipalOrgID·ResourceOrgID로 유출 차단"),
                ]),
                ("Zero-Trust Service", "APP LAYER", [
                    ("VPC Lattice", "L7 서비스 간 IAM Auth Policy·피어링 불필요"),
                    ("PrivateLink (Interface)", "ENI 기반 단방향 사설 서비스 접근"),
                    ("CloudTrail Lake", "불변 SQL 감사 레이크(최대 10년 보존)"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🔍", "D1: 탐지 · 사고대응 · 포렌식", 30, 600, "Domain 1 & 2: 위협 탐지 및 자동화 사고 대응 (30%)", [
            ("보안 탐지 서비스 5종 및 자동화 사고 대응(IR)", [
                {
                    "name": "GuardDuty vs Security Hub vs Detective vs Inspector vs Macie",
                    "option": "실시간 위협 탐지는 GuardDuty, 전 계정 ASFF 통합·CSPM은 Security Hub, 경보 근본원인 그래프 추적은 Detective, EC2/ECR/Lambda CVE 스캔은 Inspector, S3 PII 탐지는 Macie를 역할 분리한다",
                    "best_for": "5대 AWS 보안 탐지·평가 서비스의 중복 없는 엔터프라이즈 SOC 파이프라인 구성",
                    "constraint": "각 서비스의 입력 데이터 소스와 출력 용도를 정확히 매칭",
                    "limit": "Inspector는 취약점(CVE) 스캐너이므로 실시간 침해 위협 탐지(GuardDuty)나 S3 개인정보 분류(Macie)를 대체할 수 없음",
                    "diff": "SCS-C03 최빈출 5대 보안 서비스의 경계를 정확히 구분해 최적의 탐지 스택을 설계합니다.",
                },
                {
                    "name": "CloudTrail vs CloudTrail Lake vs AWS Config",
                    "option": "API 호출자 감사 이력의 장기 불변 저장 및 S3+Athena 없는 즉시 SQL 질의에는 CloudTrail Lake(최대 10년)를, 리소스 설정 스냅샷·관계·규정 준수 추적에는 AWS Config를 사용한다",
                    "best_for": "관리 오버헤드 없이 멀티 계정 API 감사 로그를 SQL로 즉시 조사(CloudTrail Lake)하고 설정 드리프트를 추적(Config)",
                    "constraint": "CloudTrail Management/Data/Insights 이벤트 유형의 정확한 선택",
                    "limit": "AWS Config는 리소스 설정 상태 변화만 기록할 뿐 누가 특정 S3 GetObject나 IAM API를 호출했는지(CloudTrail 영역)는 추적하지 못함",
                    "diff": "API 행위 감사(CloudTrail Lake)와 리소스 구성 상태 감사(AWS Config)를 명확히 분리합니다.",
                },
                {
                    "name": "EventBridge + Lambda/SSM 자동 격리 및 EC2 포렌식",
                    "option": "GuardDuty 침해 경보를 EventBridge로 라우팅해 침해 EC2를 빈 격리 보안그룹으로 교체하고, 종료 방지 활성화·EBS 스냅샷 및 메모리 덤프 후 격리 포렌식 계정으로 분석한다",
                    "best_for": "침해 인스턴스의 추가 유출(C2 통신)을 초 단위로 차단하면서도 휘발성 메모리·디스크 증거를 온전히 보존",
                    "constraint": "Auto Scaling Group에서 침해 인스턴스를 `DetachInstances`로 분리해 ASG가 증거를 자동 종료하지 않게 보호",
                    "limit": "침해 EC2를 즉시 Terminate하거나 Stop하면 RAM 메모리 증거가 소실되며, ASG에서 분리하지 않으면 헬스체크 실패로 자동 삭제됨",
                    "diff": "단순 인스턴스 종료 대비 증거 보전과 신속 격리를 동시에 달성하는 AWS 공식 IR 플레이북입니다.",
                },
                {
                    "name": "Security Hub Custom Actions vs CloudWatch Metric Filters",
                    "option": "보안 분석가가 Security Hub 콘솔에서 검토 후 수동 버튼으로 격리 워크플로우를 실행하려면 Custom Action → EventBridge를, 로그 텍스트 패턴 임계치 알람은 CloudWatch Metric Filter를 쓴다",
                    "best_for": "오탐 가능성이 있는 고위험 격리 조치에 인간 승인(HITL Custom Action)을 결합한 안전한 사고 대응",
                    "constraint": "완전 자동화(EventBridge 규칙 직접 트리거)와 분석가 승인형(Custom Action)의 적재적소 구분",
                    "limit": "CloudWatch Metric Filter는 로그 기반 임계치 카운트 경보에 적합하며 Security Hub Finding 단위 분석가 수동 트리거 UI를 제공하지 않음",
                    "diff": "자동 대응과 인적 검토 기반 대응 메커니즘을 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "🪪", "D2: IAM · SCP/RCP · 거버넌스", 34, 680, "Domain 4 & 6: IAM 정책 평가, SCP/RCP 및 보안 거버넌스 (34% — 최다 비중)", [
            ("IAM 정책 평가, RCP(신규), Permission Boundary 및 Confused Deputy", [
                {
                    "name": "RCP (Resource Control Policy) vs SCP vs Permission Boundary",
                    "option": "멤버 계정 IAM 주체의 최대 권한은 SCP, 외부·익명 주체까지 포함해 조직 내 S3·KMS·STS 리소스 접근 경계를 강제할 때는 RCP(Resource Control Policy), 위임 IAM 생성 상한은 Permission Boundary를 적용한다",
                    "best_for": "SCS-C03 신규 핵심: 조직 외부의 침해된 계정이나 익명 요청이 잘못 설정된 S3/KMS 리소스에 접근하는 경로를 조직 차원에서 원천 차단(RCP)",
                    "constraint": "SCP는 외부 계정 주체에 적용되지 않지만 RCP는 리소스 측에서 `aws:PrincipalOrgID` 조건으로 외부 접근을 일괄 차단",
                    "limit": "SCP만으로는 멤버 계정 관리자가 S3 버킷 정책에 `Principal: \"*\"`를 잘못 넣었을 때 외부 계정이 데이터를 읽는 사고를 막지 못함(RCP가 해결)",
                    "diff": "주체 측 가드레일(SCP)과 리소스 측 가드레일(RCP), 단일 IAM 상한(Permission Boundary)을 완벽히 구분합니다.",
                },
                {
                    "name": "IAM 정책 평가 논리 (Same-Account vs Cross-Account)",
                    "option": "동일 계정 내에서는 Identity Policy 또는 Resource Policy 중 하나만 Allow해도 허용되지만, 크로스 계정 접근은 호출자 Identity Policy와 대상 Resource Policy **양쪽 모두** 명시적 Allow가 필요하다",
                    "best_for": "크로스 계정 S3/KMS/SQS 접근 거부(AccessDenied) 장애의 근본 원인을 정책 평가 순서에 따라 정확히 진단",
                    "constraint": "Explicit Deny는 모든 Allow(Resource Policy 포함)를 무조건 최우선으로 덮어씀",
                    "limit": "크로스 계정 S3 버킷 정책에만 Allow를 추가하고 호출자 계정의 IAM Role에 `s3:GetObject` Allow를 누락하면 접근이 거부됨",
                    "diff": "동일 계정과 크로스 계정의 교집합/합집합 평가 차이를 정확히 적용합니다.",
                },
                {
                    "name": "Confused Deputy 방어 (`aws:SourceArn` / `sts:ExternalId`)",
                    "option": "AWS 서비스 위임 리소스/신뢰 정책에는 `aws:SourceArn`과 `aws:SourceAccount` 조건을, 제3자 SaaS 벤더 크로스 계정 Role 신뢰 정책에는 벤더 발급 `sts:ExternalId`를 필수 명시한다",
                    "best_for": "악의적 제3자가 AWS 서비스나 멀티테넌트 SaaS 벤더를 대리인(Confused Deputy)으로 악용해 내 계정 리소스에 무단 접근하는 사고 차단",
                    "constraint": "`aws:SourceArn`을 특정 버킷/트레일 ARN으로 좁혀 동일 계정 내 타 리소스 악용까지 방지",
                    "limit": "신뢰 정책에 벤더 AWS 계정 ID만 넣고 `sts:ExternalId`를 누락하면, 해당 벤더의 다른 고객이 내 Role ARN을 추측해 내 계정에 접근할 수 있음",
                    "diff": "AWS 서비스 대상(`SourceArn`/`SourceAccount`)과 3rd-party SaaS 대상(`ExternalId`) 방어 키를 정확히 매칭합니다.",
                },
                {
                    "name": "IAM Identity Center vs Amazon Cognito (User Pool vs Identity Pool)",
                    "option": "사내 임직원의 멀티 계정 SSO는 IAM Identity Center, 외부 고객 앱의 회원가입·JWT 인증은 Cognito User Pools, 인증 고객에게 임시 AWS 자격증명(STS) 발급은 Cognito Identity Pools를 쓴다",
                    "best_for": "임직원(Workforce) 인증과 외부 고객(CIAM) 인증·AWS 리소스 직접 접근 인가의 명확한 아키텍처 분리",
                    "constraint": "모바일 앱에 장기 IAM Access Key를 하드코딩하지 않고 Cognito Identity Pool + STS 단기 토큰 활용",
                    "limit": "Cognito User Pools는 인증(OIDC/JWT)만 수행하며, S3·DynamoDB 직접 호출용 임시 AWS 자격증명 교환은 Identity Pools가 담당함",
                    "diff": "Workforce SSO(Identity Center)와 고객 인증(User Pools)·AWS 임시 인가(Identity Pools)의 역할을 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "🛡️", "D3: 인프라 · 네트워크 · 엣지 보안", 18, 360, "Domain 3: 인프라 보안 (18%)", [
            ("VPC 네트워크 방화벽, VPC Lattice, Endpoint Policy 및 엣지 방어", [
                {
                    "name": "AWS Network Firewall vs AWS WAF vs Shield Advanced",
                    "option": "VPC 아웃바운드 FQDN 도메인 필터링·Suricata IPS는 AWS Network Firewall, CloudFront/ALB L7 웹 공격(SQLi/봇)은 AWS WAF, 24/7 SRT 대응·DDoS 비용 보호는 Shield Advanced를 조합한다",
                    "best_for": "인바운드 L3/L4 DDoS(Shield) → L7 웹 앱(WAF) → VPC 내부·아웃바운드 패킷/도메인 검사(Network Firewall) 다계층 방어",
                    "constraint": "AWS Firewall Manager로 Organizations 전 계정에 WAF·Network Firewall·Shield 정책을 중앙 강제",
                    "limit": "AWS WAF는 인바운드 HTTP/S 웹 트래픽 전용이므로 EC2에서 외부 악성 도메인으로 나가는 아웃바운드 트래픽 차단(Network Firewall/DNS Firewall 영역)에 쓸 수 없음",
                    "diff": "트래픽 방향(인바운드 vs 아웃바운드)과 프로토콜 계층(L3/4 vs L7)에 따라 정확히 배치합니다.",
                },
                {
                    "name": "VPC Endpoint Policy (`aws:PrincipalOrgID` & `aws:ResourceOrgID`)",
                    "option": "S3 Gateway/Interface VPC 엔드포인트 정책에 `aws:ResourceOrgID`를 제한해 프라이빗 서브넷의 침해된 EC2가 공격자의 외부 AWS 계정 S3 버킷으로 데이터를 반출하는 경로를 차단한다",
                    "best_for": "인터넷 게이트웨이 없는 폐쇄망 VPC에서 AWS 백본을 악용한 S3 데이터 유출(Exfiltration) 원천 봉쇄",
                    "constraint": "`aws:PrincipalOrgID`와 `aws:ResourceOrgID`를 함께 적용해 우리 조직 주체가 우리 조직 버킷에만 접근하도록 강제",
                    "limit": "기본 S3 VPC 엔드포인트 정책(`Allow *`)은 전 세계 모든 AWS 계정의 S3 버킷 접근을 허용하므로 공격자 버킷으로의 `aws s3 cp` 반출을 막지 못함",
                    "diff": "네트워크 단절만으로 안심하는 허점을 VPC Endpoint Policy의 조직 ID 조건으로 완벽히 메웁니다.",
                },
                {
                    "name": "VPC Lattice vs AWS PrivateLink vs Gateway Endpoint",
                    "option": "멀티 계정·VPC 간 L7 서비스 디스커버리·IAM Auth Policy 기반 제로 트러스트 통신은 VPC Lattice, L4 사설 서비스 노출은 PrivateLink, S3/DynamoDB 무료 사설 라우팅은 Gateway Endpoint를 쓴다",
                    "best_for": "CIDR이 중첩된 수십 개 VPC·EKS·Lambda 간 복잡한 피어링·TGW 라우팅 없이 L7 IAM 인증 기반 통신 구현",
                    "constraint": "S3/DynamoDB 전용 트래픽은 시간·GB 과금이 있는 Interface Endpoint보다 무료 Gateway Endpoint 우선 고려(온프레미스 경유 시 제외)",
                    "limit": "Gateway Endpoint는 온프레미스(DX/VPN)에서 직접 라우팅할 수 없으므로 하이브리드 접근에는 Interface Endpoint(PrivateLink)가 필요함",
                    "diff": "L7 애플리케이션 메시(VPC Lattice), L4 사설 ENI(PrivateLink), 무료 S3/DDB 라우팅(Gateway)을 정확히 구분합니다.",
                },
                {
                    "name": "Security Group vs Network ACL (특정 공격자 IP 즉시 차단)",
                    "option": "인스턴스/ENI 단위 기본 최소 권한은 Stateful Security Group으로 관리하고, 특정 악성 공격자 IP 대역을 서브넷 진입 단계에서 명시적으로 차단(Explicit Deny)할 때는 Stateless NACL을 사용한다",
                    "best_for": "Allow 규칙만 지원하는 Security Group의 한계를 보완해 특정 악성 IP를 서브넷 경계에서 즉시 차단",
                    "constraint": "NACL은 Stateless이므로 아웃바운드/인바운드 임시 응답 포트(`1024–65535`) 허용 규칙을 반드시 유지",
                    "limit": "Security Group은 Explicit Deny 규칙을 지원하지 않으며, NACL 규칙 번호를 기존 Allow보다 큰 번호로 넣으면 먼저 매칭된 Allow 때문에 차단이 무력화됨",
                    "diff": "Stateful Allow-only(SG)와 Stateless 번호순 Allow/Deny(NACL)의 평가 메커니즘을 정확히 활용합니다.",
                },
            ]),
        ]),
        ("domain4", "🔑", "D4: 데이터 보호 · KMS · 시크릿 · PKI", 18, 360, "Domain 5: 데이터 보호 (18%)", [
            ("KMS 정책/Grants, CloudHSM, S3 암호화/WORM 및 시크릿 관리", [
                {
                    "name": "KMS Key Policy vs IAM Policy vs KMS Grants vs CloudHSM",
                    "option": "모든 CMK는 Key Policy에 계정 루트 위임이 있어야 IAM 정책이 효력을 가지며, 서비스 임시 위임은 KMS Grants, 단일 테넌트 FIPS 140-3 Level 3 직접 키 통제 요건은 CloudHSM을 선택한다",
                    "best_for": "IAM AdministratorAccess 권한이 있는데도 KMS 복호화가 AccessDenied되는 원인 해결 및 금융·국방 전용 HSM 규제 충족",
                    "constraint": "CloudHSM은 AWS도 고객 키에 접근 불가하므로 고객이 직접 HSM 백업·고가용성 클러스터를 관리해야 함",
                    "limit": "KMS CMK의 Key Policy에서 `arn:aws:iam::ACCOUNT:root` 위임 문장을 삭제하면 어떤 IAM 정책으로도 키를 사용할 수 없는 Key Lockout 상태가 됨",
                    "diff": "KMS Key Policy 필수 위임 원칙, Grants 동적 위임, CloudHSM 단일 테넌트 경계를 명확히 구분합니다.",
                },
                {
                    "name": "S3 Encryption (SSE-S3 vs SSE-KMS + Bucket Keys vs DSSE-KMS) & Object Lock",
                    "option": "KMS 감사 추적과 API 비용 99% 절감을 동시에 얻으려면 SSE-KMS + S3 Bucket Keys를, 루트 계정조차 보존 기간 내 삭제 불가한 규제 WORM 저장에는 S3 Object Lock Compliance 모드를 쓴다",
                    "best_for": "초당 수만 건 S3 요청 환경에서 KMS 쓰로틀링·요금 폭탄을 막으면서 엄격한 금융/법정 불변 보존(WORM) 충족",
                    "constraint": "Object Lock Governance 모드는 특별 IAM 권한(`s3:BypassGovernanceRetention`)으로 우회 가능하나 Compliance 모드는 절대 불가",
                    "limit": "S3 Bucket Keys 없이 대규모 S3 워크로드에 SSE-KMS를 켜면 객체마다 KMS API를 호출해 쓰로틀링과 막대한 KMS 요금이 발생함",
                    "diff": "SSE-KMS 비용 최적화(Bucket Keys)와 WORM 2가지 모드(Governance vs Compliance)의 법적 효력 차이를 정확히 적용합니다.",
                },
                {
                    "name": "AWS Secrets Manager vs SSM Parameter Store (`SecureString`)",
                    "option": "RDS·Redshift·DocumentDB 비밀번호의 Lambda 기반 무중단 자동 로테이션과 크로스 리전 복제가 필요하면 Secrets Manager를, 저비용·무료 계층형 암호화 설정 저장에는 SSM Parameter Store를 선택한다",
                    "best_for": "DB 자격증명 주기적 자동 교체 규제(PCI-DSS 등) 충족 vs 수천 개 앱 설정의 비용 효율적 관리",
                    "constraint": "SSM Parameter Store Standard 티어는 무료(4KB)이나 자동 로테이션 기능이 내장되어 있지 않음",
                    "limit": "SSM Parameter Store에 DB 비밀번호를 두고 자동 교체를 구현하려면 별도 EventBridge+Lambda 로테이션 로직을 직접 개발·유지해야 함",
                    "diff": "자동 로테이션 내장 여부와 비용 구조에 따라 Secrets Manager와 Parameter Store를 정확히 선택합니다.",
                },
                {
                    "name": "AWS ACM (Public) vs ACM Private CA",
                    "option": "ALB·CloudFront·API Gateway용 퍼블릭 TLS 인증서는 무료 자동 갱신되는 ACM을, EC2 내부 Nginx·온프레미스·IoT 기기처럼 개인키 내보내기(Export)가 필요한 사설 PKI는 ACM Private CA를 쓴다",
                    "best_for": "퍼블릭 엣지 인증서 관리 오버헤드 제로화(ACM) 및 사내 사설 인증서 체계 통합 발급(Private CA)",
                    "constraint": "단기 인증서(7일 이하) 대량 발급 시 ACM Private CA Short-lived 모드로 비용 대폭 절감",
                    "limit": "ACM Public 인증서는 개인키를 내보낼 수 없으므로 EC2 인스턴스 내부 웹서버에 직접 설치해 사용할 수 없음",
                    "diff": "개인키 추출 가능 여부와 통합 AWS 서비스 지원 범위를 기준으로 ACM과 Private CA를 구분합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# AWS Certified Security – Specialty (`SCS-C03`) 종합 학습 가이드

> **2025년 12월 2일 정식 개편된 최신 `SCS-C03`** (IAM 20% 최다 비중, **신규 Domain 6 & RCP 추가**) 공식 출제 기준을 완벽 반영한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![AWS SCS-C03 IAM & Org Guardrails](images/01_aws_sec_iam_gov.svg)

## 1. 시험 개요 및 `SCS-C02` → `SCS-C03` 핵심 변화

| 항목 | 세부 내용 |
| :--- | :--- |
| **현행 시험 코드** | **`SCS-C03`** (2025.12.02 출시 · 구 `SCS-C02` 은퇴) |
| **문항 / 시간 / 합격** | 65문항 · 170분 · **750 / 1,000점 (75%)** |
| **SCS-C03 핵심 신설** | **IAM 20% 1위 격상**, **사고 대응(IR) 독립 도메인화(14%)**, **Domain 6(거버넌스 14%) 신설 — Resource Control Policies(RCPs)**, AI Opt-Out 정책 |

## 2. 4대 통합 학습 로드맵

1. **D1: 위협 탐지 & 자동화 사고 대응 (30%)** — GuardDuty·Security Hub·Detective·Inspector·Macie, CloudTrail Lake, EventBridge+EC2 포렌식
2. **D2: IAM 정책 평가 · SCP/RCP · 거버넌스 (34%)** — **RCP vs SCP vs Permission Boundary**, Cross-Account 평가, Confused Deputy, Cognito
3. **D3: 인프라 · 네트워크 · 엣지 보안 (18%)** — Network Firewall·WAF·Shield Advanced, VPC Endpoint Policy, VPC Lattice vs PrivateLink, SG vs NACL
4. **D4: 데이터 보호 · KMS · 시크릿 · PKI (18%)** — KMS Key Policy/Grants/CloudHSM, S3 Bucket Keys/Object Lock, Secrets Manager vs SSM, ACM
""",
    "domain_mds": {
        "domain1": """# Domain 1 & 2: 위협 탐지 및 자동화 사고 대응 (30%)

| AWS 서비스 | 핵심 역할 | 주요 입력 / 대상 |
| :--- | :--- | :--- |
| **Amazon GuardDuty** | ML 기반 실시간 **위협 탐지** | CloudTrail, VPC Flow, DNS, S3, EKS, RDS, Lambda |
| **AWS Security Hub** | 중앙 **CSPM 통합** (ASFF · CIS/FSBP) | GuardDuty, Inspector, Macie, Config 경보 집계 |
| **Amazon Detective** | 경보의 **근본 원인(RCA) 그래프 조사** | GuardDuty·Security Hub Finding 시각화 |
| **Amazon Inspector** | 지속적 **취약점(CVE) 스캐닝** | EC2, ECR 컨테이너 이미지, Lambda 함수 |
| **Amazon Macie** | ML 기반 **민감정보(PII) 자동 식별** | Amazon S3 버킷 객체 |
""",
        "domain2": """# Domain 4 & 6: IAM 정책 평가, SCP/RCP 및 거버넌스 (34%)

## `SCS-C03` 필수 구분: SCP vs RCP vs Permission Boundary
- **SCP**: Organizations 멤버 계정의 **IAM 주체(Principal)** 최대 권한 경계. (외부 계정 요청에는 미적용)
- **RCP (Resource Control Policy)**: Organizations 내 **리소스(S3·KMS·STS·SQS·Secrets Manager)** 측 최대 경계 — **외부·익명 주체의 접근까지 `aws:PrincipalOrgID`로 일괄 차단!**
- **Permission Boundary**: 특정 IAM User/Role 1개에 붙이는 최대 권한 상한.
- **Confused Deputy 방어**: AWS 서비스는 `aws:SourceArn`/`aws:SourceAccount`, 제3자 SaaS는 `sts:ExternalId`.
""",
        "domain3": """# Domain 3: 인프라 · 네트워크 · 엣지 보안 (18%)

![AWS SCS-C03 Network Defense](images/02_aws_sec_network.svg)

- **VPC Endpoint Policy 유출 방어**: `aws:PrincipalOrgID` + `aws:ResourceOrgID` 조건으로 프라이빗 서브넷 EC2가 공격자 외부 S3 버킷으로 데이터를 반출하는 경로를 차단합니다.
- **VPC Lattice**(L7 서비스 간 IAM 인증 메시, 피어링 불필요) vs **PrivateLink**(L4 사설 ENI) vs **Gateway Endpoint**(S3/DynamoDB 무료).
""",
        "domain4": """# Domain 5: 데이터 보호 · KMS · 시크릿 · PKI (18%)

- **KMS Key Policy**: 모든 CMK는 Key Policy에서 계정 루트(`:root`)에 위임해야 IAM 정책이 작동합니다.
- **S3 Object Lock (WORM)**: **Governance Mode**(특수 권한으로 우회 가능) vs **Compliance Mode**(보존 기간 내 **루트 계정도 절대 삭제 불가**).
- **Secrets Manager**(RDS 자동 로테이션 내장) vs **SSM Parameter Store**(저비용/무료, 자동 로테이션 미내장).
""",
    },
    "glossary_md": """# 📖 AWS Security Specialty (`SCS-C03`) 대백과 용어사전

### RCP (Resource Control Policy)
AWS Organizations에서 S3·KMS·STS 등 지원 리소스의 최대 허용 권한 경계를 설정하는 정책. SCP와 달리 **조직 외부·익명 주체**의 리소스 접근까지 원천 차단합니다.

### KMS Key Policy & Grants
KMS CMK 접근에는 반드시 Key Policy 허용(또는 루트 위임을 통한 IAM 허용)이 필요하며, KMS Grants는 AWS 서비스 등에 임시·세밀한 키 권한을 동적으로 위임할 때 사용합니다.

### S3 Object Lock (Governance vs Compliance)
WORM 불변 스토리지 기능. Compliance 모드에서는 보존 기간 만료 전까지 AWS 루트 계정을 포함한 누구도 객체를 삭제하거나 기간을 단축할 수 없습니다.

### Confused Deputy (`aws:SourceArn` / `sts:ExternalId`)
권한이 높은 AWS 서비스나 제3자 SaaS가 공격자에 의해 악용되어 내 리소스에 접근하는 취약점. `aws:SourceArn`/`aws:SourceAccount` 및 `sts:ExternalId` 조건으로 방어합니다.

### VPC Lattice
복잡한 VPC 피어링·TGW 라우팅 없이 멀티 계정·VPC 간 L7 서비스 디스커버리와 IAM Auth Policy 기반 제로 트러스트 통신을 제공하는 애플리케이션 네트워킹 서비스입니다.
""",
}


def main():
    build_complete_track(CISSP_CFG)
    build_complete_track(SECPLUS_CFG)
    build_complete_track(AWS_SEC_CFG)


if __name__ == "__main__":
    main()
