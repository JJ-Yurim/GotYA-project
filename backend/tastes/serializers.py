from rest_framework import serializers

from .models import TasteResult


class RecommendationRequestSerializer(serializers.Serializer):
    taste_type = serializers.ChoiceField(
        choices=TasteResult.ResultType.choices,
        required=False,
        allow_null=True,
    )
    per_type = serializers.IntegerField(default=3, min_value=1, max_value=10)
