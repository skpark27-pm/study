#!/usr/bin/env python3
"""Generate 8 publication-grade bilingual SVG architectural illustrations for /saa."""
import os
import xml.etree.ElementTree as ET

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")
os.makedirs(OUT_DIR, exist_ok=True)

FONT = "Inter, 'Noto Sans KR', -apple-system, BlinkMacSystemFont, sans-serif"

HEADER_STYLE = f"""
  <defs>
    <linearGradient id="hdrGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#1e3a5f"/>
    </linearGradient>
    <linearGradient id="awsOrange" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ff9900"/>
      <stop offset="100%" stop-color="#ea580c"/>
    </linearGradient>
    <linearGradient id="tealGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d9488"/>
      <stop offset="100%" stop-color="#0f766e"/>
    </linearGradient>
    <linearGradient id="blueGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#2563eb"/>
      <stop offset="100%" stop-color="#1d4ed8"/>
    </linearGradient>
    <linearGradient id="purpleGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7c3aed"/>
      <stop offset="100%" stop-color="#5b21b6"/>
    </linearGradient>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arrowOrange" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#ea580c"/>
    </marker>
    <marker id="arrowGreen" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
    </marker>
    <marker id="arrowRed" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#dc2626"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>
  <style>
    text {{ font-family: {FONT}; }}
    .title {{ font-size: 20px; font-weight: 800; fill: #ffffff; }}
    .subtitle {{ font-size: 12px; font-weight: 500; fill: #cbd5e1; }}
    .badge {{ font-size: 11px; font-weight: 800; fill: #ff9900; letter-spacing: 0.06em; }}
    .box-title {{ font-size: 13.5px; font-weight: 800; fill: #0f172a; }}
    .box-sub {{ font-size: 11px; font-weight: 500; fill: #475569; }}
    .box-sub-w {{ font-size: 11px; font-weight: 600; fill: #f8fafc; }}
    .pill {{ font-size: 10.5px; font-weight: 700; }}
    .sec-hdr {{ font-size: 12.5px; font-weight: 800; fill: #1e293b; }}
    .foot {{ font-size: 10.5px; fill: #64748b; }}
  </style>
"""

def wrap_svg(width, height, badge, title, subtitle, body):
    import re
    def esc(s):
        return re.sub(r'&(?!amp;|lt;|gt;|quot;|apos;|#)', '&amp;', s)
    badge, title, subtitle, body = esc(badge), esc(title), esc(subtitle), esc(body)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">
{HEADER_STYLE}
  <rect width="{width}" height="{height}" rx="14" fill="#f8fafc"/>
  <rect width="{width}" height="82" rx="14" fill="url(#hdrGrad)"/>
  <rect y="68" width="{width}" height="14" fill="url(#hdrGrad)"/>
  <text x="28" y="25" class="badge">{badge}</text>
  <text x="28" y="50" class="title">{title}</text>
  <text x="28" y="70" class="subtitle">{subtitle}</text>
{body}
  <text x="28" y="{height - 14}" class="foot">study.askpapa.net/saa · AWS Well-Architected &amp; SAA-C03 Architecture Reference</text>
</svg>
"""

def svg_01():
    pillars = [
        ("1. 운영 우수성", "Operational Excellence", "IaC · 소규모 가역적 변경 · 관측성", "#0284c7", "#e0f2fe"),
        ("2. 보안", "Security", "최소 권한 · 심층 방어 · 전구간 암호화", "#dc2626", "#fee2e2"),
        ("3. 안정성", "Reliability", "자동 복구 · Multi-AZ · 수평 확장", "#059669", "#dcfce7"),
        ("4. 성능 효율성", "Performance Efficiency", "서버리스 · 글로벌 배포 · 기계적 공감", "#7c3aed", "#ede9fe"),
        ("5. 비용 최적화", "Cost Optimization", "FinOps · 소비 기반 · 관리형 우선", "#d97706", "#fef3c7"),
        ("6. 지속 가능성", "Sustainability", "Graviton 고효율 · 유휴 자원 제거 · 탄소 저감", "#0d9488", "#ccfbf1"),
    ]
    p_svg = []
    for i, (ko, en, desc, col, bg) in enumerate(pillars):
        x = 28 + i * 176
        p_svg.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="114" width="166" height="148" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="114" width="166" height="32" rx="10" fill="{col}"/>
    <rect x="{x}" y="136" width="166" height="10" fill="{col}"/>
    <text x="{x+83}" y="135" text-anchor="middle" font-size="12" font-weight="800" fill="#ffffff">{ko}</text>
    <text x="{x+83}" y="166" text-anchor="middle" font-size="11" font-weight="700" fill="{col}">{en}</text>
    <rect x="{x+10}" y="180" width="146" height="68" rx="6" fill="{bg}"/>
    <text x="{x+83}" y="205" text-anchor="middle" font-size="10.5" font-weight="600" fill="#1e293b">{desc.split(' · ')[0]}</text>
    <text x="{x+83}" y="222" text-anchor="middle" font-size="10.5" font-weight="600" fill="#1e293b">{desc.split(' · ')[1]}</text>
    <text x="{x+83}" y="239" text-anchor="middle" font-size="10.5" font-weight="600" fill="#1e293b">{desc.split(' · ')[2]}</text>
  </g>""")

    domains = [
        ("Domain 1 · 30%", "보안 아키텍처 설계", "IAM/SCP · VPC/OAC · KMS/GuardDuty", "#dc2626", 310),
        ("Domain 2 · 26%", "복원력 있는 아키텍처", "Multi-AZ · DR 4전략 · SQS/EventBridge", "#059669", 268),
        ("Domain 3 · 24%", "고성능 아키텍처 설계", "S3/EBS/FSx · Lambda/EKS · Bedrock", "#7c3aed", 248),
        ("Domain 4 · 20%", "비용 최적화 &amp; FinOps", "Savings Plans · Gateway EP · Graviton4", "#d97706", 206),
    ]
    d_svg = []
    cx = 28
    for pct, ko, sub, col, w in domains:
        d_svg.append(f"""
  <g filter="url(#shadow)">
    <rect x="{cx}" y="318" width="{w}" height="156" rx="10" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.5"/>
    <rect x="{cx}" y="318" width="{w}" height="8" rx="4" fill="{col}"/>
    <rect x="{cx+12}" y="338" width="112" height="22" rx="11" fill="{col}"/>
    <text x="{cx+68}" y="353" text-anchor="middle" font-size="11" font-weight="800" fill="#ffffff">{pct}</text>
    <text x="{cx+14}" y="384" font-size="14" font-weight="800" fill="#0f172a">{ko}</text>
    <text x="{cx+14}" y="408" font-size="11" font-weight="600" fill="#475569">{sub.split(' · ')[0]}</text>
    <text x="{cx+14}" y="426" font-size="11" font-weight="600" fill="#475569">{sub.split(' · ')[1]}</text>
    <text x="{cx+14}" y="444" font-size="11" font-weight="600" fill="#475569">{sub.split(' · ')[2]}</text>
  </g>""")
        cx += w + 10

    body = f"""
  <text x="28" y="104" class="sec-hdr">🏛️ AWS Well-Architected Framework 6대 기둥 (클라우드 설계의 보편 원칙)</text>
  {''.join(p_svg)}
  <line x1="28" y1="284" x2="1072" y2="284" stroke="#cbd5e1" stroke-dasharray="6,4" stroke-width="1.5"/>
  <text x="28" y="306" class="sec-hdr">📐 AWS SAA-C03 4대 핵심 설계 도메인 &amp; 실무 가중치 매핑 (총 65문항 · 130분 · 720점)</text>
  {''.join(d_svg)}
  <rect x="28" y="492" width="1044" height="58" rx="10" fill="#fff7ed" stroke="#fdba74" stroke-width="1.5"/>
  <text x="48" y="516" font-size="12.5" font-weight="800" fill="#9a3412">💡 AI PM &amp; 아키텍트 의사결정 공식:</text>
  <text x="48" y="537" font-size="11.5" font-weight="600" fill="#7c2d12">보안(Zero-Trust)은 절대 타협하지 않고, 가용성(RTO/RPO) · 성능(P99 지연) · 비용(FinOps 단가) 사이의 트레이드오프를 데이터로 최적화한다.</text>
"""
    return wrap_svg(1100, 580, "FIGURE 01 · CLOUD ARCHITECTURE FOUNDATION",
                    "AWS Well-Architected 6대 원칙 & SAA-C03 4대 설계 도메인 지도",
                    "실무 클라우드 설계 의사결정 프레임워크와 AWS 공인 솔루션스 아키텍트 커리큘럼 매핑", body)

