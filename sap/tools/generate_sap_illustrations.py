#!/usr/bin/env python3
"""Generate 6 publication-grade bilingual SVG illustrations for /sap (AWS SAP-C03 / SAP-C02)."""
import os
import re
import xml.etree.ElementTree as ET

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")
os.makedirs(OUT_DIR, exist_ok=True)

FONT = "Inter, 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif"

DEFS = f"""
  <defs>
    <linearGradient id="hdrGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#7c2d12"/>
    </linearGradient>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arrowAmber" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#d97706"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>
  <style>
    text {{ font-family: {FONT}; }}
    .title {{ font-size: 20px; font-weight: 800; fill: #ffffff; }}
    .subtitle {{ font-size: 12px; font-weight: 500; fill: #fed7aa; }}
    .badge {{ font-size: 11px; font-weight: 800; fill: #fbbf24; letter-spacing: 0.06em; }}
    .sec-hdr {{ font-size: 12.5px; font-weight: 800; fill: #1e293b; }}
    .foot {{ font-size: 10.5px; fill: #64748b; }}
  </style>
"""

def esc(s):
    return re.sub(r'&(?!amp;|lt;|gt;|quot;|apos;|#)', '&amp;', s)

def wrap_svg(w, h, badge, title, subtitle, body):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{DEFS}
  <rect width="{w}" height="{h}" rx="14" fill="#f8fafc"/>
  <rect width="{w}" height="82" rx="14" fill="url(#hdrGrad)"/>
  <rect y="68" width="{w}" height="14" fill="url(#hdrGrad)"/>
  <text x="28" y="25" class="badge">{esc(badge)}</text>
  <text x="28" y="50" class="title">{esc(title)}</text>
  <text x="28" y="70" class="subtitle">{esc(subtitle)}</text>
{esc(body)}
  <text x="28" y="{h - 14}" class="foot">study.askpapa.net/sap · AWS Solutions Architect – Professional (SAP-C03 / SAP-C02) Reference</text>
