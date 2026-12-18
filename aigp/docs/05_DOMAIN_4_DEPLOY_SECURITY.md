# 🛡️ Domain 4. 프로덕션 배포 · 에이전트 보안 · 모니터링 및 사고 대응 (Governing AI Deployment)

> **학습 목표**: 서드파티 AI 조달 계약부터 안전한 점진적 출시, 인간 감독(HITL) UX 설계, OWASP LLM/Agentic AI 보안 방어, Day-2 드리프트 감시 및 긴급 Kill-Switch까지 운영 거버넌스를 완벽히 설계할 수 있습니다.

<figure class="textbook-figure">
  <img src="./assets/images/06-llm-agent-security.svg" alt="LLM 및 Agentic AI 심층 방어 파이프라인: 입력 가드레일, RAG ACL, Contextual Grounding, Deterministic Policy Engine, Step-Up Auth, Kill-Switch" width="1200" height="720" loading="lazy">
  <figcaption><strong>[삽화 6] LLM &amp; Agentic AI 심층 방어 아키텍처 (Defense-in-Depth)</strong> — 확률적 LLM에 보안 판단을 맡기지 않고 입력 격리·RAG 권한 필터·출력 사실성 검증·결정론적 실행 통제를 다층으로 배치합니다.</figcaption>
</figure>

---

## 4.1 서드파티 AI 조달 및 벤더 거버넌스 (Third-Party AI Risk)

AI PM이 외부 모델 API(OpenAI, Anthropic, AWS Bedrock 등)나 AI SaaS를 도입할 때 **계약서에 반드시 확인해야 할 5대 필수 조항**:
1. **Zero Base-Model Training & Zero-Data-Retention (ZDR)**: 당사의 입출력 프롬프트와 고객 데이터가 벤더의 파운데이션 모델 재학습에 **절대 사용되지 않으며** 로그도 즉시 파기됨을 계약으로 보장.
2. **Copyright Indemnity (저작권 면책)**: 벤더 모델이 생성한 결과물로 제3자 저작권 소송이 발생했을 때 벤더가 법적 방어·배상을 책임지는 조항.
3. **Sub-processor & Data Residency**: 데이터가 어느 국가 리전(예: EU/서울 리전)에서 처리되며 어떤 하위 벤더로 넘어가는지 명시.
4. **Model Deprecation & Drift 통지**: 벤더가 기반 모델 버전을 몰래 교체(Silent Model Update)하거나 종료할 때 사전 통지 기한 보장.
5. **감사권 및 사고 통지 SLA**: 보안 사고 발생 시 24~72시간 내 통지 의무.

---

## 4.2 안전한 출시 전략 & 인간 감독(HITL) UX 설계

* **Shadow Deployment (섀도우 배포)**: 실제 고객에게 노출하지 않고 프로덕션 트래픽을 복제(Mirroring)해 신규 모델의 지연시간·환각·편향을 무위험 비교 검증.
* **Canary Rollout + Automated Rollback**: 전체 트래픽의 1~5%에만 먼저 적용하고, 오류율·환각 지표가 임계치를 넘으면 자동 롤백.
* **Confidence-Based HITL vs Automation Bias (자동화 편향)**:
  * 모든 건을 사람이 100% 수동 검수하면 확장성이 무너집니다. **신뢰도 임계치 미달(예: <85%) 또는 고위험 예외 건만 인간 전문가에게 라우팅**하는 것이 정답입니다.
  * **Rubber-Stamping(무비판적 도장 찍기) 방지**: 검수자가 피로와 AI 맹신으로 1초 만에 승인 버튼만 누르는 현상을 막기 위해, **AI 확신도 숨기기 · 원문 근거 단락 클릭 강제(Cognitive Friction) · 블라인드 오답 샘플 삽입 감사**를 UI/프로세스에 녹여야 합니다.

---

## 4.3 OWASP Top 10 for LLM & Agentic AI 핵심 위협과 방어

