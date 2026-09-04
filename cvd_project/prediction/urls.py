from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("predict/", views.predict_view, name="predict"),
    path("history/", views.history, name="history"),
    path("history/<int:pk>/", views.record_detail, name="record_detail"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="prediction/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="home"), name="logout"),
    path("ai-suggestions/", views.ai_suggestions, name="ai_suggestions"),
]