</svg>
"""

def svg_01():
    domains = [
        ("D1 · 26%", "조직 복잡성 해결", "Organizations · Control Tower", "Cloud WAN · TGW · DX BGP", "RAM · Route 53 Resolver", "#dc2626"),
        ("D2 · 29%", "신규 솔루션 설계 (최다)", "Multi-Region Active-Active", "Aurora DSQL · S3 MRAP", "Global Accelerator · DR", "#d97706"),
        ("D3 · 25%", "기존 솔루션 지속 개선", "StackSets · SSM Automation", "Savings Plans Sharing", "Compute Optimizer · 보안", "#2563eb"),
        ("D4 · 20%", "대규모 마이그레이션·현대화", "7 Rs 전략 · Migration Hub", "MGN · DMS+SCT · DataSync", "Strangler Fig 리팩토링", "#059669"),
    ]
    cards = []
    for i, (pct, t, l1, l2, l3, col) in enumerate(domains):
        x = 28 + i * 264
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="118" width="252" height="218" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="118" width="252" height="36" rx="10" fill="{col}"/>
    <rect x="{x}" y="144" width="252" height="10" fill="{col}"/>
    <text x="{x+126}" y="141" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{pct}</text>
    <text x="{x+126}" y="178" text-anchor="middle" font-size="13.5" font-weight="800" fill="#0f172a">{t}</text>
    <line x1="{x+16}" y1="192" x2="{x+236}" y2="192" stroke="#e2e8f0"/>
    <text x="{x+14}" y="218" font-size="10.8" font-weight="600" fill="#334155">• {l1}</text>
    <text x="{x+14}" y="246" font-size="10.8" font-weight="600" fill="#334155">• {l2}</text>
    <text x="{x+14}" y="274" font-size="10.8" font-weight="700" fill="{col}">• {l3}</text>
    <rect x="{x+14}" y="294" width="224" height="28" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
    <text x="{x+126}" y="312" text-anchor="middle" font-size="9.8" font-weight="700" fill="#475569">대규모 멀티계정 · 하이브리드 심화</text>
  </g>""")
    body = f"""
  <text x="28" y="106" class="sec-hdr">🏆 AWS Certified Solutions Architect – Professional (SAP-C03 / SAP-C02) 4대 도메인 지도</text>
  {''.join(cards)}
  <rect x="28" y="356" width="1044" height="114" rx="12" fill="#0f172a"/>
  <text x="48" y="384" font-size="12.8" font-weight="800" fill="#fbbf24">📢 2026년 11월 최신 세대교체 안내 (SAP-C02 → SAP-C03)</text>
  <text x="48" y="410" font-size="11" fill="#e2e8f0">• 시험 스펙: 총 75문항 (채점 65 + 비채점 10) · 180분 (3시간) · 합격 750/1,000점 · $300 USD · 유효 3년</text>
  <text x="48" y="434" font-size="11" fill="#38bdf8">• SAA(Associate)와의 핵심 차이: 단일 VPC 설계가 아니라 수백 개 AWS 계정, 글로벌 Cloud WAN, DX BGP 엔지니어링, 대규모 7 Rs 마이그레이션이 핵심!</text>
  <text x="48" y="456" font-size="10.5" fill="#94a3b8">• 2026년 11월 16일 SAP-C02 은퇴 → 11월 17일 SAP-C03 전환 (핵심 4대 엔터프라이즈 아키텍처 축 유지 + 최신 Cloud WAN/DSQL/AI 거버넌스 강화)</text>
"""
    return wrap_svg(1100, 500, "FIGURE 01 · AWS SA PROFESSIONAL ROADMAP",
                    "AWS Solutions Architect – Professional (SAP-C03 / SAP-C02) 4대 도메인 지도",
                    "멀티 계정 랜딩존 · 글로벌 하이브리드 네트워크 · Multi-Region Active-Active · 대규모 7 Rs 마이그레이션", body)

