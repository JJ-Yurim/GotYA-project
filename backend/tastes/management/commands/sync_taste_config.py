import json

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from tastes.models import (
    Keyword,
    TasteQuestion,
    TasteScoreRule,
    TasteTestConfig,
    TasteTypeDefinition,
)


CONFIG_PATH = settings.BASE_DIR / "tastes" / "fixtures" / "taste_test_config.json"
REQUIRED_CONFIG_KEYS = {
    "test_meta",
    "result_types",
    "questions",
    "result_keyword_map",
    "calculation_policy",
    "score_rules",
    "recommendation_db_mapping",
}


def load_config():
    if not CONFIG_PATH.exists():
        raise CommandError(f"취향 설정 fixture가 없습니다: {CONFIG_PATH}")

    try:
        with CONFIG_PATH.open("r", encoding="utf-8") as file:
            config = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise CommandError(f"취향 설정 fixture를 읽을 수 없습니다: {CONFIG_PATH}") from exc

    missing_keys = REQUIRED_CONFIG_KEYS - set(config)
    if missing_keys:
        missing = ", ".join(sorted(missing_keys))
        raise CommandError(f"취향 설정 fixture 필수 키가 없습니다: {missing}")

    result_codes = {row.get("code") for row in config["result_types"]}
    mapping_codes = set(config["recommendation_db_mapping"])
    keyword_codes = set(config["result_keyword_map"])
    if not result_codes or result_codes != mapping_codes or result_codes != keyword_codes:
        raise CommandError(
            "취향 유형, 결과 키워드, 추천 DB 매핑의 유형 코드가 일치하지 않습니다."
        )

    return config


class Command(BaseCommand):
    help = "정제된 취향 유형, 질문, 점수 규칙과 정책을 DB에 누적 동기화합니다."

    @transaction.atomic
    def handle(self, *args, **options):
        config = load_config()
        type_rows = config["result_types"]
        question_rows = config["questions"]
        rule_rows = config["score_rules"]
        result_keyword_map = config["result_keyword_map"]
        recommendation_mapping = config["recommendation_db_mapping"]
        active_type_codes = {row["code"] for row in type_rows}
        active_question_ids = {row["question_id"] for row in question_rows}
        active_rule_keys = {
            (row["question_id"], row["answer_value"])
            for row in rule_rows
        }

        type_by_code = {}
        for row in type_rows:
            code = row["code"]
            taste_type, _ = TasteTypeDefinition.objects.update_or_create(
                code=code,
                defaults={
                    "name": row["name"],
                    "base_type": row["base_type"],
                    "subtitle": row["subtitle"],
                    "summary": row["summary"],
                    "description": row["description"],
                    "keywords": row["keywords"],
                    "recommendation_guide": row["recommendation"],
                    "recommendation_db_mapping": recommendation_mapping[code],
                    "result_keywords": result_keyword_map[code],
                    "character_concept": row.get("character_concept"),
                },
            )
            type_by_code[code] = taste_type
            for keyword_name in result_keyword_map[code]:
                Keyword.objects.get_or_create(
                    name=keyword_name,
                    keyword_type=Keyword.KeywordType.COMMON,
                )

        TasteScoreRule.objects.exclude(
            question__question_id__in=active_question_ids,
        ).delete()
        TasteScoreRule.objects.exclude(
            result_type_id__in=active_type_codes,
        ).delete()
        TasteQuestion.objects.exclude(question_id__in=active_question_ids).delete()
        TasteTypeDefinition.objects.exclude(code__in=active_type_codes).delete()

        question_by_external_id = {}
        for row in question_rows:
            question, _ = TasteQuestion.objects.update_or_create(
                question_id=row["question_id"],
                defaults={
                    "order_no": row["order_no"],
                    "question_text": row["question_text"],
                },
            )
            question_by_external_id[question.question_id] = question

        for row in rule_rows:
            question = question_by_external_id.get(row["question_id"])
            taste_type = type_by_code.get(row["result_code"])
            if question is None or taste_type is None:
                raise CommandError(f"점수 규칙 참조가 유효하지 않습니다: {row}")
            TasteScoreRule.objects.update_or_create(
                question=question,
                answer_value=row["answer_value"],
                defaults={
                    "result_type": taste_type,
                    "score": row["score"],
                },
            )

        stale_rules = [
            rule.id
            for rule in TasteScoreRule.objects.select_related("question")
            if (rule.question.question_id, rule.answer_value) not in active_rule_keys
        ]
        if stale_rules:
            TasteScoreRule.objects.filter(id__in=stale_rules).delete()

        TasteTestConfig.objects.update_or_create(
            config_key="default",
            defaults={
                "test_meta": config["test_meta"],
                "calculation_policy": config["calculation_policy"],
            },
        )

        self.stdout.write(self.style.SUCCESS(
            "취향 설정 동기화 완료: "
            f"유형 {len(type_by_code)}, 질문 {len(question_by_external_id)}, "
            f"점수 규칙 {len(rule_rows)}"
        ))
