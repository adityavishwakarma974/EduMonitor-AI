"""Write a readable summary of measured model evaluation results."""
import json
from preprocessing.prepare import ROOT

def main():
    m = json.loads((ROOT/"reports"/"model_metrics.json").read_text(encoding="utf-8"))
    lines = ["# Measured results", "", "Evaluation uses the 120-student held-out synthetic sample.", "",
             "## Regression", "", "| Model | CV MAE | Test MAE | Test RMSE | Test R² |", "|---|---:|---:|---:|---:|"]
    for name,v in m["regression"].items():
        lines.append(f"| {name} | {v['cv_mae']:.2f} | {v['mae']:.2f} | {v['rmse']:.2f} | {v['r2']:.3f} |")
    lines += ["", "## Classification", "", "| Model | CV macro F1 | Accuracy | Macro precision | Macro recall | Macro F1 | High recall |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for name,v in m["classification"].items():
        lines.append(f"| {name} | {v['cv_macro_f1']:.3f} | {v['accuracy']:.3f} | {v['precision_macro']:.3f} | {v['recall_macro']:.3f} | {v['f1_macro']:.3f} | {v['high_risk_recall']:.3f} |")
    lines += ["", "## Selection", "", f"Regression uses {m['selection']['regression']}. Classification uses {m['selection']['classification']}. Selection follows training cross-validation.",
              "", "The high-risk recall is low. Overall accuracy alone can obscure missed students. Confusion matrices with label order are in reports/model_metrics.json. Results from synthetic data do not establish real-world performance."]
    (ROOT/"documentation"/"results.md").write_text("\n".join(lines), encoding="utf-8")

if __name__ == "__main__":
    main()
