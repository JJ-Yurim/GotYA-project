"""기존 축제·행사 데이터를 기준으로 TourAPI의 빈 필드만 보완한다.

안전 원칙:
- 기존 ``seq``와 TourAPI ``contentid``를 동일 ID로 취급하지 않는다.
- 기존 값은 절대 TourAPI 값으로 덮어쓰지 않는다.
- exact/strong 매칭만 자동 보완하고 weak/no-match는 리포트로 분리한다.
- 미매칭 Tour 데이터는 신규 후보 파일에만 기록한다.
- 기존 ``output/festivals_events.json``과 DB는 변경하지 않는다.
"""

from __future__ import annotations

import argparse
import copy
import html
import json
import math
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
CULTURE_OUTPUT_DIR = BASE_DIR.parent / "output"
BASE_PATH = CULTURE_OUTPUT_DIR / "festivals_events.json"
TOUR_PATH = BASE_DIR / "output" / "tour_festivals_cleaned.json"
MERGED_DIR = BASE_DIR / "merged"
MERGED_PATH = MERGED_DIR / "festivals_events_merged.json"
REPORT_PATH = MERGED_DIR / "merge_report.json"
CANDIDATES_PATH = MERGED_DIR / "tour_festivals_new_candidates.json"
CONFLICTS_PATH = MERGED_DIR / "festivals_events_conflicts.json"

WHITESPACE_PATTERN = re.compile(r"\s+")
NON_WORD_PATTERN = re.compile(r"[^0-9a-z가-힣]+")
ENGLISH_PAREN_PATTERN = re.compile(r"\([^)]*[a-zA-Z][^)]*\)")
MISSING_MARKERS = {None, "", "선택안함", "정보 없음", "홈페이지 참고", "[홈페이지 참고]"}
FILL_FIELD_MAP = {
    "address": "address",
    "longitude": "longitude",
    "latitude": "latitude",
    "gpsX": "gpsX",
    "gpsY": "gpsY",
    "thumbnail": "thumbnail",
    "phone": "phone",
    "place": "place",
}


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="기존 축제 데이터 TourAPI 보완 병합")
    parser.add_argument("--base", type=Path, default=BASE_PATH)
    parser.add_argument("--tour", type=Path, default=TOUR_PATH)
    parser.add_argument("--merged", type=Path, default=MERGED_PATH)
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    parser.add_argument("--candidates", type=Path, default=CANDIDATES_PATH)
    parser.add_argument("--conflicts", type=Path, default=CONFLICTS_PATH)
    return parser.parse_args()


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    return WHITESPACE_PATTERN.sub(" ", html.unescape(str(value))).strip()


def is_missing(value: Any) -> bool:
    if isinstance(value, str):
        return clean_text(value) in MISSING_MARKERS
    return value in MISSING_MARKERS


def normalize_title(value: Any) -> str:
    text = ENGLISH_PAREN_PATTERN.sub("", clean_text(value).lower())
    return NON_WORD_PATTERN.sub("", text)


def title_similarity(left: Any, right: Any) -> float:
    left_normalized = normalize_title(left)
    right_normalized = normalize_title(right)
    if not left_normalized or not right_normalized:
        return 0.0
    return SequenceMatcher(None, left_normalized, right_normalized).ratio()


def same_text(left: Any, right: Any) -> bool:
    return NON_WORD_PATTERN.sub("", clean_text(left).lower()) == NON_WORD_PATTERN.sub(
        "", clean_text(right).lower()
    )


def coordinate_distance(base: dict[str, Any], tour: dict[str, Any]) -> float | None:
    try:
        lat1, lng1 = float(base["latitude"]), float(base["longitude"])
        lat2, lng2 = float(tour["latitude"]), float(tour["longitude"])
    except (KeyError, TypeError, ValueError):
        return None
    if not all(math.isfinite(value) for value in (lat1, lng1, lat2, lng2)):
        return None
    return math.hypot(lat1 - lat2, lng1 - lng2)


