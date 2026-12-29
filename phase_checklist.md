# Phase checklist

Run commands from the project root using the environment Python described in README.md.

| Phase | Deliverable | Verification |
|---|---|---|
| 1 Architecture | Folder structure and ten SVG mockups | Open powerbi/mockups |
| 2 Dataset | Five synthetic CSV files | python run.py generate |
| 3 Preprocessing | Validation and features | python run.py prepare |
| 4 Database | SQLite schema and import | python run.py database |
| 5 Models | Fitted pipelines and metrics | python run.py train |
| 6 Prediction | Prediction history | python run.py predict |
| 7 SHAP | Global and individual plots | Inspect reports/shap_*.png |
| 8 Recommendations | Academic action records | Inspect powerbi/data/Recommendations.csv |
| 9 Integration | Report exports | python run.py export |
| 10 Teacher reports | Five layout specifications | Inspect teacher sections of powerbi/visual_guide.md |
| 11 Student reports | Five layout specifications and demo extract | Inspect powerbi/student_demo |
| 12 Tests | Automated checks | python -m pytest -q |
| 13 Documentation | Report and evaluation deck | Open documentation and presentation |
| 14 Integration | Full pipeline and report guide | python run.py all, then rebuild the guide and HTML |

The Power BI pages require manual construction. Desktop rendering, service refresh and authenticated access remain unverified.