def svg_02():
    body = """
  <!-- Edge Layer -->
  <rect x="28" y="98" width="1044" height="78" rx="10" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
  <text x="44" y="118" font-size="11.5" font-weight="800" fill="#1d4ed8">🌐 GLOBAL EDGE &amp; PERIMETER SECURITY LAYER</text>
  <rect x="44" y="128" width="160" height="38" rx="8" fill="#1d4ed8"/>
  <text x="124" y="151" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">Route 53 (DNS)</text>
  <line x1="204" y1="147" x2="238" y2="147" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="242" y="128" width="225" height="38" rx="8" fill="#0f766e"/>
  <text x="354" y="145" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">CloudFront + OAC</text>
  <text x="354" y="160" text-anchor="middle" font-size="10" fill="#ccfbf1">VPC Origins / SSE-KMS 지원</text>
  <line x1="467" y1="147" x2="500" y2="147" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="504" y="128" width="220" height="38" rx="8" fill="#dc2626"/>
  <text x="614" y="145" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">AWS WAF + Shield</text>
  <text x="614" y="160" text-anchor="middle" font-size="10" fill="#fee2e2">L7 SQLi/XSS 방어 + L3/L4 DDoS</text>

  <rect x="760" y="128" width="296" height="38" rx="8" fill="#ffffff" stroke="#0d9488" stroke-width="1.5"/>
  <text x="908" y="145" text-anchor="middle" font-size="11.5" font-weight="800" fill="#0f766e">Private S3 Static Assets (OAC 전용)</text>
  <text x="908" y="160" text-anchor="middle" font-size="10" fill="#475569">퍼블릭 차단 + CloudFront 오리진 전송 $0</text>
  <line x1="724" y1="147" x2="756" y2="147" stroke="#059669" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arrowGreen)"/>

  <!-- VPC Boundary -->
  <rect x="28" y="194" width="760" height="360" rx="12" fill="#ffffff" stroke="#334155" stroke-width="2"/>
  <rect x="28" y="194" width="760" height="30" rx="12" fill="#1e293b"/>
  <rect x="28" y="214" width="760" height="10" fill="#1e293b"/>
  <text x="44" y="214" font-size="12" font-weight="800" fill="#ffffff">🔒 Amazon VPC (10.0.0.0/16) — Multi-AZ (AZ-a &amp; AZ-b) · NACL(Stateless) + Security Group(Stateful)</text>

  <!-- Public Subnet -->
  <rect x="46" y="238" width="724" height="76" rx="8" fill="#ecfdf5" stroke="#10b981" stroke-width="1.5"/>
  <text x="60" y="256" font-size="11" font-weight="800" fill="#047857">Public Subnets (IGW 라우팅 · 0.0.0.0/0 → igw-id)</text>
  <rect x="64" y="266" width="205" height="38" rx="6" fill="#059669"/>
  <text x="166" y="283" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">Application Load Balancer</text>
  <text x="166" y="297" text-anchor="middle" font-size="9.5" fill="#d1fae5">L7 HTTPS 종단 · SG-ALB</text>

  <rect x="300" y="266" width="215" height="38" rx="6" fill="#d97706"/>
  <text x="407" y="283" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">NAT Gateway (AZ별 1개)</text>
  <text x="407" y="297" text-anchor="middle" font-size="9.5" fill="#fef3c7">아웃바운드 전용 · Cross-AZ 절감</text>

  <rect x="545" y="266" width="210" height="38" rx="6" fill="#ffffff" stroke="#059669" stroke-width="1.5"/>
  <text x="650" y="283" text-anchor="middle" font-size="11" font-weight="800" fill="#047857">Bastion 제거 → SSM Session Mgr</text>
  <text x="650" y="297" text-anchor="middle" font-size="9.5" fill="#475569">SSH 22 포트 완전 차단 (Zero-Trust)</text>

  <!-- Private App Subnet -->
  <rect x="46" y="328" width="724" height="96" rx="8" fill="#eff6ff" stroke="#3b82f6" stroke-width="1.5"/>
  <text x="60" y="346" font-size="11" font-weight="800" fill="#1d4ed8">Private Application Subnets (퍼블릭 IP 없음 · SG-App은 SG-ALB에서만 인바운드 허용)</text>
  <rect x="64" y="358" width="210" height="52" rx="6" fill="#2563eb"/>
  <text x="169" y="379" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">ECS Fargate / EKS / EC2</text>
  <text x="169" y="397" text-anchor="middle" font-size="10" fill="#dbeafe">AZ-a · Auto Scaling Group</text>

  <rect x="296" y="358" width="210" height="52" rx="6" fill="#2563eb"/>
  <text x="401" y="379" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">ECS Fargate / EKS / EC2</text>
  <text x="401" y="397" text-anchor="middle" font-size="10" fill="#dbeafe">AZ-b · Auto Scaling Group</text>

  <rect x="528" y="358" width="226" height="52" rx="6" fill="#7c3aed"/>
  <text x="641" y="379" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">VPC Lattice / PrivateLink</text>
  <text x="641" y="397" text-anchor="middle" font-size="10" fill="#ede9fe">L7 서비스 메시 · 사설 AWS API 호출</text>

  <!-- Isolated Data Subnet -->
  <rect x="46" y="438" width="724" height="100" rx="8" fill="#fef2f2" stroke="#ef4444" stroke-width="1.5"/>
  <text x="60" y="456" font-size="11" font-weight="800" fill="#b91c1c">Isolated Data Subnets (인터넷 경로 완전 차단 · SG-DB는 SG-App 포트만 허용)</text>
  <rect x="64" y="468" width="220" height="54" rx="6" fill="#0f172a"/>
  <text x="174" y="490" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">Aurora Multi-AZ (Primary)</text>
  <text x="174" y="508" text-anchor="middle" font-size="10" fill="#94a3b8">KMS 암호화 · 3 AZ 6중 스토리지</text>

  <rect x="304" y="468" width="220" height="54" rx="6" fill="#334155"/>
  <text x="414" y="490" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">Aurora Replica / ElastiCache</text>
  <text x="414" y="508" text-anchor="middle" font-size="10" fill="#cbd5e1">Valkey 인메모리 · 읽기 분산</text>

  <rect x="544" y="468" width="210" height="54" rx="6" fill="#059669"/>
  <text x="649" y="490" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">Gateway Endpoint ($0!)</text>
  <text x="649" y="508" text-anchor="middle" font-size="9.5" fill="#d1fae5">S3/DynamoDB 직결 (NAT 우회)</text>

  <!-- Right Side: Hybrid & Multi-VPC -->
  <rect x="806" y="194" width="266" height="360" rx="12" fill="#ffffff" stroke="#f59e0b" stroke-width="2"/>
  <rect x="806" y="194" width="266" height="30" rx="12" fill="#d97706"/>
  <rect x="806" y="214" width="266" height="10" fill="#d97706"/>
  <text x="820" y="214" font-size="11.5" font-weight="800" fill="#fff">🔗 AWS 백본 &amp; 하이브리드 연결</text>

  <rect x="824" y="242" width="230" height="66" rx="8" fill="#fef3c7" stroke="#f59e0b"/>
  <text x="939" y="264" text-anchor="middle" font-size="12" font-weight="800" fill="#92400e">AWS Transit Gateway</text>
  <text x="939" y="282" text-anchor="middle" font-size="10" fill="#78350f">Hub-and-Spoke 수백 VPC 연결</text>
  <text x="939" y="297" text-anchor="middle" font-size="10" fill="#78350f">(VPC Peering 비전이성 한계 해결)</text>

  <rect x="824" y="324" width="230" height="66" rx="8" fill="#e0f2fe" stroke="#0284c7"/>
  <text x="939" y="346" text-anchor="middle" font-size="12" font-weight="800" fill="#075985">AWS Direct Connect (DX)</text>
  <text x="939" y="364" text-anchor="middle" font-size="10" fill="#0c4a6e">온프레미스 전용선 (일관된 저지연)</text>
  <text x="939" y="379" text-anchor="middle" font-size="10" fill="#0c4a6e">+ Site-to-Site VPN 백업 이중화</text>

  <rect x="824" y="406" width="230" height="62" rx="8" fill="#dcfce7" stroke="#16a34a"/>
  <text x="939" y="428" text-anchor="middle" font-size="12" font-weight="800" fill="#166534">Amazon S3 &amp; DynamoDB</text>
  <text x="939" y="446" text-anchor="middle" font-size="10" fill="#14532d">Gateway Endpoint로 무료 사설 접근</text>
  <text x="939" y="460" text-anchor="middle" font-size="9.5" fill="#15803d">NAT $0.045/GB 과금 원천 차단</text>

  <rect x="824" y="482" width="230" height="56" rx="8" fill="#f1f5f9" stroke="#94a3b8"/>
  <text x="939" y="502" text-anchor="middle" font-size="11.5" font-weight="800" fill="#1e293b">SG vs NACL 핵심 차이</text>
  <text x="939" y="518" text-anchor="middle" font-size="10" fill="#475569">SG: Stateful · Allow 전용 · ENI 단위</text>
  <text x="939" y="532" text-anchor="middle" font-size="10" fill="#475569">NACL: Stateless · Allow/Deny · Subnet</text>

  <!-- Vertical flow arrows -->
  <line x1="166" y1="176" x2="166" y2="262" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="166" y1="304" x2="166" y2="354" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="166" y1="410" x2="166" y2="464" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="754" y1="495" x2="820" y2="442" stroke="#059669" stroke-width="2" marker-end="url(#arrowGreen)"/>
"""
    return wrap_svg(1100, 585, "FIGURE 02 · ZERO-TRUST NETWORK ARCHITECTURE",
                    "AWS Zero-Trust VPC 3계층 격리 & 엣지·하이브리드 네트워킹 아키텍처",
                    "CloudFront OAC + WAF + 3-Tier VPC + Gateway/Interface Endpoint + Transit Gateway 표준 설계", body)

