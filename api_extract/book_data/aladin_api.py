import os
import json
import requests
import time
from collections import defaultdict
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

TARGET_GENRES = {
    "소설/시/희곡": "literature",
    "에세이": "essay",
    "인문학": "humanities",
    "역사": "history",
    "예술/대중문화": "art_culture",
    "사회과학": "social_science",
    "과학": "science",
    "경제경영": "business_economics",
    "자기계발": "self_development",
    "여행": "travel",
    "건강/취미": "health_hobby",
    "요리/살림": "cooking_living",
    "만화": "comics",
    "라이트노벨": "light_novel",
    "장르소설": "genre_fiction",
    "판타지/무협": "fantasy_wuxia",
    "로맨스": "romance"
}

def save_genre_data_safely(books_by_genre, folder_name):
    for genre_name, books in books_by_genre.items():
        en_genre_name = TARGET_GENRES.get(genre_name)
        if not en_genre_name:
            continue 
            
        file_path = os.path.join(folder_name, f"aladin_{en_genre_name}.json")
        
        existing_data = []
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    existing_data = json.load(f)
                except json.JSONDecodeError:
                    existing_data = []
                    
        existing_data.extend(books)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, ensure_ascii=False, indent=4)

def get_and_save_aladin_data_by_genre(query, start_year=2000):
    url = 'http://www.aladin.co.kr/ttb/api/ItemSearch.aspx'
    folder_name = Path(__file__).resolve().parent / "raw"
    os.makedirs(folder_name, exist_ok=True)
    
    search_targets = ['Book'] 
    books_by_genre = defaultdict(list)
    total_collected = 0
    
    print(f"\n▶️ '{query}' 키워드 탐색 시작...")
    
    for target in search_targets:
        start_page = 1
        
        while True:
            params = {
                'ttbkey': os.getenv('ALADIN_TTB_KEY'),
                'Query': query,
                'MaxResults': 50,
                'start': start_page,
                'SearchTarget': target,
                'output': 'js',
                'Version': '20131101'
            }
            
            try:
                response = requests.get(url, params=params, timeout=10)
            except requests.exceptions.RequestException:
                time.sleep(5)
                continue
                
            if response.status_code == 200:
                data = response.json()
                items = data.get('item', [])
                
                if not items:
                    break
                    
                for book in items:
                    pub_date_str = book.get('pubDate', '')
                    try:
                        pub_year = int(pub_date_str[:4])
                    except ValueError:
                        pub_year = 0
                        
                    if pub_year < start_year:
                        continue
                        
                    if book.get('customerReviewRank', 0) < 7:
                        continue
                        
                    raw_category = book.get('categoryName', '')
                    category_parts = raw_category.split('>')
                    
                    main_genre = "미분류"
                    if len(category_parts) >= 2:
                        main_genre = category_parts[1]
                    elif len(category_parts) == 1 and category_parts[0]:
                        main_genre = category_parts[0]
                        
                    if main_genre in TARGET_GENRES:
                        books_by_genre[main_genre].append(book)
                        total_collected += 1
                    
                print(f"[{query}] {start_page}페이지 수집 완료 (누적 타겟 장르: {total_collected}개)")
                start_page += 1
                time.sleep(0.5)
            else:
                break
                
    if books_by_genre:
        save_genre_data_safely(books_by_genre, folder_name)
        print(f"✅ [{query}] 검색 최종 완료: 타겟 장르 도서 총 {total_collected}개 저장 완료")

if __name__ == "__main__":
    search_keywords = [
        "소설", "시", "에세이", "인문", "역사", "예술", "대중문화",
        "사회", "과학", "경제", "경영", "자기계발", "여행", 
        "건강", "취미", "요리", "살림", "만화", "라이트노벨", "판타지", "무협", "로맨스"
    ]
    for kw in search_keywords:
        get_and_save_aladin_data_by_genre(query=kw, start_year=2000)
