"""SQLite persistence and report exports."""
from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "studentguard.sqlite"
TABLES = {"Students","Users","Attendance","Subjects","Assessments","Final_Results","Predictions",
          "Explanations","Interventions","Teacher_Feedback","Recommendations"}

def connect(path=DB):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys=ON")
    return con

def initialize(path=DB):
    with connect(path) as con:
        con.executescript((ROOT/"database"/"schema.sql").read_text(encoding="utf-8"))

def insert_record(table, values, path=DB):
    if table not in TABLES or not values:
        raise ValueError("Unknown table or empty record")
    with connect(path) as con:
        cols = {r[1] for r in con.execute(f"PRAGMA table_info({table})")}
        if not set(values).issubset(cols):
            raise ValueError("Unknown columns")
        names = list(values)
        sql = f"INSERT INTO {table} ({','.join(names)}) VALUES ({','.join('?' for _ in names)})"
        return con.execute(sql, [values[n] for n in names]).lastrowid

def change_record(table, key, key_value, values, path=DB):
    if table not in TABLES or not values:
        raise ValueError("Unknown table or empty record")
    with connect(path) as con:
        cols = {r[1] for r in con.execute(f"PRAGMA table_info({table})")}
        if key not in cols or not set(values).issubset(cols):
            raise ValueError("Unknown columns")
        return con.execute(f"UPDATE {table} SET " + ",".join(f"{n}=?" for n in values) + f" WHERE {key}=?",
                           [*values.values(),key_value]).rowcount

def delete_record(table, key, key_value, path=DB):
    if table not in TABLES:
        raise ValueError("Unknown table")
    with connect(path) as con:
        cols = {r[1] for r in con.execute(f"PRAGMA table_info({table})")}
        if key not in cols:
            raise ValueError("Unknown column")
        return con.execute(f"DELETE FROM {table} WHERE {key}=?", [key_value]).rowcount

def import_generated(path=DB):
    initialize(path)
    folder = ROOT/"data"/"generated"
    with connect(path) as con:
        if con.execute("SELECT COUNT(*) FROM Students").fetchone()[0]:
            return
        for table, file in [("Students","students"),("Subjects",None),("Attendance","attendance"),
                            ("Assessments","assessments"),("Final_Results","final_results")]:
            frame = (pd.read_csv(folder/"assessments.csv")[["Subject"]].drop_duplicates()
                     if file is None else pd.read_csv(folder/f"{file}.csv"))
            frame.to_sql(table, con, if_exists="append", index=False)

def export_reports(path=DB):
    out = ROOT/"powerbi"/"data"
    out.mkdir(parents=True, exist_ok=True)
    names = ["Student_Summary","Attendance","Assessments","Subjects","Predictions","Latest_Predictions",
             "Interventions","Teacher_Feedback","Recommendations","Explanations"]
    with connect(path) as con:
        for name in names:
            sql = (f"SELECT t.* FROM {name} t JOIN Latest_Predictions p ON p.Prediction_ID=t.Prediction_ID"
                   if name in {"Recommendations","Explanations"} else f"SELECT * FROM {name}")
            pd.read_sql_query(sql, con).to_csv(out/f"{name}.csv", index=False)
        summary = pd.read_sql_query("SELECT * FROM Student_Summary", con)
    trend = pd.concat([
        summary[["Student_ID","Previous_Semester_Percentage"]].rename(columns={"Previous_Semester_Percentage":"Score"}).assign(Period="Previous semester", Period_Order=1),
        summary[["Student_ID","Internal_Marks"]].rename(columns={"Internal_Marks":"Score"}).assign(Period="Current internal", Period_Order=2)
    ], ignore_index=True)
    trend.to_csv(out/"Academic_Trend.csv", index=False)
    return out