def svg_03():
    body = """
  <!-- Left: Identity & Policy Evaluation -->
  <rect x="28" y="100" width="510" height="250" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="100" width="510" height="32" rx="12" fill="#dc2626"/>
  <rect x="28" y="122" width="510" height="10" fill="#dc2626"/>
  <text x="44" y="121" font-size="12.5" font-weight="800" fill="#fff">🔐 1. IAM 다계층 권한 평가 모델 (Explicit Deny 최우선)</text>

  <rect x="46" y="146" width="145" height="58" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="118" y="168" text-anchor="middle" font-size="11.5" font-weight="800" fill="#991b1b">IAM Identity Center</text>
  <text x="118" y="185" text-anchor="middle" font-size="9.5" fill="#7f1d1d">SAML/OIDC IdP 연동</text>
  <text x="118" y="198" text-anchor="middle" font-size="9.5" fill="#7f1d1d">장기 Access Key 제거</text>

  <line x1="191" y1="175" x2="218" y2="175" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="222" y="146" width="130" height="58" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="287" y="168" text-anchor="middle" font-size="11.5" font-weight="800" fill="#9a3412">STS AssumeRole</text>
  <text x="287" y="185" text-anchor="middle" font-size="9.5" fill="#7c2d12">임시 보안 자격 증명</text>
  <text x="287" y="198" text-anchor="middle" font-size="9.5" fill="#7c2d12">(15분~12시간 만료)</text>

  <line x1="352" y1="175" x2="378" y2="175" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="382" y="146" width="140" height="58" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="452" y="168" text-anchor="middle" font-size="11.5" font-weight="800" fill="#1e40af">최종 유효 권한</text>
  <text x="452" y="185" text-anchor="middle" font-size="9.5" fill="#1e3a8a">SCP ∩ Boundary</text>
  <text x="452" y="198" text-anchor="middle" font-size="9.5" fill="#1e3a8a">∩ Identity Policy</text>

  <rect x="46" y="218" width="476" height="118" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="62" y="238" font-size="11.5" font-weight="800" fill="#0f172a">⚡ 권한 평가 순서 (시험·실무 최빈출 함정)</text>
  <text x="62" y="258" font-size="10.5" font-weight="700" fill="#dc2626">① Explicit Deny (명시적 거부) 발견 시 → 무조건 즉시 거부 (어디서든 최우선)</text>
  <text x="62" y="276" font-size="10.5" font-weight="600" fill="#334155">② AWS Organizations SCP: 조직 전체 가드레일 (권한 부여 X, 최대 한계선만 설정)</text>
  <text x="62" y="294" font-size="10.5" font-weight="600" fill="#334155">③ Permission Boundary: 위임된 관리자가 생성할 수 있는 역할의 최대 상한선</text>
  <text x="62" y="312" font-size="10.5" font-weight="600" fill="#059669">④ Identity + Resource Policy: 명시적 Allow 없으면 기본값 Implicit Deny</text>

  <!-- Right: KMS Envelope Encryption -->
  <rect x="556" y="100" width="516" height="250" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <rect x="556" y="100" width="516" height="32" rx="12" fill="#7c3aed"/>
  <rect x="556" y="122" width="516" height="10" fill="#7c3aed"/>
  <text x="572" y="121" font-size="12.5" font-weight="800" fill="#fff">🔑 2. AWS KMS 봉투 암호화(Envelope Encryption) &amp; 비밀 관리</text>

  <rect x="574" y="148" width="135" height="62" rx="8" fill="#f5f3ff" stroke="#a78bfa"/>
  <text x="641" y="170" text-anchor="middle" font-size="11.5" font-weight="800" fill="#5b21b6">KMS Key (CMK)</text>
  <text x="641" y="187" text-anchor="middle" font-size="9.5" fill="#6d28d9">HSM 내부 보호</text>
  <text x="641" y="201" text-anchor="middle" font-size="9.5" fill="#6d28d9">절대 외부 유출 불가</text>

  <line x1="709" y1="179" x2="740" y2="179" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="744" y="148" width="142" height="62" rx="8" fill="#eff6ff" stroke="#60a5fa"/>
  <text x="815" y="170" text-anchor="middle" font-size="11.5" font-weight="800" fill="#1d4ed8">GenerateDataKey</text>
  <text x="815" y="187" text-anchor="middle" font-size="9.5" fill="#1e40af">평문 DEK (암호화 후 폐기)</text>
  <text x="815" y="201" text-anchor="middle" font-size="9.5" fill="#1e40af">암호화된 DEK (저장)</text>

  <line x1="886" y1="179" x2="914" y2="179" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>

  <rect x="918" y="148" width="136" height="62" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="986" y="170" text-anchor="middle" font-size="11.5" font-weight="800" fill="#065f46">S3 / EBS / RDS</text>
  <text x="986" y="187" text-anchor="middle" font-size="9.5" fill="#047857">대용량 데이터 암호화</text>
  <text x="986" y="201" text-anchor="middle" font-size="9.5" fill="#047857">+ 암호화 DEK 동반 저장</text>

  <rect x="574" y="224" width="232" height="112" rx="8" fill="#faf5ff" stroke="#d8b4fe"/>
  <text x="588" y="244" font-size="11.5" font-weight="800" fill="#5b21b6">S3 암호화 3종 비교</text>
  <text x="588" y="264" font-size="10.2" fill="#334155">• SSE-S3: 기본값, AWS 관리 키</text>
  <text x="588" y="282" font-size="10.2" fill="#334155">• SSE-KMS: 키 정책·감사(CloudTrail)</text>
  <text x="588" y="300" font-size="10.2" fill="#334155">  + S3 Bucket Keys로 KMS 비용 99%↓</text>
  <text x="588" y="318" font-size="10.2" fill="#334155">• SSE-C: 고객 직접 키 관리 (HTTPS)</text>

  <rect x="818" y="224" width="236" height="112" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="832" y="244" font-size="11.5" font-weight="800" fill="#92400e">Secrets Mgr vs Parameter Store</text>
  <text x="832" y="264" font-size="10.2" fill="#334155">• Secrets Manager: DB 자격 증명</text>
  <text x="832" y="282" font-size="10.2" font-weight="700" fill="#b45309">  자동 로테이션(Lambda) 내장 ($0.40/월)</text>
  <text x="832" y="300" font-size="10.2" fill="#334155">• SSM Parameter Store: 설정값/비밀</text>
  <text x="832" y="318" font-size="10.2" fill="#334155">  Standard 무료 · 계층형 경로 관리</text>

  <!-- Bottom: Detection & Audit Pipeline -->
  <rect x="28" y="368" width="1044" height="170" rx="12" fill="#ffffff" stroke="#0f766e" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="368" width="1044" height="32" rx="12" fill="#0f766e"/>
  <rect x="28" y="390" width="1044" height="10" fill="#0f766e"/>
  <text x="44" y="389" font-size="12.5" font-weight="800" fill="#fff">🛡️ 3. 지속적 위협 탐지 · 컴플라이언스 · 자동 대응 파이프라인 (SecOps)</text>

  <rect x="46" y="416" width="180" height="104" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="136" y="438" text-anchor="middle" font-size="12" font-weight="800" fill="#0f766e">CloudTrail</text>
  <text x="136" y="456" text-anchor="middle" font-size="10" fill="#334155">누가·언제·무슨 API 호출?</text>
  <text x="136" y="473" text-anchor="middle" font-size="10" fill="#334155">계정 감사 로그 (거버넌스)</text>
  <text x="136" y="494" text-anchor="middle" font-size="9.5" font-weight="700" fill="#0d9488">vs CloudWatch(성능/메트릭)</text>

  <rect x="242" y="416" width="180" height="104" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="332" y="438" text-anchor="middle" font-size="12" font-weight="800" fill="#1d4ed8">AWS Config</text>
  <text x="332" y="456" text-anchor="middle" font-size="10" fill="#334155">리소스 설정 변경 이력 추적</text>
  <text x="332" y="473" text-anchor="middle" font-size="10" fill="#334155">규정 위반 자동 탐지 &amp; 복구</text>
  <text x="332" y="494" text-anchor="middle" font-size="9.5" font-weight="700" fill="#2563eb">예: 퍼블릭 S3/미암호화 EBS</text>

  <rect x="438" y="416" width="188" height="104" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="532" y="438" text-anchor="middle" font-size="12" font-weight="800" fill="#dc2626">Amazon GuardDuty</text>
  <text x="532" y="456" text-anchor="middle" font-size="10" fill="#334155">ML 기반 지능형 위협 탐지</text>
  <text x="532" y="473" text-anchor="middle" font-size="10" fill="#334155">CloudTrail·VPC Flow·DNS 분석</text>
  <text x="532" y="494" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b91c1c">암호화폐 채굴·비정상 API</text>

  <rect x="642" y="416" width="196" height="104" rx="8" fill="#fefce8" stroke="#fde047"/>
  <text x="740" y="438" text-anchor="middle" font-size="12" font-weight="800" fill="#a16207">Macie &amp; Inspector</text>
  <text x="740" y="456" text-anchor="middle" font-size="10" fill="#334155">Macie: S3 내 PII 민감정보 탐지</text>
  <text x="740" y="473" text-anchor="middle" font-size="10" fill="#334155">Inspector: EC2/ECR/Lambda</text>
  <text x="740" y="494" text-anchor="middle" font-size="9.5" font-weight="700" fill="#854d0e">CVE 취약점 지속 스캔</text>

  <rect x="854" y="416" width="200" height="104" rx="8" fill="#0f172a"/>
  <text x="954" y="438" text-anchor="middle" font-size="12" font-weight="800" fill="#38bdf8">AWS Security Hub</text>
  <text x="954" y="458" text-anchor="middle" font-size="10" fill="#e2e8f0">단일 보안 대시보드(ASFF)</text>
  <text x="954" y="476" text-anchor="middle" font-size="10" fill="#e2e8f0">CIS / PCI-DSS / FSBP 점수화</text>
  <text x="954" y="496" text-anchor="middle" font-size="9.5" font-weight="700" fill="#fbbf24">→ EventBridge → Lambda 자동 격리</text>
"""
    return wrap_svg(1100, 565, "FIGURE 03 · IDENTITY, ENCRYPTION & SECOPS",
                    "엔터프라이즈 IAM 권한 평가 · KMS 봉투 암호화 · 보안 관제 아키텍처",
                    "AWS Organizations SCP, STS 임시 권한, KMS DEK 암호화, GuardDuty/Macie/Security Hub 통합", body)

