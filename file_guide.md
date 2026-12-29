# File guide

All paths below are relative to the project folder. Edit the named source file directly in VS Code.

## Entry points

| File | Purpose |
|---|---|
| README.md | Setup, demonstration and command reference |
| requirements.txt | Python dependency list |
| run.py | Command-line entry point |
| pipeline.py | Prediction, SHAP, recommendation and persistence orchestration |

Each Python package contains an `__init__.py` file that identifies the package.

## Data and processing

| File | Purpose |
|---|---|
| data/generate.py | Deterministic synthetic data generator |
| data/generated/students.csv | Student demographics and previous academic indicators |
| data/generated/attendance.csv | Monthly attendance observations |
| data/generated/assessments.csv | Subject assessment components |
| data/generated/subject_performance.csv | Combined subject scores |
| data/generated/final_results.csv | Historical final marks used as targets |
| preprocessing/prepare.py | Input validation, aggregation, features and risk labels |
| database/schema.sql | Tables, constraints, indexes and report views |
| database/store.py | Database operations and report exports |
| database/studentguard.sqlite | Populated demonstration database |
| machine_learning/train.py | Training, cross-validation and evaluation |
| models/bundle.joblib | Selected fitted pipelines and explanation background |
| explainability/explain.py | SHAP attribution and plots |
| recommendation/engine.py | Academic recommendation rules |
| analytics/tools.py | Decline, weakness and simulation functions |
| analytics/visualize.py | Interactive aggregate HTML report |
| analytics/create_mockups.py | Ten schematic report layouts |
| analytics/results.py | Readable evaluation summary |

## Reports and Power BI

| File or group | Purpose |
|---|---|
| reports/model_metrics.json | Measured metrics and confusion matrices |
| reports/shap_global_marks.png, shap_global_risk.png | Global feature attribution |
| reports/shap_waterfall_marks.png, shap_waterfall_risk.png | Individual attribution plots |
| reports/analytics.html | Interactive aggregate charts |
| powerbi/build_guide.py | Generates page specifications and the demo extract |
| powerbi/visual_guide.md | Visual types, field wells and filters for ten pages |
| powerbi/measures.dax | DAX expressions for the report |
| powerbi/queries.sql | SQL examples for report data |
| powerbi/mockups/Teacher_1.svg through Teacher_5.svg | Teacher page layout previews |
| powerbi/mockups/Student_1.svg through Student_5.svg | Student page layout previews |
| powerbi/data/*.csv | Teacher and analytical report tables exported from SQLite |
| powerbi/student_demo/*.csv | One synthetic student's demonstration tables |

The report CSV stems correspond to table names. Student_Summary is the current one-row-per-student view. Attendance and Assessments contain repeated student IDs at monthly and subject grain. Predictions contains history. Latest_Predictions contains the latest row per student. Explanations and Recommendations refer to the latest prediction IDs. Interventions and Teacher_Feedback hold follow-up records. Academic_Trend contains two descriptive score periods. Subjects lists subject names.

## Verification and documentation

| File | Purpose |
|---|---|
| tests/test_project.py | Automated pipeline and report-data checks |
| documentation/project_report.md | University project report and diagrams |
| documentation/results.md | Readable model evaluation tables |
| documentation/powerbi_setup.md | Manual report construction and refresh instructions |
| documentation/phase_checklist.md | Phase-by-phase verification commands |
| documentation/StudentGuard_Evaluation.pptx | Fifteen-slide evaluation presentation |
| documentation/file_guide.md | This file |
