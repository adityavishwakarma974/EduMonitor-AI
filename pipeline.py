"""Run predictions, explanations and recommendations and export report data."""
from datetime import datetime, timezone, timedelta
import joblib
import json
import numpy as np
import pandas as pd
from preprocessing.prepare import ROOT, FEATURES, load_inputs
from database.store import connect, import_generated, export_reports
from explainability.explain import explain, explanation_rows, save_plots
from recommendation.engine import recommend
from machine_learning.decision import risk_from_probabilities

def predict():
    import_generated()
    bundle = joblib.load(ROOT/"models"/"bundle.joblib")
    frame = load_inputs()
    from monitoring.service import read_table
    observations = read_table("Monitoring_Observations")
    if not observations.empty:
        latest = observations.sort_values("Observed_On").drop_duplicates("Student_ID", keep="last")
        for obs in latest.itertuples():
            values = json.loads(obs.Features_JSON)
            for feature in FEATURES:
                frame.loc[frame.Student_ID == obs.Student_ID, feature] = values[feature]
    # Missing inputs are imputed by the trained pipelines. Explanations use those same values.
    clean = frame.copy()
    clean[FEATURES] = bundle["reg"].steps[0][1].transform(frame[FEATURES])
    marks = np.clip(bundle["reg"].predict(frame[FEATURES]), 0, 100)
    probs = bundle["cls"].predict_proba(frame[FEATURES])
    risks = risk_from_probabilities(probs, bundle["cls"].classes_, bundle.get("high_risk_threshold"))
    hi = list(bundle["cls"].classes_).index("High")
    reg_exp, risk_exp = explain(bundle, clean)
    rows = explanation_rows(clean, reg_exp, risk_exp)
    save_plots(clean, reg_exp, risk_exp, ROOT)
    subjects = pd.read_csv(ROOT/"data"/"generated"/"subject_performance.csv")
    run_date = datetime.now(timezone.utc).isoformat()
    grouped = dict(tuple(rows.groupby("Student_ID")))
    subject_groups = dict(tuple(subjects.groupby("Student_ID")))
    with connect() as con:
        for i, row in clean.iterrows():
            sid = row.Student_ID
            pid = con.execute("""INSERT INTO Predictions
                (Student_ID,Run_Date,Predicted_Marks,Risk,High_Risk_Probability,Regression_Model,Classification_Model)
                VALUES (?,?,?,?,?,?,?)""", (sid,run_date,float(marks[i]),str(risks[i]),float(probs[i,hi]),
                                            bundle["reg_name"],bundle["cls_name"])).lastrowid
            con.executemany("""INSERT INTO Explanations
                (Prediction_ID,Feature,Feature_Value,Marks_Impact,High_Risk_Impact) VALUES (?,?,?,?,?)""",
                [(pid,r.Feature,float(r.Feature_Value),float(r.Marks_Impact),float(r.High_Risk_Impact))
                 for r in grouped[sid].itertuples()])
            con.executemany("INSERT INTO Recommendations (Prediction_ID,Reason,Recommendation) VALUES (?,?,?)",
                [(pid,reason,plan) for reason,plan in recommend(row,subject_groups[sid])])
        if not con.execute("SELECT COUNT(*) FROM Interventions").fetchone()[0]:
            selected = np.flatnonzero(risks != "Low")[:24]
            for k, i in enumerate(selected):
                sid = clean.iloc[i].Student_ID
                before = float(clean.iloc[i].Internal_Marks)
                status = "Completed" if k%3 == 0 else "In progress" if k%3 == 1 else "Planned"
                after = min(100, before + 3 + k%5) if status == "Completed" else None
                date = (datetime.now(timezone.utc).date()+timedelta(days=14)).isoformat()
                con.execute("""INSERT INTO Interventions
                    (Student_ID,Plan,Follow_Up_Date,Status,Before_Marks,After_Marks) VALUES (?,?,?,?,?,?)""",
                    (sid,"Synthetic mentoring and practice plan",date,status,before,after))
                con.execute("INSERT INTO Teacher_Feedback (Student_ID,Feedback_Date,Feedback) VALUES (?,?,?)",
                            (sid,run_date,"Synthetic feedback: review practice exercises at the next meeting."))
    from monitoring.service import sync_alerts
    sync_alerts()
    return export_reports()

if __name__ == "__main__":
    print(predict())
