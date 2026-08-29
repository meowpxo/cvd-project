from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages

from .forms import PredictionForm
from .models import PredictionRecord
from .ml import predictor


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
