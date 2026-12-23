"""Trains two models, compares them, and saves the chosen one."""
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from features import FEATURES, risk_band

HERE = Path(__file__).parent

# 1. Load the data. TARGET = 1 means the customer had trouble repaying.
# Keep working applicants only. In this data, 365243 days employed is a code
# for people who are not working (mostly pensioners).
raw = pd.read_csv(HERE / "data" / "application_train.csv")
raw = raw[raw["DAYS_EMPLOYED"] != 365243]
y = raw["TARGET"]
print(f"{len(raw):,} applications, {y.mean():.1%} defaulted")

# 2. Make 9 simple inputs. Age and gender are left out on purpose, for fairness.
X = pd.DataFrame({
    "credit_score_1": raw["EXT_SOURCE_2"],
    "credit_score_2": raw["EXT_SOURCE_3"],
    "loan_amount": raw["AMT_CREDIT"],
    "loan_to_price": raw["AMT_CREDIT"] / raw["AMT_GOODS_PRICE"],
    "payment_to_income": raw["AMT_ANNUITY"] / raw["AMT_INCOME_TOTAL"],
    "years_employed": -raw["DAYS_EMPLOYED"] / 365,
    "higher_education": raw["NAME_EDUCATION_TYPE"].isin(["Higher education", "Academic degree"]).astype(int),
    "owns_car": (raw["FLAG_OWN_CAR"] == "Y").astype(int),
    "owns_house": (raw["FLAG_OWN_REALTY"] == "Y").astype(int),
})[list(FEATURES)]

# 3. Split: 60% to train, 20% to make choices, 20% kept aside for the final test.
X_train, X_rest, y_train, y_rest = train_test_split(X, y, test_size=0.4, stratify=y, random_state=42)
X_valid, X_test, y_valid, y_test = train_test_split(X_rest, y_rest, test_size=0.5, stratify=y_rest, random_state=42)

# 4. Compare two models. class_weight="balanced" makes the rare defaulters count more.
models = {
    "Logistic regression": LogisticRegression(class_weight="balanced", max_iter=1000),
    "Random forest": RandomForestClassifier(n_estimators=100, min_samples_leaf=50,
                                            class_weight="balanced", n_jobs=-1, random_state=42),
}
results = {}
for name, model in models.items():
    # Fill missing values with the median, put inputs on the same scale, then train.
    pipeline = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), model)
    pipeline.fit(X_train, y_train)
    models[name] = pipeline
    results[name] = round(roc_auc_score(y_valid, pipeline.predict_proba(X_valid)[:, 1]), 3)
    print(f"{name}: AUC {results[name]} on validation data")

# 5. The scores are almost the same, so choose the one that is easier to explain.
chosen = models["Logistic regression"]

# 6. Set risk bands: top 20% of scores = High, next 30% = Medium, the rest = Low.
valid_scores = pd.Series(chosen.predict_proba(X_valid)[:, 1])
limits = {"high": float(valid_scores.quantile(0.80)), "medium": float(valid_scores.quantile(0.50))}

# 7. Final check on the test data, which was not used for any choice above.
scores = chosen.predict_proba(X_test)[:, 1]
bands = pd.Series([risk_band(s, limits) for s in scores], index=y_test.index)
flagged = bands == "High"
default_rate = y_test.groupby(bands).mean()

report = {
    "applications": len(raw),
    "default_rate": round(float(y.mean()), 3),
    "validation_auc": results,
    "test_auc": round(roc_auc_score(y_test, scores), 3),
    "test_recall_high_band": round(recall_score(y_test, flagged), 3),
    "test_precision_high_band": round(precision_score(y_test, flagged), 3),
    "test_accuracy_high_band": round(accuracy_score(y_test, flagged), 3),
    "accuracy_if_we_approve_everyone": round(float(1 - y_test.mean()), 3),
    "test_default_rate_by_band": {b: round(float(default_rate[b]), 3) for b in ["Low", "Medium", "High"]},
}
print(json.dumps(report, indent=2))

# 8. Save the model and results for the app.
(HERE / "model").mkdir(exist_ok=True)
joblib.dump({"model": chosen, "limits": limits,
             "default_rate_by_band": report["test_default_rate_by_band"]}, HERE / "model" / "model.joblib")
(HERE / "model" / "results.json").write_text(json.dumps(report, indent=2) + "\n")
