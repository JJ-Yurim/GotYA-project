"""원본 취향 테스트 JSON을 DB 적재 및 추천 런타임용으로 정제한다.

원본 ``api_extract/taste_test_config.json``은 읽기만 한다. 정제 결과는 이 폴더의
output에 저장하고, AI 추천 코드가 읽는 backend fixture도 함께 생성한다.
"""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any


ROOT_DIR = Path(__file__).resolve().parents[2]
SOURCE_PATH = ROOT_DIR / "api_extract" / "taste_test_config.json"
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
BACKEND_FIXTURE_PATH = (
    ROOT_DIR / "backend" / "tastes" / "fixtures" / "taste_test_config.json"
)

MOVIE_GENRE_IDS = {
    "action": 28,
    "adventure": 12,
    "animation": 16,
    "comedy": 35,
    "crime": 80,
    "documentary": 99,
    "drama": 18,
    "family": 10751,
    "fantasy": 14,
    "history": 36,
    "horror": 27,
    "music": 10402,
    "mystery": 9648,
    "romance": 10749,
    "science_fiction": 878,
    "thriller": 53,
    "tv_movie": 10770,
    "war": 10752,
    "western": 37,
}

BOOK_KEYWORD_TO_CATEGORY_NAME = {
    "에세이": "에세이",
    "대중문화": "예술/대중문화",
    "만화": "만화/라이트노벨",
    "라이트노벨": "만화/라이트노벨",
    "소설": "소설/시/희곡",
    "시": "소설/시/희곡",
    "인문": "인문학",
    "역사": "역사",
    "사회": "사회과학",
    "과학": "과학",
    "여행": "여행",
    "취미": "건강/취미",
    "건강": "건강/취미",
    "자기계발": "자기계발",
    "요리": "요리/살림",
    "살림": "요리/살림",
}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    with temporary_path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")
    temporary_path.replace(path)


def require_nonempty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}은 비어 있지 않은 문자열이어야 합니다.")
    return value.strip()


def load_book_category_ids() -> dict[str, int]:
    path = ROOT_DIR / "api_extract" / "book_data" / "output_kr" / "category_names.json"
    rows = load_json(path)
    return {
        row["name"]: row["aladin_category_id"]
        for row in rows
        if row.get("aladin_category_id") is not None
    }


