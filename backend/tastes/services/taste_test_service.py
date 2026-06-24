from django.db import transaction
from rest_framework.exceptions import ValidationError

from tastes.models import (
    Keyword,
    TasteQuestion,
    TasteResult,
    TasteTestConfig,
    TasteTypeDefinition,
    UserKeyword,
)


TASTE_TYPE_ORDER = (
    "TREND",
    "MONGLE",
    "WORLD",
    "KNOWLEDGE",
    "FESTIVAL",
    "TOGETHER",
)


def _percentages(scores):
    normalized_scores = {
        code: max(float(scores.get(code, 0)), 0)
        for code in TASTE_TYPE_ORDER
    }
    total = sum(normalized_scores.values())
    if not total:
        return {code: 0 for code in TASTE_TYPE_ORDER}

    raw = {
        code: normalized_scores[code] / total * 100
        for code in TASTE_TYPE_ORDER
    }
    rounded = {code: round(value, 1) for code, value in raw.items()}
    difference = round(100 - sum(rounded.values()), 1)
    if difference:
        largest = max(raw, key=raw.get)
        rounded[largest] = round(rounded[largest] + difference, 1)
    return rounded


def _serialize_definition(definition):
    return {
        "code": definition.code,
        "name": definition.name,
        "base_type": definition.base_type,
        "subtitle": definition.subtitle,
        "summary": definition.summary,
        "description": definition.description,
        "keywords": definition.result_keywords,
        "character_concept": definition.character_concept,
    }


def get_taste_test_config():
    config = TasteTestConfig.objects.filter(config_key="default").first()
    questions = list(TasteQuestion.objects.order_by("order_no"))
    result_types = {
        row.code: row
        for row in TasteTypeDefinition.objects.filter(code__in=TASTE_TYPE_ORDER)
    }
    if config is None or len(questions) != 10 or len(result_types) != 6:
        raise ValidationError(
            "취향 테스트 설정이 준비되지 않았습니다. sync_taste_config를 실행해 주세요."
        )

    return {
        "test_meta": config.test_meta,
        "total_questions": len(questions),
        "answer_options": [
            {"label": "예", "value": True},
            {"label": "아니오", "value": False},
        ],
        "questions": [
            {
                "question_id": question.question_id,
                "order_no": question.order_no,
                "question_text": question.question_text,
            }
            for question in questions
        ],
        "result_types": [
            {
                "code": code,
                "name": result_types[code].name,
                "base_type": result_types[code].base_type,
            }
            for code in TASTE_TYPE_ORDER
        ],
    }


def get_latest_taste_result(user):
    if not user or not user.is_authenticated:
        return {"result": None}

    latest_result = TasteResult.objects.filter(user=user).order_by("-created_at").first()
    if latest_result is None:
        return {"result": None}

    definition = TasteTypeDefinition.objects.filter(
        code=latest_result.result_type
    ).first()
    if definition is None:
        raise ValidationError("저장된 취향 결과의 유형 정보를 찾을 수 없습니다.")

    return {
        "result": {
            "saved": True,
            "result_id": latest_result.id,
            "created_at": latest_result.created_at,
            "result": _serialize_definition(definition),
            "scores": latest_result.score_data,
            "percentages": _percentages(latest_result.score_data),
        }
    }


def _select_result_type(scores, answers_by_id, calculation_policy):
    highest_score = max(scores.values())
    tied_codes = [code for code in TASTE_TYPE_ORDER if scores[code] == highest_score]
    if len(tied_codes) == 1:
        return tied_codes[0]

    representative_questions = calculation_policy.get("representative_questions", {})
    representative_scores = {
        code: sum(
            1
            for question_id in representative_questions.get(code, [])
            if answers_by_id.get(int(question_id)) is True
        )
        for code in tied_codes
    }
    highest_representative_score = max(representative_scores.values(), default=0)
    for code in TASTE_TYPE_ORDER:
        if (
            code in tied_codes
            and representative_scores.get(code, 0) == highest_representative_score
        ):
            return code
    return tied_codes[0]


@transaction.atomic
def evaluate_taste_test(user, answers):
    questions = list(
        TasteQuestion.objects.prefetch_related("score_rules__result_type").order_by(
            "order_no"
        )
    )
    expected_ids = {question.question_id for question in questions}
    answers_by_id = {row["question_id"]: row["answer"] for row in answers}
    if len(questions) != 10 or set(answers_by_id) != expected_ids:
        raise ValidationError(
            {"answers": "등록된 10개 질문에 모두 한 번씩 답변해 주세요."}
        )

    definitions = {
        row.code: row
        for row in TasteTypeDefinition.objects.filter(code__in=TASTE_TYPE_ORDER)
    }
    if len(definitions) != 6:
        raise ValidationError("취향 유형 설정이 준비되지 않았습니다.")

    scores = {code: 0.0 for code in TASTE_TYPE_ORDER}
    for question in questions:
        answer = answers_by_id[question.question_id]
        rule = next(
            (
                row
                for row in question.score_rules.all()
                if row.answer_value is answer
            ),
            None,
        )
        if rule is None:
            raise ValidationError(
                {"answers": f"{question.order_no}번 질문의 점수 규칙이 없습니다."}
            )
        scores[rule.result_type_id] += rule.score

    config = TasteTestConfig.objects.filter(config_key="default").first()
    calculation_policy = config.calculation_policy if config else {}
    result_code = _select_result_type(scores, answers_by_id, calculation_policy)
    definition = definitions[result_code]
    normalized_scores = {
        code: int(score) if float(score).is_integer() else score
        for code, score in scores.items()
    }
    percentages = _percentages(scores)

    saved_result = None
    is_authenticated = bool(user and user.is_authenticated)
    if is_authenticated:
        saved_result = TasteResult.objects.create(
            user=user,
            result_type=result_code,
            result_summary=definition.summary,
            score_data=normalized_scores,
        )
        keywords = list(
            Keyword.objects.filter(
                name__in=definition.result_keywords,
                keyword_type=Keyword.KeywordType.COMMON,
            )
        )
        saved_result.keywords.set(keywords)
        UserKeyword.objects.filter(
            user=user,
            source_type=UserKeyword.SourceType.TEST,
        ).delete()
        UserKeyword.objects.bulk_create(
            [
                UserKeyword(
                    user=user,
                    keyword=keyword,
                    weight=1.0,
                    source_type=UserKeyword.SourceType.TEST,
                )
                for keyword in keywords
            ]
        )

    return {
        "saved": is_authenticated,
        "result_id": saved_result.id if saved_result else None,
        "result": _serialize_definition(definition),
        "scores": normalized_scores,
        "percentages": percentages,
    }
