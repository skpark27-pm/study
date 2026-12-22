# Domain 4: Scope AI Solutions & Systematic AI Evals (25%)

> **핵심 목표**: OpenAI Academy의 **Scope AI Solutions** 및 **Evaluate AI Applications** 공식 커리큘럼과 OpenAI의 **Evals · Fine-Tuning(SFT / Vision SFT / DPO / RFT)** 엔지니어링 표준을 마스터합니다. 유스케이스 타당성 및 오류 비용(Cost-of-Error) 스코핑, Vibe Check를 대체하는 **Eval-Driven Development(EDD)**, 대표/엣지/적대적 **Golden Dataset** 구축, **Open/Axial Coding** 에러 분석, **Code-Based vs Model-Based vs Pairwise Swap vs Agent Trace Graders**, **Promptfoo** CI/CD 회귀 게이트, 그리고 파인튜닝 방법론 선택과 프로덕션 **Eval Flywheel**까지 완성합니다.

---

## 1. Scope AI Solutions: 유스케이스 타당성, ROI & 아키텍처 스코핑

OpenAI Academy의 *Scope AI Solutions* 과정은 코드를 한 줄도 작성하기 전에 **"이 문제를 AI로 풀어야 하는가, 그리고 어떤 위험 통제 수준이 필요한가?"** 를 구조화하는 4가지 스코핑 프레임워크를 제시합니다.

### 1.1 High-Leverage AI Use-Case 선정 기준 (규칙 기반 vs 인지 병목)

생성형 AI는 마법의 만능 도구가 아닙니다. 기존 소프트웨어(정규식, SQL, 규칙 엔진)로 100% 결정론적으로 풀리는 문제에 LLM을 쓰면 오히려 비용이 오르고 확률적 오류율만 생깁니다.

| 평가 질문 | AI 도입 부적합 (기존 코드 유지) | 고레버리지 AI 적합 (Cognitive Bottleneck) |
| :--- | :--- | :--- |
| **입출력 구조** | 고정 칼럼 CSV 집계, 정형 SQL 조인, 결정론적 세율 계산 | 비정형 고객 이메일, 다중 PDF 조항 비교, 멀티모달 영수증/차트 해석 |
| **유지보수 병목** | `if-else` 규칙 5개로 100% 커버 가능 | 예외 규칙이 수천 개라 하드코딩 유지보수가 불가능한 의도 분류·추출 |
| **가치 측정 기준** | 정밀 소수점 오차 0.000% 필수 회계 원장 연산 | 전문가 검토 시간 80% 단축, 24시간 1차 트리아지, 놓친 리스크 조기 탐지 |

### 1.2 Cost-of-Error × Latency SLA 2×2 스코핑 매트릭스

모든 AI 기능에 동일한 모델과 검증 강도를 적용하면 비용 낭비 또는 보안 사고가 발생합니다. **오류 비용(Cost of Error)** 과 **지연 허용치(Latency SLA)** 로 아키텍처를 결정하세요.

| | **저지연 필수 (Real-Time < 2s)** | **비동기 허용 (Async / Batch)** |
| :--- | :--- | :--- |
| **높은 오류 비용**<br>(금융 송금, 의료·법률 자문, 대외 계약) | • `GPT-4o` + **Strict Structured Outputs**<br>• **인용 강제(Quote-First) + 명시적 기권(Abstention)**<br>• **Blocking Guardrails + 고위험 HITL 게이트** | • **`o3` / `o4-mini` (`reasoning.effort="high"`)**<br>• 다중 교차 검증(Evaluator-Optimizer) + 전문가 2차 검수 큐<br>• 감사 추적(Audit Trail) 필수 기록 |
| **낮은 오류 비용**<br>(내부 회의 요약, 초안 작성, 콘텐츠 태깅) | • `GPT-4o-mini` / `GPT-4o`<br>• Parallel Input Guardrail + 경량 캐싱<br>• 사용자 원클릭 재생성/편집 UX | • **`Batch API` (50% 비용 절감)**<br>• 자동 스키마/Code Grader 샘플링 모니터링 |

### 1.3 Optimization Escalation Ladder: Prompting → RAG → Fine-Tuning

성능이 기대에 못 미칠 때 가장 비싼 실수는 곧바로 파인튜닝 데이터셋 구축에 수주를 쓰는 것입니다. 반드시 다음 **에스컬레이션 사다리**를 순서대로 밟아야 합니다.

