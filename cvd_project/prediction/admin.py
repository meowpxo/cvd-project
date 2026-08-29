from django.contrib import admin
from .models import PredictionRecord


@admin.register(PredictionRecord)
class PredictionRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "age_years", "gender", "prediction_result", "prediction_probability", "created_at")
    list_filter = ("prediction_result", "gender")
    readonly_fields = ("created_at",)
