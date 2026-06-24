from django.urls import path

from .views import GenerateRecommendationView


app_name = "tastes"

urlpatterns = [
    path(
        "recommendations/generate/",
        GenerateRecommendationView.as_view(),
        name="recommendation-generate",
    ),
]
