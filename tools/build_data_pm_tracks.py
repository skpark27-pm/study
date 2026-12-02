#!/usr/bin/env python3
"""
Build Data, Analytics & Product Management category tracks (3 tracks, 2,000 Qs each = 6,000 Qs):
  1. /sqld-adsp   (SQLD & ADsP 2024-2026 개편 통합)
  2. /databricks  (Databricks Data Engineer Associate/Pro 2025-2026)
  3. /pmp         (PMI PMP 2026 ECO & PMBOK 8th / Agile)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portal_factory import build_complete_track

# ==============================================================================
# 1. SQLD & ADsP (2024-2026 개편)
# ==============================================================================
SQLD_ADSP_CFG = {
    "slug": "sqld-adsp",
    "prefix": "SQLD",
    "title": "SQLD & ADsP 데이터 분석 · SQL 통합",
    "short_title": "SQLD & ADsP",
    "subtitle": "2024–2026 100% 객관식 개편 반영 · 정규화(1NF~BCNF) · 윈도우/그룹함수/JOIN · CRISP-DM · 통계검정(p-value) · 앙상블/ROC-AUC 심층 교재 & 2,000문항 CBT",
    "badge_text": "K-DATA · SQLD & ADSP",
    "accent": "#0891b2",
    "accent_dark": "#0e7490",
    "accent_light": "#ecfeff",
    "grad_end": "#164e63",
    "passing_pct": 60,
    "passing_label": "총점 60점 이상 (과목별 40% 과락)",
    "official_count": 50,
    "official_min": 90,
    "glossary_placeholder": "키워드 검색 (예: BCNF, 식별자, RANK, ROWS vs RANGE, ROLLUP, NOT IN NULL, CRISP-DM, p-value, ROC-AUC, Bagging)...",
    "seed": 20261231,
    "svgs": [
        (
            "01_sqld_modeling_sql.svg",
            "SQLD 데이터 모델링 (1NF~BCNF) & SQL 고급 활용 핵심",
            "식별/비식별 관계 · JOIN/서브쿼리 함정 · 윈도우 함수(ROWS vs RANGE) · 그룹함수",
            [
                ("1. 데이터 모델링", "SQLD 1과목 (20%)", [
                    ("1NF → 2NF → 3NF → BCNF", "원자값→부분종속→이행종속→결정자=후보키"),
                    ("식별 vs 비식별 관계", "부모PK가 자식PK(실선) vs 일반FK(점선)"),
                    ("본질 vs 인조식별자", "자연 업무키 vs 일련번호(PK단순·중복주의)"),
                    ("정규화 vs 반정규화", "입력/수정 성능↑ vs 조회 성능↑(중복허용)"),
                ]),
                ("2. SQL 기본 & 조인", "SQLD 2과목 핵심", [
                    ("WHERE vs HAVING", "그룹 전 개별행 필터 vs 그룹 후 집계 필터"),
                    ("ON vs WHERE (OUTER)", "WHERE 조건 추가 시 INNER JOIN으로 변질"),
                    ("IN vs EXISTS (NULL)", "NOT IN + NULL = 결과 0건 vs NOT EXISTS 안전"),
                    ("DELETE / TRUNCATE / DROP", "DML 롤백가능 / DDL 전체삭제 / 구조삭제"),
                ]),
                ("3. 고급 SQL 활용", "고득점 변별력", [
                    ("RANK / DENSE / ROW_NUM", "1,1,3 vs 1,1,2 vs 1,2,3 동점 처리 차이"),
                    ("ROWS vs RANGE 프레임", "물리적 행 개수 vs 논리적 동일값 범위"),
                    ("ROLLUP / CUBE / SETS", "계층소계(순서중요) vs 모든조합 vs 지정그룹"),
                    ("NL / Sort Merge / Hash", "소량인덱스 / 비등가정렬 / 대량등가해시"),
                ]),
            ],
        ),
        (
            "02_adsp_analytics_ml.svg",
            "ADsP 데이터 분석 기획 (CRISP-DM) & 통계·머신러닝 모델링",
            "가설검정(제1종/제2종 오류·p-value) · 과적합·규제 · Bagging vs Boosting · ROC-AUC",
            [
                ("1. 분석 기획", "ADsP 1·2과목 (40%)", [
                    ("CRISP-DM 6단계", "업무→데이터이해→준비→모델링→평가→전개"),
                    ("Top-down vs Bottom-up", "문제정의 기반 하향식 vs 데이터 탐색 상향식"),
                    ("분석 과제 4유형", "최적화 / 솔루션 / 통찰 / 발견"),
                    ("DIKW 피라미드", "Data → Information → Knowledge → Wisdom"),
                ]),
                ("2. 통계 & 가설검정", "ADsP 3과목 기초", [
                    ("제1종 오류(α) vs 제2종(β)", "참인 H0 기각(유의수준) vs 거짓 H0 채택"),
                    ("p-value < α 기각", "귀무가설(H0) 기각 및 대립가설 채택"),
                    ("결측·이상값 처리", "단순대치·다중대치 / IQR(1.5배)·Z-score"),
                    ("다중공선성 (VIF > 10)", "독립변수 간 강한 상관 → 변수제거·PCA·Ridge"),
                ]),
                ("3. 머신러닝 & 평가", "ADsP 3과목 핵심", [
                    ("Bagging vs Boosting", "병렬·분산↓(RF) vs 순차·편향↓(XGBoost)"),
                    ("Overfitting 방지", "L1(Lasso)·L2(Ridge)·교차검증·가지치기"),
                    ("Precision vs Recall", "예측양성 중 실제(오탐↓) vs 실제양성 탐지(미탐↓)"),
                    ("ROC-AUC (임계값 무관)", "FPR 대비 TPR 곡선 아래 면적(1에 가까울수록↑)"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "📐", "D1: 데이터 모델링 · 정규화", 20, 400, "Domain 1: 데이터 모델링 및 정규화 (1NF~BCNF)", [
            ("정규화, 식별/비식별 관계 및 반정규화 트레이드오프", [
                {
                    "name": "정규화 단계 구분 (1NF vs 2NF vs 3NF vs BCNF)",
                    "option": "복합 PK의 일부에만 종속되는 부분 함수 종속 제거는 제2정규형(2NF), 일반 속성 간 이행 함수 종속(A→B→C) 제거는 제3정규형(3NF), 모든 결정자가 후보키가 되도록 분해하는 것은 BCNF로 적용한다",
                    "best_for": "삽입·갱신·삭제 이상(Anomaly)을 제거하면서 데이터 중복 없는 논리 데이터 모델 완성",
                    "constraint": "2NF 위반은 반드시 복합 기본키(2개 이상 컬럼 PK)가 존재할 때만 발생함을 정확히 판별",
                    "limit": "3NF까지 완료해도 후보키가 아닌 일반 속성이 복합키의 일부를 결정하는 경우(BCNF 위반) 여전히 갱신 이상이 남음",
                    "diff": "시험 최빈출 1NF~BCNF의 함수 종속성 제거 기준을 정확히 구분합니다.",
                },
                {
                    "name": "식별자 관계(Identifying) vs 비식별자 관계(Non-Identifying)",
                    "option": "부모 PK가 자식 PK의 일부로 상속되어 강한 생명주기를 공유하면 식별자 관계(실선), 자식 테이블의 일반 FK 속성으로 참조해 PK 비대화를 막으려면 비식별자 관계(점선)로 설계한다",
                    "best_for": "계층이 깊은 테이블에서 PK 컬럼이 5~6개로 비대해져 SQL 조인 조건이 복잡해지는 문제 방지(비식별자) vs 조인 최소화(식별자)",
                    "constraint": "식별자 관계는 부모 없이 자식 생성 불가(강한 연결), 비식별자는 독립 생명주기·유연한 변경에 유리",
                    "limit": "모든 관계를 식별자 관계로만 연결하면 하위 엔터티로 갈수록 복합 PK가 기하급수적으로 늘어나 개발 생산성과 인덱스 효율이 급락함",
                    "diff": "실선(식별자)과 점선(비식별자)의 PK 상속 구조와 SQL 조인 복잡도 트레이드오프를 정확히 구분합니다.",
                },
                {
                    "name": "본질식별자 vs 인조식별자(Surrogate Key)",
                    "option": "복잡한 복합 본질식별자 대신 단일 일련번호 인조식별자(Surrogate Key)를 도입해 조인을 단순화하되, 업무상 중복 데이터 입력을 막기 위해 본질 속성에 별도 UNIQUE 인덱스를 병행한다",
                    "best_for": "복합키 조인 성능 개선과 외부 키 변경(예: 사번·부서코드 변경)에 따른 연쇄 업데이트 차단",
                    "constraint": "인조식별자만 두면 동일 업무 데이터가 서로 다른 시퀀스 번호로 중복 적재되는 결함 예방",
                    "limit": "인조식별자를 UNIQUE 제약 없이 단독 도입하면 데이터 중복 발생과 추가 인덱스 저장 공간 오버헤드가 발생함",
                    "diff": "인조식별자의 장점(PK 단순화)과 치명적 단점(중복 허용 위험)을 정확히 이해하고 보완합니다.",
                },
                {
                    "name": "정규화 vs 반정규화(Denormalization)",
                    "option": "먼저 철저한 정규화로 데이터 무결성과 입력/수정/삭제 성능을 확보한 뒤, 인덱스 튜닝·뷰·클러스터링으로도 해결되지 않는 대량 조회 병목에 한해 최후 수단으로 반정규화를 적용한다",
                    "best_for": "조인이 과도하게 발생하는 집계/대시보드 조회 성능 개선과 데이터 정합성 유지의 균형",
                    "constraint": "반정규화 도입 시 파생 컬럼 동기화(트리거·배치) 비용과 무결성 훼손 리스크 사전 검토",
                    "limit": "정규화를 건너뛰고 성급하게 반정규화를 남발하면 갱신 이상(Update Anomaly)과 데이터 불일치 장애가 빈발함",
                    "diff": "정규화(CUD 성능·무결성↑)와 반정규화(Read 성능↑·정합성 비용↑)의 적용 순서와 트레이드오프를 명확히 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "💻", "D2: SQL 기본 · 조인 · 서브쿼리", 30, 600, "Domain 2: SQL 기본, OUTER JOIN, 서브쿼리 및 DDL/DML/TCL", [
            ("SQL 조인, NULL 함정, 집합연산 및 명령어 구분", [
                {
                    "name": "OUTER JOIN의 `ON` 절 조건 vs `WHERE` 절 조건",
                    "option": "`LEFT OUTER JOIN`에서 오른쪽 테이블 필터 조건을 `ON` 절에 두면 기준(왼쪽) 테이블의 모든 행을 유지하고, `WHERE` 절에 두면 NULL 행이 제거되어 사실상 `INNER JOIN`과 동일하게 동작함을 구분한다",
                    "best_for": "주문 이력이 없는 회원까지 포함해 조회해야 하는 리포트에서 누락 버그 원천 차단",
                    "constraint": "`LEFT JOIN` 후 오른쪽 컬럼에 `WHERE B.status = 'PAID'`를 걸면 미매칭 NULL 행이 전부 탈락함",
                    "limit": "OUTER JOIN 결과를 기대하며 `WHERE` 절에 피조인 테이블 비-NULL 조건을 작성하면 의도치 않게 INNER JOIN 결과가 반환됨",
                    "diff": "SQLD 2과목과 실무 SQL에서 가장 빈번하게 틀리는 `ON` vs `WHERE` 필터링 시점 차이를 정확히 적용합니다.",
                },
                {
                    "name": "`NOT IN` + NULL 함정 vs `NOT EXISTS`",
                    "option": "서브쿼리 결과에 `NULL`이 포함될 가능성이 있을 때 `NOT IN` 대신 `NOT EXISTS`를 사용해 전체 조회 결과가 0건(UNKNOWN)으로 증발하는 치명적 SQL 함정을 방지한다",
                    "best_for": "NULL 허용 컬럼을 대상으로 차집합(미구매 고객, 미배정 사원)을 안전하고 정확하게 추출",
                    "constraint": "`x NOT IN (1, 2, NULL)`은 `x != 1 AND x != 2 AND x != NULL(UNKNOWN)`으로 평가되어 항상 FALSE/UNKNOWN 반환",
                    "limit": "`NOT IN` 서브쿼리에서 `WHERE col IS NOT NULL`을 누락하면 단 1건의 NULL 때문에 전체 쿼리 결과가 0건이 됨",
                    "diff": "3치 논리(TRUE/FALSE/UNKNOWN) 기반 `NOT IN`의 함정을 회피하는 세미조인(`NOT EXISTS`) 정석입니다.",
                },
                {
                    "name": "`UNION` vs `UNION ALL` & `WHERE` vs `HAVING`",
                    "option": "중복 제거가 불필요한 합집합은 정렬(Sort) 부하가 없는 `UNION ALL`을 선택하고, 그룹화 전 행 필터링은 `WHERE`에 먼저 적용해 집계 대상을 줄인 뒤 그룹 조건만 `HAVING`에 작성한다",
                    "best_for": "대용량 테이블 합집합·집계 쿼리에서 불필요한 Sort/Hash 중복 제거 연산과 메모리 부하 최소화",
                    "constraint": "`WHERE` 절에는 집계함수(`SUM`/`COUNT`)를 직접 쓸 수 없으며 `HAVING` 절에서만 사용 가능",
                    "limit": "`UNION`은 암묵적 `DISTINCT` 정렬을 유발해 대용량에서 성능을 급격히 저하시키며, 개별 행 조건을 `HAVING`에 두면 불필요한 행까지 전부 그룹화함",
                    "diff": "SQL 실행 순서(`FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY`)에 따른 성능 최적화 원칙입니다.",
                },
                {
                    "name": "`DELETE` vs `TRUNCATE` vs `DROP` & 조인 수행원리 (NL/Merge/Hash)",
                    "option": "트랜잭션 롤백이 필요한 조건부 삭제는 `DELETE`(DML), 구조 유지 고속 전체 삭제는 `TRUNCATE`(DDL·롤백 불가)를 구분하며, 대량 등가(`=`) 조인에는 Hash Join, 소량 인덱스 OLTP에는 NL Join을 매칭한다",
                    "best_for": "DDL 자동 커밋(Auto-Commit) 사고 방지 및 데이터 분포·인덱스 유무에 따른 옵티마이저 조인 전략 이해",
                    "constraint": "Hash Join은 등가(`=`) 조인에서만 가능하며 작은 테이블을 Build Input으로 메모리에 해시 테이블 생성",
                    "limit": "`TRUNCATE`는 DDL이므로 실행 즉시 커밋되어 `ROLLBACK`으로 복구할 수 없으며, Hash Join은 부등호(`<`, `>`, `BETWEEN`) 비등가 조인에 사용할 수 없음",
                    "diff": "DML/DDL 트랜잭션 특성과 3대 조인 수행원리(NL/Sort Merge/Hash)의 제약 조건을 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "📊", "D3: 윈도우 함수 · 그룹함수 · 계층질의", 20, 400, "Domain 3: SQL 고급 활용 (윈도우 함수, ROLLUP/CUBE, 계층형 질의)", [
            ("윈도우 함수, 그룹함수 및 계층형 질의 정밀 구분", [
                {
                    "name": "`RANK()` vs `DENSE_RANK()` vs `ROW_NUMBER()`",
                    "option": "동점자(100, 100, 90)에 대해 다음 순위를 건너뛰면(1, 1, 3) `RANK()`, 건너뛰지 않으면(1, 1, 2) `DENSE_RANK()`, 동점도 고유 순번(1, 2, 3)을 매기려면 `ROW_NUMBER()`를 사용한다",
                    "best_for": "비즈니스 요구사항(공동 1등 다음 3등 vs 2등 vs 페이징 고유 순번)에 맞는 정확한 순위 산출",
                    "constraint": "`PARTITION BY`로 부서/카테고리별 그룹 내 독립 순위 계산",
                    "limit": "Top-N 추출 시 동점자를 모두 포함해야 하는데 `ROW_NUMBER()`를 쓰면 임의의 동점자가 누락됨",
                    "diff": "3대 순위 윈도우 함수의 동점(Tie) 처리 결과 차이를 정확히 구분합니다.",
                },
                {
                    "name": "윈도우 프레임 `ROWS` vs `RANGE`",
                    "option": "물리적 행 개수 기준 이동평균(직전 2행~현재행)은 `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`, 정렬 키의 동일한 값(동일 일자/동일 금액) 전체를 함께 묶으려면 `RANGE`를 지정한다",
                    "best_for": "동일한 날짜나 동일 급여가 여러 행 존재할 때 누적합(Running Total)이 의도치 않게 한꺼번에 합산되는 현상 제어",
                    "constraint": "`ORDER BY`가 포함된 윈도우 함수의 기본 프레임은 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`임",
                    "limit": "기본값 `RANGE`를 인지하지 못하고 중복 날짜 테이블에서 누적합을 구하면 같은 날짜의 모든 행이 동일한 합계로 묶여 출력됨",
                    "diff": "물리적 행 단위(`ROWS`)와 논리적 값 범위(`RANGE`)의 미묘한 결과 차이를 정확히 제어합니다.",
                },
                {
                    "name": "`ROLLUP` vs `CUBE` vs `GROUPING SETS`",
                    "option": "인수 순서에 따른 계층적 소계`(A,B),(A),()`는 `ROLLUP(A,B)`, 가능한 모든 다차원 조합`(A,B),(A),(B),()`은 `CUBE(A,B)`, 원하는 특정 그룹 조합만 선택 집계할 때는 `GROUPING SETS`를 쓴다",
                    "best_for": "연도→분기→월 같은 계층 소계(ROLLUP)와 교차표 다차원 집계(CUBE), 불필요한 조합 제거(GROUPING SETS) 최적화",
                    "constraint": "`GROUPING(col)` 함수로 소계 행의 NULL(1 반환)과 원본 데이터의 실제 NULL(0 반환)을 명확히 구분",
                    "limit": "`ROLLUP(A, B)`와 `ROLLUP(B, A)`는 완전히 다른 소계 결과를 생성하며, `CUBE`는 컬럼 수가 늘어나면 $2^n$으로 조합이 폭발함",
                    "diff": "3대 그룹함수의 생성 조합 수와 인수 순서 민감도를 정확히 구분합니다.",
                },
                {
                    "name": "계층형 질의 (`PRIOR 자식 = 부모` 순방향 vs 역방향)",
                    "option": "조직도 루트(CEO)에서 하위 부서로 내려가는 순방향(Top-Down) 전개는 `CONNECT BY PRIOR 자식ID = 부모ID`, 특정 말단에서 상위 루트로 올라가는 역방향(Bottom-Up)은 `PRIOR 부모ID = 자식ID`로 작성한다",
                    "best_for": "Oracle 계층형 질의(`START WITH`, `CONNECT BY`, `LEVEL`, `SYS_CONNECT_BY_PATH`)와 표준 SQL 재귀 CTE(`WITH RECURSIVE`) 정확 구현",
                    "constraint": "동일 부모 아래 형제 노드 정렬 시 `ORDER BY`가 아닌 `ORDER SIBLINGS BY`를 사용해야 계층 구조가 깨지지 않음",
                    "limit": "계층형 질의에서 일반 `ORDER BY`를 쓰면 트리 계층 순서가 완전히 무너짐",
                    "diff": "`PRIOR` 키워드 위치에 따른 탐색 방향과 `ORDER SIBLINGS BY`의 역할을 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain4", "📈", "D4: ADsP 기획 · 통계 · 머신러닝", 30, 600, "Domain 4: ADsP 분석 기획(CRISP-DM), 통계 검정 및 머신러닝 평가", [
            ("CRISP-DM, 가설검정(p-value), 과적합 및 앙상블/ROC-AUC", [
                {
                    "name": "제1종 오류(α) vs 제2종 오류(β) & `p-value` 판정",
                    "option": "실제로 참인 귀무가설($H_0$)을 잘못 기각하는 제1종 오류(유의수준 $\\alpha$)와 거짓인 $H_0$를 기각하지 못하는 제2종 오류($\\beta$)를 구분하고, `p-value < α`일 때 귀무가설을 기각한다",
                    "best_for": "A/B 테스트·의료 진단·품질 검정에서 통계적 유의성을 정확히 판정하고 오탐($\\alpha$)/미탐($\\beta$) 트레이드오프 관리",
                    "constraint": "검정력(Power)은 $1 - \\beta$이며, 표본 크기를 고정한 상태에서 $\\alpha$를 낮추면 $\\beta$가 증가하는 상충 관계 존재",
                    "limit": "`p-value`를 '귀무가설이 참일 확률'로 오해하거나 `p-value > α`인데 귀무가설을 기각하는 통계적 오류 범하기 쉬움",
                    "diff": "통계 검정의 핵심인 $\\alpha$/$\\beta$/검정력/$p$-value 해석 원칙을 정확히 적용합니다.",
                },
                {
                    "name": "Bagging (Random Forest) vs Boosting (GBM / XGBoost)",
                    "option": "부트스트랩 복원추출로 다수 트리를 병렬 학습해 분산(Variance)을 낮추는 것은 Bagging(Random Forest), 이전 모델의 오분류에 가중치를 두어 순차 학습해 편향(Bias)을 줄이는 것은 Boosting(XGBoost/LightGBM)이다",
                    "best_for": "고분산 과적합 완화(Bagging) vs 높은 예측 정확도 극대화(Boosting)를 위한 최적 앙상블 기법 선택",
                    "constraint": "Boosting은 순차 학습 특성상 과적합·이상치에 민감하므로 학습률(Learning Rate)과 조기 종료(Early Stopping) 튜닝 필수",
                    "limit": "Bagging과 Boosting의 병렬/순차 구조와 편향/분산 감소 목표를 혼동하면 하이퍼파라미터 튜닝 방향이 반대가 됨",
                    "diff": "앙상블 양대 축(Bagging=병렬·분산↓ vs Boosting=순차·편향↓)의 원리를 명확히 구분합니다.",
                },
                {
                    "name": "분류 평가 지표 (Precision vs Recall vs F1 vs ROC-AUC)",
                    "option": "스팸 필터처럼 정상 메일 오탐(FP)을 줄여야 하면 Precision, 암 진단·사기 탐지처럼 실제 양성 미탐(FN)을 줄여야 하면 Recall을 우선하며, 분류 임계값과 무관한 종합 판별력은 ROC-AUC로 평가한다",
                    "best_for": "불균형 데이터셋(사기 거래 0.1%)에서 정확도(Accuracy)의 착시를 피하고 비즈니스 손실에 맞는 분류 모델 선정",
                    "constraint": "ROC 곡선은 X축 FPR($1-$특이도), Y축 TPR(민감도/재현율)이며 AUC가 0.5면 랜덤 추측, 1.0에 가까울수록 우수",
                    "limit": "양성 비율이 1%인 불균형 데이터에서 모두 음성으로 예측해도 Accuracy가 99%가 나오므로 Accuracy 단독 평가는 치명적 오류임",
                    "diff": "비즈니스 오류 비용에 따른 Precision/Recall 선택과 임계값 독립 지표(ROC-AUC)를 정확히 구분합니다.",
                },
                {
                    "name": "CRISP-DM 6단계 & 과적합(Overfitting) 규제 (L1/L2)",
                    "option": "업무이해→데이터이해→데이터준비→모델링→평가→전개의 순환형 CRISP-DM 방법론을 따르고, 모델 과적합(Low Bias, High Variance) 시 L1(Lasso·변수선택)/L2(Ridge·가중치축소) 규제와 교차검증을 적용한다",
                    "best_for": "비즈니스 목적과 괴리된 분석 프로젝트 실패를 막고(CRISP-DM) 테스트 데이터 일반화 성능을 극대화",
                    "constraint": "다중공선성(VIF > 10) 발생 시 변수 제거·PCA·Ridge 회귀로 회귀계수 불안정성 해소",
                    "limit": "훈련 데이터 정확도만 99.9%로 높이고 검증/테스트 오차가 급증하는 과적합을 방치하면 실전 배포 시 예측력이 붕괴함",
                    "diff": "분석 기획 표준(CRISP-DM)과 모델 일반화 핵심(Bias-Variance Trade-off·L1/L2 규제)을 체계적으로 연결합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# SQLD & ADsP 데이터 분석 · SQL 통합 학습 가이드

> **2024–2026년 K-DATA 최신 개편(100% 객관식 50문항)** 기준을 완벽 반영한 **SQLD(SQL 개발자) + ADsP(데이터분석 준전문가)** 통합 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![SQLD Modeling & SQL](images/01_sqld_modeling_sql.svg)

## 1. 2024–2026 시험 개편 핵심 요약

| 구분 | SQLD (SQL 개발자) | ADsP (데이터분석 준전문가) |
| :--- | :--- | :--- |
| **출제 형식** | **100% 객관식 50문항** (주관식 폐지) · 90분 | **100% 객관식 50문항** (주관식 폐지) · 90분 |
| **합격 기준** | 총점 60점 이상 + 과목별 40% 미만 과락 | 총점 60점 이상 + 과목별 40% 미만 과락 |
| **과목 비중** | 1과목 모델링(20%) · 2과목 SQL 기본/활용(80%) | 1과목 이해(20%) · 2과목 기획(20%) · 3과목 분석(60%) |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: 데이터 모델링 & 정규화 (20%)** — 1NF~BCNF, 식별/비식별 관계, 본질/인조식별자, 반정규화
2. **D2: SQL 기본 · 조인 · 서브쿼리 (30%)** — OUTER JOIN `ON` vs `WHERE`, `NOT IN` + NULL 함정, `UNION ALL`, `DELETE/TRUNCATE/DROP`
3. **D3: 윈도우 함수 · 그룹함수 · 계층질의 (20%)** — `RANK/DENSE_RANK/ROW_NUMBER`, `ROWS` vs `RANGE`, `ROLLUP/CUBE/GROUPING SETS`, `CONNECT BY PRIOR`
4. **D4: ADsP 기획 · 통계 · 머신러닝 (30%)** — CRISP-DM 6단계, 제1종/제2종 오류·`p-value`, Bagging vs Boosting, Precision/Recall/ROC-AUC
""",
    "domain_mds": {
        "domain1": """# Domain 1: 데이터 모델링 및 정규화 (20%)

- **1NF**: 원자값 / **2NF**: 복합 PK의 부분 함수 종속 제거 / **3NF**: 일반 속성 간 이행 함수 종속(`A→B→C`) 제거 / **BCNF**: 모든 결정자가 후보키.
- **식별자 관계(실선)**: 부모 PK가 자식 PK의 일부(강한 연결, PK 비대화 주의) vs **비식별자 관계(점선)**: 자식 일반 FK(유연성↑).
- **인조식별자(Surrogate Key)**: 복합키 조인 단순화 장점이 있으나 본질 속성 중복 방지를 위해 `UNIQUE` 제약 병행 필요.
""",
        "domain2": """# Domain 2: SQL 기본, 조인 및 서브쿼리 (30%)

- **OUTER JOIN 함정**: `LEFT JOIN ... ON ... AND B.col = 1`은 왼쪽 행 유지 / `WHERE B.col = 1`은 미매칭 NULL 행을 제거해 `INNER JOIN`화됨.
- **`NOT IN` + NULL 함정**: 서브쿼리에 `NULL`이 1건이라도 있으면 결과 **0건** → `NOT EXISTS` 사용!
- **`DELETE` vs `TRUNCATE` vs `DROP`**: `DELETE`(DML, 롤백 가능) / `TRUNCATE`(DDL, 전체 삭제, 롤백 불가) / `DROP`(DDL, 구조까지 삭제).
""",
        "domain3": """# Domain 3: 윈도우 함수, 그룹함수 및 계층형 질의 (20%)

- **동점 순위(100, 100, 90)**: `RANK()` = `1, 1, 3` / `DENSE_RANK()` = `1, 1, 2` / `ROW_NUMBER()` = `1, 2, 3`.
- **`ROWS` vs `RANGE`**: `ROWS`는 물리적 행 수, `RANGE`는 `ORDER BY` 동일 값 묶음(기본값).
- **`ROLLUP(A,B)`**: `(A,B), (A), ()` (인수 순서 중요) / **`CUBE(A,B)`**: `(A,B), (A), (B), ()` / **`GROUPING SETS(A,B)`**: `(A), (B)`.
""",
        "domain4": """# Domain 4: ADsP 분석 기획, 통계 및 머신러닝 (30%)

![ADsP Analytics & ML](images/02_adsp_analytics_ml.svg)

- **가설검정**: 제1종 오류($\\alpha$, 참인 $H_0$ 기각) vs 제2종 오류($\\beta$, 거짓인 $H_0$ 채택, 검정력 $1-\\beta$). **`p-value < α`이면 $H_0$ 기각**.
- **앙상블**: **Bagging(Random Forest)** = 병렬·분산↓ vs **Boosting(GBM/XGBoost)** = 순차·오분류 가중·편향↓.
- **불균형 분류**: Accuracy 착시 배제 → 오탐 중요 시 **Precision**, 미탐 중요 시 **Recall**, 임계값 독립 종합 평가는 **ROC-AUC**.
""",
    },
    "glossary_md": """# 📖 SQLD & ADsP 대백과 용어사전

### BCNF (Boyce-Codd Normal Form)
제3정규형(3NF)을 만족하면서 테이블 내 모든 결정자(Determinant)가 후보키(Candidate Key)가 되도록 분해하는 강화된 정규형입니다.

### `NOT IN` + NULL 함정
SQL의 3치 논리상 `x NOT IN (1, NULL)`은 `x != 1 AND x != NULL(UNKNOWN)`이 되어 모든 행이 탈락(0건)하므로 `NOT EXISTS`가 안전합니다.

### `ROWS` vs `RANGE` (Window Frame)
윈도우 함수에서 `ROWS`는 물리적 행 개수를 기준으로 프레임을 지정하고, `RANGE`는 `ORDER BY` 컬럼의 논리적 값 범위(동일 값 묶음)를 기준으로 합니다.

### 제1종 오류($\\alpha$) vs 제2종 오류($\\beta$)
제1종 오류는 참인 귀무가설을 기각하는 오류(유의수준 $\\alpha$), 제2종 오류는 거짓인 귀무가설을 채택하는 오류($1-\\beta$ = 검정력)입니다.

### Bagging vs Boosting
Bagging(Random Forest)은 복원추출 병렬 학습으로 분산(Variance)을 줄이고, Boosting(XGBoost/LightGBM)은 오분류 가중 순차 학습으로 편향(Bias)을 줄입니다.
""",
}

