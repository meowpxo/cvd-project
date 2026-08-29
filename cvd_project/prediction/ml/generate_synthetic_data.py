"""
Generates a SYNTHETIC dataset shaped like the Kaggle cardiovascular disease
dataset, purely so you can test the whole pipeline (train -> save model ->
Django prediction) before downloading the real data.

Do NOT use this synthetic data for your final submitted model — swap in the
real cardio_train.csv from Kaggle before your final training run.

Run:
    python prediction/ml/generate_synthetic_data.py
"""
import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_PATH = os.path.join(BASE_DIR, "data", "cardio_train.csv")

np.random.seed(42)
N = 3000


def generate():
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

    age_years = np.random.randint(30, 70, N)
    gender = np.random.choice([1, 2], N)
    height = np.random.normal(165, 9, N).clip(145, 200)
    weight = np.random.normal(72, 14, N).clip(40, 150)
    ap_hi = np.random.normal(125, 18, N).clip(90, 220).astype(int)
    ap_lo = (ap_hi - np.random.normal(40, 8, N)).clip(60, 140).astype(int)
    cholesterol = np.random.choice([1, 2, 3], N, p=[0.6, 0.25, 0.15])
    gluc = np.random.choice([1, 2, 3], N, p=[0.7, 0.2, 0.1])
    smoke = np.random.choice([0, 1], N, p=[0.8, 0.2])
    alco = np.random.choice([0, 1], N, p=[0.85, 0.15])
    active = np.random.choice([0, 1], N, p=[0.3, 0.7])

    bmi = weight / ((height / 100) ** 2)

    # a simple risk score to derive a semi-realistic target label from
    risk_score = (
        0.03 * (age_years - 40)
        + 0.02 * (ap_hi - 120)
        + 0.4 * (cholesterol - 1)
        + 0.3 * (gluc - 1)
        + 0.5 * smoke
        + 0.3 * alco
        - 0.4 * active
        + 0.05 * (bmi - 25)
        + np.random.normal(0, 1.5, N)
    )
    cardio = (risk_score > np.median(risk_score)).astype(int)

    df = pd.DataFrame({
        "id": range(1, N + 1),
        "age": age_years * 365,  # stored in days, like the real Kaggle file
        "gender": gender,
        "height": height.round(1),
        "weight": weight.round(1),
        "ap_hi": ap_hi,
        "ap_lo": ap_lo,
        "cholesterol": cholesterol,
        "gluc": gluc,
        "smoke": smoke,
        "alco": alco,
        "active": active,
        "cardio": cardio,
    })
    df.to_csv(OUT_PATH, sep=";", index=False)
    print(f"Synthetic dataset written to {OUT_PATH} ({N} rows)")


if __name__ == "__main__":
    generate()
