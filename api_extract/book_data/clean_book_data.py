"""알라딘 도서 raw JSON을 서비스 및 DB 적재용 JSON으로 정제한다.

DB는 변경하지 않는다. raw 파일을 읽기만 하고 정제 결과를 output_kr에 저장한다.
"""

from __future__ import annotations

import html
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
OUTPUT_DIR = BASE_DIR / "output_kr"
BOOKS_PATH = RAW_DIR / "category_books_with_ebooks.json"
CATEGORY_COUNTS_PATH = RAW_DIR / "category_book_counts.json"

REQUIRED_FIELDS = (
    "itemId",
    "title",
    "author",
    "pubDate",
    "description",
    "cover",
    "categoryName",
    "publisher",
    "customerReviewRank",
)

MISSING_MARKERS = {"", "정보 없음", "N/A", "n/a", "null", "None"}
WHITESPACE_PATTERN = re.compile(r"\s+")

# 출력 이름은 원본의 두 번째 경로명을 유지하고 ID 검색에만 별칭을 사용한다.
CATEGORY_ID_LOOKUP_ALIASES = {
    "만화/라이트노벨": "만화",
}

OPTIONAL_FIELD_MAP = {
    "link": "link",
    "isbn": "isbn",
    "isbn13": "isbn13",
    "priceSales": "price_sales",
    "priceStandard": "price_standard",
    "mallType": "mall_type",
    "stockStatus": "stock_status",
    "mileage": "mileage",
    "salesPoint": "sales_point",
    "adult": "adult",
    "fixedPrice": "fixed_price",
    "seriesInfo": "series_info",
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


def clean_string(value: str) -> str | None:
    cleaned = WHITESPACE_PATTERN.sub(" ", html.unescape(value)).strip()
    return None if cleaned in MISSING_MARKERS else cleaned


def normalize_optional(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        return clean_string(value)
    if isinstance(value, (list, dict)) and not value:
        return None
    return value


def is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_positive_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def is_http_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def is_valid_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def load_category_reference() -> tuple[dict[str, int], dict[int, str]]:
    data = load_json(CATEGORY_COUNTS_PATH)
    if not isinstance(data, list):
        raise ValueError("category_book_counts.json은 배열이어야 합니다.")

    name_to_id: dict[str, int] = {}
    id_to_name: dict[int, str] = {}

    for row in data:
        category_id = row.get("categoryId")
        category_name = clean_string(row.get("categoryName", ""))
        if not is_positive_int(category_id) or category_name is None:
            raise ValueError(f"잘못된 기준 카테고리: {row!r}")
        if category_name in name_to_id or category_id in id_to_name:
            raise ValueError(f"중복된 기준 카테고리: {row!r}")
        name_to_id[category_name] = category_id
        id_to_name[category_id] = category_name

    return name_to_id, id_to_name


def extract_category_name(category_path: str) -> str | None:
    parts = [part.strip() for part in html.unescape(category_path).split(">")]
    if len(parts) < 2 or parts[0] != "국내도서":
        return None
    return clean_string(parts[1])


def get_ebook_list(record: dict[str, Any], item: dict[str, Any]) -> list[Any]:
    outer_list = record.get("ebookList")
    if isinstance(outer_list, list) and outer_list:
        return outer_list

    sub_info = item.get("subInfo")
    if isinstance(sub_info, dict):
        inner_list = sub_info.get("ebookList")
        if isinstance(inner_list, list):
            return inner_list

    return []


def validate_and_clean_item(
    item: dict[str, Any],
    record: dict[str, Any],
    category_name_to_id: dict[str, int],
) -> tuple[dict[str, Any] | None, str | None, str | None, int | None]:
    for field in REQUIRED_FIELDS:
        if field not in item:
            return None, f"missing_required:{field}", None, None

    if not is_positive_int(item["itemId"]):
        return None, "invalid_required:itemId", None, None

    required_strings: dict[str, str] = {}
    for field in ("title", "author", "description", "cover", "categoryName", "publisher"):
        value = item[field]
        if not isinstance(value, str):
            return None, f"invalid_required:{field}", None, None
        cleaned = clean_string(value)
        if cleaned is None:
            return None, f"missing_required:{field}", None, None
        required_strings[field] = cleaned

    pub_date = clean_string(item["pubDate"]) if isinstance(item["pubDate"], str) else None
    if pub_date is None:
        return None, "missing_required:pubDate", None, None
    if not is_valid_date(pub_date):
        return None, "invalid_required:pubDate", None, None

    if not is_http_url(required_strings["cover"]):
        return None, "invalid_required:cover", None, None

    review_rank = item["customerReviewRank"]
    if not is_number(review_rank):
        return None, "invalid_required:customerReviewRank", None, None

    category_name = extract_category_name(required_strings["categoryName"])
    if category_name is None:
        return None, "invalid_required:categoryName", None, None

    lookup_name = CATEGORY_ID_LOOKUP_ALIASES.get(category_name, category_name)
    category_id = category_name_to_id.get(lookup_name)
    if category_id is None:
        return None, "category_not_in_reference", None, None

    cleaned_item: dict[str, Any] = {
        "aladin_item_id": item["itemId"],
        "title": required_strings["title"],
        "author": required_strings["author"],
        "pub_date": pub_date,
        "description": required_strings["description"],
        "cover": required_strings["cover"],
        "publisher": required_strings["publisher"],
        "customer_review_rank": review_rank,
        "has_ebook": bool(get_ebook_list(record, item)),
    }

    for source_field, output_field in OPTIONAL_FIELD_MAP.items():
        value = normalize_optional(item.get(source_field))
        if output_field == "link" and value is not None and not is_http_url(value):
            value = None
        cleaned_item[output_field] = value

    return cleaned_item, None, category_name, category_id


def merge_optional_values(
    target: dict[str, Any],
    incoming: dict[str, Any],
    conflict_fields: Counter[str],
) -> None:
    target["has_ebook"] = bool(target["has_ebook"] or incoming["has_ebook"])

    required_output_fields = {
        "aladin_item_id",
        "title",
        "author",
        "pub_date",
        "description",
        "cover",
        "publisher",
        "customer_review_rank",
    }

    for field, incoming_value in incoming.items():
        if field in {"aladin_item_id", "has_ebook"}:
            continue
        current_value = target.get(field)
        if current_value is None and incoming_value is not None:
            target[field] = incoming_value
        elif (
            field in required_output_fields
            and current_value is not None
            and incoming_value is not None
            and current_value != incoming_value
        ):
            conflict_fields[field] += 1


def main() -> None:
    category_name_to_id, category_id_to_name = load_category_reference()
    raw_data = load_json(BOOKS_PATH)
    groups = raw_data.get("categories") if isinstance(raw_data, dict) else None
    if not isinstance(groups, list):
        raise ValueError("category_books_with_ebooks.json의 categories가 배열이 아닙니다.")

    books_by_id: dict[int, dict[str, Any]] = {}
    categories_by_name: dict[str, int | None] = {}
    book_category_relations: set[tuple[int, str]] = set()
    removed_reasons: Counter[str] = Counter()
    conflict_fields: Counter[str] = Counter()
    input_row_count = 0
    valid_row_count = 0
    duplicate_row_count = 0

    for group in groups:
        source_category_id = group.get("categoryId")
        source_category_name = clean_string(group.get("categoryName", ""))
        if (
            not is_positive_int(source_category_id)
            or source_category_name is None
            or category_id_to_name.get(source_category_id) != source_category_name
        ):
            raise ValueError(f"기준 파일과 다른 수집 카테고리: {group!r}")

        records = group.get("books")
        if not isinstance(records, list):
            raise ValueError(f"books가 배열이 아닙니다: {source_category_name}")

        for record in records:
            input_row_count += 1
            item = record.get("item") if isinstance(record, dict) else None
            if not isinstance(item, dict):
                removed_reasons["invalid_item"] += 1
                continue

            cleaned, reason, category_name, category_id = validate_and_clean_item(
                item,
                record,
                category_name_to_id,
            )
            if reason is not None:
                removed_reasons[reason] += 1
                continue

            valid_row_count += 1
            item_id = cleaned["aladin_item_id"]

            existing_category_id = categories_by_name.get(category_name)
            if category_name not in categories_by_name:
                categories_by_name[category_name] = category_id
            elif (
                existing_category_id is not None
                and category_id is not None
                and existing_category_id != category_id
            ):
                raise ValueError(
                    f"카테고리 이름에 서로 다른 ID가 매핑됨: {category_name}"
                )

            book_category_relations.add((item_id, category_name))

            if item_id in books_by_id:
                duplicate_row_count += 1
                merge_optional_values(books_by_id[item_id], cleaned, conflict_fields)
            else:
                books_by_id[item_id] = cleaned

    book_details = [books_by_id[item_id] for item_id in sorted(books_by_id)]
    category_names = [
        {
            "aladin_category_id": categories_by_name[name],
            "name": name,
        }
        for name in sorted(categories_by_name)
    ]
    book_categories = [
        {
            "aladin_item_id": item_id,
            "category_name": category_name,
            "aladin_category_id": categories_by_name[category_name],
        }
        for item_id, category_name in sorted(book_category_relations)
        if item_id in books_by_id
    ]

    summary = {
        "source_category_count": len(groups),
        "input_row_count": input_row_count,
        "valid_row_count_before_deduplication": valid_row_count,
        "duplicate_row_count": duplicate_row_count,
        "saved_book_count": len(book_details),
        "removed_row_count": input_row_count - valid_row_count,
        "removed_reasons": dict(sorted(removed_reasons.items())),
        "category_count": len(category_names),
        "category_mapped_count": sum(
            category["aladin_category_id"] is not None for category in category_names
        ),
        "category_unmapped_count": sum(
            category["aladin_category_id"] is None for category in category_names
        ),
        "book_category_relation_count": len(book_categories),
        "ebook_available_book_count": sum(book["has_ebook"] for book in book_details),
        "required_field_conflicts_during_merge": dict(sorted(conflict_fields.items())),
    }

    save_json(OUTPUT_DIR / "book_details.json", book_details)
    save_json(OUTPUT_DIR / "category_names.json", category_names)
    save_json(OUTPUT_DIR / "book_categories.json", book_categories)
    save_json(OUTPUT_DIR / "cleaning_summary.json", summary)

    print("도서 데이터 정제가 완료되었습니다.")
    print(f"입력 행: {input_row_count}")
    print(f"필수값 통과 행: {valid_row_count}")
    print(f"중복 행: {duplicate_row_count}")
    print(f"고유 도서: {len(book_details)}")
    print(f"제외 행: {input_row_count - valid_row_count}")
    print(f"카테고리: {len(category_names)}")
    print(f"도서-카테고리 관계: {len(book_categories)}")
    print(f"Ebook 제공 도서: {summary['ebook_available_book_count']}")
    print(f"저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
