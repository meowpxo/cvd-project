"""
Trains the cardiovascular disease prediction model.

Expected dataset: the Kaggle "Cardiovascular Disease dataset" by sulianova
(https://www.kaggle.com/datasets/sulianova/cardiovascular-disease-dataset)

Download cardio_train.csv from that page and place it at:
    cvd_project/data/cardio_train.csv

The file is semicolon-separated (;) with columns:
id;age;gender;height;weight;ap_hi;ap_lo;cholesterol;gluc;smoke;alco;active;cardio
- age is in DAYS in the raw file (we convert to years below)

Run from the cvd_project/ folder with:
    python prediction/ml/train_model.py
"""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, roc_auc_score, classification_report

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_PKL_PATH = os.path.join(BASE_DIR, "data", "cardio_train.pkl")
DATA_CSV_PATH = os.path.join(BASE_DIR, "data", "cardio_train.csv")
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")

FEATURE_COLUMNS = [
    "age_years", "gender", "height", "weight",
    "ap_hi", "ap_lo", "cholesterol", "gluc",
    "smoke", "alco", "active",
]


def load_dataset():
    # Prefer the pkl file (faster to load); fall back to CSV
    if os.path.exists(DATA_PKL_PATH):
        print(f"Loading dataset from pickle: {DATA_PKL_PATH}")
        return pd.read_pickle(DATA_PKL_PATH)
    if os.path.exists(DATA_CSV_PATH):
        print(f"Loading dataset from CSV: {DATA_CSV_PATH}")
        return pd.read_csv(DATA_CSV_PATH, sep=None, engine="python")
    raise FileNotFoundError(
        f"Dataset not found. Expected cardio_train.pkl (or .csv) in:\n  {BASE_DIR}/data/\n"
        "Place cardio_train.pkl there to proceed."
    )


def preprocess(df):
    df = df.copy()
    # raw Kaggle data has age in days
    if df["age"].max() > 200:
        df["age_years"] = (df["age"] / 365.25).round().astype(int)
    else:
        df["age_years"] = df["age"]

    # basic sanity filtering (remove clearly bad rows, common for this dataset)
    df = df[(df["ap_hi"] > 0) & (df["ap_hi"] < 260)]
    df = df[(df["ap_lo"] > 0) & (df["ap_lo"] < 200)]
    df = df[df["ap_hi"] >= df["ap_lo"]]
    df = df[(df["height"] > 100) & (df["height"] < 220)]
    df = df[(df["weight"] > 30) & (df["weight"] < 200)]

    X = df[FEATURE_COLUMNS]
    y = df["cardio"]
    return X, y


def train():
    df = load_dataset()  # loads from .pkl if available, else .csv
    X, y = preprocess(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    candidates = {
        "logistic_regression": LogisticRegression(max_iter=1000),
        "random_forest": RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42),
    }

    best_model, best_name, best_auc = None, None, -1
    for name, model in candidates.items():
        model.fit(X_train_scaled, y_train)
        probs = model.predict_proba(X_test_scaled)[:, 1]
        auc = roc_auc_score(y_test, probs)
        acc = accuracy_score(y_test, model.predict(X_test_scaled))
        print(f"[{name}] accuracy={acc:.4f}  roc_auc={auc:.4f}")
        print(classification_report(y_test, model.predict(X_test_scaled)))
        if auc > best_auc:
            best_model, best_name, best_auc = model, name, auc

    print(f"\nSelected model: {best_name} (roc_auc={best_auc:.4f})")

    joblib.dump(best_model, MODEL_PATH)
    joblib.dump(scaler, SCALER_PATH)
    print(f"Saved model to {MODEL_PATH}")
    print(f"Saved scaler to {SCALER_PATH}")


if __name__ == "__main__":
    train()