| 공격 유형 | 공격 메커니즘 | 실전 방어 아키텍처 (Green Flag) |
| :--- | :--- | :--- |
| **Direct / Indirect Prompt Injection** | 사용자가 직접 탈옥하거나, AI가 읽은 **외부 이메일·PDF·웹페이지 안에 숨겨진 악성 지시**가 실행됨 | 시스템 지시와 외부 데이터 경계 분리(**Spotlighting/Delimiters**), 입출력 가드레일, 에이전트 권한 격리 |
| **Excessive Agency (과도한 대행 권한)** | 자율 에이전트에 DB 쓰기·환불·이메일 발송 전체 권한을 주어 인젝션 시 대형 사고 발생 | **최소 권한 원칙(PoLP, 기본 Read-Only)** + 고위험 작업(예: \$500 초과 환불) 시 **결정론적 정책 엔진 & Step-Up 인간 승인** 강제 |
| **RAG ACL Leak (검색 권한 누수)** | 벡터 DB에 전사 문서를 다 넣어두어 일반 직원 챗봇이 임원 급여·인사 기밀을 검색해 답변 | 벡터 검색 쿼리 단계에서 호출 사용자의 **Document-Level RBAC/ACL 사전 필터링** 강제 |
| **Hallucination & Grounding Failure** | 근거 없는 약관·법률·의료 정보를 자신감 있게 생성 | **Contextual Grounding Check**(검색 문서 근거 대조) + **Automated Reasoning**(정책 논리 검증) + 출처 인용 UI |
| **Data Poisoning / Model Inversion** | 오픈소스 데이터셋 백도어 주입 / API 반복 질의로 학습 데이터 개인정보 복원 | 출처 서명 + Golden Validation Set 검증 / **Differential Privacy**, 출력 Logits 제한, Rate Limiting |

---

## 4.4 Day-2 운영 모니터링 · Kill-Switch · 규제 사고 보고

* **Data Drift vs Concept Drift**:
  * **Data (Covariate) Drift**: 입력 데이터 분포가 바뀜 (예: 신규 20대 고객층 급증으로 과거 40대 중심 학습 데이터와 괴리).
  * **Concept Drift**: 입력과 정답 간의 **근본 관계 자체가 변함** (예: 팬데믹·금리 급등으로 과거 소비 패턴의 의미가 완전히 바뀜) ➔ 정기 재학습(Retraining) 및 임계치 재보정 필수.
* **Kill-Switch & Circuit Breaker**: 프로덕션 AI가 심각한 환각·기밀 유출·토큰 비용 폭주를 일으킬 때 **코드 재배포 없이 1초 내 AI 경로를 차단하고 기존 안전한 결정론적 규칙/상담원으로 우회(Graceful Degradation)** 하는 비상 스위치.
* **법정 사고 보고 기한 (실무 & AIGP 필수 암기!)**:
  * **GDPR & 한국 PIPA (개인정보 유출)**: 인지 후 **72시간 이내** 감독기구 보고.
  * **EU AI Act (고위험 AI 중대 사고)**: 일반 중대 사고 **최대 15일**, 사망 사고 **10일**, 광범위 침해/핵심 인프라 중단은 **2일 이내** 관할 당국 통보!


---

## 5. 실전 AI 사고 대응(AI Incident Response) & 배포 후 모니터링 플레이북

1. **Concept Drift vs Data Drift 탐지**:
   - **Data Drift (Covariate Shift)**: 입력 피처 분포($P(X)$) 변화 (예: 금리 급등으로 대출 신청자 소득 분포 변화).
   - **Concept Drift**: 입력과 정답의 관계($P(Y|X)$) 자체 변화 (예: 코로나 이후 소비 패턴 변화로 사기 탐지 규칙 무효화) → **주기적 재학습(Retraining) 및 Champion/Challenger Shadow Deployment**로 무중단 검증 후 전환.
2. **EU AI Act Art. 73 중대 사고(Serious Incident) 보고 기한**:
   - 사망/중대한 건강 손상 또는 핵심 인프라 마비: **인지 즉시 ~ 최대 2~10일 이내** 보고.
   - 일반 고위험 AI 중대 사고(기본권 침해 등): **인지 후 최대 15일 이내** 관할 감독기관 보고.
