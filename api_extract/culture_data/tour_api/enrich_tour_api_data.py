"""TourAPI 신규 후보의 홈페이지와 누락 이미지를 상세 API로 보강한다."""

from __future__ import annotations

import argparse
import concurrent.futures
import html
import json
import os
import re
import time
import threading
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
CULTURE_DIR = BASE_DIR.parent
INPUT_PATH = BASE_DIR / "output" / "tour_festivals_cleaned.json"
OUTPUT_PATH = BASE_DIR / "output" / "tour_festivals_enriched.json"
SUMMARY_PATH = BASE_DIR / "output" / "tour_enrichment_summary.json"
RAW_PATH = BASE_DIR / "raw" / "tour_festivals_enrichment_raw.json"
ENV_PATH = CULTURE_DIR / ".env"
API_BASE = "https://apis.data.go.kr/B551011/KorService2"
EXCLUDED_DUPLICATE_IDS = {"3113022", "3487396", "506895", "574047"}
HREF_PATTERN = re.compile(r"href\s*=\s*[\"']([^\"']+)[\"']", re.IGNORECASE)
URL_PATTERN = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="TourAPI 신규 후보 상세 보강")
    parser.add_argument("--input", type=Path, default=INPUT_PATH)
    parser.add_argument("--output", type=Path, default=OUTPUT_PATH)
    parser.add_argument("--summary", type=Path, default=SUMMARY_PATH)
    parser.add_argument("--raw", type=Path, default=RAW_PATH)
    parser.add_argument("--delay", type=float, default=0.08)
    parser.add_argument("--workers", type=int, default=8)
    return parser.parse_args()