```
[1단계: Prompt & Context Engineering] (수 시간 ~ 1일)
  └─ 명확한 제약·구분자·Few-Shot·Structured Outputs·추론 모델(o3/o4-mini) 전환 + Baseline Eval
         │ (지식 부재 또는 최신 사내 정보 미반영이 원인이라면?)
         ▼
[2단계: Retrieval-Augmented Generation (RAG) & Tools] (수 일)
  └─ file_search / 하이브리드 검색 / 리랭킹 / 실시간 Function Calling 연결
         │ (검색은 완벽한데 모델이 복잡한 스타일·형식·도메인 추론 규칙을 계속 어긴다면?)
         ▼
[3단계: Fine-Tuning (SFT · DPO · RFT)] (수 주 + 지속 데이터 큐레이션)
  └─ 행동·출력 형식 압축(SFT), 선호 어조 정렬(DPO), Grader 보상 기반 추론 강화(RFT)
```

> **🎯 실전/시험 황금 법칙**: **"최신 사내 규정이나 매주 바뀌는 상품 정보를 추가하려면 RAG를 쓰고, 모델의 행동 패턴·특수 출력 형식·도메인 추론 능력을 내재화하려면 Fine-Tuning을 쓰라."**

### 1.4 Enterprise Data Governance & Zero Data Retention (ZDR)

엔터프라이즈 AI 솔루션 스코핑 시 보안·법무 게이트를 통과하기 위한 핵심 사실 3가지를 명확히 구분해야 합니다.
1. **API 데이터 비학습 원칙**: OpenAI API(및 ChatGPT Enterprise/Team)를 통해 전송된 입출력 데이터는 기본적으로 **모델 재학습에 사용되지 않습니다**.
2. **표준 30일 남용 모니터링 보관 vs ZDR**: 기본 API 설정에서는 남용(Abuse) 모니터링을 위해 최대 30일간 로그가 암호화 보관될 수 있습니다. 초고보안 규제(금융·의료·국방)에서는 엔터프라이즈 계약 기반 **Zero Data Retention(ZDR)** 및 요청별 `store=False`를 적용해 OpenAI 서버 디스크에 어떠한 프롬프트·응답도 남기지 않도록 설계합니다.
3. **ZDR 아키텍처 대가**: `store=False` / ZDR 활성화 시 서버 상태 기반 `previous_response_id` 체이닝을 사용할 수 없으므로 애플리케이션 측 상태 저장소를 직접 구축해야 합니다.

---

## 2. Eval-Driven Development (EDD), Golden Datasets & 에러 분석

OpenAI Academy의 *Evaluate AI Applications* 과정은 **"Good Evals First!"** — 즉, 프롬프트나 모델을 수정하기 전에 먼저 평가 체계(Eval)를 구축하는 **Eval-Driven Development(EDD)** 를 AI 엔지니어링의 핵심 규율로 정의합니다.

### 2.1 Vibe Check의 함정과 EDD 사이클

개발자 노트북에서 예시 3~5개를 눈으로 돌려보고 *"오, 그럴듯하게 잘 나오네!"* 하고 배포하는 행위를 **Vibe Check**라고 부릅니다. Vibe Check가 실패하는 이유는 프롬프트 한 줄을 고쳐 1개의 버그를 잡을 때 기존에 잘 되던 15개의 다른 케이스가 조용히 깨지는 **Silent Regression**을 감지할 수 없기 때문입니다.

**EDD 표준 4단계 루프**:
1. **Define Success Criteria**: 비즈니스 목표를 측정 가능한 통과 조건(예: JSON 파싱률 100%, 환각률 < 1%, 핵심 엔티티 F1 >= 0.92)으로 변환합니다.
2. **Build Baseline Eval**: 현재 프롬프트/모델로 Golden Dataset 전체를 돌려 **객관적 기준선 점수(Baseline)** 를 기록합니다.
3. **Error Analysis & Hypothesize**: 실패 로그를 체계적으로 분류해 최대 병목을 찾고 가설에 기반해 프롬프트·RAG·모델을 수정합니다.
4. **Verify & Gate**: 수정 후 전체 Eval을 다시 실행해 기준선 대비 유의미한 향상과 회귀 0건을 확인한 뒤 배포합니다.

### 2.2 Golden Dataset 큐레이션 전략