def svg_02():
    body = """
  <rect x="28" y="100" width="1044" height="184" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="2" filter="url(#shadow)"/>
  <text x="46" y="126" class="sec-hdr">🏛️ 1. AWS Control Tower + Organizations + AWS RAM 멀티 계정 랜딩 존</text>
  <rect x="46" y="142" width="242" height="124" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="60" y="164" font-size="11.5" font-weight="800" fill="#b91c1c">Management Account</text>
  <text x="60" y="184" font-size="10.2" fill="#334155">• Control Tower &amp; Account Factory</text>
  <text x="60" y="202" font-size="10.2" fill="#334155">• Organizations OU &amp; SCP (CfCT)</text>
  <text x="60" y="220" font-size="10.2" fill="#334155">• Consolidated Billing / SP 공유</text>
  <text x="60" y="244" font-size="9.8" font-weight="700" fill="#dc2626">⚠️ 운영 워크로드 배치 금지!</text>

  <rect x="302" y="142" width="242" height="124" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="316" y="164" font-size="11.5" font-weight="800" fill="#1d4ed8">Security OU (Core)</text>
  <text x="316" y="184" font-size="10.2" fill="#334155">• Log Archive Account (불변 로그)</text>
  <text x="316" y="202" font-size="10.2" fill="#334155">• Audit Account (Security Hub/</text>
  <text x="316" y="220" font-size="10.2" fill="#334155">  GuardDuty 위임 관리자)</text>
  <text x="316" y="244" font-size="9.8" font-weight="700" fill="#2563eb">• StackSets 자동 배포</text>

  <rect x="558" y="142" width="242" height="124" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="572" y="164" font-size="11.5" font-weight="800" fill="#065f46">Network Account (Shared)</text>
  <text x="572" y="184" font-size="10.2" fill="#334155">• AWS RAM으로 서브넷·TGW·</text>
  <text x="572" y="202" font-size="10.2" fill="#334155">  Resolver Rules 중앙 공유</text>
  <text x="572" y="220" font-size="10.2" fill="#334155">• Inspection VPC (Network FW)</text>
  <text x="572" y="244" font-size="9.8" font-weight="700" fill="#059669">• SCP: ram:AllowsExternalPrincipals</text>

  <rect x="814" y="142" width="240" height="124" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="828" y="164" font-size="11.5" font-weight="800" fill="#92400e">Workloads OU (Prod/Dev)</text>
  <text x="828" y="184" font-size="10.2" fill="#334155">• 서비스별 계정 완전 격리</text>
  <text x="828" y="202" font-size="10.2" fill="#334155">• IAM Identity Center SSO</text>
  <text x="828" y="220" font-size="10.2" fill="#334155">• Blast Radius 최소화</text>
  <text x="828" y="244" font-size="9.8" font-weight="700" fill="#b45309">• Service Catalog 표준 배포</text>

  <rect x="28" y="302" width="1044" height="202" rx="12" fill="#0f172a"/>
  <text x="48" y="330" font-size="12.5" font-weight="800" fill="#fbbf24">🌐 2. 글로벌 하이브리드 네트워크: Cloud WAN · TGW Appliance Mode · DX BGP · Route 53 Resolver</text>
  <rect x="48" y="346" width="322" height="138" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="64" y="368" font-size="11.5" font-weight="800" fill="#38bdf8">AWS Cloud WAN &amp; TGW Peering</text>
  <text x="64" y="390" font-size="10.2" fill="#e2e8f0">• Cloud WAN: 선언적 Core Network Policy</text>
  <text x="64" y="408" font-size="10.2" fill="#e2e8f0">  로 글로벌 Segment(Prod/Dev) 자동 격리</text>
  <text x="64" y="426" font-size="10.2" fill="#e2e8f0">• TGW Inspection VPC: 반드시</text>
  <text x="64" y="444" font-size="10.2" font-weight="700" fill="#34d399">  Appliance Mode 활성화 (AZ 대칭성 유지!)</text>
  <text x="64" y="466" font-size="9.8" fill="#94a3b8">• Inter-Region TGW Peering: AES-256 암호화</text>

  <rect x="388" y="346" width="322" height="138" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="404" y="368" font-size="11.5" font-weight="800" fill="#fb923c">Direct Connect Gateway &amp; BGP</text>
  <text x="404" y="390" font-size="10.2" fill="#e2e8f0">• DX Gateway + Transit VIF → 멀티 리전 TGW</text>
  <text x="404" y="408" font-size="10.2" fill="#fbbf24">• BGP Local Pref Communities:</text>
  <text x="404" y="426" font-size="10" fill="#e2e8f0">  7224:7300(High) &gt; 7200(Med) &gt; 7100(Low)</text>
  <text x="404" y="444" font-size="10" fill="#e2e8f0">• Public VIF Scope: 9100(리전)/9200(대륙)/9300</text>
  <text x="404" y="466" font-size="9.8" fill="#94a3b8">• AS_PATH Prepending으로 Active/Passive 제어</text>

  <rect x="728" y="346" width="324" height="138" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="744" y="368" font-size="11.5" font-weight="800" fill="#a78bfa">Route 53 Resolver 하이브리드 DNS</text>
  <text x="744" y="390" font-size="10.2" fill="#e2e8f0">• Inbound Endpoint: 온프레미스 → AWS</text>
  <text x="744" y="408" font-size="10.2" fill="#e2e8f0">  Private Hosted Zone 이름 해석</text>
  <text x="744" y="426" font-size="10.2" fill="#e2e8f0">• Outbound Endpoint + Forwarding Rules:</text>
  <text x="744" y="444" font-size="10.2" fill="#e2e8f0">  AWS VPC → 온프레미스 사내 DNS 해석</text>
  <text x="744" y="466" font-size="9.8" font-weight="700" fill="#34d399">• AWS RAM으로 모든 VPC에 Rules 중앙 공유</text>
"""
    return wrap_svg(1100, 535, "FIGURE 02 · MULTI-ACCOUNT & HYBRID NETWORKING",
                    "엔터프라이즈 멀티 계정 랜딩존 · AWS Cloud WAN · DX BGP & 하이브리드 DNS",
                    "Control Tower · AWS RAM · TGW Appliance Mode · Direct Connect BGP Communities · Route 53 Resolver", body)