def save_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def load_list(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError(f"목록 JSON이 아닙니다: {path}")
    return data


def clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = re.sub(r"\s+", " ", html.unescape(str(value))).strip()
    return text or None


def valid_url(value: Any) -> str | None:
    text = clean_text(value)
    if not text:
        return None
    href = HREF_PATTERN.search(text)
    candidate = href.group(1) if href else None
    if not candidate:
        matched = URL_PATTERN.search(text)
        candidate = matched.group(0) if matched else None
    if not candidate:
        return None
    candidate = html.unescape(candidate).rstrip(".,)")
    parsed = urlparse(candidate)
    return candidate if parsed.scheme in {"http", "https"} and parsed.netloc else None


class TourClient:
    def __init__(self, delay: float):
        load_dotenv(ENV_PATH)
        service_key = os.getenv("TOUR_API_KEY")
        if not service_key:
            raise ValueError(f"TOUR_API_KEY가 없습니다: {ENV_PATH}")
        self.delay = delay
        self.local = threading.local()
        self.common = {
            "serviceKey": unquote(service_key),
            "MobileOS": "ETC",
            "MobileApp": "TodayWhat",
            "_type": "json",
            "numOfRows": 50,
            "pageNo": 1,
        }

    def get_items(self, operation: str, params: dict[str, Any]) -> list[dict[str, Any]]:
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                if not hasattr(self.local, "session"):
                    self.local.session = requests.Session()
                response = self.local.session.get(
                    f"{API_BASE}/{operation}",
                    params={**self.common, **params},
                    timeout=20,
                )
                response.raise_for_status()
                data = response.json()
                response_data = data.get("response", {}) if isinstance(data, dict) else {}
                header = response_data.get("header", {}) if isinstance(response_data, dict) else {}
                if header.get("resultCode") not in {None, "0000", "00"}:
                    raise RuntimeError(header.get("resultMsg") or "TourAPI 오류")
                body = response_data.get("body", {}) if isinstance(response_data, dict) else {}
                item_container = body.get("items", {}) if isinstance(body, dict) else {}
                raw = item_container.get("item") if isinstance(item_container, dict) else None
                time.sleep(self.delay)
                if isinstance(raw, list):
                    return raw
                return [raw] if isinstance(raw, dict) else []
            except (requests.RequestException, ValueError, RuntimeError, TypeError, AttributeError) as error:
                last_error = error
                time.sleep((attempt + 1) * 0.5)
        raise RuntimeError(f"{operation} 요청 실패: {type(last_error).__name__}")


def first(items: list[dict[str, Any]]) -> dict[str, Any]:
    return items[0] if items else {}


def enrich_item(item: dict[str, Any], detail: dict[str, Any]) -> dict[str, Any]:
    enriched = dict(item)
    common = detail.get("common") or {}
    intro = detail.get("intro") or {}
    images = detail.get("images") or []

    enriched["url"] = valid_url(common.get("homepage")) or valid_url(
        intro.get("eventhomepage")
    )
    enriched["summary"] = clean_text(common.get("overview"))
    enriched["place"] = enriched.get("place") or clean_text(intro.get("eventplace"))
    enriched["price"] = clean_text(intro.get("usetimefestival"))
    enriched["playtime"] = clean_text(intro.get("playtime"))
    enriched["program"] = clean_text(intro.get("program"))
    enriched["sponsor"] = clean_text(intro.get("sponsor1"))

    if not enriched.get("thumbnail"):
        enriched["thumbnail"] = valid_url(common.get("firstimage")) or valid_url(
            common.get("firstimage2")
        )
    if not enriched.get("thumbnail"):
        for image in images:
            enriched["thumbnail"] = valid_url(image.get("originimgurl")) or valid_url(
                image.get("smallimageurl")
            )
            if enriched["thumbnail"]:
                break

    enriched["detailApi"] = {
        "commonFetched": bool(common),
        "introFetched": bool(intro),
        "imageCount": len(images),
    }
    return enriched


def main() -> None:
    args = parse_arguments()
    all_items = load_list(args.input)
    items = [
        item for item in all_items
        if item.get("tourContentId") not in EXCLUDED_DUPLICATE_IDS
    ]
    client = TourClient(args.delay)
    raw_details: dict[str, Any] = {}
    if args.raw.exists():
        with args.raw.open("r", encoding="utf-8") as file:
            previous = json.load(file)
        if isinstance(previous, dict):
            raw_details.update(previous)
    enriched_by_id: dict[str, dict[str, Any]] = {}
    failures: list[dict[str, str]] = []

    def fetch(item: dict[str, Any]) -> tuple[str, dict[str, Any], dict[str, Any], str | None]:
        content_id = str(item["tourContentId"])
        cached = raw_details.get(content_id)
        if isinstance(cached, dict) and "error" not in cached:
            return content_id, cached, enrich_item(item, cached), None
        try:
            common = first(client.get_items("detailCommon2", {"contentId": content_id}))
            intro = first(client.get_items(
                "detailIntro2",
                {"contentId": content_id, "contentTypeId": "15"},
            ))
            images = []
            if not item.get("thumbnail"):
                images = client.get_items(
                    "detailImage2", {"contentId": content_id, "imageYN": "Y"}
                )
            detail = {"common": common, "intro": intro, "images": images}
            return content_id, detail, enrich_item(item, detail), None
        except RuntimeError as error:
            detail = {"error": str(error)}
            return content_id, detail, enrich_item(item, {}), str(error)

    completed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(fetch, item): item for item in items}
        for future in concurrent.futures.as_completed(futures):
            content_id, detail, enriched, error = future.result()
            raw_details[content_id] = detail
            enriched_by_id[content_id] = enriched
            if error:
                failures.append({"tourContentId": content_id, "error": error})
            completed += 1
            if completed % 25 == 0:
                ordered = [
                    enriched_by_id[str(item["tourContentId"])]
                    for item in items
                    if str(item["tourContentId"]) in enriched_by_id
                ]
                save_json(args.raw, raw_details)
                save_json(args.output, ordered)
                print(f"{completed}/{len(items)}건 보강 및 중간 저장", flush=True)

    enriched_items = [enriched_by_id[str(item["tourContentId"])] for item in items]
    save_json(args.raw, raw_details)
    save_json(args.output, enriched_items)
    summary = {
        "inputCount": len(all_items),
        "excludedDuplicateCount": len(all_items) - len(items),
        "targetCount": len(items),
        "successCount": len(items) - len(failures),
        "failureCount": len(failures),
        "homepageCount": sum(bool(item.get("url")) for item in enriched_items),
        "homepageMissingCount": sum(not item.get("url") for item in enriched_items),
        "thumbnailCount": sum(bool(item.get("thumbnail")) for item in enriched_items),
        "thumbnailMissingCount": sum(not item.get("thumbnail") for item in enriched_items),
        "placeCount": sum(bool(item.get("place")) for item in enriched_items),
        "placeMissingCount": sum(not item.get("place") for item in enriched_items),
        "failures": failures,
    }
    save_json(args.summary, summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
