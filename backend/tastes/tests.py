from datetime import date, timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from books.models import BookCategory, BookCategoryMap, BookDetail
from cultures.models import CultureEvent, Place
from movies.models import GenreName, MovieDetail, MovieGenre
from tastes.models import ContentFeedback, ContentItem, TasteResult


User = get_user_model()


@override_settings(GMS_API_URL="", GMS_API_KEY="", GMS_CANDIDATES_PER_TYPE=5)
class RecommendationApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            login_id="recommend-user",
            password="StrongPass123!",
            nickname="추천사용자",
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        TasteResult.objects.create(
            user=self.user,
            result_type=TasteResult.ResultType.KNOWLEDGE,
            result_summary="지식을 얻는 콘텐츠를 선호합니다.",
            score_data={"KNOWLEDGE": 8},
        )
        self.movie = self.create_movie()
        self.book = self.create_book()
        self.culture = self.create_culture()

    def create_content(self, content_type, title, popularity=10):
        return ContentItem.objects.create(
            content_type=content_type,
            title=title,
            summary=f"{title} 설명",
            thumbnail_url="https://example.com/image.jpg",
            source_url="https://example.com/content",
            popularity_score=popularity,
        )

    def create_movie(self):
        content = self.create_content("movie", "역사 다큐멘터리")
        movie = MovieDetail.objects.create(
            content_item=content,
            tmdb_id=1001,
            original_title="History Documentary",
            original_language="ko",
            poster_path="/poster.jpg",
            release_date=date.today(),
            vote_average=8.5,
            popularity=100,
        )
        genre = GenreName.objects.create(tmdb_genre_id=99, name="다큐멘터리")
        MovieGenre.objects.create(movie_detail=movie, genre_name=genre)
        return movie

    def create_book(self):
        content = self.create_content("book", "인문학 도서")
        book = BookDetail.objects.create(
            content_item=content,
            item_id=2001,
            author="저자",
            publisher="출판사",
            pub_date=date.today(),
            sales_point=100,
        )
        category = BookCategory.objects.create(
            aladin_category_id=656,
            name="인문학",
        )
        BookCategoryMap.objects.create(book_detail=book, category=category)
        return book

    def create_culture(self):
        content = self.create_content("culture", "지식 전시")
        place = Place.objects.create(place_name="전시장", address="광주광역시")
        return CultureEvent.objects.create(
            content_item=content,
            place=place,
            seq="culture-1",
            main_category="전시",
            sub_category="전시",
            start_date=date.today(),
            end_date=date.today() + timedelta(days=30),
        )

    def test_authentication_is_required(self):
        self.client.credentials()
        response = self.client.post("/api/tastes/recommendations/generate/", {})
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_database_fallback_returns_each_content_type(self):
        response = self.client.post(
            "/api/tastes/recommendations/generate/",
            {"per_type": 1},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["source"], "database_fallback")
        self.assertEqual(response.data["profile"]["taste_type"], "KNOWLEDGE")
        for content_type in ("movie", "book", "culture"):
            self.assertEqual(len(response.data["recommendations"][content_type]), 1)

    @patch("tastes.services.recommendation_service.GMSClient.generate")
    def test_gms_ids_are_mapped_to_database_contents(self, mock_generate):
        mock_generate.return_value = {
            "recommendations": {
                "movie": [{
                    "content_item_id": self.movie.content_item_id,
                    "reason": "관심 장르와 잘 맞습니다.",
                }],
                "book": [{
                    "content_item_id": self.book.content_item_id,
                    "reason": "인문학 취향과 잘 맞습니다.",
                }],
                "culture": [{
                    "content_item_id": self.culture.content_item_id,
                    "reason": "전시 취향과 잘 맞습니다.",
                }],
            }
        }

        response = self.client.post(
            "/api/tastes/recommendations/generate/",
            {"per_type": 1},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["source"], "gms")
        self.assertEqual(
            response.data["recommendations"]["movie"][0]["content_item_id"],
            self.movie.content_item_id,
        )

    @patch("tastes.services.recommendation_service.GMSClient.generate")
    def test_hallucinated_id_is_replaced_with_fallback(self, mock_generate):
        mock_generate.return_value = {
            "recommendations": {
                "movie": [{"content_item_id": 999999, "reason": "없는 콘텐츠"}],
                "book": [],
                "culture": [],
            }
        }

        response = self.client.post(
            "/api/tastes/recommendations/generate/",
            {"per_type": 1},
            format="json",
        )

        self.assertEqual(
            response.data["recommendations"]["movie"][0]["content_item_id"],
            self.movie.content_item_id,
        )

    def test_disliked_content_is_excluded(self):
        ContentFeedback.objects.create(
            user=self.user,
            content_item=self.movie.content_item,
            feedback_type=ContentFeedback.FeedbackType.DISLIKE,
        )

        response = self.client.post(
            "/api/tastes/recommendations/generate/",
            {"per_type": 1},
            format="json",
        )

        self.assertEqual(response.data["recommendations"]["movie"], [])
