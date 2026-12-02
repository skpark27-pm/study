#!/usr/bin/env python3
"""
Psychometric High-Difficulty 2,000-Question CBT Engine for study.askpapa.net.

Design Guarantees:
1. ZERO silly/obvious distractors: all 4 options in every question come from the
   SAME confusable technical cluster (closely competing real services/mechanisms).
2. ZERO duplicate stems: strict exact-stem uniqueness assertion across all 2,000 items.
3. High difficulty: tests subtle technical trade-offs (operational overhead, FinOps,
   security/compliance, HA/DR RTO-RPO, failure RCA, anti-pattern exclusion, migration,
   performance/latency bottlenecks, and A-vs-B differentiation).
4. Balanced A/B/C/D answer distribution via deterministic seeded shuffling.
5. Banned silly-phrase audit gate (0 hits allowed).
"""
import json
import os
import random
import re

BANNED_SILLY_PATTERNS = [
    r"퍼블릭으로\s*연다",
    r"로그를?\s*삭제",
    r"방화벽을?\s*끈다",
    r"방화벽\s*해제",
    r"아무\s*조치도",
    r"이메일로\s*공유",
    r"비밀번호를?\s*하드코딩",
    r"루트\s*계정\s*공유",
]

INDUSTRIES = [
    ("글로벌 핀테크 결제 플랫폼", "금융 규제 및 99.99% 가용성"),
    ("엔터프라이즈 B2B 생성형 AI SaaS", "멀티테넌트 격리 및 토큰 단가 최적화"),
    ("대형 이커머스 옴니채널 플랫폼", "프로모션 피크 10배 트래픽 대응"),
    ("디지털 헬스케어·의료 AI 기업", "엄격한 개인정보(PII/HIPAA) 보호"),
    ("커넥티드카·모빌리티 IoT 플랫폼", "초당 수십만 건 실시간 이벤트 처리"),
    ("글로벌 미디어·콘텐츠 스트리밍사", "전 세계 초저지연 전송 및 Egress 절감"),
    ("제조·스마트 팩토리 대기업", "온프레미스 하이브리드 연동 및 안정성"),
    ("공공·규제 산업 엔터프라이즈", "감사 추적성(Auditability) 및 데이터 주권"),
    ("글로벌 온라인 게임·멀티플레이어사", "초저지연 실시간 매치메이킹 및 DDoS 방어"),
    ("글로벌 물류·공급망(SCM) 플랫폼", "멀티 리전 데이터 정합성 및 파트너 연동"),
    ("통신·5G 클라우드 코어 사업자", "제로 다운타임 및 대규모 네트워크 격리"),
    ("디지털 보험·인슈어테크 기업", "규제 감사 증적 및 자동화 리스크 통제"),
    ("바이오·제약 R&D 데이터 플랫폼", "기밀 연구 데이터 보호 및 고성능 연산"),
    ("글로벌 항공·여행 예약 시스템", "피크 시즌 급증 부하 및 트랜잭션 무결성"),
    ("에너지·스마트 그리드 인프라 기업", "OT/IT 망분리 및 고신뢰 원격 운영"),
    ("엔터프라이즈 HR·협업 SaaS 기업", "SSO 페더레이션 및 고객사별 테넌트 격리"),
]

# Each cluster item is a dict:
# {
#   "name": str,         # Exact service/feature/pattern name
#   "option": str,       # Crisp, realistic exam-style action/option phrasing
#   "best_for": str,     # Specific technical requirement where THIS is uniquely optimal
#   "constraint": str,   # Secondary constraint (cost / ops / latency / compliance)
#   "limit": str,        # Technical limitation / failure when misused (for RCA & anti-pattern)
#   "diff": str,         # Why it beats closely competing peers in the same cluster
# }

