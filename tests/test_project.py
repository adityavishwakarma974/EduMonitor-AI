from pathlib import Path
import json
import sqlite3
import joblib
import numpy as np
import pandas as pd
import pytest
from data.generate import generate
from preprocessing.prepare import ROOT, FEATURES, load_inputs, load_training, risk_label
from database.store import initialize, insert_record, change_record, delete_record, connect
from recommendation.engine import recommend
from analytics.tools import decline, weak_subjects, simulate

@pytest.fixture(scope="module")
def training():
    return load_training()

@pytest.fixture(scope="module")
def bundle():
    return joblib.load(ROOT/"models"/"bundle.joblib")

def test_generation(tmp_path):
    generate(500, 7, tmp_path)
    assert len(load_training(tmp_path)) == 500
    assert len(list(tmp_path.glob("*.csv"))) == 5

def test_minimum_count(tmp_path):
    with pytest.raises(ValueError):
        generate(499, out=tmp_path)

def test_features_exclude_target(training):
    assert "Final_Exam_Marks" not in FEATURES and "Risk" not in FEATURES
    assert training.Student_ID.is_unique
    assert len(training) >= 500

def test_duplicate_rejected(tmp_path):
    generate(500, 7, tmp_path)
    p = tmp_path/"attendance.csv"
    a = pd.read_csv(p)
    pd.concat([a,a.iloc[:1]]).to_csv(p,index=False)
    with pytest.raises(ValueError, match="Duplicate"):
        load_inputs(tmp_path)

def test_invalid_marks_rejected(tmp_path):
    generate(500, 7, tmp_path)
    p = tmp_path/"assessments.csv"
    a = pd.read_csv(p)
    a.loc[0,"Internal_Marks"] = 101
    a.to_csv(p,index=False)
    with pytest.raises(ValueError, match="outside"):
        load_inputs(tmp_path)

def test_missing_input_imputed(tmp_path, bundle):
    generate(500, 7, tmp_path)
    p = tmp_path/"students.csv"
    s = pd.read_csv(p)
    s.loc[0,"Study_Hours"] = np.nan
    s.to_csv(p,index=False)
    x = load_inputs(tmp_path)[FEATURES]
    assert np.isfinite(bundle["reg"].predict(x)).all()

def test_database_crud(tmp_path):
    db = tmp_path/"test.sqlite"
    initialize(db)
    ident = insert_record("Students", {"Student_ID":"T1","Student_Name":"Synthetic","Course":"CS",
        "Department":"CS","Semester":2,"Section":"A"}, db)
    assert ident is not None
    assert change_record("Students","Student_ID","T1",{"Section":"B"},db) == 1
    with connect(db) as con:
        assert con.execute("SELECT Section FROM Students").fetchone()[0] == "B"
    assert delete_record("Students","Student_ID","T1",db) == 1

def test_database_validation(tmp_path):
    db = tmp_path/"test.sqlite"
    initialize(db)
    with pytest.raises(sqlite3.IntegrityError):
        insert_record("Attendance", {"Student_ID":"missing","Month":1,"Attendance_Percentage":70},db)

def test_prediction_and_risk(training, bundle):
    x = training[FEATURES]
    assert np.isfinite(bundle["reg"].predict(x)).all()
    p = bundle["cls"].predict_proba(x)
    assert np.allclose(p.sum(axis=1),1)
    assert set(bundle["cls"].classes_) == {"Low","Medium","High"}
    assert list(risk_label(pd.Series([49,50,69,70]))) == ["High","Medium","Medium","Low"]

def test_shap(bundle, training):
    from explainability.explain import explain
    x = training.iloc[:2]
    reg, risk = explain(bundle,x,background_size=3)
    assert reg.values.shape == (2,len(FEATURES))
    assert risk.values.shape == (2,len(FEATURES))
    assert np.allclose(reg.base_values + reg.values.sum(axis=1),bundle["reg"].predict(x[FEATURES]),atol=1e-5)

def test_recommendations(training):
    row = training.iloc[0].copy()
    row["Attendance_Percentage"] = 60
    subjects = pd.DataFrame({"Subject":["Programming"],"Subject_Score":[45]})
    plans = recommend(row,subjects)
    assert any(reason == "Attendance" for reason,_ in plans)
    assert any(reason == "Subject weakness" for reason,_ in plans)

def test_analytics(training,bundle):
    assert decline(80,70)
    assert len(weak_subjects(pd.DataFrame({"Subject_Score":[45,80]}))) == 1
    result = simulate(bundle,training.iloc[0],{"Attendance_Percentage":90})
    assert 0 <= result["simulated_high_risk_probability"] <= 1
    with pytest.raises(ValueError):
        simulate(bundle,training.iloc[0],{"Attendance_Percentage":101})

def test_report_grains():
    d = ROOT/"powerbi"/"data"
    s = pd.read_csv(d/"Student_Summary.csv")
    assert s.Student_ID.is_unique and s.Prediction_ID.is_unique
    for name in ["Attendance","Assessments","Interventions","Teacher_Feedback","Academic_Trend"]:
        assert set(pd.read_csv(d/f"{name}.csv").Student_ID).issubset(set(s.Student_ID))
    for name in ["Explanations","Recommendations"]:
        assert set(pd.read_csv(d/f"{name}.csv").Prediction_ID).issubset(set(s.Prediction_ID))

def test_demo_extract_is_single_student():
    d = ROOT/"powerbi"/"student_demo"
    s = pd.read_csv(d/"Student_Summary.csv")
    assert len(s) == 1
    for p in d.glob("*.csv"):
        f = pd.read_csv(p)
        if "Student_ID" in f:
            assert set(f.Student_ID).issubset(set(s.Student_ID))

def test_report_filter_totals():
    s = pd.read_csv(ROOT/"powerbi"/"data"/"Student_Summary.csv")
    assert sum(len(s[s.Risk == risk]) for risk in ["High","Medium","Low"]) == len(s)
    assert s.groupby(["Department","Semester"]).size().sum() == len(s)