def svg_03():
    body = """
  <rect x="28" y="100" width="1044" height="82" rx="12" fill="#eff6ff" stroke="#3b82f6" stroke-width="2"/>
  <text x="46" y="126" font-size="12.5" font-weight="800" fill="#1d4ed8">🌍 글로벌 진입 계층: AWS Global Accelerator (고정 Anycast IP 2개 · 서브 1분 페일오버) + Route 53 + CloudFront</text>
  <text x="46" y="152" font-size="10.8" fill="#334155">• DNS TTL 캐싱 지연 없는 즉각 리전 전환 = Global Accelerator (TCP/UDP)  |  • 정적/동적 HTTP 캐싱 + WAF = CloudFront + Origin Groups</text>

  <!-- Region A -->
  <rect x="28" y="200" width="504" height="218" rx="12" fill="#ffffff" stroke="#059669" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="200" width="504" height="30" rx="12" fill="#059669"/>
  <rect x="28" y="220" width="504" height="10" fill="#059669"/>
  <text x="44" y="220" font-size="12" font-weight="800" fill="#fff">Region A (ap-northeast-2 · Active)</text>
  <text x="46" y="254" font-size="10.8" font-weight="700" fill="#065f46">• Compute: EKS / ECS Fargate / Lambda (Stateless)</text>
  <text x="46" y="280" font-size="10.8" fill="#1e293b">• SQL: Aurora Global DB (Primary) 또는 <tspan font-weight="800" fill="#7c3aed">Aurora DSQL (Active-Active)</tspan></text>
  <text x="46" y="306" font-size="10.8" fill="#1e293b">• NoSQL: DynamoDB Global Tables (로컬 ms 읽기/쓰기)</text>
  <text x="46" y="332" font-size="10.8" fill="#1e293b">• Object: S3 Bucket + CRR + <tspan font-weight="800" fill="#d97706">S3 Multi-Region Access Points (MRAP)</tspan></text>
  <text x="46" y="358" font-size="10.8" fill="#1e293b">• Key: AWS KMS Multi-Region Keys (로컬 저지연 복호화)</text>
  <text x="46" y="392" font-size="10" font-weight="700" fill="#059669">★ 리전 장애 시 Data Plane 중심으로 1분 미만 무중단 전환</text>

  <!-- Region B -->
  <rect x="568" y="200" width="504" height="218" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="568" y="200" width="504" height="30" rx="12" fill="#2563eb"/>
  <rect x="568" y="220" width="504" height="10" fill="#2563eb"/>
  <text x="584" y="220" font-size="12" font-weight="800" fill="#fff">Region B (ap-northeast-1 · Active)</text>
  <text x="586" y="254" font-size="10.8" font-weight="700" fill="#1d4ed8">• Compute: EKS / ECS Fargate / Lambda (Stateless)</text>
  <text x="586" y="280" font-size="10.8" fill="#1e293b">• SQL: Aurora Global Secondary (&lt;1s 복제 · Write Forwarding) / DSQL</text>
  <text x="586" y="306" font-size="10.8" fill="#1e293b">• NoSQL: DynamoDB Global Tables (양방향 Active-Active)</text>
  <text x="586" y="332" font-size="10.8" fill="#1e293b">• Object: S3 Bucket (MRAP가 AWS 백본으로 최단 리전 자동 라우팅)</text>
  <text x="586" y="358" font-size="10.8" fill="#1e293b">• Key: AWS KMS Multi-Region Replica Key</text>
  <text x="586" y="392" font-size="10" font-weight="700" fill="#1d4ed8">★ Route 53 ARC (Application Recovery Controller)로 페일오버 안전 제어</text>

  <line x1="532" y1="305" x2="564" y2="305" stroke="#d97706" stroke-width="3" marker-end="url(#arrowAmber)" marker-start="url(#arrowAmber)"/>

  <rect x="28" y="434" width="1044" height="60" rx="10" fill="#0f172a"/>
  <text x="48" y="460" font-size="11.5" font-weight="800" fill="#fbbf24">💡 SAP 핵심 패턴: S3 Multi-Region Access Points (MRAP) + Route 53 ARC</text>
  <text x="48" y="481" font-size="10.5" fill="#e2e8f0">• MRAP은 단일 글로벌 S3 엔드포인트로 다중 리전 S3 버킷을 자동 라우팅하며, Route 53 ARC는 Active-Active/Passive 전환 시 준비성 검사(Readiness Check)를 보장</text>
"""
    return wrap_svg(1100, 520, "FIGURE 03 · MULTI-REGION ACTIVE-ACTIVE",
                    "Multi-Region Active-Active 글로벌 아키텍처 (Global Accelerator · Aurora DSQL · S3 MRAP)",
                    "DNS TTL 지연 없는 글로벌 페일오버, 양방향 데이터 복제 및 Route 53 ARC 복구 거버넌스", body)

