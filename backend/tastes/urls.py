from django.urls import path

from .views import (
    BookmarkListView,
    GenerateRecommendationView,
    RecommendationPreviewView,
    TasteTestConfigView,
    LatestTasteTestResultView,
    TasteTestResultView,
)


app_name = "tastes"

urlpatterns = [
    path("bookmarks/", BookmarkListView.as_view(), name="bookmark-list"),
    path("test/config/", TasteTestConfigView.as_view(), name="taste-test-config"),
    path(
        "test/results/latest/",
        LatestTasteTestResultView.as_view(),
        name="taste-test-latest-result",
    ),
    path("test/results/", TasteTestResultView.as_view(), name="taste-test-result"),
    path(
        "recommendations/preview/",
        RecommendationPreviewView.as_view(),
        name="recommendation-preview",
    ),
    path(
        "recommendations/generate/",
        GenerateRecommendationView.as_view(),
        name="recommendation-generate",
    ),
]
