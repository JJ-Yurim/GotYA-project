import os
import json
import time
from pathlib import Path
from urllib.parse import unquote

import requests
from dotenv import load_dotenv


# ======================================================
# 1. 경로 설정
# ======================================================

BASE_DIR = Path(__file__).resolve().parent
CULTURE_DATA_DIR = BASE_DIR.parent

ENV_PATH = CULTURE_DATA_DIR / ".env"
RAW_DIR = BASE_DIR / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)

LIST_OUTPUT_PATH = RAW_DIR / "tour_festivals_list_raw.json"
DETAIL_OUTPUT_PATH = RAW_DIR / "tour_festivals_detail_raw.json"
SUMMARY_OUTPUT_PATH = RAW_DIR / "tour_festivals_raw_summary.json"


# ======================================================
# 2. .env 로드
# ======================================================

load_dotenv(dotenv_path=ENV_PATH)

SERVICE_KEY = os.getenv("TOUR_API_KEY")

if not SERVICE_KEY:
    raise ValueError(
        f".env 파일에서 TOUR_API_KEY 값을 찾을 수 없습니다.\n"
        f"확인 경로: {ENV_PATH}"
    )

# 인코딩된 키를 넣었을 수도 있으므로 한 번 풀어줌
SERVICE_KEY = unquote(SERVICE_KEY)


# ======================================================
# 3. TourAPI 기본 설정
# ======================================================

BASE_URL = "https://apis.data.go.kr/B551011/KorService2"

COMMON_PARAMS = {
    "serviceKey": SERVICE_KEY,
    "MobileOS": "ETC",
    "MobileApp": "TodayWhat",
    "_type": "json",
}

# 2026년 행사/축제 기준
START_DATE = "20260101"
END_DATE = "20261231"

NUM_OF_ROWS = 100
REQUEST_DELAY = 0.2

# 처음에는 False 추천
# True로 바꾸면 detailCommon2, detailIntro2, detailInfo2, detailImage2까지 추가 호출
FETCH_DETAILS = False

# 테스트할 때만 숫자 넣기 예: 10
# 전체 수집하려면 None
MAX_ITEMS = None


# ======================================================
# 4. 공통 유틸 함수
# ======================================================

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def normalize_items(items):
    """
    TourAPI 응답의 items.item 구조를 항상 list로 변환
    """
    if not items:
        return []

    item = items.get("item")

    if item is None:
        return []

    if isinstance(item, list):
        return item

    if isinstance(item, dict):
        return [item]

    return []


def request_api(operation, params):
    """
    TourAPI 공통 요청 함수
    """
    url = f"{BASE_URL}/{operation}"

    merged_params = {
        **COMMON_PARAMS,
        **params,
    }

    try:
        response = requests.get(url, params=merged_params, timeout=15)
        response.raise_for_status()

        try:
            data = response.json()
        except json.JSONDecodeError:
            print(f"[JSON 파싱 실패] {operation}")
            print(response.text[:500])
            return None

        # 공공데이터포털 오류 응답 처리
        if "OpenAPI_ServiceResponse" in data:
            error_header = data["OpenAPI_ServiceResponse"].get("cmmMsgHeader", {})
            print(f"[공공데이터포털 오류] {operation}")
            print(error_header)
            return None

        header = data.get("response", {}).get("header", {})
        result_code = header.get("resultCode")
        result_msg = header.get("resultMsg")

        if result_code not in ("0000", "00", None):
            print(f"[API 오류] {operation} / {result_code} / {result_msg}")
            return None

        return data

    except requests.RequestException as e:
        print(f"[요청 실패] {operation}: {e}")
        return None


def get_body(data):
    if not data:
        return {}

    return data.get("response", {}).get("body", {})


def get_total_count(data):
    body = get_body(data)
    return int(body.get("totalCount", 0))


def get_items(data):
    body = get_body(data)
    return normalize_items(body.get("items"))


# ======================================================
# 5. 행사/공연/축제 목록 수집
# ======================================================

