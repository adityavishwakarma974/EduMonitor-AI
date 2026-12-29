# EduMonitor AI model evaluation

Synthetic data only. The test set is a stratified student holdout, not a temporal validation.

Selected regression: Linear Regression
Selected classifier: Weighted Logistic Regression
High-risk threshold: 0.37

## Held-out marks prediction

MAE: 5.60
RMSE: 7.14
R²: 0.636
Previous-semester baseline MAE: 9.27

## Held-out risk classification

| Decision | Accuracy | Macro F1 | High precision | High recall |
|---|---:|---:|---:|---:|
| Default | 0.717 | 0.631 | 0.444 | 0.400 |
| Threshold | 0.758 | 0.753 | 0.643 | 0.900 |

High-risk test support: 10.
Threshold selected from training out-of-fold probabilities. Small sample results are uncertain.
Full confusion matrices and probability metrics are in reports/model_metrics.json.
Synthetic results do not establish real-world reliability.