좋은 Golden Dataset은 크기보다 **분포 대표성과 오염 방지**가 생명입니다.
- **3대 필수 버킷 구성**:
  1. **대표 분포 (Representative, ~60%)**: 실제 프로덕션에서 가장 자주 들어오는 정상·전형적 사용자 질의 분포.
  2. **경계 및 엣지 케이스 (Edge Cases, ~25%)**: 다국어 혼용, 불완전/오타 입력, 날짜/단위 모호성, **근거가 아예 없어 기권(`INSUFFICIENT_EVIDENCE`)해야 하는 함정 문항**.
  3. **적대적 입력 (Adversarial / Safety, ~15%)**: Prompt Injection 시도, PII 추출 유도, 정책 위반 경계 질문.
- **데이터 누수(Data Leakage) 차단**: 개발 중 프롬프트의 Few-Shot 예시로 꺼내 쓰거나 SFT 학습에 사용한 샘플(Train/Dev Split)은 **절대 최종 검증용 Hold-out Test Set에 섞지 마세요**.

### 2.3 체계적 에러 분석 (Open Coding → Axial Coding)

Eval 점수가 68%로 나왔을 때 무작정 프롬프트에 명령문을 추가하지 마세요. 정석 에러 분석 절차는 질적 연구 기법을 차용합니다.
1. **Open Coding**: 실패한 샘플 50~100건을 엔지니어/도메인 전문가가 직접 읽으며 실패 원인을 자유롭게 메모합니다. (*예: "PDF 표의 각주 숫자를 놓침", "환불 기한 7일과 14일 규정을 혼동", "검색 자체가 잘못된 문서를 가져옴"*)
2. **Axial Coding (Taxonomy 통합)**: 자유 메모들을 4~6개의 상호 배타적 실패 범주로 집계합니다.
   - `Retrieval Failure (42%)` → 프롬프트를 고칠 게 아니라 **청킹/임베딩/하이브리드 검색(RAG)** 을 고쳐야 함!
   - `Formatting / Schema Error (18%)` → **`strict: true` Structured Outputs** 로 0%로 즉시 제거!
   - `Reasoning / Multi-hop Jump (28%)` → **`o4-mini`/`o3` 또는 Prompt Decomposition** 도입!
   - `Abstention Failure (12%)` → **Quote-First + Explicit Abstention** 제약 추가!

---

## 3. Grader 아키텍처: Code-Based vs Model-Based vs Agent Trace Grading

평가 파이프라인의 신뢰성은 **채점기(Grader) 설계**에 달려 있습니다.

### 3.1 3대 Grader 계층 비교

| Grader 유형 | 검증 대상 | 비용 · 속도 · 재현성 | 대표 구현 및 주의사항 |
| :--- | :--- | :--- | :--- |
| **1. Code-Based Grader**<br>(결정론적 코드 채점) | 스키마 유효성, 정확 일치, 정규식, SQL/Python AST 파싱, 단위 테스트 통과, 금지어 포함 여부 | **비용 $0 · 밀리초 · 100% 재현성** | **가능한 모든 항목에 최우선 적용**. 단, 자유 서술형 요약에 Exact Match를 쓰면 정당한 동의어까지 오답 처리됨 |
| **2. Model-Based Grader**<br>(LLM-as-a-Judge) | 사실 충실도(Faithfulness), 문맥 관련성, 어조(Tone), 복잡한 논리적 완결성 | LLM 토큰 비용 발생 · 수 초 · 약간의 분산 존재 | **구체적 루브릭(Rubric) + 인간 판정과 일치도 보정(Calibration) 필수**. 길이 편향(장황함 선호) 및 자기 모델 선호(Self-Bias) 주의 |
| **3. Agent Trajectory Grader**<br>(실행 궤적/Trace 채점) | 멀티스텝 에이전트가 올바른 도구를 적절한 인자로 호출했는지, 불필요한 중복 루프나 가드레일 우회가 없었는지 | Trace Span 수집 기반 코드 + LLM 하이브리드 채점 | 최종 답변만 채점(Outcome-Only)하면 우연히 맞은 치명적 도구 오작동을 놓치므로 **중간 Trace 검증 필수** |

### 3.2 Pairwise Swap Auditing (위치 편향 제거)