def fetch_festival_list():
    """
    searchFestival2
    행사/공연/축제 목록 수집
    """
    first_params = {
        "numOfRows": NUM_OF_ROWS,
        "pageNo": 1,
        "arrange": "C",
        "eventStartDate": START_DATE,
        "eventEndDate": END_DATE,
    }

    first_data = request_api("searchFestival2", first_params)

    if not first_data:
        return []

    total_count = get_total_count(first_data)
    total_pages = (total_count + NUM_OF_ROWS - 1) // NUM_OF_ROWS

    print(f"TourAPI 행사/축제 전체 건수: {total_count}")
    print(f"전체 페이지 수: {total_pages}")

    all_items = []

    for page in range(1, total_pages + 1):
        params = {
            "numOfRows": NUM_OF_ROWS,
            "pageNo": page,
            "arrange": "C",
            "eventStartDate": START_DATE,
            "eventEndDate": END_DATE,
        }

        data = request_api("searchFestival2", params)

        if not data:
            continue

        items = get_items(data)
        all_items.extend(items)

        print(f"{page}/{total_pages} 페이지 수집 완료 / 누적 {len(all_items)}건")

        if MAX_ITEMS is not None and len(all_items) >= MAX_ITEMS:
            all_items = all_items[:MAX_ITEMS]
            break

        time.sleep(REQUEST_DELAY)

    return all_items


# ======================================================
# 6. 상세 정보 수집
# ======================================================

def fetch_detail_common(content_id):
    data = request_api(
        "detailCommon2",
        {
            "numOfRows": 10,
            "pageNo": 1,
            "contentId": content_id,
        },
    )
    items = get_items(data)
    return items[0] if items else {}


def fetch_detail_intro(content_id, content_type_id):
    data = request_api(
        "detailIntro2",
        {
            "numOfRows": 10,
            "pageNo": 1,
            "contentId": content_id,
            "contentTypeId": content_type_id,
        },
    )
    items = get_items(data)
    return items[0] if items else {}


def fetch_detail_info(content_id, content_type_id):
    data = request_api(
        "detailInfo2",
        {
            "numOfRows": 50,
            "pageNo": 1,
            "contentId": content_id,
            "contentTypeId": content_type_id,
        },
    )
    return get_items(data)


def fetch_detail_images(content_id):
    data = request_api(
        "detailImage2",
        {
            "numOfRows": 20,
            "pageNo": 1,
            "contentId": content_id,
            "imageYN": "Y",
        },
    )
    return get_items(data)


def fetch_festival_details(list_items):
    """
    목록 데이터의 contentid 기준 상세정보 수집
    """
    results = []

    for idx, item in enumerate(list_items, start=1):
        content_id = item.get("contentid")
        content_type_id = item.get("contenttypeid", "15")

        if not content_id:
            continue

        print(f"[{idx}/{len(list_items)}] {item.get('title')} 상세정보 수집 중")

        common = fetch_detail_common(content_id)
        time.sleep(REQUEST_DELAY)

        intro = fetch_detail_intro(content_id, content_type_id)
        time.sleep(REQUEST_DELAY)

        detail_info = fetch_detail_info(content_id, content_type_id)
        time.sleep(REQUEST_DELAY)

        images = fetch_detail_images(content_id)
        time.sleep(REQUEST_DELAY)

        results.append(
            {
                "contentid": content_id,
                "contenttypeid": content_type_id,
                "list_item": item,
                "detail_common": common,
                "detail_intro": intro,
                "detail_info": detail_info,
                "detail_images": images,
            }
        )

        # 중간 저장
        if idx % 20 == 0:
            save_json(DETAIL_OUTPUT_PATH, results)
            print(f"중간 저장 완료: {DETAIL_OUTPUT_PATH}")

    return results


# ======================================================
# 7. 실행
# ======================================================

def main():
    festival_list = fetch_festival_list()

    save_json(LIST_OUTPUT_PATH, festival_list)

    print("\n목록 원본 저장 완료")
    print(f"저장 파일: {LIST_OUTPUT_PATH}")
    print(f"저장 건수: {len(festival_list)}건")

    detail_items = []

    if FETCH_DETAILS:
        detail_items = fetch_festival_details(festival_list)
        save_json(DETAIL_OUTPUT_PATH, detail_items)

        print("\n상세 원본 저장 완료")
        print(f"저장 파일: {DETAIL_OUTPUT_PATH}")
        print(f"저장 건수: {len(detail_items)}건")
    else:
        print("\nFETCH_DETAILS=False 상태라 상세정보는 아직 수집하지 않았습니다.")

    summary = {
        "start_date": START_DATE,
        "end_date": END_DATE,
        "list_count": len(festival_list),
        "detail_count": len(detail_items),
        "fetch_details": FETCH_DETAILS,
        "list_output": str(LIST_OUTPUT_PATH),
        "detail_output": str(DETAIL_OUTPUT_PATH),
    }

    save_json(SUMMARY_OUTPUT_PATH, summary)

    print("\n요약 저장 완료")
    print(f"저장 파일: {SUMMARY_OUTPUT_PATH}")


if __name__ == "__main__":
    main()