def match_score(base: dict[str, Any], tour: dict[str, Any]) -> dict[str, Any]:
    similarity = title_similarity(base.get("name"), tour.get("name"))
    normalized_equal = normalize_title(base.get("name")) == normalize_title(tour.get("name"))
    score = 60 if normalized_equal else 45 if similarity >= 0.8 else 30 if similarity >= 0.65 else 0

    start_match = clean_text(base.get("startDate")) == clean_text(tour.get("startDate"))
    end_match = clean_text(base.get("endDate")) == clean_text(tour.get("endDate"))
    area_match = bool(base.get("area") and tour.get("area") and same_text(base["area"], tour["area"]))
    place_similarity = max(
        title_similarity(base.get("place"), tour.get("place")),
        title_similarity(base.get("place"), tour.get("addr2")),
    )
    distance = coordinate_distance(base, tour)

    score += 20 if start_match else 0
    score += 15 if end_match else 0
    score += 10 if area_match else 0
    score += 10 if place_similarity >= 0.65 else 0
    score += 10 if distance is not None and distance <= 0.02 else 0

    # 제목이 거의 다르면 날짜가 같아도 자동 매칭하지 않는다.
    if similarity < 0.65:
        match_type = "no_match"
    elif normalized_equal and start_match and end_match:
        match_type = "exact_match"
    elif score >= 80 and (start_match or end_match) and area_match:
        match_type = "strong_match"
    elif score >= 60:
        match_type = "weak_match"
    else:
        match_type = "no_match"

    return {
        "score": score,
        "matchType": match_type,
        "titleSimilarity": round(similarity, 4),
        "startDateMatch": start_match,
        "endDateMatch": end_match,
        "areaMatch": area_match,
        "placeSimilarity": round(place_similarity, 4),
        "coordinateDistance": round(distance, 6) if distance is not None else None,
    }


def values_conflict(field: str, base_value: Any, tour_value: Any) -> bool:
    if is_missing(base_value) or is_missing(tour_value):
        return False
    if field in {"longitude", "latitude", "gpsX", "gpsY"}:
        try:
            return abs(float(base_value) - float(tour_value)) > 0.001
        except (TypeError, ValueError):
            return True
    return not same_text(base_value, tour_value)


def supplement(base: dict[str, Any], tour: dict[str, Any], match: dict[str, Any]) -> tuple[dict[str, Any], list[str], list[dict[str, Any]]]:
    merged = copy.deepcopy(base)
    filled_fields: list[str] = []
    conflicts: list[dict[str, Any]] = []

    for base_field, tour_field in FILL_FIELD_MAP.items():
        base_value = merged.get(base_field)
        tour_value = tour.get(tour_field)
        if is_missing(base_value) and not is_missing(tour_value):
            merged[base_field] = tour_value
            filled_fields.append(base_field)
        elif values_conflict(base_field, base_value, tour_value):
            conflicts.append({
                "field": base_field,
                "baseValue": base_value,
                "tourValue": tour_value,
            })

    merged["isMapAvailable"] = bool(
        merged.get("longitude") is not None and merged.get("latitude") is not None
    )
    merged["tourApi"] = {
        "matched": True,
        "matchType": match["matchType"],
        "matchScore": match["score"],
        "contentid": tour["tourContentId"],
        "title": tour.get("name"),
        "eventstartdate": tour.get("startDate"),
        "eventenddate": tour.get("endDate"),
        "addr1": tour.get("addr1"),
        "addr2": tour.get("addr2"),
        "mapx": tour.get("longitude"),
        "mapy": tour.get("latitude"),
        "firstimage": tour.get("thumbnail"),
        "firstimage2": tour.get("thumbnailSmall"),
        "tel": tour.get("phone"),
        "progressType": tour.get("progressType"),
        "festivalType": tour.get("festivalType"),
        "classification": tour.get("classification"),
        "filledFields": filled_fields,
        "conflictFields": [conflict["field"] for conflict in conflicts],
    }
    return merged, filled_fields, conflicts


