from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ContentItem
from .serializers import (
    BookmarkListSerializer,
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


class BookmarkPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = "page_size"
    max_page_size = 30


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


class BookmarkListView(APIView):
    permission_classes = [IsAuthenticated]
    pagination_class = BookmarkPagination

    def get(self, request):
        content_type = request.query_params.get("content_type")
        queryset = request.user.bookmarks.select_related("content_item")

        if content_type in ContentItem.ContentType.values:
            queryset = queryset.filter(content_item__content_type=content_type)

        queryset = queryset.order_by("-created_at", "-id")
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = BookmarkListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
