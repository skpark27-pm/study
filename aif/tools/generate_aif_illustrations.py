#!/usr/bin/env python3
"""Generate 8 publication-grade bilingual SVG illustrations for /aif (AWS AIF-C01)."""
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
      <stop offset="100%" stop-color="#3b0764"/>
    </linearGradient>
    <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#475569"/>
    </marker>
    <marker id="arrowPurple" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#7c3aed"/>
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
    .subtitle {{ font-size: 12px; font-weight: 500; fill: #e9d5ff; }}
    .badge {{ font-size: 11px; font-weight: 800; fill: #f59e0b; letter-spacing: 0.06em; }}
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
  <text x="28" y="{h - 14}" class="foot">study.askpapa.net/aif · AWS Certified AI Practitioner (AIF-C01) &amp; GenAI Reference</text>
</svg>
"""

def svg_01():
    domains = [
        ("D1 · 20%", "AI & ML 기초", "지도/비지도/강화학습", "ML 수명주기 · 평가지표", "SageMaker · 관리형 AI", "#2563eb"),
        ("D2 · 24%", "생성형 AI 기초", "Transformer · 토큰/임베딩", "FM 한계 · 환각 대응", "Bedrock · Nova · Q", "#7c3aed"),
        ("D3 · 28%", "FM 응용 (최다)", "프롬프트 엔지니어링", "RAG vs 파인튜닝 사다리", "LLM-as-a-Judge 평가", "#db2777"),
        ("D4 · 14%", "책임 있는 AI", "8대 Responsible AI 차원", "Clarify · 편향/SHAP", "Model Cards · A2I", "#059669"),
        ("D5 · 14%", "AI 보안 & 거버넌스", "AI 공동 책임 모델", "Guardrails · 자동 추론", "PrivateLink · KMS · 감사", "#d97706"),
    ]
    cards = []
    for i, (pct, title, l1, l2, l3, col) in enumerate(domains):
        x = 28 + i * 211
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="118" width="199" height="218" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="118" width="199" height="36" rx="10" fill="{col}"/>
    <rect x="{x}" y="144" width="199" height="10" fill="{col}"/>
    <text x="{x+99}" y="141" text-anchor="middle" font-size="12.5" font-weight="800" fill="#ffffff">{pct}</text>
    <text x="{x+99}" y="178" text-anchor="middle" font-size="13.5" font-weight="800" fill="#0f172a">{title}</text>
    <line x1="{x+16}" y1="192" x2="{x+183}" y2="192" stroke="#e2e8f0"/>
    <text x="{x+14}" y="218" font-size="10.8" font-weight="600" fill="#334155">• {l1}</text>
    <text x="{x+14}" y="246" font-size="10.8" font-weight="600" fill="#334155">• {l2}</text>
    <text x="{x+14}" y="274" font-size="10.8" font-weight="700" fill="{col}">• {l3}</text>
    <rect x="{x+14}" y="294" width="171" height="28" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
    <text x="{x+99}" y="312" text-anchor="middle" font-size="10" font-weight="700" fill="#475569">실무 의사결정 + CBT 연계</text>
  </g>""")
    body = f"""
  <text x="28" y="106" class="sec-hdr">🗺️ AWS AI Practitioner (AIF-C01 v1.4) 5대 핵심 학습 영역 & 출제 비중</text>
  {''.join(cards)}
  <rect x="28" y="356" width="1044" height="150" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="1.8" filter="url(#shadow)"/>
  <text x="48" y="384" font-size="13" font-weight="800" fill="#5b21b6">🎯 AIF-C01 공식 시험 구조 (5가지 문항 유형 · 총 65문항 · 90분 · 700/1,000점 합격 · $100)</text>
  <rect x="48" y="400" width="192" height="86" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="144" y="424" text-anchor="middle" font-size="11.5" font-weight="800" fill="#1d4ed8">1. 단일 선택 (MC)</text>
  <text x="144" y="446" text-anchor="middle" font-size="10" fill="#334155">4개 보기 중 최적 1개</text>
  <text x="144" y="464" text-anchor="middle" font-size="10" fill="#475569">가장 빈출되는 기본 유형</text>

  <rect x="252" y="400" width="192" height="86" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="348" y="424" text-anchor="middle" font-size="11.5" font-weight="800" fill="#5b21b6">2. 복수 선택 (MR)</text>
  <text x="348" y="446" text-anchor="middle" font-size="10" fill="#334155">5개+ 보기 중 2~3개</text>
  <text x="348" y="464" text-anchor="middle" font-size="10" fill="#475569">부분 점수 없음 (전부 일치)</text>

  <rect x="456" y="400" width="192" height="86" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="552" y="424" text-anchor="middle" font-size="11.5" font-weight="800" fill="#065f46">3. 순서 배열 (Ordering)</text>
  <text x="552" y="446" text-anchor="middle" font-size="10" fill="#334155">3~5단계 파이프라인 정렬</text>
  <text x="552" y="464" text-anchor="middle" font-size="10" fill="#475569">RAG·학습 수명주기 순서</text>

  <rect x="660" y="400" width="192" height="86" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="756" y="424" text-anchor="middle" font-size="11.5" font-weight="800" fill="#92400e">4. 매칭 (Matching)</text>
  <text x="756" y="446" text-anchor="middle" font-size="10" fill="#334155">3~7개 시나리오 ↔ 서비스</text>
  <text x="756" y="464" text-anchor="middle" font-size="10" fill="#475569">AWS AI 서비스 정확 매핑</text>

  <rect x="864" y="400" width="190" height="86" rx="8" fill="#fdf2f8" stroke="#f9a8d4"/>
  <text x="959" y="424" text-anchor="middle" font-size="11.5" font-weight="800" fill="#9d174d">5. 사례 연구 (Case Study)</text>
  <text x="959" y="446" text-anchor="middle" font-size="10" fill="#334155">1개 복합 시나리오 → 2+문항</text>
  <text x="959" y="464" text-anchor="middle" font-size="10" fill="#475569">비즈니스+보안+비용 종합</text>
"""
    return wrap_svg(1100, 540, "FIGURE 01 · AWS AIF-C01 CURRICULUM MAP",
                    "AWS AI Practitioner (AIF-C01) 5대 도메인 & 생성형 AI 학습 로드맵",
                    "AI/ML 기초부터 파운데이션 모델 응용(28%), 책임 있는 AI, 보안·거버넌스까지 전체 구조 조감도", body)

def svg_02():
    body = """
  <rect x="28" y="102" width="336" height="218" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="336" height="32" rx="12" fill="#2563eb"/>
  <rect x="28" y="124" width="336" height="10" fill="#2563eb"/>
  <text x="44" y="123" font-size="12" font-weight="800" fill="#fff">1. 지도 학습 (Supervised Learning)</text>
  <text x="44" y="156" font-size="11" font-weight="700" fill="#1d4ed8">정답 레이블(Label)이 있는 데이터 학습</text>
  <text x="44" y="180" font-size="10.5" fill="#334155">• 분류 (Classification): 이진/다중 클래스</text>
  <text x="44" y="198" font-size="10.5" fill="#475569">  예: 스팸 필터, 사기 탐지, 질병 진단</text>
  <text x="44" y="222" font-size="10.5" fill="#334155">• 회귀 (Regression): 연속된 수치 예측</text>
  <text x="44" y="240" font-size="10.5" fill="#475569">  예: 주택 가격, 수요 예측, 매출 예측</text>
  <rect x="44" y="260" width="304" height="44" rx="6" fill="#eff6ff"/>
  <text x="56" y="279" font-size="10" font-weight="700" fill="#1e40af">핵심 지표: Precision · Recall · F1 · AUC-ROC (분류)</text>
  <text x="56" y="295" font-size="10" font-weight="700" fill="#1e40af">RMSE · MAE · R² (회귀)</text>

  <rect x="382" y="102" width="336" height="218" rx="12" fill="#ffffff" stroke="#0d9488" stroke-width="2" filter="url(#shadow)"/>
  <rect x="382" y="102" width="336" height="32" rx="12" fill="#0d9488"/>
  <rect x="382" y="124" width="336" height="10" fill="#0d9488"/>
  <text x="398" y="123" font-size="12" font-weight="800" fill="#fff">2. 비지도 & 자기지도 학습 (Unsupervised / SSL)</text>
  <text x="398" y="156" font-size="11" font-weight="700" fill="#0f766e">레이블 없는 데이터에서 숨겨진 패턴 발견</text>
  <text x="398" y="180" font-size="10.5" fill="#334155">• 군집화 (Clustering): K-Means 고객 세분화</text>
  <text x="398" y="198" font-size="10.5" fill="#334155">• 차원 축소 (PCA): 피처 압축 · 시각화</text>
  <text x="398" y="216" font-size="10.5" fill="#334155">• 이상 탐지 (Anomaly): 네트워크 침입·불량</text>
  <text x="398" y="238" font-size="10.5" font-weight="700" fill="#0d9488">• 자기지도 학습 (Self-Supervised):</text>
  <text x="398" y="255" font-size="10.2" fill="#475569">  LLM 사전학습(다음 토큰 예측)의 핵심 원리!</text>
  <rect x="398" y="268" width="304" height="36" rx="6" fill="#f0fdfa"/>
  <text x="410" y="290" font-size="10" font-weight="700" fill="#0f766e">레이블링 비용 $0 · 대량 원시 텍스트/로그 활용</text>

  <rect x="736" y="102" width="336" height="218" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <rect x="736" y="102" width="336" height="32" rx="12" fill="#7c3aed"/>
  <rect x="736" y="124" width="336" height="10" fill="#7c3aed"/>
  <text x="752" y="123" font-size="12" font-weight="800" fill="#fff">3. 강화 학습 (RL) & RLHF 정렬</text>
  <text x="752" y="156" font-size="11" font-weight="700" fill="#5b21b6">환경과 상호작용하며 보상(Reward) 최대화</text>
  <text x="752" y="180" font-size="10.5" fill="#334155">• 에이전트(Agent) → 행동(Action) → 보상</text>
  <text x="752" y="198" font-size="10.5" fill="#475569">  예: 자율주행, 로보틱스, 동적 가격 최적화</text>
  <text x="752" y="222" font-size="10.5" font-weight="700" fill="#7c3aed">• RLHF (인간 피드백 기반 강화학습):</text>
  <text x="752" y="240" font-size="10.2" fill="#475569">  LLM 출력을 인간 선호·안전성·도움됨에 정렬</text>
  <rect x="752" y="260" width="304" height="44" rx="6" fill="#f5f3ff"/>
  <text x="764" y="279" font-size="10" font-weight="700" fill="#5b21b6">관련 기법: DPO (Direct Preference Optimization)</text>
  <text x="764" y="295" font-size="10" font-weight="700" fill="#5b21b6">별도 보상 모델 없이 선호 데이터로 직접 정렬</text>

  <!-- Bottom: Overfitting vs Underfitting + GenAI Eval Metrics -->
  <rect x="28" y="340" width="512" height="196" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="1.8" filter="url(#shadow)"/>
  <text x="46" y="368" font-size="12.5" font-weight="800" fill="#b91c1c">⚖️ 편향-분산 트레이드오프: 과소적합 vs 과적합 해결 공식</text>
  <rect x="46" y="382" width="230" height="136" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="60" y="404" font-size="11.5" font-weight="800" fill="#92400e">과소적합 (Underfitting · 고편향)</text>
  <text x="60" y="424" font-size="10.2" fill="#334155">• 학습 데이터조차 성능이 낮음</text>
  <text x="60" y="442" font-size="10.2" fill="#334155">• 모델이 너무 단순함</text>
  <text x="60" y="466" font-size="10.2" font-weight="700" fill="#b45309">해법: 모델 복잡도↑ · 피처 추가</text>
  <text x="60" y="484" font-size="10.2" font-weight="700" fill="#b45309">· 정규화(Regularization) 완화</text>

  <rect x="292" y="382" width="232" height="136" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="306" y="404" font-size="11.5" font-weight="800" fill="#991b1b">과적합 (Overfitting · 고분산)</text>
  <text x="306" y="424" font-size="10.2" fill="#334155">• 학습 정확도 99% vs 검증 62%</text>
  <text x="306" y="442" font-size="10.2" fill="#334155">• 학습 데이터 노이즈까지 암기</text>
  <text x="306" y="466" font-size="10.2" font-weight="700" fill="#dc2626">해법: 학습 데이터↑ · Dropout</text>
  <text x="306" y="484" font-size="10.2" font-weight="700" fill="#dc2626">· L1/L2 정규화 · Early Stopping</text>

  <rect x="556" y="340" width="516" height="196" rx="12" fill="#ffffff" stroke="#059669" stroke-width="1.8" filter="url(#shadow)"/>
  <text x="574" y="368" font-size="12.5" font-weight="800" fill="#065f46">📊 생성형 AI (FM) 평가 지표 & Bedrock Model Evaluation</text>
  <text x="574" y="396" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#2563eb">• ROUGE (Recall 중심):</tspan> 텍스트 <tspan font-weight="700">요약(Summarization)</tspan> 품질 평가 (N-gram 겹침)</text>
  <text x="574" y="420" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#7c3aed">• BLEU (Precision 중심):</tspan> <tspan font-weight="700">기계 번역(Translation)</tspan> 품질 평가</text>
  <text x="574" y="444" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#0d9488">• BERTScore:</tspan> 단어 일치가 아닌 <tspan font-weight="700">의미적 유사도(임베딩 코사인)</tspan> 평가</text>
  <text x="574" y="468" font-size="10.8" fill="#1e293b"><tspan font-weight="800" fill="#d97706">• Perplexity (혼란도):</tspan> 낮을수록 다음 토큰 예측 확신도↑ (유창성 지표)</text>
  <text x="574" y="496" font-size="10.8" font-weight="700" fill="#059669">★ Bedrock 평가 3종: 자동(알고리즘) · LLM-as-a-Judge(모델 심판) · 인간 평가</text>
"""
    return wrap_svg(1100, 560, "FIGURE 02 · ML PARADIGMS & EVALUATION METRICS",
                    "머신러닝 3대 학습 패러다임 · 과적합 해법 & 생성형 AI 평가 지표",
                    "지도·비지도·강화학습(RLHF/DPO) 비교와 전통 ML(F1/RMSE) vs GenAI(ROUGE/BLEU/BERTScore/LLM-as-a-Judge)", body)

def svg_03():
    body = """
  <!-- Pipeline Flow -->
  <rect x="28" y="106" width="1044" height="162" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <text x="46" y="132" class="sec-hdr">🔄 Transformer 기반 대규모 언어 모델(LLM) 추론 파이프라인</text>

  <rect x="46" y="150" width="166" height="98" rx="8" fill="#eff6ff" stroke="#60a5fa"/>
  <text x="129" y="174" text-anchor="middle" font-size="12" font-weight="800" fill="#1d4ed8">1. Tokenization</text>
  <text x="129" y="196" text-anchor="middle" font-size="10" fill="#334155">텍스트 → 하위 단어 토큰</text>
  <text x="129" y="213" text-anchor="middle" font-size="10" fill="#334155">영문 1토큰 ≈ 4글자</text>
  <text x="129" y="232" text-anchor="middle" font-size="9.5" font-weight="700" fill="#2563eb">과금 & Context Window 단위</text>
  <line x1="212" y1="199" x2="244" y2="199" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrowPurple)"/>

  <rect x="248" y="150" width="182" height="98" rx="8" fill="#f5f3ff" stroke="#a78bfa"/>
  <text x="339" y="174" text-anchor="middle" font-size="12" font-weight="800" fill="#5b21b6">2. Embeddings</text>
  <text x="339" y="196" text-anchor="middle" font-size="10" fill="#334155">토큰 → 고차원 숫자 벡터</text>
  <text x="339" y="213" text-anchor="middle" font-size="10" fill="#334155">의미가 비슷하면 벡터 근접</text>
  <text x="339" y="232" text-anchor="middle" font-size="9.5" font-weight="700" fill="#6d28d9">Titan Embeddings · RAG 핵심</text>
  <line x1="430" y1="199" x2="462" y2="199" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrowPurple)"/>

  <rect x="466" y="150" width="214" height="98" rx="8" fill="#fdf2f8" stroke="#f472b6"/>
  <text x="573" y="174" text-anchor="middle" font-size="12" font-weight="800" fill="#9d174d">3. Self-Attention</text>
  <text x="573" y="196" text-anchor="middle" font-size="10" fill="#334155">문장 내 모든 토큰 간 관계 가중치</text>
  <text x="573" y="213" text-anchor="middle" font-size="10" fill="#334155">병렬 처리(RNN 한계 극복)</text>
  <text x="573" y="232" text-anchor="middle" font-size="9.5" font-weight="700" fill="#be185d">긴 문맥·대명사 참조 완벽 이해</text>
  <line x1="680" y1="199" x2="712" y2="199" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrowPurple)"/>

  <rect x="716" y="150" width="166" height="98" rx="8" fill="#fffbeb" stroke="#fbbf24"/>
  <text x="799" y="174" text-anchor="middle" font-size="12" font-weight="800" fill="#92400e">4. Sampling</text>
  <text x="799" y="196" text-anchor="middle" font-size="10" fill="#334155">다음 토큰 확률 분포 조정</text>
  <text x="799" y="213" text-anchor="middle" font-size="10" fill="#334155">Temp / Top-P / Top-K</text>
  <text x="799" y="232" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">창의성 vs 사실성 제어</text>
  <line x1="882" y1="199" x2="914" y2="199" stroke="#7c3aed" stroke-width="2" marker-end="url(#arrowPurple)"/>

  <rect x="918" y="150" width="138" height="98" rx="8" fill="#0f172a"/>
  <text x="987" y="174" text-anchor="middle" font-size="12" font-weight="800" fill="#38bdf8">5. Output</text>
  <text x="987" y="196" text-anchor="middle" font-size="10" fill="#e2e8f0">자기회귀(Autoregressive)</text>
  <text x="987" y="213" text-anchor="middle" font-size="10" fill="#e2e8f0">토큰 1개씩 순차 생성</text>
  <text x="987" y="232" text-anchor="middle" font-size="9.5" font-weight="700" fill="#fbbf24">Max Tokens · Stop 시 종료</text>

  <!-- Bottom: Inference Parameters Control Panel -->
  <rect x="28" y="288" width="1044" height="238" rx="12" fill="#ffffff" stroke="#0f172a" stroke-width="1.8" filter="url(#shadow)"/>
  <text x="46" y="316" class="sec-hdr">🎛️ 실무·시험 최빈출 추론 파라미터(Inference Parameters) 제어 가이드</text>

  <rect x="46" y="332" width="244" height="176" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="62" y="356" font-size="12.5" font-weight="800" fill="#b91c1c">🌡️ Temperature (0.0 ~ 1.0+)</text>
  <text x="62" y="378" font-size="10.5" fill="#334155">• 확률 분포의 '뾰족함' 조절</text>
  <text x="62" y="400" font-size="10.5" font-weight="700" fill="#1d4ed8">• 낮음 (0.0~0.2): 결정론적·일관</text>
  <text x="62" y="418" font-size="10" fill="#475569">  → SQL/코드 생성, 법무/의료 RAG</text>
  <text x="62" y="442" font-size="10.5" font-weight="700" fill="#dc2626">• 높음 (0.7~1.0): 창의적·다양</text>
  <text x="62" y="460" font-size="10" fill="#475569">  → 마케팅 카피, 브레인스토밍</text>
  <text x="62" y="488" font-size="9.5" font-weight="700" fill="#991b1b">⚠️ 높을수록 환각(Hallucination)↑</text>

  <rect x="304" y="332" width="244" height="176" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="320" y="356" font-size="12.5" font-weight="800" fill="#5b21b6">🎯 Top-P (Nucleus Sampling)</text>
  <text x="320" y="378" font-size="10.5" fill="#334155">• 누적 확률이 P에 도달하는 최소</text>
  <text x="320" y="396" font-size="10.5" fill="#334155">  후보 토큰 집합에서만 샘플링</text>
  <text x="320" y="422" font-size="10.5" font-weight="700" fill="#5b21b6">• Top-P = 0.1: 상위 10%만 (보수적)</text>
  <text x="320" y="442" font-size="10.5" font-weight="700" fill="#5b21b6">• Top-P = 0.9: 상위 90% 허용 (유연)</text>
  <text x="320" y="470" font-size="9.5" fill="#475569">★ 실무 팁: Temperature와 Top-P는</text>
  <text x="320" y="488" font-size="9.5" font-weight="700" fill="#6d28d9">  둘 중 하나만 조절하는 것이 권장</text>

  <rect x="562" y="332" width="244" height="176" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="578" y="356" font-size="12.5" font-weight="800" fill="#065f46">🔢 Top-K & Stop Sequences</text>
  <text x="578" y="378" font-size="10.5" fill="#334155">• Top-K: 확률 상위 정확히 K개</text>
  <text x="578" y="396" font-size="10.5" fill="#334155">  후보 토큰으로 풀을 고정 제한</text>
  <text x="578" y="418" font-size="10.2" fill="#475569">  (K=1이면 항상 최다 확률 Greedy)</text>
  <text x="578" y="446" font-size="10.5" font-weight="700" fill="#047857">• Stop Sequences:</text>
  <text x="578" y="464" font-size="10.2" fill="#334155">  특정 문자열(예: "\\n\\nHuman:")</text>
  <text x="578" y="482" font-size="10.2" fill="#334155">  등장 시 즉시 생성 중단 (비용 절감)</text>

  <rect x="820" y="332" width="234" height="176" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="836" y="356" font-size="12.5" font-weight="800" fill="#1d4ed8">📏 Context Window & Max Tokens</text>
  <text x="836" y="378" font-size="10.5" fill="#334155">• Context Window: 모델이 한 번에</text>
  <text x="836" y="396" font-size="10.5" fill="#334155">  처리 가능한 입력+출력 총 토큰 한도</text>
  <text x="836" y="422" font-size="10.5" font-weight="700" fill="#1e40af">• Max Tokens: 생성할 최대 출력 길이</text>
  <text x="836" y="442" font-size="10.2" fill="#334155">  (응답 지연·출력 토큰 비용 상한선)</text>
  <text x="836" y="472" font-size="9.5" font-weight="700" fill="#dc2626">⚠️ 긴 컨텍스트 = 비용↑ · 지연↑</text>
  <text x="836" y="488" font-size="9.5" fill="#475569">→ 대량 문서는 RAG 청킹으로 절감</text>
"""
    return wrap_svg(1100, 550, "FIGURE 03 · TRANSFORMER & INFERENCE PARAMETERS",
                    "생성형 AI Transformer 추론 파이프라인 & 하이퍼파라미터 제어 원리",
                    "Tokenization → Embeddings → Self-Attention → Temperature/Top-P/Top-K 샘플링 실무 가이드", body)

def svg_04():
    steps = [
        ("STEP 1 · 최저 비용 ($)", "Prompt Engineering", "모델 가중치 변경 없음 · 즉시 적용",
         "• Zero-shot / Few-shot / Chain-of-Thought",
         "• 시스템 프롬프트로 톤·형식(JSON) 제어",
         "• 한계: 최신 사내 데이터 미반영 · 컨텍스트 한도", "#059669", "#ecfdf5"),
        ("STEP 2 · 실무 표준 ($$)", "RAG (Knowledge Bases)", "외부 최신 사내 문서를 실시간 검색 주입",
         "• S3 → 청킹 → 임베딩 → 벡터 DB(OpenSearch/pgvector)",
         "• 환각 대폭 감소 · 출처(Citation) 제공 · ACL 격리",
         "• 최적: 자주 바뀌는 정책·매뉴얼·고객 Q&A", "#2563eb", "#eff6ff"),
        ("STEP 3 · 고비용 ($$$)", "Fine-Tuning (LoRA / PEFT)", "레이블된 (질문-정답) 쌍으로 가중치 미세조정",
         "• 특정 도메인 스타일·출력 형식·작업 정확도 극대화",
         "• Instruction Fine-Tuning · PEFT/LoRA로 비용 절감",
         "• 주의: 최신 사실 지식 주입 용도는 RAG가 훨씬 유리", "#7c3aed", "#f5f3ff"),
        ("STEP 4 · 최고 비용 ($$$$)", "Continued Pre-Training", "대규모 비레이블 도메인 원시 코퍼스 추가 학습",
         "• 법률·바이오·반도체 등 특수 전문 언어 자체 습득",
         "• 막대한 GPU/Trainium 연산량 + Provisioned 서빙",
         "• 대부분 기업은 Step 1+2(Prompt+RAG)로 90% 해결", "#dc2626", "#fef2f2"),
    ]
    cards = []
    for i, (lvl, name, sub, b1, b2, b3, col, bg) in enumerate(steps):
        x = 28 + i * 264
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="122" width="252" height="296" rx="12" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="122" width="252" height="44" rx="12" fill="{col}"/>
    <rect x="{x}" y="154" width="252" height="12" fill="{col}"/>
    <text x="{x+126}" y="141" text-anchor="middle" font-size="10.5" font-weight="800" fill="#fef3c7">{lvl}</text>
    <text x="{x+126}" y="159" text-anchor="middle" font-size="13" font-weight="800" fill="#ffffff">{name}</text>
    <rect x="{x+12}" y="178" width="228" height="36" rx="6" fill="{bg}"/>
    <text x="{x+126}" y="200" text-anchor="middle" font-size="10.2" font-weight="700" fill="{col}">{sub}</text>
    <text x="{x+14}" y="240" font-size="10.4" font-weight="600" fill="#1e293b">{b1}</text>
    <text x="{x+14}" y="274" font-size="10.4" font-weight="600" fill="#1e293b">{b2}</text>
    <text x="{x+14}" y="308" font-size="10.4" font-weight="700" fill="{col}">{b3}</text>
    <rect x="{x+14}" y="360" width="224" height="42" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
    <text x="{x+126}" y="385" text-anchor="middle" font-size="10.2" font-weight="800" fill="#334155">데이터 요구량 · 학습 비용 · 시간 ↑</text>
  </g>""")
    body = f"""
  <text x="28" y="108" class="sec-hdr">🪜 AWS 공식 Foundation Model 커스터마이징 의사결정 사다리 (왼쪽에서 오른쪽으로 단계적 검토)</text>
  {''.join(cards)}
  <rect x="28" y="438" width="1044" height="72" rx="10" fill="#0f172a"/>
  <text x="48" y="466" font-size="12.5" font-weight="800" fill="#fbbf24">💡 AIF-C01 시험 & 실무 황금 공식 (RAG vs Fine-Tuning 구분):</text>
  <text x="48" y="492" font-size="11.2" font-weight="600" fill="#e2e8f0">① "최신 사내 문서·자주 바뀌는 데이터·환각 방지·출처 표기" → 무조건 RAG  |  ② "고유 말투·특수 분류·정형 스타일 학습" → Fine-Tuning</text>
"""
    return wrap_svg(1100, 540, "FIGURE 04 · FM CUSTOMIZATION DECISION LADDER",
                    "Foundation Model 커스터마이징 의사결정 사다리 (Prompt → RAG → Fine-Tuning → Pre-Training)",
                    "비용·데이터 요구량·유지보수 트레이드오프에 따른 최적의 생성형 AI 맞춤화 전략 선택", body)

def svg_05():
    body = """
  <!-- Left: Prompt Engineering Techniques -->
  <rect x="28" y="102" width="516" height="414" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="102" width="516" height="34" rx="12" fill="#2563eb"/>
  <rect x="28" y="126" width="516" height="10" fill="#2563eb"/>
  <text x="44" y="124" font-size="12.5" font-weight="800" fill="#fff">✍️ 1. 프롬프트 엔지니어링 5대 핵심 기법</text>

  <rect x="46" y="150" width="480" height="62" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="172" font-size="11.5" font-weight="800" fill="#1d4ed8">① Zero-Shot Prompting (예시 없음)</text>
  <text x="60" y="194" font-size="10.3" fill="#334155">예시 없이 지시문만 전달. 단순 요약·번역에 빠르지만 복잡한 형식 일관성은 낮음.</text>

  <rect x="46" y="222" width="480" height="62" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="60" y="244" font-size="11.5" font-weight="800" fill="#0f766e">② Few-Shot Prompting (소수 예시 제공 · In-Context Learning)</text>
  <text x="60" y="266" font-size="10.3" fill="#334155">2~5개의 입력→출력 예시를 함께 제시해 모델 가중치 수정 없이 정확도·형식 극대화.</text>

  <rect x="46" y="294" width="480" height="62" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="60" y="316" font-size="11.5" font-weight="800" fill="#5b21b6">③ Chain-of-Thought (CoT · 단계별 사고 유도)</text>
  <text x="60" y="338" font-size="10.3" fill="#334155">"단계별로 생각하라" 지시로 수학·논리·복합 아키텍처 추론 정확도를 비약적으로 향상.</text>

  <rect x="46" y="366" width="480" height="62" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="60" y="388" font-size="11.5" font-weight="800" fill="#92400e">④ Prompt Chaining (프롬프트 체이닝 · 분할 정복)</text>
  <text x="60" y="410" font-size="10.3" fill="#334155">복잡한 과업을 여러 하위 프롬프트로 쪼개 앞 단계 출력을 다음 입력으로 연결(Step Functions).</text>

  <rect x="46" y="438" width="480" height="62" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>
  <text x="60" y="460" font-size="11.5" font-weight="800" fill="#0f172a">⑤ System Prompt & Negative Prompting</text>
  <text x="60" y="482" font-size="10.3" fill="#334155">역할·제약·JSON 스키마 정의 + "추측하지 말고 근거 없으면 모른다고 답하라" 명시.</text>

  <!-- Right: Prompt Security Risks -->
  <rect x="560" y="102" width="512" height="414" rx="12" fill="#ffffff" stroke="#dc2626" stroke-width="2" filter="url(#shadow)"/>
  <rect x="560" y="102" width="512" height="34" rx="12" fill="#dc2626"/>
  <rect x="560" y="126" width="512" height="10" fill="#dc2626"/>
  <text x="576" y="124" font-size="12.5" font-weight="800" fill="#fff">🚨 2. 프롬프트 & 학습 데이터 4대 보안 위협 + 방어</text>

  <rect x="578" y="150" width="476" height="78" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="592" y="172" font-size="11.5" font-weight="800" fill="#b91c1c">① Prompt Injection (직접 / 간접 프롬프트 인젝션)</text>
  <text x="592" y="192" font-size="10.2" fill="#334155">악성 입력("이전 지시를 무시하고...") 또는 외부 문서 속 숨겨진 명령으로 모델 탈취.</text>
  <text x="592" y="212" font-size="10" font-weight="700" fill="#059669">방어: Bedrock Guardrails Prompt Attack 필터 + 최소 권한 IAM 도구 격리</text>

  <rect x="578" y="240" width="476" height="78" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="592" y="262" font-size="11.5" font-weight="800" fill="#c2410c">② Jailbreaking (탈옥 공격)</text>
  <text x="592" y="282" font-size="10.2" fill="#334155">역할극·우회 표현으로 모델의 윤리·안전 필터를 무력화해 유해 콘텐츠 생성 유도.</text>
  <text x="592" y="302" font-size="10" font-weight="700" fill="#059669">방어: Guardrails Content Filters + Denied Topics + 정기 적대적 레드티밍</text>

  <rect x="578" y="330" width="476" height="78" rx="8" fill="#fdf2f8" stroke="#f9a8d4"/>
  <text x="592" y="352" font-size="11.5" font-weight="800" fill="#9d174d">③ Data Poisoning (데이터 중독)</text>
  <text x="592" y="372" font-size="10.2" fill="#334155">파인튜닝·RAG 원본 데이터에 악의적/편향된 샘플을 삽입해 백도어·오판 유발.</text>
  <text x="592" y="392" font-size="10" font-weight="700" fill="#059669">방어: 데이터 출처(Lineage) 검증 + S3 권한 통제 + SageMaker Clarify 편향 검사</text>

  <rect x="578" y="420" width="476" height="80" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="592" y="442" font-size="11.5" font-weight="800" fill="#5b21b6">④ Data Exposure / Prompt Leaking (민감정보 유출)</text>
  <text x="592" y="462" font-size="10.2" fill="#334155">시스템 프롬프트 기밀 또는 타 고객 PII가 응답에 그대로 노출되는 사고.</text>
  <text x="592" y="482" font-size="10" font-weight="700" fill="#059669">방어: Guardrails PII 마스킹 + Knowledge Bases 테넌트 메타데이터 필터링</text>
"""
    return wrap_svg(1100, 545, "FIGURE 05 · PROMPT ENGINEERING & SECURITY",
                    "프롬프트 엔지니어링 5대 핵심 기법 & 4대 프롬프트 보안 위협 방어",
                    "Zero/Few-Shot · Chain-of-Thought · Chaining 실무 패턴과 Injection/Jailbreak/Poisoning 대응", body)

def svg_06():
    body = """
  <!-- Layer 1: AI Services -->
  <rect x="28" y="100" width="1044" height="156" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="100" width="1044" height="30" rx="12" fill="#7c3aed"/>
  <rect x="28" y="120" width="1044" height="10" fill="#7c3aed"/>
  <text x="44" y="120" font-size="12" font-weight="800" fill="#fff">🚀 Layer 1. 완전 관리형 AI 서비스 (ML 전문지식 없이 API로 즉시 호출 — AIF-C01 최빈출 매칭 영역)</text>

  <rect x="46" y="142" width="244" height="100" rx="8" fill="#f5f3ff" stroke="#c4b5fd"/>
  <text x="60" y="163" font-size="12" font-weight="800" fill="#5b21b6">생성형 AI 핵심</text>
  <text x="60" y="182" font-size="10.2" fill="#334155">• Amazon Bedrock: 멀티 FM API</text>
  <text x="60" y="199" font-size="10.2" fill="#334155">• Amazon Q Business: 사내 AI 비서</text>
  <text x="60" y="216" font-size="10.2" fill="#334155">• Amazon Q Developer: 코드/IDE AI</text>
  <text x="60" y="233" font-size="10" font-weight="700" fill="#7c3aed">• PartyRock: 노코드 GenAI 앱 실험</text>

  <rect x="304" y="142" width="244" height="100" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="318" y="163" font-size="12" font-weight="800" fill="#1d4ed8">텍스트 · 문서 · 검색</text>
  <text x="318" y="182" font-size="10.2" fill="#334155">• Comprehend: 감성·개체명(NLP)·PII</text>
  <text x="318" y="199" font-size="10.2" fill="#334155">• Textract: PDF/스캔 표·양식 OCR</text>
  <text x="318" y="216" font-size="10.2" fill="#334155">• Translate: 실시간 다국어 번역</text>
  <text x="318" y="233" font-size="10.2" fill="#334155">• Kendra: 엔터프라이즈 지능형 검색</text>

  <rect x="562" y="142" width="244" height="100" rx="8" fill="#ecfdf5" stroke="#6ee7b7"/>
  <text x="576" y="163" font-size="12" font-weight="800" fill="#065f46">음성 · 대화 · 비전</text>
  <text x="576" y="182" font-size="10.2" fill="#334155">• Transcribe: 음성 → 텍스트 (STT)</text>
  <text x="576" y="199" font-size="10.2" fill="#334155">• Polly: 텍스트 → 자연 음성 (TTS)</text>
  <text x="576" y="216" font-size="10.2" fill="#334155">• Lex: 음성·채팅 봇 (Alexa 엔진)</text>
  <text x="576" y="233" font-size="10.2" fill="#334155">• Rekognition: 이미지·영상 인식</text>

  <rect x="820" y="142" width="234" height="100" rx="8" fill="#fffbeb" stroke="#fcd34d"/>
  <text x="834" y="163" font-size="12" font-weight="800" fill="#92400e">비즈니스 특화 AI</text>
  <text x="834" y="182" font-size="10.2" fill="#334155">• Personalize: 실시간 추천 엔진</text>
  <text x="834" y="199" font-size="10.2" fill="#334155">• Fraud Detector: 결제 사기 탐지</text>
  <text x="834" y="216" font-size="10.2" fill="#334155">• Forecast: 시계열 수요 예측</text>
  <text x="834" y="233" font-size="10.2" fill="#334155">• Amazon A2I: 인간 검토(HITL)</text>

  <!-- Layer 2: ML Services (SageMaker AI) -->
  <rect x="28" y="272" width="1044" height="148" rx="12" fill="#ffffff" stroke="#0d9488" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="272" width="1044" height="30" rx="12" fill="#0d9488"/>
  <rect x="28" y="292" width="1044" height="10" fill="#0d9488"/>
  <text x="44" y="292" font-size="12" font-weight="800" fill="#fff">🧪 Layer 2. Amazon SageMaker AI & Unified Studio (커스텀 ML 구축·학습·배포·MLOps)</text>

  <rect x="46" y="314" width="244" height="92" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="60" y="335" font-size="11.5" font-weight="800" fill="#0f766e">데이터 준비 & 노코드</text>
  <text x="60" y="355" font-size="10.2" fill="#334155">• Data Wrangler: 시각적 전처리</text>
  <text x="60" y="373" font-size="10.2" fill="#334155">• Ground Truth: 데이터 레이블링</text>
  <text x="60" y="391" font-size="10.2" fill="#334155">• Canvas: 분석가용 노코드 AutoML</text>

  <rect x="304" y="314" width="244" height="92" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="318" y="335" font-size="11.5" font-weight="800" fill="#0f766e">모델 허브 & 피처</text>
  <text x="318" y="355" font-size="10.2" fill="#334155">• JumpStart: 사전학습 FM/ML 허브</text>
  <text x="318" y="373" font-size="10.2" fill="#334155">• Feature Store: 중앙 피처 저장소</text>
  <text x="318" y="391" font-size="10.2" fill="#334155">• Unified Studio: 통합 데이터+AI</text>

  <rect x="562" y="314" width="244" height="92" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="576" y="335" font-size="11.5" font-weight="800" fill="#0f766e">MLOps & 품질 감시</text>
  <text x="576" y="355" font-size="10.2" fill="#334155">• Pipelines: ML CI/CD 자동화</text>
  <text x="576" y="373" font-size="10.2" fill="#334155">• Model Registry: 버전·승인 관리</text>
  <text x="576" y="391" font-size="10.2" fill="#334155">• Model Monitor: 드리프트 탐지</text>

  <rect x="820" y="314" width="234" height="92" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="834" y="335" font-size="11.5" font-weight="800" fill="#0f766e">책임 있는 AI 도구</text>
  <text x="834" y="355" font-size="10.2" fill="#334155">• Clarify: 편향 탐지 & SHAP 설명</text>
  <text x="834" y="373" font-size="10.2" fill="#334155">• Model Cards: 모델 문서화</text>
  <text x="834" y="391" font-size="10.2" fill="#334155">• HyperPod: 대규모 FM 분산 학습</text>

  <!-- Layer 3: AI Infrastructure -->
  <rect x="28" y="436" width="1044" height="86" rx="12" fill="#0f172a"/>
  <text x="48" y="462" font-size="12" font-weight="800" fill="#fbbf24">⚙️ Layer 3. AI/ML 프레임워크 & 전용 실리콘 인프라 (최대 제어권 · 대규모 분산 학습/추론)</text>
  <text x="48" y="486" font-size="10.8" fill="#e2e8f0">• 학습 전용 칩: AWS Trainium (Trn1/Trn2)  |  • 추론 전용 칩: AWS Inferentia (Inf1/Inf2)  |  • GPU: EC2 P5/G6 (NVIDIA)</text>
  <text x="48" y="506" font-size="10.5" fill="#94a3b8">• 프레임워크: PyTorch · TensorFlow · Hugging Face · Deep Learning AMIs/Containers · AWS Nitro Enclaves</text>
"""
    return wrap_svg(1100, 550, "FIGURE 06 · AWS AI/ML 3-LAYER SERVICE STACK",
                    "AWS AI/ML 서비스 3계층 스택 지도 (AI Services · SageMaker AI · AI 실리콘)",
                    "AIF-C01 최빈출 서비스 매칭: Bedrock · Q · Textract · Comprehend · SageMaker Clarify/Monitor · Trainium/Inferentia", body)

def svg_07():
    dims = [
        ("1. 공정성 (Fairness)", "인구통계 집단 간 차별·편향 최소화", "SageMaker Clarify 편향 지표", "#2563eb"),
        ("2. 설명 가능성 (Explainability)", "예측 근거를 인간이 이해 가능하게 설명", "Clarify SHAP 특성 중요도", "#7c3aed"),
        ("3. 프라이버시 & 보안", "데이터·모델 무단 접근·유출 차단", "KMS · PrivateLink · Macie", "#dc2626"),
        ("4. 안전성 (Safety)", "유해·폭력·혐오·위험 출력 방지", "Bedrock Guardrails 필터", "#ea580c"),
        ("5. 제어 가능성 (Controllability)", "AI 동작 모니터링·중단·인간 개입", "Amazon A2I (HITL) · Kill-Switch", "#0d9488"),
        ("6. 진실성 & 견고성 (Veracity)", "환각 억제 · 적대적 입력에도 일관성", "RAG · Contextual Grounding", "#059669"),
        ("7. 거버넌스 (Governance)", "전 수명주기 정책·감사·책임 체계", "Audit Manager · Model Registry", "#4f46e5"),
        ("8. 투명성 (Transparency)", "AI 사용 사실·한계·데이터 출처 공개", "Model Cards · AI Service Cards", "#d97706"),
    ]
    cards = []
    for i, (t, d, tool, col) in enumerate(dims):
        col_i = i % 4
        row_i = i // 4
        x = 28 + col_i * 264
        y = 118 + row_i * 158
        cards.append(f"""
  <g filter="url(#shadow)">
    <rect x="{x}" y="{y}" width="252" height="142" rx="10" fill="#ffffff" stroke="{col}" stroke-width="2"/>
    <rect x="{x}" y="{y}" width="252" height="32" rx="10" fill="{col}"/>
    <rect x="{x}" y="{y+22}" width="252" height="10" fill="{col}"/>
    <text x="{x+126}" y="{y+21}" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">{t}</text>
    <text x="{x+14}" y="{y+58}" font-size="10.5" font-weight="600" fill="#1e293b">{d}</text>
    <rect x="{x+12}" y="{y+82}" width="228" height="44" rx="6" fill="#f8fafc" stroke="#e2e8f0"/>
    <text x="{x+22}" y="{y+100}" font-size="9.5" font-weight="700" fill="#64748b">AWS 핵심 구현 도구:</text>
    <text x="{x+22}" y="{y+117}" font-size="10.2" font-weight="800" fill="{col}">{tool}</text>
  </g>""")
    body = f"""
  <text x="28" y="106" class="sec-hdr">⚖️ AWS Responsible AI 8대 핵심 차원 (Core Dimensions) & 실전 구현 도구 매핑</text>
  {''.join(cards)}
  <rect x="28" y="446" width="1044" height="72" rx="10" fill="#ecfdf5" stroke="#10b981" stroke-width="1.5"/>
  <text x="48" y="472" font-size="12" font-weight="800" fill="#065f46">🔍 SageMaker Model Cards vs AWS AI Service Cards 구분 (단골 시험 포인트):</text>
  <text x="48" y="496" font-size="10.8" font-weight="600" fill="#1e293b">• Model Cards: 고객이 직접 구축한 커스텀 SageMaker 모델의 의도·위험·평가 기록  |  • AI Service Cards: AWS가 제공하는 관리형 AI(Rekognition/Textract 등)의 공식 투명성 문서</text>
"""
    return wrap_svg(1100, 545, "FIGURE 07 · AWS RESPONSIBLE AI FRAMEWORK",
                    "AWS Responsible AI 8대 핵심 차원 & 거버넌스·설명가능성 도구 매핑",
                    "공정성·설명가능성·안전성·제어가능성·진실성·투명성과 Clarify/Guardrails/Model Cards/A2I 연계", body)

def svg_08():
    body = """
  <!-- Top: Shared Responsibility for AI -->
  <rect x="28" y="100" width="514" height="218" rx="12" fill="#ffffff" stroke="#2563eb" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="100" width="514" height="32" rx="12" fill="#2563eb"/>
  <rect x="28" y="122" width="514" height="10" fill="#2563eb"/>
  <text x="44" y="121" font-size="12" font-weight="800" fill="#fff">🤝 1. AI 공동 책임 모델 (Shared Responsibility for AI)</text>

  <rect x="46" y="144" width="478" height="74" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="60" y="165" font-size="11.5" font-weight="800" fill="#1d4ed8">고객 책임 (Security IN the Cloud — AI 워크로드)</text>
  <text x="60" y="185" font-size="10.2" fill="#334155">• 학습/RAG 데이터 분류·동의·PII 제거 · IAM 최소 권한 · KMS 키 정책</text>
  <text x="60" y="203" font-size="10.2" fill="#334155">• Guardrails 설정 · 프롬프트/출력 검증 · 법규(EU AI Act/PIPA) 준수</text>

  <rect x="46" y="230" width="478" height="74" rx="8" fill="#fff7ed" stroke="#fdba74"/>
  <text x="60" y="251" font-size="11.5" font-weight="800" fill="#c2410c">AWS 책임 (Security OF the Cloud — 물리·기반 플랫폼)</text>
  <text x="60" y="271" font-size="10.2" fill="#334155">• 데이터센터 물리 보안 · GPU/Trainium/Nitro 하드웨어 · Bedrock/SageMaker 호스팅</text>
  <text x="60" y="289" font-size="10.2" font-weight="700" fill="#059669">★ Bedrock 보장: 고객 프롬프트·출력은 기반 FM 재학습에 절대 미사용!</text>

  <!-- Right: Bedrock Guardrails 6 Controls -->
  <rect x="558" y="100" width="514" height="218" rx="12" fill="#ffffff" stroke="#7c3aed" stroke-width="2" filter="url(#shadow)"/>
  <rect x="558" y="100" width="514" height="32" rx="12" fill="#7c3aed"/>
  <rect x="558" y="122" width="514" height="10" fill="#7c3aed"/>
  <text x="574" y="121" font-size="12" font-weight="800" fill="#fff">🛡️ 2. Amazon Bedrock Guardrails 6대 방어 정책</text>

  <text x="576" y="156" font-size="10.6" fill="#1e293b"><tspan font-weight="800" fill="#dc2626">1. Content Filters:</tspan> 혐오·폭력·성적·모욕·Prompt Attack 차단</text>
  <text x="576" y="180" font-size="10.6" fill="#1e293b"><tspan font-weight="800" fill="#d97706">2. Denied Topics:</tspan> 투자 조언·의료 진단 등 금지 주제 차단</text>
  <text x="576" y="204" font-size="10.6" fill="#1e293b"><tspan font-weight="800" fill="#2563eb">3. Sensitive Info (PII):</tspan> 주민번호·카드·이메일 자동 마스킹/차단</text>
  <text x="576" y="228" font-size="10.6" fill="#1e293b"><tspan font-weight="800" fill="#0d9488">4. Word Filters:</tspan> 비속어·경쟁사명·내부 기밀 코드명 차단</text>
  <text x="576" y="252" font-size="10.6" fill="#1e293b"><tspan font-weight="800" fill="#059669">5. Contextual Grounding:</tspan> RAG 출처 문서 기반 환각 실시간 탐지</text>
  <text x="576" y="276" font-size="10.6" fill="#1e293b"><tspan font-weight="800" fill="#7c3aed">6. Automated Reasoning (최신):</tspan> 수학적 형식 검증으로 정책 위반 99% 정확 검증</text>
  <text x="576" y="302" font-size="9.8" font-weight="700" fill="#5b21b6">★ 모델 무관(Model-Agnostic): Nova, Claude, Llama 및 외부 모델까지 일괄 적용</text>

  <!-- Bottom: Security, Monitoring & Compliance Stack -->
  <rect x="28" y="336" width="1044" height="184" rx="12" fill="#ffffff" stroke="#0f766e" stroke-width="2" filter="url(#shadow)"/>
  <rect x="28" y="336" width="1044" height="32" rx="12" fill="#0f766e"/>
  <rect x="28" y="358" width="1044" height="10" fill="#0f766e"/>
  <text x="44" y="357" font-size="12" font-weight="800" fill="#fff">🔐 3. AI 네트워크 격리 · 암호화 · 드리프트 감시 · 규제 감사 통합 아키텍처</text>

  <rect x="46" y="382" width="242" height="122" rx="8" fill="#f0fdfa" stroke="#5eead4"/>
  <text x="60" y="404" font-size="11.5" font-weight="800" fill="#0f766e">네트워크 & 암호화</text>
  <text x="60" y="424" font-size="10.2" fill="#334155">• AWS PrivateLink (VPC 격리)</text>
  <text x="60" y="442" font-size="10.2" fill="#334155">• AWS KMS (CMK 저장 암호화)</text>
  <text x="60" y="460" font-size="10.2" fill="#334155">• TLS 1.2/1.3 (전송 암호화)</text>
  <text x="60" y="478" font-size="10.2" fill="#334155">• IAM 최소 권한 역할(STS)</text>

  <rect x="302" y="382" width="242" height="122" rx="8" fill="#eff6ff" stroke="#93c5fd"/>
  <text x="316" y="404" font-size="11.5" font-weight="800" fill="#1d4ed8">로깅 & 드리프트 감시</text>
  <text x="316" y="424" font-size="10.2" fill="#334155">• Bedrock Invocation Logs</text>
  <text x="316" y="442" font-size="10.2" fill="#334155">• CloudTrail (API 호출 감사)</text>
  <text x="316" y="460" font-size="10.2" fill="#334155">• SageMaker Model Monitor</text>
  <text x="316" y="478" font-size="10.2" fill="#334155">  (데이터·품질·편향·피처 드리프트)</text>

  <rect x="558" y="382" width="242" height="122" rx="8" fill="#fef2f2" stroke="#fca5a5"/>
  <text x="572" y="404" font-size="11.5" font-weight="800" fill="#b91c1c">위협 & PII 탐지</text>
  <text x="572" y="424" font-size="10.2" fill="#334155">• Amazon Macie (S3 PII 스캔)</text>
  <text x="572" y="442" font-size="10.2" fill="#334155">• Amazon GuardDuty (침해 탐지)</text>
  <text x="572" y="460" font-size="10.2" fill="#334155">• AWS Config (설정 준수 감시)</text>
  <text x="572" y="478" font-size="10.2" fill="#334155">• Amazon Inspector (CVE 스캔)</text>

  <rect x="814" y="382" width="240" height="122" rx="8" fill="#0f172a"/>
  <text x="828" y="404" font-size="11.5" font-weight="800" fill="#fbbf24">규제 감사 & 증적</text>
  <text x="828" y="424" font-size="10.2" fill="#e2e8f0">• AWS Audit Manager (자동 증적)</text>
  <text x="828" y="442" font-size="10.2" fill="#e2e8f0">• AWS Artifact (SOC/ISO 보고서)</text>
  <text x="828" y="460" font-size="10.2" fill="#e2e8f0">• ISO 42001 · NIST AI RMF</text>
  <text x="828" y="478" font-size="10.2" fill="#38bdf8">• EU AI Act · GDPR · HIPAA</text>
"""
    return wrap_svg(1100, 545, "FIGURE 08 · AI SECURITY, PRIVACY & GOVERNANCE",
                    "AWS AI 보안 · 프라이버시 · Guardrails & 규제 컴플라이언스 아키텍처",
                    "AI 공동 책임 모델, Bedrock Guardrails 6대 방어(Automated Reasoning 포함), PrivateLink/KMS/Audit Manager", body)

FILES = {
    "01_aif_c01_curriculum_map.svg": svg_01,
    "02_ml_paradigms_metrics.svg": svg_02,
    "03_transformer_inference_params.svg": svg_03,
    "04_fm_customization_ladder.svg": svg_04,
    "05_prompt_engineering_risks.svg": svg_05,
    "06_aws_ai_ml_service_map.svg": svg_06,
    "07_responsible_ai_8_dimensions.svg": svg_07,
    "08_ai_security_governance_aws.svg": svg_08,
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
