#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates 6 crisp, textbook-grade bilingual (Korean + English) architectural SVG illustrations
for the AI Governance & Regulation (IAPP AIGP) Deep-Dive Portal at study/aigp/assets/images/.
"""

import os
from html import escape

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "images")
os.makedirs(OUT_DIR, exist_ok=True)


def svg_header(title: str, subtitle: str, width: int = 1200, height: int = 720) -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{escape(title)}">
  <defs>
    <style>
      .font-sans {{ font-family: 'Inter', 'Noto Sans KR', -apple-system, BlinkMacSystemFont, 'Apple SD Gothic Neo', sans-serif; }}
      .font-mono {{ font-family: 'JetBrains Mono', 'Fira Code', Menlo, monospace; }}
      .title {{ font-size: 22.5px; font-weight: 800; fill: #0f172a; }}
      .subtitle {{ font-size: 13.5px; font-weight: 500; fill: #475569; }}
      .sec-title {{ font-size: 13.5px; font-weight: 800; letter-spacing: 0.03em; }}
      .card-title {{ font-size: 14.5px; font-weight: 700; fill: #0f172a; }}
      .card-sub {{ font-size: 12px; font-weight: 500; fill: #475569; }}
      .mono-lbl {{ font-size: 11.5px; font-weight: 600; }}
      .badge-txt {{ font-size: 11px; font-weight: 700; }}
      .small-txt {{ font-size: 11.5px; font-weight: 500; fill: #334155; }}
    </style>
    <filter id="shadow-sm" x="-4%" y="-4%" width="108%" height="112%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0f172a" flood-opacity="0.07"/>
    </filter>
    <filter id="shadow-md" x="-5%" y="-5%" width="110%" height="114%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#0f172a" flood-opacity="0.10"/>
    </filter>
    <linearGradient id="bg-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f8fafc"/>
      <stop offset="100%" stop-color="#f1f5f9"/>
    </linearGradient>
    <linearGradient id="gov-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#4f46e5"/>
      <stop offset="100%" stop-color="#312e81"/>
    </linearGradient>
    <marker id="arrow-indigo" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#4f46e5"/>
    </marker>
    <marker id="arrow-emerald" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#059669"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#dc2626"/>
    </marker>
    <marker id="arrow-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#d97706"/>
    </marker>
  </defs>
  <rect width="{width}" height="{height}" rx="16" fill="url(#bg-grad)"/>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="16" fill="none" stroke="#cbd5e1" stroke-width="1"/>
  <rect x="24" y="20" width="{width - 48}" height="68" rx="12" fill="#ffffff" stroke="#e2e8f0" filter="url(#shadow-sm)"/>
  <rect x="24" y="20" width="8" height="68" rx="4" fill="url(#gov-grad)"/>
  <text x="48" y="48" class="font-sans title">{escape(title)}</text>
  <text x="48" y="72" class="font-sans subtitle">{escape(subtitle)}</text>
'''


def card(x: int, y: int, w: int, h: int, title: str, line1: str = "", line2: str = "",
         accent: str = "#4f46e5", fill: str = "#ffffff", stroke: str = "#cbd5e1",
         mono_badge: str = "") -> str:
    out = [f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5" filter="url(#shadow-sm)"/>']
    out.append(f'  <rect x="{x}" y="{y}" width="{w}" height="5" rx="3" fill="{accent}"/>')
    out.append(f'  <text x="{x + 14}" y="{y + 28}" class="font-sans card-title">{escape(title)}</text>')
    if line1:
        out.append(f'  <text x="{x + 14}" y="{y + 48}" class="font-sans card-sub">{escape(line1)}</text>')
    if line2:
        out.append(f'  <text x="{x + 14}" y="{y + 66}" class="font-sans small-txt">{escape(line2)}</text>')
    if mono_badge:
        out.append(f'  <rect x="{x + 14}" y="{y + h - 30}" width="{w - 28}" height="20" rx="5" fill="#f1f5f9"/>')
        out.append(f'  <text x="{x + 22}" y="{y + h - 16}" class="font-mono mono-lbl" fill="#0f172a">{escape(mono_badge)}</text>')
    return "\n".join(out)


def write_svg(filename: str, body: str):
    path = os.path.join(OUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(body + "\n</svg>\n")
    print(f"Generated {path} ({os.path.getsize(path)} bytes)")


def build_01():
    s = svg_header(
        "Fig 1. 전사 AI 거버넌스 조직 아키텍처 (3 Lines of Defense & Risk-Tiered Triage)",
        "이사회/AI 운영위원회(Accountability) ➔ 연합형 Hub-and-Spoke 실행 모델 ➔ 위험 등급별 차등 심사(Fast-Track vs Deep Review)",
        1200, 720
    )
    s += f'''
  <!-- Top Board / Steering Committee -->
  <rect x="28" y="106" width="1144" height="106" rx="14" fill="#eef2ff" stroke="#4f46e5" stroke-width="2" filter="url(#shadow-sm)"/>
  <rect x="46" y="120" width="330" height="28" rx="8" fill="#312e81"/>
  <text x="211" y="139" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">AI STEERING COMMITTEE (전사 운영위원회)</text>
  <text x="394" y="139" class="font-sans card-title" fill="#312e81">최종 법적·윤리적 책임 (Non-Outsourceable Ultimate Accountability)</text>
  <text x="48" y="172" class="font-sans small-txt">• 구성: CEO / CFO / CISO / CLO(법무) / DPO(개인정보) / CPO(AI PM 리드) — 전사 AI 리스크 허용치(Risk Appetite), 예산 관문, 고위험 출시 최종 승인</text>
  <text x="48" y="194" class="font-sans small-txt">• 핵심 원칙: 외부 모델(OpenAI/Anthropic/AWS)을 사용해도 고객 피해·차별·규제 위반의 최종 책임은 도입 기업(Deployer) 경영진에게 귀속됨</text>

  <!-- 3 Lines of Defense -->
  <rect x="28" y="232" width="700" height="290" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="260" class="font-sans sec-title" fill="#1e293b">THREE LINES OF DEFENSE (전사 3중 방어선 모델)</text>

  {card(48, 276, 206, 224, "1차 방어선 (현업/제품)", "AI PM · ML 엔지니어 · DE", "위험 소유자 (Risk Owner)", "#326ce5", "#eff6ff", "#93c5fd", "Shift-Left 내재화")}
  <text x="62" y="366" class="font-sans small-txt">• 기획 단계 위험 자가진단</text>
  <text x="62" y="386" class="font-sans small-txt">• 데이터 계보·동의 확인</text>
  <text x="62" y="406" class="font-sans small-txt">• 가드레일·HITL 설계 구현</text>
  <text x="62" y="426" class="font-sans small-txt">• Model Card / KPI 관리</text>

  {card(274, 276, 206, 224, "2차 방어선 (통제/정책)", "AI CoE · 법무 · 보안 · DPO", "정책 수립 및 독립 검토", "#7c3aed", "#faf5ff", "#c4b5fd", "Risk &amp; Compliance")}
  <text x="288" y="366" class="font-sans small-txt">• AI 정책·표준 템플릿 배포</text>
  <text x="288" y="386" class="font-sans small-txt">• 고위험 FRIA/DPIA 심사</text>
  <text x="288" y="406" class="font-sans small-txt">• 규제 매핑 (EU AI Act 등)</text>
  <text x="288" y="426" class="font-sans small-txt">• Stop-Work Veto(배포 거부권)</text>

  {card(500, 276, 208, 224, "3차 방어선 (독립 감사)", "내부 감사팀 · 외부 인증기관", "객관적 보증 (Assurance)", "#0f766e", "#f0fdfa", "#5eead4", "ISO 42001 / Red Team")}
  <text x="514" y="366" class="font-sans small-txt">• 1·2차 통제 실효성 검증</text>
  <text x="514" y="386" class="font-sans small-txt">• 독립적 적대적 레드티밍</text>
  <text x="514" y="406" class="font-sans small-txt">• 외부 적합성 평가 대응</text>
  <text x="514" y="426" class="font-sans small-txt">• 이사회 직접 보고 라인</text>

  <!-- Right: Risk-Tiered Triage -->
  <rect x="748" y="232" width="424" height="290" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="768" y="260" class="font-sans sec-title" fill="#1e293b">RISK-TIERED TRIAGE (위험 등급별 차등 심사)</text>

  <rect x="768" y="278" width="384" height="68" rx="8" fill="#dcfce7" stroke="#10b981"/>
  <text x="784" y="302" class="font-sans card-title" fill="#065f46">Tier 1 저위험: Fast-Track (자동 승인)</text>
  <text x="784" y="324" class="font-sans small-txt">내부 회의록 요약·코드 보조 ➔ 자동 가드레일 점검 후 즉시 출시</text>

  <rect x="768" y="358" width="384" height="68" rx="8" fill="#fffbeb" stroke="#f59e0b"/>
  <text x="784" y="382" class="font-sans card-title" fill="#b45309">Tier 2 중위험: Standard Review (경량 심사)</text>
  <text x="784" y="404" class="font-sans small-txt">고객 챗봇·마케팅 추천 ➔ 투명성 고지 + Grounding + 월간 감사</text>

  <rect x="768" y="438" width="384" height="68" rx="8" fill="#fef2f2" stroke="#ef4444"/>
  <text x="784" y="462" class="font-sans card-title" fill="#b91c1c">Tier 3 고위험: Deep Committee Review</text>
  <text x="784" y="484" class="font-sans small-txt">채용·신용·의료·생체인식 ➔ FRIA/DPIA + 편향 감사 + HITL 의무</text>

  <!-- Bottom: Cultural Foundations -->
  <rect x="28" y="542" width="1144" height="150" rx="14" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="48" y="572" class="font-sans card-title">🎯 AI PM을 위한 실전 거버넌스 핵심 설계 원칙</text>
  <text x="48" y="600" class="font-sans small-txt">1. <tspan font-weight="700" fill="#4f46e5">Shift-Left Governance</tspan>: 개발 완료 후 사후 감사(Late-stage Audit)는 출시 지연과 전면 재작업을 부름 ➔ PRD/기획 단계부터 법무·보안 요건을 통합.</text>
  <text x="48" y="626" class="font-sans small-txt">2. <tspan font-weight="700" fill="#0f766e">Federated Hub-and-Spoke</tspan>: 중앙 AI CoE는 승인 병목이 아니라 재사용 가능한 골든 템플릿·가드레일을 제공하는 'Enablement Engine' 역할.</text>
  <text x="48" y="652" class="font-sans small-txt">3. <tspan font-weight="700" fill="#b91c1c">Shadow AI 양성화 (Amnesty Funnel)</tspan>: 직원들의 비인가 외부 AI 사용을 처벌로만 막으면 음지화 ➔ 사면 통로 + 안전한 사내 AI 샌드박스로 이관.</text>
  <text x="48" y="676" class="font-sans small-txt">4. <tspan font-weight="700" fill="#d97706">AI 인벤토리 (System Registry)</tspan>: 사내 모든 자체 개발·서드파티·SaaS 내장 AI를 단일 대장에 등록해야 규제 감사와 사고 대응이 가능함.</text>
'''
    write_svg("01-ai-governance-architecture.svg", s)


def build_02():
    s = svg_header(
        "Fig 2. EU AI Act 4단계 위험 피라미드 · GPAI 의무 · 과징금 체계",
        "세계 최초 포괄적 AI 규제법 — 위험 기반 접근(Risk-Based Approach) · Provider vs Deployer 의무 분리 · 글로벌 역외 적용",
        1200, 720
    )
    s += f'''
  <!-- Left: 4-Tier Risk Pyramid -->
  <rect x="28" y="108" width="670" height="584" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="138" class="font-sans sec-title" fill="#0f172a">EU AI ACT 4단계 위험 기반 분류 (RISK-BASED PYRAMID)</text>

  <!-- Tier 1: Unacceptable -->
  <polygon points="363,160 475,260 251,260" fill="#dc2626" filter="url(#shadow-sm)"/>
  <text x="363" y="218" text-anchor="middle" class="font-sans badge-txt" fill="#ffffff">금지 (Prohibited)</text>
  <text x="363" y="236" text-anchor="middle" class="font-sans badge-txt" fill="#fecaca">최대 €35M / 7%</text>
  <rect x="490" y="168" width="192" height="92" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="502" y="188" class="font-sans badge-txt" fill="#b91c1c">수용 불가 위험 (전면 금지)</text>
  <text x="502" y="208" class="font-sans small-txt">• 사회 신용 점수(Social Scoring)</text>
  <text x="502" y="226" class="font-sans small-txt">• 직장/학교 감정 인식 · 무차별</text>
  <text x="502" y="244" class="font-sans small-txt">  얼굴 스크래핑 · 잠재의식 조작</text>

  <!-- Tier 2: High-Risk -->
  <polygon points="243,272 483,272 560,402 166,402" fill="#f59e0b" filter="url(#shadow-sm)"/>
  <text x="363" y="325" text-anchor="middle" class="font-sans card-title" fill="#ffffff">고위험 AI (High-Risk AI — Annex III)</text>
  <text x="363" y="348" text-anchor="middle" class="font-sans small-txt" fill="#fef3c7">엄격한 적합성 평가 · CE 마킹 · FRIA · 인간 감독 의무</text>
  <text x="363" y="370" text-anchor="middle" class="font-sans badge-txt" fill="#ffffff">위반 시 최대 €15M 또는 글로벌 매출 3%</text>

  <rect x="48" y="416" width="630" height="84" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="64" y="438" class="font-sans badge-txt" fill="#92400e">고위험 AI 8대 대표 영역 (Annex III):</text>
  <text x="64" y="460" class="font-sans small-txt">① 채용·인사평가  ② 신용평가·보험심사  ③ 교육 입학/채점  ④ 핵심 인프라(전력/교통)  ⑤ 생체인식 분류</text>
  <text x="64" y="482" class="font-sans small-txt">⑥ 법집행·사법  ⑦ 이민/국경 통제  ⑧ 의료기기·차량 안전 부품 (Annex I 제품 안전법 연계)</text>

  <!-- Tier 3: Limited Risk -->
  <rect x="92" y="514" width="542" height="72" rx="10" fill="#3b82f6" filter="url(#shadow-sm)"/>
  <text x="363" y="542" text-anchor="middle" class="font-sans card-title" fill="#ffffff">제한적 위험 (Limited Risk — 투명성 고지 의무)</text>
  <text x="363" y="566" text-anchor="middle" class="font-sans small-txt" fill="#dbeafe">챗봇("AI와 대화 중" 고지) · 딥페이크/생성형 콘텐츠 워터마크 및 AI 생성 표기 의무</text>

  <!-- Tier 4: Minimal Risk -->
  <rect x="48" y="600" width="630" height="72" rx="10" fill="#10b981" filter="url(#shadow-sm)"/>
  <text x="363" y="628" text-anchor="middle" class="font-sans card-title" fill="#ffffff">최소 위험 (Minimal / No Risk — 자율 행동강령)</text>
  <text x="363" y="652" text-anchor="middle" class="font-sans small-txt" fill="#dcfce7">스팸 필터, AI 기반 게임 NPC, 단순 재고 예측 ➔ 법적 의무 없음 (자발적 Code of Conduct)</text>

  <!-- Right Top: GPAI & Systemic Risk -->
  <rect x="718" y="108" width="454" height="278" rx="14" fill="#faf5ff" stroke="#8b5cf6" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <rect x="736" y="122" width="320" height="28" rx="8" fill="#6d28d9"/>
  <text x="896" y="141" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">GPAI (범용 AI 모델) &amp; SYSTEMIC RISK</text>

  {card(736, 164, 418, 96, "일반 GPAI 모델 의무 (LLM / Foundation Model)", "기술 문서 작성 · 하위 배포자 정보 제공", "EU 저작권법 준수 정책 + 학습 데이터 요약 공개", "#7c3aed", "#ffffff", "#c4b5fd")}
  {card(736, 272, 418, 98, "시스템적 위험 GPAI (학습 연산량 > 10²⁵ FLOPs)", "적대적 평가(Red Teaming) · 시스템 리스크 완화", "중대 사고 즉시 보고 · 고수준 사이버 보안 필수", "#dc2626", "#fef2f2", "#fca5a5")}

  <!-- Right Bottom: Provider vs Deployer & Korea AI Basic Act -->
  <rect x="718" y="404" width="454" height="288" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="738" y="432" class="font-sans card-title">역할별 책임 분리 &amp; 글로벌 규제 연동</text>

  <rect x="738" y="448" width="200" height="122" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="752" y="472" class="font-sans card-title" fill="#1e40af">Provider (개발/공급자)</text>
  <text x="752" y="494" class="font-sans small-txt">• 위험관리시스템 구축</text>
  <text x="752" y="514" class="font-sans small-txt">• 데이터 거버넌스/품질</text>
  <text x="752" y="534" class="font-sans small-txt">• 적합성 평가 &amp; CE 마킹</text>
  <text x="752" y="554" class="font-sans small-txt">• EU DB 등록 및 기술문서</text>

  <rect x="952" y="448" width="200" height="122" rx="8" fill="#f0fdf4" stroke="#6ee7b7"/>
  <text x="966" y="472" class="font-sans card-title" fill="#065f46">Deployer (도입/운영자)</text>
  <text x="966" y="494" class="font-sans small-txt">• 기본권 영향평가(FRIA)</text>
  <text x="966" y="514" class="font-sans small-txt">• 인간 감독(Human Oversight)</text>
  <text x="966" y="534" class="font-sans small-txt">• 입력 데이터 적합성 관리</text>
  <text x="966" y="554" class="font-sans small-txt">• 자동 로그 최소 6개월 보관</text>

  <rect x="738" y="584" width="414" height="90" rx="8" fill="#f8fafc" stroke="#94a3b8"/>
  <text x="752" y="608" class="font-sans badge-txt" fill="#0f172a">🇰🇷 한국 AI 기본법 &amp; 🇪🇺 GDPR 제22조 핵심</text>
  <text x="752" y="630" class="font-sans small-txt">• 한국 AI 기본법: '고영향 AI' 사전 고지·영향평가 및 생성형 AI 워터마크</text>
  <text x="752" y="652" class="font-sans small-txt">• GDPR Art.22: 오직 자동화 의사결정만 받지 않을 권리 + 인간 재검토 요구권</text>
'''
    write_svg("02-eu-ai-act-pyramid.svg", s)


def build_03():
    s = svg_header(
        "Fig 3. 글로벌 AI 거버넌스 2대 표준: NIST AI RMF 1.0 × ISO/IEC 42001 (AIMS)",
        "NIST 4대 핵심 기능(GOVERN · MAP · MEASURE · MANAGE)과 ISO 42001 경영시스템 PDCA 사이클 실전 매핑",
        1200, 720
    )
    s += f'''
  <!-- Left: NIST AI RMF 1.0 -->
  <rect x="28" y="108" width="564" height="584" rx="14" fill="#eff6ff" stroke="#3b82f6" stroke-width="2"/>
  <rect x="48" y="124" width="320" height="30" rx="8" fill="#1e3a8a"/>
  <text x="208" y="144" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">NIST AI RMF 1.0 (자발적 리스크 표준)</text>

  <!-- GOVERN Umbrella -->
  <rect x="48" y="170" width="524" height="106" rx="12" fill="#312e81" filter="url(#shadow-md)"/>
  <text x="310" y="198" text-anchor="middle" class="font-sans card-title" fill="#ffffff">GOVERN (거버넌스 문화 — 전 단계를 관통하는 최상위 기둥)</text>
  <text x="310" y="222" text-anchor="middle" class="font-sans small-txt" fill="#c7d2fe">정책·책임(RACI)·리스크 허용치·인력 역량·서드파티 벤더 통제·다양성 문화</text>
  <text x="310" y="246" text-anchor="middle" class="font-mono mono-lbl" fill="#a5b4fc">Cross-cutting function across MAP, MEASURE, and MANAGE</text>

  <!-- MAP -> MEASURE -> MANAGE -->
  {card(48, 294, 524, 114, "1. MAP (맥락 파악 및 리스크 식별 — 기획 단계)", "사용 목적·이해관계자·예상 오용(Misuse) 및 잠재적 피해 시나리오 매핑", "AI를 도입하지 않을 선택(Go / No-Go)까지 검토하는 단계", "#0284c7", "#ffffff", "#7dd3fc", "Output: Use-Case Context, Risk Inventory, Stakeholder Impact")}

  <line x1="310" y1="408" x2="310" y2="426" stroke="#326ce5" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  {card(48, 430, 524, 114, "2. MEASURE (정량·정성 리스크 측정 — 평가 단계)", "정확도, 편향(Fairness), 견고성(Robustness), 설명가능성, 프라이버시 지표 계측", "벤치마크 테스트, 독립적 레드티밍(TEVV: Test, Evaluate, Verify, Validate)", "#7c3aed", "#ffffff", "#c4b5fd", "Output: Fairness Metrics, SHAP Reports, Red-Team Scorecards")}

  <line x1="310" y1="544" x2="310" y2="562" stroke="#7c3aed" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  {card(48, 566, 524, 108, "3. MANAGE (우선순위 대응·완화·모니터링 — 운영 단계)", "고위험 항목 우선 완화, 사고 대응 플레이북, 지속적 드리프트 추적 및 퇴역(Decommission)", "", "#059669", "#ffffff", "#6ee7b7", "Output: Mitigation Plans, Kill-Switch, Post-Deployment Monitoring")}

  <!-- Right: ISO/IEC 42001 AIMS PDCA -->
  <rect x="612" y="108" width="560" height="584" rx="14" fill="#f0fdf4" stroke="#10b981" stroke-width="2"/>
  <rect x="632" y="124" width="350" height="30" rx="8" fill="#065f46"/>
  <text x="807" y="144" text-anchor="middle" class="font-sans sec-title" fill="#ffffff">ISO/IEC 42001 (인증 가능한 AI 경영시스템)</text>

  <rect x="632" y="170" width="520" height="64" rx="10" fill="#ffffff" stroke="#6ee7b7"/>
  <text x="648" y="196" class="font-sans card-title" fill="#065f46">세계 최초 제3자 인증 가능 AI 경영시스템 (AIMS)</text>
  <text x="648" y="218" class="font-sans small-txt">ISO 27001(정보보안)과 동일한 High-Level Structure(조항 4~10) + Annex A 통제항목 38개</text>

  <!-- PDCA 2x2 Grid -->
  {card(632, 250, 252, 146, "PLAN (계획 — 조항 4~6)", "조직 맥락 및 이해관계자 분석", "AI 리스크 평가 &amp; 영향평가(AIIA)", "#0d9488", "#ffffff", "#5eead4", "Statement of Applicability (SoA)")}
  {card(900, 250, 252, 146, "DO (실행 — 조항 7~8)", "자원·역량 확보 및 AI 정책 운영", "Annex A 통제 적용(데이터/수명주기)", "#326ce5", "#ffffff", "#93c5fd", "AI System Impact Assessment")}
  {card(900, 412, 252, 146, "CHECK (점검 — 조항 9)", "성과 모니터링 및 지표 측정", "내부 감사 &amp; 경영검토 회의", "#d97706", "#ffffff", "#fcd34d", "Internal Audit &amp; KPI Review")}
  {card(632, 412, 252, 146, "ACT (개선 — 조항 10)", "부적합(Nonconformity) 시정조치", "AIMS 지속적 개선 루프 가동", "#7c3aed", "#ffffff", "#c4b5fd", "Continual Improvement")}

  <!-- Bottom Comparison Strip -->
  <rect x="632" y="574" width="520" height="100" rx="10" fill="#ffffff" stroke="#94a3b8"/>
  <text x="648" y="598" class="font-sans card-title">💡 실전 시험 &amp; 현업 선택 공식</text>
  <text x="648" y="622" class="font-sans small-txt">• <tspan font-weight="700" fill="#1e40af">NIST AI RMF</tspan>: 무료·유연한 리스크 관리 실무 가이드 (인증 제도 없음)</text>
  <text x="648" y="644" class="font-sans small-txt">• <tspan font-weight="700" fill="#065f46">ISO/IEC 42001</tspan>: B2B 고객사/규제기관에 "우리 회사는 AI 거버넌스 인증을</text>
  <text x="648" y="662" class="font-sans small-txt">  취득했다"고 객관적으로 증명할 때 필수 (ISO 23894는 리스크 세부 가이드)</text>
'''
    write_svg("03-nist-iso-frameworks.svg", s)


def build_04():
    s = svg_header(
        "Fig 4. AI 제품 수명주기 5단계 거버넌스 관문 (Shift-Left Lifecycle Gates)",
        "기획(Envision)부터 데이터·학습·배포·운영/퇴역까지 각 단계에서 AI PM이 반드시 통과시켜야 할 거버넌스 산출물",
        1200, 720
    )
    s += f'''
  <!-- 5 Stage Horizontal Pipeline -->
  {card(28, 114, 214, 340, "1. Envision (기획)", "비즈니스 문제 정의", "Go / No-Go 판정", "#4f46e5", "#eef2ff", "#818cf8", "Gate 1: Risk Triage")}
  <text x="42" y="206" class="font-sans small-txt">• AI 필요성 검증</text>
  <text x="42" y="228" class="font-sans small-txt">• 위험 등급 분류(T1~T3)</text>
  <text x="42" y="250" class="font-sans small-txt">• 규제 해당 여부 매핑</text>
  <text x="42" y="272" class="font-sans small-txt">• Kill/Pivot 기준 합의</text>
  <text x="42" y="294" class="font-sans small-txt">• FRIA / AIA 착수</text>
  <text x="42" y="330" class="font-sans badge-txt" fill="#312e81">산출물:</text>
  <text x="42" y="350" class="font-sans small-txt">AI System Registry 등록</text>
  <text x="42" y="368" class="font-sans small-txt">초기 영향평가서(AIA)</text>

  <line x1="242" y1="284" x2="258" y2="284" stroke="#4f46e5" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  {card(262, 114, 214, 340, "2. Data (데이터)", "수집·정제·라벨링", "프라이버시 &amp; IP 검증", "#0284c7", "#eff6ff", "#7dd3fc", "Gate 2: Data Audit")}
  <text x="276" y="206" class="font-sans small-txt">• 합법적 수집/동의 확인</text>
  <text x="276" y="228" class="font-sans small-txt">• PII 가명화/익명화</text>
  <text x="276" y="250" class="font-sans small-txt">• 저작권/라이선스 검토</text>
  <text x="276" y="272" class="font-sans small-txt">• 대표성·편향 사전 측정</text>
  <text x="276" y="294" class="font-sans small-txt">• 데이터 계보(Lineage)</text>
  <text x="276" y="330" class="font-sans badge-txt" fill="#0369a1">산출물:</text>
  <text x="276" y="350" class="font-sans small-txt">Datasheet for Datasets</text>
  <text x="276" y="368" class="font-sans small-txt">DPIA (개인정보영향평가)</text>

  <line x1="476" y1="284" x2="492" y2="284" stroke="#0284c7" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  {card(496, 114, 214, 340, "3. Build &amp; Eval", "학습·튜닝·RAG 구축", "TEVV 검증 &amp; 레드티밍", "#7c3aed", "#faf5ff", "#c4b5fd", "Gate 3: Model Sign-off")}
  <text x="510" y="206" class="font-sans small-txt">• 편향 완화 (Pre/In/Post)</text>
  <text x="510" y="228" class="font-sans small-txt">• 설명가능성(SHAP/LIME)</text>
  <text x="510" y="250" class="font-sans small-txt">• 환각/사실성 평가</text>
  <text x="510" y="272" class="font-sans small-txt">• AI Red Teaming 수행</text>
  <text x="510" y="294" class="font-sans small-txt">• 보안 가드레일 테스트</text>
  <text x="510" y="330" class="font-sans badge-txt" fill="#6d28d9">산출물:</text>
  <text x="510" y="350" class="font-sans small-txt">Model Card / System Card</text>
  <text x="510" y="368" class="font-sans small-txt">Red-Team 리포트</text>

  <line x1="710" y1="284" x2="726" y2="284" stroke="#7c3aed" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  {card(730, 114, 214, 340, "4. Deploy (출시)", "점진적 안전 롤아웃", "투명성 &amp; HITL 적용", "#0d9488", "#f0fdfa", "#5eead4", "Gate 4: Launch Gate")}
  <text x="744" y="206" class="font-sans small-txt">• Shadow / Canary 배포</text>
  <text x="744" y="228" class="font-sans small-txt">• AI 사용 고지 / 워터마크</text>
  <text x="744" y="250" class="font-sans small-txt">• 신뢰도 기반 HITL 라우팅</text>
  <text x="744" y="272" class="font-sans small-txt">• 이의제기/거부권 경로</text>
  <text x="744" y="294" class="font-sans small-txt">• Kill-Switch 동작 검증</text>
  <text x="744" y="330" class="font-sans badge-txt" fill="#0f766e">산출물:</text>
  <text x="744" y="350" class="font-sans small-txt">투명성 고지 UI</text>
  <text x="744" y="368" class="font-sans small-txt">사고 대응 플레이북</text>

  <line x1="944" y1="284" x2="960" y2="284" stroke="#0d9488" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>

  {card(964, 114, 208, 340, "5. Monitor &amp; Retire", "Day-2 상시 감시", "드리프트 대응 및 퇴역", "#d97706", "#fffbeb", "#fcd34d", "Gate 5: Ongoing Audit")}
  <text x="978" y="206" class="font-sans small-txt">• Data / Concept Drift</text>
  <text x="978" y="228" class="font-sans small-txt">• 사후 편향 재측정</text>
  <text x="978" y="250" class="font-sans small-txt">• 중대 사고 규제 보고</text>
  <text x="978" y="272" class="font-sans small-txt">• 정기 재학습/재승인</text>
  <text x="978" y="294" class="font-sans small-txt">• 모델 퇴역 &amp; 데이터 파기</text>
  <text x="978" y="330" class="font-sans badge-txt" fill="#b45309">산출물:</text>
  <text x="978" y="350" class="font-sans small-txt">감사 로그(6개월+ 보관)</text>
  <text x="978" y="368" class="font-sans small-txt">Decommission 인증</text>

  <!-- Bottom: Key Transparency Artifacts -->
  <rect x="28" y="476" width="1144" height="216" rx="14" fill="#ffffff" stroke="#cbd5e1" filter="url(#shadow-sm)"/>
  <text x="48" y="506" class="font-sans card-title">📄 AI 투명성·책임성 핵심 문서 3종 비교 (AIGP 단골 출제)</text>

  {card(48, 524, 352, 148, "Datasheet for Datasets (데이터 시트)", "학습 데이터의 출처·수집 동기·구성·전처리 기록", "결측치, 잠재적 편향, 라이선스 및 사용 제한 명시", "#0284c7", "#f8fafc", "#bae6fd")}
  {card(424, 524, 352, 148, "Model Card / System Card (모델 카드)", "모델 아키텍처, 의도된 사용 범위(Intended Use)", "하위 집단별 성능 편차, 알려진 한계, 오용 경고 수록", "#7c3aed", "#f8fafc", "#ddd6fe")}
  {card(800, 524, 352, 148, "FRIA / AIA / DPIA (영향평가 3종)", "DPIA(개인정보) · AIA(알고리즘 전반 위험)", "FRIA(EU AI Act 고위험 AI 기본권 영향평가 의무)", "#059669", "#f8fafc", "#a7f3d0")}
'''
    write_svg("04-ai-lifecycle-gates.svg", s)


def build_05():
    s = svg_header(
        "Fig 5. 알고리즘 공정성(Fairness) · 설명가능성(XAI) · 인간 감독(HITL) 아키텍처",
        "대리 변수(Proxy) 함정 방어 · 공정성 3대 지표 · 편향 완화 3단계 · SHAP/LIME · 자동화 편향(Rubber-Stamping) 차단 설계",
        1200, 720
    )
    s += f'''
  <!-- Top Left: Fairness Metrics -->
  <rect x="28" y="108" width="564" height="292" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="138" class="font-sans sec-title" fill="#1e40af">1. 공정성 3대 수학적 지표 &amp; 대리 변수(Proxy) 함정</text>

  <rect x="48" y="154" width="524" height="58" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="64" y="176" class="font-sans card-title">Demographic Parity (인구통계학적 동등성)</text>
  <text x="64" y="198" class="font-sans small-txt">집단 간 긍정 판정 비율 자체를 동일하게 맞춤: P(Ŷ=1 | A=0) == P(Ŷ=1 | A=1)</text>

  <rect x="48" y="222" width="524" height="58" rx="8" fill="#f0fdf4" stroke="#6ee7b7"/>
  <text x="64" y="244" class="font-sans card-title">Equal Opportunity (기회 균등 — 채용·대출 심사 핵심!)</text>
  <text x="64" y="266" class="font-sans small-txt">실제 자격 있는 사람(Y=1)의 선발률(TPR)을 집단 간 동일하게 보장</text>

  <rect x="48" y="290" width="524" height="58" rx="8" fill="#faf5ff" stroke="#c4b5fd"/>
  <text x="64" y="312" class="font-sans card-title">Equalized Odds (균등화된 오즈 — 가장 엄격)</text>
  <text x="64" y="334" class="font-sans small-txt">진양성률(TPR)과 오탐율(FPR)을 모두 집단 간 동일하게 일치시킴</text>

  <text x="48" y="378" class="font-sans badge-txt" fill="#b91c1c">⚠️ 함정(Fairness Through Unawareness): 성별·인종 컬럼만 지워도 우편번호 등 Proxy 변수로 차별 재현!</text>

  <!-- Top Right: Bias Mitigation 3 Stages -->
  <rect x="612" y="108" width="560" height="292" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="632" y="138" class="font-sans sec-title" fill="#0f766e">2. 편향 완화 3단계 개입 기법 (Mitigation Pipeline)</text>

  {card(632, 154, 166, 224, "Pre-Processing", "학습 전 데이터 보정", "리샘플링(SMOTE)", "#0284c7", "#eff6ff", "#7dd3fc", "데이터 단계")}
  <text x="646" y="248" class="font-sans small-txt">• 가중치 재조정</text>
  <text x="646" y="268" class="font-sans small-txt">• 소수집단 보강</text>
  <text x="646" y="288" class="font-sans small-txt">• 프록시 변수 점검</text>

  <line x1="798" y1="266" x2="814" y2="266" stroke="#0f766e" stroke-width="2" marker-end="url(#arrow-emerald)"/>

  {card(818, 154, 166, 224, "In-Processing", "학습 중 제약 추가", "손실함수 정규화", "#7c3aed", "#faf5ff", "#c4b5fd", "알고리즘 단계")}
  <text x="832" y="248" class="font-sans small-txt">• Fairness Penalty</text>
  <text x="832" y="268" class="font-sans small-txt">• 적대적 디바이어싱</text>
  <text x="832" y="288" class="font-sans small-txt">• 정확도·공정성 균형</text>

  <line x1="984" y1="266" x2="1000" y2="266" stroke="#0f766e" stroke-width="2" marker-end="url(#arrow-emerald)"/>

  {card(1004, 154, 150, 224, "Post-Processing", "추론 후 임계치 보정", "블랙박스 모델 적용", "#059669", "#f0fdf4", "#6ee7b7", "출력 단계")}
  <text x="1018" y="248" class="font-sans small-txt">• 집단별 Threshold</text>
  <text x="1018" y="268" class="font-sans small-txt">  보정(Calibration)</text>
  <text x="1018" y="288" class="font-sans small-txt">• 임의 할당량 금지</text>

  <!-- Bottom Left: Explainability (XAI) -->
  <rect x="28" y="420" width="564" height="272" rx="14" fill="#fffbeb" stroke="#f59e0b" stroke-width="1.8"/>
  <text x="48" y="450" class="font-sans sec-title" fill="#92400e">3. 설명가능성 (XAI): Global vs Local &amp; White-Box</text>

  {card(48, 466, 252, 206, "Global vs Local (SHAP/LIME)", "Global: 모델 전체 변수 중요도", "Local: 개별 고객 1건 거절 사유", "#d97706", "#ffffff", "#fcd34d", "금융/의료 이의제기 = Local 필수")}
  <text x="62" y="560" class="font-sans small-txt">• Counterfactuals(반사실 설명):</text>
  <text x="62" y="580" class="font-sans small-txt">  "연소득이 500만 원 더 높았다면</text>
  <text x="62" y="598" class="font-sans small-txt">   대출이 승인되었을 것"</text>

  {card(320, 466, 252, 206, "Glass-Box vs Black-Box", "Glass-Box: 의사결정트리/선형회귀", "Black-Box: 딥러닝/대규모 LLM", "#4f46e5", "#ffffff", "#a5b4fc", "법적 투명성 강제 시 Glass-Box")}
  <text x="334" y="560" class="font-sans small-txt">• 성능-해석가능성 트레이드오프</text>
  <text x="334" y="580" class="font-sans small-txt">• 규제 산업은 단순한 해석 가능</text>
  <text x="334" y="598" class="font-sans small-txt">  모델이 오히려 정답인 경우 다수</text>

  <!-- Bottom Right: HITL & Automation Bias -->
  <rect x="612" y="420" width="560" height="272" rx="14" fill="#f0fdf4" stroke="#10b981" stroke-width="1.8"/>
  <text x="632" y="450" class="font-sans sec-title" fill="#065f46">4. 신뢰도 기반 HITL &amp; 자동화 편향(Rubber-Stamping) 방어</text>

  <rect x="632" y="468" width="520" height="92" rx="10" fill="#ffffff" stroke="#6ee7b7"/>
  <text x="648" y="492" class="font-sans card-title">Confidence-Based Routing (100% 전수 검수는 확장성 파괴 = 오답)</text>
  <text x="648" y="516" class="font-sans small-txt">• 고신뢰 저위험 건(≥90%): 자동 처리 + 사후 샘플링 감사 (HOTL: Human-on-the-Loop)</text>
  <text x="648" y="538" class="font-sans small-txt">• 저신뢰(&lt;85%) 또는 고위험 예외 건: 인간 전문가 검토 큐로 자동 라우팅 (HITL)</text>

  <rect x="632" y="574" width="520" height="98" rx="10" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="648" y="598" class="font-sans card-title" fill="#b91c1c">🛡️ Automation Bias &amp; Rubber-Stamping 방지 UX 설계</text>
  <text x="648" y="622" class="font-sans small-txt">• 문제: 검수자가 AI 추천을 읽지도 않고 1초 만에 습관적으로 승인 클릭</text>
  <text x="648" y="644" class="font-sans small-txt">• 해법: 근거 단락 선택 강제(Cognitive Friction) · 확신도 숨김 · 블라인드 오답 테스트 삽입</text>
'''
    write_svg("05-fairness-xai-hitl.svg", s)


def build_06():
    s = svg_header(
        "Fig 6. LLM & Agentic AI 보안 방어 아키텍처 (OWASP Top 10 for LLM)",
        "간접 프롬프트 인젝션 방어 · RAG 문맥 사실성 검증 · 결정론적 에이전트 가드레일(PoLP & Step-Up Auth) · Kill-Switch",
        1200, 720
    )
    s += f'''
  <!-- Main Security Defense Pipeline -->
  <rect x="28" y="108" width="1144" height="316" rx="14" fill="#ffffff" stroke="#cbd5e1" stroke-width="1.8" filter="url(#shadow-sm)"/>
  <text x="48" y="136" class="font-sans sec-title" fill="#0f172a">LLM / AGENTIC AI 심층 방어 파이프라인 (DEFENSE-IN-DEPTH)</text>

  <!-- Input -->
  {card(48, 156, 178, 242, "1. 입력 / 외부 문서", "사용자 프롬프트 +", "이메일·웹·PDF RAG", "#dc2626", "#fef2f2", "#fca5a5", "위협: Prompt Injection")}
  <text x="62" y="250" class="font-sans small-txt">• Direct Jailbreak</text>
  <text x="62" y="272" class="font-sans small-txt">• Indirect Injection</text>
  <text x="62" y="290" class="font-sans small-txt">  (문서 내 숨은 명령)</text>
  <text x="62" y="314" class="font-sans small-txt">• PII / 기밀 유출</text>

  <line x1="226" y1="277" x2="246" y2="277" stroke="#dc2626" stroke-width="2.5" marker-end="url(#arrow-red)"/>

  <!-- Input Guardrail -->
  {card(250, 156, 200, 242, "2. 입력 가드레일", "Spotlighting &amp; 격리", "PII 마스킹 / 탈옥 탐지", "#4f46e5", "#eef2ff", "#818cf8", "Input Policy Engine")}
  <text x="264" y="250" class="font-sans small-txt">• 시스템 지시와 외부</text>
  <text x="264" y="268" class="font-sans small-txt">  데이터 경계(Delimiter)</text>
  <text x="264" y="292" class="font-sans small-txt">• 개인정보 자동 마스킹</text>
  <text x="264" y="316" class="font-sans small-txt">• 토큰 예산/속도 제한</text>

  <line x1="450" y1="277" x2="470" y2="277" stroke="#4f46e5" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  <!-- LLM Core + RAG -->
  {card(474, 156, 200, 242, "3. LLM + RAG 추론", "Zero-Data-Retention", "기본모델 학습 미사용", "#0284c7", "#eff6ff", "#7dd3fc", "PrivateLink + KMS")}
  <text x="488" y="250" class="font-sans small-txt">• RBAC 권한 연동 검색</text>
  <text x="488" y="268" class="font-sans small-txt">  (Document-level ACL)</text>
  <text x="488" y="292" class="font-sans small-txt">• 출처 인용(Citation)</text>
  <text x="488" y="316" class="font-sans small-txt">• Differential Privacy</text>

  <line x1="674" y1="277" x2="694" y2="277" stroke="#0284c7" stroke-width="2.5" marker-end="url(#arrow-indigo)"/>

  <!-- Output & Grounding Guardrail -->
  {card(698, 156, 210, 242, "4. 출력 &amp; 결정론 검증", "Contextual Grounding", "사실성/유해성 차단", "#059669", "#f0fdf4", "#6ee7b7", "Hallucination Filter")}
  <text x="712" y="250" class="font-sans small-txt">• 검색 문서 근거 대조</text>
  <text x="712" y="272" class="font-sans small-txt">• Automated Reasoning</text>
  <text x="712" y="290" class="font-sans small-txt">  (약관/정책 논리 검증)</text>
  <text x="712" y="314" class="font-sans small-txt">• 민감정보 출력 필터링</text>

  <line x1="908" y1="277" x2="928" y2="277" stroke="#059669" stroke-width="2.5" marker-end="url(#arrow-emerald)"/>

  <!-- Agentic Action Gate -->
  {card(932, 156, 220, 242, "5. 에이전트 실행 통제", "Excessive Agency 방어", "최소 권한(PoLP) + 승인", "#d97706", "#fffbeb", "#fcd34d", "Step-Up Authorization")}
  <text x="946" y="250" class="font-sans small-txt">• 기본 Read-Only 권한</text>
  <text x="946" y="272" class="font-sans small-txt">• 고위험 API(송금/삭제)</text>
  <text x="946" y="290" class="font-sans small-txt">  ➔ 인간 단계별 승인</text>
  <text x="946" y="314" class="font-sans small-txt">• 샌드박스 격리 실행</text>

  <!-- Bottom: Supply Chain, Privacy Attacks & Kill-Switch -->
  <rect x="28" y="446" width="560" height="246" rx="14" fill="#fef2f2" stroke="#f87171" stroke-width="1.8"/>
  <text x="48" y="476" class="font-sans card-title" fill="#b91c1c">⚔️ 핵심 AI 보안·프라이버시 공격 4대 유형</text>
  <text x="48" y="506" class="font-sans small-txt">1. <tspan font-weight="700">Data Poisoning &amp; Backdoor</tspan>: 훈련 데이터 오염 ➔ 출처 서명 + Golden Validation Set 검증</text>
  <text x="48" y="536" class="font-sans small-txt">2. <tspan font-weight="700">Membership Inference</tspan>: 특정 개인 데이터가 학습에 쓰였는지 추론 ➔ 차등 프라이버시(DP)</text>
  <text x="48" y="566" class="font-sans small-txt">3. <tspan font-weight="700">Model Inversion / Extraction</tspan>: 반복 질의로 원본 데이터·가중치 복원 ➔ Rate Limit &amp; Logits 제한</text>
  <text x="48" y="596" class="font-sans small-txt">4. <tspan font-weight="700">RAG ACL Leak (권한 누수)</tspan>: 임원용 기밀 문서를 일반 직원 챗봇이 검색 ➔ 검색 전 권한 필터링</text>
  <text x="48" y="636" class="font-mono mono-lbl" fill="#7f1d1d">방어 핵심: 확률적 LLM에 보안 판단을 맡기지 말고 결정론적(Deterministic) 정책 엔진으로 강제!</text>

  <rect x="608" y="446" width="564" height="246" rx="14" fill="#f0fdf4" stroke="#34d399" stroke-width="1.8"/>
  <text x="628" y="476" class="font-sans card-title" fill="#065f46">🚨 프로덕션 사고 대응: Kill-Switch &amp; 규제 보고</text>
  <text x="628" y="506" class="font-sans small-txt">• <tspan font-weight="700">Kill-Switch &amp; Circuit Breaker</tspan>: 심각한 환각·기밀 유출·토큰 폭주 감지 시</text>
  <text x="638" y="526" class="font-sans small-txt">재배포 없이 1초 내 AI 경로를 차단하고 기존 안전한 규칙 기반 시스템/상담원으로 우회</text>
  <text x="628" y="558" class="font-sans small-txt">• <tspan font-weight="700">EU AI Act 중대 사고 보고 기한</tspan>: 사망·중대 인권 침해 발생 시 인지 후 <tspan font-weight="700" fill="#b91c1c">최대 15일</tspan></text>
  <text x="638" y="578" class="font-sans small-txt">(광범위 침해/핵심 인프라 중단은 <tspan font-weight="700" fill="#b91c1c">2일</tspan>, 사망 사고는 <tspan font-weight="700" fill="#b91c1c">10일</tspan> 내) 관할 당국 통보 의무</text>
  <text x="628" y="610" class="font-sans small-txt">• <tspan font-weight="700">GDPR 개인정보 유출</tspan>: 인지 후 <tspan font-weight="700" fill="#1e40af">72시간 이내</tspan> 감독기구 보고 (한국 PIPA도 72시간 기준)</text>
  <text x="628" y="642" class="font-mono mono-lbl" fill="#065f46">Graceful Degradation + Blameless Post-Mortem ➔ Lessons Learned 자산화</text>
'''
    write_svg("06-llm-agent-security.svg", s)


if __name__ == "__main__":
    build_01()
    build_02()
    build_03()
    build_04()
    build_05()
    build_06()
    print("All 6 AIGP SVG illustrations generated successfully!")
