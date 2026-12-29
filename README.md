# StudentGuard AI

AI-Based Student Performance Prediction and Early Warning System

This university demonstration predicts final marks and academic risk from synthetic historical records. It includes trained models, a SQLite database, SHAP explanations, recommendations, report exports and a PowerPoint evaluation deck. All student names and records are synthetic.

## Windows and VS Code setup

Install Python 3.11 or newer and VS Code. Open the StudentGuard_AI folder in VS Code and open a PowerShell terminal in that folder. Create an environment and install dependencies using the commands below.

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe run.py all
& .\.venv\Scripts\python.exe -m powerbi.build_guide
& .\.venv\Scripts\python.exe -m analytics.visualize
& .\.venv\Scripts\python.exe -m pytest -q
```

Select the environment through **Python: Select Interpreter** in the VS Code command palette. The commands invoke its interpreter directly and do not require activation. Existing generated artifacts allow you to inspect the project immediately.

## Demonstration

1. Open reports/model_metrics.json and compare the models. The held-out high-risk recall is low, so predictions require human review.
2. Open reports/analytics.html for interactive aggregate charts.
3. Inspect the SHAP global and waterfall PNGs in reports/.
4. Open powerbi/mockups/ for the ten proposed page layouts. Follow powerbi/visual_guide.md and documentation/powerbi_setup.md to construct reports in Power BI Desktop.
5. Run a hypothetical scenario using the command below. The output is a simulation and does not establish an intervention effect.

```powershell
& .\.venv\Scripts\python.exe run.py simulate --student SG0001 --attendance 90
```

## Project commands

Run each command from this folder with the environment's Python executable. The step name follows `run.py`.

| Step | Action |
|---|---|
| generate | Generate the five deterministic synthetic CSVs |
| prepare | Validate inputs and assemble training features |
| database | Initialize and import records into SQLite |
| train | Compare models and save the selected fitted pipelines |
| predict | Append predictions, explanations and recommendations, then export |
| export | Refresh Power BI CSV exports from SQLite |
| all | Run generation through prediction |
| simulate | Estimate a hypothetical attendance scenario |

The database import skips existing student records. For an independent fresh experiment, copy the project to a new folder and remove the copied database before importing. Keep the original database if prediction history matters. Repeated prediction runs append history. Regenerate the visual guide and HTML after exporting.

## Folder guide

| Folder | Contents |
|---|---|
| data | Synthetic generator and five generated CSV files |
| preprocessing | Validation, aggregation and feature definitions |
| database | SQL schema, SQLite file and data operations |
| machine_learning | Training and evaluation code |
| models | Saved fitted model pipelines and background data |
| explainability | SHAP computation and plots |
| recommendation | Academic recommendation rules |
| analytics | Trend, simulation, visualization and mockup utilities |
| powerbi | CSV exports, DAX, SQL, page specifications and mockups |
| reports | Evaluation metrics, SHAP plots and interactive HTML |
| tests | Automated academic pipeline checks |
| documentation | Project report, setup and verification guides |

The Python directories contain executable source files. Edit the corresponding file in place using VS Code. The generated data and model files are outputs and should be regenerated after changes to their inputs.

## Scope and limitations

Power BI Desktop report files are not included. The supplied layouts, data, DAX and visual specifications support manual assembly. Student pages use a separate single-student synthetic extract for demonstration. Authenticated student and teacher access controls have not been implemented or verified. Do not deploy the full student dataset to students or treat the demo extract as an access-control mechanism. Institutional review and a separately implemented access-control solution are required before using real records.


## Streamlit website

Run `python -m pip install -r requirements.txt`, then `python -m streamlit run app.py`.
For Community Cloud, select this repository, branch `main`, and entrypoint `app.py`.
