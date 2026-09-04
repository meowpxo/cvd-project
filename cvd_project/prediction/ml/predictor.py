import os
import joblib
import pandas as pd

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")

FEATURE_COLUMNS = [
    "age_years", "gender", "height", "weight",
    "ap_hi", "ap_lo", "cholesterol", "gluc",
    "smoke", "alco", "active",
]

# Average heights used to back-calculate weight from BMI when height is not stored
_AVG_HEIGHT_CM = {0: 160.0, 1: 170.0}  # female=160, male=170

_model = None
_scaler = None


def _load():
    global _model, _scaler
    if _model is None or _scaler is None:
        if not os.path.exists(MODEL_PATH) or not os.path.exists(SCALER_PATH):
            raise FileNotFoundError(
                "Model files not found. Run `python prediction/ml/train_model.py` first "
                "(after generating or downloading the dataset)."
            )
        _model = joblib.load(MODEL_PATH)
        _scaler = joblib.load(SCALER_PATH)
    return _model, _scaler


def _cholesterol_category(mg_dl):
    """Convert total cholesterol mg/dL to the 1/2/3 category the model was trained on."""
    if mg_dl < 200:
        return 1
    if mg_dl < 240:
        return 2
    return 3


def _glucose_category(mg_dl):
    """Convert fasting blood glucose mg/dL to the 1/2/3 category the model was trained on."""
    if mg_dl < 100:
        return 1
    if mg_dl < 126:
        return 2
    return 3


def predict(record):
    """
    record: a PredictionRecord instance (unsaved is fine) with the input fields set.
    Returns (prediction: int 0/1, probability: float 0..1)

    BMI → height/weight: uses gender-based average height to back-calculate weight.
    cholesterol_level (mg/dL) → mapped to 1/2/3 category for the model.
    glucose_level     (mg/dL) → mapped to 1/2/3 category for the model.
    """
    model, scaler = _load()

    height_cm = _AVG_HEIGHT_CM.get(record.gender, 165.0)
    weight_kg = record.bmi * (height_cm / 100) ** 2

    features = pd.DataFrame([[
        record.age_years,
        record.gender,
        height_cm,
        weight_kg,
        record.systolic_bp,
        record.diastolic_bp,
        _cholesterol_category(record.cholesterol_level),
        _glucose_category(record.glucose_level),
        1 if record.smoking_level > 0 else 0,
        1 if record.lifestyle > 0 else 0,
        1 if record.physical_activity > 0 else 0,
    ]], columns=FEATURE_COLUMNS)

    features_scaled = scaler.transform(features)
    prediction = int(model.predict(features_scaled)[0])
    probability = float(model.predict_proba(features_scaled)[0][1])
    return prediction, probability
