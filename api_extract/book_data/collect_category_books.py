import json
import os
import time
from pathlib import Path

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
COUNTS_PATH = BASE_DIR / "category_book_counts.json"
OUTPUT_PATH = BASE_DIR / "category_books_with_ebooks.json"
API_URL = "https://www.aladin.co.kr/ttb/api/ItemList.aspx"
MAX_RESULTS_PER_PAGE = 50
REQUEST_DELAY_SECONDS = 0.3
MAX_RETRIES = 3


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_json_safely(path, data):
    temp_path = path.with_suffix(path.suffix + ".tmp")
    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
    for attempt in range(1, 11):
        try:
            temp_path.replace(path)
            return
        except PermissionError:
            if attempt == 10:
                raise
            time.sleep(attempt * 0.2)


def get_book_key(book):
    for field in ("itemId", "isbn13", "isbn", "link"):
        value = book.get(field)
        if value not in (None, ""):
            return f"{field}:{value}"
    return json.dumps(book, ensure_ascii=False, sort_keys=True)


def get_ebook_list(book):
    sub_info = book.get("subInfo") or {}
    return sub_info.get("ebookList") or []


def request_page(session, api_key, category_id, page):
    params = {
        "ttbkey": api_key,
        "QueryType": "ItemNewAll",
        "MaxResults": MAX_RESULTS_PER_PAGE,
        "start": page,
        "SearchTarget": "Book",
        "CategoryId": category_id,
        "output": "js",
        "Version": "20131101",
        "OptResult": "ebookList",
    }

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = session.get(API_URL, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            if data.get("errorCode"):
                raise RuntimeError(
                    f"API 오류 {data.get('errorCode')}: {data.get('errorMessage', '')}"
                )
            return data
        except (requests.RequestException, ValueError, RuntimeError) as error:
            if attempt == MAX_RETRIES:
                raise RuntimeError(
                    f"categoryId={category_id}, page={page} 요청 실패: {error}"
                ) from error
            time.sleep(attempt * 2)


def new_output(category_counts):
    return {
        "api": "ItemList",
        "queryType": "ItemNewAll",
        "optResult": "ebookList",
        "categories": [
            {
                "categoryId": category["categoryId"],
                "categoryName": category["categoryName"],
                "targetTotalBooks": max(0, int(category["totalBooks"])),
                "collectedBooks": 0,
                "completed": int(category["totalBooks"]) == 0,
                "stopReason": "target_is_zero" if int(category["totalBooks"]) == 0 else None,
                "books": [],
            }
            for category in category_counts
        ],
    }


def load_or_create_output(category_counts):
    if not OUTPUT_PATH.exists():
        return new_output(category_counts)

    output = load_json(OUTPUT_PATH)
    expected_ids = [category["categoryId"] for category in category_counts]
    saved_ids = [category["categoryId"] for category in output.get("categories", [])]
    if saved_ids != expected_ids:
        raise RuntimeError(
            "기존 출력 파일의 카테고리 구성이 category_book_counts.json과 다릅니다. "
            "기존 출력 파일을 별도로 보관한 뒤 다시 실행하세요."
        )
    return output


def collect_category(session, api_key, category, output):
    target = category["targetTotalBooks"]
    if target == 0 or category.get("completed"):
        return

    books = category["books"]
    seen = {get_book_key(record["item"]) for record in books}
    page = len(books) // MAX_RESULTS_PER_PAGE + 1

    while len(books) < target:
        data = request_page(session, api_key, category["categoryId"], page)
        page_items = data.get("item") or []
        added = 0

        for book in page_items:
            key = get_book_key(book)
            if key in seen:
                continue
            seen.add(key)
            books.append({
                "item": book,
                "ebookList": get_ebook_list(book),
            })
            added += 1
            if len(books) >= target:
                break

        category["collectedBooks"] = len(books)
        save_json_safely(OUTPUT_PATH, output)
        print(
            f"[{category['categoryName']}] page={page}, "
            f"추가={added}, 누적={len(books)}/{target}"
        )

        if not page_items:
            category["stopReason"] = "api_returned_no_items"
            break
        if added == 0:
            category["stopReason"] = "api_returned_only_duplicates"
            break

        page += 1
        time.sleep(REQUEST_DELAY_SECONDS)

    category["collectedBooks"] = len(books)
    category["completed"] = len(books) >= target
    if category["completed"]:
        category["stopReason"] = "target_reached"
    elif category["stopReason"] is None:
        category["stopReason"] = "api_query_limit_reached"
    save_json_safely(OUTPUT_PATH, output)


def main():
    load_dotenv(BASE_DIR / ".env")
    api_key = os.getenv("ALADIN_TTB_KEY")
    if not api_key:
        raise RuntimeError(f"{BASE_DIR / '.env'}에 ALADIN_TTB_KEY가 필요합니다.")

    category_counts = load_json(COUNTS_PATH)
    output = load_or_create_output(category_counts)

    with requests.Session() as session:
        for category in output["categories"]:
            print(
                f"\n카테고리 시작: {category['categoryName']} "
                f"(ID={category['categoryId']}, 목표={category['targetTotalBooks']})"
            )
            try:
                collect_category(session, api_key, category, output)
            except RuntimeError as error:
                category["collectedBooks"] = len(category["books"])
                category["completed"] = False
                category["stopReason"] = str(error)
                save_json_safely(OUTPUT_PATH, output)
                print(f"수집 오류: {error}")

    completed = sum(category["completed"] for category in output["categories"])
    print(
        f"\n수집 종료: {completed}/{len(output['categories'])}개 카테고리 목표 달성\n"
        f"저장 파일: {OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()
