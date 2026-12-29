# EduMonitor AI

AI-Based Student Performance Prediction and Monitoring System

A teacher-facing B.Tech project using Streamlit, scikit-learn, SHAP and SQLite. The included records are synthetic and intended for demonstration.

## Run locally on Windows

Open PowerShell in this project folder. Run each command separately.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The included database and trained model allow a quick start. If you need to regenerate the synthetic demonstration from scratch in a separate project copy, run:

```powershell
.\.venv\Scripts\python.exe run.py all
```

This retrains models and computes SHAP explanations and can take several minutes. Keep a copy of any teacher records before regenerating data. Training alone can be run with `python run.py train`, followed by `python run.py predict` to refresh stored predictions.

## Teacher workflow

1. **Overview** shows class filters and academic indicators.
2. **Student profile** shows existing assessments and attendance. Record a dated follow-up to score the student again and save a prediction snapshot.
3. **Risk insights** shows model estimates and SHAP contributions relative to a reference sample.
4. **Improvement plans** suggests actions and lets a teacher save targets, review dates and outcomes.
5. **What-if simulator** compares hypothetical inputs with the current prediction without saving changes.
6. **Early warnings** shows automatically generated in-app alerts. Review or resolve each alert.
7. **Model evaluation** displays validation results and held-out metrics, including confusion matrices.

## ML methodology

The pipeline predicts final marks with regression and categorizes risk using final-mark bands below 50, 50 to below 70, and 70 or higher. Inputs are academic indicators available before the final exam. Models are compared with three-fold cross-validation on the training partition. The selected classifier's high-risk threshold is tuned on out-of-fold training predictions using F2 with a target precision floor of 0.25. The held-out set is used for reporting. The model comparison and threshold selection share the training partition, so a larger independent validation study is needed.

See `reports/model_metrics.json` and `documentation/results.md` for the latest measured results. Risk probabilities are model estimates and have not been independently calibrated. The test set is small and synthetic. It cannot establish real-world accuracy or performance across semesters. SHAP contributions and what-if estimates describe the model and do not establish causal effects.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Streamlit Community Cloud

Push the project contents so that `app.py`, `requirements.txt`, `database/`, `models/`, and the supporting Python packages and data are at the repository root. In Streamlit Community Cloud choose `app.py` as the entry point. Use a Python version compatible with the pinned dependencies and the saved model. SQLite writes on hosted ephemeral storage may be lost on restart. Use a persistent database for durable online teacher records. Keep the public demo synthetic.

## Project resources

- `machine_learning/` — model training, evaluation and risk decisions
- `monitoring/` — dated follow-ups, alerts and teacher plans
- `explainability/` — SHAP explanations
- `recommendation/` — transparent academic action rules
- `database/` — SQLite schema, storage and demonstration database
- `powerbi/` — existing Power BI exports and supporting resources
- `documentation/` — existing project documentation and evaluation results
