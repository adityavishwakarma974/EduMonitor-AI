"""Generate reproducible synthetic records. No real student data is used."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SUBJECTS = {
    "Computer Science": ["Programming", "Databases", "Networks"],
    "Mathematics": ["Linear Algebra", "Calculus", "Statistics"],
    "Electronics": ["Circuits", "Signals", "Digital Systems"],
}
COURSES = {"Computer Science": "BSc CS", "Mathematics": "BSc Mathematics", "Electronics": "BSc Electronics"}

def generate(count=600, seed=42, out=None):
    if count < 500:
        raise ValueError("At least 500 students are required")
    out = Path(out or ROOT / "data" / "generated")
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)
    students, attendance, assessments, subjects, finals = [], [], [], [], []
    clip = lambda x: round(float(np.clip(x, 0, 100)), 1)
    for i in range(count):
        sid = f"SG{i+1:04d}"
        dept = list(SUBJECTS)[int(rng.integers(3))]
        semester = int(rng.integers(2, 7))
        section = str(rng.choice(["A", "B"]))
        ability = rng.normal(68, 15)
        effort = rng.normal(0, 1)
        previous = clip(ability + rng.normal(0, 7))
        study = round(float(np.clip(2.8 + effort * 1.1 + rng.normal(0, .6), .2, 7)), 1)
        base_att = clip(77 + .45*(ability-65) + 6*effort + rng.normal(0, 8))
        students.append([sid, f"Synthetic Student {i+1:04d}", COURSES[dept], dept, semester, section, previous, study])
        att_values = []
        for month in range(1, 5):
            att = clip(base_att + rng.normal(0, 4) + (month-2.5)*rng.normal(0, 1.8))
            att_values.append(att)
            attendance.append([sid, month, att])
        marks = []
        for subject in SUBJECTS[dept]:
            difficulty = rng.normal(0, 5)
            internal = clip(ability + difficulty + 2*effort + rng.normal(0, 8))
            assignment = clip(ability + 5*effort + rng.normal(0, 9))
            practical = clip(ability + difficulty + rng.normal(0, 10))
            quiz = clip(ability + rng.normal(0, 9))
            assessments.append([sid, subject, internal, assignment, practical, quiz])
            subjects.append([sid, subject, clip(np.mean([internal, assignment, practical, quiz]))])
            marks.append(internal)
        final = clip(.42*np.mean(marks) + .20*previous + .20*np.mean(att_values)
                     + .18*(65 + 8*effort) + rng.normal(0, 7))
        finals.append([sid, final])
    tables = {
        "students": (students, ["Student_ID","Student_Name","Course","Department","Semester","Section","Previous_Semester_Percentage","Study_Hours"]),
        "attendance": (attendance, ["Student_ID","Month","Attendance_Percentage"]),
        "assessments": (assessments, ["Student_ID","Subject","Internal_Marks","Assignment_Score","Practical_Marks","Quiz_Average"]),
        "subject_performance": (subjects, ["Student_ID","Subject","Subject_Score"]),
        "final_results": (finals, ["Student_ID","Final_Exam_Marks"]),
    }
    for name, (rows, columns) in tables.items():
        pd.DataFrame(rows, columns=columns).to_csv(out / f"{name}.csv", index=False)
    return out

if __name__ == "__main__":
    print(generate())
