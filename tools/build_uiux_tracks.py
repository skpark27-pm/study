#!/usr/bin/env python3
"""
Build UI/UX, Design Systems & Accessibility category tracks (3 tracks, 2,000 Qs each = 6,000 Qs):
  1. /ux-nng          (NN/g UX Certification & UX Research/Strategy)
  2. /design-systems  (Design Systems & Product UI Architecture — Figma + W3C DTCG v2025.10)
  3. /accessibility   (Web Accessibility — W3C WCAG 2.2 · IAAP CPACC/WAS · KWCAG 2.2 · EAA 2025)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

# ==============================================================================
# 1. NN/g UX Certification & UX Research/Strategy
# ==============================================================================
UX_NNG_CFG = {
    "slug": "ux-nng",
    "prefix": "UX",
    "title": "NN/g UX 리서치 · 휴리스틱 · 전략",
    "short_title": "NN/g UX & Research",
    "subtitle": "Nielsen 10대 휴리스틱 · UX 리서치 3차원(Attitudinal/Behavioral) · Card Sorting vs Tree Testing · SUS/HEART 지표 · 윤리적 UX 심층 교재 & 2,000문항 CBT",
    "badge_text": "NN/G · UX RESEARCH & STRATEGY",
    "accent": "#ec4899",
    "accent_dark": "#be185d",
    "accent_light": "#fdf2f8",
    "grad_end": "#831843",
    "passing_pct": 80,
    "passing_label": "80% 이상 합격 (NN/g 기준)",
    "official_count": 30,
    "official_min": 60,
    "glossary_placeholder": "키워드 검색 (예: Heuristic, Generative, Attitudinal, Tree Testing, Contextual Inquiry, Mental Model, SUS, HEART, Roach Motel)...",
    "seed": 20261241,
    "svgs": [
        (
            "01_ux_research_landscape.svg",
            "NN/g UX Research 3D Landscape & Method Selection",
            "Generative vs Evaluative · Attitudinal vs Behavioral · Qualitative vs Quantitative",
            [
                ("1. Discovery (생성형)", "WHAT TO BUILD", [
                    ("Contextual Inquiry", "실제 업무 현장 동행 관찰+즉석 질문"),
                    ("Diary Study", "수일~수주 종단적 일상 자가 기록"),
                    ("Open Card Sorting", "사용자 멘탈 모델 기반 IA 구조 생성"),
                    ("Mental vs Conceptual", "사용자 믿음 vs 디자이너 UI 표현 정렬"),
                ]),
                ("2. Evaluation (평가형)", "DOES IT WORK?", [
                    ("Usability Testing", "실제 타깃 사용자의 행동(Behavioral) 관찰"),
                    ("Heuristic Evaluation", "전문가 3~5명 신속 점검(False Positive 주의)"),
                    ("Tree Testing", "시각 단서 없이 IA 탐색성(Findability) 검증"),
                    ("Moderated vs Unmod", "실시간 탐침·복잡과제 vs 대규모·자연환경"),
                ]),
                ("3. Metrics & Ethics", "MEASURE & TRUST", [
                    ("SUS (0~100, 평균 68)", "10문항 인지된 사용성 표준 벤치마크"),
                    ("Google HEART", "Happiness·Engagement·Adoption·Retention·Task"),
                    ("CSAT vs NPS", "단기 접점 만족도 vs 장기 브랜드 추천의향"),
                    ("Deceptive Patterns", "Confirmshaming·Roach Motel·Forced Continuity 차단"),
                ]),
            ],
        ),
        (
            "02_ux_heuristics_ia.svg",
            "Nielsen's 10 Usability Heuristics & Ethical UX Guardrails",
            "기억 부하 최소화(#6) vs 숙련자 가속(#7) · 오류 예방(#5) vs 오류 복구(#9)",
            [
                ("Clarity & Control", "HEURISTICS #1–#4", [
                    ("#1 시스템 상태 가시성", "로딩·진행률·즉각적 피드백 제공"),
                    ("#2 현실 세계 일치", "내부 개발 용어 대신 사용자 언어 사용"),
                    ("#3 사용자 제어·자유", "실행취소(Undo)·비상구(Cancel) 보장"),
                    ("#4 일관성 및 표준", "내부·플랫폼 관습 준수(Jakob's Law)"),
                ]),
                ("Prevention & Efficiency", "HEURISTICS #5–#8", [
                    ("#5 오류 예방 (사전)", "제약·스마트 기본값·확인으로 Slip 차단"),
                    ("#6 회상보다 인식", "메뉴·자동완성·최근기록으로 기억부하↓"),
                    ("#7 유연성·효율성", "단축키·매크로 등 숙련자 가속장치"),
                    ("#8 미적·미니멀 설계", "신호 대 잡음비 극대화·핵심 집중"),
                ]),
                ("Recovery & Ethics", "HEURISTICS #9–#10+", [
                    ("#9 오류 진단·복구", "평이한 원인 설명 + 구체적 해결 액션"),
                    ("#10 도움말·문서", "과업 맥락 내 즉시 검색 가능한 안내"),
                    ("Ethical Persuasion", "사용자 목표와 비즈니스 목표의 정렬"),
                    ("AI UX 투명성", "신뢰도 표시·환각 검증·인간 제어권"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🔬", "D1: UX 리서치 방법론 · 실험 설계", 25, 500, "Domain 1: UX 리서치 3차원(생성/평가·태도/행동·정성/정량)", [
            ("UX 리서치 방법론 및 표본 설계 구분", [
                {
                    "name": "Generative (생성형) vs Evaluative (평가형) 리서치",
                    "option": "아직 해결할 문제와 기회 영역을 탐색할 때는 Generative 리서치(Contextual Inquiry·Diary Study)를, 이미 설계한 프로토타입·기능의 유효성을 검증할 때는 Evaluative 리서치(Usability Testing·A/B Test)를 선택한다",
                    "best_for": "제품 발견(Discovery) 단계에서 잘못된 문제를 푸는 리스크 차단 vs 전달(Delivery) 단계에서 사용성 결함 검증",
                    "constraint": "리서치 목적(무엇을 만들지 vs 잘 작동하는지)에 맞는 시점별 방법론 배치",
                    "limit": "아직 고객의 핵심 니즈도 모르는 초기 기획 단계에서 A/B 테스트나 평가형 테스트만 돌리면 틀린 가설을 미세 최적화하는 함정에 빠짐",
                    "diff": "문제 탐색(Generative)과 해법 검증(Evaluative)의 목적 차이를 정확히 구분합니다.",
                },
                {
                    "name": "Attitudinal (태도적) vs Behavioral (행동적) 리서치",
                    "option": "사용자가 '무엇을 말하는지'가 아니라 '실제로 무엇을 하는지'를 검증하려면 설문·인터뷰(Attitudinal)가 아닌 사용성 테스트·세션 분석·A/B 테스트(Behavioral)를 수행한다",
                    "best_for": "사회적 바람직성 편향·기억 왜곡으로 인해 실제 행동과 어긋나는 설문 응답의 착시 제거",
                    "constraint": "선호도·신념 파악(Attitudinal)과 실제 수행 성공률·이탈 파악(Behavioral)의 상호 보완적 조합",
                    "limit": "인터뷰에서 '이 기능이 있으면 매일 쓰겠다'는 태도적 응답만 믿고 출시하면 실제 행동(Behavioral) 데이터에서 사용률이 0%에 가까운 실패가 빈발함",
                    "diff": "사용자의 말(Attitudinal)과 행동(Behavioral)의 괴리를 정확히 통제하는 UX 리서치 대원칙입니다.",
                },
                {
                    "name": "Moderated vs Unmoderated Usability Testing",
                    "option": "복잡한 B2B 워크플로우나 초기 저충실도 프로토타입에서 실시간 탐침(Probing)이 필요하면 Moderated를, 대규모 표본의 신속한 정량 벤치마킹·자연 환경 관찰에는 Unmoderated 테스트를 선택한다",
                    "best_for": "심층 원인 파악(Moderated)과 속도·비용·표본 규모(Unmoderated) 간 최적 트레이드오프 설계",
                    "constraint": "Moderated 진행 시 유도 질문(Leading Question)으로 인한 진행자 편향을 엄격히 통제",
                    "limit": "Unmoderated 테스트에서는 참가자가 모호한 태스크 지시문을 오해해도 연구자가 개입해 설명할 수 없어 데이터 오염 위험이 큼",
                    "diff": "진행자 개입 가능성, 프로토타입 완성도, 표본 규모에 따라 최적 테스트 형식을 선택합니다.",
                },
                {
                    "name": "Contextual Inquiry vs Diary Study",
                    "option": "사용자의 실제 업무 현장에 동행해 환경적 제약·비공식 우회(Workaround)를 즉석 질문하며 파악하려면 Contextual Inquiry를, 수일~수주간 일상 속 반복·변화 경험을 종단 추적하려면 Diary Study를 수행한다",
                    "best_for": "실험실에서 재현 불가한 현장 맥락 포착(Contextual Inquiry) vs 장기 여정·습관 형성 포착(Diary Study)",
                    "constraint": "Contextual Inquiry는 Master-Apprentice(스승-제자) 모델로 실제 과업 수행 중 자연스럽게 질문",
                    "limit": "단발성 1시간 Contextual Inquiry로는 3주에 걸친 온보딩 이탈이나 월말 정산 같은 장기 종단 패턴(Diary Study 영역)을 관찰할 수 없음",
                    "diff": "현장 동행 관찰(단기 심층)과 종단적 자가 기록(장기 맥락)의 시간·공간적 차이를 명확히 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "🧭", "D2: Nielsen 10대 휴리스틱 · 인터랙션", 25, 500, "Domain 2: Nielsen 10대 사용성 휴리스틱 및 인터랙션 설계", [
            ("Nielsen 10대 휴리스틱 정밀 구분 및 평가", [
                {
                    "name": "Recognition rather than Recall (#6) vs Flexibility and Efficiency of Use (#7)",
                    "option": "최근 검색어·시각적 메뉴·자동완성으로 모든 사용자의 기억 부하를 줄이는 것은 #6(회상보다 인식), 키보드 단축키·매크로·커스텀 필터로 숙련자의 작업 속도를 높이는 것은 #7(유연성과 효율성)로 구분한다",
                    "best_for": "초보자의 학습 장벽 완화(#6)와 파워 유저의 생산성 가속(#7)을 인터페이스에 충돌 없이 공존 설계",
                    "constraint": "숙련자용 가속 장치(#7)가 초보자 화면의 시각적 복잡도를 해치지 않도록 점진적 공개(Progressive Disclosure) 적용",
                    "limit": "단축키(#7)를 기억력 부담 완화(#6)로 혼동하거나, 반대로 명령어를 외워서 입력하게 만드는 CLI식 폼은 #6(회상 강요) 위반임",
                    "diff": "NN/g 시험에서 가장 자주 혼동되는 #6(기억 부하 감소)과 #7(숙련자 가속)의 핵심 차이를 정확히 구분합니다.",
                },
                {
                    "name": "Error Prevention (#5) vs Error Recovery (#9)",
                    "option": "잘못된 날짜 비활성화·삭제 확인 모달·스마트 기본값으로 실수 발생 자체를 막는 것은 #5(오류 예방), 이미 발생한 오류에 평이한 원인과 구체적 해결 버튼을 제시하는 것은 #9(오류 진단 및 복구)이다",
                    "best_for": "실수(Slip)와 착오(Mistake)의 사전 차단(#5)과 불가피한 오류 발생 시 막다른 길 방지(#9)의 이중 안전망 구축",
                    "constraint": "오류 메시지에 `Error 500: NullPointerException` 같은 내부 코드 대신 평이한 사용자 언어와 복구 액션 제공(#9)",
                    "limit": "친절한 오류 메시지(#9)만 개선하고 애초에 잘못된 형식을 입력하게 방치하면 #5(오류 예방) 원칙을 놓치게 됨",
                    "diff": "발생 전 예방(#5)과 발생 후 진단·복구(#9)의 시점 차이를 정확히 적용합니다.",
                },
                {
                    "name": "Heuristic Evaluation vs Usability Testing",
                    "option": "개발 초기·예산 제약 시 UX 전문가 3~5명이 독립 평가 후 종합하는 Heuristic Evaluation으로 명백한 결함을 빠르게 걷어내고, 실제 타깃 사용자의 멘탈 모델 검증은 Usability Testing으로 수행한다",
                    "best_for": "명백한 UI 결함을 실제 사용자 모집 전에 저비용으로 사전 제거(Discount Usability)한 뒤 본 테스트 효율 극대화",
                    "constraint": "단독 1인이 아닌 3~5명의 평가자가 독립적으로 검토해야 결함 발견율(약 75%)과 객관성이 확보됨",
                    "limit": "Heuristic Evaluation은 실제 사용자가 참여하지 않으므로 False Positive(실제 사용자에겐 문제 아닌 항목)와 도메인 특화 이슈 누락 위험이 있음",
                    "diff": "전문가 인스펙션(Heuristic)은 사용성 테스트(Usability Testing)의 대체재가 아니라 상호 보완적 선행 단계입니다.",
                },
                {
                    "name": "Mental Model vs Conceptual Model vs Implementation Model",
                    "option": "사용자가 머릿속에 가진 작동 믿음(Mental Model)에 맞춰 디자이너가 UI 표현(Conceptual Model)을 설계하며, 백엔드 DB 테이블 구조(Implementation Model)를 UI에 그대로 노출하지 않는다",
                    "best_for": "사용자의 기존 경험(Jakob's Law)과 일치하는 직관적 인터페이스 구현으로 온보딩 마찰 최소화",
                    "constraint": "AI·신기술처럼 사용자의 기존 멘탈 모델이 약한 영역은 명확한 메타포와 시스템 상태 가시성(#1)으로 모델 형성 지원",
                    "limit": "개발자의 내부 데이터베이스 스키마나 API 구조(Implementation Model)를 그대로 메뉴·폼으로 노출하면 사용자 인지 부하가 폭증함",
                    "diff": "3가지 모델(Mental / Conceptual / Implementation)의 주체와 정렬 방향을 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "🗂️", "D3: 정보구조(IA) · 탐색성 · 내비게이션", 25, 500, "Domain 3: 정보구조(IA), Card Sorting, Tree Testing 및 탐색성", [
            ("IA 설계(Card Sorting)와 탐색성 검증(Tree Testing)", [
                {
                    "name": "Card Sorting (Open / Closed / Hybrid) vs Tree Testing",
                    "option": "사용자의 멘탈 모델로 신규 메뉴 구조·카테고리명을 도출할 때는 Card Sorting(생성, Bottom-up)을, 완성된 메뉴 계층에서 사용자가 목표 항목을 실제로 찾는지 검증할 때는 시각 단서를 배제한 Tree Testing(검증, Top-down)을 수행한다",
                    "best_for": "조직도(Conway's Law) 중심의 공급자 메뉴를 탈피해 사용자 중심 IA 설계(Card Sorting) 및 객관적 탐색 성공률 검증(Tree Testing)",
                    "constraint": "Open(자유 분류·네이밍) → Closed(고정 카테고리 적합도 검증) → Tree Testing(계층 탐색성 검증) 순으로 연계",
                    "limit": "Card Sorting 결과만 보고 바로 개발에 들어가면 실제 상→하위 탐색(Findability) 시 발생하는 모호한 라벨 충돌을 검증하지 못함",
                    "diff": "구조 생성용(Card Sorting)과 구조 검증용(Tree Testing)의 방향성(Bottom-up vs Top-down)을 정확히 구분합니다.",
                },
                {
                    "name": "Broad & Shallow IA vs Narrow & Deep IA",
                    "option": "사용자가 첫 화면에서 명확한 정보 냄새(Information Scent)를 인지해 적은 클릭으로 도달하도록 지나치게 깊은 계층(Deep)을 피하고, 스캔 가능한 수준의 적절히 넓고 얕은(Broad & Shallow) 구조를 지향한다",
                    "best_for": "다단계 드릴다운으로 인한 길 잃음(Disorientation)과 중도 이탈 감소",
                    "constraint": "Hick's Law를 기계적으로 오해해 메뉴를 무작정 3개로 숨기지 말고 명확한 그룹화·시각 계층으로 스캔 속도 확보",
                    "limit": "카테고리를 5~6단계 깊이로 중첩(Narrow & Deep)하면 매 클릭마다 오답 경로로 빠질 확률이 기하급수적으로 증가함",
                    "diff": "정보 냄새(Information Scent)와 클릭 깊이 트레이드오프를 기반으로 최적 내비게이션 깊이를 설계합니다.",
                },
                {
                    "name": "First-Click Testing vs Tree Testing",
                    "option": "실제 페이지의 시각적 레이아웃·버튼 위계·카피가 첫 클릭 성공률에 미치는 영향을 검증하려면 First-Click Testing을, 시각 디자인 영향을 완전히 배제한 순수 텍스트 계층 검증에는 Tree Testing을 사용한다",
                    "best_for": "첫 클릭이 정답 경로일 때 전체 태스크 성공률이 2~3배 높아지는 특성을 활용해 랜딩·허브 화면 최적화",
                    "constraint": "순수 라벨/계층 문제(Tree Testing)와 시각적 주목도/레이아웃 문제(First-Click)를 분리 진단",
                    "limit": "Tree Testing은 시각적 레이아웃·아이콘·배치의 영향력을 측정하지 못하므로 최종 UI 검증에는 First-Click이나 Usability Testing이 후속되어야 함",
                    "diff": "순수 텍스트 계층 검증(Tree)과 시각 레이아웃 포함 첫 클릭 검증(First-Click)의 차이를 명확히 활용합니다.",
                },
                {
                    "name": "Polyhierarchy (다중 계층) & Faceted Navigation (패싯 필터)",
                    "option": "이커머스·대규모 카탈로그처럼 사용자가 가격·브랜드·용도 등 다차원 속성으로 탐색하는 환경에는 단일 트리 대신 Faceted Navigation(다중 필터)과 제한적 Polyhierarchy를 적용한다",
                    "best_for": "단일 카테고리 분류가 불가능한 수만 개 상품·문서에서 사용자가 원하는 조합으로 즉시 좁혀가기(Narrowing)",
                    "constraint": "결과가 0건이 되는 조합을 사전에 비활성화하거나 항목 수를 표시해 Dead-end 방지",
                    "limit": "모든 항목을 무분별하게 4~5개 카테고리에 중복 배치(과도한 Polyhierarchy)하면 메뉴 전체가 비대해지고 일관성이 무너짐",
                    "diff": "정적 단일 계층의 한계를 패싯 내비게이션과 절제된 다중 계층으로 해결합니다.",
                },
            ]),
        ]),
        ("domain4", "📊", "D4: UX 지표(SUS/HEART) · 윤리적 UX", 25, 500, "Domain 4: 정량 UX 지표(SUS/HEART/NPS) 및 윤리적 UX(Deceptive Patterns)", [
            ("정량 UX 성과 지표 및 기만적 패턴(Deceptive Patterns) 방어", [
                {
                    "name": "SUS (System Usability Scale) vs HEART vs CSAT vs NPS",
                    "option": "제품의 인지된 사용성 벤치마크는 SUS(0~100, 평균 68), 제품 팀의 다차원 UX KPI는 Google HEART(Goals-Signals-Metrics), 특정 거래 직후 만족도는 CSAT, 장기 브랜드 추천 의향은 NPS로 목적 분리 측정한다",
                    "best_for": "경영진·PM·디자인 팀이 단일 지표(NPS)에 매몰되지 않고 사용성·참여도·과업 성공률을 균형 있게 추적",
                    "constraint": "SUS 점수는 백분율(%)이 아니라 0~100 척도이며, 68점이 업계 평균, 80.3점 이상이 상위 10%(A등급) 기준선임",
                    "limit": "NPS는 가격·브랜드 이미지·고객센터 등 비-UI 요인의 영향을 크게 받으므로 개별 화면 리디자인의 사용성 개선 효과 측정 지표로 부적합함",
                    "diff": "4대 UX 지표의 측정 대상(사용성 vs 다차원 성과 vs 거래 만족 vs 브랜드 충성도)을 정확히 구분합니다.",
                },
                {
                    "name": "Deceptive Patterns (Confirmshaming / Roach Motel / Forced Continuity)",
                    "option": "거절 버튼에 죄책감을 유도하는 Confirmshaming, 가입은 1클릭이나 해지는 전화만 허용하는 Roach Motel, 무료 체험 종료 고지 없는 자동 결제(Forced Continuity)를 윤리적 UX 감사에서 원천 차단한다",
                    "best_for": "단기 전환율 착시를 위해 사용자 신뢰를 훼손하고 FTC·EU DSA·한국 전자상거래법(다크패턴 규제) 과징금을 초래하는 리스크 예방",
                    "constraint": "구독 해지 난이도를 가입과 동등하게(Click-to-Cancel) 설계하고 선택 동의 항목의 사전 체크 금지",
                    "limit": "기만적 패턴은 단기 클릭률은 올릴 수 있으나 CS 폭증, 브랜드 이탈, 규제 제재로 장기 LTV를 파괴함",
                    "diff": "사용자 목표와 정렬된 Persuasive Design과 사용자를 속이는 Deceptive Patterns의 법적·윤리적 경계를 명확히 구분합니다.",
                },
                {
                    "name": "Task Success Rate vs Time on Task vs Error Rate",
                    "option": "사용성 벤치마킹 시 가장 먼저 사용자가 목표를 완수했는지(Task Success Rate)를 측정하고, 성공한 태스크에 한해 효율성(Time on Task)과 오류 빈도(Error Rate)를 함께 분석한다",
                    "best_for": "실패해서 5초 만에 포기한 세션 때문에 평균 소요 시간(Time on Task)이 오히려 짧아 보이는 통계적 왜곡 방지",
                    "constraint": "Time on Task는 탐색형 콘텐츠(체류 시간이 길수록 좋은 미디어)와 과업형 도구(짧을수록 좋은 결제/SaaS)에서 해석 방향이 반대임",
                    "limit": "성공률(Task Success)을 보지 않고 Time on Task만 비교하면 사용자가 포기해 빨리 이탈한 나쁜 UI를 더 빠른 UI로 오판함",
                    "diff": "핵심 행동 지표 3종(성공률·소요시간·오류율)의 올바른 해석과 조건부 집계 원칙을 적용합니다.",
                },
                {
                    "name": "정성 표본(5명 법칙) vs 정량 벤치마킹 표본(20~40명+)",
                    "option": "정성적 형성 평가(Formative)로 주요 사용성 결함을 반복 발견·수정할 때는 라운드당 5명 내외 소수 표본으로 빠르게 반복하고, 통계적 신뢰구간·A/B 비교가 필요한 정량(Summative) 벤치마킹에는 20~40명 이상 표본을 확보한다",
                    "best_for": "제한된 리서치 예산으로 '15명 1회 테스트'보다 '5명 × 3회 반복 개선'을 통해 훨씬 높은 ROI 달성",
                    "constraint": "사용자 세그먼트가 완전히 다른 2개 그룹(예: 구매자 vs 판매자)이라면 각 그룹당 5명씩 별도 산정",
                    "limit": "5명 정성 테스트 결과를 '참가자의 60%(3/5명)가 실패했다'며 통계적 대표 수치로 경영진에 보고하면 심각한 표본 오차가 발생함",
                    "diff": "정성 반복 개선(5명)과 정량 통계 검증(20~40명+)의 표본 산정 원리를 정확히 구분합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# NN/g UX 리서치 · 휴리스틱 · 전략 종합 학습 가이드

> **Nielsen Norman Group (NN/g) 2025–2026 UX Certification** 공식 커리큘럼(4대 Specialty: Interaction · Research · Management · AI)을 기반으로 한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![NN/g UX Research Landscape](images/01_ux_research_landscape.svg)

## 1. UX 의사결정의 3대 기준

| 차원 | 구분 | 핵심 활용 |
| :--- | :--- | :--- |
| **목적** | **Generative** (생성형) vs **Evaluative** (평가형) | 무엇을 만들지 탐색 vs 만든 UI가 작동하는지 검증 |
| **데이터 원천** | **Attitudinal** (말) vs **Behavioral** (행동) | 설문·인터뷰·NPS vs 사용성 테스트·A/B·세션 로그 |
| **분석 성격** | **Qualitative** (정성, 5명 반복) vs **Quantitative** (정량, 20~40명+) | Why & How to fix vs How many & 벤치마크 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: UX 리서치 방법론 · 실험 설계 (25%)** — Generative/Evaluative, Attitudinal/Behavioral, Moderated/Unmoderated, Contextual Inquiry/Diary Study
2. **D2: Nielsen 10대 휴리스틱 · 인터랙션 (25%)** — #6 회상보다 인식 vs #7 숙련자 효율, #5 오류 예방 vs #9 오류 복구, Mental vs Conceptual Model
3. **D3: 정보구조(IA) · 탐색성 · 내비게이션 (25%)** — Card Sorting vs Tree Testing, First-Click Testing, Broad & Shallow, Faceted Navigation
4. **D4: UX 지표(SUS/HEART) · 윤리적 UX (25%)** — SUS(평균 68)·HEART·CSAT·NPS, Deceptive Patterns(Confirmshaming/Roach Motel/Forced Continuity)
""",
    "domain_mds": {
        "domain1": """# Domain 1: UX 리서치 방법론 및 실험 설계 (25%)

- **Attitudinal vs Behavioral**: 사용자의 말(인터뷰/설문)은 편향에 취약하므로 실제 수행은 반드시 **Behavioral(사용성 테스트·A/B)** 로 검증합니다.
- **Contextual Inquiry**(실제 현장 동행 관찰+즉석 질문, 단기 심층) vs **Diary Study**(수일~수주 종단 자가 기록).
- **Moderated**(실시간 탐침·복잡한 B2B/초기 프로토타입) vs **Unmoderated**(대규모·신속·자연 환경).
""",
        "domain2": """# Domain 2: Nielsen 10대 사용성 휴리스틱 및 인터랙션 (25%)

![Nielsen 10 Heuristics](images/02_ux_heuristics_ia.svg)

- **#6 회상보다 인식(Recognition > Recall)** vs **#7 유연성과 효율성(Accelerators)**: #6은 모든 사용자의 기억 부하를 줄이고, #7은 단축키·매크로로 숙련자의 속도를 가속합니다.
- **#5 오류 예방(사전 차단)** vs **#9 오류 진단 및 복구(사후 평이한 안내 + 해결 액션)**.
- **Mental Model(사용자 믿음)** 에 **Conceptual Model(UI 표현)** 을 정렬하고, **Implementation Model(DB/코드 구조)** 을 그대로 노출하지 않습니다.
""",
        "domain3": """# Domain 3: 정보구조(IA), Card Sorting 및 Tree Testing (25%)

- **Card Sorting** = IA 구조 **생성(Bottom-up)** (Open: 자유 분류 / Closed: 기존 카테고리 검증 / Hybrid)
- **Tree Testing** = 시각 디자인 없이 텍스트 계층만으로 **탐색성(Findability) 검증(Top-down)**
- **First-Click Testing** = 실제 UI 레이아웃·카피가 첫 클릭 정확도에 미치는 영향 검증.
""",
        "domain4": """# Domain 4: 정량 UX 지표(SUS/HEART) 및 윤리적 UX (25%)

- **SUS(System Usability Scale)**: 0~100점 척도(백분율 아님), **업계 평균 68점**, 80.3점 이상 A등급.
- **Google HEART**: Happiness · Engagement · Adoption · Retention · Task Success → `Goals → Signals → Metrics` 도출.
- **Deceptive Patterns(다크패턴)**: **Confirmshaming**(거절 죄책감 유도), **Roach Motel**(가입 쉬움·해지 극난), **Forced Continuity**(고지 없는 자동 유료 전환).
""",
    },
    "glossary_md": """# 📖 NN/g UX 리서치 · 휴리스틱 대백과 용어사전

### Generative vs Evaluative Research
Generative는 초기 발견 단계에서 문제와 기회를 탐색(Contextual Inquiry, Diary Study)하며, Evaluative는 프로토타입/제품의 유효성을 검증(Usability Testing, A/B Test)합니다.

### Card Sorting vs Tree Testing
Card Sorting은 사용자의 멘탈 모델로 메뉴 구조를 생성(Bottom-up)하는 기법이고, Tree Testing은 시각 단서 없이 완성된 계층의 탐색 가능성(Findability)을 검증(Top-down)하는 기법입니다.

### SUS (System Usability Scale)
10개 문항으로 제품의 인지된 사용성을 0~100점 척도로 측정하는 표준 지표. 백분율이 아니며 68점이 평균 기준선입니다.

### Mental Model vs Conceptual Model
Mental Model은 사용자가 머릿속에 가진 시스템 작동 믿음, Conceptual Model은 디자이너가 인터페이스를 통해 전달하는 표현 모델입니다.

### Deceptive Patterns (Confirmshaming / Roach Motel)
사용자의 의도를 왜곡해 단기 전환을 유도하는 기만적 UI 패턴. 한국 전자상거래법 및 EU DSA 규제 대상입니다.
""",
}

