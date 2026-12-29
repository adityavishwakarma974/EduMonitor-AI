"""SHAP permutation explanations in predicted marks and high-risk probability units."""
import numpy as np
import pandas as pd
from preprocessing.prepare import FEATURES

def explain(bundle, frame, background_size=20):
    import shap
    background = bundle["background"].iloc[:background_size]
    high_index = list(bundle["cls"].classes_).index("High")
    def as_frame(x):
        return pd.DataFrame(x, columns=FEATURES)
    def marks(x):
        return bundle["reg"].predict(as_frame(x))
    def high(x):
        return bundle["cls"].predict_proba(as_frame(x))[:,high_index]
    masker = shap.maskers.Independent(background, max_samples=len(background))
    n = len(FEATURES)
    reg_exp = shap.Explainer(marks, masker, algorithm="permutation", seed=42)(
        frame[FEATURES], max_evals=2*n+1, silent=True)
    risk_exp = shap.Explainer(high, masker, algorithm="permutation", seed=42)(
        frame[FEATURES], max_evals=2*n+1, silent=True)
    return reg_exp, risk_exp

def explanation_rows(frame, reg_exp, risk_exp):
    rows = []
    for i, sid in enumerate(frame.Student_ID):
        for j, feature in enumerate(FEATURES):
            rows.append({"Student_ID": sid, "Feature": feature, "Feature_Value": float(frame.iloc[i][feature]),
                         "Marks_Impact": float(reg_exp.values[i,j]), "High_Risk_Impact": float(risk_exp.values[i,j])})
    return pd.DataFrame(rows)

def save_plots(frame, reg_exp, risk_exp, root, student_index=0):
    import shap
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    folder = root/"reports"
    folder.mkdir(exist_ok=True)
    for name, exp in [("marks",reg_exp),("risk",risk_exp)]:
        shap.plots.bar(exp, show=False)
        plt.tight_layout()
        plt.savefig(folder/f"shap_global_{name}.png", dpi=150, bbox_inches="tight")
        plt.close()
        shap.plots.waterfall(exp[student_index], show=False)
        plt.tight_layout()
        plt.savefig(folder/f"shap_waterfall_{name}.png", dpi=150, bbox_inches="tight")
        plt.close()
