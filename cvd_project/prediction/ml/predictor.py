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


def predict(record):
    """
    record: a PredictionRecord instance (unsaved is fine) with the input fields set.
    Returns (prediction: int 0/1, probability: float 0..1)

    Field mapping to the trained model's binary features:
      smoking_level (0/1/2) -> smoke (0 = non-smoker, 1/2 = smoker)
      lifestyle     (0/1/2) -> alco  (0 = lower, 1/2 = higher lifestyle risk)
      physical_activity (0/1/2) -> active (0 = lower, 1/2 = more active)
    uric_acid and genetic are stored in the DB but not used by this model
    (model was trained on the Kaggle cardio dataset which lacks those columns).
    """
    model, scaler = _load()

    features = pd.DataFrame([[
        record.age_years,
        record.gender,
        record.height_cm,
        record.weight_kg,
        record.systolic_bp,
        record.diastolic_bp,
        record.cholesterol_level,
        record.glucose_level,
        1 if record.smoking_level > 0 else 0,
        1 if record.lifestyle > 0 else 0,
        1 if record.physical_activity > 0 else 0,
    ]], columns=FEATURE_COLUMNS)

    features_scaled = scaler.transform(features)
    prediction = int(model.predict(features_scaled)[0])
    probability = float(model.predict_proba(features_scaled)[0][1])
    return prediction, probability
