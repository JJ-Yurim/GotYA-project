"""TourAPI 행사/공연/축제 목록을 병합 전용 중간 데이터로 정제한다.

이 스크립트는 기존 문화 데이터나 DB를 변경하지 않는다. TourAPI의
``contentid``는 ``tourContentId``로 보존하며 프로젝트의 ``seq``로 사용하지 않는다.
또한 contentTypeId=15는 행사/공연/축제 통합 타입이므로 프로젝트 장르를 임의로
부여하지 않는다.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


BASE_DIR = Path(__file__).resolve().parent
RAW_PATH = BASE_DIR / "raw" / "tour_festivals_list_raw.json"
OUTPUT_PATH = BASE_DIR / "output" / "tour_festivals_cleaned.json"
SUMMARY_PATH = BASE_DIR / "output" / "tour_cleaning_summary.json"

WHITESPACE_PATTERN = re.compile(r"\s+")
PARENTHETICAL_PATTERN = re.compile(r"\s*\([^)]*\)\s*")
MISSING_MARKERS = {"", "선택안함", "정보 없음", "홈페이지 참고", "[홈페이지 참고]"}

AREA_ALIASES = {
    "서울특별시": "서울", "부산광역시": "부산", "대구광역시": "대구",
    "인천광역시": "인천", "광주광역시": "광주", "대전광역시": "대전",
    "울산광역시": "울산", "세종특별자치시": "세종", "세종시": "세종",
    "경기도": "경기", "강원특별자치도": "강원", "강원도": "강원",
    "충청북도": "충북", "충청남도": "충남", "전북특별자치도": "전북",
    "전라북도": "전북", "전라남도": "전남", "경상북도": "경북",
    "경상남도": "경남", "제주특별자치도": "제주", "제주도": "제주",
}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TourAPI 목록 데이터 정제")
    parser.add_argument("--input", type=Path, default=RAW_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--summary", type=Path, default=SUMMARY_PATH)
    return parser.parse_args()


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = WHITESPACE_PATTERN.sub(" ", html.unescape(str(value))).strip()
    return None if text in MISSING_MARKERS else text


def valid_url(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    parsed = urlparse(text)
    return text if parsed.scheme in {"http", "https"} and parsed.netloc else None


def coordinate(value: Any, minimum: float, maximum: float) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) and minimum <= number <= maximum else None


def compact_date(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    try:
        return datetime.strptime(text, "%Y%m%d").strftime("%Y%m%d")
    except ValueError:
        return None


def combine_address(addr1: str | None, addr2: str | None) -> str | None:
    if not addr1:
        return addr2
    if not addr2 or addr2 in addr1:
        return addr1
    return f"{addr1} {addr2}"


def extract_region(address: str | None) -> tuple[str | None, str | None]:
    if not address:
        return None, None
    tokens = address.split()
    area = AREA_ALIASES.get(tokens[0])
    if not area or len(tokens) < 2:
        return area, None
    sigungu = tokens[1]
    if sigungu.endswith("시") and len(tokens) > 2 and tokens[2].endswith("구"):
        sigungu = f"{sigungu} {tokens[2]}"
    return area, sigungu


def classification(raw: dict[str, Any]) -> dict[str, Any]:
    level1 = clean_text(raw.get("lclsSystm1"))
    level2 = clean_text(raw.get("lclsSystm2"))
    level3 = clean_text(raw.get("lclsSystm3"))
    hierarchy_valid = bool(
        level1
        and (not level2 or level2.startswith(level1))
        and (not level3 or (level2 and level3.startswith(level2)))
    )
    return {
        "level1Code": level1,
        "level2Code": level2,
        "level3Code": level3,
        "level1Name": None,
        "level2Name": None,
        "level3Name": None,
        "hierarchyValid": hierarchy_valid,
        "projectMainCategory": None,
        "projectSubCategory": None,
        "mappingStatus": "pending_official_code_lookup",
    }


def clean_item(raw: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    content_id = clean_text(raw.get("contentid"))
    name = clean_text(raw.get("title"))
    start_date = compact_date(raw.get("eventstartdate"))
    end_date = compact_date(raw.get("eventenddate"))
    if not content_id:
        return None, "missing_contentid"
    if not name:
        return None, "missing_title"
    if not start_date or not end_date:
        return None, "invalid_date"
    if start_date > end_date:
        return None, "start_after_end"

    addr1 = clean_text(raw.get("addr1"))
    addr2 = clean_text(raw.get("addr2"))
    address = combine_address(addr1, addr2)
    area, sigungu = extract_region(addr1 or address)
    longitude = coordinate(raw.get("mapx"), -180, 180)
    latitude = coordinate(raw.get("mapy"), -90, 90)

    return {
        "tourContentId": content_id,
        "contentTypeId": clean_text(raw.get("contenttypeid")),
        "name": name,
        "startDate": start_date,
        "endDate": end_date,
        "place": addr2,
        "area": area,
        "sigungu": sigungu,
        "address": address,
        "addr1": addr1,
        "addr2": addr2,
        "zipcode": clean_text(raw.get("zipcode")),
        "longitude": longitude,
        "latitude": latitude,
        "gpsX": longitude,
        "gpsY": latitude,
        "thumbnail": valid_url(raw.get("firstimage")) or valid_url(raw.get("firstimage2")),
        "thumbnailSmall": valid_url(raw.get("firstimage2")),
        "phone": clean_text(raw.get("tel")),
        "progressType": clean_text(raw.get("progresstype")),
        "festivalType": clean_text(raw.get("festivaltype")),
        "isMapAvailable": longitude is not None and latitude is not None,
        "source": "tour_api",
        "classification": classification(raw),
        "raw": raw,
    }, None


def load_json(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
        raise ValueError(f"객체 배열 JSON이 아닙니다: {path}")
    return data


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def clean_all(input_path: Path, output_path: Path, summary_path: Path) -> dict[str, Any]:
    raw_items = load_json(input_path)
    cleaned_items: list[dict[str, Any]] = []
    reasons: Counter[str] = Counter()
    seen_ids: set[str] = set()

    for raw in raw_items:
        item, reason = clean_item(raw)
        if reason:
            reasons[reason] += 1
            continue
        content_id = item["tourContentId"]
        if content_id in seen_ids:
            reasons["duplicate_contentid"] += 1
            continue
        seen_ids.add(content_id)
        cleaned_items.append(item)

    summary = {
        "inputCount": len(raw_items),
        "savedCount": len(cleaned_items),
        "removedCount": len(raw_items) - len(cleaned_items),
        "removedReasons": dict(sorted(reasons.items())),
        "mapAvailableCount": sum(item["isMapAvailable"] for item in cleaned_items),
        "classificationPendingCount": len(cleaned_items),
        "invalidClassificationHierarchyCount": sum(
            not item["classification"]["hierarchyValid"] for item in cleaned_items
        ),
        "note": "프로젝트 장르는 공식 분류 코드명 확인 전까지 부여하지 않음",
    }
    save_json(output_path, cleaned_items)
    save_json(summary_path, summary)
    return summary


def main() -> None:
    args = parse_arguments()
    summary = clean_all(args.input, args.output, args.summary)
    print(f"TourAPI 정제 완료: {summary['savedCount']}건")
    print(f"지도 가능: {summary['mapAvailableCount']}건")
    print(f"분류 검토 대기: {summary['classificationPendingCount']}건")
    print(f"저장 위치: {args.output}")


if __name__ == "__main__":
    main()
