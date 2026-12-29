"""Validate and aggregate historical inputs at the end of month four."""
from pathlib import Path
import pandas as pd
from sklearn.impute import SimpleImputer

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ["Attendance_Percentage","Internal_Marks","Assignment_Score","Practical_Marks",
            "Previous_Semester_Percentage","Quiz_Average","Study_Hours","Attendance_Change"]

def risk_label(marks):
    return pd.cut(marks, [-float("inf"), 50, 70, float("inf")],
                  labels=["High", "Medium", "Low"], right=False).astype(str)

def load_inputs(folder=None):
    folder = Path(folder or ROOT / "data" / "generated")
    s = pd.read_csv(folder / "students.csv")
    a = pd.read_csv(folder / "attendance.csv")
    m = pd.read_csv(folder / "assessments.csv")
    if s.Student_ID.duplicated().any() or a.duplicated(["Student_ID","Month"]).any() or m.duplicated(["Student_ID","Subject"]).any():
        raise ValueError("Duplicate academic records")
    ids = set(s.Student_ID)
    if not set(a.Student_ID).issubset(ids) or not set(m.Student_ID).issubset(ids):
        raise ValueError("Unknown student ID")
    if not a.Month.isin([1,2,3,4]).all():
        raise ValueError("Attendance outside prediction window")
    for frame, cols in [(a, ["Attendance_Percentage"]), (m, ["Internal_Marks","Assignment_Score","Practical_Marks","Quiz_Average"]),
                         (s, ["Previous_Semester_Percentage"])]:
        for col in cols:
            if not frame[col].dropna().between(0,100).all():
                raise ValueError(f"{col} outside 0–100")
    if not s.Study_Hours.dropna().between(0, 24).all():
        raise ValueError("Study hours outside 0–24")
    av = a.groupby("Student_ID").Attendance_Percentage.mean()
    pivot = a.pivot(index="Student_ID", columns="Month", values="Attendance_Percentage").reindex(columns=[1,2,3,4])
    change = pivot[4] - pivot[1]
    agg = m.groupby("Student_ID")[["Internal_Marks","Assignment_Score","Practical_Marks","Quiz_Average"]].mean()
    return s.set_index("Student_ID").join(av).join(agg).join(change.rename("Attendance_Change")).reset_index()

def load_training(folder=None):
    folder = Path(folder or ROOT / "data" / "generated")
    inputs = load_inputs(folder)
    finals = pd.read_csv(folder / "final_results.csv")
    if finals.Student_ID.duplicated().any() or not finals.Final_Exam_Marks.between(0,100).all():
        raise ValueError("Invalid final results")
    joined = inputs.merge(finals, on="Student_ID", validate="one_to_one")
    if len(joined) != len(inputs):
        raise ValueError("Missing final results")
    joined["Risk"] = risk_label(joined.Final_Exam_Marks)
    return joined
