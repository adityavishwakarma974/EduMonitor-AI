"""Persistent teacher actions, dated observations and idempotent early warnings."""
import json
from datetime import date, datetime, timezone
import sqlite3

import joblib
import numpy as np
import pandas as pd

from database.store import DB
from preprocessing.prepare import ROOT, FEATURES, load_inputs
from machine_learning.decision import risk_from_probabilities
from recommendation.engine import recommend


def now():
    return datetime.now(timezone.utc).isoformat()


def connection(path=DB):
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con


def initialize(path=DB):
    with connection(path) as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS Monitoring_Alerts (
          Alert_ID INTEGER PRIMARY KEY, Student_ID TEXT NOT NULL REFERENCES Students(Student_ID),
          Prediction_ID INTEGER NOT NULL UNIQUE REFERENCES Predictions(Prediction_ID),
          Priority TEXT NOT NULL, Reason TEXT NOT NULL, Created_At TEXT NOT NULL,
          Status TEXT NOT NULL DEFAULT 'New' CHECK(Status IN ('New','Reviewed','Resolved','Superseded')),
          Reviewed_At TEXT);
        CREATE TABLE IF NOT EXISTS Monitoring_Observations (
          Observation_ID INTEGER PRIMARY KEY, Student_ID TEXT NOT NULL REFERENCES Students(Student_ID),
          Observed_On TEXT NOT NULL, Features_JSON TEXT NOT NULL,
          Prediction_ID INTEGER NOT NULL REFERENCES Predictions(Prediction_ID),
          UNIQUE(Student_ID, Observed_On));
        CREATE TABLE IF NOT EXISTS Teacher_Plans (
          Plan_ID INTEGER PRIMARY KEY, Student_ID TEXT NOT NULL REFERENCES Students(Student_ID),
          Action TEXT NOT NULL, Target TEXT NOT NULL, Start_Date TEXT NOT NULL, Review_Date TEXT NOT NULL,
          Status TEXT NOT NULL CHECK(Status IN ('Planned','In progress','Completed')),
          Before_Marks REAL, After_Marks REAL, Outcome TEXT);
        """)


def sync_alerts(path=DB):
    initialize(path)
    with connection(path) as con:
        rows = con.execute("""SELECT Student_ID, Prediction_ID, Risk, High_Risk_Probability,
            Attendance_Percentage, Internal_Marks FROM Student_Summary
            WHERE Prediction_ID IS NOT NULL""").fetchall()
        for r in rows:
            pid, sid = r["Prediction_ID"], r["Student_ID"]
            observed = con.execute("""SELECT Features_JSON FROM Monitoring_Observations
                WHERE Student_ID=? ORDER BY Observed_On DESC LIMIT 1""", (sid,)).fetchone()
            features = json.loads(observed[0]) if observed else {}
            attendance = features.get("Attendance_Percentage", r["Attendance_Percentage"])
            internal = features.get("Internal_Marks", r["Internal_Marks"])
            con.execute("""UPDATE Monitoring_Alerts SET Status='Superseded'
                WHERE Student_ID=? AND Prediction_ID<>? AND Status IN ('New','Reviewed')""", (sid,pid))
            reasons = []
            if r["Risk"] == "High":
                reasons.append("Model flags high risk")
            if attendance is not None and attendance < 75:
                reasons.append("Attendance below 75%")
            if internal is not None and internal < 60:
                reasons.append("Internal marks below 60")
            if reasons:
                con.execute("""INSERT OR IGNORE INTO Monitoring_Alerts
                    (Student_ID,Prediction_ID,Priority,Reason,Created_At) VALUES (?,?,?,?,?)""",
                    (sid,pid,"High" if r["Risk"] == "High" else "Review", "; ".join(reasons),now()))


def read_table(name, path=DB):
    if name not in {"Monitoring_Alerts","Monitoring_Observations","Teacher_Plans"}:
        raise ValueError("Unknown monitoring table")
    initialize(path)
    with connection(path) as con:
        return pd.read_sql_query("SELECT * FROM " + name, con)


def update_alert(alert_id, status, path=DB):
    if status not in {"Reviewed", "Resolved"}:
        raise ValueError("Invalid alert status")
    with connection(path) as con:
        con.execute("""UPDATE Monitoring_Alerts SET Status=?, Reviewed_At=?
            WHERE Alert_ID=? AND Status IN ('New','Reviewed')""", (status,now(),alert_id))


def improvement_comparison(sid, path=DB):
    """Compare the original prediction with the latest dated follow-up, when available."""
    initialize(path)
    with connection(path) as con:
        observations = con.execute("""SELECT Observed_On, Features_JSON, Prediction_ID
            FROM Monitoring_Observations WHERE Student_ID=? ORDER BY Observed_On""", (sid,)).fetchall()
        if not observations:
            return None
        before = con.execute("""SELECT Predicted_Marks, Risk FROM Predictions
            WHERE Student_ID=? AND Prediction_ID < ? ORDER BY Prediction_ID DESC LIMIT 1""",
            (sid, observations[0]['Prediction_ID'])).fetchone()
        after = con.execute("SELECT Predicted_Marks, Risk FROM Predictions WHERE Prediction_ID=?",
                            (observations[-1]['Prediction_ID'],)).fetchone()
        original = con.execute("SELECT AVG(Attendance_Percentage) FROM Attendance WHERE Student_ID=?",
                               (sid,)).fetchone()[0]
        if before is None or after is None or original is None:
            return None
        latest = json.loads(observations[-1]['Features_JSON'])
        return {"before_attendance": original, "after_attendance": latest['Attendance_Percentage'],
                "before_marks": before['Predicted_Marks'], "after_marks": after['Predicted_Marks'],
                "before_risk": before['Risk'], "after_risk": after['Risk'],
                "date": observations[-1]['Observed_On']}


def add_plan(sid, action, target, start, review, before, path=DB):
    initialize(path)
    if not action.strip() or not target.strip() or review < start:
        raise ValueError("Enter an action, target and a review date on or after the start date.")
    with connection(path) as con:
        con.execute("""INSERT INTO Teacher_Plans
          (Student_ID,Action,Target,Start_Date,Review_Date,Status,Before_Marks)
          VALUES (?,?,?,?,?,'Planned',?)""", (sid,action.strip(),target.strip(),str(start),str(review),before))


def update_plan(plan_id, status, after, outcome, path=DB):
    if status not in {"Planned","In progress","Completed"} or not 0 <= after <= 100:
        raise ValueError("Invalid plan update")
    with connection(path) as con:
        con.execute("UPDATE Teacher_Plans SET Status=?,After_Marks=?,Outcome=? WHERE Plan_ID=?",
                    (status,after,outcome,plan_id))


def record_observation(sid, observed_on, attendance, internal, quiz, path=DB):
    """Score a dated snapshot using the saved model and preserve its inputs."""
    initialize(path)
    if observed_on > date.today() or not all(0 <= x <= 100 for x in (attendance, internal, quiz)):
        raise ValueError("Use a past or current date and values from 0 to 100.")
    base = load_inputs().set_index("Student_ID").loc[sid].copy()
    with connection(path) as con:
        latest = con.execute("""SELECT Observed_On,Features_JSON FROM Monitoring_Observations
            WHERE Student_ID=? ORDER BY Observed_On DESC LIMIT 1""", (sid,)).fetchone()
        if latest:
            if str(observed_on) <= latest["Observed_On"]:
                raise ValueError("New observations must be later than the previous recorded observation.")
            base[FEATURES] = pd.Series(json.loads(latest["Features_JSON"]))
        first = con.execute("SELECT Attendance_Percentage FROM Attendance WHERE Student_ID=? ORDER BY Month LIMIT 1",
                            (sid,)).fetchone()
        base["Attendance_Percentage"] = attendance
        base["Internal_Marks"] = internal
        base["Quiz_Average"] = quiz
        base["Attendance_Change"] = attendance - (first[0] if first else attendance)
        bundle = joblib.load(ROOT/"models"/"bundle.joblib")
        x = pd.DataFrame([base[FEATURES]], columns=FEATURES)
        probs = bundle["cls"].predict_proba(x)
        risk = str(risk_from_probabilities(probs,bundle["cls"].classes_,bundle.get("high_risk_threshold"))[0])
        marks = float(np.clip(bundle["reg"].predict(x)[0],0,100))
        hi = list(bundle["cls"].classes_).index("High")
        pid = con.execute("""INSERT INTO Predictions
           (Student_ID,Run_Date,Predicted_Marks,Risk,High_Risk_Probability,Regression_Model,Classification_Model)
           VALUES (?,?,?,?,?,?,?)""", (sid,now(),marks,risk,float(probs[0,hi]),bundle["reg_name"],bundle["cls_name"])).lastrowid
        con.execute("""INSERT INTO Monitoring_Observations
            (Student_ID,Observed_On,Features_JSON,Prediction_ID) VALUES (?,?,?,?)""",
            (sid,str(observed_on),json.dumps({k:float(base[k]) for k in FEATURES}),pid))
        subjects = pd.read_sql_query("""SELECT Subject,
            (Internal_Marks+Assignment_Score+Practical_Marks)/3.0 AS Subject_Score
            FROM Assessments WHERE Student_ID=?""", con, params=(sid,))
        con.executemany("INSERT INTO Recommendations (Prediction_ID,Reason,Recommendation) VALUES (?,?,?)",
                        [(pid,a,b) for a,b in recommend(base,subjects)])
        from explainability.explain import explain, explanation_rows
        clean = x.copy()
        clean["Student_ID"] = sid
        clean[FEATURES] = bundle["reg"].steps[0][1].transform(x)
        reg, risk_exp = explain(bundle,clean)
        rows = explanation_rows(clean,reg,risk_exp)
        con.executemany("""INSERT INTO Explanations
            (Prediction_ID,Feature,Feature_Value,Marks_Impact,High_Risk_Impact) VALUES (?,?,?,?,?)""",
            [(pid,r.Feature,r.Feature_Value,r.Marks_Impact,r.High_Risk_Impact) for r in rows.itertuples()])
    sync_alerts(path)
    return pid
