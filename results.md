# Measured results

Evaluation uses the 120-student held-out synthetic sample.

## Regression

| Model | CV MAE | Test MAE | Test RMSE | Test R² |
|---|---:|---:|---:|---:|
| Linear Regression | 5.93 | 5.60 | 7.14 | 0.636 |
| Random Forest | 6.30 | 6.09 | 7.84 | 0.562 |
| Gradient Boosting | 6.27 | 5.78 | 7.54 | 0.595 |

## Classification

| Model | CV macro F1 | Accuracy | Macro precision | Macro recall | Macro F1 | High recall |
|---|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.677 | 0.725 | 0.652 | 0.553 | 0.557 | 0.100 |
| Decision Tree | 0.560 | 0.667 | 0.446 | 0.483 | 0.464 | 0.000 |
| Random Forest | 0.632 | 0.725 | 0.485 | 0.527 | 0.504 | 0.000 |
| Gradient Boosting | 0.609 | 0.717 | 0.645 | 0.546 | 0.551 | 0.100 |

## Selection

Regression uses Linear Regression. Classification uses Logistic Regression. Selection follows training cross-validation.

The high-risk recall is low. Overall accuracy alone can obscure missed students. Confusion matrices with label order are in reports/model_metrics.json. Results from synthetic data do not establish real-world performance.