def svg_04():
    tiers = [
        ("1. Backup &amp; Restore", "RPO: 수 시간 · RTO: 수 시간", "최저 비용 ($)", "#64748b", "#f1f5f9",
         "• S3 Cross-Region Replication / AWS Backup",
         "• 장애 시 CloudFormation/Terraform으로 신규 배포",
         "• 적합: 비중요 사내 툴, 배치 분석"),
        ("2. Pilot Light", "RPO: 수 분 · RTO: 10~30분", "저비용 ($$)", "#0284c7", "#e0f2fe",
         "• 핵심 데이터만 실시간 복제 (Aurora/RDS Replica)",
         "• 컴퓨트(EC2/ECS)는 평소 OFF → 장애 시 기동",
         "• 적합: 핵심 B2B SaaS, 가성비 DR 표준"),
        ("3. Warm Standby", "RPO: 수 초~분 · RTO: 수 분", "중비용 ($$$)", "#d97706", "#fef3c7",
         "• 축소된 전체 스택을 DR 리전에 상시 가동",
         "• 장애 시 Auto Scaling으로 즉시 Scale-Out",
         "• 적합: 결제·커머스·미션 크리티컬 API"),
        ("4. Multi-Site Active-Active", "RPO: ~0초 · RTO: 실시간", "최고 비용 ($$$$)", "#dc2626", "#fee2e2",
         "• 다중 리전에서 동시 트래픽 처리 (Route 53)",
         "• Aurora Global DB / DSQL / DynamoDB Global",
         "• 적합: 글로벌 금융·AI 실시간 플랫폼"),
    ]
    cards = []
    for i, (name, metric, cost, col, bg, b1, b2, b3) in enumerate(tiers):
        x = 28 + i * 264
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="128" width="252" height="222" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="128" width="252" height="44" rx="10" fill="{col}"/>
    <rect x="{x}" y="160" width="252" height="12" fill="{col}"/>
    <text x="{x+126}" y="148" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{name}</text>
    <text x="{x+126}" y="165" text-anchor="middle" font-size="10.5" font-weight="700" fill="#f8fafc">{metric}</text>
    <rect x="{x+14}" y="184" width="110" height="22" rx="11" fill="{bg}"/>
    <text x="{x+69}" y="199" text-anchor="middle" font-size="10.5" font-weight="800" fill="{col}">{cost}</text>
    <text x="{x+14}" y="228" font-size="10.5" font-weight="600" fill="#1e293b">{b1}</text>
    <text x="{x+14}" y="254" font-size="10.5" font-weight="600" fill="#1e293b">{b2}</text>
    <text x="{x+14}" y="280" font-size="10.5" font-weight="700" fill="{col}">{b3}</text>
    <rect x="{x+14}" y="302" width="224" height="34" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
    <text x="{x+126}" y="323" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">복구 속도 ↑  ↔  상시 유지 비용 ↑</text>
  </g>""")

    body = f"""
  <text x="28" y="114" class="sec-hdr">⏱️ AWS 4대 재해 복구(DR) 전략 스펙트럼 — RPO(데이터 손실 허용치) &amp; RTO(복구 목표 시간)</text>
  {''.join(cards)}
  <!-- Bottom comparison: Multi-AZ vs Read Replica vs Aurora Global -->
  <rect x="28" y="370" width="1044" height="168" rx="12" fill="#ffffff" stroke="#059669" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="370" width="1044" height="32" rx="12" fill="#059669"/>
  <rect x="28" y="392" width="1044" height="10" fill="#059669"/>
  <text x="44" y="391" font-size="12.5" font-weight="800" fill="#fff">🗄️ 데이터베이스 고가용성(HA) vs 확장성(Scaling) vs 글로벌 DR 핵심 비교</text>

  <rect x="46" y="416" width="322" height="106" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="62" y="438" font-size="12" font-weight="800" fill="#065f46">RDS Multi-AZ (고가용성 · 동기 복제)</text>
  <text x="62" y="458" font-size="10.5" fill="#1e293b">• Standby로 동기(Sync) 복제 (데이터 손실 0)</text>
  <text x="62" y="476" font-size="10.5" fill="#1e293b">• Standby는 읽기 트래픽 처리 불가 (DR 전용)</text>
  <text x="62" y="494" font-size="10.5" fill="#1e293b">• 장애 시 DNS 자동 Failover (약 60~120초)</text>
  <text x="62" y="512" font-size="10" font-weight="700" fill="#059669">목적: AZ 장애 대비 무중단 가용성</text>

  <rect x="388" y="416" width="322" height="106" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="404" y="438" font-size="12" font-weight="800" fill="#1d4ed8">RDS Read Replicas (성능 · 비동기 복제)</text>
  <text x="404" y="458" font-size="10.5" fill="#1e293b">• 비동기(Async) 복제 (복제 지연 가능)</text>
  <text x="404" y="476" font-size="10.5" fill="#1e293b">• BI/리포팅 등 읽기 전용 쿼리 분산</text>
  <text x="404" y="494" font-size="10.5" fill="#1e293b">• 동일 AZ / 타 AZ / 타 리전 생성 가능</text>
  <text x="404" y="512" font-size="10" font-weight="700" fill="#1d4ed8">목적: 읽기 성능 확장 (승격 시 DR 활용)</text>

  <rect x="730" y="416" width="324" height="106" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="746" y="438" font-size="12" font-weight="800" fill="#5b21b6">Aurora Global DB &amp; Aurora DSQL</text>
  <text x="746" y="458" font-size="10.5" fill="#1e293b">• 3 AZ 6중 스토리지 자동 확장 (최대 128 TiB)</text>
  <text x="746" y="476" font-size="10.5" fill="#1e293b">• Global DB: 스토리지 레벨 &lt;1초 리전 복제</text>
  <text x="746" y="494" font-size="10.5" fill="#1e293b">• DSQL(2025 GA): Active-Active 99.999% SLA</text>
  <text x="746" y="512" font-size="10" font-weight="700" fill="#6d28d9">목적: 초저지연 글로벌 DR &amp; 무중단 확장</text>