def svg_04():
    rs = [
        ("1. Rehost (Lift & Shift)", "AWS MGN (블록 레벨 연속 복제)", "최속 이관 · 코드 변경 0", "#2563eb"),
        ("2. Relocate", "VMware Cloud / 컨테이너 이동", "하이퍼바이저 레벨 무중단", "#0284c7"),
        ("3. Replatform (Lift & Tinker)", "자체 DB → RDS / 자체 MQ → Amazon MQ", "최소 변경으로 관리형 혜택", "#0d9488"),
        ("4. Refactor (Re-architect)", "Strangler Fig · 마이크로서비스/서버리스", "최대 민첩성·장기 비용 절감", "#7c3aed"),
        ("5. Repurchase (Drop & Shop)", "자체 CRM/ERP → SaaS 전환", "라이선스·운영 부담 제거", "#d97706"),
        ("6. Retire / 7. Retain", "미사용 앱 폐기 / 규제 앱 온프렘 유지", "불필요 이관 비용 원천 절감", "#64748b"),
    ]
    r_svg = []
    for i, (t, tool, note, col) in enumerate(rs):
        c = i % 3
        r = i // 3
        x = 28 + c * 352
        y = 116 + r * 116
        r_svg.append(f"""
  <rect x="{x}" y="{y}" width="340" height="102" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2" filter="url(#shadow)"/>
  <rect x="{x}" y="{y}" width="340" height="28" rx="10" fill="{col}"/>
  <rect x="{x}" y="{y+18}" width="340" height="10" fill="{col}"/>
  <text x="{x+14}" y="{y+19}" font-size="11.5" font-weight="800" fill="#fff">{t}</text>
  <text x="{x+14}" y="{y+52}" font-size="10.8" font-weight="700" fill="#0f172a">핵심 도구: {tool}</text>
  <text x="{x+14}" y="{y+76}" font-size="10.2" fill="#475569">• {note}</text>""")

    body = f"""
  <text x="28" y="104" class="sec-hdr">🚚 1. 대규모 엔터프라이즈 클라우드 마이그레이션 7 Rs 전략 (AWS Migration Hub 중앙 추적)</text>
  {''.join(r_svg)}

  <rect x="28" y="358" width="1044" height="148" rx="12" fill="#0f172a"/>
  <text x="48" y="386" font-size="12.5" font-weight="800" fill="#34d399">🌿 2. Strangler Fig (교살 무화과) 점진적 현대화 & 대규모 데이터/DB 이관 도구</text>
  <text x="48" y="414" font-size="10.8" fill="#e2e8f0">• <tspan font-weight="800" fill="#fbbf24">Strangler Fig 패턴:</tspan> 모놀리스 앞단에 API Gateway/ALB 파사드를 두고, 기능 단위로 신규 마이크로서비스를 구축해 경로별 트래픽을 점진 이관 → 위험 0 리팩토링</text>
  <text x="48" y="440" font-size="10.8" fill="#e2e8f0">• <tspan font-weight="800" fill="#38bdf8">DB 이관:</tspan> 동종(Homogeneous) = AWS DMS (CDC 무중단)  |  이기종(Oracle/MSSQL → Aurora PG) = <tspan font-weight="800">AWS SCT (스키마 변환) + AWS DMS</tspan></text>
  <text x="48" y="466" font-size="10.8" fill="#e2e8f0">• <tspan font-weight="800" fill="#a78bfa">파일/스토리지 이관:</tspan> 온라인 고속 증분 = <tspan font-weight="800">AWS DataSync</tspan>  |  대역폭 제한·페타바이트 오프라인 = <tspan font-weight="800">AWS Snowball Edge</tspan>  |  하이브리드 캐시 = Storage Gateway</text>
"""
    return wrap_svg(1100, 535, "FIGURE 04 · 7 RS MIGRATION & MODERNIZATION",
                    "대규모 마이그레이션 7 Rs 전략 · MGN · DMS+SCT & Strangler Fig 현대화",
                    "AWS Migration Hub · Application Migration Service(MGN) · DataSync · Snowball · 점진적 리팩토링", body)

