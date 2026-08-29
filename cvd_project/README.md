# Home-Based Cardiovascular Disease Prediction (Django)

## What's included
- Django web app (`cvd_project/`) with a `prediction` app:
  - `PredictionRecord` model (clinical + non-clinical inputs, result)
  - Form with validation (e.g. diastolic must be < systolic)
  - Register / Login / Logout (Django auth)
  - Prediction form + result page with risk category (Lower / Moderate / Higher)
  - Prediction history per logged-in user
  - Django admin registered for `PredictionRecord`
- ML pipeline (`prediction/ml/`):
  - `generate_synthetic_data.py` — makes a fake dataset so you can test everything immediately
  - `train_model.py` — trains Logistic Regression + Random Forest, picks the better one (by ROC-AUC), saves `model.pkl` + `scaler.pkl`
  - `predictor.py` — loads the saved model and returns a prediction for the Django view

A working model is already trained and saved using SYNTHETIC data, just so you can run the app right now.
**Swap in the real dataset before your final submission** (see step 2 below).

## 1. Setup

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

## 2. Get the real dataset (do this before final training)

Download `cardio_train.csv` from Kaggle:
https://www.kaggle.com/datasets/sulianova/cardiovascular-disease-dataset

Place the file at:
```
cvd_project/data/cardio_train.csv
```

Then retrain:
```bash
python prediction/ml/train_model.py
```
This overwrites `prediction/ml/model.pkl` and `prediction/ml/scaler.pkl` with the real model.

(If you don't have the real file yet, `data/cardio_train.csv` already has synthetic data from
`generate_synthetic_data.py` so the app works out of the box — just remember to swap it.)

## 3. Run the server

```bash
python manage.py createsuperuser   # optional, for /admin/
python manage.py runserver
```

Visit http://127.0.0.1:8000/

- `/` — landing page
- `/predict/` — enter clinical + non-clinical info, get a prediction
- `/register/`, `/login/` — accounts (predictions are saved per-user if logged in)
- `/history/` — a logged-in user's past predictions
- `/admin/` — Django admin (after creating a superuser)

## 4. Where things map to the assessment brief

| Brief requirement | Where it is |
|---|---|
| Django Models | `prediction/models.py` |
| Django Views | `prediction/views.py` |
| Django Templates | `prediction/templates/prediction/*.html` |
| Django Forms | `prediction/forms.py` |
| URL configuration | `prediction/urls.py`, `cvd_project/urls.py` |
| Database operations | Model save/query in `views.py` |
| Validation | `PredictionForm.clean()` |
| Authentication | Django auth (register/login/logout) |
| ML integration | `prediction/ml/predictor.py` called from `views.predict_view` |
| Dataset | UCI/Kaggle Cardiovascular Disease dataset (`sulianova`) |
| Saving/exporting model | `train_model.py` → `model.pkl`, `scaler.pkl` |

## 5. Still to add yourself for the full submission
- UML diagrams (Use Case, Class, Activity/swimlane, System Architecture) — for the report
- Organizational chart with team roles — for the report
- Google Form for user testing, and writeup of results
- Any extra functional requirements your brief lists under section 6 that aren't covered above
- Styling polish / your own branding if you want it to look less like a template

## Notes on the current model
The model shipped in this zip was trained on SYNTHETIC data (for testing the plumbing only).
Its accuracy numbers mean nothing — retrain on the real dataset before you evaluate/report results.