"""
    return wrap_svg(1100, 565, "FIGURE 04 · HIGH AVAILABILITY & DISASTER RECOVERY",
                    "Multi-AZ 고가용성 & AWS 4대 재해 복구(DR) RTO/RPO 아키텍처",
                    "Backup & Restore → Pilot Light → Warm Standby → Multi-Site Active-Active 및 RDS/Aurora 비교", body)

def svg_05():
    body = """
  <!-- Producers -->
  <rect x="28" y="114" width="170" height="390" rx="10" fill="#f1f5f9" stroke="#94a3b8" stroke-width="1.5"/>
  <text x="113" y="138" text-anchor="middle" font-size="12" font-weight="800" fill="#1e293b">📤 이벤트 생산자</text>
  <rect x="44" y="156" width="138" height="58" rx="8" fill="#2563eb"/>
  <text x="113" y="181" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">API Gateway / ALB</text>
  <text x="113" y="198" text-anchor="middle" font-size="9.5" fill="#dbeafe">주문 · AI 요청 수신</text>

  <rect x="44" y="236" width="138" height="58" rx="8" fill="#059669"/>
  <text x="113" y="261" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">S3 Event / DynamoDB</text>
  <text x="113" y="278" text-anchor="middle" font-size="9.5" fill="#d1fae5">파일 업로드 · Streams</text>

  <rect x="44" y="316" width="138" height="58" rx="8" fill="#7c3aed"/>
  <text x="113" y="341" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">AWS Services / SaaS</text>
  <text x="113" y="358" text-anchor="middle" font-size="9.5" fill="#ede9fe">GuardDuty · Stripe 등</text>

  <rect x="44" y="396" width="138" height="90" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
  <text x="113" y="420" text-anchor="middle" font-size="11" font-weight="800" fill="#dc2626">강결합(Tight) 위험</text>
  <text x="113" y="438" text-anchor="middle" font-size="9.5" fill="#475569">하위 DB 장애 시</text>
  <text x="113" y="454" text-anchor="middle" font-size="9.5" fill="#475569">전체 연쇄 장애(Cascade)</text>
  <text x="113" y="472" text-anchor="middle" font-size="9.5" font-weight="700" fill="#059669">→ 큐/버스로 완충!</text>

  <!-- Decoupling Core -->
  <rect x="234" y="114" width="490" height="390" rx="12" fill="#ffffff" stroke="#ea580c" stroke-width="2" filter="url(#shadow)"/>
  <rect x="234" y="114" width="490" height="32" rx="12" fill="#ea580c"/>
  <rect x="234" y="136" width="490" height="10" fill="#ea580c"/>
  <text x="252" y="135" font-size="12.5" font-weight="800" fill="#fff">🔀 비동기 디커플링 &amp; 오케스트레이션 4대 핵심 엔진</text>

  <!-- SQS -->
  <rect x="252" y="160" width="220" height="145" rx="8" fill="#fff7ed" stroke="#fb923c" stroke-width="1.5"/>
  <text x="266" y="182" font-size="12.5" font-weight="800" fill="#9a3412">1. Amazon SQS (Pull 큐)</text>
  <text x="266" y="202" font-size="10.2" fill="#334155">• Standard: 무제한 TPS, 최소 1회</text>
  <text x="266" y="219" font-size="10.2" fill="#334155">• FIFO: 엄격한 순서 + 정확히 1회</text>
  <text x="266" y="236" font-size="10.2" fill="#334155">• Visibility Timeout: 중복 처리 방지</text>
  <text x="266" y="253" font-size="10.2" fill="#334155">• Long Polling(20s): 빈 요청 절감</text>
  <text x="266" y="272" font-size="10.2" font-weight="700" fill="#dc2626">• DLQ(Dead-Letter Queue): 독성 메시지 격리</text>
  <text x="266" y="292" font-size="9.5" font-weight="700" fill="#ea580c">용도: 트래픽 스파이크 완충 · 워커 분산</text>

  <!-- SNS -->
  <rect x="488" y="160" width="218" height="145" rx="8" fill="#fdf2f8" stroke="#f472b6" stroke-width="1.5"/>
  <text x="502" y="182" font-size="12.5" font-weight="800" fill="#9d174d">2. Amazon SNS (Push Pub/Sub)</text>
  <text x="502" y="202" font-size="10.2" fill="#334155">• 1:N 브로드캐스트 (Fan-Out)</text>
  <text x="502" y="219" font-size="10.2" fill="#334155">• 구독자: SQS, Lambda, Email, SMS</text>
  <text x="502" y="236" font-size="10.2" fill="#334155">• Message Filtering으로 선택 전달</text>
  <text x="502" y="258" font-size="10.2" font-weight="700" fill="#be185d">★ SNS + 다수 SQS Fan-Out 패턴:</text>
  <text x="502" y="276" font-size="10" fill="#334155">주문 1건 → 결제·재고·알림 큐로</text>
  <text x="502" y="292" font-size="10" fill="#334155">완벽히 독립된 병렬 처리 보장</text>

  <!-- EventBridge -->
  <rect x="252" y="320" width="220" height="166" rx="8" fill="#f5f3ff" stroke="#a78bfa" stroke-width="1.5"/>
  <text x="266" y="342" font-size="12.5" font-weight="800" fill="#5b21b6">3. Amazon EventBridge</text>
  <text x="266" y="362" font-size="10.2" fill="#334155">• 서버리스 중앙 이벤트 버스</text>
  <text x="266" y="379" font-size="10.2" fill="#334155">• JSON 콘텐츠 기반 정교한 룰 라우팅</text>
  <text x="266" y="396" font-size="10.2" fill="#334155">• AWS 서비스 + 파트너 SaaS 연동</text>
  <text x="266" y="413" font-size="10.2" fill="#334155">• Archive &amp; Replay(과거 이벤트 재실행)</text>
  <text x="266" y="430" font-size="10.2" fill="#334155">• Schema Registry + Cron Scheduler</text>
  <text x="266" y="452" font-size="9.5" font-weight="700" fill="#6d28d9">용도: 마이크로서비스 이벤트 라우팅</text>
  <text x="266" y="470" font-size="9.5" font-weight="700" fill="#6d28d9">및 보안 이상 탐지 자동 대응</text>

  <!-- Step Functions -->
  <rect x="488" y="320" width="218" height="166" rx="8" fill="#ecfdf5" stroke="#34d399" stroke-width="1.5"/>
  <text x="502" y="342" font-size="12.5" font-weight="800" fill="#065f46">4. AWS Step Functions</text>
  <text x="502" y="362" font-size="10.2" fill="#334155">• 상태 머신(ASL) 시각적 워크플로</text>
  <text x="502" y="379" font-size="10.2" fill="#334155">• Standard: 최대 1년, 정확히 1회</text>
  <text x="502" y="396" font-size="10.2" fill="#334155">• Express: 최대 5분, 초고속 대량</text>
  <text x="502" y="413" font-size="10.2" fill="#334155">• 자동 Retry / Catch / 보상 트랜잭션</text>
  <text x="502" y="430" font-size="10.2" fill="#334155">• Human Approval(사람 승인 대기)</text>
  <text x="502" y="452" font-size="9.5" font-weight="700" fill="#047857">용도: AI 에이전트 멀티스텝 오케스트레이션</text>
  <text x="502" y="470" font-size="9.5" font-weight="700" fill="#047857">· 15분 초과 Lambda 작업 분할</text>

  <!-- Consumers -->
  <rect x="760" y="114" width="312" height="390" rx="10" fill="#f8fafc" stroke="#334155" stroke-width="1.5"/>
  <text x="916" y="138" text-anchor="middle" font-size="12" font-weight="800" fill="#0f172a">⚙️ 탄력적 소비자 (Consumers)</text>

  <rect x="780" y="158" width="272" height="72" rx="8" fill="#0f172a"/>
  <text x="916" y="182" text-anchor="middle" font-size="12" font-weight="800" fill="#38bdf8">AWS Lambda (Event Source Mapping)</text>
  <text x="916" y="201" text-anchor="middle" font-size="10" fill="#e2e8f0">SQS 배치 폴링 · 자동 동시성 스케일링</text>
  <text x="916" y="217" text-anchor="middle" font-size="9.5" fill="#94a3b8">최대 15분 · 10GB RAM · SnapStart</text>

  <rect x="780" y="248" width="272" height="72" rx="8" fill="#1d4ed8"/>
  <text x="916" y="272" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">ECS Fargate / EC2 ASG Workers</text>
  <text x="916" y="291" text-anchor="middle" font-size="10" fill="#dbeafe">SQS Backlog-per-Instance 지표 기반 확장</text>
  <text x="916" y="307" text-anchor="middle" font-size="9.5" fill="#bfdbfe">장시간 영상/LLM 배치 처리 (Spot 90%↓)</text>

  <rect x="780" y="338" width="272" height="72" rx="8" fill="#0d9488"/>
  <text x="916" y="362" text-anchor="middle" font-size="12" font-weight="800" fill="#fff">Kinesis Data Streams / Firehose</text>
  <text x="916" y="381" text-anchor="middle" font-size="10" fill="#ccfbf1">실시간 스트리밍 수집 → S3 / Redshift</text>
  <text x="916" y="397" text-anchor="middle" font-size="9.5" fill="#99f6e4">Kafka 호환 필요 시 Amazon MSK 선택</text>

  <rect x="780" y="426" width="272" height="62" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="916" y="449" text-anchor="middle" font-size="11.5" font-weight="800" fill="#b91c1c">Dead-Letter Queue (DLQ) 모니터링</text>
  <text x="916" y="468" text-anchor="middle" font-size="10" fill="#7f1d1d">CloudWatch Alarm → Slack/PagerDuty 경보</text>
  <text x="916" y="482" text-anchor="middle" font-size="9.5" fill="#991b1b">장애 원인 수정 후 DLQ Redrive 재처리</text>

  <line x1="198" y1="265" x2="230" y2="265" stroke="#ea580c" stroke-width="2.5" marker-end="url(#arrowOrange)"/>
  <line x1="724" y1="265" x2="756" y2="265" stroke="#ea580c" stroke-width="2.5" marker-end="url(#arrowOrange)"/>
