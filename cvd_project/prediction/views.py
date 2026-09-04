import json
import os

from google import genai
from google.genai import types
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .forms import PredictionForm
from .models import PredictionRecord
from .ml import predictor

_SMOKING   = {0: "Non-smoker", 1: "Occasional smoker", 2: "Regular smoker"}
_ACTIVITY  = {0: "Low", 1: "Moderate", 2: "High"}
_LIFESTYLE = {0: "Poor", 1: "Moderate", 2: "Good"}


def home(request):
    return render(request, "prediction/home.html")


def register(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created. You're logged in.")
            return redirect("predict")
    else:
        form = UserCreationForm()
    return render(request, "prediction/register.html", {"form": form})


def predict_view(request):
    result_record = None
    if request.method == "POST":
        form = PredictionForm(request.POST)
        if form.is_valid():
            record = form.save(commit=False)
            if request.user.is_authenticated:
                record.user = request.user
            try:
                prediction, probability = predictor.predict(record)
                record.prediction_result = prediction
                record.prediction_probability = probability
                record.save()
                result_record = record
            except FileNotFoundError as e:
                messages.error(request, str(e))
    else:
        form = PredictionForm()

    return render(request, "prediction/predict.html", {"form": form, "result": result_record})


@login_required
def history(request):
    records = request.user.predictions.order_by("-created_at")
    return render(request, "prediction/history.html", {"records": records})


@login_required
def record_detail(request, pk):
    record = get_object_or_404(PredictionRecord, pk=pk, user=request.user)
    return render(request, "prediction/predict.html", {"form": None, "result": record})


@require_POST
def ai_suggestions(request):
    try:
        data = json.loads(request.body)
        record_id = data.get("record_id")
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({"error": "Invalid request."}, status=400)

    try:
        record = PredictionRecord.objects.get(pk=record_id)
    except (PredictionRecord.DoesNotExist, TypeError, ValueError):
        return JsonResponse({"error": "Record not found."}, status=404)

    api_key = os.environ.get("GEMINI_API_KEY", "")
    if not api_key:
        return JsonResponse(
            {"error": "AI suggestions not available — GEMINI_API_KEY is not set."},
            status=503,
        )

    gender = "Male" if record.gender == 1 else "Female"
    prompt = f"""A patient completed a cardiovascular disease (CVD) risk screening with these results:

- Age: {record.age_years} years | Gender: {gender}
- BMI: {record.bmi:.1f} kg/m²
- Blood Pressure: {record.systolic_bp}/{record.diastolic_bp} mmHg
- Total Cholesterol: {record.cholesterol_level:.0f} mg/dL
- Fasting Blood Glucose: {record.glucose_level:.0f} mg/dL
- Uric Acid: {record.uric_acid} mg/dL
- Smoking: {_SMOKING.get(record.smoking_level, record.smoking_level)}
- Physical Activity: {_ACTIVITY.get(record.physical_activity, record.physical_activity)}
- Lifestyle Score: {_LIFESTYLE.get(record.lifestyle, record.lifestyle)}
- Family History of CVD: {"Yes" if record.genetic else "No"}
- CVD Risk Level: {record.risk_label} (probability: {record.prediction_probability:.0%})

Generate exactly 4 personalized, actionable health recommendations for this patient.
Each recommendation must be specific to their actual numbers above — not generic advice.
Return ONLY valid JSON, no extra text:
{{"suggestions":[{{"title":"...","detail":"...","category":"Diet"}},{{"title":"...","detail":"...","category":"Exercise"}},{{"title":"...","detail":"...","category":"Medical"}},{{"title":"...","detail":"...","category":"Lifestyle"}}]}}
Rules:
- category must be exactly one of: Diet, Exercise, Medical, Lifestyle
- title: short action phrase (under 8 words)
- detail: 1-2 sentences, reference the patient's specific values
- Do NOT include disclaimers inside the JSON fields"""

    _MODELS = [
        "gemini-3.6-flash",
        "gemini-2.5-flash",
        "gemini-1.5-flash",
    ]

    client = genai.Client(api_key=api_key)
    last_error = None

    for model_name in _MODELS:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                ),
            )
            result = json.loads(response.text)
            suggestions = result.get("suggestions", [])
            return JsonResponse({"suggestions": suggestions})
        except Exception as e:
            last_error = e
            err_str = str(e)
            if "503" in err_str or "UNAVAILABLE" in err_str or "429" in err_str:
                continue
            return JsonResponse({"error": f"AI error: {err_str}"}, status=500)

    return JsonResponse({"error": f"All models are currently busy. Please try again in a moment."}, status=503)
