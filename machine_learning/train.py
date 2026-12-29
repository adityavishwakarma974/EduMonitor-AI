"""Compare models on training folds and evaluate a selected risk threshold."""
import json
from datetime import datetime, timezone

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.ensemble import (RandomForestRegressor, GradientBoostingRegressor,
                              RandomForestClassifier, GradientBoostingClassifier)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score,
    accuracy_score, precision_recall_fscore_support, confusion_matrix,
    average_precision_score, brier_score_loss)
from sklearn.model_selection import train_test_split, StratifiedKFold, KFold, cross_val_score, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from preprocessing.prepare import ROOT, FEATURES, load_training
from machine_learning.decision import risk_from_probabilities

LABELS = ["High", "Medium", "Low"]


def classification_metrics(y, pred, high_prob):
    p, r, f, _ = precision_recall_fscore_support(y, pred, labels=LABELS, average="macro", zero_division=0)
    hp, hr, _, _ = precision_recall_fscore_support(y, pred, labels=["High"], average=None, zero_division=0)
    binary = np.asarray(y) == "High"
    return {"accuracy": float(accuracy_score(y, pred)), "precision_macro": float(p),
        "recall_macro": float(r), "f1_macro": float(f), "high_risk_precision": float(hp[0]),
        "high_risk_recall": float(hr[0]), "high_risk_support": int(binary.sum()),
        "high_risk_average_precision": float(average_precision_score(binary, high_prob)),
        "high_risk_brier": float(brier_score_loss(binary, high_prob)),
        "labels": LABELS, "confusion_matrix": confusion_matrix(y, pred, labels=LABELS).tolist()}


def choose_threshold(y, probabilities, high_index, minimum_precision=.25):
    """Maximize high-risk F2 on out-of-fold predictions with a precision floor."""
    binary = np.asarray(y) == "High"
    scores = []
    for t in np.linspace(.05, .95, 91):
        flagged = probabilities[:, high_index] >= t
        tp = int((flagged & binary).sum())
        fp = int((flagged & ~binary).sum())
        fn = int((~flagged & binary).sum())
        precision = tp / max(tp + fp, 1)
        f2 = 5 * tp / max(5 * tp + 4 * fn + fp, 1)
        scores.append((precision >= minimum_precision and tp > 0, f2, precision, float(t)))
    return max(scores)[3]


def train():
    data = load_training()
    train_idx, test_idx = train_test_split(np.arange(len(data)), test_size=.2, random_state=42, stratify=data.Risk)
    X, y, c = data[FEATURES], data.Final_Exam_Marks, data.Risk
    regressors = {"Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=120, min_samples_leaf=4, random_state=42, n_jobs=1),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=100, max_depth=2, random_state=42)}
    classifiers = {"Logistic Regression": LogisticRegression(max_iter=2000),
        "Weighted Logistic Regression": LogisticRegression(max_iter=2000, class_weight="balanced"),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=6, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=120, min_samples_leaf=3, random_state=42, n_jobs=1),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=80, max_depth=2, random_state=42)}
    def pipeline(estimator):
        return make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler(), estimator)
    folds = KFold(3, shuffle=True, random_state=42)
    strat = StratifiedKFold(3, shuffle=True, random_state=42)
    xt, yt, ct = X.iloc[train_idx], y.iloc[train_idx], c.iloc[train_idx]
    results = {"regression": {}, "classification": {}}
    for name, estimator in regressors.items():
        cv = -cross_val_score(pipeline(estimator), xt, yt, cv=folds, scoring="neg_mean_absolute_error").mean()
        results["regression"][name] = {"cv_mae": float(cv)}
    for name, estimator in classifiers.items():
        cv = cross_val_score(pipeline(estimator), xt, ct, cv=strat, scoring="f1_macro").mean()
        results["classification"][name] = {"cv_macro_f1": float(cv)}
    reg_name = min(results["regression"], key=lambda n: results["regression"][n]["cv_mae"])
    cls_name = max(results["classification"], key=lambda n: results["classification"][n]["cv_macro_f1"])
    reg = pipeline(regressors[reg_name]).fit(xt, yt)
    cls = pipeline(classifiers[cls_name])
    oof = cross_val_predict(cls, xt, ct, cv=strat, method="predict_proba")
    classes = np.unique(ct)
    hi = list(classes).index("High")
    threshold = choose_threshold(ct, oof, hi)
    cls.fit(xt, ct)
    pred = np.clip(reg.predict(X.iloc[test_idx]), 0, 100)
    reg_metrics = {"mae": float(mean_absolute_error(y.iloc[test_idx], pred)),
        "rmse": float(np.sqrt(mean_squared_error(y.iloc[test_idx], pred))),
        "r2": float(r2_score(y.iloc[test_idx], pred))}
    results["regression"][reg_name].update(reg_metrics)
    probs = cls.predict_proba(X.iloc[test_idx])
    default = risk_from_probabilities(probs, cls.classes_)
    tuned = risk_from_probabilities(probs, cls.classes_, threshold)
    results["holdout"] = {"regression": reg_metrics,
        "default_risk": classification_metrics(c.iloc[test_idx], default, probs[:, hi]),
        "tuned_risk": classification_metrics(c.iloc[test_idx], tuned, probs[:, hi]),
        "previous_marks_baseline_mae": float(mean_absolute_error(y.iloc[test_idx], X.iloc[test_idx].Previous_Semester_Percentage))}
    results["selection"] = {"regression": reg_name, "classification": cls_name,
        "basis": "training cross-validation", "high_risk_threshold": threshold,
        "threshold_method": "training out-of-fold F2, precision floor 0.25"}
    results["evaluation"] = {"trained_at": datetime.now(timezone.utc).isoformat(),
        "train_count": len(train_idx), "test_count": len(test_idx), "data": "synthetic",
        "split": "stratified student holdout; not a temporal validation"}
    bundle = {"reg": reg, "cls": cls, "reg_name": reg_name, "cls_name": cls_name,
        "high_risk_threshold": threshold, "background": xt.sample(min(20, len(xt)), random_state=42),
        "test_ids": data.iloc[test_idx].Student_ID.tolist()}
    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "reports").mkdir(exist_ok=True)
    joblib.dump(bundle, ROOT / "models" / "bundle.joblib")
    (ROOT / "reports" / "model_metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return bundle


if __name__ == "__main__":
    train()
