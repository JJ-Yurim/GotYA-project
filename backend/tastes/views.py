from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import (
    RecommendationRequestSerializer,
    TasteTestSubmissionSerializer,
)
from .services.recommendation_service import (
    generate_database_recommendations,
    generate_recommendations,
)
from .services.taste_test_service import (
    evaluate_taste_test,
    get_latest_taste_result,
    get_taste_test_config,
)


class TasteTestConfigView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(get_taste_test_config(), status=status.HTTP_200_OK)


class TasteTestResultView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = TasteTestSubmissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = evaluate_taste_test(
            user=request.user if request.user.is_authenticated else None,
            answers=serializer.validated_data["answers"],
        )
        return Response(result, status=status.HTTP_201_CREATED)


class LatestTasteTestResultView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        result = get_latest_taste_result(
            request.user if request.user.is_authenticated else None
        )
        return Response(result, status=status.HTTP_200_OK)


class RecommendationPreviewView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RecommendationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = generate_database_recommendations(
            user=request.user if request.user.is_authenticated else None,
            taste_type=serializer.validated_data.get("taste_type"),
            per_type=serializer.validated_data["per_type"],
        )
        return Response(result, status=status.HTTP_200_OK)


class GenerateRecommendationView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RecommendationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = generate_recommendations(
            user=request.user if request.user.is_authenticated else None,
            taste_type=serializer.validated_data.get("taste_type"),
            per_type=serializer.validated_data["per_type"],
        )
        return Response(result, status=status.HTTP_200_OK)
