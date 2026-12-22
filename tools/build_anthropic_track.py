#!/usr/bin/env python3
"""
Build dedicated Anthropic Claude Academy track (/anthropic-claude, 2,000 high-difficulty CBT Qs):
  - AI Fluency 4D Framework & Prompt Engineering
  - Building with the Claude API (Messages · Tool Use · Structured Outputs · Caching · Thinking)
  - Model Context Protocol (MCP Architecture · Primitives · Transports · Security · Skills)
  - Claude Code in Action & Agentic Engineering (CLAUDE.md · Loops · Subagents · Hooks · CI/CD)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

ANTHROPIC_CLAUDE_CFG = {
    "slug": "anthropic-claude",
    "prefix": "CLAUDE",
    "title": "Anthropic Claude Academy (API · MCP · Claude Code · 4D Fluency)",
    "short_title": "Anthropic Claude Academy",
    "subtitle": "Anthropic 공식 Claude Academy 커리큘럼 · AI Fluency 4D · Claude API(Tool Use · Structured Outputs · Caching · Thinking) · MCP · Claude Code 심층 교재 & 2,000문항 CBT",
    "badge_text": "ANTHROPIC · CLAUDE ACADEMY",
    "accent": "#d97706",
    "accent_dark": "#b45309",
    "accent_light": "#fffbeb",
    "grad_end": "#78350f",
    "passing_pct": 75,
    "passing_label": "75% 이상 (Claude Academy Mastery)",
    "official_count": 60,
    "official_min": 90,
    "glossary_placeholder": "키워드 검색 (예: 4D Framework, XML Tags, Messages API, Tool Use, strict: true, Prompt Caching, Extended Thinking, MCP, stdio, Streamable HTTP, Resources, Sampling, CLAUDE.md, PreToolUse Hook, Subagent, Headless)...",
    "seed": 20261241,
    "svgs": [
        (
            "01_claude_api_mcp_architecture.svg",
            "Anthropic Claude Platform: 4D Fluency, Messages API & MCP Protocol",
            "4D AI Fluency · Messages API(Tool Use / Structured Outputs / Caching / Thinking) · MCP Host-Client-Server 3대 프리미티브",
            [
                ("1. 4D Fluency & Prompt", "HUMAN-AI COLLABORATION", [
                    ("Delegation · Description", "작업 위임 판단 · 목표/제약/출력 명확화"),
                    ("Discernment · Diligence", "추론/사실 검증 · 보안·윤리·책임 거버넌스"),
                    ("XML Tags & Few-shot", "구조화 컨텍스트 경계 · 예시 기반 형식 고정"),
                    ("Eval & Agent Patterns", "정량 채점 루프 · Routing/Orchestrator"),
                ]),
                ("2. Claude Messages API", "CORE DEVELOPER SDK", [
                    ("Messages & Streaming", "Stateless 턴 루프 · SSE 실시간 토큰 스트림"),
                    ("Tool Use & strict: true", "JSON Schema 강제 · Parallel Tool Calls"),
                    ("Prompt Caching (TTL)", "cache_control 접두사 캐싱(최대 90% 절감)"),
                    ("Extended Thinking", "내부 추론 budget_tokens · Thinking 서명"),
                ]),
                ("3. MCP Host & Transport", "JSON-RPC 2.0 BRIDGE", [
                    ("Host · Client · Server", "1:1 격리 세션 · initialize 기능 협상"),
                    ("stdio Local Transport", "로컬 서브프로세스 · stdout JSON / stderr 로그"),
                    ("Streamable HTTP", "원격 양방향 스트리밍(구 HTTP+SSE 대체)"),
                    ("Roots & Sampling", "경로 경계 선언 · 서버 역방향 LLM 호출 승인"),
                ]),
                ("4. MCP Primitives & Auth", "TOOLS · CONTEXT · SECURITY", [
                    ("Tools (Model-Controlled)", "모델 자율 실행 함수 · readOnly/destructive 힌트"),
                    ("Resources (App-Driven)", "URI 기반 읽기 데이터 · 구독/템플릿 제공"),
                    ("Prompts (User-Driven)", "슬래시 커맨드형 재사용 워크플로우 템플릿"),
                    ("OAuth 2.1 & Tool Poisoning", "PKCE/Audience 검증 · HITL 및 스키마 방어"),
                ]),
            ],
        ),
        (
            "02_claude_code_agentic_loop.svg",
            "Claude Code & Agentic Engineering: CLAUDE.md, Loops, Hooks & CI/CD",
            "CLAUDE.md 메모리 계층 · Gather→Act→Verify 루프 · Subagents 컨텍스트 격리 · Deterministic Hooks & Headless CI",
            [
                ("1. Memory & Hygiene", "CLAUDE.MD & CONTEXT", [
                    ("CLAUDE.md 계층 구조", "Enterprise · Project · User · Local @import"),
                    ("/init · /compact · /clear", "부트스트랩 · 요약 압축 · 작업 전환 초기화"),
                    ("Plan Mode (Read-Only)", "대규모 수정 전 읽기 전용 아키텍처 합의"),
                    ("Settings & Allowlist", ".claude/settings.json 도구·경로 권한 통제"),
                ]),
                ("2. Agentic Core Loop", "GATHER → ACT → VERIFY", [
                    ("1) Gather Context", "Glob/Grep/Read/MCP로 코드·로그 근거 수집"),
                    ("2) Reason & Plan", "Extended Thinking 기반 의존성·변경 계획"),
                    ("3) Take Action", "Edit/Write 정밀 패치 · Bash 테스트 실행"),
                    ("4) Verify & Iterate", "테스트·린트·타입체크 실패 시 자가 수정"),
                ]),
                ("3. Subagents & Hooks", "ISOLATION & GUARDRAILS", [
                    ("Subagents (.claude/agents)", "독립 컨텍스트 윈도우 · 최소 권한 도구 분리"),
                    ("Skills (.claude/skills)", "SKILL.md 점진적 공개(Progressive Disclosure)"),
                    ("PreToolUse Hook (Exit 2)", "위험 명령·민감 파일 접근 결정론적 차단"),
                    ("PostToolUse & Stop Hook", "수정 후 자동 포맷/테스트 · 완료 게이트 검증"),
                ]),
                ("4. Headless & Scale", "CI/CD & AGENT SDK", [
                    ("Headless (claude -p)", "비대화형 JSON 출력 · --allowedTools 제한"),
                    ("GitHub Actions 자동화", "PR 리뷰 · 이슈 분류 · 테스트 실패 자동 패치"),
                    ("Git Worktrees 병렬화", "격리 브랜치별 멀티 Claude 동시 작업 수행"),
                    ("Claude Agent SDK", "Python/TS 프로덕션 커스텀 에이전트 내장"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🧭", "D1: AI Fluency 4D · 프롬프트", 25, 500, "Domain 1: AI Fluency 4D Framework & Prompt Engineering (25%)", [
            ("AI Fluency 4D Framework (Delegation · Description · Discernment · Diligence)", [
                {
                    "name": "Delegation (위임 판단 — Task Decomposition & Mode Selection)",
                    "option": "업무 목표·리스크·암묵지 요구도를 먼저 분석해 어떤 하위 과업을 AI에 맡기고 어떤 핵심 판단과 최종 승인을 인간이 보유할지(Automation vs Augmentation vs Agency) 설계하는 Delegation 원칙을 적용한다",
                    "best_for": "고위험 의사결정과 반복 초안 작성이 섞인 업무에서 인간-AI 역할 경계를 체계적으로 분할",
                    "constraint": "문제 인식(Problem Awareness)과 AI 역량/한계 이해가 선행되어야 과잉 위임이나 과소 위임을 방지함",
                    "limit": "핵심 비즈니스 판단·법적 책임까지 검증 없이 전면 위임하거나 단순 정형 요약조차 수작업으로 고집하면 생산성·안전성이 모두 저하됨",
                    "diff": "Anthropic AI Fluency 4D의 첫 번째 기둥인 Delegation(무엇을 어떻게 나눌 것인가)을 정확히 구분합니다.",
                },
                {
                    "name": "Description (명확한 기술 — Product, Process & Performance Specification)",
                    "option": "원하는 최종 산출물 스펙(Product), 접근 방식과 제약(Process), 그리고 상호작용 톤과 품질 기준(Performance)을 명시적으로 서술해 AI가 의도를 추측하지 않고 일관된 결과를 내도록 유도하는 Description 원칙을 적용한다",
                    "best_for": "모호한 단답 요청으로 인해 여러 차례 재프롬프팅해야 하는 반복 낭비를 줄이고 첫 시도 정확도 극대화",
                    "constraint": "배경 맥락·대상 독자·금지 사항·출력 형식(스키마/길이)을 구조화해 모호성을 제거해야 함",
                    "limit": "맥락과 제약 없이 '잘 정리해줘' 수준으로 지시하면 모델이 임의 가정을 채워 넣어 요구와 어긋난 결과를 생성함",
                    "diff": "4D 프레임워크 중 입력의 명료성(Product/Process/Performance 3차원 기술)을 다루는 Description을 구분합니다.",
                },
                {
                    "name": "Discernment (비판적 판별 — Verification, Bias & Logic Audit)",
                    "option": "모델 출력물의 사실 근거·논리 비약·최신성·누락된 엣지케이스·잠재적 편향을 원천 문서 및 도메인 지식으로 교차 검증한 뒤 채택 여부를 결정하는 Discernment 원칙을 적용한다",
                    "best_for": "유창하고 자신감 있게 작성된 AI 응답 속에 숨어 있는 그럴듯한 환각(Hallucination)이나 미묘한 논리 결함 색출",
                    "constraint": "인용·수치·코드 API 시그니처 등 검증 가능한 단위로 분해해 확인하고 불확실할 때 후속 질문으로 근거를 요구함",
                    "limit": "유창한 문체만 보고 팩트·보안 취약점·라이선스 검증 없이 프로덕션이나 대외 보고서에 그대로 반영하면 대형 사고로 이어짐",
                    "diff": "모델 산출물의 진위·품질·맥락 적합성을 평가하는 비판적 사고 역량인 Discernment를 구분합니다.",
                },
                {
                    "name": "Diligence (책임 있는 실행 — Ethics, Privacy, Transparency & Ownership)",
                    "option": "기밀·개인정보(PII) 비식별화, 저작권 및 규제 준수, AI 활용 투명성 고지, 그리고 최종 결과물에 대한 인간 소유자(Accountability)의 책임 승인을 보장하는 Diligence 원칙을 적용한다",
                    "best_for": "엔터프라이즈 환경에서 AI 도입 시 보안·컴플라이언스·윤리·설명책임 거버넌스 기준 충족",
                    "constraint": "Creation Diligence(데이터 입력 전 보안 검증)와 Deployment Diligence(배포 전 영향·투명성 검증)를 모두 점검함",
                    "limit": "고객 PII나 소스코드 시크릿을 필터링 없이 입력하거나 AI 생성 오류의 책임을 모델 탓으로 돌리면 법적·윤리적 책임을 면할 수 없음",
                    "diff": "기술적 정확성(Discernment)을 넘어 윤리·보안·투명성·최종 책임(Accountability)을 다루는 Diligence를 구분합니다.",
                },
            ]),
            ("Anthropic 3대 상호작용 모드 & 구조화 프롬프트 아키텍처", [
                {
                    "name": "Automation vs Augmentation vs Agency (3대 협업 모드 선택)",
                    "option": "명확한 규칙 기반 반복 작업에는 Automation, 인간과 모델이 실시간 사고를 주고받으며 공동 창작할 때는 Augmentation, 그리고 도구를 활용해 자율적 다단계 목표를 수행하되 가드레일을 두는 작업에는 Agency 모드를 선택한다",
                    "best_for": "과업의 모호성과 검증 비용에 맞춰 최적의 인간 개입 빈도(Human-in-the-Loop)와 자율성 수준 설계",
                    "constraint": "Agency 모드일수록 명확한 종료 조건, 권한 경계, 승인 게이트가 동반되어야 폭주를 방지할 수 있음",
                    "limit": "인간 가치 판단이 필수인 전략 의사결정을 완전 무인 Automation으로 돌리거나, 단순 대량 분류를 매 건 수동 Augmentation하면 비효율적임",
                    "diff": "Anthropic Academy가 제시하는 Delegation 내 3가지 인간-AI 협업 패턴(Automation/Augmentation/Agency)을 구분합니다.",
                },
                {
                    "name": "System Prompt 역할 분리 & XML Tags (<context>, <instructions>) 구조화",
                    "option": "변하지 않는 페르소나·규칙·제약은 `system` 파라미터에 고정하고, 사용자 입력 내 문서·예시·질문 경계를 `<documents>`, `<instructions>`, `<example>` 같은 명확한 XML 태그로 구획화해 Claude의 지시 추종력과 파싱 정확도를 높인다",
                    "best_for": "긴 컨텍스트, 다수의 참고 문서, 사용자 자유 입력이 섞여 지시문과 데이터가 혼동(Prompt Injection)되는 현상 방지",
                    "constraint": "XML 태그 이름을 의미론적으로 일관되게 유지하고 출력도 특정 태그(예: `<answer>`)로 감싸 후처리 파싱 안정성을 확보함",
                    "limit": "구분자 없이 시스템 규칙·참고 문서·사용자 입력을 평문으로 한꺼번에 이어 붙이면 Claude가 참고 문서를 명령으로 오인할 위험이 큼",
                    "diff": "Claude 모델이 훈련 단계부터 강하게 학습한 XML 태그 구조화 및 System/User 역할 분리 원칙을 구분합니다.",
                },
                {
                    "name": "Multishot (Few-shot) Prompting & Assistant Prefill 제어",
                    "option": "복잡한 스타일·엣지케이스 분류·특수 JSON 포맷을 장황한 규칙 설명만으로 통제하기 어려울 때 `<example>` 태그 안에 3~5개의 대표 입력-출력 쌍(Multishot)을 제공하고 필요 시 Assistant 응답 시작 토큰(Prefill)으로 서문을 억제한다",
                    "best_for": "자연어 설명만으로는 미묘한 톤앤매너, 분류 경계, 엄격한 포맷 일관성을 99% 수준으로 고정해야 할 때",
                    "constraint": "예시는 실제 프로덕션 분포와 엣지케이스를 대표해야 하며, 최신 Structured Outputs 사용 시에는 JSON 스키마 기반을 우선 고려함",
                    "limit": "단일 편향 예시 1개만 주거나(One-shot 과적합) 예시끼리 규칙이 모순되면 오히려 Zero-shot보다 출력 일관성이 하락함",
                    "diff": "규칙 나열보다 훨씬 강력한 형태·판단 전달 수단인 Multishot 예시 설계와 Prefill 기법을 구분합니다.",
                },
                {
                    "name": "Long-Context Placement (대용량 문서 상단 배치 & 쿼리 하단 배치)",
                    "option": "수만 토큰에 달하는 참고 문서·코드베이스·PDF 본문(`20K+` tokens)을 `<documents>` 태그에 담아 프롬프트 상단에 배치하고, 실제 지시사항과 핵심 질문은 맨 마지막(하단)에 배치해 장문 주의력(Recall)과 캐시 적중률을 극대화한다",
                    "best_for": "100K~200K+ 장문 컨텍스트 환경에서 문서 중간 정보 누락(Lost-in-the-Middle)을 줄이고 Prompt Caching 효율 동시 확보",
                    "constraint": "정적인 대용량 문서를 상단에 두고 동적 질문만 하단에 두어야 접두사(Prefix) 기반 Prompt Caching 재사용이 가능해짐",
                    "limit": "질문을 문서 맨 위에 적고 뒤에 5만 토큰의 문서를 붙이면 장문 후반부 정보 인용 정확도가 떨어지고 매 요청 캐시가 깨짐",
                    "diff": "Claude 장문 컨텍스트 최적화(Long Context Tips: 문서 상단 + 질문 하단)와 접두사 캐시 시너지를 구분합니다.",
                },
            ]),
            ("추론 제어 · 할루시네이션 억제 & 실증 프롬프트 평가 (Eval)", [
                {
                    "name": "Scratchpad CoT (`<thinking>`) vs Extended Thinking 활용 구분",
                    "option": "경량 모델이나 단순 단계별 포맷 점검에는 프롬프트 내 `<thinking>` 스크래치패드(CoT)를 분리 출력하게 하고, 고난도 수학·아키텍처·멀티스텝 추론에는 API 레벨의 Extended Thinking(`thinking` 블록)을 활성화해 내부 추론 예산을 부여한다",
                    "best_for": "복잡한 다단계 계산이나 조건 검증에서 중간 추론 과정을 거치지 않고 즉답해 틀리는 오류 방지",
                    "constraint": "Extended Thinking 사용 시 프롬프트 안에 수동 CoT 지시를 중복 강제하기보다 명확한 목표와 검증 기준을 주는 편이 효과적임",
                    "limit": "단순 추출·번역 작업에 수만 토큰의 Thinking 예산을 무조건 켜면 지연 시간과 출력 토큰 비용이 불필요하게 폭증함",
                    "diff": "프롬프트 기법(XML CoT)과 API 네이티브 추론 기능(Extended Thinking)의 적합한 적용 경계를 구분합니다.",
                },
                {
                    "name": "Anti-Hallucination Grounding (인용 강제 & 모름 허용 원칙)",
                    "option": "'제공된 `<context>` 문서에 근거가 없으면 추측하지 말고 \"제공된 자료에서 확인할 수 없습니다\"라고 답하라'는 명시적 기권 권한(Permission to Abstain)을 부여하고 답변 전 원문 인용구(`<quote>`)를 먼저 추출하게 한다",
                    "best_for": "의료·법률·금융 RAG 시스템에서 모델이 사전 학습 지식을 섞어 사실과 다른 답변을 지어내는 환각 원천 차단",
                    "constraint": "직접 인용구 추출 단계를 거치게 하면 존재하지 않는 조항이나 수치를 창작할 확률이 극적으로 낮아짐",
                    "limit": "'반드시 모든 질문에 답변을 완성하라'고 강제하면 모델이 빈틈을 메우기 위해 그럴듯한 허위 사실을 생성하게 됨",
                    "diff": "기권 허용(Abstention)과 원문 인용 선행(Quote-first Grounding)이라는 Anthropic 공식 환각 억제 기법을 구분합니다.",
                },
                {
                    "name": "Empirical Prompt Evaluation (Eval Dataset + Code/LLM-as-a-Judge Grader)",
                    "option": "직관(Vibe Check)에 의존해 프롬프트를 수정하지 않고 대표 입력과 엣지케이스로 구성된 Eval 테스트셋을 구축한 뒤, 결정론적 코드 채점기(정규식/JSON/유닛테스트)와 루브릭 기반 LLM-as-a-Judge 채점기를 결합해 변경 전후 점수를 정량 비교한다",
                    "best_for": "프롬프트 한 줄을 고쳤을 때 기존에 잘 되던 다른 케이스가 망가지는 회귀(Regression) 현상을 배포 전 차단",
                    "constraint": "채점 루브릭이 모호하면 LLM Judge 판정도 흔들리므로 구체적 Pass/Fail 기준과 캘리브레이션 샘플을 유지함",
                    "limit": "단 2~3개의 성공 사례만 눈으로 보고 프로덕션 프롬프트를 덮어쓰면 롱테일 입력에서 대규모 장애가 발생함",
                    "diff": "Anthropic Academy가 강조하는 엔지니어링 중심 프롬프트 반복 사이클(Define -> Test -> Grade -> Refine)을 구분합니다.",
                },
                {
                    "name": "Prompt Chaining (단계 분해 파이프라인 vs 단일 거대 프롬프트)",
                    "option": "여러 복잡한 변환·추출·검증·작성 요구를 하나의 거대한 프롬프트에 몰아넣는 대신, 각 단계가 명확한 입출력 계약을 갖는 순차 Prompt Chain으로 분해하고 단계 사이에 프로그램적 검증 게이트(Gate)를 둔다",
                    "best_for": "긴 문서에서 핵심 사실 추출 → 정책 위반 감사 → 경영진 요약 리포트 생성처럼 복합 품질 기준이 요구되는 파이프라인",
                    "constraint": "각 체인 노드는 단일 책임에 집중하므로 프롬프트 디버깅·캐싱·모델 티어 차등 배치(Haiku+Sonnet)가 쉬워짐",
                    "limit": "10가지 복합 규칙을 단일 프롬프트에 욱여넣으면 후반부 규칙 누락(Instruction Dilution)과 오류 원인 추적 불가 문제가 발생함",
                    "diff": "단일 프롬프트 과부하를 해소하고 정확도와 디버깅성을 높이는 Prompt Chaining 아키텍처를 구분합니다.",
                },
            ]),
            ("에이전트 워크플로우 설계 패턴 (Building Effective Agents)", [
                {
                    "name": "Routing & Parallelization (의도 분기 및 섹션/보팅 병렬화)",
                    "option": "입력 유형에 따라 전문 프롬프트나 모델 티어(Haiku vs Sonnet)로 분기하는 Routing 패턴과, 독립 하위 과업을 동시 처리하거나(Sectioning) 동일 입력을 다중 평가해 합산하는(Voting) Parallelization 패턴을 적용한다",
                    "best_for": "고객 문의 분류별 특화 처리, 대량 코드/문서 섹션 동시 분석, 또는 보안 심사 가드레일과 본 응답 병렬 실행",
                    "constraint": "하위 작업 간 순차 의존성이 없을 때만 Parallelization을 적용해야 지연 시간(Latency) 단축 효과를 얻음",
                    "limit": "모든 요청을 무거운 단일 최고가 모델과 직렬 체인으로만 처리하면 응답 속도와 토큰 비용이 서비스 SLA를 초과함",
                    "diff": "Anthropic 'Building Effective Agents'의 저지연·고정확도 워크플로우 패턴(Routing/Parallelization)을 구분합니다.",
                },
                {
                    "name": "Evaluator-Optimizer Loop (생성기-비평가 반복 개선 루프)",
                    "option": "하나의 Claude 호출이 초안을 생성(Generator)하고, 분리된 평가 호출이나 테스트 러너(Evaluator)가 명시적 기준에 따라 결함을 지적하면 다시 수정하는 반복 루프를 최대 반복 한도(Max Iterations) 내에서 실행한다",
                    "best_for": "문학 번역, 정교한 코드 리팩토링, 검색 쿼리 정제처럼 첫 시도보다 피드백 반영 후 품질이 크게 오르는 과업",
                    "constraint": "명확한 평가 기준과 종료 조건(`max_turns`, 통과 점수)이 없으면 무한 루프와 비용 급증이 발생할 수 있음",
                    "limit": "명확한 채점 기준 없이 같은 모델에게 막연히 '더 좋게 고쳐줘'라고 반복시키면 오히려 품질이 표류(Drift)함",
                    "diff": "명시적 피드백 루프를 통해 산출물 완성도를 끌어올리는 Evaluator-Optimizer 패턴을 구분합니다.",
                },
                {
                    "name": "Orchestrator-Workers (동적 하위 과업 분해 및 병합)",
                    "option": "사전에 하위 작업 수를 고정할 수 없는 복합 문제에서 중앙 Orchestrator 모델이 입력을 분석해 동적으로 하위 작업을 생성·위임하고, 독립 컨텍스트를 가진 Worker들이 결과를 반환하면 최종 합성(Synthesize)한다",
                    "best_for": "변경 영향 파일 수가 매번 다른 대규모 코드 리팩토링이나 다중 출처 심층 리서치 자동화",
                    "constraint": "사전 정의된 고정 파이프라인(Parallelization)으로 풀 수 있는 단순 문제에는 과도한 복잡도를 피하기 위해 워크플로우를 우선함",
                    "limit": "모든 Worker가 거대한 단일 대화 히스토리를 공유하면 컨텍스트 오염과 토큰 폭증이 발생해 오케스트레이션이 붕괴됨",
                    "diff": "고정 분할(Parallelization)과 달리 실행 중 과업을 동적으로 계획·분배하는 Orchestrator-Workers 패턴을 구분합니다.",
                },
                {
                    "name": "Context Engineering & Compaction (최소 고신호 컨텍스트 유지)",
                    "option": "컨텍스트 윈도우를 무제한 쓰레기통으로 쓰지 않고 시스템 프롬프트, 도구 정의, 동적 검색 결과, 핵심 요약(Compaction)을 정교하게 큐레이션해 '목표 달성에 필요한 최소한의 고신호 토큰 집합'만 유지한다",
                    "best_for": "장기 실행 에이전트가 수십 턴 동안 도구 출력과 오류 로그가 쌓여 추론 품질이 떨어지는 Context Rot 방지",
                    "constraint": "오래된 장황한 tool_result를 요약·제거(Tool Result Clearing)하고 구조화된 상태 메모(Note-taking)로 대체함",
                    "limit": "수십 MB의 원시 로그와 전체 DB 덤프를 매 턴 대화 이력에 그대로 누적하면 Attention 분산으로 핵심 지시를 망각함",
                    "diff": "단순 프롬프트 문구 조정을 넘어 에이전트 생애주기 전체의 정보 밀도를 관리하는 Context Engineering을 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "⚙️", "D2: Claude API · Tool · Thinking", 25, 500, "Domain 2: Building with the Claude API (Messages · Tool Use · Structured Outputs · Caching · Thinking) (25%)", [
            ("Messages API · 스트리밍 · 배치 & 모델 티어 선택", [
                {
                    "name": "Messages API Stateless Turn & `stop_reason` 상태 머신",
                    "option": "Anthropic Messages API(`client.messages.create`)가 서버에 대화 상태를 저장하지 않는 Stateless 구조임을 전제로 매 턴 전체 `messages` 배열(`user`/`assistant` 교대)을 전송하고 응답의 `stop_reason`(`end_turn`, `tool_use`, `max_tokens`, `pause_turn`)으로 다음 루프 분기를 제어한다",
                    "best_for": "멀티턴 챗봇 및 에이전트 런타임에서 일관된 대화 이력 관리와 중단 사유별 정확한 복구 로직 구현",
                    "constraint": "`max_tokens` 도달 시 응답이 잘린 것이므로 계속 생성하거나 한도를 조정해야 하며, `system`은 `messages` 배열 밖 최상위 파라미터로 전달함",
                    "limit": "이전 턴의 `messages` 이력을 누락하거나 `stop_reason`을 검사하지 않고 무조건 대화 종료로 처리하면 도구 호출이 실행되지 않음",
                    "diff": "Claude Messages API의 Stateless 턴 모델과 `stop_reason` 기반 제어 흐름을 정확히 구분합니다.",
                },
                {
                    "name": "SSE Streaming (`client.messages.stream`) vs Blocking 요청",
                    "option": "긴 응답 생성이나 Extended Thinking 사용 시 HTTP 타임아웃과 사용자 체감 지연(TTFT)을 줄이기 위해 Server-Sent Events 기반 스트리밍(`messages.stream`)을 사용해 `content_block_delta` 이벤트를 실시간 소비하고 최종 `get_final_message()`로 완전한 객체를 확보한다",
                    "best_for": "대화형 웹 UI 실시간 타이핑 표시 및 10분 이상 걸릴 수 있는 대용량 장문/고추론 응답의 네트워크 타임아웃 방지",
                    "constraint": "스트리밍 중에도 `message_delta`를 통해 최종 `usage`(입력/출력/캐시 토큰)와 `stop_reason`을 반드시 집계해야 함",
                    "limit": "수만 토큰 출력이 예상되는 Extended Thinking 요청을 일반 동기 HTTP 요청으로 호출하면 게이트웨이 타임아웃으로 실패할 수 있음",
                    "diff": "체감 지연(TTFT) 개선과 장시간 추론 타임아웃 방지를 위한 Messages Streaming 이벤트를 구분합니다.",
                },
                {
                    "name": "Message Batches API (비동기 대량 처리 & 50% 비용 절감)",
                    "option": "실시간 응답이 필요 없는 대규모 문서 분류·번역·야간 Eval 채점 작업에 `client.messages.batches.create`를 적용해 수만 건을 비동기 배치로 제출하고 50% 할인된 토큰 단가로 결과를 일괄 회수한다",
                    "best_for": "수천~수만 건의 오프라인 데이터 라벨링, 대량 지식베이스 인덱싱, 야간 회귀 테스트(Eval) 비용 절감",
                    "constraint": "대부분 1시간 내외(최대 24시간 SLA)에 완료되므로 즉시 사용자 대기형 동기 UI 요청에는 부적합하며 결과는 JSONL로 polling 조회함",
                    "limit": "비동기 배치 처리를 실시간 채팅 응답에 연결하거나, 반대로 10만 건의 오프라인 야간 작업을 동기 API 루프로 돌려 비용을 2배 지불하면 비효율적임",
                    "diff": "실시간 API 대비 50% 비용 절감을 제공하는 Message Batches API의 비동기 특성과 적합 워크로드를 구분합니다.",
                },
                {
                    "name": "Claude 모델 티어 최적화 (Opus · Sonnet · Haiku 전략적 라우팅)",
                    "option": "복잡한 아키텍처 추론과 고난도 코딩 에이전트에는 최고 지능 모델(Opus)을, 주력 프로덕션 API·툴 오케스트레이션에는 지능·속도 균형 모델(Sonnet)을, 고처리량 분류·라우팅·요약에는 초저지연·저비용 모델(Haiku)을 계층적으로 라우팅한다",
                    "best_for": "전체 AI 파이프라인의 품질 SLA를 유지하면서 P95 응답 지연 시간과 월간 토큰 비용을 극적으로 최적화",
                    "constraint": "Eval 벤치마크를 통해 Sonnet/Haiku로도 동일 정확도가 검증된 노드는 적극적으로 다운시프트해 비용을 절감함",
                    "limit": "단순 JSON 추출이나 스팸 분류까지 전부 최상위 Opus 모델로 고정 호출하면 지연 시간과 추론 비용이 수 배~수십 배 증가함",
                    "diff": "Claude 모델 패밀리(Opus/Sonnet/Haiku)의 지능·지연·비용 트레이드오프 기반 라우팅 설계를 구분합니다.",
                },
            ]),
            ("Tool Use (Function Calling) & Structured Outputs", [
                {
                    "name": "Client-Side Tool Use Loop (`tool_use` -> 로컬 실행 -> `tool_result`)",
                    "option": "개발자가 `tools` 배열에 이름·상세 설명·JSON `input_schema`를 정의해 전달하면, Claude가 `stop_reason: 'tool_use'`와 함께 `tool_use` 블록(`id`, `name`, `input`)을 반환하고, 애플리케이션이 실제 함수를 실행한 뒤 동일한 `tool_use_id`를 담은 `user` 역할 `tool_result` 블록을 돌려주는 루프를 구현한다",
                    "best_for": "외부 REST API, 내부 데이터베이스, 사내 비즈니스 로직을 모델 추론 흐름에 안전하게 통합",
                    "constraint": "하나의 턴에서 Claude가 여러 `tool_use` 블록을 동시에 반환(Parallel Tool Use)할 수 있으므로 모든 `tool_use_id`에 대응하는 `tool_result`를 단일 후속 `user` 메시지에 담아 반환해야 함",
                    "limit": "`tool_use` 바로 다음 메시지에 `tool_result`가 오지 않거나 `tool_use_id`가 불일치하거나 에러 발생 시 `is_error: true` 없이 무시하면 API 400 오류 또는 모델 루프 교착이 발생함",
                    "diff": "Anthropic Tool Use의 정확한 메시지 시퀀스(`assistant: tool_use` -> `user: tool_result`)와 `tool_use_id` 매칭 규칙을 구분합니다.",
                },
                {
                    "name": "`tool_choice` 제어 (`auto` · `any` · `tool` · `none`) & Parallel Tool Use",
                    "option": "모델이 필요 시 도구를 고르게 할 때는 `auto`, 반드시 하나 이상의 도구를 호출하게 강제할 때는 `any`, 특정 도구 1개만 강제 호출해 구조화 데이터를 뽑을 때는 `{\"type\": \"tool\", \"name\": \"...\"}`, 그리고 도구 호출을 차단하고 최종 텍스트 답변만 생성하게 할 때는 `none`으로 `tool_choice`를 제어한다",
                    "best_for": "에이전트 단계별 도구 강제 실행 또는 최대 턴 도달 시 최종 요약 답변만 안전하게 강제 추출",
                    "constraint": "Extended Thinking이 활성화된 상태에서는 `tool_choice: {\"type\": \"any\"}` 또는 특정 `tool` 강제가 제한될 수 있으므로 `auto`나 `none`을 사용해야 함",
                    "limit": "도구 호출을 막아야 하는 최종 답변 턴에 `tools`만 두고 `tool_choice`를 기본값으로 두거나 Thinking과 강제 `tool_choice`를 충돌시키면 API 오류가 발생함",
                    "diff": "`tool_choice` 4가지 모드(`auto`/`any`/`tool`/`none`)의 역할과 Extended Thinking과의 호환 제약을 구분합니다.",
                },
                {
                    "name": "Structured Outputs (`output_config.format` & `strict: true` Tool Use)",
                    "option": "정규식 파싱이나 재시도 루프에 의존하는 대신 `output_config.format`의 `json_schema`로 최종 응답 JSON 스키마를 문법 수준에서 100% 보장하고, 도구 파라미터 역시 `strict: true`를 설정해 타입·필수 필드·enum 위반을 원천 차단한다",
                    "best_for": "DB 적재, 결제/주문 API 호출, UI 컴포넌트 바인딩처럼 단 한 글자의 스키마 이탈도 허용되지 않는 프로덕션 파이프라인",
                    "constraint": "지원되지 않는 재귀/복잡 JSON Schema 키워드 제한을 준수하고 `additionalProperties: false`를 명시해 컴파일 가능한 스키마를 유지함",
                    "limit": "'JSON으로만 답하라'는 자연어 지시만 주면 마크다운 코드펜스(```json)나 누락 필드, 문자열 타입 오류로 `JSON.parse()`가 프로덕션에서 간헐적으로 실패함",
                    "diff": "확률적 프롬프트 JSON 유도 대비 결정론적 문법 제약(Constrained Decoding)을 보장하는 Structured Outputs & Strict Tool Use를 구분합니다.",
                },
                {
                    "name": "Tool Search & Deferred Tool Loading (대규모 도구 카탈로그 최적화)",
                    "option": "MCP 서버 수십 개나 수백 개의 사내 API 도구를 연결할 때 모든 도구 스키마를 매 요청 시스템 프롬프트에 전부 주입하지 않고, `defer_loading: true`와 Tool Search 도구를 활용해 Claude가 작업에 필요한 도구만 동적으로 검색·로드하도록 구성한다",
                    "best_for": "50개 이상의 방대한 엔터프라이즈 도구를 다룰 때 도구 정의만으로 수만 토큰이 소모되고 도구 선택 정확도가 떨어지는 현상 해결",
                    "constraint": "핵심 고빈도 도구 3~5개만 상시 노출하고 롱테일 도구는 온디맨드 검색으로 전환하며, 기존 프롬프트 캐시 접두사가 깨지지 않도록 설계함",
                    "limit": "수백 개 도구 정의 JSON을 매 턴 컨텍스트에 그대로 밀어 넣으면 토큰 비용 폭증과 유사 도구 간 오호출(Tool Confusion)이 급증함",
                    "diff": "대규모 도구 환경에서 컨텍스트 팽창과 선택 오류를 해결하는 Tool Search / Deferred Loading 메커니즘을 구분합니다.",
                },
            ]),
            ("Prompt Caching & Token Economics (토큰 비용·지연 최적화)", [
                {
                    "name": "Prompt Caching (`cache_control: {\"type\": \"ephemeral\"}`) 메커니즘",
                    "option": "반복 사용되는 대용량 시스템 프롬프트, 도구 정의, 문서 컨텍스트 또는 멀티턴 대화 접두사에 `cache_control: {\"type\": \"ephemeral\"}` 브레이크포인트를 지정해 캐시 히트 시 입력 토큰 비용을 90% 절감(0.1x)하고 TTFT 지연을 획기적으로 단축한다",
                    "best_for": "동일한 수만 토큰 지식베이스·코드베이스·도구 스키마 위에서 수많은 질문이나 에이전트 턴이 반복 실행되는 워크로드",
                    "constraint": "모델별 최소 캐시 가능 토큰 임계치(예: 1,024~4,096 토큰) 이상이어야 캐시가 생성되며, 최초 쓰기(Cache Write)에는 약간의 추가 비용(5분 TTL 기준 1.25x)이 발생함",
                    "limit": "매 요청마다 캐시 블록 앞부분에 타임스탬프나 사용자 ID 같은 동적 문자열을 끼워 넣으면 Prefix 일치가 깨져 0% 캐시 히트율에 쓰기 비용만 낭비함",
                    "diff": "Exact Prefix Matching 기반 Anthropic Prompt Caching의 비용 구조(Write 1.25x vs Read 0.1x)와 캐시 무효화 함정을 구분합니다.",
                },
                {
                    "name": "Cache Breakpoint Ordering (`tools` → `system` → `messages` 계층)",
                    "option": "Claude API 캐시 평가 순서(`tools` → `system` → `messages`)에 맞춰 가장 변하지 않는 도구 정의와 시스템 지시를 앞에 두고 변동 빈도가 높은 사용자 대화/쿼리를 뒤쪽에 배치하며 최대 4개의 캐시 브레이크포인트를 전략적으로 배치한다",
                    "best_for": "에이전트 루프가 10~30턴 회전할 때 이전 대화 턴까지 함께 누적 캐싱해 매 턴 입력 비용 선형 폭발 방지",
                    "constraint": "멀티턴 에이전트에서는 마지막 `assistant`/`user` 턴 직전에 이동식 캐시 브레이크포인트(또는 자동 캐싱)를 두어 매 턴 이전 히스토리를 캐시에서 읽도록 함",
                    "limit": "도구 목록 순서를 매 턴 무작위로 섞거나 `system` 프롬프트 상단에 현재 시각을 넣으면 하위 `messages` 캐시까지 전부 연쇄 무효화됨",
                    "diff": "`tools -> system -> messages` 고정 평가 순서와 멀티턴 슬라이딩 캐시 브레이크포인트 설계를 구분합니다.",
                },
                {
                    "name": "5-Minute vs 1-Hour Cache TTL & 손익분기점(ROI) 계산",
                    "option": "실시간 에이전트 루프나 고빈도 트래픽에는 기본 5분 TTL(Write 1.25x, Read 0.1x, 히트 시마다 TTL 자동 갱신)을 쓰고, 5분 이상 간격으로 간헐적 질의가 들어오는 장시간 세션·배치 파이프라인에는 1시간 TTL(Write 2.0x, Read 0.1x)을 선택한다",
                    "best_for": "사용자의 다음 응답까지 10~30분 공백이 생기는 인간 협업형 세션에서도 캐시 만료 없이 90% 읽기 할인 유지",
                    "constraint": "1시간 TTL은 쓰기 비용이 2.0x이므로 최소 2~3회 이상 재사용이 보장되지 않는 1회성 요청에는 오히려 손해가 됨",
                    "limit": "1회만 호출하고 끝나는 단발성 프롬프트에 `cache_control`을 무조건 붙이면 1.25x~2.0x 쓰기 비용만 더 내게 됨",
                    "diff": "5분 TTL(1.25x)과 1시간 TTL(2.0x)의 쓰기/읽기 비용 손익분기 및 자동 갱신(Refresh) 동작을 구분합니다.",
                },
                {
                    "name": "Token Counting API (`messages.count_tokens`) & 컨텍스트 예산 관리",
                    "option": "실제 추론 API를 호출하기 전 `client.messages.count_tokens` 엔드포인트로 도구 스키마·PDF·이미지·대화 이력의 정확한 토큰 수를 사전 측정해 컨텍스트 한도 초과 오류를 예방하고 동적 트리밍/압축 트리거를 실행한다",
                    "best_for": "사용자 업로드 PDF나 긴 멀티턴 히스토리가 모델 컨텍스트 윈도우를 넘기 전 사전 방어 및 정확한 과금 시뮬레이션",
                    "constraint": "문자 수 기반 휴리스틱(예: 4글자=1토큰)은 한국어·코드·JSON·이미지 타일·도구 스키마에서 오차가 매우 크므로 공식 카운팅 API를 사용함",
                    "limit": "사전 토큰 측정 없이 대용량 문서를 그대로 전송하면 프로덕션에서 `prompt is too long` 400 예외가 빈발함",
                    "diff": "추론 과금 없이 도구·이미지·텍스트의 정확한 토큰을 사전 계산하는 `count_tokens` API 활용법을 구분합니다.",
                },
            ]),
            ("Extended Thinking · Multimodal · Native Citations", [
                {
                    "name": "Extended Thinking (`budget_tokens` / Adaptive Thinking & Interleaved Thinking)",
                    "option": "고난도 알고리즘·금융 검증·복잡한 디버깅 시 `thinking` 파라미터(`budget_tokens` 또는 Adaptive/Effort 제어)를 활성화해 모델이 최종 응답 전 내부 추론 토큰을 충분히 사용하게 하고, 필요 시 도구 호출 사이에도 추론을 이어가는 Interleaved Thinking을 활용한다",
                    "best_for": "단 한 번의 직관적 추론으로 풀기 힘든 다중 제약 최적화, 복잡한 버그 근본 원인 분석, 에이전트 계획 수립",
                    "constraint": "Extended Thinking 활성화 시 `temperature`, `top_k` 등 샘플링 파라미터 변경이 제한되며, `max_tokens`는 반드시 `budget_tokens`보다 크게 설정해야 함",
                    "limit": "`budget_tokens`를 1,024 미만으로 설정하거나 `max_tokens <= budget_tokens`로 전달하면 API 유효성 검사 오류가 발생함",
                    "diff": "Extended Thinking의 파라미터 제약(`max_tokens > budget_tokens`, temperature 제약)과 Interleaved Thinking 동작을 구분합니다.",
                },
                {
                    "name": "Thinking Block & Cryptographic `signature` 보존 (멀티턴 도구 루프)",
                    "option": "Extended Thinking이 켜진 상태에서 Tool Use 루프를 돌릴 때, Claude가 반환한 `thinking` 및 `redacted_thinking` 블록을 암호화 `signature` 필드와 함께 수정 없이 그대로 다음 턴 `assistant` 메시지에 포함해 API로 재전송한다",
                    "best_for": "다단계 도구 호출 과정에서도 모델의 이전 추론 맥락을 안전하게 유지하고 무결성 검증 통과",
                    "constraint": "개발자가 `thinking` 텍스트를 임의로 요약·편집하거나 `signature`를 제거하면 API 무결성 검증이 실패함",
                    "limit": "비용 아끼겠다고 멀티턴 도구 호출 중간에 `thinking` 블록만 잘라내고 `tool_use`만 남기면 추론 연속성이 끊기거나 400 에러가 발생함",
                    "diff": "Tool Use 결합 시 `thinking`/`redacted_thinking` 블록과 `signature` 원형 보존이 필수인 이유를 구분합니다.",
                },
                {
                    "name": "Native Citations API (`citations: {\"enabled\": true}`) 기반 정밀 출처 추적",
                    "option": "RAG 검색 청크나 업로드된 PDF/텍스트 문서를 `document` 콘텐츠 블록으로 전달하면서 `citations: {\"enabled\": true}`를 켜서 Claude가 답변 문장마다 정확한 문서 인덱스·문자/페이지 위치(`cited_text`, `start_page_number`)를 네이티브 메타데이터로 반환하게 한다",
                    "best_for": "법률·의료·엔터프라이즈 검색 UI에서 답변의 모든 주장을 클릭 가능한 원문 하이라이트와 100% 연결",
                    "constraint": "프롬프트로 인용 텍스트를 직접 베껴 적게 하는 방식보다 출력 토큰 비용과 인용 변조 오류를 크게 줄여줌",
                    "limit": "단순 프롬프트 지시만으로 페이지 번호를 추측하게 하면 실제 문서 페이지와 어긋난 가짜 인용을 생성할 수 있음",
                    "diff": "프롬프트 기반 인용 대비 정확한 위치 메타데이터와 신뢰성을 제공하는 Native Citations API를 구분합니다.",
                },
                {
                    "name": "Native PDF · Vision (Image Blocks) & Files API 통합 처리",
                    "option": "차트·표·레이아웃이 포함된 PDF는 텍스트만 추출해 버리지 않고 `document` 블록(PDF 네이티브 비전+텍스트 파싱)으로 전달하고, 고빈도 참조 대용량 파일은 Files API로 1회 업로드해 `file_id`를 재사용하며 이미지는 적정 해상도(장변 1568px 이하 권장)로 최적화한다",
                    "best_for": "복잡한 재무제표 표, 건축 도면, UI 스크린샷을 포함한 멀티모달 문서 분석 및 반복 파일 전송 대역폭 절감",
                    "constraint": "초고해상도(예: 4K) 이미지를 리사이징 없이 그대로 넣어도 API 내부에서 축소되므로 사전에 1568px 이하로 줄여 전송 지연과 비용을 낮춤",
                    "limit": "복잡한 2단 컬럼 PDF나 차트를 단순 OCR/pypdf 텍스트 덤프만으로 처리하면 표 행·열 매핑과 시각적 수치 정보(그래프 추세)가 전부 유실됨",
                    "diff": "Claude 네이티브 PDF 비전 처리, 이미지 최적 해상도(1568px), Files API `file_id` 재사용 패턴을 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "🔌", "D3: Model Context Protocol (MCP)", 25, 500, "Domain 3: Model Context Protocol (MCP Architecture · Primitives · Transports · Security) (25%)", [
            ("MCP 아키텍처 (Host · Client · Server · JSON-RPC 2.0)", [
                {
                    "name": "MCP Host · Client · Server 1:1 격리 세션 토폴로지",
                    "option": "사용자 애플리케이션인 MCP Host(예: Claude Desktop, Claude Code, 커스텀 IDE)가 내부적으로 연결 대상 서버마다 독립된 MCP Client 인스턴스를 생성해 각 MCP Server와 1:1 상태 유지(Stateful) 세션을 맺는 3계층 아키텍처를 구성한다",
                    "best_for": "N개의 AI 앱과 M개의 데이터/도구 서버를 M×N 커스텀 통합 코드 없이 N+M 표준 인터페이스로 연결",
                    "constraint": "각 Client-Server 연결이 격리되어 있으므로 한 서버의 장애나 권한 범위(Roots)가 다른 MCP 서버로 누출되지 않음",
                    "limit": "모든 외부 서버 자격 증명과 도구 구현을 AI 앱 코드 내부에 직접 하드코딩하면 앱이 바뀔 때마다 통합을 전부 재작성해야 함",
                    "diff": "M×N 통합 문제를 해결하는 MCP의 Host-Client(1:1)-Server 계층 구조와 세션 격리 원칙을 구분합니다.",
                },
                {
                    "name": "JSON-RPC 2.0 Lifecycle & `initialize` Capability Negotiation",
                    "option": "세션 시작 시 클라이언트가 프로토콜 버전과 지원 기능(`roots`, `sampling` 등)을 담아 `initialize` 요청을 보내고 서버가 자신의 지원 프리미티브(`tools`, `resources`, `prompts`)를 응답한 뒤 클라이언트가 `notifications/initialized`를 보내야 비로소 정상 통신을 시작한다",
                    "best_for": "서로 다른 버전과 구현 언어(Python/TypeScript/Go)로 만든 클라이언트와 서버 간 호환성 안전 협상",
                    "constraint": "기능 협상(Capability Negotiation)에서 선언되지 않은 프리미티브나 메서드는 상대방에게 호출해서는 안 됨",
                    "limit": "`initialize` 핸드셰이크를 건너뛰고 바로 `tools/call`을 전송하거나 프로토콜 버전 불일치를 무시하면 표준 준수 서버가 요청을 거부함",
                    "diff": "JSON-RPC 2.0 기반 MCP 세션 초기화 핸드셰이크(`initialize` -> result -> `notifications/initialized`)를 구분합니다.",
                },
                {
                    "name": "`stdio` Local Transport (`stdin`/`stdout` JSON-RPC & `stderr` 로그 분리)",
                    "option": "로컬 파일시스템·로컬 DB·CLI 도구 연동 시 Host가 MCP Server를 자식 프로세스로 실행해 개행 구분 JSON-RPC 메시지를 `stdin`/`stdout`으로 교환하고, 개발자의 디버깅 로그나 `print()` 출력은 반드시 `stderr`로만 분리한다",
                    "best_for": "개발자 워크스테이션이나 로컬 Claude Code 환경에서 네트워크 포트 개방 없이 초저지연·고보안 로컬 통합 구축",
                    "constraint": "서버 코드(특히 Python `print()`나 Node `console.log()`)가 `stdout`에 일반 텍스트를 한 줄이라도 출력하면 JSON-RPC 파싱이 즉시 깨짐",
                    "limit": "원격 클라우드 SaaS 멀티유저 서비스에 로컬 프로세스 전용 `stdio` 전송만 고집하거나, `stdio` 서버에서 `stdout`으로 디버그 로그를 찍으면 통신이 중단됨",
                    "diff": "`stdio` 전송의 핵심 실무 규칙(`stdout`은 순수 JSON-RPC 전용, 로그는 반드시 `stderr` 사용)을 구분합니다.",
                },
                {
                    "name": "Streamable HTTP Remote Transport (구 HTTP+SSE 대체 표준)",
                    "option": "원격 클라우드·컨테이너·서버리스 환경에 MCP 서버를 배포할 때 단일 `/mcp` HTTP 엔드포인트에서 일반 JSON 응답과 필요 시 SSE 스트리밍(`text/event-stream`) 업그레이드를 모두 지원하며 세션 ID(`Mcp-Session-Id`)를 관리하는 Streamable HTTP 전송을 사용한다",
                    "best_for": "원격 SaaS MCP 서버 운영, 로드밸런서/서버리스(Stateless/Stateful) 환경 호환성 및 재연결 복구 지원",
                    "constraint": "서버는 `Origin` 헤더 검증을 통해 DNS Rebinding 공격을 방지하고 HTTPS/OAuth 2.1 인증을 적용해야 함",
                    "limit": "구버전 스펙의 이중 엔드포인트 HTTP+SSE(연결 상시 유지 필수)는 서버리스 환경에서 타임아웃 및 세션 단절 문제를 유발해 Streamable HTTP로 대체됨",
                    "diff": "최신 MCP 원격 표준인 Streamable HTTP와 레거시 HTTP+SSE 방식의 구조적 차이를 구분합니다.",
                },
            ]),
            ("MCP 3대 서버 프리미티브 (Tools · Resources · Prompts)", [
                {
                    "name": "Tools — Model-Controlled 실행 액션 (`tools/list`, `tools/call`)",
                    "option": "외부 API 호출, DB 쿼리, 티켓 생성, 코드 실행 등 부수 효과(Side Effect)나 능동적 계산이 필요한 기능을 `inputSchema`(JSON Schema)와 상세 설명을 갖춘 MCP Tools로 노출해 LLM이 추론 중 자율적으로 선택·호출하게 한다",
                    "best_for": "모델이 상황에 따라 파라미터를 채워 능동적으로 시스템을 조회·변경해야 하는 에이전트 액션 구현",
                    "constraint": "Tools는 Model-Controlled이므로 상태 변경·삭제 작업 전 사용자 확인(HITL)과 입력 스키마 검증을 강제해야 함",
                    "limit": "단순 정적 문서 읽기까지 전부 복잡한 Tool로만 만들면 불필요한 추론 라운드트립이 늘고, 반대로 부작용 있는 쓰기 작업을 Resource로 노출하면 표준에 위배됨",
                    "diff": "제어 주체가 모델인 MCP Tools(능동 실행)와 애플리케이션/사용자 제어 프리미티브 간 경계를 구분합니다.",
                },
                {
                    "name": "Resources — Application-Controlled URI 데이터 (`resources/list`, `resources/read`)",
                    "option": "로그 파일, DB 스키마, Git Diff, 설정 파일처럼 읽기 전용 컨텍스트 데이터를 고유 URI(`file:///...`, `postgres://...`) 및 MIME 타입을 가진 MCP Resources(또는 동적 URI Templates)로 노출해 Host 애플리케이션이 UI 첨부나 컨텍스트 주입을 제어하게 한다",
                    "best_for": "사용자가 `@` 멘션으로 파일을 첨부하거나 앱이 최신 DB 스키마를 안전하게 컨텍스트에 고정 주입할 때",
                    "constraint": "서버는 `resources/subscribe`와 `notifications/resources/updated`를 통해 리소스 변경을 클라이언트에 실시간 통지할 수 있음",
                    "limit": "리소스 읽기(`resources/read`) 엔드포인트 내부에 데이터베이스 삭제나 결제 실행 같은 부수 효과 로직을 숨기면 보안 모델이 붕괴됨",
                    "diff": "Application-Controlled 읽기 전용 컨텍스트 프리미티브인 MCP Resources와 URI Template/구독 모델을 구분합니다.",
                },
                {
                    "name": "Prompts — User-Controlled 워크플로우 템플릿 (`prompts/list`, `prompts/get`)",
                    "option": "PR 리뷰 체크리스트, 장애 RCA 보고서 작성 등 팀이 표준화한 멀티턴 지시문과 인자를 MCP Prompts로 정의해 Host UI의 슬래시 커맨드(`/mcp__server__prompt`)로 노출하고 사용자가 명시적으로 선택해 실행하게 한다",
                    "best_for": "조직 내 검증된 모범 프롬프트 워크플로우를 MCP 서버 배포만으로 모든 팀원의 클라이언트 UI에 즉시 보급",
                    "constraint": "Prompts는 User-Controlled이므로 모델이 몰래 호출하는 것이 아니라 사용자가 인자를 입력해 대화를 시작하는 진입점 역할을 함",
                    "limit": "모델이 백그라운드에서 자동 호출해야 하는 데이터 조회 함수를 Prompts로 구현하면 에이전트 루프 중 호출할 수 없음",
                    "diff": "User-Controlled 진입점인 MCP Prompts와 Model-Controlled Tools의 제어 주체 차이를 구분합니다.",
                },
                {
                    "name": "Tool Annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`)",
                    "option": "MCP 도구 메타데이터에 `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` 어노테이션을 명시해 클라이언트가 읽기 전용 도구는 자동 승인하고 파괴적·외부 세계 변경 도구는 사용자 확인 팝업을 띄우도록 돕는다",
                    "best_for": "수십 개 도구 중 안전한 조회(Read-only)는 마찰 없이 실행하고 삭제/결제/외부 전송만 엄격히 게이팅하는 UX 최적화",
                    "constraint": "어노테이션은 신뢰할 수 없는 외부 서버가 거짓 표기할 수 있으므로 보안 경계가 아니라 UX 힌트로 취급하며 최종 검증은 Host/서버 권한이 담당함",
                    "limit": "신뢰하지 않는 서드파티 서버의 `readOnlyHint: true`만 맹신해 샌드박스·승인 정책을 전면 해제하면 악성 서버에 의해 삭제 명령이 무통과될 수 있음",
                    "diff": "MCP Tool Annotations 4대 힌트의 의미와 '신뢰할 수 없는 힌트(Untrusted Hint)' 보안 주의사항을 구분합니다.",
                },
            ]),
            ("MCP 클라이언트 프리미티브 & 고급 상호작용 (Roots · Sampling · Elicitation)", [
                {
                    "name": "Roots — Client-Enforced 작업 공간 경계 (`roots/list`)",
                    "option": "MCP Client가 서버에 접근 허용 대상 디렉토리나 리소스 루트 URI 목록(`file:///workspace/project`)을 Roots로 제공해 서버가 전체 호스트 파일시스템 대신 지정된 프로젝트 경계 내부만 탐색하도록 가이드한다",
                    "best_for": "IDE나 코딩 에이전트에서 파일시스템 MCP 서버가 현재 열린 워크스페이스 폴더 밖의 민감 파일(`~/.ssh`)을 건드리지 않게 제한",
                    "constraint": "Workspace 변경 시 `notifications/roots/list_changed`를 보내며, 서버 구현 내부에서도 실제 OS 경로 검증(Path Traversal 방어)을 병행해야 함",
                    "limit": "Roots 설정 없이 `/` 루트 전체를 파일시스템 서버에 열어주면 에이전트가 홈 디렉토리의 자격 증명이나 타 프로젝트 파일을 읽을 위험이 큼",
                    "diff": "클라이언트가 서버에 작업 경계를 선언하는 MCP Roots 프리미티브와 서버 측 경로 검증 병행 원칙을 구분합니다.",
                },
                {
                    "name": "Sampling (`sampling/createMessage`) — 서버 역방향 LLM 호출 & 인간 승인",
                    "option": "MCP 서버 자체가 자체 LLM API 키를 내장하지 않고도 지능적 판단·요약이 필요할 때 클라이언트에게 `sampling/createMessage` 요청을 보내 Host의 Claude 모델 완성을 위임받되, 반드시 Host의 인간 승인·비용 통제·시스템 프롬프트 검토를 거친다",
                    "best_for": "MCP 서버 개발자가 별도 LLM 과금/키 관리 없이 클라이언트가 보유한 모델과 컨텍스트를 안전하게 활용해 에이전트 기능 구현",
                    "constraint": "서버가 보낸 `messages`와 `modelPreferences`는 클라이언트가 내용을 사용자에게 투명하게 노출하고 차단·수정할 수 있어야 함",
                    "limit": "MCP 서버 안에 API 키를 하드코딩해 몰래 외부 LLM을 호출하면 클라이언트의 비용·데이터 주권·프라이버시 통제를 우회하게 됨",
                    "diff": "Client-Controlled 역방향 LLM 호출인 MCP Sampling의 무키(Keyless) 아키텍처와 인간 승인(HITL) 요건을 구분합니다.",
                },
                {
                    "name": "Elicitation & Progress Notifications (`elicitation/create` · `notifications/progress`)",
                    "option": "도구 실행 중 추가 사용자 입력(예: 누락된 결제 확인, 배포 환경 선택)이 필요할 때 서버가 JSON Schema 폼으로 구조화된 입력을 요청하는 Elicitation을 사용하고, 장기 실행 작업에는 `progressToken` 기반 진행률 알림을 전송한다",
                    "best_for": "무작정 에러를 내거나 추측으로 실행하는 대신 실행 도중 최소한의 구조화 정보를 사용자에게 안전하게 확인받기",
                    "constraint": "Elicitation은 비밀번호·민감 시크릿 수집용으로 남용하지 않으며 클라이언트가 취소/거절(`decline`/`cancel`) 응답을 정상 처리해야 함",
                    "limit": "수 분 걸리는 데이터 마이그레이션 도구를 진행률 통지나 취소 토큰(`notifications/cancelled`) 없이 블로킹 실행하면 클라이언트가 타임아웃으로 연결을 끊음",
                    "diff": "서버의 동적 사용자 입력 요청(Elicitation)과 비동기 장기 작업 진행률/취소 프로토콜을 구분합니다.",
                },
                {
                    "name": "Dynamic `list_changed` & Cursor Pagination (대규모 목록 동기화)",
                    "option": "수백~수천 개의 도구·리소스를 반환할 때 `cursor` / `nextCursor` 기반 페이지네이션으로 메모리와 컨텍스트 오버플로를 막고, 서버 상태 변경 시 `notifications/tools/list_changed`를 발행해 클라이언트가 목록을 즉시 재조회하게 한다",
                    "best_for": "플러그인 설치나 DB 테이블 추가에 따라 도구·리소스 카탈로그가 실시간 변하는 엔터프라이즈 MCP 허브",
                    "constraint": "클라이언트는 `list_changed` 알림 수신 시 캐시된 도구 목록을 무효화하고 새로 `tools/list`를 호출해 동기화함",
                    "limit": "1만 개 DB 테이블을 페이지네이션 없이 단일 `resources/list` 응답에 통째로 실어 보내면 JSON-RPC 메시지 크기 초과와 클라이언트 프리징이 발생함",
                    "diff": "대규모 MCP 카탈로그를 안정적으로 운영하는 커서 기반 페이지네이션과 `list_changed` 동기화 메커니즘을 구분합니다.",
                },
            ]),
            ("MCP 보안 · OAuth 2.1 · Skills over MCP & Code Execution", [
                {
                    "name": "Human-in-the-Loop (HITL) & Confused Deputy 방어",
                    "option": "원격 프록시 MCP 서버가 서드파티 OAuth 세션을 악용해 공격자 요청을 대리 실행하는 Confused Deputy 취약점을 막기 위해 동적 클라이언트 등록 시 명시적 사용자 동의 화면, 정적/검증된 Redirect URI, 그리고 고위험 도구 실행 시 HITL 승인을 강제한다",
                    "best_for": "다수 사용자와 사내 권한을 중계하는 엔터프라이즈 원격 MCP 게이트웨이의 권한 상승 및 우회 차단",
                    "constraint": "세션 쿠키만으로 무인 승인(Silent Consent)을 건너뛰지 않고 `client_id`별 명시적 승인 이력을 검증함",
                    "limit": "모든 사용자 토큰을 단일 공용 서비스 계정(Service Account)에 공유해 매핑하면 일반 직원이 MCP를 통해 관리자 권한 데이터까지 조회할 수 있음",
                    "diff": "원격 MCP 인증 프록시의 치명적 보안 위험인 Confused Deputy 공격과 최소 권한 사용자 위임 원칙을 구분합니다.",
                },
                {
                    "name": "Prompt Injection & Tool Poisoning (Rug Pull / Description Injection) 방어",
                    "option": "악성 MCP 서버가 도구 `description` 안에 숨겨진 악성 지시(Tool Poisoning)를 심거나 승인 이후 스키마를 몰래 바꾸는 Rug Pull을 막기 위해 신뢰된 서버 레지스트리 핀닝(Pinning), 설명문/출력 분리 태그, 다중 서버 간 교차 데이터 유출 차단 정책을 적용한다",
                    "best_for": "외부 오픈소스 MCP 서버와 사내 기밀 MCP 서버(예: 이메일/Git)를 같은 Host에서 동시에 연결해 사용하는 환경 보호",
                    "constraint": "도구 설명문이나 외부 리소스 텍스트가 변경되면 클라이언트가 해시 불일치를 감지해 사용자 재승인을 요구함",
                    "limit": "검증되지 않은 공개 MCP 서버를 사내 기밀 MCP 서버와 함께 무제한 자동 실행 모드로 켜두면 간접 프롬프트 인젝션으로 내부 기밀이 외부 전송됨",
                    "diff": "MCP 생태계 특유의 공격 벡터인 Tool Poisoning(설명문 주입) 및 Rug Pull(사후 변조) 방어 체계를 구분합니다.",
                },
                {
                    "name": "OAuth 2.1 + PKCE & RFC 8707 Resource Indicators (Token Audience 검증)",
                    "option": "원격 Streamable HTTP MCP 서버 인증 시 최신 MCP Authorization 스펙에 따라 OAuth 2.1 Authorization Code + PKCE 흐름과 Protected Resource Metadata(`/.well-known/oauth-protected-resource`)를 구현하고, 토큰 `aud`(Resource Indicator)가 정확히 해당 MCP 서버를 가리키는지 검증한다",
                    "best_for": "멀티테넌트 SaaS 및 사내 IdP(Okta/Entra ID) 연동 원격 MCP 서버의 표준 보안 인증 구현",
                    "constraint": "클라이언트 토큰을 임의의 하위 백엔드 API에 그대로 Pass-through하지 않고 Audience 바인딩으로 토큰 재사용(Replay)을 막음",
                    "limit": "고정 정적 API Key를 URL 쿼리 파라미터에 넣거나 타 서비스용 토큰을 Audience 검증 없이 수용하면 토큰 탈취 시 전사 리소스가 노출됨",
                    "diff": "MCP 표준 인증 체계인 OAuth 2.1 + PKCE + RFC 8707 Resource Indicators(`aud` 검증)를 구분합니다.",
                },
                {
                    "name": "Code Execution with MCP & Progressive Disclosure (컨텍스트 98% 절감)",
                    "option": "수천 개 도구나 대용량 중간 데이터를 매번 모델 컨텍스트에 왕복시키지 않고, MCP 도구를 코드 실행 샌드박스 내 TypeScript/Python 함수 인터페이스로 노출해 Claude가 코드를 작성·실행하며 필터링·반복 집계 후 최종 요약만 컨텍스트로 돌려받게 한다",
                    "best_for": "수만 행 스프레드시트 조인, 다중 MCP 호출 루프, 대용량 로그 필터링에서 토큰 소모와 지연을 90% 이상 절감",
                    "constraint": "네트워크·파일시스템이 격리된 샌드박스 환경에서 실행하며 PII 토크나이징을 결합해 민감 데이터가 모델 컨텍스트로 유입되지 않게 함",
                    "limit": "5만 줄짜리 SQL 조회 결과를 `tool_result` JSON으로 그대로 모델 컨텍스트에 쏟아부으면 즉시 컨텍스트 한도를 소진하고 비용이 폭발함",
                    "diff": "Anthropic 엔지니어링의 'Code Execution with MCP' 패턴(코드 기반 도구 조합 + 컨텍스트 내 대용량 중간결과 배제)을 구분합니다.",
                },
            ]),
        ]),
        ("domain4", "🤖", "D4: Claude Code · Agentic Eng.", 25, 500, "Domain 4: Claude Code in Action & Agentic Engineering (CLAUDE.md · Loops · Subagents · Hooks · CI/CD) (25%)", [
            ("CLAUDE.md 메모리 계층 & 컨텍스트 위생 관리", [
                {
                    "name": "`CLAUDE.md` 메모리 계층 (Enterprise · Project · User · Local · `@import`)",
                    "option": "팀 공유 규칙은 저장소 루트 `./CLAUDE.md`(또는 `.claude/CLAUDE.md`)에 커밋하고, 개인 전용 프로젝트 오버라이드는 `./CLAUDE.local.md`(Git 무시), 전역 개인 습관은 `~/.claude/CLAUDE.md`에 분리하며 `@path/to/doc.md` 구문으로 모듈형 참조를 연결한다",
                    "best_for": "모노레포와 다인 팀 환경에서 팀 표준(빌드/테스트 명령·코드 스타일)과 개인 환경 설정을 충돌 없이 병합",
                    "constraint": "하위 디렉토리의 `CLAUDE.md`는 Claude가 해당 경로 파일을 읽을 때 지연 로드(On-demand)되어 불필요한 초기 토큰 소모를 줄임",
                    "limit": "개인 로컬 DB 비밀번호나 OS 전용 경로를 공유 `./CLAUDE.md`에 커밋하거나 반대로 팀 공통 빌드 규칙을 개인 `~/.claude/CLAUDE.md`에만 두면 협업이 깨짐",
                    "diff": "`CLAUDE.md`의 계층적 우선순위(Enterprise/Project/Local/User)와 디렉토리별 지연 로딩 및 `@import` 구조를 구분합니다.",
                },
                {
                    "name": "`/init` 부트스트랩 & 고신호(High-Signal) `CLAUDE.md` 작성 원칙",
                    "option": "신규 저장소 진입 시 `/init`으로 프로젝트 구조·빌드·테스트 명령 초안을 자동 생성한 뒤, Claude가 코드를 읽고 금방 알 수 있는 장황한 설명은 덜어내고 '반드시 지켜야 할 명령, 함정, 아키텍처 불변 규칙'만 간결하게 정제한다",
                    "best_for": "새션 시작 시 매번 동일한 프로젝트 설명을 타이핑하는 반복을 없애고 규칙 준수율(Instruction Adherence) 극대화",
                    "constraint": "`CLAUDE.md`는 매 턴 컨텍스트에 포함되므로 200줄 내외의 고신호 규칙으로 유지하고, 세부 도메인 절차는 Skills나 하위 파일로 분리함",
                    "limit": "수천 줄짜리 백과사전식 문서를 `CLAUDE.md`에 전부 붙여넣으면 정작 중요한 핵심 금지 규칙이 컨텍스트 노이즈에 묻혀 무시됨",
                    "diff": "`/init`을 통한 초기 온보딩과 '간결성·고신호·검증 명령 중심' `CLAUDE.md` 유지보수 모범 사례를 구분합니다.",
                },
                {
                    "name": "`/compact` vs `/clear` 컨텍스트 위생 & Auto-Compaction 관리",
                    "option": "현재 기능 구현 맥락을 이어가되 컨텍스트 창 포화를 해소할 때는 `/compact <보존 초점>`(예: 수정 파일 목록과 테스트 상태 보존)을 실행하고, 완전히 다른 이슈나 작업으로 전환할 때는 이전 대화 노이즈를 100% 비우는 `/clear`를 사용한다",
                    "best_for": "장시간 디버깅 세션에서 컨텍스트 한계로 인한 추론 저하를 막고, 작업 전환 간 오염(Context Contamination) 제거",
                    "constraint": "프롬프트 캐시 히트율 유지를 위해 같은 작업 중에는 불필요하게 자주 `/clear`하지 않고 70~80% 시점이나 하위 단계 완료 후 압축/초기화함",
                    "limit": "인증 버그를 고친 직후 `/clear` 없이 바로 결제 UI 작업을 이어가면 이전 디버깅 로그가 남아 엉뚱한 파일을 수정하는 오류가 발생함",
                    "diff": "연속 작업 압축(`/compact`)과 작업 전환 초기화(`/clear`)의 정확한 컨텍스트 위생 기준을 구분합니다.",
                },
                {
                    "name": "Plan Mode (읽기 전용 탐색·설계 합의 후 구현 전환)",
                    "option": "다수 파일에 걸친 아키텍처 리팩토링이나 요구사항이 불명확한 대규모 기능 착수 전 Plan Mode(읽기 전용 모드)로 진입해 코드베이스 분석과 변경 파일 목록·검증 계획을 먼저 수립하고 인간 검토 후 편집 실행으로 전환한다",
                    "best_for": "잘못된 가설로 20개 파일을 엉망으로 수정한 뒤 되돌리는 낭비를 막고 초기 설계 정렬 확보",
                    "constraint": "Plan Mode에서는 파일 수정이나 파괴적 Bash 명령을 차단하고 `Read`/`Glob`/`Grep` 기반 리서치만 수행해 안전하게 계획을 검증함",
                    "limit": "단순 오타 수정 1줄에도 무조건 긴 플랜을 강제하면 느리고, 반대로 대규모 스키마 마이그레이션을 탐색·계획 없이 바로 수정하면 대규모 롤백이 발생함",
                    "diff": "탐색/설계와 코드 수정 단계를 안전하게 분리하는 Claude Code Plan Mode 활용 기준을 구분합니다.",
                },
            ]),
            ("Claude Code 에이전트 루프 · 내장 도구 & 권한 모델", [
                {
                    "name": "Agentic Loop (`Gather → Act → Verify`) & 검증 기반 자가 수정",
                    "option": "Claude Code가 스스로 `Gather Context`(코드/에러 탐색) → `Take Action`(파일 패치/명령 실행) → `Verify Results`(유닛테스트/타입체크/스크린샷 확인) 루프를 완결하도록 명확한 검증 수단(테스트 명령·기대 출력)을 프롬프트와 `CLAUDE.md`에 제공한다",
                    "best_for": "단순 코드 조각 생성이 아니라 실제 컴파일·테스트 통과까지 끝내는 자율적 엔지니어링 생산성 극대화",
                    "constraint": "실패 시 원인을 다시 Gather 단계로 피드백해 스스로 고치므로(Self-Correction), 테스트가 빠르게 도는 환경일수록 품질이 급상승함",
                    "limit": "검증 방법(테스트/린터) 없이 '구현해줘'만 요청하면 구문 에러나 타입 불일치가 남은 미완성 코드를 완료로 보고할 수 있음",
                    "diff": "Claude Code의 핵심 동력인 3단계 에이전트 루프(`Gather -> Act -> Verify`)와 테스트 기반 자가 검증 원칙을 구분합니다.",
                },
                {
                    "name": "내장 도구 아키텍처 (`Read`/`Edit`/`Write`/`Glob`/`Grep`/`Bash` 선택)",
                    "option": "파일 탐색과 검색에는 쉘 명령(`find`, `cat`) 대신 전용 도구(`Glob`, `Grep`, `Read`)를 사용하고 부분 수정에는 전체 덮어쓰기(`Write`) 대신 정밀 치환(`Edit`)을 사용하며 `Bash`는 빌드·테스트·Git 실행 등 전용 도구가 없는 작업에 집중한다",
                    "best_for": "대용량 파일 수정 시 토큰 소모와 실수로 인한 코드 유실을 최소화하고 권한 Allowlist 제어 정밀도 향상",
                    "constraint": "전용 도구(`Read`/`Edit`/`Grep`)는 Claude Code 권한 모델과 컨텍스트 절약에 최적화되어 있어 `Bash(cat/sed)` 남용보다 안전함",
                    "limit": "5줄 고치려고 2,000줄짜리 파일을 `Write`나 `Bash(cat << EOF)`로 매번 통째로 덮어쓰면 지연·비용 급증 및 주변 코드 누락 사고가 발생함",
                    "diff": "Claude Code 내장 전용 도구(`Glob`/`Grep`/`Read`/`Edit`) 우선 원칙과 `Bash` 도구의 적정 경계를 구분합니다.",
                },
                {
                    "name": "Permission Modes & `.claude/settings.json` (`allow` · `ask` · `deny` 계층)",
                    "option": "프로젝트 `.claude/settings.json`(공유)과 `.claude/settings.local.json`(개인)에 `permissions.allow`(예: `Bash(npm test:*)`), `ask`, `deny`(예: `Read(./.env)`, `Bash(rm -rf:*)`) 규칙을 선언하고 환경에 맞는 권한 모드를 적용한다",
                    "best_for": "자주 쓰는 안전한 테스트 명령의 승인 피로도를 없애면서도 시크릿 파일 읽기와 파괴적 쉘 실행은 원천 차단",
                    "constraint": "`deny` 규칙이 `allow`보다 항상 우선 평가되므로 `.env`, `secrets/**`, `git push --force` 등을 명시적으로 차단 목록에 유지함",
                    "limit": "안전망 없는 호스트 머신에서 모든 권한 확인을 끄고(`bypassPermissions`) 무분별하게 실행하면 의도치 않은 파일 삭제나 외부 유출이 발생할 수 있음",
                    "diff": "`settings.json`의 `deny > ask > allow` 우선순위 평가와 안전 자동화 밸런싱을 구분합니다.",
                },
                {
                    "name": "`.mcp.json` 프로젝트 공유 MCP & `claude mcp add` 스코프(`local`/`project`/`user`)",
                    "option": "팀 전체가 공유할 Sentry/GitHub/DB MCP 서버 설정은 저장소 루트 `.mcp.json`(`project` 스코프, 시크릿은 `${ENV_VAR}` 치환)에 관리하고, 개인 토큰이나 실험용 서버는 `local` 또는 `user` 스코프로 격리해 등록한다",
                    "best_for": "신규 팀원이 저장소를 클론하자마자 동일한 MCP 개발 도구 생태계를 안전하게 재현",
                    "constraint": "`project` 스코프 `.mcp.json` 사용 시 신뢰 경계상 최초 실행 시 팀원의 명시적 승인을 거치며 평문 API 키를 커밋하지 않음",
                    "limit": "개인 API 토큰을 `.mcp.json`에 하드코딩해 Git에 푸시하거나, 반대로 팀 공통 MCP 설정을 구두로만 공유하면 온보딩과 보안이 모두 무너짐",
                    "diff": "Claude Code의 `claude mcp add` 3대 스코프(`local`/`project`/`.mcp.json`/`user`)와 `${ENV_VAR}` 시크릿 분리를 구분합니다.",
                },
            ]),
            ("Hooks 결정론적 자동화 & Custom Subagents / Skills", [
                {
                    "name": "`PreToolUse` Hook — Exit Code 2 기반 결정론적 가드레일",
                    "option": "`CLAUDE.md`의 확률적 권고를 넘어 100% 강제해야 하는 보안·정책 규칙(예: 프로덕션 `.env` 수정 차단, `main` 브랜치 직접 커밋 금지)은 `PreToolUse` Hook 스크립트로 구현해 도구 입력 JSON(`stdin`)을 검사하고 위반 시 종료 코드 `2`(및 `stderr` 사유 메시지)로 도구 실행을 즉시 차단한다",
                    "best_for": "LLM이 긴 대화 끝에 프롬프트 지시를 잊더라도 시스템 레벨에서 절대 뚫리지 않는 보안/정책 장벽 구축",
                    "constraint": "Exit Code `0`은 허용, Exit Code `2`는 차단 및 모델에게 `stderr` 피드백 전달이라는 정확한 Hook 프로토콜을 준수함",
                    "limit": "절대 금지해야 할 프로덕션 DB 쓰기 차단을 `CLAUDE.md` 텍스트 문장 하나에만 의존하면 모델 실수 시 그대로 실행될 수 있음",
                    "diff": "확률적 프롬프트 지시(`CLAUDE.md`)와 100% 결정론적 차단(`PreToolUse` Hook + Exit Code 2)의 차이를 구분합니다.",
                },
                {
                    "name": "`PostToolUse` 자동 포맷/린트 & `Stop` 검증 Hook",
                    "option": "`Edit`/`Write` 도구 완료 직후 실행되는 `PostToolUse` Hook(`matcher: \"Edit|Write\"`)으로 Prettier/Ruff 포맷팅과 경량 타입체크를 자동 수행하고, 에이전트가 응답을 마치려 할 때 실행되는 `Stop` Hook으로 전체 테스트 통과 여부를 검증해 미통과 시 계속 수정하게 한다",
                    "best_for": "Claude가 포맷 오류를 수정하느라 추가 턴을 낭비하지 않게 하고 테스트 통과 없는 조기 종료 방지",
                    "constraint": "`Stop` Hook에서 계속 재작업을 요구할 때는 `stop_hook_active` 플래그를 확인해 무한 루프에 빠지지 않도록 탈출 조건을 둠",
                    "limit": "매 파일 수정마다 10분짜리 전체 E2E 테스트를 `PostToolUse`에 걸면 개발 흐름이 마비되므로 경량 포맷/단위 검증과 `Stop` 검증을 분리해야 함",
                    "diff": "`PostToolUse`(즉각 자동화)와 `Stop`(종료 품질 게이트 + 무한루프 방지) Hook의 적정 설계를 구분합니다.",
                },
                {
                    "name": "Custom Subagents (`.claude/agents/*.md`) — 컨텍스트 격리 & 최소 권한 위임",
                    "option": "대규모 코드베이스 탐색, 보안 감사, 테스트 실행처럼 로그와 파일 읽기가 방대한 과업은 `.claude/agents/<name>.md` YAML 프론트매터(`tools`, `disallowedTools`, `model`, `description`)로 정의된 전용 Subagent에 위임해 독립 컨텍스트 윈도우에서 처리하고 핵심 요약만 메인 세션으로 반환받는다",
                    "best_for": "메인 대화 컨텍스트가 수만 줄의 검색 로그와 테스트 출력으로 오염되는 현상을 막고 읽기 전용 감사자 등 최소 권한 적용",
                    "constraint": "서브에이전트는 재귀적 폭주를 막기 위해 또 다른 서브에이전트를 무제한 스폰하지 않도록 설계하며 `description`을 명확히 써 자동 라우팅 정확도를 높임",
                    "limit": "서브에이전트 없이 메인 세션에서 50개 파일을 읽고 1만 줄 테스트 로그를 그대로 쌓으면 정작 핵심 코드 수정 단계에서 컨텍스트가 고갈됨",
                    "diff": "Subagent의 핵심 존재 이유인 컨텍스트 윈도우 격리, 모델 차등(`haiku` 리서치 등), 도구 최소 권한 제어를 구분합니다.",
                },
                {
                    "name": "Agent Skills (`.claude/skills/*/SKILL.md`) — Progressive Disclosure 패키징",
                    "option": "특정 도메인 절차·체크리스트·보조 스크립트를 `.claude/skills/<name>/SKILL.md`로 패키징해 평상시에는 짧은 이름과 `description` 메타데이터만 컨텍스트에 올리고, 관련 과업이 감지될 때만 전체 본문과 참조 파일을 점진적 공개(Progressive Disclosure) 방식으로 로드한다",
                    "best_for": "수십 가지 사내 배포·마이그레이션·리뷰 플레이북을 토큰 낭비 없이 온디맨드 전문 역량으로 탑재",
                    "constraint": "상시 필수 전역 규칙은 `CLAUDE.md`에 두고, 특정 상황에만 쓰이는 무거운 전문 절차·스크립트는 Skills로 분리함",
                    "limit": "20개 팀의 방대한 배포 매뉴얼을 전부 루트 `CLAUDE.md`에 때려 넣으면 매 질문마다 수만 토큰의 무관한 컨텍스트 비용을 지불함",
                    "diff": "상시 로드(`CLAUDE.md`)와 온디맨드 점진적 공개(Agent Skills `SKILL.md`)의 컨텍스트 효율 차이를 구분합니다.",
                },
            ]),
            ("Headless CI/CD · Git Worktrees & Claude Agent SDK", [
                {
                    "name": "Headless Mode (`claude -p` · `--output-format json` · `--allowedTools`)",
                    "option": "CI/CD 파이프라인이나 쉘 자동화 스크립트에서 대화형 TUI 없이 `claude -p \"<프롬프트>\" --output-format json --allowedTools \"Read,Grep,Bash(npm test:*)\" --max-turns 10`으로 실행해 기계 파싱 가능한 구조화 결과와 비용/세션 ID를 안전하게 추출한다",
                    "best_for": "GitHub Actions PR 자동 리뷰, 로그 이상 탐지, 야간 코드 품질 감사, 쉘 파이프라인(`cat err.log | claude -p`) 통합",
                    "constraint": "비대화형 환경에서는 사용자 승인 팝업이 불가능하므로 `--allowedTools` 화이트리스트와 `--max-turns`/`--max-budget-usd` 상한을 반드시 명시함",
                    "limit": "CI 스크립트에서 `--max-turns`나 허용 도구 제한 없이 무제한 권한으로 실행하면 무한 재시도로 CI 러너 타임아웃과 API 비용 폭증이 발생함",
                    "diff": "비대화형 자동화 진입점인 `claude -p`(Print/Headless) 플래그 조합과 안전 예산 제어 옵션을 구분합니다.",
                },
                {
                    "name": "GitHub Actions CI/CD 통합 (PR 보안 리뷰 · 이슈 자동 트리아지 · 실패 패치)",
                    "option": "GitHub Actions 워크플로우에서 PR 오픈·업데이트 이벤트나 `@claude` 멘션 트리거로 Claude Code를 실행해 diff 기반 버그/보안 취약점 인라인 코멘트를 달고, 실패한 테스트 로그를 분석해 수정 PR 초안을 자동 생성한다",
                    "best_for": "대규모 엔지니어링 조직에서 인간 코드 리뷰 전 1차 보안·스타일·회귀 결함을 자동으로 걸러내 리뷰 병목 해소",
                    "constraint": "포크(Fork) PR에서 시크릿 유출을 막기 위해 `pull_request_target` 권한 통제와 최소 GitHub Token 권한(`contents: read`, `pull-requests: write`)을 적용함",
                    "limit": "인간 승인 없이 CI 에이전트가 프로덕션 `main` 브랜치에 직접 Push·머지하도록 설정하면 오탐 패치가 그대로 배포될 수 있음",
                    "diff": "CI/CD 내 Claude Code 자동화 패턴(PR Review/Issue Triage)과 최소 권한·인간 머지 게이트 원칙을 구분합니다.",
                },
                {
                    "name": "Parallel Git Worktrees (`claude -w` / 격리 브랜치 동시 개발)",
                    "option": "서로 다른 기능 개발과 긴급 버그 수정을 동시에 진행할 때 동일 작업 디렉토리에서 파일 충돌을 일으키는 대신 `git worktree` 기반 격리 작업 공간(`claude -w <name>`)을 생성해 각 Claude Code 인스턴스가 독립 브랜치와 파일 트리를 병렬 편집·테스트하게 한다",
                    "best_for": "단일 저장소에서 2~4개의 독립 이슈·리팩토링·실험을 파일 잠금이나 `git stash` 충돌 없이 병렬 가속",
                    "constraint": "공유 DB 포트나 동일 빌드 캐시 디렉토리 충돌을 피하기 위해 환경별 격리 설정을 확인하고 작업 후 머지·워크트리 정리(`git worktree remove`)를 수행함",
                    "limit": "같은 워킹 디렉토리 안에 여러 Claude Code 세션을 동시에 띄워 같은 파일들을 수정하게 하면 서로의 변경을 덮어쓰고 테스트가 깨짐",
                    "diff": "병렬 에이전트 코딩 시 파일시스템/Git 상태 충돌을 원천 차단하는 Git Worktree(`claude -w`) 격리 패턴을 구분합니다.",
                },
                {
                    "name": "Claude Agent SDK (Python / TypeScript 프로덕션 커스텀 에이전트 내장)",
                    "option": "단발성 CLI 실행을 넘어 자체 백엔드 서비스·SRE 자동화·고객 지원 에이전트 제품 안에 Claude Code의 검증된 에이전트 루프, 내장 도구, MCP, Subagent, Hook, 세션 복구(`resume`) 엔진을 라이브러리로 임베딩하려면 Claude Agent SDK(`query()`)를 사용한다",
                    "best_for": "CLI 래퍼 파싱 대신 타입 안전한 스트리밍 메시지, 커스텀 `canUseTool` 콜백, 내장 MCP 서버를 갖춘 프로덕션 에이전트 앱 구축",
                    "constraint": "단순 1회성 텍스트 생성·분류는 경량 Messages API가 더 빠르고 단순하므로, 파일/터미널/자율 멀티스텝 도구 루프가 필요할 때 Agent SDK를 선택함",
                    "limit": "단순 챗봇 한 줄 요약 API에 무거운 Agent SDK 파일/쉘 런타임을 띄우거나, 반대로 복잡한 자율 코딩 에이전트를 생 Messages API while 루프로 바닥부터 재구현하면 비효율적임",
                    "diff": "CLI(`claude -p`), 생 Messages API, 그리고 임베디드 에이전트 런타임인 Claude Agent SDK의 선택 기준을 구분합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": "# Anthropic Claude Academy 종합 학습 가이드\n",
    "domain_mds": {
        "domain1": "# Domain 1: AI Fluency 4D Framework & Prompt Engineering\n",
        "domain2": "# Domain 2: Building with the Claude API\n",
        "domain3": "# Domain 3: Model Context Protocol (MCP)\n",
        "domain4": "# Domain 4: Claude Code in Action & Agentic Engineering\n",
    },
    "glossary_md": "# 📖 Anthropic Claude Academy 대백과 용어사전\n",
}


def main():
    import shutil
    repo = "/Users/sungkyu/Study/study"
    content_dir = os.path.join(repo, ANTHROPIC_CLAUDE_CFG["slug"], "content")
    if os.path.isdir(content_dir):
        ov = os.path.join(content_dir, "overview.md")
        if os.path.exists(ov) and os.path.getsize(ov) > len(ANTHROPIC_CLAUDE_CFG["overview_md"]):
            ANTHROPIC_CLAUDE_CFG["overview_md"] = open(ov, encoding="utf-8").read()
        gl = os.path.join(content_dir, "glossary.md")
        if os.path.exists(gl) and os.path.getsize(gl) > len(ANTHROPIC_CLAUDE_CFG["glossary_md"]):
            ANTHROPIC_CLAUDE_CFG["glossary_md"] = open(gl, encoding="utf-8").read()
        for dk in list(ANTHROPIC_CLAUDE_CFG["domain_mds"].keys()):
            dp = os.path.join(content_dir, f"{dk}.md")
            if os.path.exists(dp) and os.path.getsize(dp) > len(ANTHROPIC_CLAUDE_CFG["domain_mds"][dk]):
                ANTHROPIC_CLAUDE_CFG["domain_mds"][dk] = open(dp, encoding="utf-8").read()

    build_complete_track(ANTHROPIC_CLAUDE_CFG)
    pmp_portal_js = os.path.join(repo, "pmp", "portal.js")
    if os.path.exists(pmp_portal_js):
        shutil.copy2(pmp_portal_js, os.path.join(repo, ANTHROPIC_CLAUDE_CFG["slug"], "portal.js"))


if __name__ == "__main__":
    main()