def svg_05():
    body = """
  <rect x="28" y="102" width="514" height="360" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="514" height="32" rx="12" fill="#2563eb"/>
  <rect x="28" y="124" width="514" height="10" fill="#2563eb"/>
  <text x="44" y="123" font-size="12" font-weight="800" fill="#fff">⚙️ 1. 멀티 계정 운영 자동화 (StackSets & Systems Manager)</text>

  <rect x="46" y="148" width="478" height="90" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="170" font-size="11.5" font-weight="800" fill="#1d4ed8">CloudFormation StackSets (SERVICE_MANAGED)</text>
  <text x="60" y="192" font-size="10.2" fill="#334155">• AWS Organizations OU에 연동해 수백 개 계정·리전에 단일 작업 배포</text>
  <text x="60" y="212" font-size="10.2" font-weight="700" fill="#2563eb">• Auto-Deployment: OU에 새 계정이 편입되면 보안/로깅 스택 자동 배포!</text>

  <rect x="46" y="250" width="478" height="90" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="60" y="272" font-size="11.5" font-weight="800" fill="#065f46">AWS Systems Manager (Patch Manager & Automation)</text>
  <text x="60" y="294" font-size="10.2" fill="#334155">• Patch Manager: Patch Baseline + Maintenance Windows로 EC2/온프렘 자동 패치</text>
  <text x="60" y="314" font-size="10.2" font-weight="700" fill="#059669">• Automation Runbooks: EventBridge/Config 위반 시 5초 내 자동 복구</text>

  <rect x="46" y="352" width="478" height="94" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="60" y="374" font-size="11.5" font-weight="800" fill="#5b21b6">AWS Service Catalog & Golden AMI Pipeline</text>
  <text x="60" y="396" font-size="10.2" fill="#334155">• Service Catalog: 보안 검증된 CloudFormation 제품만 개발팀에 셀프서비스 제공</text>
  <text x="60" y="416" font-size="10.2" fill="#334155">• EC2 Image Builder: 보안 패치·에이전트 사전 설치된 Golden AMI 자동 빌드·배포</text>

  <rect x="558" y="102" width="514" height="360" rx="12" fill="#ffffff" stroke="#d97706" stroke-width="2" filter="url(#shadow)"/>
  <rect x="558" y="102" width="514" height="32" rx="12" fill="#d97706"/>
  <rect x="558" y="124" width="514" height="10" fill="#d97706"/>
  <text x="574" y="123" font-size="12" font-weight="800" fill="#fff">💰 2. SAP급 엔터프라이즈 FinOps & 지속 개선</text>

  <rect x="576" y="148" width="478" height="90" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="590" y="170" font-size="11.5" font-weight="800" fill="#92400e">Savings Plans & Consolidated Billing Discount Sharing</text>
  <text x="590" y="192" font-size="10.2" fill="#334155">• Compute · EC2 Instance · SageMaker · Database Savings Plans 전사 통합</text>
  <text x="590" y="212" font-size="10.2" font-weight="700" fill="#b45309">• Management Account에서 계정별/그룹별 Discount Sharing 켜기·끄기 통제</text>

  <rect x="576" y="250" width="478" height="90" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="590" y="272" font-size="11.5" font-weight="800" fill="#0f766e">Right-Sizing 선행 → 약정 구매 순서 (황금 원칙)</text>
  <text x="590" y="294" font-size="10.2" fill="#334155">• 1단계: AWS Compute Optimizer 전사 적정 크기화 + Graviton4 전환</text>
  <text x="590" y="314" font-size="10.2" font-weight="700" fill="#0d9488">• 2단계: 축소된 베이스라인에 Savings Plans 적용 (과다 약정 낭비 방지)</text>

  <rect x="576" y="352" width="478" height="94" rx="8" fill="#0f172a"/>
  <text x="590" y="374" font-size="11.5" font-weight="800" fill="#fbbf24">AWS Well-Architected Tool + Trusted Advisor + CUR</text>
  <text x="590" y="396" font-size="10.2" fill="#e2e8f0">• 조직 단위 CUR(Data Exports) → S3 → Athena → QuickSight FinOps 센터</text>
  <text x="590" y="416" font-size="10.2" fill="#38bdf8">• AWS Cost Anomaly Detection으로 계정별 비정상 비용 급증 실시간 차단</text>
"""
    return wrap_svg(1100, 490, "FIGURE 05 · SAP-LEVEL OPERATIONS & FINOPS",
                    "멀티 계정 운영 자동화 (StackSets · SSM) & 엔터프라이즈 FinOps 지속 개선",
                    "CloudFormation StackSets Auto-Deploy · Patch Manager · Savings Plans Discount Sharing · Compute Optimizer", body)

