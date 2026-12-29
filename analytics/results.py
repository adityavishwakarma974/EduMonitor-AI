"""Write a readable summary of the latest model evaluation."""
import json
from preprocessing.prepare import ROOT


def main():
    m = json.loads((ROOT/"reports"/"model_metrics.json").read_text(encoding="utf-8"))
    h = m["holdout"]
    lines = ["# EduMonitor AI model evaluation", "",
        "Synthetic data only. The test set is a stratified student holdout, not a temporal validation.",
        "", f"Selected regression: {m['selection']['regression']}",
        f"Selected classifier: {m['selection']['classification']}",
        f"High-risk threshold: {m['selection']['high_risk_threshold']:.2f}", "",
        "## Held-out marks prediction", "",
        f"MAE: {h['regression']['mae']:.2f}",
        f"RMSE: {h['regression']['rmse']:.2f}",
        f"R²: {h['regression']['r2']:.3f}",
        f"Previous-semester baseline MAE: {h['previous_marks_baseline_mae']:.2f}", "",
        "## Held-out risk classification", "",
        "| Decision | Accuracy | Macro F1 | High precision | High recall |",
        "|---|---:|---:|---:|---:|"]
    for label, key in [("Default","default_risk"),("Threshold","tuned_risk")]:
        v = h[key]
        lines.append(f"| {label} | {v['accuracy']:.3f} | {v['f1_macro']:.3f} | {v['high_risk_precision']:.3f} | {v['high_risk_recall']:.3f} |")
    lines += ["", f"High-risk test support: {h['tuned_risk']['high_risk_support']}.",
        "Threshold selected from training out-of-fold probabilities. Small sample results are uncertain.",
        "Full confusion matrices and probability metrics are in reports/model_metrics.json.",
        "Synthetic results do not establish real-world reliability."]
    (ROOT/"documentation"/"results.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
