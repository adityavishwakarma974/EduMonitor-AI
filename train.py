"""Compare estimators using training-only CV and evaluate once on a holdout."""
from pathlib import Path
import json
import joblib
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, KFold
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, RandomForestClassifier, GradientBoostingClassifier
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
    precision_recall_fscore_support, confusion_matrix, recall_score)
from preprocessing.prepare import ROOT, FEATURES, load_training

def train():
    data = load_training()
    train_idx, test_idx = train_test_split(np.arange(len(data)), test_size=.2, random_state=42, stratify=data.Risk)
    X = data[FEATURES]
    y = data.Final_Exam_Marks
    c = data.Risk
    regressors = {"Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=120, min_samples_leaf=4, random_state=42, n_jobs=1),
        "Gradient Boosting": GradientBoostingRegressor(n_estimators=100, max_depth=2, random_state=42)}
    classifiers = {"Logistic Regression": LogisticRegression(max_iter=2000),
        "Decision Tree": DecisionTreeClassifier(max_depth=5, min_samples_leaf=6, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=120, min_samples_leaf=3, random_state=42, n_jobs=1),
        "Gradient Boosting": GradientBoostingClassifier(n_estimators=80, max_depth=2, random_state=42)}
    def pipeline(model):
        return make_pipeline(SimpleImputer(strategy="median", keep_empty_features=True), StandardScaler(), model)
    results, fitted = {"regression": {}, "classification": {}}, {}
    folds = KFold(3, shuffle=True, random_state=42)
    strat = StratifiedKFold(3, shuffle=True, random_state=42)
    for name, model in regressors.items():
        pipe = pipeline(model)
        cv = -cross_val_score(pipe, X.iloc[train_idx], y.iloc[train_idx], cv=folds, scoring="neg_mean_absolute_error").mean()
        pipe.fit(X.iloc[train_idx], y.iloc[train_idx])
        pred = pipe.predict(X.iloc[test_idx])
        results["regression"][name] = {"cv_mae": float(cv), "mae": float(mean_absolute_error(y.iloc[test_idx], pred)),
            "rmse": float(np.sqrt(mean_squared_error(y.iloc[test_idx], pred))), "r2": float(r2_score(y.iloc[test_idx], pred))}
        fitted[("reg",name)] = pipe
    for name, model in classifiers.items():
        pipe = pipeline(model)
        cv = cross_val_score(pipe, X.iloc[train_idx], c.iloc[train_idx], cv=strat, scoring="f1_macro").mean()
        pipe.fit(X.iloc[train_idx], c.iloc[train_idx])
        pred = pipe.predict(X.iloc[test_idx])
        labels = ["High","Medium","Low"]
        p,r,f,_ = precision_recall_fscore_support(c.iloc[test_idx], pred, labels=labels, average="macro", zero_division=0)
        results["classification"][name] = {"cv_macro_f1": float(cv), "accuracy": float(accuracy_score(c.iloc[test_idx], pred)),
            "precision_macro": float(p), "recall_macro": float(r), "f1_macro": float(f),
            "high_risk_recall": float(recall_score(c.iloc[test_idx], pred, labels=["High"], average=None, zero_division=0)[0]),
            "labels": labels, "confusion_matrix": confusion_matrix(c.iloc[test_idx], pred, labels=labels).tolist()}
        fitted[("cls",name)] = pipe
    reg_name = min(results["regression"], key=lambda n: results["regression"][n]["cv_mae"])
    cls_name = max(results["classification"], key=lambda n: results["classification"][n]["cv_macro_f1"])
    bundle = {"reg": fitted[("reg",reg_name)], "cls": fitted[("cls",cls_name)], "reg_name": reg_name,
              "cls_name": cls_name, "background": X.iloc[train_idx].sample(min(20,len(train_idx)),random_state=42),
              "test_ids": data.iloc[test_idx].Student_ID.tolist()}
    (ROOT/"models").mkdir(exist_ok=True)
    (ROOT/"reports").mkdir(exist_ok=True)
    joblib.dump(bundle, ROOT/"models"/"bundle.joblib")
    results["selection"] = {"regression": reg_name, "classification": cls_name, "basis": "training cross-validation"}
    (ROOT/"reports"/"model_metrics.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return bundle

if __name__ == "__main__":
    train()
