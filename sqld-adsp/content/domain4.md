# Domain 4: ADsP 분석 기획, 통계 및 머신러닝 (30%)

![ADsP Analytics & ML](images/02_adsp_analytics_ml.svg)

- **가설검정**: 제1종 오류($\alpha$, 참인 $H_0$ 기각) vs 제2종 오류($\beta$, 거짓인 $H_0$ 채택, 검정력 $1-\beta$). **`p-value < α`이면 $H_0$ 기각**.
- **앙상블**: **Bagging(Random Forest)** = 병렬·분산↓ vs **Boosting(GBM/XGBoost)** = 순차·오분류 가중·편향↓.
- **불균형 분류**: Accuracy 착시 배제 → 오탐 중요 시 **Precision**, 미탐 중요 시 **Recall**, 임계값 독립 종합 평가는 **ROC-AUC**.
