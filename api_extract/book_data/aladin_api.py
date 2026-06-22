import os
import json
import requests
import time
from dotenv import load_dotenv

load_dotenv()

def get_and_save_all_aladin_data(query="파이썬"):
    url = 'http://www.aladin.co.kr/ttb/api/ItemSearch.aspx'
    all_books = []
    start_page = 1
    
    while True:
        params = {
            'ttbkey': os.getenv('ALADIN_TTB_KEY'),
            'Query': query,
            'MaxResults': 50,
            'start': start_page,
            'SearchTarget': 'Book',
            'output': 'js',
            'Version': '20131101'
        }
        
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            items = data.get('item', [])
            
            if not items:
                break
                
            all_books.extend(items)
            start_page += 1
            time.sleep(0.5)
        else:
            print(f"API 요청 실패: 상태 코드 {response.status_code}")
            break
            
    folder_name = "output"
    file_name = "aladin_all_raw_data.json"
    os.makedirs(folder_name, exist_ok=True)
    file_path = os.path.join(folder_name, file_name)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(all_books, f, ensure_ascii=False, indent=4)
        
    print(f"작업 완료: 총 {len(all_books)}개의 데이터가 '{file_path}' 파일에 저장되었습니다.")

if __name__ == "__main__":
    search_keyword = "인공지능"
    get_and_save_all_aladin_data(search_keyword)