def build_recommendation_db_mapping(
    result_types: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    book_category_ids = load_book_category_ids()
    mapping = {}

    for result in result_types:
        recommendation = result["recommendation"]
        movie_ids = []
        for genre in recommendation["movie_genres"]:
            if genre not in MOVIE_GENRE_IDS:
                raise ValueError(f"알 수 없는 TMDB 장르 키: {genre}")
            movie_ids.append(MOVIE_GENRE_IDS[genre])

        category_ids = []
        for keyword in recommendation["book_keywords"]:
            category_name = BOOK_KEYWORD_TO_CATEGORY_NAME.get(keyword)
            category_id = book_category_ids.get(category_name)
            if category_id is not None and category_id not in category_ids:
                category_ids.append(category_id)

        mapping[result["code"]] = {
            "movie_genre_ids": movie_ids,
            "book_category_ids": category_ids,
            "culture_sub_categories": recommendation["culture_categories"],
        }

    return mapping


def clean_config(config: dict[str, Any]) -> dict[str, Any]:
    required_top_keys = {
        "test_meta",
        "result_types",
        "questions",
        "score_rules",
        "result_keyword_map",
        "calculation_policy",
        "db_mapping",
    }
    missing = required_top_keys - set(config)
    if missing:
        raise ValueError(f"원본 설정의 필수 키가 없습니다: {sorted(missing)}")

    result_types = config["result_types"]
    codes = [require_nonempty_string(row.get("code"), "result code") for row in result_types]
    if len(codes) != len(set(codes)):
        raise ValueError("중복된 취향 유형 코드가 있습니다.")
    code_set = set(codes)

    taste_types = []
    for row in result_types:
        code = row["code"]
        if not isinstance(row.get("description"), list):
            raise ValueError(f"{code} description은 배열이어야 합니다.")
        if not isinstance(row.get("recommendation"), dict):
            raise ValueError(f"{code} recommendation은 객체여야 합니다.")
        taste_types.append({
            "code": code,
            "name": require_nonempty_string(row.get("name"), f"{code}.name"),
            "base_type": require_nonempty_string(row.get("base_type"), f"{code}.base_type"),
            "subtitle": require_nonempty_string(row.get("subtitle"), f"{code}.subtitle"),
            "summary": require_nonempty_string(row.get("summary"), f"{code}.summary"),
            "description": row["description"],
            "keywords": row.get("keywords", []),
            "recommendation_guide": row["recommendation"],
            "result_keywords": config["result_keyword_map"].get(code, []),
            "character_concept": row.get("character_concept"),
        })

    question_ids = []
    question_orders = []
    questions = []
    for row in config["questions"]:
        question_id = row.get("id")
        order_no = row.get("order_no")
        if not isinstance(question_id, int) or isinstance(question_id, bool):
            raise ValueError(f"질문 ID가 유효하지 않습니다: {row}")
        if not isinstance(order_no, int) or isinstance(order_no, bool):
            raise ValueError(f"질문 순서가 유효하지 않습니다: {row}")
        question_ids.append(question_id)
        question_orders.append(order_no)
        questions.append({
            "question_id": question_id,
            "order_no": order_no,
            "question_text": require_nonempty_string(
                row.get("question_text"), f"question {question_id}"
            ),
        })
    if len(question_ids) != len(set(question_ids)):
        raise ValueError("중복된 질문 ID가 있습니다.")
    if len(question_orders) != len(set(question_orders)):
        raise ValueError("중복된 질문 순서가 있습니다.")

    rules = []
    rule_keys = []
    question_id_set = set(question_ids)
    for row in config["score_rules"]:
        question_id = row.get("question_id")
        answer_value = row.get("answer_value")
        result_code = row.get("result_code")
        score = row.get("score")
        if question_id not in question_id_set:
            raise ValueError(f"점수 규칙의 질문이 없습니다: {row}")
        if type(answer_value) is not bool:
            raise ValueError(f"answer_value는 bool이어야 합니다: {row}")
        if result_code not in code_set:
            raise ValueError(f"점수 규칙의 취향 유형이 없습니다: {row}")
        if not isinstance(score, (int, float)) or isinstance(score, bool):
            raise ValueError(f"점수가 숫자가 아닙니다: {row}")
        key = (question_id, answer_value)
        rule_keys.append(key)
        rules.append({
            "question_id": question_id,
            "answer_value": answer_value,
            "result_code": result_code,
            "score": score,
        })
    duplicate_rule_keys = [key for key, count in Counter(rule_keys).items() if count > 1]
    if duplicate_rule_keys:
        raise ValueError(f"질문·답변별 점수 규칙이 중복됩니다: {duplicate_rule_keys}")

    if set(config["result_keyword_map"]) != code_set:
        raise ValueError("result_keyword_map의 취향 코드 구성이 일치하지 않습니다.")

    recommendation_db_mapping = build_recommendation_db_mapping(result_types)
    runtime_config = dict(config)
    runtime_config["recommendation_db_mapping"] = recommendation_db_mapping

    return {
        "taste_types": taste_types,
        "questions": questions,
        "score_rules": rules,
        "policy": {
            "config_key": "default",
            "test_meta": config["test_meta"],
            "calculation_policy": config["calculation_policy"],
        },
        "recommendation_db_mapping": recommendation_db_mapping,
        "runtime_config": runtime_config,
    }


def main() -> None:
    source_sha256 = hashlib.sha256(SOURCE_PATH.read_bytes()).hexdigest()
    source = load_json(SOURCE_PATH)
    cleaned = clean_config(source)

    save_json(OUTPUT_DIR / "taste_types.json", cleaned["taste_types"])
    save_json(OUTPUT_DIR / "taste_questions.json", cleaned["questions"])
    save_json(OUTPUT_DIR / "taste_score_rules.json", cleaned["score_rules"])
    save_json(OUTPUT_DIR / "taste_test_policy.json", cleaned["policy"])
    save_json(
        OUTPUT_DIR / "recommendation_db_mapping.json",
        cleaned["recommendation_db_mapping"],
    )
    save_json(BACKEND_FIXTURE_PATH, cleaned["runtime_config"])
    save_json(OUTPUT_DIR / "cleaning_summary.json", {
        "taste_type_count": len(cleaned["taste_types"]),
        "question_count": len(cleaned["questions"]),
        "score_rule_count": len(cleaned["score_rules"]),
        "recommendation_mapping_count": len(cleaned["recommendation_db_mapping"]),
        "source_path": str(SOURCE_PATH.relative_to(ROOT_DIR)),
        "backend_fixture_path": str(BACKEND_FIXTURE_PATH.relative_to(ROOT_DIR)),
        "source_sha256": source_sha256,
    })

    print("취향 테스트 설정 정제가 완료되었습니다.")
    print(f"취향 유형: {len(cleaned['taste_types'])}개")
    print(f"질문: {len(cleaned['questions'])}개")
    print(f"점수 규칙: {len(cleaned['score_rules'])}개")
    print(f"저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
