"""Academic trend, weakness and what-if helpers."""
import numpy as np
from preprocessing.prepare import FEATURES
from machine_learning.decision import risk_from_probabilities

def decline(previous, current, threshold=8):
    return float(previous)-float(current) >= threshold

def weak_subjects(subjects, threshold=60):
    return subjects.loc[subjects.Subject_Score < threshold].copy()

def simulate(bundle, row, changes):
    """Return model estimates for a hypothetical feature change."""
    if not set(changes).issubset(FEATURES):
        raise ValueError("Unknown feature")
    scenario = row[FEATURES].copy()
    for key, value in changes.items():
        limit = 24 if key == "Study_Hours" else 100
        minimum = -100 if key == "Attendance_Change" else 0
        if not minimum <= value <= limit:
            raise ValueError(f"Invalid value for {key}")
        scenario[key] = value
    import pandas as pd
    x = pd.DataFrame([scenario], columns=FEATURES)
    p = bundle["cls"].predict_proba(x)[0]
    return {"simulated_marks": float(np.clip(bundle["reg"].predict(x)[0],0,100)),
            "simulated_risk": str(risk_from_probabilities(p.reshape(1, -1), bundle["cls"].classes_,
                                                         bundle.get("high_risk_threshold"))[0]),
            "simulated_high_risk_probability": float(p[list(bundle["cls"].classes_).index("High")])}
