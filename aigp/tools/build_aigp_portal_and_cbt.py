#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Builds:
1. AIGP Markdown guides & glossary in study/aigp/docs/
2. study/aigp/portal-docs-data.js
3. 200 unique scenario-based AI Governance & IAPP AIGP CBT questions (4 domains x 50)
   with 0 duplicates and rich sub_topic tagging in study/aigp/questions/ & cbt-app/questions-data.js
"""

import json
import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(TOOLS_DIR)
DOCS_DIR = os.path.join(BASE_DIR, "docs")
Q_DIR = os.path.join(BASE_DIR, "questions")
CBT_DIR = os.path.join(BASE_DIR, "cbt-app")

os.makedirs(DOCS_DIR, exist_ok=True)
os.makedirs(Q_DIR, exist_ok=True)
os.makedirs(CBT_DIR, exist_ok=True)

sys.path.insert(0, TOOLS_DIR)
from aigp_guides_content import OVERVIEW_MD, DOMAIN1_MD, DOMAIN2_MD, DOMAIN3_MD, DOMAIN4_MD
from aigp_glossary_content import AIGP_GLOSSARY_MD


def build_docs():
    files = {
        "overview": ("00_OVERVIEW.md", OVERVIEW_MD),
        "glossary": ("01_GLOSSARY.md", AIGP_GLOSSARY_MD),
        "domain1": ("02_DOMAIN_1_FOUNDATIONS.md", DOMAIN1_MD),
        "domain2": ("03_DOMAIN_2_LAWS_STANDARDS.md", DOMAIN2_MD),
        "domain3": ("04_DOMAIN_3_LIFECYCLE_DEV.md", DOMAIN3_MD),
        "domain4": ("05_DOMAIN_4_DEPLOY_SECURITY.md", DOMAIN4_MD),
    }
    docs_dict = {}
    for key, (fname, content) in files.items():
        path = os.path.join(DOCS_DIR, fname)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")
        docs_dict[key] = content.strip() + "\n"
        print(f"Written {path} ({len(content):,} chars)")

    bundle_path = os.path.join(BASE_DIR, "portal-docs-data.js")
    with open(bundle_path, "w", encoding="utf-8") as f:
        f.write("window.PORTAL_DOCS = " + json.dumps(docs_dict, ensure_ascii=False) + ";\n")
    print(f"Written {bundle_path} ({os.path.getsize(bundle_path):,} bytes)")


# 40 distinct high-signal AI Governance scenarios (10 per domain) x 5 rich industry contexts = 200 unique questions
INDUSTRY_CONTEXTS = [
    ("a global retail bank", "글로벌 리테일 은행"),
    ("a multi-hospital healthcare network", "대형 의료 병원 네트워크"),
    ("an enterprise B2B SaaS platform", "엔터프라이즈 B2B SaaS 플랫폼"),
    ("a multinational e-commerce marketplace", "다국적 이커머스 마켓플레이스"),
    ("an autonomous mobility & logistics operator", "자율 모빌리티·물류 기업"),
]

DOMAIN_SCENARIOS = {
    "domain1": (
        "Domain 1",
        "AI 거버넌스 기초 & 조직 설계 (Foundations of AI Governance)",
        [
            (
                "shift_left_governance",
                "Shift-Left Governance / Governance-by-Design",
                "As an AI PM at {ind_en}, your team repeatedly faces 8-week launch delays because legal and security teams only review AI models one week before production release. What is the best structural fix?",
                "{ind_kr}의 AI PM으로서, 법무·보안팀이 출시 1주일 전에만 모델을 심사해 매번 8주씩 출시가 지연되고 있습니다. 가장 근본적인 구조적 해결책은?",
                "Embed legal, privacy, and security guardrails from the PRD envisioning and data design phase (Shift-Left Governance)",
                "PRD 기획 및 데이터 설계 초기 단계부터 법무·프라이버시·보안 가드레일을 내재화한다 (Shift-Left Governance)",
                [
                    ("Bypass legal review for internal pilots and audit only after 100,000 users onboard", "파일럿은 법무 심사를 생략하고 사용자 10만 명 돌파 후 사후 감사한다"),
                    ("Freeze all AI development until a 100% deterministic model is invented", "100% 결정론적 AI 모델이 발명될 때까지 모든 AI 개발을 중단한다"),
                    ("Outsource all accountability to the cloud vendor via standard Terms of Service", "표준 약관을 통해 모든 법적 책임을 클라우드 벤더에 외주화한다"),
                ],
                "Shift-Left Governance(거버넌스 좌측 이동)는 배포 직전 사후 감사의 병목과 전면 재작업을 막기 위해 기획(Envision) 단계부터 거버넌스 요건을 제품 설계와 파이프라인에 통합하는 핵심 원칙입니다."
            ),
            (
                "risk_tiered_triage",
                "Risk-Tiered Governance Triage (Fast-Track vs Deep Review)",
                "At {ind_en}, requiring a 6-week executive ethics committee review for both an internal meeting-notes summarizer and a customer credit-scoring model has stalled innovation. How should governance be redesigned?",
                "{ind_kr}에서 사내 회의록 요약 봇과 고객 신용평가 모델 모두에 동일한 6주 임원 위원회 심사를 적용해 혁신이 마비되었습니다. 올바른 재설계 방향은?",
                "Adopt Risk-Tiered Triage: Fast-Track low-risk internal tools with automated guardrails while focusing Deep Committee Review on high-risk systems",
                "위험 등급별 차등 심사(Risk-Tiered Triage)를 도입해 저위험 내부 도구는 자동 가드레일 기반 Fast-Track으로 승인하고, 고위험 시스템에 심층 심사를 집중한다",
                [
                    ("Eliminate all ethics reviews so every AI feature ships within 24 hours", "모든 윤리 심사를 폐지하여 모든 AI 기능을 24시간 내 출시한다"),
                    ("Apply the strictest 6-week review to every AI prompt written by employees", "직원이 작성하는 모든 AI 프롬프트에 6주 심사를 일괄 적용한다"),
                    ("Delegate high-risk credit-scoring sign-off solely to junior ML engineers", "고위험 신용평가 최종 승인을 주니어 ML 엔지니어에게 단독 위임한다"),
                ],
                "위험 등급별 차등 심사(Risk-Tiered Triage)는 혁신 속도와 리스크 통제를 동시에 달성하는 AI CoE의 표준 운영 패턴입니다."
            ),
            (
                "three_lines_of_defense",
                "Three Lines of Defense (3LoD)",
                "In the Three Lines of Defense governance model at {ind_en}, who owns day-to-day AI risk implementation versus independent assurance reporting to the Board?",
                "{ind_kr}의 3중 방어선(Three Lines of Defense) 모델에서 일상적 AI 리스크 통제 구현 책임자와 이사회 직보 독립 감사 주체는 각각 누구입니까?",
                "1st Line (AI PM & Engineering) implements and owns risk controls; 3rd Line (Internal/External Audit) provides independent assurance to the Board",
                "1차 방어선(AI PM·엔지니어링)이 리스크 통제를 구현·소유하고, 3차 방어선(내부/외부 감사)이 이사회에 독립적 보증을 보고한다",
                [
                    ("3rd Line builds the ML pipelines while 1st Line conducts external ISO audits", "3차 방어선이 ML 파이프라인을 구축하고 1차 방어선이 외부 ISO 감사를 수행한다"),
                    ("Legal (2nd Line) writes all production Python code to eliminate risk", "법무팀(2차 방어선)이 리스크 제거를 위해 모든 프로덕션 파이썬 코드를 직접 작성한다"),
                    ("Cloud vendors act as both 1st and 3rd Lines of Defense", "클라우드 벤더가 1차와 3차 방어선을 모두 겸임한다"),
                ],
                "3중 방어선에서 1차(현업/제품)는 리스크 소유 및 구현, 2차(법무/보안/AI CoE)는 정책 수립 및 심사, 3차(감사)는 독립적 검증 및 이사회 보고를 담당합니다."
            ),
            (
                "non_outsourceable_accountability",
                "Non-Outsourceable Ultimate Accountability",
                "{ind_en} integrates a third-party foundation model API into its customer decision workflow, which causes discriminatory denials. Who holds ultimate legal and ethical accountability toward affected customers?",
                "{ind_kr}가 서드파티 파운데이션 모델 API를 고객 의사결정 워크플로우에 연동했는데 차별적 거절이 발생했습니다. 피해 고객에 대한 최종 법적·윤리적 책임은 누구에게 있습니까?",
                "The deploying organization's executive leadership retains ultimate accountability and cannot outsource it to the model vendor",
                "도입·운영 기업(Deployer)의 경영진이 최종 책임을 지며 이를 외부 모델 벤더에게 외주화할 수 없다",
                [
                    ("Only the open-source researchers who originally published the paper", "논문을 최초 발표한 오픈소스 연구자들만 책임을 진다"),
                    ("Accountability automatically transfers 100% to the cloud provider once API fees are paid", "API 요금을 지불하면 책임이 클라우드 벤더로 100% 자동 이전된다"),
                    ("No party is accountable because AI outputs are probabilistic", "AI 출력은 확률적이므로 어느 주체도 책임을 지지 않는다"),
                ],
                "Shared Responsibility(책임 공유)가 존재하더라도 자사 고객에 대한 최종 법적·윤리적 책임(Ultimate Accountability)은 절대 외주화할 수 없습니다."
            ),
            (
                "shadow_ai_amnesty_funnel",
                "Shadow AI & Amnesty Funnel / Safe-Harbor Sandbox",
                "Security logs at {ind_en} reveal 40% of employees are pasting proprietary spreadsheets into free consumer AI chatbots ('Shadow AI'). What is the most effective governance response?",
                "{ind_kr} 보안 로그에서 직원 40%가 사내 기밀 스프레드시트를 외부 무료 AI 챗봇에 입력하는 'Shadow AI'가 발견되었습니다. 가장 효과적인 거버넌스 대응은?",
                "Provide an enterprise Safe-Harbor AI sandbox with ZDR/PII guardrails and an Amnesty Funnel to migrate useful workflows without punitive backlash",
                "ZDR·PII 가드레일이 적용된 공식 사내 AI 샌드박스를 제공하고, 처벌 없는 신고 통로(Amnesty Funnel)로 유용한 업무 워크플로우를 안전하게 이관한다",
                [
                    ("Fire all employees who visited AI websites without offering any approved alternative", "공식 대안 제공 없이 AI 웹사이트에 접속한 모든 직원을 징계 해고한다"),
                    ("Ignore the issue because free consumer chatbots improve productivity", "무료 챗봇이 생산성을 높이므로 기밀 유출 문제를 무시한다"),
                    ("Ban all internet access across the entire company permanently", "전사 인터넷 접속을 영구적으로 전면 차단한다"),
                ],
                "Shadow AI를 처벌·차단으로만 누르면 개인 기기로 음지화됩니다. 안전한 사내 샌드박스 제공과 사면 통로(Amnesty Funnel)를 통한 양성화가 정석입니다."
            ),
            (
                "ai_system_inventory",
                "AI System Inventory / Registry",
                "Before preparing for EU AI Act and ISO 42001 compliance at {ind_en}, what foundational artifact must the AI Governance Lead establish first?",
                "{ind_kr}에서 EU AI Act 및 ISO 42001 준수를 준비할 때, AI 거버넌스 리드가 가장 먼저 구축해야 할 기초 자산은 무엇입니까?",
                "A centralized AI System Inventory (Registry) cataloging all in-house, third-party, and embedded SaaS AI systems with owners and risk tiers",
                "자체 개발·서드파티·SaaS 내장 AI 전체의 오너, 데이터 출처, 위험 등급을 기록한 중앙 AI 시스템 인벤토리(대장)",
                [
                    ("A public press release claiming zero AI risk before auditing systems", "시스템 감사 전 AI 리스크가 0%라고 선언하는 보도자료"),
                    ("Deleting all historical logs to reduce audit surface area", "감사 범위를 줄이기 위해 모든 과거 로그 일괄 삭제"),
                    ("Replacing every deterministic SQL query with an LLM agent", "모든 결정론적 SQL 쿼리를 LLM 에이전트로 교체"),
                ],
                "무엇이 운영 중인지 파악하지 못하면 규제 매핑과 사고 대응이 불가능하므로 전사 AI 인벤토리 구축이 1단계입니다."
            ),
            (
                "probabilistic_vs_deterministic",
                "Probabilistic AI Risk vs Deterministic Software",
                "Why do traditional deterministic QA unit tests alone fail to guarantee safety for an LLM product launched at {ind_en}?",
                "{ind_kr}에서 출시하는 LLM 제품에 대해 전통적인 결정론적 QA 단위 테스트만으로는 안전성을 보장할 수 없는 이유는 무엇입니까?",
                "LLMs are probabilistic, can hallucinate on unseen phrasing, and degrade over time due to data/concept drift even when code is unchanged",
                "LLM은 확률적으로 동작해 미지의 표현에서 환각을 일으킬 수 있고, 코드를 수정하지 않아도 데이터/컨셉 드리프트로 성능이 변하기 때문이다",
                [
                    ("LLMs cannot run inside Linux containers or Kubernetes clusters", "LLM은 리눅스 컨테이너나 쿠버네티스에서 실행될 수 없기 때문이다"),
                    ("Unit tests are illegal under the EU AI Act", "EU AI Act에서 단위 테스트 사용을 법적으로 금지하기 때문이다"),
                    ("LLMs always return identical byte-for-byte outputs regardless of prompt", "LLM은 프롬프트와 무관하게 항상 바이트 단위로 동일한 출력을 내기 때문이다"),
                ],
                "확률적 추론, 환각, 데이터 드리프트, 블랙박스 불투명성은 AI 시스템 고유의 리스크 원천이므로 지속적 평가(TEVV)와 가드레일이 필수입니다."
            ),
            (
                "hub_and_spoke_coe",
                "Federated Hub-and-Spoke AI CoE Operating Model",
                "To scale AI safely across 12 business units at {ind_en}, what is the proper role of the central AI Center of Excellence (CoE) in a Federated Hub-and-Spoke model?",
                "{ind_kr}의 12개 사업부에 AI를 안전하게 확산할 때, 연합형 허브 앤 스포크(Hub-and-Spoke) 모델에서 중앙 AI CoE의 올바른 역할은?",
                "Act as an Enablement Engine providing reusable golden templates, shared guardrails, FinOps, and standards while domain spokes execute agilely",
                "재사용 가능한 골든 템플릿·공통 가드레일·FinOps·표준을 제공하는 Enablement Engine 역할을 하고, 현업 스포크가 민첩하게 실행하도록 지원한다",
                [
                    ("Monopolize every single line of code and block business units from experimenting", "모든 코드를 중앙이 독점하고 사업부의 실험을 전면 차단한다"),
                    ("Allow every business unit to invent incompatible privacy and security rules", "각 사업부가 서로 호환되지 않는 보안·프라이버시 규칙을 제각각 만들게 방치한다"),
                    ("Disband the CoE immediately after the first PoC demo", "첫 번째 PoC 데모 직후 AI CoE를 즉시 해체한다"),
                ],
                "중앙 허브(CoE)가 승인 병목이 아니라 가드레일과 템플릿을 공급하는 Enablement Engine으로 작동할 때 안전성과 속도를 모두 얻습니다."
            ),
            (
                "stop_work_veto_culture",
                "Unilateral Stop-Work Veto & Blameless Post-Mortem",
                "During an aggressive launch crunch at {ind_en}, a junior ML engineer discovers severe demographic bias in a customer-facing model. What governance mechanism prevents a catastrophic launch?",
                "{ind_kr}의 촉박한 출시 일정 중 주니어 ML 엔지니어가 고객 대상 모델의 심각한 집단 편향을 발견했습니다. 대형 사고를 막는 핵심 거버넌스 장치는?",
                "Whistleblowing protection and unilateral Stop-Work Veto authority allowing launch holds until high-risk ethical/safety defects are remediated",
                "보복 없는 공익제보 보호와 고위험 윤리·안전 결함 해결 전까지 출시를 보류할 수 있는 일방적 배포 중단 거부권(Stop-Work Veto)",
                [
                    ("Penalizing engineers who report bias metrics close to launch deadlines", "출시 임박 시점에 편향 지표를 보고한 엔지니어에게 인사 불이익을 준다"),
                    ("Hiding the bias report from the Steering Committee to hit quarterly OKRs", "분기 OKR 달성을 위해 편향 보고서를 운영위원회에 숨긴다"),
                    ("Launching globally first and checking fairness next year", "일단 글로벌 출시를 강행하고 공정성은 내년에 점검한다"),
                ],
                "심리적 안전감(Blameless Post-Mortem)과 실질적 Stop-Work Veto 권한은 거버넌스가 서류에 그치지 않고 실제로 작동하게 하는 안전장치입니다."
            ),
            (
                "raci_accountability",
                "RACI Matrix for AI Governance",
                "When defining an AI Governance RACI matrix for a high-risk product at {ind_en}, how many individuals should hold the 'Accountable (A)' role for a single AI system?",
                "{ind_kr}의 고위험 AI 제품에 대한 RACI 책임 매트릭스를 설계할 때, 단일 AI 시스템의 최종 결과 책임자('Accountable: A')는 몇 명이어야 합니까?",
                "Exactly one single Accountable executive/business owner to prevent diffusion of responsibility during audits or incidents",
                "감사나 사고 발생 시 책임 분산(Diffusion of Responsibility)을 막기 위해 정확히 단 1명의 최종 책임자(Accountable)를 지정해야 한다",
                [
                    ("Zero, because responsibility should be shared anonymously across all teams", "모든 팀이 익명으로 나누어 지도록 0명으로 둔다"),
                    ("At least ten executives so no single person has to sign off", "한 사람이 서명하지 않도록 최소 10명의 임원을 동시에 지정한다"),
                    ("Only the external model vendor's sales representative", "외부 모델 벤더의 영업 담당자만 지정한다"),
                ],
                "RACI 원칙에서 실행(R)은 여럿일 수 있으나 최종 의사결정 및 결과 책임(A)은 반드시 단 1명으로 명확히 지정해야 합니다."
            ),
        ],
    ),
    "domain2": (
        "Domain 2",
        "글로벌 AI 규제 · 법무 · IP 및 국제 표준 (Laws, Standards & Frameworks)",
        [
            (
                "eu_ai_act_unacceptable",
                "EU AI Act Unacceptable Risk (Prohibited Practices)",
                "A product proposal at {ind_en} suggests using webcam emotion-recognition AI to score employee engagement in EU offices. How does the EU AI Act classify this?",
                "{ind_kr}에서 EU 지사 직원들의 웹캠 표정을 분석해 업무 몰입도를 점수화하는 감정 인식 AI를 제안했습니다. EU AI Act상 분류는?",
                "Unacceptable Risk (Prohibited) — emotion recognition in workplaces and educational institutions is banned (except medical/safety reasons), with fines up to €35M or 7% global turnover",
                "수용 불가 위험(전면 금지) — 의료·안전 목적 외 직장 및 교육기관 내 감정 인식은 금지되며, 위반 시 최대 €35M 또는 글로벌 매출 7% 과징금 대상이다",
                [
                    ("Minimal Risk requiring only a voluntary code of conduct", "자율 행동강령만 적용되는 최소 위험이다"),
                    ("Limited Risk allowed as long as a chatbot banner is shown", "챗봇 배너만 띄우면 허용되는 제한적 위험이다"),
                    ("Exempt from EU AI Act if the company headquarters is outside the EU", "본사가 EU 밖에 있으면 EU AI Act 적용이 면제된다"),
                ],
                "EU AI Act는 직장/학교 내 감정 인식, 사회 신용 점수, 무차별 얼굴 스크래핑 등을 수용 불가 위험(Prohibited)으로 전면 금지하며 역외 적용됩니다."
            ),
            (
                "eu_ai_act_high_risk",
                "EU AI Act High-Risk AI (Annex III) Obligations",
                "{ind_en} deploys an AI resume-screening and candidate-ranking system for EU applicants. Under the EU AI Act, what risk tier and mandatory obligations apply?",
                "{ind_kr}가 EU 지원자를 대상으로 AI 이력서 스크리닝 및 순위 평가 시스템을 운영합니다. EU AI Act상 등급과 필수 의무는?",
                "High-Risk AI (Annex III Employment) — requires risk management, high-quality data governance, technical documentation, human oversight, conformity assessment/CE marking, and logging",
                "고위험 AI(Annex III 채용 영역) — 위험관리시스템, 데이터 거버넌스, 기술문서, 인간 감독, 적합성 평가/CE 마킹, 자동 로깅이 의무화된다",
                [
                    ("Minimal Risk with zero regulatory documentation required", "규제 문서화가 전혀 필요 없는 최소 위험이다"),
                    ("Prohibited entirely under all circumstances", "어떠한 경우에도 전면 금지된다"),
                    ("Only requires adding a watermark to rejection emails", "불합격 이메일에 워터마크만 넣으면 모든 의무가 끝난다"),
                ],
                "채용·인사평가, 신용평가, 교육, 의료, 핵심 인프라는 EU AI Act Annex III 대표 고위험 AI 영역입니다."
            ),
            (
                "provider_vs_deployer_shift",
                "EU AI Act Provider vs Deployer Substantial Modification",
                "{ind_en} purchases a general-purpose third-party AI model as a Deployer, heavily fine-tunes it for high-risk credit underwriting, and markets it under its own brand. What legal role shift occurs under the EU AI Act?",
                "{ind_kr}가 외부 범용 AI 모델을 Deployer로 구매한 뒤 고위험 신용심사용으로 대폭 파인튜닝하고 자사 브랜드로 출시했습니다. EU AI Act상 어떤 법적 지위 변화가 발생합니까?",
                "The organization is reclassified as a 'Provider' of a High-Risk AI system and assumes full Provider compliance obligations (conformity assessment, technical docs, CE marking)",
                "고위험 AI 시스템의 '공급자(Provider)'로 재분류되어 적합성 평가, 기술문서, CE 마킹 등 개발자 의무 전체를 부담하게 된다",
                [
                    ("It remains solely a Minimal-Risk user with no new obligations", "추가 의무가 없는 최소 위험 사용자로 계속 남는다"),
                    ("All Provider obligations remain exclusively with the original base-model vendor", "모든 공급자 의무는 원래 기반 모델 벤더에게만 남는다"),
                    ("Fine-tuning exempts the model from GDPR and EU AI Act", "파인튜닝을 하면 GDPR과 EU AI Act 적용이 면제된다"),
                ],
                "Deployer가 자사 상표를 붙이거나 고위험 용도로 목적 변경 또는 실질적 수정(Substantial Modification)을 가하면 법적으로 Provider 의무 전체를 승계합니다."
            ),
            (
                "gpai_systemic_risk",
                "EU AI Act GPAI & Systemic Risk (>10^25 FLOPs)",
                "A frontier model vendor partnering with {ind_en} trained a General-Purpose AI (GPAI) model exceeding 10^25 FLOPs. Beyond standard GPAI transparency, what additional EU AI Act obligations apply?",
                "{ind_kr}의 파트너사가 누적 연산량 10^25 FLOPs를 초과하는 범용 AI(GPAI) 모델을 학습했습니다. 일반 GPAI 의무 외에 추가되는 EU AI Act 의무는?",
                "Systemic Risk GPAI obligations: adversarial testing (Red Teaming), systemic risk assessment & mitigation, serious incident reporting, and heightened cybersecurity",
                "시스템적 위험 GPAI 의무: 적대적 레드티밍 평가, 시스템 리스크 평가 및 완화, 중대 사고 보고, 고수준 사이버보안 확보",
                [
                    ("Only publishing a marketing blog post about benchmark scores", "벤치마크 점수에 관한 마케팅 블로그 글만 게시하면 된다"),
                    ("Exemption from copyright compliance policies", "저작권 준수 정책 수립 의무가 면제된다"),
                    ("Immediate ban from operating in Europe regardless of safety controls", "안전 통제 여부와 무관하게 유럽 내 운영이 즉시 영구 금지된다"),
                ],
                "EU AI Act에서 10^25 FLOPs 초과 GPAI 모델은 시스템적 위험(Systemic Risk) 모델로 추정되어 레드티밍·사고 보고·고수준 보안 의무가 가중됩니다."
            ),
            (
                "gdpr_art22_pipa",
                "GDPR Article 22 & Korea PIPA Automated Decision Rights",
                "An automated AI underwriting engine at {ind_en} instantly rejects a customer's application with no human involvement. What rights do GDPR Article 22 and Korea's PIPA Article 37-2 grant the customer?",
                "{ind_kr}의 완전 자동화 AI 심사 엔진이 인간 개입 없이 고객 신청을 즉시 거절했습니다. GDPR 제22조 및 한국 개인정보보호법 제37조의2가 보장하는 고객 권리는?",
                "The right not to be subject solely to automated decisions with legal/significant effects, plus the right to obtain human intervention, explanation, and contest the decision",
                "완전 자동화 결정에 대한 거부권, 의미 있는 설명 요구권, 그리고 인간 담당자의 재검토 및 이의제기 요구권",
                [
                    ("Only the right to view the raw neural network floating-point weights", "신경망의 원시 부동소수점 가중치 파일 열람권만 보장된다"),
                    ("No rights if the AI accuracy exceeds 90%", "AI 정확도가 90%를 넘으면 정보주체 권리가 소멸한다"),
                    ("Only the right to delete their account permanently", "계정 영구 삭제 외에는 어떠한 이의제기 권리도 없다"),
                ],
                "GDPR 제22조와 한국 PIPA 제37조의2는 자동화된 결정이 중대한 영향을 미칠 때 거부권·설명 요구권·인간 개입 요구권을 명시적으로 보장합니다."
            ),
            (
                "nist_ai_rmf_four_functions",
                "NIST AI RMF 1.0 (GOVERN, MAP, MEASURE, MANAGE)",
                "Your team at {ind_en} is adopting NIST AI RMF 1.0. Which function is designed as the cross-cutting foundation across the entire AI lifecycle, and which function performs quantitative bias/robustness testing?",
                "{ind_kr}에서 NIST AI RMF 1.0을 도입할 때, 전체 수명주기를 관통하는 최상위 기둥 기능과 정량적 편향·견고성 측정을 수행하는 기능은 각각 무엇입니까?",
                "GOVERN is the cross-cutting foundation across all stages; MEASURE performs quantitative/qualitative evaluation (TEVV) of bias, accuracy, and robustness",
                "GOVERN이 전 단계를 관통하는 최상위 기둥이며, MEASURE가 편향·정확도·견고성의 정량/정성 평가(TEVV)를 수행한다",
                [
                    ("MAP is a third-party certification audit; MANAGE replaces legal compliance", "MAP은 제3자 인증 심사이고 MANAGE는 법적 규제를 대체한다"),
                    ("MEASURE runs before defining the business use case; GOVERN only applies post-retirement", "MEASURE는 비즈니스 기획 전 실행되며 GOVERN은 모델 퇴역 후에만 적용된다"),
                    ("NIST AI RMF is a binding EU criminal statute", "NIST AI RMF는 법적 구속력이 있는 EU 형사 법률이다"),
                ],
                "NIST AI RMF는 GOVERN(전반 통제)을 중심으로 MAP(맥락·위험 식별) → MEASURE(측정·TEVV) → MANAGE(완화·모니터링)로 순환하는 자발적 표준입니다."
            ),
            (
                "iso_42001_aims",
                "ISO/IEC 42001 (AIMS) Certifiable Standard",
                "Enterprise B2B clients of {ind_en} demand an independently audited, third-party certifiable management system proving mature AI governance. Which international standard directly fulfills this?",
                "{ind_kr}의 엔터프라이즈 B2B 고객사들이 제3자 공인 인증으로 검증된 AI 거버넌스 경영시스템을 요구합니다. 이에 직접 부합하는 국제 표준은?",
                "ISO/IEC 42001 (AI Management System — AIMS), built on PDCA clauses 4–10 and Annex A controls, certifiable by accredited auditors",
                "ISO/IEC 42001 (AI 경영시스템 — AIMS): PDCA 조항 4~10과 Annex A 38개 통제항목 기반의 세계 최초 공인 인증 가능 AI 표준",
                [
                    ("NIST AI RMF 1.0, because NIST issues mandatory global ISO certificates", "NIST AI RMF 1.0 (NIST가 의무 글로벌 인증서를 발급하므로)"),
                    ("ISO/IEC 23894, because it is the only certifiable AI management system", "ISO/IEC 23894 (유일한 인증 가능 경영시스템이므로)"),
                    ("OECD AI Principles, because it provides an automated software audit badge", "OECD AI 원칙 (자동 소프트웨어 인증 배지를 제공하므로)"),
                ],
                "ISO/IEC 42001은 ISO 27001과 호환되는 세계 최초의 제3자 인증 가능 AI 경영시스템(AIMS)이며, NIST AI RMF와 ISO 23894는 비인증 가이드라인입니다."
            ),
            (
                "korea_ai_basic_act",
                "Korea AI Basic Act (고영향 AI & 생성형 AI 고지)",
                "Launching a generative AI customer advisory product in South Korea for {ind_en}, what key obligations under Korea's AI Basic Act must the AI PM plan for?",
                "{ind_kr}가 한국 시장에 생성형 AI 고객 자문 서비스를 출시할 때, 한국 AI 기본법상 AI PM이 반드시 설계에 반영해야 할 핵심 의무는?",
                "Prior user notification & risk management/impact assessment for High-Impact AI (고영향 AI) and clear AI-generated labeling/watermarking for Generative AI outputs",
                "고영향 AI 해당 시 사전 이용자 고지·위험관리·영향평가 추진 및 생성형 AI 결과물에 대한 AI 생성 사실 고지/워터마크 적용",
                [
                    ("Complete ban on all generative AI models in South Korea", "한국 내 모든 생성형 AI 모델 사용 전면 금지"),
                    ("Mandatory open-sourcing of all proprietary customer databases", "기업의 모든 독점 고객 데이터베이스 의무 오픈소스 공개"),
                    ("No notification needed as long as responses are generated in Korean", "한국어로 응답을 생성하면 별도 AI 고지가 불필요함"),
                ],
                "한국 AI 기본법은 생명·신체·기본권 영향이 큰 '고영향 AI' 관리 의무와 생성형 AI 결과물의 투명성(고지/워터마크) 의무를 핵심 축으로 합니다."
            ),
            (
                "copyright_tdm_indemnity",
                "Copyright, TDM Opt-Out & Enterprise Indemnity",
                "Marketing at {ind_en} wants to use a commercial GenAI tool to create campaign visuals and code. Which two IP governance controls should the AI PM require?",
                "{ind_kr} 마케팅팀이 상용 생성형 AI로 캠페인 이미지와 코드를 제작하려 합니다. AI PM이 요구해야 할 핵심 지식재산권(IP) 거버넌스 통제 2가지는?",
                "Verify vendor Copyright Indemnity clauses for enterprise outputs and document human creative contribution (since purely AI-generated works lack copyright protection)",
                "벤더 계약의 저작권 면책 조항(Copyright Indemnity) 확인 및 인간의 창작적 기여도 기록(순수 AI 자동 생성물은 저작권 보호 불가)",
                [
                    ("Scrape competitor websites ignoring robots.txt TDM opt-outs", "경쟁사 웹사이트의 robots.txt TDM 옵트아웃을 무시하고 크롤링한다"),
                    ("Claim 100% exclusive copyright on unedited raw AI prompts without disclosure", "수정 없는 순수 AI 출력물에 대해 미고지 상태로 100% 독점 저작권을 주장한다"),
                    ("Use consumer free-tier accounts that allow vendor retraining on prompts", "프롬프트 재학습을 허용하는 무료 소비자 계정을 사용한다"),
                ],
                "순수 AI 자동 생성물은 미국 저작권청(USCO) 등에서 저작권 보호를 받기 어려우며, 타인 저작물 침해 소송 방어를 위해 벤더의 Copyright Indemnity 확인이 필수입니다."
            ),
            (
                "nyc_ll144_colorado",
                "US Sectoral & State AI Laws (NYC Local Law 144 / FTC)",
                "{ind_en} uses an Automated Employment Decision Tool (AEDT) to screen applicants in New York City. What does NYC Local Law 144 specifically require?",
                "{ind_kr}가 뉴욕시 지원자 스크리닝에 자동화 채용 결정 도구(AEDT)를 사용합니다. 뉴욕시 Local Law 144가 구체적으로 요구하는 의무는?",
                "An annual independent bias audit with public summary results and advance notice to candidates about the tool's use and job qualifications assessed",
                "매년 독립적 제3자 편향 감사 수행 및 결과 요약 공개, 그리고 지원자에 대한 AEDT 사용 및 평가 기준 사전 고지",
                [
                    ("Registering the model in the EU High-Risk AI database only", "EU 고위험 AI 데이터베이스에만 등록하면 면제된다"),
                    ("Keeping all bias audit findings strictly secret from candidates", "모든 편향 감사 결과를 지원자에게 철저히 비공개해야 한다"),
                    ("Banning any statistical analysis of hiring outcomes", "채용 결과에 대한 모든 통계 분석을 금지한다"),
                ],
                "미국은 연방 포괄법 대신 FTC/EEOC 및 주·시법(NYC Local Law 144의 연간 독립 편향 감사 및 공개, Colorado AI Act 등)으로 AI 차별을 규제합니다."
            ),
        ],
    ),
    "domain3": (
        "Domain 3",
        "AI 수명주기 거버넌스 & 설계 내재화 (Governing AI Development)",
        [
            (
                "fairness_through_unawareness",
                "Fairness Through Unawareness & Proxy Variables",
                "An ML team at {ind_en} proposes removing the 'gender' and 'race' columns from training data and claims the model is now guaranteed fair. Why is this a dangerous trap?",
                "{ind_kr}의 ML 팀이 학습 데이터에서 '성별'과 '인종' 컬럼만 삭제했으니 모델이 100% 공정하다고 주장합니다. 이것이 치명적인 함정인 이유는?",
                "Correlated Proxy Variables (e.g., zip code, school, spending patterns) reconstruct the protected attributes and reproduce discrimination ('Fairness Through Unawareness')",
                "우편번호·출신학교·소비패턴 같은 대리 변수(Proxy Variables)가 민감 속성을 재구성해 차별을 그대로 재현하기 때문이다 ('Fairness Through Unawareness')",
                [
                    ("Removing columns automatically reduces model accuracy to 0%", "컬럼을 제거하면 모델 정확도가 자동으로 0%가 되기 때문이다"),
                    ("Neural networks cannot train without a gender column", "신경망은 성별 컬럼 없이는 학습 자체가 불가능하기 때문이다"),
                    ("Deleting columns violates Kubernetes RBAC", "컬럼 삭제가 쿠버네티스 RBAC을 위반하기 때문이다"),
                ],
                "민감 속성 단순 삭제(Fairness Through Unawareness)는 대리 변수(Redlining)로 인한 간접 차별을 막지 못하므로 반드시 통계적 편향 측정이 필요합니다."
            ),
            (
                "equal_opportunity_metric",
                "Demographic Parity vs Equal Opportunity vs Equalized Odds",
                "For a high-stakes loan approval and hiring classifier at {ind_en}, you want to ensure equally qualified candidates across demographic groups have the same probability of being approved (equal TPR). Which fairness metric is this?",
                "{ind_kr}의 대출 승인·채용 분류기에서 실제로 자격을 갖춘 지원자(Y=1)가 집단과 무관하게 동일한 승인 확률(TPR)을 갖도록 보장하려 합니다. 어떤 공정성 지표입니까?",
                "Equal Opportunity (matching True Positive Rates across protected groups)",
                "기회 균등 (Equal Opportunity — 집단 간 진양성률 TPR을 동일하게 보장)",
                [
                    ("Demographic Parity (forcing identical approval counts regardless of qualification)", "인구통계학적 동등성 (자격과 무관하게 승인 비율 자체를 강제 일치)"),
                    ("Zero-Shot Prompting Accuracy", "제로샷 프롬프팅 정확도"),
                    ("Mean Time To Recovery (MTTR)", "평균 복구 시간 (MTTR)"),
                ],
                "Equal Opportunity는 실제 자격 있는 사람(True Positive)이 선발될 확률(TPR)을 집단 간 동등하게 맞추는 채용·대출 심사 핵심 공정성 지표입니다."
            ),
            (
                "bias_mitigation_stages",
                "Pre-Processing / In-Processing / Post-Processing Bias Mitigation",
                "{ind_en} licensed a closed-source third-party scoring model whose training data and loss function cannot be modified, yet audits show disparate impact across age groups. Which bias mitigation stage can still be applied?",
                "{ind_kr}가 학습 데이터와 손실 함수를 수정할 수 없는 클로즈드 서드파티 평가 모델을 도입했는데 연령대별 편향이 발견되었습니다. 여전히 적용 가능한 편향 완화 단계는?",
                "Post-processing mitigation (e.g., calibrated decision threshold adjustment per group without arbitrary quota manipulation)",
                "후처리 편향 완화 (Post-processing — 임의 할당량 조작이 아닌 집단별 보정된 결정 임계치 조정)",
                [
                    ("Pre-processing SMOTE resampling on the vendor's hidden training set", "접근 불가능한 벤더 학습 데이터에 대한 전처리 SMOTE 리샘플링"),
                    ("In-processing loss function regularization inside the vendor's locked weights", "잠긴 벤더 가중치 내부의 인프로세싱 손실 함수 수정"),
                    ("No mitigation is possible except ignoring the disparate impact", "편향을 무시하는 것 외에는 어떤 완화 조치도 불가능하다"),
                ],
                "Pre-processing은 데이터 단계, In-processing은 학습 알고리즘 단계, Post-processing은 추론 출력 단계이므로 블랙박스/서드파티 모델에는 Post-processing이 적용 가능합니다."
            ),
            (
                "local_explainability_shap",
                "Global vs Local Explainability (SHAP / LIME / Counterfactuals)",
                "A customer at {ind_en} demands to know why their specific application was declined today. Which explainability approach directly answers an individual contestation request?",
                "{ind_kr}의 한 고객이 왜 오늘 본인의 신청이 거절되었는지 구체적 사유를 요구합니다. 개별 이의제기에 직접 답할 수 있는 설명가능성 기법은?",
                "Local Explainability (such as Local SHAP, LIME, or Counterfactual explanations showing feature contributions for that specific decision)",
                "국소적 설명가능성 (Local Explainability — 해당 개별 건에 대한 변수 기여도 SHAP/LIME 및 반사실적 설명 Counterfactuals)",
                [
                    ("Global Feature Importance averaged across all 10 million customers only", "전체 고객 1,000만 명의 평균 변수 중요도(Global)만 제공"),
                    ("Showing the raw GPU utilization dashboard from training", "학습 시 GPU 사용률 대시보드만 제시"),
                    ("Refusing explanation on the grounds that deep learning is complex", "딥러닝이 복잡하다는 이유로 설명을 전면 거부"),
                ],
                "Global 설명은 모델 전반 이해에 쓰이고, 특정 개인의 거절 사유 설명 및 법적 이의제기 대응에는 반드시 Local Explainability가 필요합니다."
            ),
            (
                "glass_box_vs_black_box",
                "White-Box (Glass-Box) vs Black-Box Models",
                "Regulators overseeing {ind_en} mandate complete intrinsic transparency into every decision boundary for a tabular risk model, where a gradient-boosted/logistic model achieves 94.1% AUC vs a deep neural net's 94.4%. What should the AI PM choose?",
                "{ind_kr}의 규제 당국이 정형 데이터 리스크 모델의 모든 결정 경계에 대한 본질적 투명성을 요구하며, 해석 가능 모델(AUC 94.1%)과 블랙박스 딥러닝(94.4%)의 성능 차이가 미미합니다. AI PM의 올바른 선택은?",
                "Select the intrinsically interpretable Glass-Box (White-Box) model (e.g., Logistic Regression / GAM / Decision Tree) to satisfy regulatory explainability with negligible accuracy loss",
                "미미한 정확도 차이 대비 규제 투명성을 완벽히 충족하는 본질적 해석 가능 모델(Glass-Box / White-Box)을 선택한다",
                [
                    ("Always pick the deepest Black-Box LLM regardless of regulatory mandates", "규제 요건과 무관하게 무조건 가장 깊은 블랙박스 LLM을 선택한다"),
                    ("Deploy the Black-Box model and fabricate fake linear explanations", "블랙박스 모델을 배포하고 임의로 꾸며낸 선형 설명을 제공한다"),
                    ("Disable logging so regulators cannot inspect decision boundaries", "규제 당국이 결정 경계를 보지 못하도록 로깅을 비활성화한다"),
                ],
                "성능 차이가 미미하고 법적 해석가능성이 엄격한 영역에서는 사후 근사 설명보다 본질적으로 투명한 Glass-Box 모델 채택이 정석입니다."
            ),
            (
                "anonymization_vs_pseudonymization",
                "Anonymization vs Pseudonymization under GDPR/PIPA",
                "Engineers at {ind_en} hashed customer emails and phone numbers with a secret salt key stored in KMS and argue the dataset is now outside GDPR/PIPA scope. Is this legally accurate?",
                "{ind_kr} 엔지니어들이 고객 이메일과 전화번호를 KMS 비밀 솔트 키로 해시 처리했으니 더 이상 GDPR/PIPA 개인정보 규제 대상이 아니라고 주장합니다. 맞는 말입니까?",
                "No — because it can be re-identified using the additional key/mapping, it is Pseudonymization (가명화) and remains regulated personal data",
                "아니요 — 추가 키/매핑으로 재식별 가능하므로 이는 '가명화(Pseudonymization)'이며 여전히 개인정보보호법 규제 대상입니다",
                [
                    ("Yes — any SHA-256 hash is automatically irreversible anonymization under GDPR", "예 — 모든 SHA-256 해시는 GDPR상 자동으로 비가역 익명화입니다"),
                    ("Yes — as long as the salt key is stored in a cloud KMS", "예 — 솔트 키가 클라우드 KMS에 저장되어 있으면 규제 대상에서 제외됩니다"),
                    ("GDPR only applies to plaintext paper documents", "GDPR은 평문 종이 문서에만 적용됩니다"),
                ],
                "가명화(Pseudonymization)는 보안 수준을 높이는 훌륭한 안전조치이지만 재식별 가능성이 남아 있어 법적으로 여전히 개인정보입니다."
            ),
            (
                "differential_privacy_pets",
                "Differential Privacy & Federated Learning (PETs)",
                "{ind_en} wants to train a predictive model across sensitive regional datasets while mathematically bounding the risk that an attacker can infer whether any specific individual's record was in the training set. Which technique directly provides this guarantee?",
                "{ind_kr}가 민감한 데이터로 예측 모델을 학습하면서, 특정 개인의 레코드가 학습 데이터에 포함되었는지 공격자가 추론할 위험을 수학적으로 상한 통제하려 합니다. 어떤 기술입니까?",
                "Differential Privacy (injecting calibrated mathematical noise controlled by privacy budget ε) combined with Federated Learning if raw data cannot leave local sites",
                "차등 프라이버시 (Differential Privacy — 프라이버시 예산 ε으로 보정된 수학적 노이즈 주입; 원본 반출 불가 시 연합 학습 병행)",
                [
                    ("Increasing model parameter count to 1 trillion without privacy controls", "프라이버시 통제 없이 모델 파라미터 수만 1조 개로 늘린다"),
                    ("Publishing the raw training CSV on a public GitHub repository", "원시 학습 CSV를 공개 GitHub 저장소에 게시한다"),
                    ("Using Base64 encoding on customer names", "고객 이름에 Base64 인코딩만 적용한다"),
                ],
                "차등 프라이버시(DP)는 멤버십 추론 공격(Membership Inference)에 대해 수학적 프라이버시 보장(ε-DP)을 제공하는 핵심 PETs 기술입니다."
            ),
            (
                "datasheet_vs_model_card",
                "Datasheet for Datasets vs Model Card / System Card",
                "To achieve end-to-end transparency at {ind_en}, how do 'Datasheets for Datasets' and 'Model Cards' complement each other?",
                "{ind_kr}에서 전 주기 투명성을 확보할 때 'Datasheet for Datasets'와 'Model Card'는 서로 어떻게 보완합니까?",
                "Datasheets document training data provenance, composition, licenses, and biases; Model Cards document the trained model's intended use, subgroup performance, and limitations",
                "Datasheet는 학습 데이터의 출처·구성·라이선스·편향을 기록하고, Model Card는 모델의 의도된 사용 범위·하위 집단별 성능·한계를 명시한다",
                [
                    ("Both are marketing brochures that hide known model limitations", "둘 다 알려진 모델 한계를 숨기는 마케팅 브로셔이다"),
                    ("Model Cards replace financial audits while Datasheets replace encryption", "Model Card는 재무 감사를 대체하고 Datasheet는 암호화를 대체한다"),
                    ("They are only required for open-source hobby models", "오픈소스 취미용 모델에만 필요한 문서이다"),
                ],
                "데이터 투명성(Datasheet)과 모델 투명성(Model Card/System Card)은 규제 감사 및 하위 배포자(Deployer) 정보 제공의 핵심 산출물입니다."
            ),
            (
                "fria_dpia_aia",
                "FRIA vs DPIA vs AIA Impact Assessments",
                "Before deploying a High-Risk credit/public-service AI system in the EU, {ind_en} (as a Deployer) must assess impacts on citizens' fundamental rights beyond pure privacy risks. Which assessment is specifically mandated by the EU AI Act?",
                "EU에서 고위험 신용·공공 AI를 도입하는 {ind_kr}(Deployer)가 단순 개인정보 위험을 넘어 시민의 기본권 영향을 사전 평가해야 합니다. EU AI Act가 명시적으로 요구하는 평가는?",
                "Fundamental Rights Impact Assessment (FRIA), complementing GDPR's Data Protection Impact Assessment (DPIA)",
                "기본권 영향평가 (FRIA — GDPR의 개인정보영향평가 DPIA를 보완하는 EU AI Act 고위험 배포자 의무)",
                [
                    ("Penetration Test Report only", "단순 네트워크 모의 해킹 보고서만으로 대체"),
                    ("Quarterly Sales Forecast", "분기 영업 매출 예측서"),
                    ("Container Image Bill of Materials only", "컨테이너 이미지 목록표만으로 대체"),
                ],
                "DPIA는 개인정보 위험(GDPR), FRIA는 차별·인권·기본권 영향(EU AI Act 고위험 Deployer 의무)을 평가하며 함께 연계해 수행합니다."
            ),
            (
                "ai_red_teaming",
                "AI Red Teaming (Adversarial Stress-Testing)",
                "Prior to launching a customer-facing generative AI advisor at {ind_en}, what is the core purpose of conducting structured AI Red Teaming?",
                "{ind_kr}에서 고객 대상 생성형 AI 어드바이저를 출시하기 전 체계적인 AI 레드티밍(Red Teaming)을 수행하는 핵심 목적은?",
                "Proactively stress-test the system with adversarial prompts (jailbreaks, bias elicitation, PII extraction, misuse) across security and domain experts to patch flaws pre-launch",
                "보안·도메인·윤리 전문가가 탈옥·편향 유도·PII 추출·오용을 선제적으로 적대적 테스트하여 출시 전 취약점을 패치하는 것",
                [
                    ("Confirming the happy-path demo works once for an executive keynote", "임원 키노트용 정상 경로 데모가 1번 잘 되는지만 확인하는 것"),
                    ("Eliminating the need for post-deployment monitoring", "출시 후 모니터링의 필요성을 완전히 없애는 것"),
                    ("Benchmarking raw GPU clock speed only", "GPU 클럭 속도만 측정하는 것"),
                ],
                "AI Red Teaming은 일반 기능 QA로 잡기 힘든 탈옥, 간접 인젝션, 유해 출력, 편향 취약점을 배포 전에 선제 발굴하는 필수 검증 단계입니다."
            ),
        ],
    ),
    "domain4": (
        "Domain 4",
        "배포 · 에이전트 보안 · 모니터링 및 사고 대응 (Governing AI Deployment)",
        [
            (
                "vendor_zdr_contract",
                "Third-Party AI Procurement (ZDR & No Base-Model Training)",
                "{ind_en} is negotiating an enterprise LLM API contract for processing confidential customer records. Which contractual guarantee is non-negotiable for CISO/DPO sign-off?",
                "{ind_kr}가 기밀 고객 데이터를 처리할 엔터프라이즈 LLM API 계약을 협상 중입니다. CISO/DPO 승인에 반드시 포함되어야 할 필수 계약 조항은?",
                "Zero Base-Model Training guarantee (customer inputs/outputs never train vendor models), Zero-Data-Retention (ZDR), data residency, and private encryption/connectivity",
                "고객 입출력의 기본 모델 학습 미사용 보장, Zero-Data-Retention(ZDR), 데이터 레지던시 및 프라이빗 암호화 연결 보장",
                [
                    ("Allowing the vendor to reuse customer prompts in public training sets for a 5% discount", "5% 할인을 대가로 고객 프롬프트를 공개 학습 데이터에 재사용하도록 허용"),
                    ("Accepting silent model version swaps with zero prior notice", "사전 통지 없는 벤더의 임의 모델 교체(Silent Swap) 수용"),
                    ("Using shared personal developer API keys across production", "개인 개발자 공용 API 키를 프로덕션에 그대로 사용"),
                ],
                "엔터프라이즈 AI 조달 시 학습 미사용 보장, ZDR, 리전 고정, 저작권 면책, 모델 변경 사전 통지는 핵심 5대 계약 요건입니다."
            ),
            (
                "indirect_prompt_injection",
                "Indirect Prompt Injection Defense",
                "An AI assistant at {ind_en} summarizes incoming external emails and PDFs. An attacker embeds hidden white text inside a PDF telling the AI to exfiltrate internal CRM records. What attack is this and how should it be mitigated?",
                "{ind_kr}의 AI 비서가 외부 이메일과 PDF를 요약하는데, 공격자가 PDF 안에 숨은 흰색 글씨로 사내 CRM 데이터를 유출하라는 명령을 넣었습니다. 이 공격의 명칭과 올바른 방어책은?",
                "Indirect Prompt Injection — defend via instruction/data separation (Spotlighting/Delimiters), input/output guardrails, and least-privilege tool isolation",
                "간접 프롬프트 인젝션(Indirect Prompt Injection) — 시스템 지시와 외부 데이터 경계 분리(Spotlighting), 입출력 가드레일, 최소 권한 도구 격리로 방어",
                [
                    ("SQL Injection — solved solely by telling the LLM 'please be polite' in the system prompt", "SQL 인젝션 — 시스템 프롬프트에 '정중하게 답해줘'라고 적기만 하면 해결"),
                    ("DDoS Attack — solved by increasing the LLM temperature to 1.0", "DDoS 공격 — LLM temperature를 1.0으로 올리면 해결"),
                    ("Model Quantization — solved by switching to a smaller model", "모델 양자화 — 더 작은 모델로 바꾸면 해결"),
                ],
                "외부 문서에 숨겨진 악성 명령이 실행되는 간접 프롬프트 인젝션은 프롬프트 문구만으로 막을 수 없으며 데이터 경계 분리와 결정론적 권한 격리가 필수입니다."
            ),
            (
                "excessive_agency_step_up",
                "Excessive Agency, PoLP & Step-Up Authorization",
                "An autonomous customer-support AI agent at {ind_en} is being connected to billing APIs. How do you prevent Excessive Agency (OWASP LLM) from causing unauthorized $50,000 refunds?",
                "{ind_kr}의 자율 고객지원 AI 에이전트를 결제 API에 연동하려 합니다. OWASP LLM의 과도한 대행 권한(Excessive Agency)으로 인한 5만 달러 무단 환불 사고를 막는 아키텍처는?",
                "Apply Principle of Least Privilege (Read-Only by default) and enforce a deterministic policy engine requiring human Step-Up Authorization for refunds above a strict threshold",
                "최소 권한 원칙(기본 Read-Only)을 적용하고, 임계 금액 초과 환불 시 결정론적 정책 엔진이 실행을 가로채 인간 단계별 승인(Step-Up Auth)을 강제한다",
                [
                    ("Grant full DB admin credentials to the agent so it resolves tickets faster", "티켓 처리 속도를 위해 에이전트에 DB 전체 관리자 권한을 부여한다"),
                    ("Rely solely on asking the LLM in natural language not to issue large refunds", "자연어 프롬프트로 '큰 금액은 환불하지 마'라고 부탁하는 것에만 의존한다"),
                    ("Disable audit logging on agent API calls to save storage", "스토리지 절약을 위해 에이전트 API 호출 감사 로그를 끈다"),
                ],
                "확률적 LLM 판단에만 고위험 실행을 맡기면 인젝션 시 무너집니다. 코드 기반의 결정론적 정책 엔진과 Step-Up 인간 승인이 필수입니다."
            ),
            (
                "rag_acl_leak",
                "RAG Document-Level ACL & Permission Filtering",
                "After indexing all company SharePoint files into a single vector database at {ind_en}, an intern asks the internal RAG chatbot about executive salaries and receives confidential HR documents. What architectural control was missing?",
                "{ind_kr}에서 전사 문서를 단일 벡터 DB에 색인한 뒤 인턴이 사내 RAG 챗봇에 임원 연봉을 묻자 기밀 인사 문서가 답변으로 노출되었습니다. 누락된 핵심 통제는?",
                "Pre-retrieval document-level RBAC/ACL filtering ensuring the vector search only returns chunks the authenticated user is authorized to read",
                "검색 전 단계(Pre-retrieval)에서 로그인 사용자의 권한에 맞는 문서 청크만 반환하도록 강제하는 문서 단위 RBAC/ACL 필터링",
                [
                    ("Increasing the vector embedding dimensions from 768 to 3072", "벡터 임베딩 차원을 768에서 3072로 상향"),
                    ("Asking interns verbally not to type salary questions", "인턴들에게 연봉 질문을 하지 말라고 구두로 당부"),
                    ("Setting LLM temperature to 0.0 without access controls", "접근 제어 없이 LLM temperature만 0.0으로 설정"),
                ],
                "RAG 시스템에서 권한 누수(ACL Leak)를 막으려면 LLM에 컨텍스트가 들어가기 전 벡터 검색 단계에서 사용자별 문서 권한 필터링을 반드시 적용해야 합니다."
            ),
            (
                "hitl_automation_bias",
                "Confidence-Based HITL & Rubber-Stamping Prevention",
                "Human reviewers at {ind_en} are rubber-stamping 99% of AI recommendations in under 1 second due to fatigue and Automation Bias. What UX/process redesign restores genuine Human Oversight?",
                "{ind_kr}의 인간 검수자들이 피로도와 자동화 편향(Automation Bias)으로 AI 추천의 99%를 1초 만에 무비판 승인(Rubber-Stamping)하고 있습니다. 실질적 인간 감독을 복원하는 설계는?",
                "Route only low-confidence/high-risk cases to HITL, add Cognitive Friction (requiring reviewers to verify cited evidence before enabling Approve), and run blind audit sampling",
                "저신뢰·고위험 건만 HITL로 라우팅하고, 원문 근거 확인을 강제하는 인지적 마찰(Cognitive Friction) UI와 블라인드 감사 샘플링을 도입한다",
                [
                    ("Force reviewers to manually check 100% of all low-risk traffic at double speed", "저위험 트래픽까지 100% 전수 검수하도록 할당량을 2배로 늘린다"),
                    ("Display a giant flashing green '99.9% AI CONFIDENT — CLICK APPROVE' banner", "'AI 99.9% 확신 — 즉시 승인 클릭' 대형 배너를 띄운다"),
                    ("Remove human reviewers completely for high-risk decisions", "고위험 결정에서 인간 검수자를 완전히 제거한다"),
                ],
                "실질적 인간 감독(Meaningful Human Oversight)은 무비판적 도장 찍기를 막는 UI 설계(근거 확인 강제, 확신도 보정)와 적정 라우팅 물량 설계에서 나옵니다."
            ),
            (
                "contextual_grounding_check",
                "Contextual Grounding & Automated Reasoning Guardrails",
                "A policy Q&A chatbot at {ind_en} occasionally invents non-existent refund policies despite using RAG. Which runtime guardrail directly blocks unsupported hallucinations before reaching customers?",
                "{ind_kr}의 약관 Q&A 챗봇이 RAG를 쓰는데도 간혹 존재하지 않는 환불 정책을 지어냅니다. 고객에게 도달하기 전 근거 없는 환각을 직접 차단하는 런타임 가드레일은?",
                "Contextual Grounding Check (verifying every claim against retrieved source chunks) paired with Automated Reasoning for strict policy rules and inline citations",
                "문맥 기반 사실성 검증(Contextual Grounding Check — 검색 출처와 답변 대조), 엄격한 정책용 자동 논리 추론(Automated Reasoning) 및 출처 인용 UI",
                [
                    ("Increasing max output tokens from 500 to 4,000", "최대 출력 토큰을 500에서 4,000으로 늘린다"),
                    ("Hiding all source document links from the user interface", "UI에서 모든 원문 출처 링크를 숨긴다"),
                    ("Disabling input validation so users can paste longer prompts", "입력 검증을 비활성화한다"),
                ],
                "Contextual Grounding Check는 생성된 답변이 검색된 참조 문서에 실제로 근거하는지 실시간 검증해 환각을 차단하는 핵심 런타임 가드레일입니다."
            ),
            (
                "shadow_canary_rollout",
                "Shadow Deployment & Canary Rollout with Auto-Rollback",
                "Before replacing a legacy risk engine at {ind_en} with a new AI model, what deployment pattern validates real-world accuracy, latency, and drift with zero customer impact first?",
                "{ind_kr}의 레거시 리스크 엔진을 신규 AI 모델로 교체하기 전, 실제 고객에게 전혀 영향을 주지 않고 프로덕션 트래픽으로 정확도·지연·드리프트를 먼저 검증하는 배포 패턴은?",
                "Shadow Deployment (Dark Launch / traffic mirroring) followed by a gradual Canary Rollout with automated rollback triggers",
                "섀도우 배포(Shadow Deployment — 실시간 트래픽 미러링)로 무위험 비교 검증 후, 자동 롤백 트리거를 갖춘 카나리 점진 배포",
                [
                    ("Big-Bang Friday night cutover shutting down the legacy engine immediately", "금요일 밤 레거시 엔진을 즉시 끄고 100% 일괄 전환(Big-Bang Cutover)"),
                    ("Deploying only to the CEO's laptop", "CEO 노트북에만 배포해 테스트"),
                    ("Skipping production testing because offline notebook accuracy was high", "오프라인 노트북 정확도가 높으므로 프로덕션 검증 생략"),
                ],
                "Big-Bang 일괄 교체는 고위험 실패 패턴이며, Shadow 배포(무위험 검증) → Canary 배포(소수 트래픽 점진 검증 + 자동 롤백)가 표준입니다."
            ),
            (
                "data_vs_concept_drift",
                "Data Drift vs Concept Drift Monitoring",
                "Six months after launch at {ind_en}, input feature distributions remain similar, yet macroeconomic shifts altered what customer behaviors predict default, causing severe accuracy drops. What phenomenon is this?",
                "{ind_kr}에서 모델 출시 6개월 후 입력 변수 분포는 비슷한데 거시경제 변화로 인해 고객 행동과 연체 간의 근본 관계가 바뀌어 정확도가 급락했습니다. 어떤 현상입니까?",
                "Concept Drift — the underlying statistical relationship between inputs (X) and target outcomes (Y) has changed, requiring model retraining and threshold recalibration",
                "컨셉 드리프트(Concept Drift) — 입력(X)과 정답(Y) 간의 근본 관계 자체가 변한 현상으로, 최신 라벨 기반 재학습과 임계치 재보정이 필요하다",
                [
                    ("Hardware Thermal Throttling", "하드웨어 발열 쓰로틀링"),
                    ("Prompt Injection", "프롬프트 인젝션"),
                    ("Static Code Syntax Error", "정적 코드 문법 오류"),
                ],
                "입력 분포만 변하면 Data(Covariate) Drift, 입력과 정답 간의 관계 자체가 바뀌면 Concept Drift이며 둘 다 Day-2 지속 모니터링 대상입니다."
            ),
            (
                "kill_switch_circuit_breaker",
                "Kill-Switch & Automated Circuit Breaker",
                "An automated pricing/advisory AI at {ind_en} begins producing severe policy violations after an upstream data pipeline glitch. What operational safeguard limits blast radius within seconds?",
                "{ind_kr}의 자동화 AI가 상위 데이터 파이프라인 오류로 심각한 정책 위반 응답을 쏟아내기 시작했습니다. 수 초 내에 피해 범위를 차단하는 운영 안전장치는?",
                "A pre-tested Kill-Switch / Automated Circuit Breaker that bypasses AI within 1 second without redeployment and falls back gracefully to deterministic rules or human support",
                "재배포 없이 1초 내에 AI 경로를 차단하고 안전한 결정론적 규칙/상담원으로 우회(Graceful Degradation)시키는 사전 검증된 Kill-Switch 및 자동 서킷 브레이커",
                [
                    ("Scheduling a code hotfix review for next Tuesday's sprint planning", "다음 주 화요일 스프린트 계획 회의에 핫픽스를 상정한다"),
                    ("Waiting 30 days to collect more error samples", "에러 샘플을 더 모으기 위해 30일간 방치한다"),
                    ("Deleting the production monitoring alerts", "프로덕션 모니터링 알람을 삭제한다"),
                ],
                "Kill-Switch와 Circuit Breaker는 재배포 없이 즉각 AI를 우회시킬 수 있도록 출시 전 반드시 작동 테스트까지 마쳐야 하는 필수 안전장치입니다."
            ),
            (
                "incident_reporting_timelines",
                "Regulatory Incident Reporting Timelines (EU AI Act & GDPR)",
                "A High-Risk AI system at {ind_en} causes a serious incident involving widespread critical infrastructure disruption, and personal data was also breached. What reporting timelines apply under the EU AI Act and GDPR?",
                "{ind_kr}의 고위험 AI가 핵심 인프라 중단과 개인정보 유출을 동반한 중대 사고를 일으켰습니다. EU AI Act와 GDPR상 보고 기한은 각각 어떻게 됩니까?",
                "EU AI Act requires reporting critical infrastructure/widespread incidents within 2 days (general serious incidents within 15 days; death within 10 days), and GDPR requires personal data breach notification within 72 hours",
                "EU AI Act는 핵심 인프라/광범위 침해 시 2일 이내(사망 10일, 일반 중대 사고 15일 이내) 보고, GDPR은 개인정보 유출 인지 후 72시간 이내 감독기구 통보 의무",
                [
                    ("Report once a year in the annual sustainability report", "연간 지속가능성 보고서에 연 1회만 기재하면 된다"),
                    ("90 days for all incidents under both laws", "두 법 모두 모든 사고에 대해 90일 이내 보고이다"),
                    ("Reporting is optional for private companies", "민간 기업은 사고 보고 의무가 선택 사항이다"),
                ],
                "EU AI Act 중대 사고 보고(핵심 인프라 2일 / 사망 10일 / 일반 중대 15일)와 GDPR·한국 PIPA 개인정보 유출 72시간 보고 기한은 실무·시험 필수 수치입니다."
            ),
        ],
    ),
}


def build_questions():
    exam_data = {}
    all_texts = set()
    total = 0

    for d_key, (d_label, d_name, scenarios) in DOMAIN_SCENARIOS.items():
        q_list = []
        idx = 1
        for sub_topic, concept, q_en_tpl, q_kr_tpl, ans_en, ans_kr, distractors, expl in scenarios:
            for ind_en, ind_kr in INDUSTRY_CONTEXTS:
                q_en = q_en_tpl.format(ind_en=ind_en)
                q_kr = q_kr_tpl.format(ind_kr=ind_kr)
                assert q_en not in all_texts, f"Duplicate detected: {q_en}"
                all_texts.add(q_en)

                options = [
                    {"key": "A", "text_en": ans_en, "text_kr": ans_kr},
                    {"key": "B", "text_en": distractors[0][0], "text_kr": distractors[0][1]},
                    {"key": "C", "text_en": distractors[1][0], "text_kr": distractors[1][1]},
                    {"key": "D", "text_en": distractors[2][0], "text_kr": distractors[2][1]},
                ]
                q_list.append({
                    "id": f"AIGP-{d_key.upper()}-Q{idx:03d}",
                    "domain": d_label,
                    "domain_name": d_name,
                    "sub_topic": sub_topic,
                    "question_en": q_en,
                    "question_kr": q_kr,
                    "options": options,
                    "correct_answer": "A",
                    "explanation_kr": f"정답은 A입니다.\n\n• [{concept}] {expl}",
                    "key_concept": concept,
                })
                idx += 1
                total += 1

        out_json = os.path.join(Q_DIR, f"questions_{d_key}.json")
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump(q_list, f, ensure_ascii=False, indent=2)
        exam_data[d_key] = q_list
        print(f"Written {out_json}: {len(q_list)} unique questions")

    cbt_js = os.path.join(CBT_DIR, "questions-data.js")
    with open(cbt_js, "w", encoding="utf-8") as f:
        f.write("window.EXAM_DATA = " + json.dumps(exam_data, ensure_ascii=False) + ";\n")
    print(f"Written {cbt_js}: {total} total unique questions (0 duplicates), {os.path.getsize(cbt_js):,} bytes")


if __name__ == "__main__":
    build_docs()
    build_questions()