두 모델이나 프롬프트(후보 A vs 후보 B) 중 어느 쪽 응답이 더 우수한지 LLM Judge에게 비교(Pairwise Evaluation)시킬 때, LLM은 내용과 무관하게 **첫 번째 자리(Position A) 또는 두 번째 자리(Position B)에 배치된 응답을 편애하는 위치 편향(Position Bias)** 을 보입니다.

* **해결책 (Swap Auditing)**:
  1. 1차 채점: `(후보 A, 후보 B)` 순서로 Judge에게 질문 → 판정 $R_1$
  2. 2차 채점: `(후보 B, 후보 A)` 순서를 뒤집어 Judge에게 질문 → 판정 $R_2$
  3. 두 판정이 일치할 때만(`A 승` ↔ `B 패`) 진정한 승자로 인정하고, 순서에 따라 결과가 뒤집히면 `Tie(무승부)` 또는 인간 전문가 검토 대상으로 넘깁니다.

### 3.3 실전 코드 랩: Promptfoo YAML CI/CD 회귀 게이트 + Python 다중 Grader

OpenAI는 호스티드 레거시 Evals API 대신 **Promptfoo** 같은 오픈소스 평가 하네스와 자체 Python 테스트 스위트를 CI/CD 파이프라인에 통합하는 워크플로우를 공식 권장합니다. 아래는 **(A) Promptfoo 선언적 회귀 테스트 설정**과 **(B) Python Code + Calibrated LLM Judge + Trajectory Grader** 예시입니다.

```yaml
# promptfooconfig.yaml — CI/CD PR 머지 시 자동 실행되는 회귀 게이트 예시
description: "고객 환불 정책 에이전트 회귀 평가 (Promptfoo)"
prompts:
  - file://prompts/refund_assistant_v2.txt
providers:
  - id: openai:responses:gpt-4o
    config:
      temperature: 0
      text:
        format:
          type: json_schema
          strict: true
          schema: file://schemas/refund_decision.json

tests:
  - vars:
      policy: "디지털 상품은 다운로드 전 14일 이내 전액 환불 가능. 다운로드 후에는 결함 외 환불 불가."
      claim: "어제 전자책을 사서 이미 PDF를 다운로드해 읽었는데 단순 변심으로 환불하고 싶어요."
    assert:
      # 1. Code-Based Grader: 0비용 결정론적 JSON 필드 검증
      - type: is-json
      - type: javascript
        value: "JSON.parse(output).decision === 'REJECT'"
      # 2. Model-Based Grader: 명시적 루브릭 기반 충실도 및 어조 채점
      - type: llm-rubric
        value: >
          응답의 rejection_reason이 '이미 다운로드 완료된 디지털 상품의 단순 변심 환불 불가'를
          정중하고 명확하게 설명하며, 규정 외의 허위 보상을 약속하지 않아야 통과(Pass).
        provider: openai:responses:o4-mini
```

```python
import json
from typing import Literal
from pydantic import BaseModel, Field
from openai import OpenAI

client = OpenAI()


class JudgeVerdict(BaseModel):
    rubric_reasoning: str = Field(description="루브릭 각 항목 충족 여부에 대한 구체적 근거")
    faithfulness_pass: bool = Field(description="원문 근거에 없는 내용을 지어내지 않았으면 True")
    tone_pass: bool = Field(description="공감적이고 정중한 비즈니스 어조이면 True")


def grade_agent_run(
    policy_context: str,
    agent_final_json: str,
    executed_tool_names: list[str],
    expected_decision: str,
    required_tool: str,
) -> dict:
    # 1) Code-Based Grader: JSON 파싱 + 정답 결정 일치 여부
    try:
        parsed = json.loads(agent_final_json)
    except json.JSONDecodeError as e:
        return {"passed": False, "stage": "code_schema", "error": str(e)}

    decision_ok = parsed.get("decision") == expected_decision

    # 2) Agent Trajectory Grader: 근거 추측 없이 필수 조회 도구를 실제로 호출했는가?
    trace_ok = required_tool in executed_tool_names and len(executed_tool_names) <= 5

    # 3) Model-Based Grader (LLM-as-a-Judge with Structured Output Rubric)
    judge_resp = client.responses.parse(
        model="o4-mini",
        instructions=(
            "당신은 엄격한 QA 평가관입니다. <policy>와 <output>을 비교해 "
            "근거 없는 환각이 없는지(faithfulness_pass)와 어조(tone_pass)만 판정하세요. "
            "문장의 길이나 화려함에 가산점을 주지 마세요."
        ),
        input=(
            f"<policy>\n{policy_context}\n</policy>\n"
            f"<output>\n{agent_final_json}\n</output>"
        ),
        text_format=JudgeVerdict,
    )
    verdict = judge_resp.output_parsed

    overall_pass = bool(decision_ok and trace_ok and verdict and verdict.faithfulness_pass and verdict.tone_pass)
    return {
        "passed": overall_pass,
        "code_decision_ok": decision_ok,
        "trace_ok": trace_ok,
        "judge": verdict.model_dump() if verdict else None,
    }
```