# ==============================================================================
# 2. Databricks Certified Data Engineer (2025-2026)
# ==============================================================================
DATABRICKS_CFG = {
    "slug": "databricks",
    "prefix": "DBX",
    "title": "Databricks Data Engineer (Associate · Pro)",
    "short_title": "Databricks Data Engineer",
    "subtitle": "2025–2026 최신 Lakeflow · Delta Lake(Liquid Clustering/Deletion Vectors) · Auto Loader · Unity Catalog(ABAC) · DABs 심층 교재 & 2,000문항 CBT",
    "badge_text": "DATABRICKS · LAKEHOUSE 2026",
    "accent": "#e11d48",
    "accent_dark": "#be123c",
    "accent_light": "#fff1f2",
    "grad_end": "#881337",
    "passing_pct": 70,
    "passing_label": "70% 이상 합격 기준",
    "official_count": 45,
    "official_min": 90,
    "glossary_placeholder": "키워드 검색 (예: Liquid Clustering, Deletion Vectors, Auto Loader, Unity Catalog, ABAC, Lakeflow, DABs, Photon, VACUUM)...",
    "seed": 20261232,
    "svgs": [
        (
            "01_dbx_medallion_delta.svg",
            "Databricks Medallion Lakehouse & Delta Lake Internals (2026)",
            "Auto Loader → Bronze/Silver/Gold · Liquid Clustering · Deletion Vectors · Photon",
            [
                ("1. Ingestion", "INCREMENTAL LOAD", [
                    ("Auto Loader (cloudFiles)", "수백만 파일 스트리밍·스키마 진화"),
                    ("COPY INTO", "소규모 배치·일회성 멱등 SQL 적재"),
                    ("availableNow=True", "마이크로배치 분할 처리 후 자동 종료"),
                    ("Bronze Layer", "원본 Append-only·재처리 원천 보존"),
                ]),
                ("2. Delta Lake 3.x", "ACID & OPTIMIZE", [
                    ("Liquid Clustering", "CLUSTER BY AUTO·재작성 없는 증분 클러스터"),
                    ("Deletion Vectors (MoR)", "행 삭제 비트맵 마킹·UPDATE/MERGE 가속"),
                    ("Time Travel vs VACUUM", "기본 7일(168h) 보존·VACUUM 후 복구불가"),
                    ("AUTO CDC (SCD 1/2)", "APPLY CHANGES INTO 이력 자동 관리"),
                ]),
                ("3. Lakeflow & Compute", "ORCHESTRATION", [
                    ("Lakeflow Pipelines", "구 DLT · Streaming Table & Materialized View"),
                    ("Lakeflow Jobs", "구 Workflows · Job Compute 비용 절감"),
                    ("Serverless + Photon", "초단위 즉시 기동·C++ 벡터화 SQL 가속"),
                    ("DABs (Bundles)", "Declarative Automation Bundles CI/CD"),
                ]),
            ],
        ),
        (
            "02_dbx_unity_catalog.svg",
            "Unity Catalog Governance, 3-Level Namespace & ABAC",
            "Account-Level 중앙 거버넌스 · Managed vs External · Lineage · Delta Sharing",
            [
                ("3-Level Namespace", "CATALOG.SCHEMA.TABLE", [
                    ("Account Metastore", "멀티 워크스페이스 통합 중앙 거버넌스"),
                    ("Managed vs External", "DROP 시 파일 동시삭제 vs 메타만 삭제"),
                    ("Column-Level Lineage", "테이블·노트북·대시보드 자동 계보 추적"),
                ]),
                ("Security & Privacy", "FINE-GRAINED", [
                    ("ABAC (Governed Tags)", "pii=true 태그 기반 동적 마스킹 일괄 적용"),
                    ("Row Filter / Col Mask", "사용자 그룹별 행 필터·컬럼 마스킹"),
                    ("Lakehouse Federation", "외부 RDB 데이터 복사 없이 연합 쿼리"),
                ]),
                ("Sharing & FinOps", "ENTERPRISE OPS", [
                    ("Delta Sharing", "벤더·클라우드 무관 개방형 실시간 데이터 공유"),
                    ("System Tables", "빌링·감사·쿼리 이력 SQL 기반 관측성"),
                    ("Expectations (DQ)", "EXPECT / OR DROP / OR FAIL 품질 게이트"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "📥", "D1: 데이터 수집 · 스트리밍 · Medallion", 25, 500, "Domain 1: 데이터 수집(Auto Loader), Structured Streaming 및 Medallion", [
            ("Auto Loader, Structured Streaming 및 Medallion 아키텍처", [
                {
                    "name": "Auto Loader (`cloudFiles`) vs `COPY INTO`",
                    "option": "클라우드 스토리지에 수백만 개 이상 파일이 지속 유입되고 스키마 진화가 필요하면 Auto Loader(`cloudFiles`)를, 수천 개 이하 소규모 일회성·배치 SQL 적재에는 `COPY INTO`를 사용한다",
                    "best_for": "대규모 증분 파일 적재에서 디렉터리 리스팅 병목 제거(파일 알림 모드) 및 자동 스키마 추론/진화",
                    "constraint": "Auto Loader는 체크포인트에 처리 파일 상태를 관리해 정확히 한 번(Exactly-Once) 적재를 보장",
                    "limit": "`COPY INTO`는 매 실행마다 디렉터리 스캔 오버헤드가 커져 수백만 파일 규모에서는 성능과 비용이 급격히 악화됨",
                    "diff": "소규모 SQL 적재(`COPY INTO`)와 대규모 프로덕션 증분 적재(Auto Loader)의 확장성 경계를 정확히 구분합니다.",
                },
                {
                    "name": "Structured Streaming Trigger (`availableNow=True` vs `once=True`)",
                    "option": "상시 클러스터 비용을 아끼면서 가용한 신규 데이터를 여러 마이크로배치로 안전하게 나눠 처리하고 자동 종료하려면 `trigger(availableNow=True)`를 사용한다",
                    "best_for": "실시간 스트리밍의 상태·체크포인트 이점을 유지하면서 배치 스케줄(Job Compute) 수준의 낮은 비용 달성",
                    "constraint": "`maxFilesPerTrigger` 옵션을 준수해 대량 적재 시 OOM(메모리 부족) 장애를 방지",
                    "limit": "deprecated된 `trigger(once=True)`는 모든 미처리 데이터를 단 하나의 거대 배치로 몰아넣어 OOM 장애를 유발할 수 있음",
                    "diff": "상시 실행 스트리밍 대비 클러스터 비용을 대폭 절감하며 `once=True`의 OOM 한계를 완벽히 해결합니다.",
                },
                {
                    "name": "Medallion Architecture (Bronze → Silver → Gold)",
                    "option": "원본 데이터를 최소 변환으로 Append-only 보존하는 Bronze, 중복 제거·정제·SCD 이력 관리하는 Silver, 비즈니스 집계·BI/ML 서빙용 Gold로 3계층을 분리한다",
                    "best_for": "다운스트림 변환 로직 오류가 발생해도 외부 원천 재수집 없이 Bronze에서 언제든 결정론적 재처리 가능",
                    "constraint": "Bronze에 복잡한 조인이나 파괴적 삭제를 넣지 않아 감사 추적성과 재현성 유지",
                    "limit": "원본 적재 시 바로 집계·덮어쓰기하면 비즈니스 로직 변경 시 과거 데이터를 복구할 수 없게 됨",
                    "diff": "데이터 품질을 단계적으로 승격시키며 재처리 복원력과 BI 조회 성능을 동시에 확보합니다.",
                },
                {
                    "name": "Streaming Output Mode (`append` vs `complete` vs `update`)",
                    "option": "비집계 증분 적재나 Watermark 기반 지연 허용 집계는 `append`, 매 배치마다 전체 집계 결과 테이블을 출력할 때는 `complete`, 변경된 집계 행만 내보낼 때는 `update` 모드를 선택한다",
                    "best_for": "스트리밍 집계 파이프라인에서 상태 크기와 출력 시맨틱을 정확히 제어",
                    "constraint": "집계 쿼리에 `append` 모드를 사용하려면 반드시 `withWatermark()`로 지연 한계를 지정해야 함",
                    "limit": "Watermark 없이 스트리밍 집계에 `append` 모드를 지정하면 Spark가 실행 시점 예외를 발생시킴",
                    "diff": "3가지 출력 모드의 집계·Watermark 제약 조건을 정확히 매칭합니다.",
                },
            ]),
        ]),
        ("domain2", "⚡", "D2: Delta Lake · Liquid Clustering · 성능", 25, 500, "Domain 2: Delta Lake 3.x 내부 구조, Liquid Clustering 및 성능 최적화", [
            ("Liquid Clustering, Deletion Vectors, Time Travel 및 Photon", [
                {
                    "name": "Liquid Clustering (`CLUSTER BY` / `CLUSTER BY AUTO`) vs Z-Order vs Partitioning",
                    "option": "신규 Delta 테이블에는 고정 파티셔닝이나 Z-Order 대신 증분 클러스터링과 무재작성 키 변경을 지원하는 Liquid Clustering(`CLUSTER BY AUTO`)을 기본 채택한다",
                    "best_for": "소규모 파일(Small File) 문제와 데이터 스큐를 해결하면서 쿼리 패턴 변화 시 전체 테이블 재작성 없이 클러스터 키 변경",
                    "constraint": "Liquid Clustering은 기존 `PARTITIONED BY` 및 `ZORDER BY`와 동시에 사용할 수 없음",
                    "limit": "고카디널리티 컬럼에 `PARTITIONED BY`를 쓰면 수백만 개의 작은 파일이 생성되어 메타데이터와 읽기 성능이 붕괴하며, Z-Order는 키 변경 시 전체 재작성이 필요함",
                    "diff": "Databricks 2025–2026 표준으로 파티셔닝과 Z-Order의 구조적 한계를 모두 대체하는 차세대 레이아웃 최적화입니다.",
                },
                {
                    "name": "Deletion Vectors (Merge-on-Read) vs Copy-on-Write (CoW)",
                    "option": "잦은 `DELETE`·`UPDATE`·`MERGE`가 발생하는 Delta 테이블에 Deletion Vectors를 활성화해 Parquet 파일 전체를 재작성하지 않고 삭제 행 비트맵만 기록해 쓰기 성능을 극대화한다",
                    "best_for": "GDPR 개인정보 삭제 요청이나 대규모 CDC `MERGE` 작업 시 쓰기 증폭(Write Amplification)과 Job 실행 시간 대폭 단축",
                    "constraint": "누적된 Deletion Vectors는 주기적인 `OPTIMIZE` 또는 `REORG TABLE` 시 물리적 Parquet 파일에 자동 병합 반영",
                    "limit": "기존 Copy-on-Write(CoW)는 1GB Parquet 파일에서 단 1행만 수정해도 파일 전체를 새로 써야 해 막대한 I/O 지연이 발생함",
                    "diff": "CoW의 쓰기 병목을 Merge-on-Read 비트맵 마킹으로 해결하는 현대 Delta Lake 핵심 엔진 기능입니다.",
                },
                {
                    "name": "Time Travel (`VERSION AS OF`) vs `VACUUM` 보존 기간",
                    "option": "실수 `DELETE`/`UPDATE` 복구 시 `RESTORE TABLE ... TO VERSION AS OF N`을 활용하되, `VACUUM`(기본 보존 7일/168시간) 실행 이후에는 보존 기간 이전 버전으로 Time Travel이 불가함을 통제한다",
                    "best_for": "장애 시 즉각적인 테이블 시점 복구(Time Travel)와 장기 미사용 스토리지 비용 절감(`VACUUM`)의 균형 운영",
                    "constraint": "진행 중인 장기 스트리밍 리더 보호를 위해 기본 7일 안전 체크(`retentionDurationCheck`)를 임의로 끄지 않음",
                    "limit": "`VACUUM RETAIN 0 HOURS`를 강제 실행하면 이전 버전 Parquet 파일이 즉시 물리 삭제되어 Time Travel 복구와 동시 읽기 쿼리가 모두 실패함",
                    "diff": "Delta 트랜잭션 로그 보존(기본 30일)과 실제 데이터 파일 보존(`VACUUM` 기본 7일)의 차이를 명확히 관리합니다.",
                },
                {
                    "name": "Photon C++ 엔진 vs Standard Spark JVM & Compute 유형",
                    "option": "프로덕션 배치·SQL 워크로드는 All-Purpose Compute 대신 저렴한 Job Compute 또는 Serverless Compute(Photon 기본 활성)에서 실행하며 Python UDF 대신 내장 Spark SQL/DataFrame 함수를 사용해 Photon 벡터화 가속을 유지한다",
                    "best_for": "C++ 네이티브 벡터화 엔진(Photon)으로 SQL·Delta 조인/집계 속도를 수 배 가속하고 컴퓨팅 비용 절감",
                    "constraint": "All-Purpose 클러스터는 대화형 개발 전용이며 프로덕션 스케줄 Job에 사용하면 DBU 단가가 크게 상승함",
                    "limit": "일반 Python UDF나 RDD API를 호출하면 Photon C++ 가속이 작동하지 않고 느린 JVM/Python 직렬화 경로로 폴백함",
                    "diff": "Compute 티어 선택(All-Purpose vs Job vs Serverless)과 Photon 가속 유지 코딩 원칙을 결합합니다.",
                },
            ]),
        ]),
        ("domain3", "🔄", "D3: Lakeflow 파이프라인 · Jobs · DABs", 25, 500, "Domain 3: Lakeflow Declarative Pipelines, Lakeflow Jobs 및 CI/CD (DABs)", [
            ("Lakeflow 파이프라인, Expectations, AUTO CDC 및 DABs", [
                {
                    "name": "Streaming Table vs Materialized View (Lakeflow Declarative Pipelines)",
                    "option": "Append-only 증분 스트리밍(Bronze/Silver)에는 Streaming Table을, Gold 레이어의 복잡한 집계·조인 증분 재계산에는 Materialized View를 선언해 Lakeflow가 의존성과 실행 계획을 자동 관리하게 한다",
                    "best_for": "체크포인트·재시도·의존성 DAG 코드를 수동 작성하지 않고 선언적 SQL/Python으로 안정적 데이터 파이프라인 구축",
                    "constraint": "Streaming Table은 각 입력 행을 정확히 한 번(Exactly-Once) 증분 처리하며, Materialized View는 변경분 기반 자동 갱신",
                    "limit": "집계·전체 재계산이 필요한 Gold 테이블을 일반 Streaming Table로 만들면 업스트림 `UPDATE`/`DELETE` 반영이 복잡해짐",
                    "diff": "구 DLT에서 진화한 Lakeflow Spark Declarative Pipelines의 2대 핵심 객체 선택 기준입니다.",
                },
                {
                    "name": "Data Quality Expectations (`EXPECT` vs `OR DROP` vs `OR FAIL`)",
                    "option": "모니터링만 할 경미한 규칙은 `EXPECT`(통과+기록), 불량 레코드만 걸러낼 때는 `EXPECT OR DROP`, 치명적 스키마·금액 오류 시 파이프라인을 즉시 멈출 때는 `EXPECT OR FAIL`을 선언한다",
                    "best_for": "데이터 품질 위반 심각도에 따라 경고·격리(Drop)·즉시 중단(Fail)을 파이프라인 코드에 선언적으로 강제",
                    "constraint": "Drop된 레코드의 비율과 원인을 Event Log로 추적해 업스트림 장애를 조기 탐지",
                    "limit": "모든 규칙에 `EXPECT OR FAIL`을 걸면 사소한 1건의 오타 때문에 전사 야간 배치가 매일 중단되며, 반대로 경고만 두면 오염된 데이터가 Gold로 유입됨",
                    "diff": "3단계 품질 게이트 강도를 비즈니스 치명도에 맞춰 정밀 매핑합니다.",
                },
                {
                    "name": "AUTO CDC (`APPLY CHANGES INTO`) SCD Type 1 vs Type 2",
                    "option": "최신 상태만 유지하면 되는 마스터 테이블은 `STORED AS SCD TYPE 1`, 고객 등급·주소 변경 이력을 `__START_AT`/`__END_AT`으로 보존해야 하면 `STORED AS SCD TYPE 2`를 선언한다",
                    "best_for": "순서가 뒤섞여 도착(Out-of-Order)하는 CDC 변경 이벤트를 `SEQUENCE BY` 기준으로 자동 정렬해 정확한 이력 관리",
                    "constraint": "삭제 이벤트 처리(`APPLY AS DELETE WHEN`)와 시퀀스 컬럼 지정으로 정합성 보장",
                    "limit": "SCD Type 1은 이전 속성 값을 덮어쓰므로 과거 특정 시점 기준의 이력 분석(Point-in-Time Reporting)이 불가능함",
                    "diff": "수동 `MERGE INTO` 스크립트 작성 없이 선언적 AUTO CDC로 Type 1/2와 지연 도착 이벤트를 완벽 처리합니다.",
                },
                {
                    "name": "Declarative Automation Bundles (DABs) & Git Folders CI/CD",
                    "option": "Lakeflow Jobs·Pipelines·권한·클러스터 정의를 `databricks.yml` 기반 Declarative Automation Bundles(DABs)로 코드화해 GitHub Actions에서 Dev→Staging→Prod로 자동 검증·배포한다",
                    "best_for": "UI 수동 클릭 배포로 인한 환경 간 설정 불일치 제거 및 IaC 기반 재현 가능한 데이터 엔지니어링 CI/CD",
                    "constraint": "`databricks bundle validate` → `deploy -t prod` 파이프라인으로 배포 전 스키마·권한 사전 검증",
                    "limit": "개발자가 UI에서 직접 프로덕션 Job 설정을 수정하면 Git 이력과 괴리(Drift)가 발생해 장애 시 롤백이 불가능함",
                    "diff": "수동 노트북 복사·UI 클릭 운영을 대체하는 Databricks 공식 엔터프라이즈 CI/CD 표준입니다.",
                },
            ]),
        ]),
        ("domain4", "🛡️", "D4: Unity Catalog · ABAC · 거버넌스", 25, 500, "Domain 4: Unity Catalog, ABAC, Managed/External 및 보안 거버넌스", [
            ("Unity Catalog 3단계 네임스페이스, ABAC 및 데이터 공유", [
                {
                    "name": "Unity Catalog Managed Table vs External Table",
                    "option": "Unity Catalog가 파일 레이아웃·예측 최적화(Predictive Optimization)와 생명주기를 완전 관리하는 Managed Table을 기본으로 쓰되, `DROP TABLE` 시 클라우드 스토리지 원본 파일을 보존해야 하면 External Table(`LOCATION`)을 선택한다",
                    "best_for": "자동 `OPTIMIZE`/`VACUUM` 최적화와 안전한 생명주기 관리(Managed) vs 외부 도구와 공유되는 스토리지 파일 보존(External)",
                    "constraint": "Managed Table을 `DROP TABLE`하면 메타데이터와 실제 클라우드 스토리지 데이터 파일이 모두 삭제(보존 기간 후 영구 삭제)됨",
                    "limit": "External Table은 `DROP TABLE` 시 메타데이터만 제거하고 S3/ADLS 파일은 그대로 남아 스토리지 비용과 PII 잔류 관리가 별도로 필요함",
                    "diff": "스토리지 소유권과 `DROP` 시 파일 삭제 동작의 결정적 차이를 정확히 구분합니다.",
                },
                {
                    "name": "Unity Catalog ABAC (Governed Tags) vs 전통적 RBAC (`GRANT`)",
                    "option": "수천 개 테이블의 개인정보 컬럼에 일일이 `GRANT`/Dynamic View를 작성하는 대신, Unity Catalog의 Governed Tags(`pii=true`) 기반 ABAC 정책으로 행 필터와 컬럼 마스킹을 자동 일괄 적용한다",
                    "best_for": "신규 테이블·컬럼이 추가되어도 태그만 부여하면 전사 보안 마스킹·행 필터 정책이 즉시 자동 상속되는 확장형 거버넌스",
                    "constraint": "계정 레벨 3단계 네임스페이스(`catalog.schema.table`)로 모든 워크스페이스에 단일 보안 정책 강제",
                    "limit": "레거시 Hive Metastore는 워크스페이스마다 격리되어 있어 크로스 워크스페이스 권한 동기화와 컬럼 단위 Lineage 추적이 불가능함",
                    "diff": "객체별 수동 RBAC 관리의 한계를 Governed Tags 기반 ABAC과 계정 통합 메타스토어로 극복합니다.",
                },
                {
                    "name": "Delta Sharing vs Lakehouse Federation",
                    "option": "외부 파트너·타 클라우드(AWS↔Azure↔GCP)에 데이터 복제 없이 실시간 개방형 프로토콜로 테이블을 공유할 때는 Delta Sharing을, 외부 RDB(PostgreSQL/Snowflake)를 복사 없이 연합 조회할 때는 Lakehouse Federation을 쓴다",
                    "best_for": "제로 카피(Zero-Copy) 외부 데이터 공유(Delta Sharing) vs 외부 사일로 DB 통합 거버넌스 조회(Federation)",
                    "constraint": "모든 공유 및 연합 쿼리에 Unity Catalog 권한·감사 로그·Lineage 일괄 적용",
                    "limit": "CSV/Parquet 파일 SFTP 전송이나 버킷 복제는 데이터 최신성 저하, 중복 스토리지 비용, 접근 회수 불가 문제를 초래함",
                    "diff": "외부로 안전하게 공유(Delta Sharing)하는 패턴과 외부를 내부로 통합 조회(Federation)하는 방향성을 정확히 구분합니다.",
                },
                {
                    "name": "System Tables (`system.billing` / `system.access`) 관측성",
                    "option": "Unity Catalog의 내장 System Tables(`system.billing.usage`, `system.access.audit`, `system.query.history`)를 SQL로 분석해 워크스페이스별 DBU 비용·권한 감사·슬로우 쿼리를 중앙 모니터링한다",
                    "best_for": "별도 외부 로그 수집 파이프라인 구축 없이 Databricks 네이티브 SQL 대시보드로 FinOps와 보안 감사를 통합",
                    "constraint": "계정 관리자가 System Schema를 활성화하고 FinOps/보안 팀에 최소 읽기 권한만 위임",
                    "limit": "클라우드 청구서 총액만 보면 어느 Job·노트북·사용자가 DBU 비용을 급증시켰는지 세밀하게 귀속할 수 없음",
                    "diff": "레이크하우스 자체 운영 데이터를 표준 Delta 테이블로 제공하는 엔터프라이즈 관측성 핵심 기능입니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# Databricks Certified Data Engineer (Associate · Pro) 종합 학습 가이드

> **2025–2026년 최신 플랫폼 용어(Lakeflow Jobs · Lakeflow Declarative Pipelines · DABs · Liquid Clustering · Unity Catalog ABAC)** 를 완벽 반영한 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![Databricks Medallion & Delta Lake](images/01_dbx_medallion_delta.svg)

## 1. 2025–2026 핵심 용어 변경(Rename) & 시험 개요

| 구 명칭 | **2025–2026 최신 공식 명칭** | 핵심 역할 |
| :--- | :--- | :--- |
| Databricks Workflows / Jobs | **Lakeflow Jobs** | 프로덕션 태스크 오케스트레이션 |
| Delta Live Tables (DLT) | **Lakeflow Spark Declarative Pipelines** | 선언적 Streaming Table / Materialized View |
| Databricks Asset Bundles | **Declarative Automation Bundles (DABs)** | `databricks.yml` 기반 IaC/CI-CD 배포 |
| Databricks Repos | **Databricks Git folders** | Git 연동 버전 관리 |

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: 데이터 수집 · 스트리밍 · Medallion (25%)** — Auto Loader vs `COPY INTO`, `availableNow=True`, Bronze→Silver→Gold, Output Mode
2. **D2: Delta Lake 3.x · 성능 최적화 (25%)** — **Liquid Clustering(`CLUSTER BY AUTO`)** vs Z-Order, **Deletion Vectors(MoR)**, Time Travel vs `VACUUM`, Photon
3. **D3: Lakeflow 파이프라인 · Jobs · DABs (25%)** — Streaming Table vs Materialized View, Expectations(Warn/Drop/Fail), AUTO CDC(SCD 1/2), DABs
4. **D4: Unity Catalog · ABAC · 거버넌스 (25%)** — 3-Level Namespace, Managed vs External, **ABAC(Governed Tags)**, Delta Sharing, System Tables
""",
    "domain_mds": {
        "domain1": """# Domain 1: 데이터 수집, Structured Streaming 및 Medallion (25%)

- **Auto Loader (`cloudFiles`)**: 수백만 파일 이상 대규모 증분 수집, 파일 알림 모드, 자동 스키마 추론·진화.
- **`COPY INTO`**: 수천 파일 이하 소규모·일회성 멱등 SQL 배치 적재.
- **`trigger(availableNow=True)`**: deprecated된 `once=True` 대체 — 가용 데이터를 여러 마이크로배치로 안전하게 나눠 처리 후 클러스터 종료.
""",
        "domain2": """# Domain 2: Delta Lake 3.x 내부 구조 및 성능 최적화 (25%)

- **Liquid Clustering (`CLUSTER BY AUTO`)**: 기존 `PARTITIONED BY` + `ZORDER BY`를 대체하는 2026 표준. 증분 클러스터링 및 키 변경 시 전체 테이블 재작성 불필요.
- **Deletion Vectors (Merge-on-Read)**: 1행 `DELETE`/`UPDATE`/`MERGE` 시 Parquet 파일 전체를 다시 쓰지 않고 삭제 비트맵만 마킹해 쓰기 대폭 가속.
- **`VACUUM` 기본 7일(168시간)**: 실행 후 보존 기간 이전 버전으로 **Time Travel 복구 불가**.
""",
        "domain3": """# Domain 3: Lakeflow 파이프라인, Jobs 및 DABs CI/CD (25%)

- **Streaming Table**(Append-only 증분 스트리밍, Exactly-Once) vs **Materialized View**(Gold 집계·조인 자동 재계산).
- **Expectations 3단계**: `EXPECT`(통과+경고) / `EXPECT OR DROP`(위반 행 드롭) / `EXPECT OR FAIL`(파이프라인 즉시 중단).
- **AUTO CDC (`APPLY CHANGES INTO`)**: `STORED AS SCD TYPE 1`(최신 덮어쓰기) vs `TYPE 2`(`__START_AT`/`__END_AT` 이력 보존).
""",
        "domain4": """# Domain 4: Unity Catalog, ABAC 및 보안 거버넌스 (25%)

![Unity Catalog Governance](images/02_dbx_unity_catalog.svg)

- **Managed vs External Table**: `DROP TABLE` 시 Managed는 메타+스토리지 파일 **모두 삭제**, External(`LOCATION`)은 메타데이터만 삭제(파일 보존).
- **Unity Catalog ABAC**: Governed Tags(`pii=true`) 기반으로 행 필터·컬럼 마스킹을 계정 전역에 자동 확장 적용.
""",
    },
    "glossary_md": """# 📖 Databricks Data Engineer 대백과 용어사전

### Liquid Clustering (`CLUSTER BY AUTO`)
고정 파티셔닝과 Z-Order를 대체하는 Delta Lake 차세대 레이아웃 최적화. 증분 클러스터링을 지원하며 클러스터 키 변경 시 기존 데이터를 재작성할 필요가 없습니다.

### Deletion Vectors (Merge-on-Read)
`DELETE`/`UPDATE`/`MERGE` 시 Parquet 파일 전체를 복사-재작성(CoW)하지 않고 삭제된 행의 위치만 비트맵으로 기록해 쓰기 성능을 비약적으로 높이는 기능입니다.

### Auto Loader (`cloudFiles`)
Structured Streaming 기반으로 클라우드 스토리지의 신규 파일을 수백만 개 규모까지 확장성 있게 증분 적재하고 스키마 진화를 자동 처리하는 수집 엔진입니다.

### Unity Catalog & ABAC
계정(Account) 레벨 3단계 네임스페이스(`catalog.schema.table`) 통합 거버넌스. Governed Tags 기반 ABAC으로 행 필터·컬럼 마스킹을 자동 일괄 적용합니다.

### Lakeflow Declarative Pipelines (구 DLT)
Streaming Table, Materialized View, Expectations(품질 게이트), AUTO CDC(SCD Type 1/2)를 선언적으로 정의해 자동 오케스트레이션하는 파이프라인 프레임워크입니다.
""",
}

# ==============================================================================
# 3. PMI PMP (2026 ECO & PMBOK 8th / Agile)
# ==============================================================================
PMP_CFG = {
    "slug": "pmp",
    "prefix": "PMP",
    "title": "PMI PMP & Agile (2026 ECO · PMBOK 8th)",
    "short_title": "PMI PMP & Agile",
    "subtitle": "2026 신 ECO(People 33% · Process 41% · Business 26%) · Agile/Hybrid 60% · EVM(CPI/SPI/EAC) · 서번트 리더십 · Benefits Realization 심층 교재 & 2,000문항 CBT",
    "badge_text": "PMI · PMP 2026 ECO",
    "accent": "#4338ca",
    "accent_dark": "#3730a3",
    "accent_light": "#eef2ff",
    "grad_end": "#1e1b4b",
    "passing_pct": 70,
    "passing_label": "Above Target / Target 합격",
    "official_count": 180,
    "official_min": 230,
    "glossary_placeholder": "키워드 검색 (예: EVM, CPI, SPI, Crashing, Fast-Tracking, Contingency, Validate Scope, Burn-up, WIP, Benefits)...",
    "seed": 20261233,
    "svgs": [
        (
            "01_pmp_eco_domains.svg",
            "PMI PMP 2026 ECO (PMBOK 8th) — Predictive · Agile · Hybrid",
            "People (33%) · Process (41%) · Business Environment (26%, 3배 확대) & 가치 중심 실행",
            [
                ("1. People (33%)", "SERVANT LEADERSHIP", [
                    ("서번트 리더십", "명령·통제 X → 장애물 제거·팀 역량 강화"),
                    ("PO vs Scrum Master", "What·가치(백로그) vs How·프로세스 코치"),
                    ("이해관계자 참여 전략", "Engagement(지지 확보) vs Comm(전달 방식)"),
                    ("갈등 해결 (Collaborate)", "문제 해결(Win-Win) 최선 · Force 최후"),
                ]),
                ("2. Process (41%)", "EXECUTION & EVM", [
                    ("Risk vs Issue Log", "미래 불확실 사건 vs 이미 발생한 현재 문제"),
                    ("Control Quality → Validate", "내부 정확성 검증(선행) → 고객 공식인수(후행)"),
                    ("Crashing vs Fast-Track", "자원투입(비용↑) vs 병렬수행(재작업리스크↑)"),
                    ("EVM (CPI / SPI / EAC)", "> 1.0 양호 · EAC = BAC / CPI"),
                ]),
                ("3. Business (26%)", "VALUE & GOVERNANCE", [
                    ("Benefits Realization", "단순 산출물(Output) → 비즈니스 가치(Outcome)"),
                    ("Contingency vs Mgmt Res", "Known-Unknown(기준선포함) vs Unknown(제외)"),
                    ("계약 리스크 배분", "FFP(판매자↑) · CR(구매자↑) · T&M(NTE 상한)"),
                    ("AI & Sustainability", "PMBOK 8th 거버넌스·ESG·AI 의사결정 통합"),
                ]),
            ],
        ),
        (
            "02_pmp_agile_hybrid.svg",
            "Agile (Scrum / Kanban) & Hybrid Delivery Mechanics",
            "60% 이상 출제되는 Agile/Hybrid 실전 세리머니·지표·범위 관리 구조",
            [
                ("Scrum Events", "TIME-BOXED", [
                    ("Sprint Planning", "이번 스프린트 목표·백로그 선정"),
                    ("Daily Scrum (15분)", "개발팀 동기화·장애물 식별(상태보고 X)"),
                    ("Sprint Review (제품)", "동작하는 증분 시연·이해관계자 피드백"),
                    ("Retrospective (프로세스)", "팀 협업·프로세스 지속 개선 액션 도출"),
                ]),
                ("Kanban & Flow", "PULL SYSTEM", [
                    ("WIP Limits (재공 제한)", "병목 가시화·컨텍스트 스위칭 최소화"),
                    ("Lead Time vs Cycle Time", "요청→완료 전체 vs 착수→완료 실행 시간"),
                    ("Burn-up vs Burn-down", "완료선+총범위선 분리(Scope Creep 가시화)"),
                ]),
                ("Tailoring & Hybrid", "FIT-FOR-PURPOSE", [
                    ("Predictive + Agile 결합", "규제/하드웨어(폭포수) + SW(애자일)"),
                    ("CCB 변경 통제", "예측형 공식 변경요청 vs 애자일 백로그 재정렬"),
                    ("Charter → PM Plan", "공식 승인·권한 부여 → 상세 기준선 수립"),
                ]),
            ],
        ),
    ],
    "domains": [
        ("domain1", "🤝", "D1: People · 서번트 리더십 · 팀", 33, 660, "Domain I: People — 서번트 리더십, 갈등 관리 및 이해관계자 참여 (33%)", [
            ("서번트 리더십, 역할 분리 및 이해관계자 관리", [
                {
                    "name": "Product Owner (PO) vs Scrum Master (SM) / Servant Leader",
                    "option": "Product Backlog의 비즈니스 가치·우선순위(What)는 Product Owner가 전담하고, Scrum Master는 명령·통제 대신 장애물(Impediment) 제거와 프로세스 코칭(How)을 수행하는 서번트 리더로 행동한다",
                    "best_for": "애자일 팀에서 역할 침범을 막고 자율적(Self-Organizing) 팀의 가치 전달 속도를 극대화",
                    "constraint": "이해관계자의 신규 요구사항이 개발팀에 직접 들어오면 PO를 통해 백로그 우선순위를 재조정하도록 안내",
                    "limit": "Scrum Master가 팀원에게 작업을 직접 할당(Command & Control)하거나 PO 동의 없이 스프린트 도중 범위를 변경하면 애자일 원칙에 위배됨",
                    "diff": "PMP 애자일 시나리오 최빈출인 PO(What/가치)와 SM(How/장애물 제거)의 책임 경계를 명확히 적용합니다.",
                },
                {
                    "name": "Stakeholder Engagement Plan vs Communications Management Plan",
                    "option": "저항적(Resistant) 이해관계자를 지지적(Supportive)으로 전환하는 참여 전략은 Stakeholder Engagement Plan에, 보고 주기·채널·양식(Who/What/When/How)은 Communications Management Plan에 수립한다",
                    "best_for": "핵심 이해관계자의 반발로 프로젝트가 지연될 때 단순 보고서 추가가 아닌 근본적 참여·신뢰 전략 수립",
                    "constraint": "Stakeholder Engagement Assessment Matrix(Unaware→Resistant→Neutral→Supportive→Leading)로 현재와 목표 상태 격차 관리",
                    "limit": "이해관계자가 프로젝트 방향에 반대하는데 이메일 보고 빈도만 늘리는 것(Communications)은 저항 원인을 해결하지 못함",
                    "diff": "관계·지지 확보 전략(Engagement)과 정보 전달 메커니즘(Communications)의 차이를 정확히 구분합니다.",
                },
                {
                    "name": "갈등 해결 전략 (Collaborate/Problem Solve vs Compromise vs Force)",
                    "option": "핵심 기술·일정 갈등 발생 시 양측이 근본 원인을 함께 분석해 지속 가능한 합의(Win-Win)를 도출하는 Collaborate/Problem Solve를 최우선 적용하고, Force(강제)는 인명 안전·긴급 위기 시에만 사용한다",
                    "best_for": "팀 신뢰를 훼손하지 않으면서 근본적인 문제 해결과 장기적 헌신(Commitment) 확보",
                    "constraint": "Smooth/Accommodate(임시 봉합)나 Withdraw/Avoid(회피)는 갈등을 미룰 뿐 해결하지 못함을 인지",
                    "limit": "평시 기술 의견 충돌에 PM이 Force(Lose-Win)를 남발하면 팀 사기와 심리적 안전감이 붕괴됨",
                    "diff": "PMP 윤리 및 리더십 기준에서 가장 권장되는 Collaborate(Win-Win)와 상황별 대안 전략을 구분합니다.",
                },
                {
                    "name": "Scrum 4대 세리머니 구분 (Daily Scrum / Review / Retrospective)",
                    "option": "개발팀의 15분 일일 동기화·장애물 식별은 Daily Scrum, 이해관계자 대상 동작 제품 시연·피드백은 Sprint Review(Product), 팀 협업·프로세스 개선은 Sprint Retrospective(Process)에서 수행한다",
                    "best_for": "각 애자일 이벤트의 목적 혼동을 막아 불필요한 회의 피로도를 없애고 제품·프로세스 개선을 체계화",
                    "constraint": "Daily Scrum은 PM/경영진에게 보고하는 상태 보고 회의(Status Meeting)가 아니라 팀 자체 조율 시간임",
                    "limit": "팀 내부 협업 불만이나 프로세스 개선 안건(Retrospective 영역)을 외부 고객이 참석한 Sprint Review에서 논의하면 안 됨",
                    "diff": "Product 중심(Sprint Review)과 Process 중심(Sprint Retrospective), 팀 동기화(Daily Scrum)를 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain2", "⚙️", "D2: Process · 일정 · EVM · 리스크", 41, 820, "Domain II: Process — EVM, 일정 단축, 품질/범위 및 리스크 통제 (41%)", [
            ("일정 단축, EVM, 품질/범위 검증 및 리스크·예비비 관리", [
                {
                    "name": "Crashing vs Fast-Tracking & Resource Leveling vs Smoothing",
                    "option": "주공정(Critical Path) 단축 시 자원·비용을 추가 투입하는 것은 Crashing(비용↑), 순차 작업을 병렬화하는 것은 Fast-Tracking(재작업·리스크↑)이며, 종료일 연장 없이 여유시간(Float) 내에서만 자원을 조정하는 것은 Resource Smoothing이다",
                    "best_for": "일정 지연 발생 시 예산 여유(Crashing) vs 리스크 허용도(Fast-Tracking) 및 종료일 제약(Smoothing vs Leveling)에 따른 최적 처방",
                    "constraint": "Crashing과 Fast-Tracking 모두 반드시 주공정(Critical Path) 상의 활동에 적용해야 전체 일정이 단축됨",
                    "limit": "Resource Leveling은 자원 과할당 해소를 위해 프로젝트 전체 종료일이 연장될 수 있으므로 마감일 고정 환경에서는 Smoothing을 먼저 검토해야 함",
                    "diff": "4대 일정·자원 최적화 기법의 비용·리스크·종료일 영향 차이를 완벽히 구분합니다.",
                },
                {
                    "name": "EVM 지표 (`CPI = EV/AC`, `SPI = EV/PV`, `EAC = BAC/CPI`)",
                    "option": "`CPI < 1.0`이면 예산 초과(원가 비효율), `SPI < 1.0`이면 일정 지연으로 진단하고 현재 원가 효율 추세가 지속될 경우 최종 예상 원가는 `EAC = BAC / CPI`, 남은 효율 목표는 `TCPI = (BAC - EV) / (BAC - AC)`로 산출한다",
                    "best_for": "프로젝트 진행 중 원가와 일정 성과를 객관적 수치로 조기 경보하고 경영진에게 정확한 완료 시점 예산(EAC) 보고",
                    "constraint": "CPI·SPI 모두 **1.0 초과가 양호**(예산 절감 / 일정 앞섬), 1.0 미만은 위험 신호",
                    "limit": "SPI만 1.1이라고 안심하면 안 되며, 동시에 CPI가 0.75라면 예산을 과다 투입해 일정을 앞당긴 심각한 원가 초과 상태임",
                    "diff": "단순 지출액(AC) 비교의 착시를 넘어 획득가치(EV) 기반으로 원가·일정 건전성을 정밀 진단합니다.",
                },
                {
                    "name": "Control Quality (내부 검증) vs Validate Scope (고객 인수) & QA vs QC",
                    "option": "산출물의 결함 여부·정확성(Correctness)을 팀 내부에서 먼저 검증하는 Control Quality를 통과한 뒤, 고객·스폰서의 공식 인수(Formal Acceptance)를 받는 Validate Scope를 순차 수행한다",
                    "best_for": "결함이 있는 산출물이 고객 인수 단계로 넘어가 신뢰가 실추되는 사고 방지 및 QA(프로세스 예방)와 QC(산출물 검사) 구분",
                    "constraint": "Control Quality의 출력물(Verified Deliverables)이 Validate Scope의 입력물이 되는 선후 관계 엄수",
                    "limit": "Manage Quality(QA)는 프로세스 감사·개선 활동이므로 최종 결과물의 결함을 직접 검사하는 Control Quality(QC)나 고객 승인(Validate Scope)과 다름",
                    "diff": "PMP 최다 혼동 3총사(Manage Quality / Control Quality / Validate Scope)의 순서와 주체를 명확히 분리합니다.",
                },
                {
                    "name": "Risk Register vs Issue Log & Contingency vs Management Reserve",
                    "option": "아직 발생하지 않은 불확실한 사건은 Risk Register(식별된 리스크 예비비 = Cost Baseline 포함 Contingency Reserve, PM 권한)로, 이미 발생한 문제는 Issue Log로 관리하며 미식별 리스크(Unknown-Unknowns)는 Baseline 외 Management Reserve(스폰서 승인)를 사용한다",
                    "best_for": "사전 예방적 리스크 대응과 이미 터진 이슈의 즉각 해결, 그리고 PM 권한 내/외 예비비 통제의 명확한 구분",
                    "constraint": "Management Reserve를 사용할 때는 공식 변경 통제(CCB) 승인을 거쳐 Cost Baseline에 편입",
                    "limit": "이미 발생한 서버 장애나 핵심 개발자 퇴사를 Risk Register에만 기록하고 방치하면 안 되며 즉시 Issue Log로 전환해 해결 담당자를 지정해야 함",
                    "diff": "발생 전(Risk/Contingency)과 발생 후(Issue), 그리고 Baseline 포함 여부(Contingency vs Management)를 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain3", "🔄", "D3: Agile · Kanban · Hybrid 실행", 13, 260, "Domain II-B: Agile, Kanban 및 Hybrid 테일러링 실전 (13%)", [
            ("Kanban WIP 제한, Burn-up 차트 및 Hybrid 테일러링", [
                {
                    "name": "Kanban WIP Limits & Cycle Time / Lead Time",
                    "option": "연속적인 운영·유지보수 흐름에는 Kanban 보드에 단계별 WIP(Work In Progress) 상한을 설정해 병목을 즉시 가시화하고, Lead Time(요청→완료)과 Cycle Time(착수→완료)을 단축한다",
                    "best_for": "고정 스프린트 계획이 어려운 긴급 대응·운영 팀에서 멀티태스킹 낭비를 없애고 처리량(Throughput) 극대화",
                    "constraint": "리틀의 법칙(Little's Law)에 따라 WIP를 줄이면 평균 Cycle Time이 단축됨",
                    "limit": "WIP 제한 없이 작업을 계속 착수(Push)하면 진행 중 작업만 쌓이고 완료 속도는 오히려 급락함",
                    "diff": "타임박스 기반 Scrum과 풀(Pull) 흐름 기반 Kanban(WIP 제한)의 적용 조건을 정확히 구분합니다.",
                },
                {
                    "name": "Burn-up Chart vs Burn-down Chart (Scope Creep 가시화)",
                    "option": "스프린트·릴리스 중 범위 추가(Scope Creep)가 빈번한 프로젝트에서는 완료 작업량과 총 범위(Scope) 선을 분리해 표시하는 Burn-up Chart로 팀 성과와 범위 증가를 투명하게 구분 보고한다",
                    "best_for": "범위가 계속 늘어나는데 팀 속도가 느려진 것처럼 오해받는 Burn-down Chart의 착시 제거",
                    "constraint": "경영진·PO에게 범위 추가가 출시 일정에 미치는 영향을 시각적으로 즉각 설득",
                    "limit": "Burn-down Chart는 잔여 작업선 1개만 표시하므로 범위가 추가되면 그래프가 위로 튀어 팀 생산성 저하로 오인되기 쉬움",
                    "diff": "범위 변동성이 큰 애자일 환경에서 Burn-up Chart가 주는 투명성 우위를 정확히 활용합니다.",
                },
                {
                    "name": "Hybrid 테일러링 (Predictive + Agile 결합)",
                    "option": "규제 승인·하드웨어 인프라처럼 범위가 고정되고 변경 비용이 큰 영역은 Predictive(폭포수)로, 요구사항 불확실성이 높은 소프트웨어 UI/AI 기능은 Agile 반복 개발로 결합하는 Hybrid 접근을 설계한다",
                    "best_for": "전사 규제 컴플라이언스 마일스톤을 준수하면서도 고객 피드백 기반 소프트웨어 혁신 속도 확보",
                    "constraint": "교차 경계면(하드웨어 납기 ↔ 소프트웨어 스프린트)의 통합 마일스톤과 인터페이스 계약 사전 정렬",
                    "limit": "불확실성이 매우 높은 신제품 AI 기능에 엄격한 Predictive 폭포수를 강제하면 출시 시점에 시장 적합성(PMF)을 상실함",
                    "diff": "교조적 단일 방법론 대신 프로젝트 불확실성과 규제 특성에 맞춘 PMBOK 7/8 테일러링 정석입니다.",
                },
                {
                    "name": "Preventive Action vs Corrective Action vs Defect Repair",
                    "option": "아직 기준선을 이탈하지 않았으나 미래 이탈 가능성을 사전에 막는 것은 Preventive Action, 이미 이탈한 성과를 기준선으로 되돌리는 것은 Corrective Action, 불량 산출물 자체를 고치는 것은 Defect Repair로 구분한다",
                    "best_for": "통합 변경 통제(PICC)에서 변경 요청(Change Request)의 성격을 정확히 분류하고 근본 원인 재발 방지",
                    "constraint": "예측형 프로젝트에서 기준선(범위·일정·원가)에 영향을 주는 모든 변경은 반드시 CCB(변경통제위원회) 승인 필수",
                    "limit": "불량품 1개만 수리(Defect Repair)하고 근본 프로세스 결함을 방치(Preventive/Corrective 누락)하면 동일 불량이 계속 양산됨",
                    "diff": "3가지 변경 조치의 시점(미래 예방 vs 현재 복귀 vs 산출물 수리)을 정확히 구분합니다.",
                },
            ]),
        ]),
        ("domain4", "💼", "D4: Business Environment · 가치 · 계약", 13, 260, "Domain III: Business Environment — 편익 실현, 거버넌스 및 조달 계약 (26% 확대 반영)", [
            ("Benefits Realization, Charter/Business Case 및 계약 리스크", [
                {
                    "name": "Benefits Realization (편익 실현) vs Output(산출물)",
                    "option": "프로젝트 완료 기준을 단순 시스템 납품(Output)에 두지 않고, Benefits Management Plan에 정의된 비즈니스 가치(Outcome: 운영비 절감·매출 증대)가 실제 달성되도록 종료 후까지 측정·인계한다",
                    "best_for": "2026 신 ECO에서 26%로 3배 확대된 Business Environment 영역의 핵심: 전략적 가치와 ROI 실현 보장",
                    "constraint": "외부 시장·규제 변화로 비즈니스 타당성(Business Case)이 소멸했다면 매몰 비용에 연연하지 않고 스폰서에게 프로젝트 중단/피벗을 권고",
                    "limit": "예산·일정 내에 완벽히 납품했더라도 비즈니스 편익(Benefit)을 전혀 창출하지 못하면 전략적으로 실패한 프로젝트임",
                    "diff": "단순 철의 삼각형(범위·일정·원가) 준수를 넘어 비즈니스 가치 전달 중심의 현대 PMP 사고방식을 반영합니다.",
                },
                {
                    "name": "Business Case → Project Charter → Project Management Plan",
                    "option": "투자 타당성(Why)은 프로젝트 전 Business Case에서 검증하고, 프로젝트 공식 승인과 PM 권한 부여는 스폰서가 발행하는 Project Charter로, 상세 실행·통제 기준선(How)은 Project Management Plan으로 수립한다",
                    "best_for": "PM의 공식 자원 투입 권한 확보 및 스폰서·경영진과의 고수준 목표·제약 조건 사전 합의",
                    "constraint": "Project Charter는 스폰서가 공식 승인(발행)하며, PM은 Charter 승인 전까지 조직 자원을 공식 투입할 권한이 없음",
                    "limit": "Charter 없이 바로 상세 WBS·실행에 착수하면 이해관계자 간 목표 불일치와 PM 권한 부재로 프로젝트가 표류함",
                    "diff": "프로젝트 착수·계획 핵심 3대 문서의 작성 시점, 승인 주체 및 역할을 명확히 구분합니다.",
                },
                {
                    "name": "조달 계약 유형별 리스크 배분 (FFP vs Cost-Reimbursable vs T&M)",
                    "option": "요구사항이 100% 명확해 판매자(Seller)가 비용 리스크를 부담하게 하려면 Fixed-Price(FFP), 범위가 불명확한 R&D는 구매자(Buyer)가 실비를 정산하는 Cost-Reimbursable(CPFF/CPIF), 신속한 인력·소규모 착수는 상한선(NTE)을 둔 T&M을 선택한다",
                    "best_for": "범위 명확도와 리스크 부담 주체에 따른 최적 조달 계약 설계 및 분쟁·비용 폭주 방지",
                    "constraint": "T&M 계약에는 반드시 Not-To-Exceed(NTE) 상한 금액과 시간 제한을 명시해 무한 비용 증가를 차단",
                    "limit": "요구사항이 불명확한 애자일 신기술 개발에 무리하게 FFP를 강요하면 벤더가 막대한 리스크 프리미엄을 가격에 얹거나 변경 분쟁(Claim)이 폭발함",
                    "diff": "구매자 vs 판매자 리스크 스펙트럼에 따라 FFP/FPIF, CPFF/CPIF, T&M(NTE)을 정확히 선택합니다.",
                },
                {
                    "name": "컴플라이언스 · AI 활용 · 지속가능성(ESG) 거버넌스 (2026 신 ECO)",
                    "option": "규제 변경·개인정보·AI 윤리 및 ESG 지속가능성 요구사항을 프로젝트 초기 거버넌스 체크리스트와 리스크 등록부에 통합하고, 위반 가능성이 발견되면 즉시 컴플라이언스 담당자·스폰서에게 에스컬레이션한다",
                    "best_for": "2026년 7월 신 ECO(PMBOK 8th)에서 대폭 강화된 규제 준수, AI 기반 예측 관리 및 지속가능성(Sustainability) 요건 충족",
                    "constraint": "규제 컴플라이언스 항목은 일정 단축을 위해 임의로 축소하거나 건너뛸 수 없는 필수 제약(Non-negotiable)",
                    "limit": "단기 일정 준수를 위해 법적 컴플라이언스나 보안 심사를 생략하면 출시 금지·과징금으로 프로젝트 전체가 좌초함",
                    "diff": "2026 신 ECO의 핵심 변화인 Business Environment·거버넌스·지속가능성 의사결정 기준을 완벽히 반영합니다.",
                },
            ]),
        ]),
    ],
    "overview_md": """# PMI PMP & Agile (2026 ECO · PMBOK 8th) 종합 학습 가이드

> **2026년 7월 9일 개편 신 ECO(PMBOK 8th Edition 반영 · Agile/Hybrid 60% · Business Environment 26% 확대)** 와 현행 ECO를 모두 아우르는 심층 교재 및 **2,000문항 고난도 CBT**입니다.

![PMI PMP 2026 ECO Domains](images/01_pmp_eco_domains.svg)

## 1. 2026년 7월 PMP 신 ECO 핵심 변화

| 도메인 | 구 ECO (~2026.07.08) | **신 ECO (2026.07.09~)** | 핵심 출제 포인트 |
| :--- | :---: | :---: | :--- |
| **I. People** | 42% | **33%** | 서번트 리더십, 갈등 해결(Collaborate), 이해관계자 참여 |
| **II. Process** | 50% | **41%** | EVM(`CPI/SPI/EAC`), Crashing/Fast-Tracking, Agile/Hybrid 실행 |
| **III. Business Environment** | 8% | **26%** *(3배 확대!)* | **Benefits Realization**, 거버넌스, 컴플라이언스, **AI & 지속가능성(ESG)** |

- **시험 형식**: 180문항 · 230~240분 · **Agile/Hybrid 비중 50~60%+**

## 2. 4대 핵심 영역 학습 로드맵

1. **D1: People · 서번트 리더십 · 이해관계자 (33%)** — PO vs SM, Engagement vs Comm Plan, 갈등 해결, Scrum 4대 세리머니
2. **D2: Process · EVM · 일정 · 품질/리스크 (41%)** — Crashing/Fast-Tracking, Leveling/Smoothing, EVM 공식, Control Quality→Validate Scope, Risk vs Issue
3. **D3: Agile · Kanban · Hybrid 테일러링 (13%)** — Kanban WIP Limits, Burn-up vs Burn-down, Hybrid 결합, Preventive/Corrective/Defect Repair
4. **D4: Business Environment · 가치 · 계약 (13%)** — Benefits Realization, Business Case→Charter→PM Plan, FFP/CR/T&M 계약, AI/ESG 거버넌스
""",
    "domain_mds": {
        "domain1": """# Domain I: People — 서번트 리더십, 갈등 및 이해관계자 (33%)

- **PO vs Scrum Master**: PO는 **무엇(What)**·비즈니스 가치·백로그 우선순위 소유 / SM은 **어떻게(How)**·장애물 제거·프로세스 코치(명령·통제 금지).
- **Engagement vs Communications**: 이해관계자의 지지를 이끌어내는 전략은 **Stakeholder Engagement Plan**, 보고 주기·채널은 **Communications Management Plan**.
- **Scrum 세리머니**: **Daily Scrum**(15분 개발팀 동기화, 보고 회의 X) / **Sprint Review**(제품 시연·피드백) / **Sprint Retrospective**(팀 프로세스 개선).
""",
        "domain2": """# Domain II: Process — EVM, 일정 단축, 품질 및 리스크 (41%)

## 핵심 공식 & 혼동 구분
- **EVM**: `CPI = EV / AC`, `SPI = EV / PV` (**1.0 초과 = 양호**), `EAC = BAC / CPI`, `TCPI = (BAC - EV) / (BAC - AC)`.
- **일정 단축**: **Crashing**(자원·비용 추가, 비용↑) vs **Fast-Tracking**(순차 작업 병렬화, 재작업·리스크↑).
- **자원 최적화**: **Resource Leveling**(종료일 연장 가능) vs **Resource Smoothing**(여유시간 Float 내 조정, 종료일 불변).
- **품질→범위 순서**: **Control Quality**(내부 정확성 검증, 선행) → **Validate Scope**(고객 공식 인수, 후행).
- **예비비**: **Contingency Reserve**(Known-Unknowns, Baseline 포함, PM 권한) vs **Management Reserve**(Unknown-Unknowns, Baseline 제외, 스폰서 승인).
""",
        "domain3": """# Domain II-B: Agile, Kanban 및 Hybrid 테일러링 (13%)

![Agile & Hybrid Mechanics](images/02_pmp_agile_hybrid.svg)

- **Kanban WIP Limits**: 재공 작업량을 제한해 병목을 가시화하고 **Cycle Time**(착수→완료)과 **Lead Time**(요청→완료)을 단축합니다.
- **Burn-up vs Burn-down**: **Burn-up Chart**는 완료선과 총 범위(Scope)선을 분리해 **Scope Creep**을 명확히 드러냅니다.
""",
        "domain4": """# Domain III: Business Environment — 편익 실현 및 조달 계약 (26% 확대)

- **Benefits Realization**: 단순 산출물(Output) 완료가 아니라 비즈니스 가치(Outcome/ROI) 실현이 프로젝트 성공의 본질입니다.
- **계약 리스크 배분**: **Fixed-Price(FFP)** = 판매자 리스크 최대(범위 명확) / **Cost-Reimbursable** = 구매자 리스크 최대(R&D·불명확) / **T&M** = 상한선(NTE) 필수 설정.
""",
    },
    "glossary_md": """# 📖 PMI PMP & Agile 대백과 용어사전

### EVM (`CPI` / `SPI` / `EAC` / `TCPI`)
획득가치관리. `CPI = EV/AC`(원가 효율), `SPI = EV/PV`(일정 효율) 모두 1.0 초과가 양호하며, 현재 추세 지속 시 최종 예상 원가는 `EAC = BAC / CPI`입니다.

### Crashing vs Fast-Tracking
주공정(Critical Path) 단축 기법. Crashing은 자원·비용을 추가 투입(비용↑), Fast-Tracking은 순차 활동을 병렬 수행(재작업·리스크↑)합니다.

### Control Quality vs Validate Scope
Control Quality는 팀 내부에서 산출물의 정확성(Correctness)을 먼저 검증하는 활동이고, Validate Scope는 그 이후 고객/스폰서로부터 공식 인수(Acceptance)를 받는 활동입니다.

### Contingency Reserve vs Management Reserve
Contingency Reserve는 식별된 리스크(Known-Unknowns)용으로 Cost Baseline에 포함(PM 권한)되며, Management Reserve는 미식별 리스크(Unknown-Unknowns)용으로 Baseline에서 제외(스폰서 승인 필요)됩니다.

### Benefits Realization (편익 실현)
2026 신 ECO에서 26%로 확대된 Business Environment 영역의 핵심으로, 프로젝트 산출물(Output)을 넘어 실제 비즈니스 가치(Outcome)가 달성되도록 측정·관리하는 체계입니다.
""",
}


def main():
    build_complete_track(SQLD_ADSP_CFG)
    build_complete_track(DATABRICKS_CFG)
    build_complete_track(PMP_CFG)


if __name__ == "__main__":
    main()
