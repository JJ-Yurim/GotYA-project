import os
import json
import requests
import time
from dotenv import load_dotenv

load_dotenv()

def get_tmdb_genre_mapping():
    url = 'https://api.themoviedb.org/3/genre/movie/list'
    headers = {
        'accept': 'application/json',
        'Authorization': f"Bearer {os.getenv('TMDB_API_KEY')}"
    }
    params = {
        'language': 'ko-KR'
    }
    
    response = requests.get(url, headers=headers, params=params)
    
    if response.status_code == 200:
        genres = response.json().get('genres', [])
        return {genre['id']: genre['name'] for genre in genres}
    return {}

def get_and_save_popular_movies(target_pages=25):
    genre_mapping = get_tmdb_genre_mapping()
    all_movies = []
    current_page = 1
    
    # 검색(search)이 아닌 인기 영화(popular) 주소로 변경되었습니다.
    url = 'https://api.themoviedb.org/3/movie/popular'
    headers = {
        'accept': 'application/json',
        'Authorization': f"Bearer {os.getenv('TMDB_API_KEY')}"
    }
    
    print(f"인기 영화 데이터 수집을 시작합니다... (목표: {target_pages}페이지)")
    
    while current_page <= target_pages:
        params = {
            'language': 'ko-KR',
            'page': current_page
        }
        
        response = requests.get(url, headers=headers, params=params)
        
        if response.status_code == 200:
            data = response.json()
            raw_data = data.get('results', [])
            
            for movie in raw_data:
                genre_ids = movie.get('genre_ids', [])
                movie['genre_names'] = [genre_mapping.get(g_id, "알 수 없음") for g_id in genre_ids]
                
            all_movies.extend(raw_data)
            
            print(f"[{current_page}/{target_pages}] 페이지 수집 완료 (누적 {len(all_movies)}개)")
            
            current_page += 1
            time.sleep(0.2) # 서버 차단 방지용 0.2초 휴식
        else:
            print(f"API 요청 실패: 상태 코드 {response.status_code}")
            break

    if all_movies:
        folder_name = "output"
        file_name = "tmdb_popular_movies.json"
        os.makedirs(folder_name, exist_ok=True)
        file_path = os.path.join(folder_name, file_name)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(all_movies, f, ensure_ascii=False, indent=4)
            
        print(f"\n🎉 작업 완료: 총 {len(all_movies)}개의 인기 영화 데이터가 '{file_path}' 파일에 저장되었습니다.")

if __name__ == "__main__":
    # 1페이지당 20개씩 가져옵니다. 25페이지 = 500개 영화
    # 더 많이 필요하시면 숫자를 50(1000개), 100(2000개)으로 늘리시면 됩니다.
    get_and_save_popular_movies(target_pages=25)