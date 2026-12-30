import pandas as pd

from analytics.display_risk import display_risk


def test_display_groups_preserve_model_risk():
    frame = pd.DataFrame({"Risk": ["Low", "Low", "Low", "Medium", "High"],
                          "Predicted_Marks": [84.9, 85, 99, 91, 90]})
    assert display_risk(frame).tolist() == ["Low", "Safe", "Safe", "Medium", "High"]
    assert frame.Risk.tolist() == ["Low", "Low", "Low", "Medium", "High"]
