#!/usr/bin/env python3
"""Generate 6 publication-grade bilingual SVG illustrations for /gcp-pca (Google Cloud PCA)."""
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
      <stop offset="100%" stop-color="#065f46"/>
    </linearGradient>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arrowGreen" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
    </marker>
    <filter id="shadow" x="-5%" y="-5%" width="110%" height="115%">
      <feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
  </defs>
  <style>
    text {{ font-family: {FONT}; }}
    .title {{ font-size: 20px; font-weight: 800; fill: #ffffff; }}
    .subtitle {{ font-size: 12px; font-weight: 500; fill: #a7f3d0; }}
    .badge {{ font-size: 11px; font-weight: 800; fill: #34d399; letter-spacing: 0.06em; }}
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
  <text x="28" y="{h - 14}" class="foot">study.askpapa.net/gcp-pca · Google Cloud Professional Cloud Architect (PCA) Reference</text>
</svg>
"""

def svg_01():
    secs = [
        ("Sec 1 · 25%", "아키텍처 설계·계획", "요구사항 · HA/DR · 마이그레이션", "#2563eb"),
        ("Sec 2 · 18%", "인프라 관리·AI 워크플로", "VPC · GKE · Vertex AI/Hypercomputer", "#059669"),
        ("Sec 3 · 18%", "보안 & 컴플라이언스", "IAM · VPC-SC · Model Armor · HIPAA", "#dc2626"),
        ("Sec 4 · 15%", "기술·비즈니스 최적화", "CI/CD · 카오스 · FinOps(CUD/Spot)", "#d97706"),
        ("Sec 5 · 12%", "구현 관리 & 자동화", "Apigee · Gemini Cloud Assist · gcloud", "#7c3aed"),
        ("Sec 6 · 12%", "운영 우수성 & 신뢰성", "Observability · SLO · 카나리 배포", "#0d9488"),
    ]
    s_svg = []
    for i, (pct, t, sub, col) in enumerate(secs):
        x = 28 + i * 176
        s_svg.append(f"""
  <rect x="{x}" y="114" width="166" height="128" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2" filter="url(#shadow)"/>
  <rect x="{x}" y="114" width="166" height="30" rx="10" fill="{col}"/>
  <rect x="{x}" y="134" width="166" height="10" fill="{col}"/>
  <text x="{x+83}" y="134" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">{pct}</text>
  <text x="{x+83}" y="166" text-anchor="middle" font-size="11.5" font-weight="800" fill="#0f172a">{t}</text>
  <text x="{x+83}" y="192" text-anchor="middle" font-size="9.5" fill="#475569">{sub.split(' · ')[0]}</text>
  <text x="{x+83}" y="209" text-anchor="middle" font-size="9.5" fill="#475569">{sub.split(' · ')[1]}</text>
  <text x="{x+83}" y="226" text-anchor="middle" font-size="9.5" font-weight="700" fill="{col}">{sub.split(' · ')[2]}</text>""")

    cases = [
        ("1. Altostrat Media (신규)", "미디어 현대화 · GKE 스트리밍 · 글로벌 CDN · Vertex AI 추천/분석", "#7c3aed", "#f5f3ff"),
        ("2. Cymbal Retail (신규)", "옴니채널 리테일 · 하이브리드 마이그레이션 · POS 동기화 · BigQuery 재고", "#0284c7", "#f0f9ff"),
        ("3. EHR Healthcare (유지)", "전자의무기록 · HIPAA 엄격 규제 · 멀티리전 DR · Cloud SQL/Spanner", "#dc2626", "#fef2f2"),
        ("4. KnightMotives Auto (신규)", "커넥티드카 텔레메트리 · 하이브리드 연결 · Pub/Sub+Dataflow+Bigtable · 예측 정비 AI", "#059669", "#ecfdf5"),
    ]
    c_svg = []
    for i, (name, desc, col, bg) in enumerate(cases):
        x = 28 + i * 264
        c_svg.append(f"""
  <rect x="{x}" y="294" width="252" height="150" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.8" filter="url(#shadow)"/>
  <text x="{x+14}" y="320" font-size="12" font-weight="800" fill="{col}">{name}</text>
  <text x="{x+14}" y="348" font-size="10.2" fill="#1e293b">• {desc.split(' · ')[0]}</text>
  <text x="{x+14}" y="370" font-size="10.2" fill="#1e293b">• {desc.split(' · ')[1]}</text>
  <text x="{x+14}" y="392" font-size="10.2" fill="#1e293b">• {desc.split(' · ')[2]}</text>
  <text x="{x+14}" y="414" font-size="10.2" font-weight="700" fill="{col}">• {desc.split(' · ')[3]}</text>""")

    body = f"""
  <text x="28" y="102" class="sec-hdr">🗺️ Google Cloud Professional Cloud Architect (PCA) 6대 공식 출제 영역 (50–60문항 · 120분 · $200)</text>
  {''.join(s_svg)}
  <text x="28" y="278" class="sec-hdr">📂 2025–2026 최신 공식 사례 연구 4종 (시험 문항의 20–30% 출제 · 분할 화면 제공)</text>
  {''.join(c_svg)}
  <rect x="28" y="462" width="1044" height="44" rx="8" fill="#0f172a"/>
  <text x="48" y="489" font-size="11" font-weight="700" fill="#34d399">💡 핵심 포인트: 구형 사례(Mountkirk/TerramEarth/HRL)가 교체되고 GenAI(Vertex AI · Model Armor · Gemini Cloud Assist) 비중이 대폭 확대됨</text>
"""
    return wrap_svg(1100, 535, "FIGURE 01 · GOOGLE CLOUD PCA ROADMAP",
                    "Google Cloud Professional Cloud Architect (PCA) 6대 영역 & 2026 공식 사례 연구 4종",
                    "엔터프라이즈 멀티클라우드 아키텍처 · Vertex AI · BigQuery · GKE 통합 커리큘럼 지도", body)

def svg_02():
    body = """
  <rect x="28" y="100" width="1044" height="150" rx="12" fill="#ffffff" stroke="#059669" stroke-width="2" filter="url(#shadow)"/>
  <text x="46" y="126" class="sec-hdr">🏛️ 1. GCP 리소스 계층 & 글로벌 VPC (AWS의 리전 VPC와 가장 큰 차별점!)</text>
  <rect x="46" y="142" width="466" height="90" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="62" y="164" font-size="11.5" font-weight="800" fill="#065f46">Resource Hierarchy (하향식 IAM 상속 + Org Policy 가드레일)</text>
  <text x="62" y="186" font-size="11" font-weight="700" fill="#0f172a">Organization → Folders (부서/환경) → Projects (과금·쿼터 경계) → Resources</text>
  <text x="62" y="210" font-size="10" fill="#334155">• IAM 정책은 하향식 Allow 상속 · Org Policy로 리전/외부IP 제약 강제</text>

  <rect x="530" y="142" width="524" height="90" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="546" y="164" font-size="11.5" font-weight="800" fill="#1d4ed8">Global VPC & Shared VPC (전 세계 단일 VPC)</text>
  <text x="546" y="186" font-size="10.4" fill="#334155">• GCP VPC는 <tspan font-weight="800" fill="#1d4ed8">글로벌 리소스</tspan> (서브넷만 리전 단위) → 리전 간 Peering 없이 내부 라우팅!</text>
  <text x="546" y="208" font-size="10.4" fill="#334155">• <tspan font-weight="800" fill="#059669">Shared VPC:</tspan> Host Project가 VPC·방화벽 중앙 소유, Service Project가 워크로드 부착</text>

  <rect x="28" y="268" width="514" height="236" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="268" width="514" height="32" rx="12" fill="#dc2626"/>
  <rect x="28" y="290" width="514" height="10" fill="#dc2626"/>
  <text x="44" y="289" font-size="12" font-weight="800" fill="#fff">🛡️ 2. 제로트러스트 보안 & 데이터 유출 차단</text>
  <text x="46" y="324" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#dc2626">• VPC Service Controls (VPC-SC):</tspan> BigQuery·GCS 등 관리형 API에 보안 경계</text>
  <text x="46" y="344" font-size="10.2" fill="#475569">  설정 → 자격 증명이 탈취되어도 외부 프로젝트로 데이터 반출(Exfiltration) 원천 차단!</text>
  <text x="46" y="370" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#2563eb">• Cloud Armor:</tspan> 글로벌 Anycast L7 WAF + DDoS 방어 (Global ALB 부착)</text>
  <text x="46" y="396" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#7c3aed">• Identity-Aware Proxy (IAP):</tspan> VPN 없이 Zero-Trust HTTPS/SSH 접근 통제</text>
  <text x="46" y="422" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#059669">• Workload Identity Federation:</tspan> AWS/GitHub/K8s에서 장기 JSON 키 없이 단기 인증</text>
  <text x="46" y="448" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#d97706">• Model Armor & Sensitive Data Protection:</tspan> LLM 프롬프트 인젝션·PII 탐지</text>
  <text x="46" y="476" font-size="10.2" font-weight="700" fill="#b91c1c">★ Cloud KMS (CMEK) + Binary Authorization(서명된 컨테이너만 GKE 배포)</text>

  <rect x="558" y="268" width="514" height="236" rx="12" fill="#ffffff" stroke="#0284c7" stroke-width="2" filter="url(#shadow)"/>
  <rect x="558" y="268" width="514" height="32" rx="12" fill="#0284c7"/>
  <rect x="558" y="290" width="514" height="10" fill="#0284c7"/>
  <text x="574" y="289" font-size="12" font-weight="800" fill="#fff">🌐 3. 글로벌 로드 밸런싱 & 하이브리드 연결</text>
  <text x="576" y="324" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0369a1">• Global External ALB:</tspan> 단일 글로벌 Anycast IP로 전 세계 리전 자동 페일오버</text>
  <text x="576" y="344" font-size="10.2" fill="#475569">  + Cloud CDN + Cloud Armor 네이티브 통합 (AWS Global Accelerator+ALB 결합 효과)</text>
  <text x="576" y="374" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#059669">• Dedicated Interconnect:</tspan> 10/100 Gbps 물리 코로케이션 직결 (초고속·최저지연)</text>
  <text x="576" y="400" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#7c3aed">• Partner Interconnect:</tspan> 코로케이션 없이 통신사 경유 50Mbps~50Gbps 연결</text>
  <text x="576" y="426" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#d97706">• HA VPN:</tspan> 공용 인터넷 기반 IPsec 암호화 이중 터널 (**99.99% SLA** 보장)</text>
  <text x="576" y="454" font-size="10.2" font-weight="700" fill="#0369a1">★ Cloud NAT: 퍼블릭 IP 없는 프라이빗 VM/GKE의 아웃바운드 인터넷 통신</text>
  <text x="576" y="476" font-size="10.2" font-weight="700" fill="#0f766e">★ Private Google Access: 내부 IP만으로 GCS/BigQuery/Vertex AI 사설 접근</text>
"""
    return wrap_svg(1100, 535, "FIGURE 02 · GCP GLOBAL VPC & ZERO-TRUST SECURITY",
                    "GCP 글로벌 VPC · Shared VPC · VPC Service Controls & 하이브리드 네트워킹",
                    "하향식 리소스 계층, 글로벌 Anycast ALB, VPC-SC 데이터 반출 차단, Interconnect vs HA VPN", body)

def svg_03():
    body = """
  <rect x="28" y="98" width="1044" height="176" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="98" width="1044" height="30" rx="12" fill="#2563eb"/>
  <rect x="28" y="118" width="1044" height="10" fill="#2563eb"/>
  <text x="44" y="118" font-size="12" font-weight="800" fill="#fff">⚡ 1. GCP 컴퓨트 선택 트리 (GCE · GKE Autopilot/Standard · Cloud Run · Cloud Run functions)</text>

  <rect x="46" y="140" width="242" height="120" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="162" font-size="12" font-weight="800" fill="#1d4ed8">Compute Engine (GCE)</text>
  <text x="60" y="182" font-size="10.2" fill="#334155">• 커스텀 vCPU/RAM 조합 자유</text>
  <text x="60" y="199" font-size="10.2" fill="#334155">• 기본 호스트 무중단 Live Migration</text>
  <text x="60" y="216" font-size="10.2" fill="#334155">• Managed Instance Group (MIG)</text>
  <text x="60" y="238" font-size="9.8" font-weight="700" fill="#1e40af">적합: 레거시 Lift&amp;Shift · 특수 OS</text>

  <rect x="302" y="140" width="242" height="120" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="316" y="162" font-size="12" font-weight="800" fill="#065f46">GKE Autopilot vs Standard</text>
  <text x="316" y="182" font-size="10.2" fill="#334155">• Autopilot: Google 노드 완전 관리</text>
  <text x="316" y="199" font-size="10.2" fill="#334155">  Pod 단위 과금 · 보안 기본 강화</text>
  <text x="316" y="216" font-size="10.2" fill="#334155">• Standard: 노드풀·커널 완전 제어</text>
  <text x="316" y="238" font-size="9.8" font-weight="700" fill="#047857">적합: MSA · 대규모 GPU/TPU AI</text>

  <rect x="558" y="140" width="242" height="120" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="572" y="162" font-size="12" font-weight="800" fill="#5b21b6">Cloud Run (서버리스 컨테이너)</text>
  <text x="572" y="182" font-size="10.2" fill="#334155">• 도커 컨테이너 → Scale-to-Zero</text>
  <text x="572" y="199" font-size="10.2" fill="#334155">• HTTP API · 이벤트 · GPU 지원</text>
  <text x="572" y="216" font-size="10.2" fill="#334155">• 클러스터 관리 0 · 빠른 배포</text>
  <text x="572" y="238" font-size="9.8" font-weight="700" fill="#6d28d9">적합: 상태비저장 웹/API/AI 봇 1순위</text>

  <rect x="814" y="140" width="240" height="120" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="828" y="162" font-size="12" font-weight="800" fill="#92400e">Cloud Run functions (FaaS)</text>
  <text x="828" y="182" font-size="10.2" fill="#334155">• 구 Cloud Functions 진화형</text>
  <text x="828" y="199" font-size="10.2" fill="#334155">• GCS/PubSub 이벤트 트리거 함수</text>
  <text x="828" y="216" font-size="10.2" fill="#334155">• Eventarc 통합 · 경량 글루 코드</text>
  <text x="828" y="238" font-size="9.8" font-weight="700" fill="#b45309">적합: 단순 이벤트 기반 자동화</text>

  <rect x="28" y="290" width="1044" height="240" rx="12" fill="#ffffff" stroke="#0d9488" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="290" width="1044" height="30" rx="12" fill="#0d9488"/>
  <rect x="28" y="310" width="1044" height="10" fill="#0d9488"/>
  <text x="44" y="310" font-size="12" font-weight="800" fill="#fff">🗄️ 2. GCP 데이터베이스 & 스토리지 선택 매트릭스 (PCA 최빈출 의사결정)</text>

  <rect x="46" y="334" width="326" height="182" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="62" y="356" font-size="12" font-weight="800" fill="#0f766e">관계형 SQL (RDBMS)</text>
  <text x="62" y="378" font-size="10.3" fill="#1e293b">• <tspan font-weight="800">Cloud SQL:</tspan> MySQL/PG/SQL Server (리전, &lt;64TB)</text>
  <text x="62" y="402" font-size="10.3" fill="#1e293b">• <tspan font-weight="800" fill="#0d9488">AlloyDB for PostgreSQL:</tspan> 고성능 HTAP</text>
  <text x="62" y="418" font-size="10" fill="#475569">  PG 4배 고속 트랜잭션 · 99.99% SLA</text>
  <text x="62" y="444" font-size="10.3" fill="#1e293b">• <tspan font-weight="800" fill="#dc2626">Cloud Spanner:</tspan> 글로벌 수평 확장 ACID</text>
  <text x="62" y="460" font-size="10" fill="#475569">  TrueTime 강한 일관성 · **99.999% SLA**</text>
  <text x="62" y="488" font-size="9.8" font-weight="700" fill="#0f766e">★ 글로벌 ACID + 무제한 확장 = Spanner!</text>

  <rect x="388" y="334" width="326" height="182" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="404" y="356" font-size="12" font-weight="800" fill="#1d4ed8">NoSQL & 시계열 · 텔레메트리</text>
  <text x="404" y="378" font-size="10.3" fill="#1e293b">• <tspan font-weight="800">Firestore:</tspan> 서버리스 문서 DB (모바일·웹)</text>
  <text x="404" y="396" font-size="10" fill="#475569">  실시간 오프라인 동기화 · ACID 트랜잭션</text>
  <text x="404" y="424" font-size="10.3" fill="#1e293b">• <tspan font-weight="800" fill="#2563eb">Cloud Bigtable:</tspan> 와이드컬럼 HBase 호환</text>
  <text x="404" y="442" font-size="10" fill="#475569">  &lt;10ms 초저지연 · 페타바이트급 쓰기</text>
  <text x="404" y="460" font-size="10" fill="#475569">  IoT·커넥티드카 텔레메트리·금융 시계열</text>
  <text x="404" y="488" font-size="9.8" font-weight="700" fill="#1d4ed8">★ 대용량 저지연 시계열/IoT = Bigtable!</text>

  <rect x="730" y="334" width="324" height="182" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="746" y="356" font-size="12" font-weight="800" fill="#92400e">분석(OLAP) & 객체 스토리지</text>
  <text x="746" y="378" font-size="10.3" fill="#1e293b">• <tspan font-weight="800" fill="#b45309">BigQuery:</tspan> 서버리스 페타바이트 DWH</text>
  <text x="746" y="396" font-size="10" fill="#475569">  스토리지/컴퓨트 분리 · BigQuery ML 내장</text>
  <text x="746" y="424" font-size="10.3" fill="#1e293b">• <tspan font-weight="800">Cloud Storage (GCS) 4대 클래스:</tspan></text>
  <text x="746" y="442" font-size="10" fill="#475569">  Standard(즉시) · Nearline(30일)</text>
  <text x="746" y="460" font-size="10" fill="#475569">  Coldline(90일) · Archive(365일 최저가)</text>
  <text x="746" y="488" font-size="9.8" font-weight="700" fill="#92400e">★ 모든 GCS 클래스는 동일 ms 응답 속도!</text>
"""
    return wrap_svg(1100, 560, "FIGURE 03 · GCP COMPUTE & DATABASE MATRIX",
                    "GCP 컴퓨트(GCE · GKE · Cloud Run) & 데이터베이스(Spanner · AlloyDB · Bigtable · BigQuery) 선택표",
                    "PCA 시험과 실무에서 요구사항별 최적의 GCP 컴퓨트·스토리지·DB를 즉시 매핑하는 결정 매트릭스", body)

def svg_04():
    body = """
  <rect x="28" y="106" width="1044" height="176" rx="12" fill="#ffffff" stroke="#059669" stroke-width="2" filter="url(#shadow)"/>
  <text x="46" y="132" class="sec-hdr">🌊 1. Google Cloud 실시간 스트리밍 & 데이터 분석 파이프라인 (KnightMotives / Altostrat 표준)</text>

  <rect x="46" y="150" width="190" height="110" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="141" y="176" text-anchor="middle" font-size="12" font-weight="800" fill="#065f46">Cloud Pub/Sub</text>
  <text x="141" y="198" text-anchor="middle" font-size="10" fill="#334155">글로벌 서버리스 메시징</text>
  <text x="141" y="216" text-anchor="middle" font-size="10" fill="#334155">IoT·차량·앱 이벤트 수집</text>
  <text x="141" y="240" text-anchor="middle" font-size="9.5" font-weight="700" fill="#059669">At-Least-Once · 무제한 확장</text>
  <line x1="236" y1="205" x2="268" y2="205" stroke="#059669" stroke-width="2" marker-end="url(#arrowGreen)"/>

  <rect x="272" y="150" width="218" height="110" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="381" y="176" text-anchor="middle" font-size="12" font-weight="800" fill="#1d4ed8">Cloud Dataflow</text>
  <text x="381" y="198" text-anchor="middle" font-size="10" fill="#334155">완전 관리형 Apache Beam</text>
  <text x="381" y="216" text-anchor="middle" font-size="10" fill="#334155">스트림 + 배치 통합 ETL 변환</text>
  <text x="381" y="240" text-anchor="middle" font-size="9.5" font-weight="700" fill="#2563eb">Hadoop/Spark 이관 = Dataproc</text>
  <line x1="490" y1="205" x2="522" y2="205" stroke="#059669" stroke-width="2" marker-end="url(#arrowGreen)"/>

  <rect x="526" y="150" width="246" height="110" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="649" y="176" text-anchor="middle" font-size="12" font-weight="800" fill="#92400e">BigQuery & BigQuery ML</text>
  <text x="649" y="198" text-anchor="middle" font-size="10" fill="#334155">페타바이트 서버리스 DWH</text>
  <text x="649" y="216" text-anchor="middle" font-size="10" fill="#334155">데이터 이동 없이 SQL로 ML 학습</text>
  <text x="649" y="240" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">+ Looker / BI Engine 실시간 분석</text>
  <line x1="772" y1="205" x2="804" y2="205" stroke="#059669" stroke-width="2" marker-end="url(#arrowGreen)"/>

  <rect x="808" y="150" width="246" height="110" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="931" y="176" text-anchor="middle" font-size="12" font-weight="800" fill="#5b21b6">Bigtable / Feature Store</text>
  <text x="931" y="198" text-anchor="middle" font-size="10" fill="#334155">실시간 저지연 서빙 저장소</text>
  <text x="931" y="216" text-anchor="middle" font-size="10" fill="#334155">Vertex AI Feature Store 직결</text>
  <text x="931" y="240" text-anchor="middle" font-size="9.5" font-weight="700" fill="#6d28d9">예측 정비·실시간 추천 추론</text>

  <!-- Bottom: Vertex AI & AI Hypercomputer -->
  <rect x="28" y="300" width="1044" height="206" rx="12" fill="#0f172a"/>
  <text x="48" y="328" font-size="12.5" font-weight="800" fill="#34d399">🧠 2. Vertex AI 통합 AI 플랫폼 & Google AI Hypercomputer</text>

  <rect x="48" y="344" width="322" height="142" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="64" y="368" font-size="12" font-weight="800" fill="#38bdf8">Vertex AI Model Garden</text>
  <text x="64" y="390" font-size="10.2" fill="#e2e8f0">• First-Party: Gemini · Gemma · Imagen · Veo</text>
  <text x="64" y="410" font-size="10.2" fill="#e2e8f0">• Partner/Open: Anthropic Claude · Llama</text>
  <text x="64" y="430" font-size="10.2" fill="#e2e8f0">• Model Armor: 프롬프트 인젝션·유해 차단</text>
  <text x="64" y="454" font-size="10" font-weight="700" fill="#fbbf24">★ 단일 플랫폼에서 멀티 모델 비교·배포</text>

  <rect x="388" y="344" width="322" height="142" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="404" y="368" font-size="12" font-weight="800" fill="#a78bfa">Vertex AI Agent Builder</text>
  <text x="404" y="390" font-size="10.2" fill="#e2e8f0">• 엔터프라이즈 RAG 검색 & 대화형 에이전트</text>
  <text x="404" y="410" font-size="10.2" fill="#e2e8f0">• Google Search Grounding (실시간 웹 근거)</text>
  <text x="404" y="430" font-size="10.2" fill="#e2e8f0">• Gemini Cloud Assist: 운영·아키텍처 보조</text>
  <text x="404" y="454" font-size="10" font-weight="700" fill="#34d399">★ BigQuery + GCS 데이터 네이티브 그라운딩</text>

  <rect x="728" y="344" width="324" height="142" rx="8" fill="#1e293b" stroke="#334155"/>
  <text x="744" y="368" font-size="12" font-weight="800" fill="#fb923c">GKE + GPUs / Cloud TPUs</text>
  <text x="744" y="390" font-size="10.2" fill="#e2e8f0">• AI Hypercomputer: Cloud TPU 슬라이스</text>
  <text x="744" y="410" font-size="10.2" fill="#e2e8f0">• Kueue / KubeRay 대규모 분산 학습 스케줄링</text>
  <text x="744" y="430" font-size="10.2" fill="#e2e8f0">• Cloud Storage FUSE로 고속 학습 데이터 공급</text>
  <text x="744" y="454" font-size="10" font-weight="700" fill="#f87171">★ 대규모 파운데이션 모델 학습 최강 스택</text>
"""
    return wrap_svg(1100, 535, "FIGURE 04 · GOOGLE CLOUD DATA & VERTEX AI",
                    "Google Cloud 실시간 데이터 파이프라인 & Vertex AI · AI Hypercomputer 아키텍처",
                    "Pub/Sub → Dataflow → BigQuery ML → Vertex AI(Gemini/Agent Builder/Model Armor) · GKE TPU 통합", body)

def svg_05():
    rows = [
        ("네트워킹", "Amazon VPC (리전)", "VPC Network (글로벌!)", "Shared VPC · VPC-SC 데이터 유출 차단"),
        ("로드 밸런싱", "ALB + Global Accelerator", "Global External ALB", "단일 글로벌 Anycast IP + Cloud Armor"),
        ("컴퓨트/컨테이너", "EC2 · EKS · Fargate · Lambda", "GCE · GKE Autopilot · Cloud Run", "Cloud Run: 컨테이너 Scale-to-Zero"),
        ("관계형 DB", "RDS · Aurora · Aurora DSQL", "Cloud SQL · AlloyDB · Spanner", "Spanner: 99.999% 글로벌 ACID"),
        ("NoSQL / DWH", "DynamoDB · Redshift", "Firestore · Bigtable · BigQuery", "BigQuery: 완전 서버리스 DWH + BQML"),
        ("스트리밍 / ETL", "SQS/SNS/Kinesis · Glue", "Pub/Sub · Dataflow (Beam)", "Dataflow: 스트림+배치 단일 엔진"),
        ("생성형 AI", "Amazon Bedrock · SageMaker", "Vertex AI (Gemini · Agent Builder)", "Model Garden + Cloud TPU 생태계"),
        ("비용 약정", "Savings Plans · Spot", "CUDs (최대 70%↓) · Spot VMs (91%↓)", "Sustained Use + Flexible Spend CUD"),
    ]
    r_svg = []
    for i, (cat, aws, gcp, note) in enumerate(rows):
        y = 136 + i * 44
        bg = "#ffffff" if i % 2 == 0 else "#f8fafc"
        r_svg.append(f"""
  <rect x="28" y="{y}" width="1044" height="42" fill="{bg}" stroke="#e2e8f0"/>
  <text x="44" y="{y+26}" font-size="11" font-weight="800" fill="#0f172a">{cat}</text>
  <text x="190" y="{y+26}" font-size="10.8" font-weight="600" fill="#c2410c">{aws}</text>
  <text x="470" y="{y+26}" font-size="10.8" font-weight="800" fill="#065f46">{gcp}</text>
  <text x="745" y="{y+26}" font-size="10.2" fill="#334155">{note}</text>""")

    body = f"""
  <rect x="28" y="98" width="1044" height="38" rx="8" fill="#0f172a"/>
  <text x="44" y="122" font-size="11.5" font-weight="800" fill="#fbbf24">영역</text>
  <text x="190" y="122" font-size="11.5" font-weight="800" fill="#fb923c">AWS (SAA / SAP)</text>
  <text x="470" y="122" font-size="11.5" font-weight="800" fill="#34d399">Google Cloud (PCA)</text>
  <text x="745" y="122" font-size="11.5" font-weight="800" fill="#38bdf8">GCP 핵심 차별화 포인트</text>
  {''.join(r_svg)}
"""
    return wrap_svg(1100, 515, "FIGURE 05 · MULTI-CLOUD AWS ↔ GCP MAPPING",
                    "멀티클라우드 아키텍트를 위한 AWS ↔ Google Cloud 1:1 서비스 & 설계 철학 매핑",
                    "기존 AWS SAA 지식을 GCP PCA 아키텍처로 즉시 전환하는 실무 비교 치트시트", body)

def svg_06():
    body = """
  <rect x="28" y="102" width="514" height="384" rx="12" fill="#ffffff" stroke="#0d9488" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="514" height="32" rx="12" fill="#0d9488"/>
  <rect x="28" y="124" width="514" height="10" fill="#0d9488"/>
  <text x="44" y="123" font-size="12" font-weight="800" fill="#fff">📡 1. Google Cloud Observability & SRE 신뢰성 공학</text>

  <rect x="46" y="148" width="478" height="68" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="60" y="170" font-size="11.5" font-weight="800" fill="#0f766e">Cloud Logging & Log Analytics (BigQuery 기반)</text>
  <text x="60" y="192" font-size="10.2" fill="#334155">• 감사 로그(Admin Activity 400일 무료) · Log Router로 GCS/BigQuery/PubSub 라우팅</text>

  <rect x="46" y="226" width="478" height="68" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="248" font-size="11.5" font-weight="800" fill="#1d4ed8">Cloud Monitoring & SLO / Error Budget</text>
  <text x="60" y="270" font-size="10.2" fill="#334155">• SLI/SLO 정의 · Burn Rate 경보 · 멀티 프로젝트 Scoped Metrics 대시보드</text>

  <rect x="46" y="304" width="478" height="68" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="60" y="326" font-size="11.5" font-weight="800" fill="#5b21b6">Cloud Trace & Cloud Profiler</text>
  <text x="60" y="348" font-size="10.2" fill="#334155">• Trace: 분산 마이크로서비스 지연 병목 추적 · Profiler: 운영 CPU/힙 메모리 프로파일링</text>

  <rect x="46" y="382" width="478" height="86" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="60" y="404" font-size="11.5" font-weight="800" fill="#92400e">무중단 배포 & 장애 복구 (Release Strategies)</text>
  <text x="60" y="426" font-size="10.2" fill="#334155">• Rolling · Blue/Green · Canary (Cloud Deploy + Global ALB 트래픽 분할)</text>
  <text x="60" y="448" font-size="10.2" font-weight="700" fill="#b45309">• Cloud Emulators: 로컬에서 Spanner/Bigtable/PubSub/Firestore 무료 테스트</text>

  <rect x="558" y="102" width="514" height="384" rx="12" fill="#ffffff" stroke="#d97706" stroke-width="2" filter="url(#shadow)"/>
  <rect x="558" y="102" width="514" height="32" rx="12" fill="#d97706"/>
  <rect x="558" y="124" width="514" height="10" fill="#d97706"/>
  <text x="574" y="123" font-size="12" font-weight="800" fill="#fff">💰 2. Google Cloud FinOps & 비용 최적화 레버</text>

  <rect x="576" y="148" width="478" height="78" rx="8" fill="#ecfdf5" stroke="#34d399"/>
  <text x="590" y="170" font-size="11.5" font-weight="800" fill="#065f46">Committed Use Discounts (CUDs — 최대 70%↓)</text>
  <text x="590" y="192" font-size="10.2" fill="#334155">• Resource-based CUD (1/3년 vCPU·RAM) vs Flexible Spend-based CUD</text>
  <text x="590" y="210" font-size="10" fill="#475569">  (GCE · GKE Autopilot · Cloud Run · Cloud SQL · AlloyDB 등 폭넓게 자동 적용)</text>

  <rect x="576" y="236" width="478" height="72" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="590" y="258" font-size="11.5" font-weight="800" fill="#b91c1c">Spot VMs (구 Preemptible — 최대 91%↓)</text>
  <text x="590" y="280" font-size="10.2" fill="#334155">• 중단 허용 배치·렌더링·ML 체크포인트 학습 최적 (CUD 중복 불가, 30초 회수 통지)</text>

  <rect x="576" y="318" width="478" height="72" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="590" y="340" font-size="11.5" font-weight="800" fill="#1d4ed8">BigQuery & GCS 비용 최적화</text>
  <text x="590" y="362" font-size="10.2" fill="#334155">• BigQuery 파티셔닝·클러스터링·Edition 슬롯 예약 · GCS Autoclass 자동 티어링</text>

  <rect x="576" y="400" width="478" height="68" rx="8" fill="#0f172a"/>
  <text x="590" y="424" font-size="11.5" font-weight="800" fill="#fbbf24">Billing Export to BigQuery + Budgets + Active Assist</text>
  <text x="590" y="446" font-size="10.2" fill="#e2e8f0">• 상세 청구 데이터를 BigQuery로 내보내 라벨(Labels)별 Unit Economics 분석</text>
"""
    return wrap_svg(1100, 515, "FIGURE 06 · GCP OBSERVABILITY, SRE & FINOPS",
                    "Google Cloud Observability (SRE/SLO) & FinOps (CUDs · Spot VMs · BigQuery Billing)",
                    "Cloud Logging/Monitoring/Trace/Profiler 운영 우수성과 CUD·Spot VMs·GCS Autoclass 비용 최적화", body)

FILES = {
    "01_gcp_pca_curriculum_cases.svg": svg_01,
    "02_gcp_global_vpc_security.svg": svg_02,
    "03_gcp_compute_db_decision.svg": svg_03,
    "04_gcp_vertex_ai_data_lakehouse.svg": svg_04,
    "05_aws_to_gcp_architecture_map.svg": svg_05,
    "06_gcp_observability_finops.svg": svg_06,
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