def load_list(path: Path) -> list[dict[str, Any]]:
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


def merge_all(base_items: list[dict[str, Any]], tour_items: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    merged_items: list[dict[str, Any]] = []
    matched_reports: list[dict[str, Any]] = []
    weak_matches: list[dict[str, Any]] = []
    no_matches: list[dict[str, Any]] = []
    conflict_reports: list[dict[str, Any]] = []
    used_tour_ids: set[str] = set()

    for base in base_items:
        candidates = []
        for tour in tour_items:
            if tour["tourContentId"] in used_tour_ids:
                continue
            match = match_score(base, tour)
            candidates.append((match["score"], tour, match))
        candidates.sort(key=lambda candidate: candidate[0], reverse=True)
        _, best_tour, best_match = candidates[0] if candidates else (0, None, {"matchType": "no_match", "score": 0})

        base_summary = {"seq": str(base.get("seq")), "baseName": base.get("name")}
        if best_tour and best_match["matchType"] in {"exact_match", "strong_match"}:
            merged, filled, conflicts = supplement(base, best_tour, best_match)
            merged_items.append(merged)
            used_tour_ids.add(best_tour["tourContentId"])
            report = {
                **base_summary,
                "tourContentId": best_tour["tourContentId"],
                "tourName": best_tour.get("name"),
                **best_match,
                "filledFields": filled,
                "conflictFields": [item["field"] for item in conflicts],
            }
            matched_reports.append(report)
            if conflicts:
                conflict_reports.append({**report, "conflicts": conflicts})
        else:
            merged_items.append(copy.deepcopy(base))
            report = {
                **base_summary,
                "tourContentId": best_tour.get("tourContentId") if best_tour else None,
                "tourName": best_tour.get("name") if best_tour else None,
                **best_match,
            }
            (weak_matches if best_match["matchType"] == "weak_match" else no_matches).append(report)

    new_candidates = []
    for tour in tour_items:
        if tour["tourContentId"] in used_tour_ids:
            continue
        candidate = copy.deepcopy(tour)
        candidate["suggestedSeq"] = f"TOUR_{tour['tourContentId']}"
        candidate["reviewStatus"] = "manual_review_required"
        candidate["projectGenre"] = None
        new_candidates.append(candidate)

    summary = {
        "baseCount": len(base_items),
        "tourCount": len(tour_items),
        "mergedCount": len(merged_items),
        "matchedCount": len(matched_reports),
        "exactMatchCount": sum(item["matchType"] == "exact_match" for item in matched_reports),
        "strongMatchCount": sum(item["matchType"] == "strong_match" for item in matched_reports),
        "weakMatchCount": len(weak_matches),
        "noMatchCount": len(no_matches),
        "newCandidateCount": len(new_candidates),
        "conflictCount": len(conflict_reports),
    }
    report = {
        "summary": summary,
        "policy": {
            "baseDataWins": True,
            "autoMergeTypes": ["exact_match", "strong_match"],
            "tourContentIdIsNotSeq": True,
            "newCandidatesAutomaticallyAdded": False,
            "projectGenreInheritedOnlyFromMatchedBase": True,
        },
        "matched": matched_reports,
        "weakMatches": weak_matches,
        "noMatches": no_matches,
    }
    return merged_items, report, new_candidates, conflict_reports


def main() -> None:
    args = parse_arguments()
    base_items = load_list(args.base)
    tour_items = load_list(args.tour)
    merged, report, candidates, conflicts = merge_all(base_items, tour_items)
    save_json(args.merged, merged)
    save_json(args.report, report)
    save_json(args.candidates, candidates)
    save_json(args.conflicts, conflicts)
    summary = report["summary"]
    print(f"기존 데이터: {summary['baseCount']}건")
    print(f"자동 보완 매칭: {summary['matchedCount']}건")
    print(f"수동 검토 후보: {summary['newCandidateCount']}건")
    print(f"기존 output 파일과 DB는 변경하지 않았습니다: {args.merged}")


if __name__ == "__main__":
    main()