# ==============================================================================
# 2. Design Systems & Product UI Architecture (Figma + W3C DTCG v2025.10)
# ==============================================================================
DESIGN_SYS_CFG = {
    "slug": "design-systems",
    "prefix": "DS",
    "title": "Design Systems & Figma UI 아키텍처",
    "short_title": "Design Systems & Figma",
    "subtitle": "W3C DTCG v2025.10 3계층 토큰 · Figma Variables/Auto Layout/Slot · Code Connect & MCP · Atomic Design · 거버넌스/SemVer 심층 교재 & 2,000문항 CBT",
    "badge_text": "FIGMA · W3C DTCG V2025.10",
    "accent": "#8b5cf6",
    "accent_dark": "#6d28d9",
    "accent_light": "#f5f3ff",
    "grad_end": "#3b0764",
    "passing_pct": 75,
    "passing_label": "75% 이상 합격 기준",
    "official_count": 40,
    "official_min": 60,
    "glossary_placeholder": "키워드 검색 (예: Semantic Token, DTCG, Variables vs Styles, Slot Pattern, Code Connect, Auto Layout, Detach Rate, SemVer)...",
    "seed": 20261242,
    "svgs": [
        (
            "01_ds_token_architecture.svg",
            "W3C DTCG (v2025.10) 3-Tier Design Token & Figma Pipeline",
            "Primitive → Semantic → Component · Figma Variables(Modes) → Style Dictionary → Code",
            [
                ("1. Primitive (Global)", "RAW VALUES", [
                    ("color.blue.500", "맥락 없는 원시 팔레트 (OKLCH / P3)"),
                    ("space.4 (16px)", "기본 간격·반경·타이밍 스케일"),
                    ("W3C DTCG JSON", "$value · $type · $description 표준"),
                ]),
                ("2. Semantic (Alias)", "DESIGN INTENT", [
                    ("bg.action.primary", "역할·의도 기반 참조 ({blue.500})"),
                    ("Variable Modes", "Light/Dark · Compact/Comfy · Multi-Brand"),
                    ("Resolver Module", "브랜드·테마 컨텍스트 자동 해석"),
                ]),
                ("3. Component & Code", "HANDOFF & MCP", [
                    ("button.primary.bg", "필요 시 최소한의 컴포넌트 한정 토큰"),
                    ("Code Connect + MCP", "Figma ↔ 실제 React/Vue 컴포넌트 매핑"),
                    ("Style Dictionary v4+", "CSS Vars · iOS · Android 자동 빌드"),
                ]),
            ],
        ),
        (
            "02_ds_governance_components.svg",
            "Component Architecture, Atomic Design & Design System Governance",
            "Component Properties & Slot Pattern · Hybrid Governance · Adoption & Detach Metrics",
            [
                ("Component Engineering", "FIGMA MASTERY", [
                    ("Variables vs Styles", "단일값+Modes vs 복합속성(Typography/Shadow)"),
                    ("Boolean / Instance Swap", "Variant 조합 폭발 없이 속성 제어"),
                    ("Slot Pattern", "Detach 없이 내부 자유 콘텐츠 주입"),
                    ("Auto Layout (Hug/Fill)", "반응형 레이아웃 제약 충돌 방지"),
                ]),
                ("Atomic Design", "5-STAGE HIERARCHY", [
                    ("Atoms → Molecules", "단일 기본 요소 → 단순 기능 결합(검색창)"),
                    ("Organisms", "독립 UI 섹션(헤더·상품 카드 그리드)"),
                    ("Templates → Pages", "콘텐츠 없는 골격 → 실제 데이터/예외 주입"),
                ]),
                ("Governance & Metrics", "SCALE & SEMVER", [
                    ("Hybrid Governance", "코어 팀 품질게이트 + 제품 팀 기여 모델"),
                    ("Adoption vs Detach", "사용률(폭) vs 연결해제율(유연성 결함 신호)"),
                    ("SemVer (Major/Minor)", "토큰 삭제=Major · 신규 Variant=Minor"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🎨", "D1: 3계층 디자인 토큰 · W3C DTCG", 25, 500, "Domain 1: 3계층 디자인 토큰 및 W3C DTCG v2025.10 표준", [
            ("디자인 토큰 계층, W3C DTCG 및 테마/멀티브랜드", [
                {
                    "name": "3계층 토큰 (Primitive → Semantic → Component)",
                    "option": "원시 팔레트(Primitive: `blue.500`)를 직접 UI에 바인딩하지 않고 의도·역할을 담은 Semantic 토큰(`color.bg.action.primary`)을 기본으로 적용하며, Component 토큰은 특수 오버라이드가 필수인 경우에만 절제해 사용한다",
                    "best_for": "다크모드·멀티브랜드 전환 시 컴포넌트 코드 수정 없이 Semantic 매핑 교체만으로 전사 테마 일괄 변경",
                    "constraint": "Component 토큰을 모든 속성에 남발하면 토큰 수가 수천 개로 폭증해 유지보수가 마비됨",
                    "limit": "컴포넌트에 Primitive(`gray.100`)를 직접 바인딩하면 다크모드 전환 시 의미가 깨져 수동 오버라이드가 폭증함",
                    "diff": "확장 가능한 테마 시스템의 핵심인 Primitive(값) → Semantic(의도) → Component(예외) 계층 원칙입니다.",
                },
                {
                    "name": "W3C DTCG v2025.10 표준 (`$value` / `$type` / Resolver)",
                    "option": "W3C Design Tokens Format(`$value`, `$type`, `{alias}` 참조, Color Module OKLCH/P3, Resolver Module)을 단일 진실 공급원으로 삼아 Style Dictionary v4+로 Web/iOS/Android에 자동 배포한다",
                    "best_for": "Figma·웹 CSS·네이티브 모바일·AI 코딩 에이전트(MCP) 간 벤더 종속 없는 표준 디자인 토큰 파이프라인 구축",
                    "constraint": "`$`는 DTCG 예약 메타데이터 접두사이므로 토큰 이름에 `$`, `{`, `}`, `.` 문자를 사용하지 않음",
                    "limit": "비표준 자체 JSON이나 Figma 내부 전용 명명에만 의존하면 플랫폼별(iOS/Android/Web) 변환 스크립트가 파편화됨",
                    "diff": "2025년 10월 안정판으로 확정된 W3C DTCG 공식 표준을 멀티 플랫폼 파이프라인에 정합성 있게 적용합니다.",
                },
                {
                    "name": "Figma Variables vs Figma Styles",
                    "option": "다크모드·밀도·브랜드 전환(Modes)과 Alias 참조가 필요한 단일 값(색상·간격·불리언·모션 타이밍)은 Variables로, 폰트 패밀리+크기+행간 묶음이나 다중 그림자·그라데이션 같은 복합 속성은 Styles로 관리한다",
                    "best_for": "Variables의 동적 모드 전환(Modes)과 Styles의 복합 속성 묶음(Typography/Effect) 장점을 결합",
                    "constraint": "Typography Style 내부의 폰트 크기·행간 속성에 Number Variable을 바인딩해 반응형 타이포 스케일 구현 가능",
                    "limit": "Figma Styles 단독으로는 Variable Modes(라이트/다크 자동 전환)나 토큰 Alias 체이닝을 지원하지 않음",
                    "diff": "단일 값+모드 전환(Variables)과 복합 속성 번들(Styles)의 명확한 역할 분리 원칙입니다.",
                },
                {
                    "name": "Semantic Versioning (SemVer) in Design Systems",
                    "option": "기존 토큰 삭제·이름 변경이나 필수 컴포넌트 Prop 변경은 Major(`X.0.0`), 하위 호환 신규 Variant·토큰 추가는 Minor(`0.X.0`), 대비 수정·시각 버그 패치는 Patch(`0.0.X`)로 배포하고 Deprecation 유예 기간을 둔다",
                    "best_for": "수십 개 제품 팀이 디자인 시스템 패키지를 업그레이드할 때 예상치 못한 프로덕션 UI 깨짐(Breaking Change) 방지",
                    "constraint": "토큰/컴포넌트 폐기 시 즉시 삭제 대신 1~2개 마이너 버전 동안 `@deprecated` 경고 및 자동 마이그레이션(Codemod) 제공",
                    "limit": "Semantic 토큰명을 Minor/Patch 버전에서 예고 없이 바꾸면 자동 업데이트를 켜둔 제품 팀 빌드가 일제히 실패함",
                    "diff": "디자인 시스템을 단순 파일 라이브러리가 아닌 신뢰성 있는 소프트웨어 제품(Product)으로 운영하는 버전 계약입니다.",
                },
            ]),
        ]),
        ("domain2", "🧱", "D2: Figma 컴포넌트 · Auto Layout · Slot", 25, 500, "Domain 2: Figma 컴포넌트 아키텍처, Auto Layout 및 Slot 패턴", [
            ("컴포넌트 속성, Slot 패턴 및 반응형 Auto Layout", [
                {
                    "name": "Component Properties (Boolean / Instance Swap / Text) vs Variants",
                    "option": "시각 구조가 달라지는 핵심 축(Type/State/Size)만 Variants로 두고, 아이콘 표시 여부(Boolean)·아이콘 교체(Instance Swap)·라벨 변경(Text)은 Component Properties로 분리해 Variant 조합 폭발을 막는다",
                    "best_for": "버튼 1개에 수백~수천 개 Variant가 생성되어 Figma 메모리 과부하와 유지보수 지옥에 빠지는 현상 원천 차단",
                    "constraint": "Exposed Nested Instances 기능으로 중첩 하위 컴포넌트 속성도 최상위 패널에서 직관적으로 제어",
                    "limit": "모든 아이콘 유무와 상태를 Variants로 곱셈 조합하면 수정 1건마다 수백 개 프레임을 고쳐야 하는 병목이 발생함",
                    "diff": "Variants(구조 분기)와 Component Properties(속성 제어)의 조합으로 가볍고 확장성 있는 컴포넌트를 설계합니다.",
                },
                {
                    "name": "Slot Pattern vs Detach Instance vs Component Override",
                    "option": "모달·카드 내부에 제품 팀이 자유롭게 커스텀 콘텐츠를 넣어야 할 때 인스턴스를 Detach하지 않도록 내부에 Instance Swap 플레이스홀더(Slot Pattern)를 제공해 메인 컴포넌트 연결을 유지한다",
                    "best_for": "제품 팀의 화면 유연성 요구를 충족하면서도 디자인 시스템 업데이트 전파(연결성)를 잃지 않는 아키텍처",
                    "constraint": "Override로 해결되는 수정은 연결 유지, Detach는 최후 수단이자 컴포넌트 결함 개선 시그널로 추적",
                    "limit": "디자이너가 레이아웃을 조금 바꾸려고 인스턴스를 Detach하면 향후 브랜드 리뉴얼·접근성 수정이 전혀 반영되지 않는 Design Debt가 됨",
                    "diff": "Detach 유발 구조를 Slot Pattern으로 해결해 시스템 유연성과 일관성을 동시에 확보합니다.",
                },
                {
                    "name": "Auto Layout (`Hug Contents` vs `Fill Container` vs `Fixed`)",
                    "option": "내부 텍스트 길이에 따라 크기가 변하는 버튼은 `Hug Contents`, 부모 폭에 맞춰 유동적으로 늘어나는 입력 필드·카드는 `Fill Container`, 아이콘 등 고정 크기는 `Fixed`로 조합하되 부모 `Hug` + 자식 `Fill` 충돌을 피한다",
                    "best_for": "다국어 번역(텍스트 2배 확장)이나 다양한 뷰포트 폭에서 레이아웃이 깨지지 않는 반응형 컴포넌트 구현",
                    "constraint": "`Min/Max Width`와 `Wrap` 속성을 결합해 CSS Flexbox/Grid와 1:1로 대응하는 구조 유지",
                    "limit": "부모가 `Hug Contents`인데 자식을 `Fill Container`로 설정하면 상호 순환 참조로 인해 Figma가 자동으로 `Fixed`로 강제 전환해 반응형이 깨짐",
                    "diff": "CSS Flexbox 모델과 정확히 대응하는 Auto Layout 리사이징 제약 원리를 적용합니다.",
                },
                {
                    "name": "Atomic Design 5단계 (Atoms → Molecules → Organisms → Templates → Pages)",
                    "option": "단일 기본 요소(Atoms) → 단순 기능 조합(Molecules: 검색폼) → 독립 UI 섹션(Organisms: 헤더/카드그리드) → 콘텐츠 없는 레이아웃 골격(Templates) → 실제 데이터·극단 예외(긴 텍스트·빈 상태)가 주입된 Pages로 검증한다",
                    "best_for": "재사용 단위 계층화(Atoms~Organisms)와 실제 데이터·에지케이스 스트레스 테스트(Pages)의 체계적 분리",
                    "constraint": "Templates 단계에서 구조적 일관성을 검증하고, Pages 단계에서 다국어·오류·로딩·Empty State를 실전 검증",
                    "limit": "완벽한 더미 텍스트(Template)로만 검토하고 실제 긴 사용자명·0건 상태(Page)를 검증하지 않으면 프로덕션에서 UI가 깨짐",
                    "diff": "Templates(구조 골격)와 Pages(실제 데이터·예외 검증)의 명확한 역할 차이를 실무에 적용합니다.",
                },
            ]),
        ]),
        ("domain3", "🔗", "D3: Code Connect · 핸드오프 · MCP", 25, 500, "Domain 3: Design-to-Dev 핸드오프, Code Connect 및 AI MCP 통합", [
            ("Code Connect, 디자인-개발 동기화 및 스펙 핸드오프", [
                {
                    "name": "Figma Code Connect (+ MCP Server) vs 기본 Dev Mode Codegen",
                    "option": "Dev Mode의 단순 추측 CSS/JSX 생성(Codegen)에 의존하지 않고, Code Connect로 Figma 컴포넌트와 실제 프로덕션 React/Vue 코드베이스의 Props를 1:1 매핑해 개발자와 AI 에이전트(MCP)가 실제 import 코드를 참조하게 한다",
                    "best_for": "디자인-개발 간 컴포넌트 명칭·Prop 불일치로 인한 중복 구현(Shadow Components) 원천 제거",
                    "constraint": "Code Connect는 컴포넌트 코드 매핑에 특화되어 있으며, 테마 토큰 동기화는 W3C DTCG + Style Dictionary 파이프라인과 병행",
                    "limit": "기본 Dev Mode 자동 CSS 복사-붙여넣기는 하드코딩된 `px`과 비표준 div를 양산해 디자인 시스템 채택률을 떨어뜨림",
                    "diff": "단순 CSS 스니펫 생성과 실제 프로덕션 컴포넌트 코드 바인딩(Code Connect)의 근본적 차이를 활용합니다.",
                },
                {
                    "name": "컴포넌트 상태 매트릭스 & 엣지케이스 핸드오프 스펙",
                    "option": "Happy Path(정상 상태)만 전달하지 않고 Default·Hover·Focus-visible·Active·Disabled·Loading·Error·Empty State 및 키보드 포커스 순서·반응형 브레이크포인트를 포함한 완전한 상태 매트릭스를 핸드오프한다",
                    "best_for": "개발 단계에서 누락된 예외 상태를 엔지니어가 임의로 추측 구현해 일관성과 접근성이 깨지는 문제 차단",
                    "constraint": "Focus-visible 링, 텍스트 2줄 초과 말줄임(`line-clamp`), 다국어 확장 시 레이아웃 동작 명시",
                    "limit": "정상 화면 1장만 넘기는 핸드오프는 빈 화면(Empty), 오류(Error), 로딩(Skeleton) 구현 지연을 필연적으로 초래함",
                    "diff": "시각 시안 전달을 넘어 인터랙션·접근성·예외 상태를 완결하는 엔지니어링 친화적 핸드오프 표준입니다.",
                },
                {
                    "name": "Visual Regression Testing (Chromatic / Storybook) + Token CI",
                    "option": "Storybook에 모든 컴포넌트 상태와 테마(Light/Dark)를 문서화하고, 토큰·컴포넌트 PR마다 자동 시각적 회귀 테스트(Visual Regression)와 접근성(axe-core) 검사를 CI 게이트로 강제한다",
                    "best_for": "공통 토큰 1줄 수정이 50개 컴포넌트에 미치는 의도치 않은 시각 깨짐을 머지 전에 픽셀 단위로 자동 포착",
                    "constraint": "단위 테스트(Jest)가 잡아내지 못하는 CSS 레이아웃·대비·겹침 결함을 시각 스냅샷으로 보완",
                    "limit": "수동 QA 육안 검사만으로는 다크모드·모바일·다양한 상태 조합의 회귀 결함을 놓치기 쉬움",
                    "diff": "디자인 시스템의 품질 신뢰도를 자동화된 CI 파이프라인(Storybook + Visual Regression + a11y)으로 보장합니다.",
                },
                {
                    "name": "Responsive Container Queries vs Viewport Media Queries in Components",
                    "option": "사이드바·메인 그리드 등 다양한 폭의 슬롯에 재사용되는 독립 컴포넌트는 뷰포트 Media Query 대신 컴포넌트 자체 가용 폭에 반응하는 CSS Container Queries(`container-type: inline-size`)로 설계한다",
                    "best_for": "동일한 카드 컴포넌트를 3열 그리드·사이드바·모달 어디에 배치해도 부모 공간에 맞춰 자동으로 최적 레이아웃 전환",
                    "constraint": "전역 페이지 셸(헤더·그리드 열 수)은 Media Queries, 내부 컴포넌트 적응은 Container Queries로 역할 분리",
                    "limit": "컴포넌트 내부를 뷰포트 `@media`에만 의존하면 데스크톱 넓은 화면의 좁은 사이드바에 들어간 카드가 깨짐",
                    "diff": "현대 디자인 시스템의 진정한 모듈형 반응성(Context-Independent Component)을 구현하는 핵심 CSS 패턴입니다.",
                },
            ]),
        ]),
        ("domain4", "🏛️", "D4: 거버넌스 · 기여 모델 · 성과 지표", 25, 500, "Domain 4: 디자인 시스템 거버넌스, 기여 모델 및 채택·부채 지표", [
            ("거버넌스 모델, Design Debt 및 채택·이탈 지표 관리", [
                {
                    "name": "거버넌스 모델 (Centralized vs Federated vs Hybrid)",
                    "option": "전담 코어 팀이 아키텍처·품질 게이트·토큰을 관장하면서 각 제품 팀 디자이너/개발자가 신규 패턴을 제안·기여하는 Hybrid(순환형) 거버넌스 모델을 채택한다",
                    "best_for": "중앙집권형(Centralized)의 병목·현장 괴리와 완전분권형(Federated)의 품질 파편화 단점을 동시에 극복",
                    "constraint": "명확한 기여 프로세스(RFC 제안 → 디자인/코드 리뷰 → 접근성 검증 → 공식 편입) 문서화",
                    "limit": "Centralized 단독은 제품 팀의 빠른 실험을 막아 우회(Snowflake) 컴포넌트를 양산하고, Federated 단독은 일관성이 빠르게 붕괴함",
                    "diff": "규모가 커지는 조직에서 지속 가능성과 일관성을 동시에 달성하는 엔터프라이즈 정석 거버넌스입니다.",
                },
                {
                    "name": "Adoption Rate vs Detach Rate vs Token Coverage",
                    "option": "시스템 확산의 폭은 Adoption Rate로, 컴포넌트의 유연성 결함·현장 불만족 신호는 Detach Rate(연결 해제율)로, 하드코딩 제거 수준은 Token Coverage로 분리 측정한다",
                    "best_for": "특정 컴포넌트의 Detach Rate가 급증할 때 '디자이너 교육 부족'이 아니라 '컴포넌트 자체의 Slot/Prop 결함'을 조기 발견",
                    "constraint": "단순 컴포넌트 개수(Output)가 아니라 실제 프로덕션 코드베이스 채택률과 개발 리드타임 단축(Outcome)으로 ROI 입증",
                    "limit": "Adoption Rate만 보고 Detach Rate를 추적하지 않으면, 겉으로는 많이 삽입되지만 실상은 전부 Detach되어 유지보수가 끊긴 상태를 놓침",
                    "diff": "디자인 시스템의 건강 상태를 입체적으로 진단하는 3대 핵심 운영 지표입니다.",
                },
                {
                    "name": "Design Debt (Snowflakes) 관리 및 Local vs Global 승격 기준",
                    "option": "특정 제품에만 1회성으로 필요한 특수 패턴은 Local 컴포넌트로 유지하고, 2~3개 이상 제품 팀에서 반복 검증된 패턴만 글로벌 디자인 시스템으로 승격(Promotion)해 시스템 비대화를 막는다",
                    "best_for": "디자인 시스템이 모든 팀의 1회성 요구를 다 받아들여 거대하고 무거운 쓰레기통(Bloat)이 되는 현상 예방",
                    "constraint": "Rule of Three(3회 반복 법칙) 기반의 객관적 승격·폐기(Deprecation) 기준 운영",
                    "limit": "검증되지 않은 1회성 실험 UI를 즉시 글로벌 라이브러리에 넣으면 향후 유지보수·접근성·다크모드 비용이 영구 누적됨",
                    "diff": "Local 실험과 Global 표준화의 건강한 경계(Rule of Three)로 디자인 부채를 통제합니다.",
                },
                {
                    "name": "Component Documentation (Do / Don't & Usage Guidelines)",
                    "option": "단순 컴포넌트 스펙 목록이 아니라 언제 이 컴포넌트를 쓰고 언제 쓰지 말아야 하는지(예: Modal vs Drawer vs Toast 선택 기준)를 명확한 Do/Don't 시각 예시와 접근성 체크리스트로 문서화한다",
                    "best_for": "신규 입사자·제품 팀이 올바른 컴포넌트를 일관된 맥락에서 선택하도록 인지적 가이드 제공",
                    "constraint": "문서를 별도 위키에 방치하지 않고 Storybook·Figma 컴포넌트 설명 링크와 동기화 유지",
                    "limit": "시각 스펙만 있고 사용 맥락(When to use / When NOT to use)이 없으면 같은 기능에 팀마다 서로 다른 컴포넌트를 오용함",
                    "diff": "부품 창고를 넘어 조직의 디자인 의사결정 품질을 높이는 살아있는 문서화 원칙입니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# Design Systems & Figma UI 아키텍처 종합 학습 가이드

> **W3C DTCG v2025.10 첫 안정판 표준**, **Figma Variables/Modes · Slot Pattern · Code Connect + MCP**, **Hybrid 거버넌스**까지 실무 프로덕트 UI 아키텍처를 총망라한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![W3C DTCG 3-Tier Token Architecture](images/01_ds_token_architecture.svg)

## 1. 2025–2026 디자인 시스템 핵심 변화

| 영역 | 2025–2026 최신 표준 | 실무 핵심 효과 |
| :--- | :--- | :--- |
| **토큰 표준** | **W3C DTCG v2025.10** (`$value`/`$type`/OKLCH/Resolver) | Figma ↔ Web/iOS/Android ↔ AI MCP 단일 진실 공급원 |
| **Figma 기능** | **Variables(Modes/Timing)** + **Slot Pattern** + **Code Connect** | Variant 조합 폭발 방지, Detach 제거, 실제 코드 1:1 매핑 |
| **운영 지표** | **Adoption Rate · Detach Rate · Token Coverage · SemVer** | 컴포넌트 유연성 결함 조기 탐지 및 무중단 버전 업그레이드 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: 3계층 디자인 토큰 · W3C DTCG (25%)** — Primitive→Semantic→Component, Variables vs Styles, SemVer
2. **D2: Figma 컴포넌트 · Auto Layout · Slot (25%)** — Boolean/Instance Swap vs Variants, Slot Pattern vs Detach, Hug/Fill 충돌, Atomic Design
3. **D3: Code Connect · 핸드오프 · MCP (25%)** — Code Connect vs Codegen, 상태 매트릭스, Visual Regression(Storybook), Container Queries
4. **D4: 거버넌스 · 기여 모델 · 성과 지표 (25%)** — Centralized/Federated/Hybrid, Adoption vs Detach Rate, Rule of Three, Do/Don't 문서화
""",
    "domain_mds": {
        "domain1": """# Domain 1: 3계층 디자인 토큰 및 W3C DTCG v2025.10 (25%)

- **Primitive**(`blue.500`, 맥락 없음) → **Semantic**(`color.bg.action.primary`, 의도·역할, 테마 전환 핵심) → **Component**(`button.primary.bg`, 필요 시 최소 오버라이드).
- **Figma Variables vs Styles**: **Variables**는 단일 값 + Alias + **Modes(다크모드/브랜드 전환)** 지원; **Styles**는 복합 속성(Typography·다중 Effect) 묶음.
- **SemVer**: 토큰 삭제/이름 변경 = **Major**, 신규 Variant/토큰 추가 = **Minor**, 대비·시각 버그 수정 = **Patch**.
""",
        "domain2": """# Domain 2: Figma 컴포넌트 아키텍처, Auto Layout 및 Slot (25%)

![Component & Governance](images/02_ds_governance_components.svg)

- **Variant 조합 폭발 방지**: 핵심 구조 분기만 Variants로 두고, 아이콘 토글(`Boolean`)·교체(`Instance Swap`)·라벨(`Text`)은 Component Properties로 분리합니다.
- **Slot Pattern**: 모달·카드 내부에 Instance Swap 슬롯을 제공해 디자이너가 **Detach Instance** 하지 않고도 자유롭게 콘텐츠를 주입하게 합니다.
- **Auto Layout 충돌 주의**: 부모 `Hug Contents` + 자식 `Fill Container` 조합은 상호 모순으로 자동 해제됩니다.
""",
        "domain3": """# Domain 3: Code Connect, 핸드오프 및 AI MCP 통합 (25%)

- **Code Connect (+ MCP)**: Dev Mode 기본 CSS 추측 생성과 달리, 실제 코드베이스의 React/Vue 컴포넌트와 Props를 1:1 바인딩해 개발자·AI 에이전트가 프로덕션 컴포넌트를 바로 재사용하게 합니다.
- **Container Queries**: 다양한 폭에 재사용되는 독립 컴포넌트는 뷰포트 `@media` 대신 `container-type: inline-size`로 부모 공간에 적응시킵니다.
""",
        "domain4": """# Domain 4: 거버넌스, 기여 모델 및 성과 지표 (25%)

- **Hybrid 거버넌스**: 코어 팀이 아키텍처·품질 게이트를 관장하고 제품 팀이 RFC를 통해 기여하는 균형 모델.
- **Detach Rate**: 컴포넌트가 삽입된 뒤 연결 해제되는 비율로, 수치가 높다면 **컴포넌트 유연성(Slot/Prop) 결함**의 강력한 신호입니다.
- **Rule of Three**: 2~3개 이상 제품 팀에서 반복 검증된 패턴만 Local에서 Global 시스템으로 승격합니다.
""",
    },
    "glossary_md": """# 📖 Design Systems & Figma 대백과 용어사전

### W3C DTCG (Design Tokens Community Group) v2025.10
`$value`, `$type`, `{alias}` 참조, OKLCH/P3 광색역, Resolver 모듈을 규정한 공식 디자인 토큰 JSON 표준입니다.

### Semantic (Alias) Token
원시 색상(`blue.500`) 대신 역할과 의도(`color.bg.action.primary`)를 표현하는 중간 계층 토큰으로, 다크모드와 멀티 브랜드 전환의 핵심입니다.

### Slot Pattern
컴포넌트 내부에 Instance Swap 플레이스홀더 영역을 두어 인스턴스를 Detach(연결 해제)하지 않고도 자유로운 콘텐츠를 삽입할 수 있게 하는 패턴입니다.

### Figma Code Connect
Figma 컴포넌트와 실제 프로덕션 코드베이스(React/Vue/Swift 등)의 컴포넌트·Props를 1:1 매핑해 정확한 import 스니펫을 제공하는 핸드오프 브리지입니다.

### Detach Rate
라이브러리 컴포넌트가 화면에 삽입된 뒤 연결 해제(Detach)되는 비율. 디자인 부채(Design Debt)와 컴포넌트 유연성 부족을 진단하는 핵심 지표입니다.
""",
}

# ==============================================================================
# 3. Web Accessibility (W3C WCAG 2.2 · IAAP CPACC / WAS · KWCAG 2.2 · EAA 2025)
# ==============================================================================
A11Y_CFG = {
    "slug": "accessibility",
    "prefix": "A11Y",
    "title": "웹 접근성 (WCAG 2.2 · IAAP CPACC/WAS)",
    "short_title": "Web Accessibility (WCAG 2.2)",
    "subtitle": "WCAG 2.2 86개 기준(Target Size 24px·Focus Not Obscured·Accessible Auth) · EAA 2025 & KWCAG 2.2 · WAI-ARIA 제1원칙 · 키보드 포커스 심층 교재 & 2,000문항 CBT",
    "badge_text": "W3C WCAG 2.2 · IAAP CPACC/WAS",
    "accent": "#0d9488",
    "accent_dark": "#0f766e",
    "accent_light": "#f0fdfa",
    "grad_end": "#134e4a",
    "passing_pct": 75,
    "passing_label": "IAAP 75% / WCAG AA 준수",
    "official_count": 75,
    "official_min": 120,
    "glossary_placeholder": "키워드 검색 (예: POUR, 24x24, Focus Not Obscured, 4.5:1, First Rule of ARIA, aria-labelledby, Roving tabindex, aria-live, EAA 2025)...",
    "seed": 20261243,
    "svgs": [
        (
            "01_a11y_wcag22_pour.svg",
            "W3C WCAG 2.2 (86 Criteria) — POUR 4대 원칙 & 신규 핵심 기준",
            "Level AA 법적 표준(EAA 2025 · KWCAG 2.2 33개 항목) & 4.1.1 Parsing 공식 삭제",
            [
                ("1. Perceivable (인식의 용이성)", "CONTRAST & ALT", [
                    ("1.4.3 텍스트 명도대비", "일반 4.5:1 · 큰 텍스트(24px/18.6px Bold) 3:1"),
                    ("1.4.11 비텍스트 대비", "입력테두리·포커스링·아이콘 3:1 (비활성 면제)"),
                    ("대체 텍스트 (alt)", "정보성 이미지 설명 · 장식용 alt=\"\""),
                ]),
                ("2. Operable (운용의 용이성)", "WCAG 2.2 NEW!", [
                    ("2.4.11 Focus Not Obscured", "스티키 헤더가 포커스를 완전히 가리지 않음(AA)"),
                    ("2.5.7 Dragging Movements", "단일 포인터 드래그도 클릭/버튼 대안 필수(AA)"),
                    ("2.5.8 Target Size (Min)", "최소 24×24 CSS px 또는 24px 간격 예외(AA)"),
                ]),
                ("3. Understandable & Robust", "AUTH & ARIA", [
                    ("3.3.8 Accessible Auth", "비밀번호 붙여넣기·Passkey 허용(인지테스트 금지)"),
                    ("3.2.6 / 3.3.7 일관·중복", "도움말 상대위치 일관 · 반복 입력 자동 채움"),
                    ("4.1.1 Parsing 삭제", "WCAG 2.2에서 공식 폐지 · ARIA 4.1.2 집중"),
                ]),
            ],
        ),
        (
            "02_a11y_aria_focus.svg",
            "WAI-ARIA First Rule, Keyboard Focus & Live Regions",
            "Semantic HTML 우선 · Focus Trapping vs Roving tabindex · polite vs assertive",
            [
                ("Semantic HTML First", "FIRST RULE OF ARIA", [
                    ("No ARIA > Bad ARIA", "<button>/<dialog>/<nav> 네이티브 우선"),
                    ("aria-labelledby (1순위)", "화면 요소 ID로 Accessible Name 연결"),
                    ("aria-label vs describedby", "직접 Name 지정 vs 오류·힌트 추가설명"),
                ]),
                ("Keyboard Mechanics", "FOCUS CONTROL", [
                    ("Focus Trapping (모달)", "Tab 순환 가둠 + 배경 inert + 닫힘 복귀"),
                    ("Roving tabindex (위젯)", "탭/툴바 활성만 0 · 나머지 -1 · 화살표 이동"),
                    ("tabindex > 0 금지", "DOM 순서와 시각 순서 불일치 유발 방지"),
                ]),
                ("Dynamic & Legal", "LIVE & COMPLIANCE", [
                    ("aria-live polite / status", "현재 발화 종료 후 알림(토스트·검색결과)"),
                    ("aria-live assertive / alert", "즉시 발화 중단(긴급 오류·세션만료만)"),
                    ("EAA 2025 & KWCAG 2.2", "EU 민간 서비스 의무화 · 국내 33개 항목"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "👁️", "D1: POUR · 명도대비 · WCAG 2.2 신규", 25, 500, "Domain 1: POUR 원칙, 명도 대비 및 WCAG 2.2 신규 성공 기준", [
            ("WCAG 2.2 신규 기준 및 명도 대비 정밀 판별", [
                {
                    "name": "2.5.8 Target Size (Minimum, 24×24px AA) vs 2.5.5 (Enhanced, 44×44px AAA)",
                    "option": "WCAG 2.2 Level AA(2.5.8) 충족을 위해 인터랙티브 타깃을 최소 24×24 CSS px로 설계하거나, 24px 미만일 경우 인접 타깃 중심 간 24px 지름 원이 겹치지 않는 충분한 간격(Spacing Exception)을 확보한다",
                    "best_for": "손 떨림·모바일 터치·저시력 사용자의 오클릭을 방지하면서 밀도 높은 툴바·테이블의 실무 준수선 달성",
                    "constraint": "문단 내 인라인 텍스트 링크와 브라우저 기본 컨트롤은 2.5.8 크기 제한 예외 대상임",
                    "limit": "44×44px(2.5.5)는 AAA 권장 기준이며, 24×24px(2.5.8) 미만 아이콘을 간격 없이 밀집 배치하면 WCAG 2.2 AA 명백한 위반임",
                    "diff": "WCAG 2.2 AA 필수 기준(24×24px + 간격 예외)과 AAA 기준(44×44px)의 경계를 정확히 구분합니다.",
                },
                {
                    "name": "2.4.11 Focus Not Obscured (AA) vs 2.4.12 (AAA) vs 2.4.13 Focus Appearance",
                    "option": "키보드 Tab 이동 시 스티키 헤더·쿠키 배너가 포커스된 요소를 완전히 가리지 않도록 `scroll-margin-top` 등을 적용해 2.4.11(AA)을 준수하고, 일부 가림조차 허용하지 않는 2.4.12(AAA) 및 3:1 대비 변화(2.4.13)와 구분한다",
                    "best_for": "고정 상단 네비게이션이나 하단 플로팅 바 뒤에 키보드 초점이 숨어 사용자가 현재 위치를 잃는 치명적 결함 해결",
                    "constraint": "2.4.11(AA)은 '완전히(entirely)' 가려지지 않으면 통과, 2.4.12(AAA)은 '일부라도' 가려지면 실패",
                    "limit": "CSS `outline: none`을 대체 스타일 없이 제거하거나 `position: sticky` 헤더 높이를 고려하지 않으면 키보드 접근성이 붕괴함",
                    "diff": "WCAG 2.2에서 신설된 3가지 포커스 가시성 기준(2.4.11 AA / 2.4.12 AAA / 2.4.13 AAA)을 정밀 구분합니다.",
                },
                {
                    "name": "명도 대비 (1.4.3 텍스트 4.5:1 / 큰 텍스트 3:1 vs 1.4.11 비텍스트 3:1)",
                    "option": "일반 본문 텍스트는 4.5:1 이상, 큰 텍스트(18pt/24px 일반 또는 14pt/18.66px Bold)와 입력 필드 테두리·포커스 링·기능 아이콘(1.4.11)은 3:1 이상 대비를 적용하되 비활성(Disabled) 컨트롤과 로고는 면제 대상임을 구분한다",
                    "best_for": "저시력·색각 이상·야외 화면 환경에서 텍스트와 UI 경계·상태를 명확하게 식별 가능하도록 보장",
                    "constraint": "색상만으로 오류나 필수 입력을 전달하지 않고 아이콘·텍스트를 병행(1.4.1 Use of Color)",
                    "limit": "연한 회색(`#ccc`) 입력 필드 테두리나 플레이스홀더는 3:1/4.5:1 기준에 미달하는 가장 흔한 접근성 위반임",
                    "diff": "일반 텍스트(4.5:1), 큰 텍스트(3:1), 비텍스트 UI(3:1), 면제 대상(Disabled/로고)의 정확한 수치와 범위를 적용합니다.",
                },
                {
                    "name": "2.5.7 Dragging Movements (AA) & 3.3.8 Accessible Authentication (AA)",
                    "option": "칸반 카드 이동·슬라이더 같은 단일 포인터 드래그에도 클릭/버튼 대안(2.5.7)을 제공하고, 로그인 시 비밀번호 붙여넣기·Passkey·매직링크를 허용해 인지 기능 테스트를 강제하지 않는다(3.3.8)",
                    "best_for": "정밀 드래그가 어려운 운동 장애 사용자와 비밀번호 암기·퍼즐 풀기가 어려운 인지 장애 사용자의 서비스 이용권 보장",
                    "constraint": "3.3.8(AA)은 객체 인식 CAPTCHA·개인 콘텐츠 인식을 예외 허용하지만, 비밀번호 입력창 `onpaste=\"return false\"` 차단은 명백한 위반임",
                    "limit": "단일 포인터 드래그만 지원하고 버튼 대안을 빼거나 비밀번호 관리자 붙여넣기를 차단하면 WCAG 2.2 AA 인증에 실패함",
                    "diff": "WCAG 2.2에서 가장 파급력이 큰 운동(2.5.7)·인지(3.3.8) 신규 기준을 실무 UI에 정확히 적용합니다.",
                },
            ]),
        ]),
        ("domain2", "🏷️", "D2: WAI-ARIA 제1원칙 · 시맨틱 HTML", 25, 500, "Domain 2: WAI-ARIA 제1원칙, Accessible Name 및 시맨틱 HTML", [
            ("WAI-ARIA 제1원칙, 네이밍 우선순위 및 Live Regions", [
                {
                    "name": "First Rule of ARIA ('No ARIA is better than Bad ARIA')",
                    "option": "`<div role=\"button\">`처럼 비시맨틱 태그에 ARIA를 덧씌우는 대신, 키보드 포커스·Enter/Space 동작·역할이 기본 내장된 네이티브 `<button>`, `<a href>`, `<dialog>`, `<nav>`를 최우선 사용한다",
                    "best_for": "불완전한 커스텀 ARIA 위젯이 스크린리더와 키보드 사용자에게 오히려 혼란과 먹통 버튼을 만드는 사고 예방",
                    "constraint": "`<div role=\"button\">`은 `role`만 선언할 뿐 `tabindex=\"0\"`과 `keydown(Enter/Space)` 핸들러를 자동으로 부여하지 않음",
                    "limit": "불필요하거나 잘못된 `aria-*` 속성을 남발하면 브라우저 기본 접근성 트리(Accessibility Tree)를 오염시켜 보조공학 동작을 망가뜨림",
                    "diff": "네이티브 HTML 우선 원칙(First Rule of ARIA)을 통해 최소 코드로 최고 접근성을 달성합니다.",
                },
                {
                    "name": "`aria-labelledby` vs `aria-label` vs `aria-describedby`",
                    "option": "화면에 이미 보이는 제목/레이블 ID로 이름을 연결할 때는 최우선 순위인 `aria-labelledby`, 화면 텍스트 없는 아이콘 버튼은 `aria-label`, 오류 메시지·입력 힌트 등 부가 설명 연결은 `aria-describedby`를 사용한다",
                    "best_for": "접근성 이름(Accessible Name)과 추가 설명(Accessible Description)의 정확한 스크린리더 발화 구조 설계",
                    "constraint": "Accessible Name 계산 우선순위: `aria-labelledby` > `aria-label` > `<label>`/내부 텍스트 > `title`",
                    "limit": "`aria-labelledby`와 `aria-label`을 동시에 쓰면 `aria-labelledby`가 덮어쓰며, 오류 메시지를 `aria-label`에 넣으면 입력창 원래 레이블이 사라짐",
                    "diff": "3가지 핵심 ARIA 네이밍/설명 속성의 우선순위와 역할 차이를 정확히 구분합니다.",
                },
                {
                    "name": "ARIA Live Regions (`aria-live=\"polite\"` vs `\"assertive\"`)",
                    "option": "검색 결과 건수 갱신·저장 완료 토스트는 현재 스크린리더 발화가 끝난 뒤 부드럽게 읽는 `aria-live=\"polite\"`(`role=\"status\"`)를, 즉각적 개입이 필수인 긴급 오류·세션 만료 경고에만 `aria-live=\"assertive\"`(`role=\"alert\"`)를 사용한다",
                    "best_for": "SPA 동적 DOM 변경 사항을 시각 장애인에게 실시간 전달하면서도 발화 끊김(Interrupt) 스트레스 최소화",
                    "constraint": "Live Region 컨테이너는 페이지 초기 로드 시 DOM에 미리 마운트되어 있어야 내부 텍스트 주입 시 보조공학이 안정적으로 감지함",
                    "limit": "일반 알림이나 실시간 카운터에 `aria-live=\"assertive\"`를 남용하면 사용자가 현재 읽던 본문이 끊임없이 중단되어 페이지를 사용할 수 없게 됨",
                    "diff": "발화 중단 여부에 따른 `polite`(`status`)와 `assertive`(`alert`)의 정확한 선택 기준입니다.",
                },
                {
                    "name": "대체 텍스트 (`alt` vs `alt=\"\"` vs `aria-hidden=\"true\"`)",
                    "option": "정보를 전달하는 차트·아이콘에는 핵심 의미를 담은 `alt`를, 순수 장식용 이미지에는 빈 `alt=\"\"`를, 장식용 SVG/아이콘 폰트에는 `aria-hidden=\"true\"`를 적용해 스크린리더 소음을 제거한다",
                    "best_for": "시각 정보 누락 방지와 불필요한 파일명(`img_2026_final.png`) 낭독 제거의 균형",
                    "constraint": "`alt` 속성을 아예 생략하면 스크린리더가 이미지 파일 경로/URL을 그대로 읽어 심각한 사용성 저하 발생",
                    "limit": "링크나 버튼 내부의 유일한 콘텐츠인 아이콘 이미지에 `alt=\"\"`를 넣으면 접근성 이름이 비어 있는 '빈 링크/버튼' 오류가 발생함",
                    "diff": "정보성·장식성·기능성(링크/버튼 내부) 이미지별 정확한 대체 텍스트 처리 규칙입니다.",
                },
            ]),
        ]),
        ("domain3", "⌨️", "D3: 키보드 포커스 · 복합 위젯 · 테스트", 25, 500, "Domain 3: 키보드 포커스 관리, 복합 위젯 및 접근성 감사·테스트", [
            ("Focus Trapping, Roving tabindex 및 자동/수동 감사", [
                {
                    "name": "Focus Trapping (모달 `<dialog>`) vs Roving `tabindex` (탭·툴바)",
                    "option": "모달 다이얼로그는 `showModal()`/Focus Trapping으로 배경을 `inert` 처리하고 닫힐 때 트리거 버튼으로 초점을 복귀시키며, 탭 목록·라디오 그룹 같은 복합 위젯 내부 이동은 Roving `tabindex`(활성 0, 나머지 -1 + 화살표 키)를 적용한다",
                    "best_for": "키보드 사용자가 모달 뒤 숨겨진 배경 링크로 빠져나가는 함정 차단 및 수십 개 탭/툴바 버튼을 Tab 1회로 통과하는 효율성 확보",
                    "constraint": "양수 `tabindex=\"1\"` 이상은 DOM 순서와 탭 순서를 파괴하므로 절대 사용하지 않음(`0`과 `-1`만 사용)",
                    "limit": "탭 20개가 모두 `tabindex=\"0\"`이면 키보드 사용자가 본문에 도달하기 위해 Tab을 20번 눌러야 하며, 모달 닫힘 후 초점이 `<body>` 맨 위로 초기화되면 위치를 잃음",
                    "diff": "모달 가둠(Focus Trapping)과 복합 위젯 화살표 탐색(Roving `tabindex`)의 키보드 인터랙션 패턴을 정확히 구분합니다.",
                },
                {
                    "name": "자동화 도구(axe-core/Lighthouse) vs 수동 키보드·스크린리더 감사",
                    "option": "CI/CD에서 axe-core·Lighthouse 자동 스캔으로 명도대비·누락된 `alt`/ARIA 문법 오류를 사전 차단하고, 자동 도구가 판별 못 하는 `alt` 문맥 적절성·키보드 논리 순서·스크린리더 실제 사용성은 수동 감사(NVDA/VoiceOver)로 검증한다",
                    "best_for": "자동 스캔의 속도(약 30~50% 이슈 포착)와 수동 전문가·보조공학 테스트의 완전성을 결합한 실효적 QA",
                    "constraint": "Lighthouse Accessibility 100점은 '자동 검출 가능한 기본 결함이 없다'는 뜻이지 WCAG 2.2 완전 준수 증명이 아님",
                    "limit": "자동화 도구 100점만 믿고 수동 키보드/스크린리더 검증을 생략하면 포커스 트랩·의미 없는 `alt=\"image\"` 같은 중대 결함이 그대로 배포됨",
                    "diff": "자동화 감사의 한계(30~50% 커버리지)를 정확히 인지하고 수동 검증과 조합하는 IAAP WAS 핵심 원칙입니다.",
                },
                {
                    "name": "Skip Navigation Link & HTML5 Landmark Regions",
                    "option": "페이지 최상단에 '본문으로 건너뛰기(Skip to main content)' 링크를 배치하고 `<header>`, `<nav>`, `<main>`, `<aside>`, `<footer>` 랜드마크와 논리적 `<h1>`~`<h6>` 제목 계층을 구성한다",
                    "best_for": "키보드·스크린리더 사용자가 매 페이지마다 수십 개의 반복 상단 메뉴를 건너뛰고 즉시 핵심 콘텐츠로 이동(2.4.1 Bypass Blocks)",
                    "constraint": "페이지당 `<main>` 랜드마크는 1개만 두고, 복수의 `<nav>`가 있을 때는 `aria-label`로 '주 메뉴'/'푸터 메뉴'를 구분",
                    "limit": "스타일 크기 때문에 `<h1>` 다음 `<h4>`로 건너뛰거나 `<div>`로만 구역을 나누면 스크린리더의 제목·랜드마크 점프 탐색이 무력화됨",
                    "diff": "시각적 스캔에 대응하는 보조공학 사용자의 고속 탐색 구조(Skip Link + Landmarks + Headings)를 설계합니다.",
                },
                {
                    "name": "폼 오류 식별·제안 (3.3.1 / 3.3.3 / 3.3.4) & `aria-invalid`",
                    "option": "입력 오류 발생 시 빨간 테두리(색상)에만 의존하지 않고 `aria-invalid=\"true\"`와 `aria-describedby`로 구체적 수정 방법을 텍스트로 연결하며, 금융·법적 제출 전에는 확인·취소·검토 단계(3.3.4)를 제공한다",
                    "best_for": "시각·인지 장애 사용자가 어떤 필드가 왜 틀렸고 어떻게 고쳐야 하는지 즉시 파악해 폼 이탈과 치명적 결제 실수 방지",
                    "constraint": "제출 실패 시 오류 요약 영역 또는 첫 번째 오류 필드로 포커스를 이동해 스크린리더가 즉시 인지하게 안내",
                    "limit": "상단에 '입력값이 올바르지 않습니다'만 띄우고 어느 필드가 문제인지 연결하지 않으면 폼이 길 때 오류를 찾을 수 없음",
                    "diff": "WCAG 3.3(입력 지원) 기준을 ARIA 속성과 포커스 관리로 완성도 높게 구현합니다.",
                },
            ]),
        ]),
        ("domain4", "⚖️", "D4: 장애 모델 · IAAP CPACC · 글로벌 법규", 25, 500, "Domain 4: 장애 모델(CPACC), 보편적 설계 및 글로벌 법규(EAA 2025 · KWCAG 2.2)", [
            ("장애 모델, 보편적 설계 및 EAA 2025 / KWCAG 2.2 규제", [
                {
                    "name": "장애 모델 구분 (Medical vs Social vs Biopsychosocial Model)",
                    "option": "장애를 개인의 결함·치료 대상으로 보는 Medical Model과 달리, 접근 불가능한 환경·설계 장벽의 산물로 보는 Social Model과 개인 건강·환경 요인의 상호작용을 통합하는 Biopsychosocial Model(WHO ICF)을 이해한다",
                    "best_for": "IAAP CPACC 핵심: '사용자를 고치는 것'이 아니라 '접근 불가능한 디지털 환경과 UI 장벽을 제거하는 것'으로 조직 관점 전환",
                    "constraint": "영구적(Permanent)·일시적(Temporary: 팔 골절)·상황적(Situational: 밝은 야외/한 손 육아) 장애 스펙트럼 포괄",
                    "limit": "Medical Model에만 갇히면 접근성을 소수 장애인을 위한 시혜적 기능으로 축소해 제품 전반의 포용적 설계 기회를 놓침",
                    "diff": "IAAP CPACC 시험 최빈출 이론인 3대 장애 모델의 철학적·실무적 차이를 정확히 구분합니다.",
                },
                {
                    "name": "EAA (European Accessibility Act 2025) & KWCAG 2.2 (33개 항목)",
                    "option": "2025년 6월 28일 전면 시행된 EU EAA(민간 전자상거래·금융·ICT 의무화, EN 301 549)와 기존 24개에서 33개 항목으로 확대된 한국형 KWCAG 2.2(WCAG 2.2 핵심 반영)를 글로벌·국내 컴플라이언스 기준선으로 관리한다",
                    "best_for": "공공기관뿐 아니라 글로벌 B2C·이커머스·핀테크 민간 서비스의 법적 제재·판매 금지 리스크 사전 차단",
                    "constraint": "접근성 선언문(Accessibility Statement) 및 VPAT/ACR(Accessibility Conformance Report)을 B2B 조달 증적으로 최신 유지",
                    "limit": "접근성 법규를 공공기관 웹사이트에만 해당한다고 오해하면 2025년 이후 EU 시장 진출 민간 이커머스·금융 앱이 EAA 위반으로 제재받음",
                    "diff": "2025–2026년 민간 영역까지 확대된 글로벌(EAA/ADA) 및 국내(KWCAG 2.2) 규제 환경을 정확히 반영합니다.",
                },
                {
                    "name": "Universal Design vs Inclusive Design vs Accessibility",
                    "option": "모든 사람이 별도 개조 없이 쓰도록 단일 보편 해법을 지향하는 Universal Design, 다양한 사용자 집단을 설계 과정에 참여시켜 맞춤형 대안을 포용하는 Inclusive Design, 장애인의 동등 접근을 기술 표준(WCAG)으로 보장하는 Accessibility를 구분한다",
                    "best_for": "전사 제품 전략(Inclusive/Universal)과 기술적 컴플라이언스 검증(Accessibility)의 명확한 역할 정렬",
                    "constraint": "보편적 설계 7원칙(공평한 사용, 사용상 유연성, 단순·직관, 인지 가능한 정보, 오류 포용성, 적은 물리적 노력, 접근 공간)",
                    "limit": "단순히 '보편적 디자인' 구호만 외치고 WCAG 2.2 기술 기준(키보드·ARIA·대비)을 검증하지 않으면 스크린리더 사용자의 실제 접근이 차단됨",
                    "diff": "유사해 보이는 3대 포용 디자인 개념의 범위와 실행 방법 차이를 정확히 구분합니다.",
                },
                {
                    "name": "WCAG 2.2에서 공식 삭제된 `4.1.1 Parsing` & Level A/AA/AAA 전략",
                    "option": "WCAG 2.2에서 현대 브라우저 파싱 복구로 인해 공식 삭제된 `4.1.1 Parsing` 대신 `4.1.2 Name, Role, Value`와 신규 AA 기준 5종에 감사 리소스를 집중하며, 전사 표준은 Level AA(A+AA 55개 기준)로 설정한다",
                    "best_for": "구식 WCAG 2.0 체크리스트의 불필요한 HTML 파싱 경고에 매몰되지 않고 실제 보조공학 호환성과 최신 2.2 AA 기준 준수",
                    "constraint": "Level AAA(31개)는 전체 사이트 일괄 강제 대상이 아니라 핵심 콘텐츠·특수 기능에 선택적 강화 목표로 적용",
                    "limit": "WCAG 2.1 기준만 점검하면 2.2에서 추가된 Target Size(24px), Focus Not Obscured, Dragging Movements, Accessible Auth를 모두 놓치게 됨",
                    "diff": "WCAG 2.1 → 2.2 최신 개정 사항(신규 9개 추가, 4.1.1 삭제)과 Level A/AA/AAA 적용 전략을 정확히 반영합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# 웹 접근성 (W3C WCAG 2.2 · IAAP CPACC/WAS · KWCAG 2.2) 종합 학습 가이드

> **W3C WCAG 2.2 (86개 성공 기준, 4.1.1 Parsing 삭제)**, **2025년 6월 시행 EU EAA**, **한국형 KWCAG 2.2 (33개 항목)** 및 **IAAP CPACC/WAS** 핵심을 통합한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![WCAG 2.2 POUR & New Criteria](images/01_a11y_wcag22_pour.svg)

## 1. WCAG 2.2 핵심 개정 & 2025–2026 글로벌 규제

| 항목 | 핵심 내용 |
| :--- | :--- |
| **WCAG 2.2 실무 표준** | **Level A(31) + Level AA(24) = 55개 기준** (전체 86개 · 구 `4.1.1 Parsing` 공식 삭제) |
| **WCAG 2.2 핵심 신설 (AA)** | `2.4.11 Focus Not Obscured`, `2.5.7 Dragging Movements`, `2.5.8 Target Size (24×24px)`, `3.3.7 Redundant Entry`, `3.3.8 Accessible Auth` |
| **법적 강제화 (2025–2026)** | **EU EAA (2025.06.28 전면 시행 — 민간 이커머스·금융 의무화)** · **국내 KWCAG 2.2 (33개 검사항목)** |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: POUR · 명도대비 · WCAG 2.2 신규 (25%)** — 24×24px 타깃, Focus Not Obscured, 4.5:1/3:1 대비, Dragging & Accessible Auth
2. **D2: WAI-ARIA 제1원칙 · 시맨틱 HTML (25%)** — No ARIA > Bad ARIA, `aria-labelledby` vs `aria-label` vs `aria-describedby`, `aria-live`
3. **D3: 키보드 포커스 · 복합 위젯 · 감사 (25%)** — Focus Trapping vs Roving `tabindex`, 자동(axe) vs 수동 감사, Skip Link & Landmarks
4. **D4: 장애 모델 · IAAP CPACC · 글로벌 법규 (25%)** — Medical/Social/Biopsychosocial 모델, EAA 2025 & KWCAG 2.2, Universal vs Inclusive
""",
    "domain_mds": {
        "domain1": """# Domain 1: POUR, 명도 대비 및 WCAG 2.2 신규 기준 (25%)

- **명도 대비**: 일반 텍스트 **4.5:1**, 큰 텍스트(24px 일반 / 18.66px Bold) **3:1**, 비텍스트 UI(입력 테두리·포커스 링·아이콘, `1.4.11`) **3:1** (Disabled·로고 면제).
- **WCAG 2.2 신설 AA 5종**:
  1. `2.4.11 Focus Not Obscured`: 스티키 헤더/배너가 포커스를 **완전히** 가리지 않을 것.
  2. `2.5.7 Dragging Movements`: 단일 포인터 드래그도 클릭/버튼 대안 제공.
  3. `2.5.8 Target Size (Minimum)`: **24×24 CSS px** (또는 24px 간격 예외).
  4. `3.3.7 Redundant Entry`: 동일 프로세스 내 이미 입력한 정보 재입력 강제 금지.
  5. `3.3.8 Accessible Authentication`: 비밀번호 붙여넣기·Passkey 허용(인지 테스트 강제 금지).
""",
        "domain2": """# Domain 2: WAI-ARIA 제1원칙 및 시맨틱 HTML (25%)

![WAI-ARIA & Focus Control](images/02_a11y_aria_focus.svg)

- **First Rule of ARIA**: `<button>`, `<dialog>`, `<nav>` 등 네이티브 HTML로 해결 가능하면 ARIA를 덧씌우지 않습니다.
- **Accessible Name 우선순위**: `aria-labelledby` > `aria-label` > `<label>`/텍스트 > `title`. (`aria-describedby`는 추가 설명 전용)
- **Live Regions**: 일반 토스트·결과 갱신 = `aria-live="polite"` (`role="status"`), 긴급 오류만 `aria-live="assertive"` (`role="alert"`).
""",
        "domain3": """# Domain 3: 키보드 포커스 관리, 복합 위젯 및 감사 (25%)

- **Focus Trapping**: 모달 `<dialog>` 내부에 `Tab` 순환을 가두고 배경을 `inert` 처리, 닫힐 때 원래 트리거 버튼으로 초점 복귀.
- **Roving `tabindex`**: 탭 목록·툴바에서 활성 항목만 `tabindex="0"`, 나머지는 `tabindex="-1"`로 두고 **화살표 키**로 이동. (양수 `tabindex` 절대 금지!)
- **자동 vs 수동 감사**: axe-core/Lighthouse는 전체 이슈의 30~50%만 포착하므로 키보드·스크린리더(NVDA/VoiceOver) 수동 검증이 필수입니다.
""",
        "domain4": """# Domain 4: 장애 모델(CPACC) 및 글로벌 법규 (25%)

- **장애 모델**: **Medical**(개인 결함·치료) vs **Social**(접근 불가능한 환경 장벽) vs **Biopsychosocial**(WHO ICF, 건강+환경 상호작용).
- **EAA 2025 (2025.06.28 시행)**: EU 민간 이커머스·금융·ICT 서비스까지 법적 접근성 의무화.
- **KWCAG 2.2**: 기존 24개에서 **33개 검사항목**으로 확대되어 WCAG 2.2 핵심 기준을 국내 WA 품질인증에 반영.
""",
    },
    "glossary_md": """# 📖 웹 접근성 (WCAG 2.2 · IAAP) 대백과 용어사전

### POUR (Perceivable · Operable · Understandable · Robust)
W3C WCAG의 4대 핵심 원칙(인식의 용이성·운용의 용이성·이해의 용이성·견고성)입니다.

### 2.5.8 Target Size (Minimum, 24×24 CSS px)
WCAG 2.2 Level AA 신규 기준으로, 포인터 타깃을 최소 24×24px로 제공하거나 인접 타깃 간 24px 지름 원이 겹치지 않는 간격을 확보해야 합니다.

### First Rule of ARIA ("No ARIA is better than Bad ARIA")
네이티브 HTML 요소로 구현 가능한 의미와 키보드 동작을 굳이 `<div>` + `role`/`aria-*`로 재구현하지 말라는 W3C 핵심 원칙입니다.

### Roving `tabindex` vs Focus Trapping
Roving `tabindex`는 탭·툴바 같은 복합 위젯 내부를 화살표 키로 이동(활성만 `0`, 나머지 `-1`)하게 하는 패턴이며, Focus Trapping은 모달 내부에 Tab 순환을 가두는 패턴입니다.

### EAA (European Accessibility Act) 2025 & KWCAG 2.2
2025년 6월 전면 시행된 EU 민간 접근성 의무법(EAA)과 33개 검사항목으로 확대된 한국형 웹 콘텐츠 접근성 지침(KWCAG 2.2)입니다.
""",
}


def main():
    build_complete_track(UX_NNG_CFG)
    build_complete_track(DESIGN_SYS_CFG)
    build_complete_track(A11Y_CFG)


if __name__ == "__main__":
    main()
