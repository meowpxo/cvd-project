from django.db import models
from django.contrib.auth.models import User


class PredictionRecord(models.Model):
    GENDER_CHOICES = [(0, "Female"), (1, "Male")]
    LEVEL_CHOICES = [(1, "Normal"), (2, "Above Normal"), (3, "Well Above Normal")]
    ACTIVITY_LEVEL_CHOICES = [(0, "Lower"), (1, "Middle"), (2, "Higher")]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name="predictions")

    # --- Non-clinical inputs (user-reported) ---
    age_years = models.PositiveIntegerField(help_text="Age in years")
    gender = models.IntegerField(choices=GENDER_CHOICES, help_text="Female=0, Male=1")
    height_cm = models.FloatField(help_text="Height in cm")
    weight_kg = models.FloatField(help_text="Weight in kg")
    physical_activity = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, default=1, help_text="0=Lower, 1=Middle, 2=Higher")
    lifestyle = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, default=1, help_text="Overall lifestyle score: 0=Lower, 1=Middle, 2=Higher")
    genetic = models.BooleanField(default=False, help_text="Family history of cardiovascular disease")
    smoking_level = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, default=0, help_text="0=Non-smoker, 1=Occasional, 2=Regular smoker")

    # --- Clinical inputs (from home monitoring devices / records) ---
    systolic_bp = models.PositiveIntegerField(help_text="Systolic blood pressure (mmHg)")
    diastolic_bp = models.PositiveIntegerField(help_text="Diastolic blood pressure (mmHg)")
    cholesterol_level = models.IntegerField(choices=LEVEL_CHOICES, default=1)
    glucose_level = models.IntegerField(choices=LEVEL_CHOICES, default=1)
    uric_acid = models.FloatField(help_text="Uric acid level (mg/dL)", default=5.0)

    # --- Output ---
    prediction_result = models.IntegerField(null=True, blank=True, help_text="0 = lower risk, 1 = higher risk")
    prediction_probability = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def risk_label(self):
        if self.prediction_probability is None:
            return "Unknown"
        if self.prediction_probability < 0.33:
            return "Lower predicted likelihood"
        elif self.prediction_probability < 0.66:
            return "Moderate predicted likelihood"
        return "Higher predicted likelihood"

    def __str__(self):
        return f"Prediction #{self.pk} - {self.created_at:%Y-%m-%d %H:%M}"