def svg_06():
    body = """
  <rect x="28" y="102" width="1044" height="360" rx="12" fill="#ffffff" stroke="#0f172a" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="1044" height="34" rx="12" fill="#0f172a"/>
  <rect x="28" y="126" width="1044" height="10" fill="#0f172a"/>
  <text x="44" y="124" font-size="12.5" font-weight="800" fill="#fbbf24">🔥 AWS SA Professional (SAP-C03) 실전 복합 아키텍처 패턴 치트시트 (시험·면접·설계 리뷰 필승)</text>

  <rect x="46" y="152" width="494" height="90" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="60" y="174" font-size="11.5" font-weight="800" fill="#b91c1c">패턴 1. 중앙 보안 검사 VPC (East-West & North-South)</text>
  <text x="60" y="196" font-size="10.2" fill="#334155">Spoke VPCs → TGW (<tspan font-weight="800">Appliance Mode ON</tspan>) → Inspection VPC(AWS Network Firewall / GWLB)</text>
  <text x="60" y="216" font-size="10" fill="#7f1d1d">★ Appliance Mode를 켜지 않으면 응답 패킷이 다른 AZ 방화벽으로 가서 상태 불일치 드롭 발생!</text>

  <rect x="556" y="152" width="498" height="90" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="570" y="174" font-size="11.5" font-weight="800" fill="#1d4ed8">패턴 2. Direct Connect 이중화 Active/Passive 경로 제어</text>
  <text x="570" y="196" font-size="10.2" fill="#334155">아웃바운드(온프렘→AWS): Local Preference / MED  |  인바운드(AWS→온프렘): <tspan font-weight="800">7224:7300 vs 7224:7100</tspan></text>
  <text x="570" y="216" font-size="10" fill="#1e40af">★ 최우선 순위: 항상 가장 긴 프리픽스 일치(Longest Prefix Match)가 BGP 커뮤니티보다 우선!</text>

  <rect x="46" y="256" width="494" height="90" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="60" y="278" font-size="11.5" font-weight="800" fill="#065f46">패턴 3. 대규모 레거시 오라클 → 클라우드 네이티브 무중단 전환</text>
  <text x="60" y="300" font-size="10.2" fill="#334155">1) AWS SCT로 PL/SQL·스키마 변환 → 2) AWS DMS(Full Load + CDC)로 Aurora PostgreSQL 복제</text>
  <text x="60" y="320" font-size="10" fill="#047857">3) API Gateway + Strangler Fig로 모놀리스 기능을 마이크로서비스로 점진 전환</text>

  <rect x="556" y="256" width="498" height="90" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="570" y="278" font-size="11.5" font-weight="800" fill="#92400e">패턴 4. 초고속 글로벌 재해 복구 (RPO &lt;1초 · RTO &lt;1분)</text>
  <text x="570" y="300" font-size="10.2" fill="#334155">Global Accelerator + Aurora Global DB(또는 DSQL) + DynamoDB Global Tables + S3 MRAP</text>
  <text x="570" y="320" font-size="10" fill="#b45309">★ KMS Multi-Region Keys로 DR 리전에서 원격 KMS 호출 없이 즉시 로컬 복호화</text>

  <rect x="46" y="360" width="1008" height="84" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="62" y="384" font-size="11.5" font-weight="800" fill="#0f172a">패턴 5. 조직 전체 거버넌스 자동화 4종 세트 (100+ 계정 운영 표준)</text>
  <text x="62" y="408" font-size="10.5" fill="#334155">AWS Control Tower (계정 생성 자동화) + Organizations SCP (예방 가드레일) + CloudFormation StackSets (자동 인프라 배포) + AWS RAM (네트워크 중앙 공유)</text>
  <text x="62" y="428" font-size="10" font-weight="700" fill="#dc2626">※ SCP는 Management Account에 미적용 / 권한 부여 X / CfCT로 커스텀 SCP 배포</text>
"""
    return wrap_svg(1100, 490, "FIGURE 06 · SAP-C03 MASTER PATTERNS CHEATSHEET",
                    "AWS SA Professional (SAP-C03) 실전 복합 아키텍처 5대 핵심 패턴 치트시트",
                    "Inspection VPC Appliance Mode · DX BGP Communities · Oracle→Aurora · 글로벌 DR · 100+ 계정 자동화", body)

FILES = {
    "01_sap_curriculum_roadmap.svg": svg_01,
    "02_multi_account_hybrid_net.svg": svg_02,
    "03_multi_region_active_active.svg": svg_03,
    "04_migration_7rs_strangler.svg": svg_04,
    "05_sap_ops_finops_automation.svg": svg_05,
    "06_sap_master_patterns.svg": svg_06,
}

def main():
    for fname, fn in FILES.items():
        xml_str = fn()
        ET.fromstring(xml_str)
        assert "&amp;amp;" not in xml_str, f"Double-escaped entity in {fname}"
        path = os.path.join(OUT_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(xml_str)
        print(f"OK {fname} ({len(xml_str):,} bytes)")

if __name__ == "__main__":
    main()