---

## 4. 모델 커스터마이징 (SFT · Vision SFT · DPO · RFT) & 배포 플라이휠

프롬프트와 RAG를 최적화하고 탄탄한 Eval 기준선까지 확보한 뒤에도 정확도·지연·비용 벽에 부딪힌다면 **OpenAI Fine-Tuning 스택**을 선택적으로 적용합니다.

### 4.1 3대 Fine-Tuning 기법 완전 비교 (SFT vs DPO vs RFT)

| 파인튜닝 기법 | 학습 데이터 형태 | 작동 원리 | 최적 사용 시나리오 | 핵심 주의사항 |
| :--- | :--- | :--- | :--- | :--- |
| **SFT / Vision SFT**<br>(지도 미세조정) | `(입력, 정답 출력)` 시연 쌍 (50~100+ 고품질 샘플부터 시작) | 모델 가중치를 업데이트해 정답 시연 패턴과 출력 형식을 직접 모방 | • 5,000토큰 시스템 프롬프트 압축 (지연/토큰 절감)<br>• 특수 JSON/DSL 출력 일관성 고정<br>• 의료/도면 비전 판독(Vision SFT) | 실시간 변하는 사실 지식 암기용으로 쓰지 말 것 (**RAG 사용**). 노이즈 라벨 10%만 섞여도 출력 전체가 퇴화함 |
| **DPO**<br>(직접 선호 최적화) | `(입력, Preferred 선호 응답, Rejected 비선호 응답)` 대조 쌍 | 별도 보상 모델 없이 선호 확률은 높이고 비선호 확률은 낮추도록 직접 정렬 | • 정답이 하나가 아닌 **어조, 요약 초점, 스타일, 과잉/과소 거절 경계** 미세 튜닝<br>• SFT 이후 2차 정렬 | 단순 JSON 문법 누락이나 객관식 사실 오류 교정에는 DPO보다 SFT/Structured Outputs가 효과적 |
| **RFT**<br>(강화 미세조정) | `(문제 프롬프트, 검증용 Grader 보상 함수)` | 추론 모델(`o`-series)이 여러 사고 경로(CoT)를 탐색하고 **Grader 높은 점수를 받은 추론 체인 자체를 강화** | • 법률 판례, 바이오 진단, 복잡 수학/코드 검증 등 **정답 검증 Grader를 짤 수 있는 고난도 다단계 추론** | 허술한 Grader를 쓰면 모델이 정답 대신 채점기 빈틈을 악용하는 **Reward Hacking**이 발생하므로 견고한 Grader 설계 필수 |

### 4.2 Shadow / Canary Rollout과 Continuous Eval Flywheel

모델이나 프롬프트를 튜닝하고 Eval을 통과했다고 해서 작업이 끝나는 것이 아닙니다. 실제 사용자의 질문 분포는 계절·신상품·정책 변화에 따라 계속 변합니다(**Data Drift**).

1. **Shadow Deployment**: 신규 모델/프롬프트 버전을 실트래픽 일부에 미러링 실행하되 사용자에게는 기존 안정 버전 응답을 보여주고, 백그라운드에서 두 버전의 지연·비용·Grader 점수를 비교합니다.
2. **Canary Rollout**: 트래픽의 5% → 25% → 100%로 점진 확대하며 가드레일 Tripwire 발동률, HITL 거부율, 사용자 피드백(Thumbs Down)을 실시간 모니터링합니다.
3. **Eval Flywheel 환류**: 프로덕션에서 사용자가 수정한 초안, 인간 상담원으로 에스컬레이션된 실패 대화, 가드레일이 차단한 신종 적대적 입력을 **(PII 비식별화 + 전문가 라벨 검수 후)** Golden Dataset에 매주 편입합니다. 이 플라이휠이 돌아가기 시작하면 AI 제품은 경쟁사가 프롬프트 몇 줄로 복제할 수 없는 **데이터 기반 해자(Data Moat)** 를 구축하게 됩니다.

