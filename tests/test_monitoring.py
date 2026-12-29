"""Tests for teacher monitoring and risk decisions."""
from datetime import date, timedelta
import shutil
import numpy as np
import pytest

from database.store import DB
from machine_learning.decision import risk_from_probabilities
from monitoring import service as m


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "monitor.sqlite"
    shutil.copy2(DB, path)
    m.initialize(path)
    return path


def test_threshold_decision():
    p = np.array([[.40,.45,.15],[.20,.50,.30]])
    assert list(risk_from_probabilities(p, ["High","Medium","Low"], .37)) == ["High","Medium"]
    assert list(risk_from_probabilities(p, ["High","Medium","Low"])) == ["Medium","Medium"]


def test_alerts_are_idempotent(db):
    m.sync_alerts(db)
    first = m.read_table("Monitoring_Alerts", db)
    assert not first.empty
    aid = int(first.iloc[0].Alert_ID)
    m.update_alert(aid, "Resolved", db)
    m.sync_alerts(db)
    second = m.read_table("Monitoring_Alerts", db)
    assert len(first) == len(second)
    assert second.loc[second.Alert_ID == aid, "Status"].iloc[0] == "Resolved"


def test_plan_review(db):
    m.add_plan("SG0001", "Practice quiz", "Complete two quizzes", date.today(),
               date.today() + timedelta(days=14), 65, db)
    plan = m.read_table("Teacher_Plans", db).iloc[0]
    m.update_plan(int(plan.Plan_ID), "Completed", 72, "Follow-up recorded", db)
    assert m.read_table("Teacher_Plans", db).iloc[0].Status == "Completed"


def test_followup_scores_and_records(db):
    pid = m.record_observation("SG0001", date.today(), 72, 61, 58, db)
    obs = m.read_table("Monitoring_Observations", db)
    assert int(obs.iloc[0].Prediction_ID) == pid
    with pytest.raises(ValueError):
        m.record_observation("SG0001", date.today(), 75, 65, 60, db)
