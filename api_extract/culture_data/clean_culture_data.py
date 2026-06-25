"""문화행사 raw JSON을 서비스용 JSON으로 정제한다.

이 스크립트는 DB를 변경하지 않는다. ``raw`` 디렉터리는 읽기만 하며 정제된
결과와 요약을 ``output`` 디렉터리에 저장한다.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
from collections import Counter
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
OUTPUT_DIR = BASE_DIR / "output"

DATA_FILES = (
    "performances.json",
    "exhibitions.json",
    "education_experience.json",
    "festivals_events.json",
    "family_children.json",
    "sports_other.json",
)

REQUIRED_FIELDS = (
    "seq",
    "name",
    "cultureMainCategory",
    "cultureSubCategory",
    "startDate",
    "endDate",
    "thumbnail",
    "url",
)

MISSING_MARKERS = {
    "",
    "정보 없음",
    "N/A",
    "n/a",
    "null",
    "None",
}

HTML_ENTITY_PATTERN = re.compile(
    r"&(?:#[0-9]+|#x[0-9a-fA-F]+|[a-zA-Z]+);"
)
WHITESPACE_PATTERN = re.compile(r"\s+")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="문화행사 raw JSON 정제")
    parser.add_argument(
        "--reference-date",
        default=date.today().strftime("%Y%m%d"),
        help="종료 행사 판정 기준일(YYYYMMDD). 기본값은 실행일",
    )
    return parser.parse_args()


def parse_compact_date(value: str, field_name: str) -> date:
    try:
        return datetime.strptime(value, "%Y%m%d").date()
    except (TypeError, ValueError) as error:
        raise ValueError(f"{field_name} 형식 오류: {value!r}") from error


def clean_string(value: str) -> tuple[str | None, bool]:
    had_html_entity = bool(HTML_ENTITY_PATTERN.search(value))
    cleaned = WHITESPACE_PATTERN.sub(" ", html.unescape(value)).strip()

    if cleaned in MISSING_MARKERS:
        return None, had_html_entity

    return cleaned, had_html_entity


def normalize_value(value: Any) -> tuple[Any, bool, bool]:
    """값과 HTML 변환 여부, 누락값 변환 여부를 반환한다."""
    if value is None:
        return None, False, False

    if not isinstance(value, str):
        return value, False, False

    cleaned, had_html_entity = clean_string(value)
    became_null = cleaned is None and value.strip() not in {"", "null", "None"}
    return cleaned, had_html_entity, became_null


def is_valid_http_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False

    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def to_coordinate(value: Any, minimum: float, maximum: float) -> float | None:
    if value is None:
        return None

    try:
        number = float(value)
    except (TypeError, ValueError):
        return None

    if not math.isfinite(number) or not minimum <= number <= maximum:
        return None

    return number


def clean_item(
    raw_item: dict[str, Any],
    reference_date: date,
) -> tuple[dict[str, Any] | None, str | None, Counter[str]]:
    stats: Counter[str] = Counter()
    item: dict[str, Any] = {}

    for field, value in raw_item.items():
        normalized, had_html_entity, became_null = normalize_value(value)
        item[field] = normalized
        stats["html_decoded_fields"] += int(had_html_entity)
        stats["missing_markers_to_null"] += int(became_null)

    for field in REQUIRED_FIELDS:
        if item.get(field) is None:
            return None, f"missing_required:{field}", stats

    if not is_valid_http_url(item["thumbnail"]):
        return None, "invalid_thumbnail_url", stats

    if not is_valid_http_url(item["url"]):
        return None, "invalid_detail_url", stats

    try:
        start_date = parse_compact_date(item["startDate"], "startDate")
        end_date = parse_compact_date(item["endDate"], "endDate")
    except ValueError:
        return None, "invalid_date", stats

    if start_date > end_date:
        return None, "start_after_end", stats

    if end_date < reference_date:
        return None, "expired", stats

    longitude = to_coordinate(item.get("longitude"), -180, 180)
    latitude = to_coordinate(item.get("latitude"), -90, 90)

    # longitude/latitude가 비어 있고 원본 GPS 값만 있으면 GPS 값을 사용한다.
    if longitude is None:
        longitude = to_coordinate(item.get("gpsX"), -180, 180)
    if latitude is None:
        latitude = to_coordinate(item.get("gpsY"), -90, 90)

    item["longitude"] = longitude
    item["latitude"] = latitude
    item["gpsX"] = longitude
    item["gpsY"] = latitude
    item["isMapAvailable"] = longitude is not None and latitude is not None

    if not item["isMapAvailable"]:
        stats["map_unavailable"] += 1

    return item, None, stats


def load_items(file_path: Path) -> list[dict[str, Any]]:
    with file_path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, list):
        raise ValueError(f"목록 JSON이 아닙니다: {file_path}")

    if not all(isinstance(item, dict) for item in data):
        raise ValueError(f"객체가 아닌 항목이 있습니다: {file_path}")

    return data


def save_json(data: Any, file_path: Path) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with file_path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def clean_all(reference_date: date) -> dict[str, Any]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    seen_sequences: set[str] = set()
    total_stats: Counter[str] = Counter()
    removed_reasons: Counter[str] = Counter()
    file_summaries: dict[str, dict[str, int]] = {}

    for file_name in DATA_FILES:
        source_path = RAW_DIR / file_name
        output_path = OUTPUT_DIR / file_name
        raw_items = load_items(source_path)
        cleaned_items: list[dict[str, Any]] = []
        file_reasons: Counter[str] = Counter()

        for raw_item in raw_items:
            total_stats["input_count"] += 1
            cleaned_item, reason, item_stats = clean_item(raw_item, reference_date)
            total_stats.update(item_stats)

            if reason is not None:
                removed_reasons[reason] += 1
                file_reasons[reason] += 1
                continue

            sequence = str(cleaned_item["seq"])
            if sequence in seen_sequences:
                removed_reasons["duplicate_seq"] += 1
                file_reasons["duplicate_seq"] += 1
                continue

            seen_sequences.add(sequence)
            cleaned_items.append(cleaned_item)
            total_stats["saved_count"] += 1

        save_json(cleaned_items, output_path)
        file_summaries[file_name] = {
            "input_count": len(raw_items),
            "saved_count": len(cleaned_items),
            "removed_count": len(raw_items) - len(cleaned_items),
            **dict(sorted(file_reasons.items())),
        }

    summary = {
        "reference_date": reference_date.strftime("%Y%m%d"),
        "input_count": total_stats["input_count"],
        "saved_count": total_stats["saved_count"],
        "removed_count": total_stats["input_count"] - total_stats["saved_count"],
        "removed_reasons": dict(sorted(removed_reasons.items())),
        "html_decoded_fields": total_stats["html_decoded_fields"],
        "missing_markers_to_null": total_stats["missing_markers_to_null"],
        "map_unavailable_count": total_stats["map_unavailable"],
        "files": file_summaries,
    }
    save_json(summary, OUTPUT_DIR / "cleaning_summary.json")
    return summary


def main() -> None:
    arguments = parse_arguments()
    reference_date = parse_compact_date(arguments.reference_date, "reference-date")
    summary = clean_all(reference_date)

    print("문화 데이터 정제가 완료되었습니다.")
    print(f"기준일: {summary['reference_date']}")
    print(f"입력: {summary['input_count']}건")
    print(f"저장: {summary['saved_count']}건")
    print(f"제외: {summary['removed_count']}건")
    print(f"제외 사유: {summary['removed_reasons']}")
    print(f"지도 표시 불가: {summary['map_unavailable_count']}건")
    print(f"저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