QUESTION_ARCHETYPES = [
    # 0: Optimal Architecture Design
    lambda ind, req, item, peers: (
        f"[{ind}] 아키텍트가 {req} 환경에서 '{item['best_for']}' 요구사항을 충족하면서 동시에 '{item['constraint']}' 조건을 만족하는 최적의 아키텍처를 설계해야 합니다. 가장 적합한 선택은?",
        f"'{item['name']}'은(는) {item['best_for']}에 최적화되어 있으며, {item['diff']} (제약 충족: {item['constraint']})."
    ),
    # 1: Least Operational Overhead
    lambda ind, req, item, peers: (
        f"[{ind}] 플랫폼 엔지니어링 인력이 제한된 팀이 '{item['best_for']}' 기능을 구축하려 합니다. 운영 오버헤드를 최소화하면서 '{item['constraint']}' 기준을 달성할 수 있는 관리형 해법은?",
        f"운영 부담을 최소화하면서 '{item['best_for']}'을(를) 달성하려면 '{item['name']}'이(가) 정석입니다. {item['diff']}"
    ),
    # 2: Cost & FinOps Trade-off
    lambda ind, req, item, peers: (
        f"[{ind}] FinOps 리뷰에서 아키텍처의 총소유비용(TCO)을 낮추면서도 '{item['best_for']}' 품질을 유지해야 한다는 과제가 주어졌습니다. '{item['constraint']}' 관점에서 가장 비용 효율적인 구성은?",
        f"'{item['name']}' 선택 시 {item['constraint']} 이점을 확보하며 '{item['best_for']}' 요구를 과잉 투자 없이 충족합니다. {item['diff']}"
    ),
    # 3: Subtle Comparison vs Confusable Peer 1
    lambda ind, req, item, peers: (
        f"[{ind}] 설계 리뷰 중 팀원이 '{peers[0]['name']}' 도입을 제안했으나, 해당 방식은 '{peers[0]['limit']}' 한계가 있어 현재 요구사항('{item['best_for']}')에 부합하지 않습니다. 이를 정확히 해결하는 대안은?",
        f"'{peers[0]['name']}'은(는) {peers[0]['limit']} 한계가 있습니다. 반면 '{item['name']}'은(는) {item['diff']}"
    ),
    # 4: Subtle Comparison vs Confusable Peer 2
    lambda ind, req, item, peers: (
        f"[{ind}] 기존에 검토하던 '{peers[1]['name']}'은(는) '{peers[1]['limit']}' 제약 때문에 프로덕션 요구('{item['best_for']}' 및 '{item['constraint']}')를 통과하지 못했습니다. 아키텍트가 채택해야 할 올바른 구성은?",
        f"'{peers[1]['name']}'의 한계({peers[1]['limit']})를 극복하고 '{item['best_for']}'을(를) 충족하는 해법은 '{item['name']}'입니다. {item['diff']}"
    ),
    # 5: Production Failure RCA / Remediation
    lambda ind, req, item, peers: (
        f"[{ind}] 프로덕션 운영 중 '{peers[2]['name']}' 기반 구성에서 '{peers[2]['limit']}' 문제가 반복 발생해 SLA를 위반하고 있습니다. '{item['best_for']}' 목표를 안정적으로 달성하기 위한 근본적 아키텍처 전환은?",
        f"'{peers[2]['name']}'은(는) {peers[2]['limit']} 특성상 해당 장애가 발생합니다. '{item['name']}'으로 전환하면 {item['diff']}"
    ),
    # 6: Security & Compliance Audit Gate
    lambda ind, req, item, peers: (
        f"[{ind}] 보안·컴플라이언스 감사({req})를 앞두고 '{item['best_for']}' 요건과 '{item['constraint']}' 통제를 기술적으로 강제해야 합니다. 유사 대안 중 감사 기준을 가장 정확히 충족하는 선택은?",
        f"감사 및 실무 통제 기준에서 '{item['name']}'은(는) {item['best_for']} 및 {item['constraint']}을(를) 가장 신뢰성 있게 보장합니다. {item['diff']}"
    ),
    # 7: Performance / Scale Bottleneck
    lambda ind, req, item, peers: (
        f"[{ind}] 트래픽이 5배 급증하는 확장 단계에서 '{item['best_for']}' 성능 병목을 해소하고 '{item['constraint']}' 수준을 유지해야 합니다. 유사 서비스 중 가장 적합한 기술 선택은?",
        f"고부하 확장 환경에서 '{item['name']}'은(는) {item['best_for']}에 특화되어 있습니다. {item['diff']}"
    ),
    # 8: AI PM & Architect Trade-off Decision
    lambda ind, req, item, peers: (
        f"[{ind}] 제품 로드맵 회의에서 AI PM과 시니어 아키텍트가 '{peers[0]['name']}'과 '{item['name']}' 사이에서 트레이드오프를 논의 중입니다. 최우선 목표가 '{item['best_for']}'이며 '{item['constraint']}' 조건이 필수라면 무엇을 선택해야 합니까?",
        f"핵심 우선순위가 '{item['best_for']}'이라면 '{item['name']}'이(가) 정답입니다. ({peers[0]['name']}은(는) {peers[0]['limit']})"
    ),
    # 9: Migration & Modernization Scenario
    lambda ind, req, item, peers: (
        f"[{ind}] 레거시 아키텍처를 현대화하면서 기존 '{peers[1]['name']}' 방식의 '{peers[1]['limit']}' 문제를 해결하고 '{item['best_for']}' 체계를 구축하려 합니다. 가장 완성도 높은 목표 아키텍처는?",
        f"현대화 목표('{item['best_for']}') 달성에는 '{item['name']}'이(가) 가장 적합합니다. {item['diff']}"
    ),
]


def validate_no_silly_text(text):
    for pat in BANNED_SILLY_PATTERNS:
        if re.search(pat, text):
            raise ValueError(f"Banned silly distractor pattern matched: {pat} in '{text[:80]}'")