"""
    return wrap_svg(1100, 540, "FIGURE 05 · LOOSE COUPLING & EVENT-DRIVEN",
                    "비동기 디커플링 & 이벤트 드리븐 아키텍처 (SQS · SNS · EventBridge · Step Functions)",
                    "연쇄 장애 방지, SNS+SQS Fan-Out 패턴, 상태 머신 오케스트레이션 및 DLQ 복구 설계", body)

def svg_06():
    body = """
  <!-- Top: Compute Matrix -->
  <rect x="28" y="98" width="1044" height="196" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="98" width="1044" height="30" rx="12" fill="#2563eb"/>
  <rect x="28" y="118" width="1044" height="10" fill="#2563eb"/>
  <text x="44" y="118" font-size="12" font-weight="800" fill="#fff">⚡ 1. 고성능 컴퓨트 선택 매트릭스 (제어권 vs 운영 오버헤드)</text>

  <rect x="46" y="142" width="242" height="136" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="164" font-size="12" font-weight="800" fill="#1d4ed8">Amazon EC2 (IaaS)</text>
  <text x="60" y="184" font-size="10.2" fill="#334155">• OS/커널/GPU(P5/Trn2/Inf2) 완전 제어</text>
  <text x="60" y="201" font-size="10.2" fill="#334155">• Placement Group(Cluster: 초저지연)</text>
  <text x="60" y="218" font-size="10.2" fill="#334155">• Auto Scaling(Target/Predictive)</text>
  <text x="60" y="238" font-size="10" font-weight="700" fill="#1d4ed8">적합: 레거시, 특수 GPU/HPC, BYOL</text>
  <text x="60" y="256" font-size="9.5" fill="#64748b">Graviton4(M8g/R8g)로 가성비 30%+↑</text>

  <rect x="302" y="142" width="242" height="136" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="316" y="164" font-size="12" font-weight="800" fill="#0f766e">ECS + AWS Fargate</text>
  <text x="316" y="184" font-size="10.2" fill="#334155">• AWS 네이티브 컨테이너 오케스트레이션</text>
  <text x="316" y="201" font-size="10.2" fill="#334155">• Fargate: 서버/노드 패치 관리 0</text>
  <text x="316" y="218" font-size="10.2" fill="#334155">• 컨트롤 플레인 비용 $0 · IAM 직결</text>
  <text x="316" y="238" font-size="10" font-weight="700" fill="#0f766e">적합: K8s 전문팀 없는 AWS 중심 SaaS</text>
  <text x="316" y="256" font-size="9.5" fill="#64748b">Fargate Spot으로 배치 비용 70%↓</text>

  <rect x="558" y="142" width="242" height="136" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="572" y="164" font-size="12" font-weight="800" fill="#5b21b6">Amazon EKS (Managed K8s)</text>
  <text x="572" y="184" font-size="10.2" fill="#334155">• 표준 CNCF 쿠버네티스 완전 호환</text>
  <text x="572" y="201" font-size="10.2" fill="#334155">• Karpenter 초고속 노드 오토스케일링</text>
  <text x="572" y="218" font-size="10.2" fill="#334155">• Helm/Argo CD/vLLM/Ray 생태계</text>
  <text x="572" y="238" font-size="10" font-weight="700" fill="#5b21b6">적합: 멀티클라우드 · 대규모 AI 서빙</text>
  <text x="572" y="256" font-size="9.5" fill="#64748b">컨트롤 플레인 클러스터당 $0.10/시간</text>

  <rect x="814" y="142" width="240" height="136" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="828" y="164" font-size="12" font-weight="800" fill="#c2410c">AWS Lambda (Serverless)</text>
  <text x="828" y="184" font-size="10.2" fill="#334155">• 호출/실행 ms 단위 과금 (유휴 $0)</text>
  <text x="828" y="201" font-size="10.2" fill="#334155">• 제한: 최대 15분 · 10GB RAM · 6MB</text>
  <text x="828" y="218" font-size="10.2" fill="#334155">• SnapStart(무료) / Provisioned Conc.</text>
  <text x="828" y="238" font-size="10" font-weight="700" fill="#c2410c">적합: 이벤트 기반 API · ETL 트리거</text>
  <text x="828" y="256" font-size="9.5" fill="#64748b">1,769MB 메모리 = 정확히 1 vCPU</text>

  <!-- Bottom: Storage Decision Tree -->
  <rect x="28" y="310" width="1044" height="248" rx="12" fill="#ffffff" stroke="#0d9488" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="310" width="1044" height="30" rx="12" fill="#0d9488"/>
  <rect x="28" y="330" width="1044" height="10" fill="#0d9488"/>
  <text x="44" y="330" font-size="12" font-weight="800" fill="#fff">💾 2. 스토리지 3대 패러다임 선택 가이드 (Object vs Block vs File)</text>

  <!-- Object S3 -->
  <rect x="46" y="354" width="330" height="188" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="62" y="376" font-size="12.5" font-weight="800" fill="#0f766e">📦 객체 스토리지: Amazon S3 (11 9's)</text>
  <text x="62" y="396" font-size="10.2" font-weight="700" fill="#0d9488">• Express One Zone: 한 자릿수 ms (AI/ML 학습)</text>
  <text x="62" y="414" font-size="10.2" fill="#334155">• Standard: 빈번한 접근 (3+ AZ)</text>
  <text x="62" y="432" font-size="10.2" fill="#334155">• Intelligent-Tiering: 패턴 미지수 자동 티어링</text>
  <text x="62" y="450" font-size="10.2" fill="#334155">• Standard-IA / One Zone-IA: 최소 30일 보관</text>
  <text x="62" y="468" font-size="10.2" fill="#334155">• Glacier Instant: 아카이브 + ms 즉시 조회 (90일)</text>
  <text x="62" y="486" font-size="10.2" fill="#334155">• Glacier Flexible(분~시간) / Deep Archive(180일)</text>
  <text x="62" y="510" font-size="9.5" font-weight="700" fill="#047857">★ Lifecycle 정책으로 Hot → Cold 자동 전환 필수</text>

  <!-- Block EBS -->
  <rect x="392" y="354" width="322" height="188" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="408" y="376" font-size="12.5" font-weight="800" fill="#1d4ed8">🧱 블록 스토리지: EBS &amp; Instance Store</text>
  <text x="408" y="396" font-size="10.2" font-weight="700" fill="#2563eb">• gp3 (기본 권장): 용량·IOPS(16K)·대역폭 분리</text>
  <text x="408" y="414" font-size="10.2" fill="#334155">• io2 Block Express: 최대 256,000 IOPS · &lt;1ms</text>
  <text x="408" y="432" font-size="10.2" fill="#334155">  (동일 AZ Nitro 인스턴스 Multi-Attach 지원)</text>
  <text x="408" y="450" font-size="10.2" fill="#334155">• st1 / sc1 (HDD): 순차 대용량(Kafka/로그), 부팅불가</text>
  <text x="408" y="468" font-size="10.2" fill="#dc2626">• Instance Store: 초고속 로컬 NVMe (중지 시 소실!)</text>
  <text x="408" y="492" font-size="10" fill="#475569">※ EBS는 단일 AZ 종속 → 타 AZ 이동 시</text>
  <text x="408" y="510" font-size="10" font-weight="700" fill="#1d4ed8">   S3 Snapshot 생성 후 대상 AZ에서 복원</text>

  <!-- File EFS & FSx -->
  <rect x="730" y="354" width="324" height="188" rx="8" fill="#fefce8" stroke="#fde047"/>
  <text x="746" y="376" font-size="12.5" font-weight="800" fill="#a16207">🗂️ 공유 파일 시스템: EFS vs FSx 패밀리</text>
  <text x="746" y="396" font-size="10.2" font-weight="700" fill="#854d0e">• Amazon EFS: Linux NFS · Multi-AZ 서버리스</text>
  <text x="746" y="414" font-size="10.2" fill="#334155">  수천 EC2/Fargate/Lambda 동시 마운트</text>
  <text x="746" y="434" font-size="10.2" font-weight="700" fill="#ea580c">• FSx for Lustre: AI/ML 학습 · HPC 전용</text>
  <text x="746" y="452" font-size="10.2" fill="#334155">  수백 GB/s 처리량 · S3 양방향 네이티브 연동</text>
  <text x="746" y="472" font-size="10.2" fill="#334155">• FSx for Windows: SMB · Active Directory · NTFS</text>
  <text x="746" y="490" font-size="10.2" fill="#334155">• FSx for NetApp ONTAP: NFS+SMB+iSCSI 멀티</text>
  <text x="746" y="512" font-size="9.5" font-weight="700" fill="#a16207">★ 공유 POSIX = EFS / 초고속 ML = FSx Lustre</text>
"""
    return wrap_svg(1100, 585, "FIGURE 06 · COMPUTE & STORAGE PERFORMANCE",
                    "고성능 컴퓨트(EC2 · ECS · EKS · Lambda) & 스토리지(S3 · EBS · EFS · FSx) 설계 매트릭스",
                    "워크로드 특성별 최적 컴퓨트 선택 기준과 S3 8대 클래스·EBS·FSx Lustre 성능/비용 비교", body)

def svg_07():
    body = """
  <!-- User & App Entry -->
  <rect x="28" y="114" width="180" height="390" rx="10" fill="#eff6ff" stroke="#93c5fd" stroke-width="1.5"/>
  <text x="118" y="138" text-anchor="middle" font-size="12" font-weight="800" fill="#1e40af">👤 사용자 &amp; AI 앱</text>
  <rect x="44" y="158" width="148" height="64" rx="8" fill="#1d4ed8"/>
  <text x="118" y="184" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">CloudFront + WAF</text>
  <text x="118" y="203" text-anchor="middle" font-size="9.5" fill="#dbeafe">API Gateway / Cognito</text>

  <rect x="44" y="246" width="148" height="72" rx="8" fill="#0f766e"/>
  <text x="118" y="272" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">ElastiCache Valkey</text>
  <text x="118" y="290" text-anchor="middle" font-size="9.5" fill="#ccfbf1">시맨틱 캐시 + 대화 세션</text>
  <text x="118" y="305" text-anchor="middle" font-size="9.5" fill="#99f6e4">반복 LLM 토큰 비용 60%↓</text>

  <rect x="44" y="342" width="148" height="140" rx="8" fill="#ffffff" stroke="#cbd5e1"/>
  <text x="118" y="366" text-anchor="middle" font-size="11" font-weight="800" fill="#0f172a">AI PM 핵심 지표</text>
  <text x="56" y="390" font-size="10" fill="#334155">• TTFT (첫 토큰 지연)</text>
  <text x="56" y="410" font-size="10" fill="#334155">• 비용 / 1K 요청</text>
  <text x="56" y="430" font-size="10" fill="#334155">• 환각률 &amp; 근거성</text>
  <text x="56" y="450" font-size="10" fill="#334155">• 테넌트 데이터 격리</text>
  <text x="56" y="470" font-size="10" font-weight="700" fill="#dc2626">• PII/프롬프트 차단</text>

  <!-- Center: Amazon Bedrock Control Plane -->
  <rect x="242" y="114" width="460" height="390" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <rect x="242" y="114" width="460" height="32" rx="12" fill="#7c3aed"/>
  <rect x="242" y="136" width="460" height="10" fill="#7c3aed"/>
  <text x="260" y="135" font-size="12.5" font-weight="800" fill="#fff">🧠 Amazon Bedrock — 엔터프라이즈 Agentic RAG 플랫폼</text>

  <!-- Guardrails -->
  <rect x="262" y="162" width="420" height="58" rx="8" fill="#fef2f2" stroke="#f87171" stroke-width="1.5"/>
  <text x="278" y="184" font-size="12" font-weight="800" fill="#b91c1c">🛡️ Bedrock Guardrails (입·출력 안전 필터)</text>
  <text x="278" y="204" font-size="10.2" fill="#7f1d1d">PII 자동 마스킹 · 프롬프트 인젝션 차단 · 금지 주제 필터 · 환각(Contextual Grounding) 검증</text>

  <!-- Agents + Knowledge Bases -->
  <rect x="262" y="236" width="202" height="122" rx="8" fill="#f5f3ff" stroke="#a78bfa"/>
  <text x="276" y="258" font-size="12" font-weight="800" fill="#5b21b6">🤖 Bedrock Agents</text>
  <text x="276" y="278" font-size="10.2" fill="#334155">• 다단계 추론(ReAct)</text>
  <text x="276" y="296" font-size="10.2" fill="#334155">• Lambda Tool / API 호출</text>
  <text x="276" y="314" font-size="10.2" fill="#334155">• Actor-Scoped 메모리</text>
  <text x="276" y="332" font-size="10.2" fill="#334155">• 최소 권한 IAM 역할 격리</text>
  <text x="276" y="349" font-size="9.5" font-weight="700" fill="#6d28d9">복잡 워크플로: Step Functions</text>

  <rect x="480" y="236" width="202" height="122" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="494" y="258" font-size="12" font-weight="800" fill="#065f46">📚 Knowledge Bases</text>
  <text x="494" y="278" font-size="10.2" fill="#334155">• 관리형 청킹 &amp; 임베딩</text>
  <text x="494" y="296" font-size="10.2" fill="#334155">• 메타데이터 필터링 (ACL)</text>
  <text x="494" y="314" font-size="10.2" fill="#334155">• 하이브리드(벡터+키워드) 검색</text>
  <text x="494" y="332" font-size="10.2" fill="#334155">• 출처(Citation) 자동 반환</text>
  <text x="494" y="349" font-size="9.5" font-weight="700" fill="#047857">테넌트별 데이터 격리 필수</text>

  <!-- Foundation Models -->
  <rect x="262" y="374" width="420" height="112" rx="8" fill="#0f172a"/>
  <text x="280" y="398" font-size="12" font-weight="800" fill="#fbbf24">⚡ Foundation Models &amp; 추론 과금 전략 (VPC PrivateLink 호출)</text>
  <text x="280" y="420" font-size="10.5" fill="#e2e8f0">• On-Demand: 입력/출력 토큰 종량제 (초기 MVP · 변동 트래픽 최적)</text>
  <text x="280" y="440" font-size="10.5" fill="#e2e8f0">• Provisioned Throughput: 전용 모델 유닛 예약 (고정 대량 트래픽 · 파인튜닝 모델)</text>
  <text x="280" y="460" font-size="10.5" fill="#38bdf8">• 프라이버시 보장: 고객 프롬프트는 기반 모델 재학습에 사용되지 않음 · KMS 암호화</text>

  <!-- Right: Data, Vector & Custom ML Training -->
  <rect x="734" y="114" width="338" height="390" rx="12" fill="#ffffff" stroke="#0d9488" stroke-width="2" filter="url(#shadow)"/>
  <rect x="734" y="114" width="338" height="32" rx="12" fill="#0d9488"/>
  <rect x="734" y="136" width="338" height="10" fill="#0d9488"/>
  <text x="750" y="135" font-size="12" font-weight="800" fill="#fff">🗄️ 벡터 DB · 데이터 레이크 · 커스텀 학습</text>

  <rect x="752" y="162" width="302" height="90" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="766" y="184" font-size="12" font-weight="800" fill="#0f766e">🔍 Vector Stores (RAG 검색 엔진)</text>
  <text x="766" y="204" font-size="10.2" fill="#334155">• Aurora PostgreSQL (pgvector): 기존 RDB 통합</text>
  <text x="766" y="222" font-size="10.2" fill="#334155">• OpenSearch Serverless: 대규모 하이브리드 검색</text>
  <text x="766" y="240" font-size="10" font-weight="700" fill="#0d9488">• KMS 암호화 + VPC PrivateLink 비공개 통신</text>

  <rect x="752" y="266" width="302" height="106" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="766" y="288" font-size="12" font-weight="800" fill="#c2410c">🏋️ 커스텀 모델 학습 (SageMaker Unified Studio)</text>
  <text x="766" y="308" font-size="10.2" fill="#334155">• 데이터: S3 Express One Zone / FSx for Lustre</text>
  <text x="766" y="326" font-size="10.2" fill="#334155">• 학습 가속기: AWS Trainium(Trn2) / NVIDIA GPU</text>
  <text x="766" y="344" font-size="10.2" fill="#334155">• 추론 가속기: AWS Inferentia(Inf2) 저비용 추론</text>
  <text x="766" y="362" font-size="10" font-weight="700" fill="#ea580c">★ Managed Spot Training + S3 체크포인트 (최대 90%↓)</text>

  <rect x="752" y="386" width="302" height="100" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="766" y="408" font-size="12" font-weight="800" fill="#1e293b">📊 AI 데이터 거버넌스 &amp; 관측성</text>
  <text x="766" y="428" font-size="10.2" fill="#334155">• AWS Glue + Lake Formation: 행/열 단위 접근 제어</text>
  <text x="766" y="446" font-size="10.2" fill="#334155">• CloudWatch + Bedrock Model Invocation Logs</text>
  <text x="766" y="464" font-size="10.2" fill="#334155">• IAM Identity Center로 개발자 권한 중앙 통제</text>

  <line x1="208" y1="190" x2="238" y2="190" stroke="#475569" stroke-width="2" marker-end="url(#arrow)"/>
  <line x1="702" y1="295" x2="730" y2="220" stroke="#0d9488" stroke-width="2" marker-end="url(#arrowGreen)"/>
"""
    return wrap_svg(1100, 540, "FIGURE 07 · ENTERPRISE GENAI & ML ARCHITECTURE",
                    "엔터프라이즈 생성형 AI · Agentic RAG & 커스텀 ML 파이프라인 on AWS",
                    "Amazon Bedrock(Guardrails · Knowledge Bases · Agents) + Valkey 시맨틱 캐시 + FSx Lustre/Trainium", body)

def svg_08():
    body = """
  <!-- Trap 1: NAT Gateway -->
  <rect x="28" y="102" width="512" height="202" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="512" height="32" rx="12" fill="#dc2626"/>
  <rect x="28" y="124" width="512" height="10" fill="#dc2626"/>
  <text x="44" y="123" font-size="12" font-weight="800" fill="#fff">🚨 FinOps 함정 #1: NAT Gateway 데이터 처리비 ($0.045/GB) 폭탄</text>

  <rect x="46" y="148" width="228" height="140" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="60" y="170" font-size="11.5" font-weight="800" fill="#991b1b">❌ 안티패턴 (월 수천 달러 누수)</text>
  <text x="60" y="192" font-size="10.2" fill="#334155">Private EC2/EKS → NAT GW → S3</text>
  <text x="60" y="212" font-size="10.2" fill="#7f1d1d">• NAT 시간당 $0.045 (~$32.85/월)</text>
  <text x="60" y="230" font-size="10.2" font-weight="700" fill="#dc2626">• 데이터 처리비 $0.045 / GB</text>
  <text x="60" y="248" font-size="10.2" fill="#7f1d1d">• AI 데이터셋 100TB 조회 시:</text>
  <text x="60" y="268" font-size="12" font-weight="800" fill="#dc2626">  → NAT 처리비만 $4,500/월!</text>

  <rect x="290" y="148" width="234" height="140" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="304" y="170" font-size="11.5" font-weight="800" fill="#065f46">✅ 정석 해법 (비용 $0.00!)</text>
  <text x="304" y="192" font-size="10.2" fill="#334155">Private Subnet → Gateway EP → S3</text>
  <text x="304" y="212" font-size="10.2" fill="#065f46">• S3 / DynamoDB Gateway Endpoint</text>
  <text x="304" y="230" font-size="10.2" font-weight="700" fill="#059669">• 시간당 $0.00 · 데이터 처리 $0.00</text>
  <text x="304" y="248" font-size="10.2" fill="#065f46">• AWS 백본 사설 통신 (보안 강화)</text>
  <text x="304" y="268" font-size="12" font-weight="800" fill="#059669">  → 100TB 조회 비용 $0 절감!</text>

  <!-- Trap 2: Egress & Cross-AZ -->
  <rect x="556" y="102" width="516" height="202" rx="12" fill="#ffffff" stroke="#d97706" stroke-width="2" filter="url(#shadow)"/>
  <rect x="556" y="102" width="516" height="32" rx="12" fill="#d97706"/>
  <rect x="556" y="124" width="516" height="10" fill="#d97706"/>
  <text x="572" y="123" font-size="12" font-weight="800" fill="#fff">🚨 FinOps 함정 #2: Cross-AZ 전송비 &amp; 인터넷 Egress 과금</text>

  <rect x="574" y="148" width="234" height="140" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="588" y="170" font-size="11.5" font-weight="800" fill="#92400e">🔁 Cross-AZ ($0.01/GB 양방향)</text>
  <text x="588" y="192" font-size="10.2" fill="#334155">• 왕복 시 $0.02/GB 누적 과금</text>
  <text x="588" y="210" font-size="10.2" fill="#334155">• 단일 AZ NAT GW 공유 시 발생</text>
  <text x="588" y="228" font-size="10.2" fill="#334155">• 마이크로서비스/Kafka AZ 간 채팅</text>
  <text x="588" y="250" font-size="10" font-weight="700" fill="#b45309">해법: AZ별 NAT GW 배치 +</text>
  <text x="588" y="268" font-size="10" font-weight="700" fill="#b45309">AZ-Aware Routing(동일 AZ 우선)</text>

  <rect x="822" y="148" width="232" height="140" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="836" y="170" font-size="11.5" font-weight="800" fill="#1e40af">🌐 S3 직접 Egress vs CloudFront</text>
  <text x="836" y="192" font-size="10.2" fill="#334155">• S3 직접 인터넷 전송: $0.09/GB</text>
  <text x="836" y="210" font-size="10.2" fill="#1d4ed8">• CloudFront 전송: ~$0.085/GB</text>
  <text x="836" y="228" font-size="10.2" font-weight="700" fill="#059669">• S3 → CloudFront 오리진 전송 $0!</text>
  <text x="836" y="246" font-size="10.2" fill="#334155">• 매월 1TB 상시 무료 티어 제공</text>
  <text x="836" y="268" font-size="10" font-weight="700" fill="#1d4ed8">해법: 캐시 + 속도↑ + 비용↓ 동시 달성</text>

  <!-- Bottom: Compute Commitment & FinOps Governance -->
  <rect x="28" y="322" width="1044" height="222" rx="12" fill="#ffffff" stroke="#0f172a" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="322" width="1044" height="32" rx="12" fill="#0f172a"/>
  <rect x="28" y="344" width="1044" height="10" fill="#0f172a"/>
  <text x="44" y="343" font-size="12" font-weight="800" fill="#fff">💰 3. 컴퓨트 약정 최적화(Savings Plans · Spot · Graviton4) &amp; AWS FinOps 4대 도구</text>

  <rect x="46" y="368" width="490" height="158" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="62" y="390" font-size="12" font-weight="800" fill="#0f172a">📉 컴퓨트 비용 계층화 전략 (Blending Strategy)</text>
  <rect x="62" y="404" width="458" height="24" rx="5" fill="#dc2626"/>
  <text x="74" y="420" font-size="10.5" font-weight="700" fill="#fff">On-Demand (정가 100%) — 예측 불가 단기 스파이크만 최소한 사용</text>
  <rect x="62" y="434" width="458" height="24" rx="5" fill="#2563eb"/>
  <text x="74" y="450" font-size="10.5" font-weight="700" fill="#fff">Compute Savings Plans (최대 66%↓) — EC2 · Fargate · Lambda 자동 적용</text>
  <rect x="62" y="464" width="458" height="24" rx="5" fill="#0d9488"/>
  <text x="74" y="480" font-size="10.5" font-weight="700" fill="#fff">EC2 Instance SP / Standard RI (최대 72%↓) — 고정 상시 베이스라인 워크로드</text>
  <rect x="62" y="494" width="458" height="24" rx="5" fill="#059669"/>
  <text x="74" y="510" font-size="10.5" font-weight="700" fill="#fff">Spot Instances (최대 90%↓) + Graviton4 — 배치 · CI/CD · 체크포인트 ML 학습</text>

  <rect x="556" y="368" width="498" height="158" rx="8" fill="#f0fdf4" stroke="#86efac"/>
  <text x="572" y="390" font-size="12" font-weight="800" fill="#166534">📊 AWS FinOps 4대 핵심 거버넌스 도구</text>
  <text x="572" y="414" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0f766e">1. Cost Explorer:</tspan> 13개월 추세 분석 · 미래 비용 예측 · SP/RI 구매 추천</text>
  <text x="572" y="438" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#dc2626">2. AWS Budgets:</tspan> 예산 임계치 알림(SNS) + 초과 시 자동 조치(Budget Actions)</text>
  <text x="572" y="462" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#2563eb">3. Compute Optimizer:</tspan> ML 기반 EC2/EBS/Lambda/Fargate/RDS 적정 크기(Right-Sizing)</text>
  <text x="572" y="486" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#7c3aed">4. Cost &amp; Usage Reports (CUR):</tspan> 시간·태그별 초정밀 청구서 → S3 + Athena 분석</text>
  <text x="572" y="512" font-size="10" font-weight="700" fill="#15803d">★ 비용 귀속(Cost Allocation Tags): 팀·서비스·AI 모델별 단가(Unit Economics) 추적 필수</text>
"""
    return wrap_svg(1100, 570, "FIGURE 08 · CLOUD FINOPS & COST OPTIMIZATION",
                    "클라우드 FinOps 핵심 비용 함정 해부도 & AWS 비용 거버넌스 전략",
                    "NAT Gateway $0.045/GB 트랩 · Cross-AZ · CloudFront Egress · Savings Plans/Spot · Cost Tools", body)

FILES = {
    "01_aws_well_architected_pillars.svg": svg_01,
    "02_zero_trust_vpc_networking.svg": svg_02,
    "03_iam_organizations_kms_security.svg": svg_03,
    "04_multi_az_dr_rto_rpo.svg": svg_04,
    "05_event_driven_decoupling.svg": svg_05,
    "06_compute_storage_decision_matrix.svg": svg_06,
    "07_genai_rag_bedrock_architecture.svg": svg_07,
    "08_cloud_finops_cost_traps.svg": svg_08,
}

def main():
    for fname, fn in FILES.items():
        xml_str = fn()
        ET.fromstring(xml_str)  # validate strict XML
        path = os.path.join(OUT_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(xml_str)
        print(f"OK {fname} ({len(xml_str):,} bytes)")

if __name__ == "__main__":
    main()
