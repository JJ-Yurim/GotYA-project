"""필수값을 충족한 TourAPI 신규 데이터를 기존 문화 정제 파일에 추가한다."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
CULTURE_OUTPUT_DIR = BASE_DIR.parent / "output"
INPUT_PATH = BASE_DIR / "output" / "tour_festivals_enriched.json"
SUMMARY_PATH = BASE_DIR / "merged" / "tour_addition_summary.json"
REJECTED_PATH = BASE_DIR / "merged" / "tour_rejected_missing_required.json"

REQUIRED_FIELDS = (
    "seq", "name", "cultureMainCategory", "cultureSubCategory",
    "startDate", "endDate", "thumbnail", "url",
)

OFFICIAL_NAMES = {
    "EV010100": "문화관광축제", "EV010200": "문화예술축제",
    "EV010300": "지역특산물축제", "EV010400": "전통역사축제",
    "EV010500": "생태자연축제", "EV010600": "기타축제",
    "EV020100": "전통공연", "EV020200": "연극", "EV020300": "뮤지컬",
    "EV020400": "오페라", "EV020500": "무용", "EV020600": "클래식음악회",
    "EV020700": "대중콘서트", "EV020800": "영화", "EV020900": "기타공연",
    "EV021000": "넌버벌", "EV030100": "전시회", "EV030200": "박람회",
    "EV030300": "스포츠경기", "EV030400": "기타행사",
}


def load_list(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError(f"목록 JSON이 아닙니다: {path}")
    return data


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def category_mapping(code: str) -> dict[str, str] | None:
    if code.startswith("EV01") or code == "EV030400":
        return {
            "file": "festivals_events.json", "main": "축제·행사",
            "sub": "행사/축제", "realmCode": "F000", "realmName": "행사/축제",
        }
    if code.startswith("EV02"):
        if code == "EV020100":
            sub, realm_code = "국악", "B002"
        elif code == "EV020200":
            sub, realm_code = "연극", "A000"
        elif code in {"EV020300", "EV020400"}:
            sub, realm_code = "뮤지컬/오페라", "B003"
        elif code == "EV020500":
            sub, realm_code = "무용/발레", "C000"
        elif code in {"EV020600", "EV020700"}:
            sub, realm_code = "음악/콘서트", "B000"
        else:
            sub, realm_code = "기타공연", code
        return {
            "file": "performances.json", "main": "공연", "sub": sub,
            "realmCode": realm_code, "realmName": sub,
        }
    if code in {"EV030100", "EV030200"}:
        return {
            "file": "exhibitions.json", "main": "전시", "sub": "전시",
            "realmCode": "D000", "realmName": "전시",
        }
    if code == "EV030300":
        return {
            "file": "sports_other.json", "main": "스포츠·기타", "sub": "기타",
            "realmCode": "L000", "realmName": "기타",
        }
    return None


def convert(item: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None, str | None]:
    code = str(item.get("classification", {}).get("level3Code") or "")
    mapping = category_mapping(code)
    if not mapping:
        return None, None, "unmapped_classification"

    row = {
        "seq": f"TOUR_{item['tourContentId']}",
        "name": item.get("name"),
        "cultureMainCategory": mapping["main"],
        "cultureSubCategory": mapping["sub"],
        "realmCode": mapping["realmCode"],
        "realmName": mapping["realmName"],
        "startDate": item.get("startDate"),
        "endDate": item.get("endDate"),
        "place": item.get("place"),
        "area": item.get("area"),
        "sigungu": item.get("sigungu"),
        "address": item.get("address"),
        "longitude": item.get("longitude"),
        "latitude": item.get("latitude"),
        "gpsX": item.get("gpsX"),
        "gpsY": item.get("gpsY"),
        "thumbnail": item.get("thumbnail"),
        "url": item.get("url"),
        "phone": item.get("phone"),
        "price": item.get("price"),
        "isMapAvailable": bool(
            item.get("longitude") is not None and item.get("latitude") is not None
        ),
    }
    missing = [field for field in REQUIRED_FIELDS if row.get(field) in {None, ""}]
    if missing:
        return None, mapping["file"], f"missing_required:{','.join(missing)}"
    return row, mapping["file"], None


def main() -> None:
    source_items = load_list(INPUT_PATH)
    target_names = {
        "performances.json", "exhibitions.json", "festivals_events.json", "sports_other.json"
    }
    targets = {
        name: load_list(CULTURE_OUTPUT_DIR / name) for name in target_names
    }
    existing_sequences = {
        str(row["seq"]) for rows in targets.values() for row in rows
    }
    added: Counter[str] = Counter()
    rejected: list[dict[str, Any]] = []
    skipped_existing = 0

    for item in source_items:
        row, target_name, reason = convert(item)
        if reason:
            rejected.append({
                "tourContentId": item.get("tourContentId"),
                "name": item.get("name"),
                "reason": reason,
                "missingThumbnail": not bool(item.get("thumbnail")),
                "missingUrl": not bool(item.get("url")),
            })
            continue
        if row["seq"] in existing_sequences:
            skipped_existing += 1
            continue
        targets[target_name].append(row)
        existing_sequences.add(row["seq"])
        added[target_name] += 1

    for name, rows in targets.items():
        save_json(CULTURE_OUTPUT_DIR / name, rows)
    save_json(REJECTED_PATH, rejected)

    summary = {
        "sourceCount": len(source_items),
        "addedCount": sum(added.values()),
        "addedByFile": dict(sorted(added.items())),
        "rejectedCount": len(rejected),
        "rejectedReasons": dict(sorted(Counter(x["reason"] for x in rejected).items())),
        "skippedExistingCount": skipped_existing,
        "requiredFields": list(REQUIRED_FIELDS),
        "outputCounts": {name: len(rows) for name, rows in sorted(targets.items())},
    }
    save_json(SUMMARY_PATH, summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