def generate_2000_questions(track_prefix, domains_config, seed=20261202):
    """
    domains_config: list of (domain_key, domain_name, weight_count, clusters)
    where sum(weight_count) == 2000, and each cluster is (cluster_name, [item_dicts...>=4]).
    """
    assert sum(w for _, _, w, _ in domains_config) == 2000, "Domain counts must sum to 2000"
    rng = random.Random(seed)
    letters = ["A", "B", "C", "D"]

    exam_data = {}
    all_stems = set()
    ans_dist = [0, 0, 0, 0]

    for d_idx, (dkey, dname, target_count, clusters) in enumerate(domains_config, start=1):
        # Flatten candidate generation tuples: (cluster_name, item, peers, arch_idx, ind_idx)
        candidates = []
        for cname, items in clusters:
            assert len(items) >= 4, f"Cluster '{cname}' must have >=4 confusable items"
            for i, item in enumerate(items):
                others = [x for j, x in enumerate(items) if j != i]
                for arch_idx in range(len(QUESTION_ARCHETYPES)):
                    for ind_idx in range(len(INDUSTRIES)):
                        candidates.append((cname, item, others, arch_idx, ind_idx))

        q_list = []
        q_num = 0
        pass_num = 0

        while len(q_list) < target_count and pass_num < 4:
            pass_num += 1
            rng.shuffle(candidates)
            for cname, item, others, arch_idx, ind_idx in candidates:
                if len(q_list) >= target_count:
                    break
                peers = rng.sample(others, 3)
                ind_name, ind_req = INDUSTRIES[ind_idx]
                stem, explanation = QUESTION_ARCHETYPES[arch_idx](ind_name, ind_req, item, peers)

                if stem in all_stems:
                    continue

                # Build 4 highly confusable options from the EXACT same cluster
                raw_opts = [(True, item["option"])] + [(False, p["option"]) for p in peers]
                # Ensure 4 distinct option texts
                if len({o for _, o in raw_opts}) < 4:
                    continue

                for _, otext in raw_opts:
                    validate_no_silly_text(otext)

                rng.shuffle(raw_opts)
                ans_idx = next(idx for idx, (is_ans, _) in enumerate(raw_opts) if is_ans)
                ans_dist[ans_idx] += 1
                all_stems.add(stem)
                q_num += 1

                q_list.append({
                    "id": f"{track_prefix}-D{d_idx}-{q_num:04d}",
                    "domain_key": dkey,
                    "domain": dname,
                    "sub_topic": f"{cname} · {item['name']}",
                    "question_kr": stem,
                    "options": [f"{letters[i]}. {txt}" for i, (_, txt) in enumerate(raw_opts)],
                    "answer_index": ans_idx,
                    "answer_letter": letters[ans_idx],
                    "explanation": explanation,
                    "key_concept": item["name"],
                })

        assert len(q_list) == target_count, f"{track_prefix} {dkey}: generated {len(q_list)} < {target_count}"
        exam_data[dkey] = q_list

    assert len(all_stems) == 2000, f"Expected 2000 unique stems, got {len(all_stems)}"
    return exam_data, ans_dist


def save_track_cbt(track_root, exam_data, track_label, ver="20261202_1820"):
    q_dir = os.path.join(track_root, "questions")
    cbt_dir = os.path.join(track_root, "cbt-app")
    os.makedirs(q_dir, exist_ok=True)
    os.makedirs(cbt_dir, exist_ok=True)

    for dkey, q_list in exam_data.items():
        with open(os.path.join(q_dir, f"{dkey}.json"), "w", encoding="utf-8") as f:
            json.dump(q_list, f, ensure_ascii=False, indent=2)

    out_js = os.path.join(cbt_dir, "questions-data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write(f"// Auto-generated 2,000-question high-difficulty CBT bank for {track_label}\n")
        f.write("window.EXAM_DATA = ")
        json.dump(exam_data, f, ensure_ascii=False)
        f.write(";\n")

    size_mb = os.path.getsize(out_js) / (1024 * 1024)
    assert size_mb < 20.0, f"Bundle too large for Cloudflare Pages: {size_mb:.2f} MB"

    # Update UI counts & cache-busters in track index.html and cbt-app/index.html
    for rel in ["index.html", os.path.join("cbt-app", "index.html")]:
        p = os.path.join(track_root, rel)
        if not os.path.exists(p):
            continue
        txt = open(p, encoding="utf-8").read()
        txt = re.sub(r"(?:100|120|150|200)문항", "2,000문항", txt)
        txt = re.sub(r"\((?:25|30|50)문항 풀\)", "(고난도 심화 풀)", txt)
        txt = re.sub(r"(\?v=)[0-9_]+", rf"\g<1>{ver}", txt)
        with open(p, "w", encoding="utf-8") as f:
            f.write(txt)

    print(f"OK {track_label}: 2,000 unique high-difficulty questions saved ({size_mb:.2f} MB)")