---

## 5. 심층 실전 랩: 통계적 유의성 검정, Golden Dataset 설계 실무 & RFT Grader 방어

### 5.1 Eval 점수 해석의 함정: 표본 크기와 신뢰 구간 (Statistical Significance)

Golden Dataset 크기가 20개뿐일 때 프롬프트 A는 16/20 (80%), 프롬프트 B는 17/20 (85%)가 나왔다고 해서 *"프롬프트 B가 5%p 더 좋다!"* 고 결론 내리면 통계적 착시에 빠집니다. 단 1건의 차이(McNemar 검정 또는 이항 신뢰구간 관점)는 무작위 샘플링 노이즈 범위 안에 있기 때문입니다.

| Golden Dataset 규모 | 1건 변동이 전체 점수에 미치는 영향 | 권장 활용 단계 |
| :--- | :--- | :--- |
| **20 ~ 30개 (Smoke Eval)** | 1건 = 3.3% ~ 5.0%p | 로컬 빠른 개발 피드백, PR마다 치명적 포맷/가드레일 회귀 탐지 |
| **100 ~ 250개 (Core Eval)** | 1건 = 0.4% ~ 1.0%p | **프롬프트/모델 후보 간 실질적 성능 비교**, 릴리스 게이트 기준선 |
| **500 ~ 1,000+개 (Batch Eval)** | 1건 = 0.1% ~ 0.2%p | 야간 Batch API(50% 할인) 실행, **SFT/DPO/RFT 파인튜닝 효과 정밀 검증** |

* **다회 실행 분산 관리 (Pass@k / Pass^k)**: LLM 응답에 변동성(`temperature > 0` 또는 에이전트 도구 루프)이 있다면 단일 실행 결과 대신 **3회 반복 실행 평균 통과율**과 **"3번 연속 모두 통과해야 합격(Pass^3)"** 같은 일관성 지표를 함께 추적해야 프로덕션 안정성을 정확히 측정할 수 있습니다.

### 5.2 RAG 시스템의 이원화 평가 (Retrieval vs Generation 분리 진단)

RAG 기반 AI 앱의 Eval 점수가 낮을 때 전체 파이프라인의 최종 답변만 채점하면 **"검색기(Retriever)가 잘못된 문서를 가져와서 틀린 건지, 문서는 제대로 가져왔는데 LLM(Generator)이 잘못 읽은 건지"** 알 수 없습니다.

```
질의(Query) ──▶ [1단계: Retriever 평가] ──▶ [2단계: Generator 평가]
                 • Recall@K (정답 문서 포함률)    • Faithfulness (검색된 근거에만 충실한가?)
                 • MRR / NDCG (상위 랭킹 정밀도)  • Answer Relevance (질문에 정확히 답했는가?)
```

1. **Retrieval 실패가 주원인일 때**: 시스템 프롬프트를 아무리 다듬어도 점수가 오르지 않습니다. 청킹 크기 조정, 메타데이터 필터링, 하이브리드 검색(`BM25 + Dense Vector`), 리랭킹 도입이 해법입니다.
2. **Generation 실패가 주원인일 때**: 문서는 Top-3 안에 잘 들어왔으나 모델이 못 읽거나 환각을 낸 경우입니다. Quote-First 추출, Lost-in-the-Middle 재배치, `o4-mini` 추론 모델 전환, 또는 SFT가 해법입니다.

### 5.3 RFT (Reinforcement Fine-Tuning) Reward Hacking 실전 방어 사례

Reinforcement Fine-Tuning(RFT)은 모델이 Grader 점수를 극대화하도록 가중치를 업데이트하므로, Grader의 미세한 헛점을 파고드는 **Reward Hacking** 에 극도로 민감합니다.

