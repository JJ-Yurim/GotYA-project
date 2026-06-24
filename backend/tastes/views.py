from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RecommendationRequestSerializer
from .services.recommendation_service import generate_recommendations


class GenerateRecommendationView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = RecommendationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        result = generate_recommendations(
            user=request.user,
            taste_type=serializer.validated_data.get("taste_type"),
            per_type=serializer.validated_data["per_type"],
        )
        return Response(result, status=status.HTTP_200_OK)
