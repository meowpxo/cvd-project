from django import forms
from .models import PredictionRecord


class PredictionForm(forms.ModelForm):
    class Meta:
        model = PredictionRecord
        fields = [
            # Personal / non-clinical
            "age_years", "gender", "height_cm", "weight_kg",
            "physical_activity", "lifestyle", "genetic", "smoking_level",
            # Clinical
            "systolic_bp", "diastolic_bp", "cholesterol_level", "glucose_level", "uric_acid",
        ]
        widgets = {
            "age_years":        forms.NumberInput(attrs={"class": "form-control", "min": 1, "max": 120}),
            "gender":           forms.Select(attrs={"class": "form-select"}),
            "height_cm":        forms.NumberInput(attrs={"class": "form-control", "step": "0.1", "min": "50"}),
            "weight_kg":        forms.NumberInput(attrs={"class": "form-control", "step": "0.1", "min": "10"}),
            "physical_activity": forms.Select(attrs={"class": "form-select"}),
            "lifestyle":        forms.Select(attrs={"class": "form-select"}),
            "genetic":          forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "smoking_level":    forms.Select(attrs={"class": "form-select"}),
            "systolic_bp":      forms.NumberInput(attrs={"class": "form-control", "min": "60", "max": "260"}),
            "diastolic_bp":     forms.NumberInput(attrs={"class": "form-control", "min": "40", "max": "200"}),
            "cholesterol_level": forms.Select(attrs={"class": "form-select"}),
            "glucose_level":    forms.Select(attrs={"class": "form-select"}),
            "uric_acid":        forms.NumberInput(attrs={"class": "form-control", "step": "0.1", "min": "0"}),
        }
        labels = {
            "age_years":        "Age (years)",
            "gender":           "Sex",
            "height_cm":        "Height (cm)",
            "weight_kg":        "Weight (kg)",
            "physical_activity": "Physical Activity Level",
            "lifestyle":        "Lifestyle Score",
            "genetic":          "Family history of cardiovascular disease (Genetic)?",
            "smoking_level":    "Smoking Level",
            "systolic_bp":      "Systolic Blood Pressure (mmHg)",
            "diastolic_bp":     "Diastolic Blood Pressure (mmHg)",
            "cholesterol_level": "Cholesterol Level",
            "glucose_level":    "Blood Glucose Level",
            "uric_acid":        "Uric Acid Level (mg/dL)",
        }

    def clean(self):
        cleaned_data = super().clean()
        systolic = cleaned_data.get("systolic_bp")
        diastolic = cleaned_data.get("diastolic_bp")
        if systolic and diastolic and diastolic >= systolic:
            raise forms.ValidationError(
                "Diastolic BP must be lower than systolic BP. Please re-check your reading."
            )
        return cleaned_data