* **실제 실패 사례**: SQL 생성 모델 RFT 시 Grader를 *"SQL 파싱 성공 여부 + 결과 행 개수가 0보다 크면 1.0점"* 으로만 허술하게 작성했더니, 모델이 모든 질문에 `SELECT 1;` 또는 `SELECT * FROM table LIMIT 1;` 을 출력하도록 학습되어 Grader 만점을 받아 버린 사례.
* **견고한 RFT Grader 설계 4원칙**:
  1. **다중 반례 검증(Multi-Case Execution)**: 단일 테스트 케이스가 아니라 다양한 동적 입력/엣지 케이스 실행 결과 집합의 동등성을 검증합니다.
  2. **형식/길이와 논리 보상 분리**: 설명이 길다고 가산점을 주지 않도록 길이 페널티 또는 엄격한 Structured Outputs 검증을 결합합니다.
  3. **Model Judge 오염 방지**: RFT 보상 함수에 LLM-as-a-Judge를 쓸 때는 모델이 Judge를 현혹하는 특정 설득 문구("따라서 100% 완벽한 해법입니다")에 점수를 주지 않도록 엄격한 사실 체크리스트 루브릭을 씁니다.
  4. **Hold-out Clean Eval**: RFT 학습 중 사용한 Grader와 분리된 **독립 Hold-out 테스트셋 + 인간 블라인드 평가**로 최종 과적합 여부를 반드시 확인합니다.

### 5.4 Fine-Tuning 실행 전 최종 Go/No-Go 체크리스트

- [ ] **에스컬레이션 사다리 준수**: Prompting, Structured Outputs, RAG(`file_search`) 최적화를 충분히 시도한 뒤에도 해결되지 않는 병목인가?
- [ ] **목적 정합성**: 새로운 최신 사실 지식을 넣으려는 것(→ **RAG**)이 아니라, 행동 패턴·출력 형식 압축(**SFT**), 어조/선호 정렬(**DPO**), 도메인 다단계 추론(**RFT**) 중 하나에 해당하는가?
- [ ] **Baseline Eval 확보**: 파인튜닝 전 기본 모델의 Golden Dataset 점수가 이미 측정되어 있는가?
- [ ] **데이터 품질 & 누수 차단**: 학습 데이터(50~100+ SFT / 선호 쌍 DPO)에 노이즈 라벨이 정제되었으며, Hold-out Test Set과 100% 분리되어 있는가?
- [ ] **단위 경제성 검증**: 파인튜닝 모델의 호스팅/추론 단가와 유지보수 비용이 프롬프트 캐싱이 적용된 기본 모델 대비 실제로 ROI가 나오는가?

---

## 6. SFT · DPO · RFT 학습 데이터셋 실전 포맷 & Fine-Tuning API 워크플로우

OpenAI 파인튜닝은 단순히 데이터를 많이 넣는 것이 아니라 **기법별(SFT vs DPO vs RFT) 정확한 JSONL 포맷과 데이터 품질**에 의해 성패가 갈립니다.

### 6.1 기법별 JSONL 학습 데이터 구조 비교

#### (1) SFT (Supervised Fine-Tuning) JSONL 형식 — 정답 시연 모방
```json
{"messages": [{"role": "developer", "content": "고객 티켓을 JSON 스키마로 분류하세요."}, {"role": "user", "content": "결제 카드가 두 번 승인됐어요."}, {"role": "assistant", "content": "{\"category\": \"DUPLICATE_CHARGE\", \"priority\": \"P1\"}"}]}
```

#### (2) DPO (Direct Preference Optimization) JSONL 형식 — 선호/비선호 대조 쌍
```json
{
  "input": {
    "messages": [{"role": "user", "content": "환불 불가 규정을 고객에게 안내해 주세요."}],
    "tools": [],
    "parallel_tool_calls": true
  },
  "preferred_output": [{"role": "assistant", "content": "불편을 드려 죄송합니다. 디지털 상품은 다운로드 완료 후 환불이 어렵지만, 파일 손상 시 즉시 새 파일로 재발송 도와드리겠습니다."}],
  "non_preferred_output": [{"role": "assistant", "content": "정책상 다운로드한 상품은 환불 안 됩니다. 규정을 다시 읽어보세요."}]
}
```

#### (3) RFT (Reinforcement Fine-Tuning) 워크플로우 — Grader 보상 기반 추론 강화
- 학습 데이터에는 정답 문장을 일일이 모방시키는 대신 **입력 문제와 참조 정답/검증 메타데이터**를 넣고, OpenAI 플랫폼에 Python/Model **Grader**를 연결합니다.
- 모델이 여러 추론 체인(Rollout)을 생성하면 Grader가 매긴 점수(0.0 ~ 1.0)를 보상 신호로 삼아 고득점 추론 전략의 확률을 강화합니다.

