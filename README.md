# EduMonitor AI

**AI-Based Student Performance Prediction and Monitoring System**

A teacher-facing B.Tech project that combines academic predictions, explainable AI and intervention tracking. Built with Python, Streamlit, scikit-learn, SHAP and SQLite.

[Live Streamlit demo](https://studentguard1.streamlit.app/) · [GitHub repository](https://github.com/adityavishwakarma974/STUDENTGUARD-AI)

## Features

| Module | Function |
|---|---|
| Dashboard overview | Filter academic summaries and identify students needing review |
| Student profile | View attendance and assessments, and record dated follow-ups |
| AI risk insights | Inspect predicted marks, risk estimates and SHAP contributions |
| Improvement plans | Save teacher actions, targets, review dates and outcomes |
| What-if simulator | Compare hypothetical inputs with the current prediction |
| Early warnings | Review and resolve automatically generated in-app alerts |
| Model evaluation | Inspect validation results, baselines and held-out confusion matrices |

## Model results

The included demonstration uses 600 synthetic students, with 480 for training and 120 held out for evaluation.

| Metric | Held-out result |
|---|---:|
| Marks MAE | 5.60 |
| Marks RMSE | 7.14 |
| R² | 0.636 |
| High-risk precision | 64.3% |
| High-risk recall | 90.0% |

The high-risk result represents 9 of 10 actual high-risk students in the test set. Results are uncertain with such a small synthetic sample and do not establish real-world performance. See [full metrics](reports/model_metrics.json) and [evaluation summary](documentation/results.md).

## How it works

Academic inputs are processed by trained regression and classification pipelines. The high-risk threshold is selected using out-of-fold training predictions. SHAP explains the model's estimates relative to a reference sample. Teachers can review alerts, record follow-ups and track intervention outcomes.

Risk bands are based on final marks below 50, 50 to below 70, and 70 or higher. Predictions and what-if scenarios are estimates. SHAP contributions do not establish causation.

## Run locally on Windows

Open PowerShell in the project folder containing `app.py` and `requirements.txt`, then run each command separately.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit. The included model and database allow a quick start.

To retrain and regenerate the synthetic demonstration in a separate copy, run

```powershell
.\.venv\Scripts\python.exe run.py all
```

To run tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Project structure

```text
app.py                 Streamlit application
run.py                 Training and processing commands
pipeline.py            Predictions and explanations
machine_learning/      Model training and risk decisions
monitoring/            Alerts, observations and teacher plans
preprocessing/         Input preparation
explainability/        SHAP explanations
recommendation/        Academic action rules
database/              SQLite database and schema
models/                Saved model bundle
data/                  Synthetic academic data
reports/               Evaluation results and plots
powerbi/               Power BI exports and resources
tests/                 Automated tests
```

## Deployment and limitations

Deploy `app.py` from the repository's `main` branch on Streamlit Community Cloud. Keep the included dependencies, database, model and supporting packages at the repository root.

The demo uses synthetic records. SQLite changes on ephemeral hosted storage may be lost on restart. Durable online records require persistent storage. Teacher review is essential, and model outputs should not determine grades or penalties.

## Author

Aditya Vishwakarma · [GitHub](https://github.com/adityavishwakarma974)

## License

MIT. See [LICENSE](LICENSE).
