from django.db import models
from django.contrib.auth.models import User


class PredictionRecord(models.Model):
    GENDER_CHOICES = [(0, "Female"), (1, "Male")]
    ACTIVITY_LEVEL_CHOICES = [(0, "Lower"), (1, "Middle"), (2, "Higher")]

    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name="predictions")

    # --- Non-clinical inputs (user-reported) ---
    age_years        = models.PositiveIntegerField(help_text="Age in years")
    gender           = models.IntegerField(choices=GENDER_CHOICES, help_text="Female=0, Male=1")
    bmi              = models.FloatField(help_text="Body Mass Index (kg/m²)", default=22.0)
    physical_activity = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, default=1)
    lifestyle        = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, default=1)
    genetic          = models.BooleanField(default=False, help_text="Family history of cardiovascular disease")
    smoking_level    = models.IntegerField(choices=ACTIVITY_LEVEL_CHOICES, default=0)

    # Legacy fields — kept nullable so old records are not broken
    height_cm = models.FloatField(null=True, blank=True)
    weight_kg = models.FloatField(null=True, blank=True)

    # --- Clinical inputs (from home monitoring devices / records) ---
    systolic_bp      = models.PositiveIntegerField(help_text="Systolic blood pressure (mmHg)")
    diastolic_bp     = models.PositiveIntegerField(help_text="Diastolic blood pressure (mmHg)")
    cholesterol_level = models.FloatField(help_text="Total cholesterol (mg/dL)", default=180.0)
    glucose_level    = models.FloatField(help_text="Fasting blood glucose (mg/dL)", default=90.0)
    uric_acid        = models.FloatField(help_text="Uric acid level (mg/dL)", default=5.0)

    # --- Output ---
    prediction_result      = models.IntegerField(null=True, blank=True)
    prediction_probability = models.FloatField(null=True, blank=True)
    created_at             = models.DateTimeField(auto_now_add=True)

    @property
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