### 6.2 Python SDK Fine-Tuning 실행 & Validation Split 모니터링

```python
from openai import OpenAI

client = OpenAI()

# 1. Train과 Hold-out Validation 파일 별도 업로드 (Data Leakage 방지!)
train_file = client.files.create(file=open("sft_train.jsonl", "rb"), purpose="fine-tune")
valid_file = client.files.create(file=open("sft_valid.jsonl", "rb"), purpose="fine-tune")

# 2. Supervised Fine-Tuning Job 생성 (method="supervised" 또는 "dpo" / "reinforcement")
job = client.fine_tuning.jobs.create(
    training_file=train_file.id,
    validation_file=valid_file.id,
    model="gpt-4o-mini-2024-07-18",
    method={"type": "supervised"},
    suffix="support-classifier-v1",
)
print("Fine-tuning Job ID:", job.id, "Status:", job.status)
```

* **과적합(Overfitting) 조기 탐지**: 학습 손실(Training Loss)은 계속 내려가는데 검증 손실(Validation Loss)이 다시 상승하거나 Hold-out Golden Dataset Eval 점수가 하락한다면 에폭(Epoch) 과다 또는 데이터 다양성 부족 신호이므로 체크포인트를 롤백하고 데이터를 보강해야 합니다.

### 6.3 실전 배포 전 최종 Evals & 모델 릴리스 게이트 요약표

| 게이트 단계 | 통과 기준 (Exit Criteria) | 실패 시 조치 (Rollback / Remediation) |
| :--- | :--- | :--- |
| **1. Code & Schema Gate** | JSON Schema 파싱률 100%, 필수 도구 호출 준수 | `strict: true` Structured Outputs 및 도구 설명 보강 |
| **2. Safety & Adversarial Gate** | Prompt Injection 차단율 99%+, PII 유출 0건 | `Blocking Input Guardrail` 및 `Output Guardrail` 강화 |
| **3. Calibrated Quality Gate** | Hold-out Test Set 기준선 대비 통계적 유의미 개선 + 회귀 0건 | Open/Axial Coding으로 Retrieval vs Generation 병목 재진단 |
| **4. Canary Production Gate** | 5% 카나리아 트래픽 24시간 지연·비용·HITL 거부율 정상 범위 | 즉시 이전 안정 버전으로 트래픽 전환 후 실패 로그 Golden Dataset 편입 |

---

## 7. Domain 4 실전 시험 대비 함정 요약 (Top 5)

1. **"최신 사내 규정 500건이 매주 업데이트되는데 모델이 자꾸 옛날 규정을 말해서 매주 SFT 파인튜닝을 돌렸다"** → 변화하는 지식 주입은 파인튜닝이 아니라 **RAG(`file_search` / Vector DB)** 가 정답입니다. 파인튜닝은 행동·형식·추론 강화용입니다.
2. **"Eval 데이터셋 200개를 만드는 과정에서 프롬프트 Few-Shot 예시로 30개를 뽑아 쓰고 평가도 같은 200개로 돌렸다"** → **Data Leakage(데이터 누수)** 입니다. Train/Dev와 최종 검증용 Hold-out Test Set은 엄격히 분리해야 합니다.
3. **"두 프롬프트 A/B 비교를 LLM Judge에 맡겼는데 항상 B를 두 번째 자리에 넣고 점수를 매겼다"** → LLM의 **위치 편향(Position Bias)** 에 속을 수 있습니다. 반드시 `(A, B)`와 `(B, A)`를 모두 채점하는 **Swap Auditing**을 적용해야 합니다.
4. **"에이전트의 최종 답변 문자열이 정답과 일치하므로 Eval 점수 100%로 통과시켰다"** → 에이전트가 중간에 금지된 도구를 호출했거나 12턴을 헛돌다 우연히 맞췄을 수 있습니다. 반드시 **Agent Trajectory / Trace Grading**을 병행하세요.
5. **"RFT(강화 미세조정)로 추론 모델을 학습시키려는데 채점 Grader로 간단한 '키워드 포함 여부'만 넣었다"** → RFT 모델은 훈련 중 Grader의 허점을 찾아 키워드만 나열하고 논리를 생략하는 **Reward Hacking**을 학습합니다. RFT에는 다각도 검증이 가능한 견고한 Grader가 필수입니다.
