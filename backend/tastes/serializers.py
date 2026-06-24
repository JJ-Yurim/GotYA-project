from rest_framework import serializers

from .models import TasteResult


class RecommendationRequestSerializer(serializers.Serializer):
    taste_type = serializers.ChoiceField(
        choices=TasteResult.ResultType.choices,
        required=False,
        allow_null=True,
    )
    per_type = serializers.IntegerField(default=3, min_value=1, max_value=10)


class TasteAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField(min_value=1)
    answer = serializers.BooleanField()


class TasteTestSubmissionSerializer(serializers.Serializer):
    answers = TasteAnswerSerializer(many=True, min_length=1, max_length=20)

    def validate_answers(self, answers):
        question_ids = [row["question_id"] for row in answers]
        if len(question_ids) != len(set(question_ids)):
            raise serializers.ValidationError("같은 질문에 중복으로 답변할 수 없습니다.")
        return answers
