"""Dashboard-only breakdown of the model's existing risk categories."""

import pandas as pd

SAFE_MARKS_THRESHOLD = 85.0
DISPLAY_RISK_ORDER = ("Safe", "Low", "Medium", "High")
DISPLAY_RISK_COLORS = {"Safe": "#52d9bd", "Low": "#72b9ff", "Medium": "#f5b84b", "High": "#ff7085"}


def display_risk(frame: pd.DataFrame) -> pd.Series:
    """Split the model's Low class for display without changing predictions or alerts."""
    labels = frame["Risk"].copy()
    labels.loc[(labels == "Low") & (frame["Predicted_Marks"] >= SAFE_MARKS_THRESHOLD)] = "Safe"
    return labels
