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
    params = {'language': 'ko-KR'}
    
    response = requests.get(url, headers=headers, params=params)
    if response.status_code == 200:
        genres = response.json().get('genres', [])
        return {genre['id']: genre['name'] for genre in genres}
    return {}

def get_all_movies_by_year(start_year=2010, end_year=2024):
    genre_mapping = get_tmdb_genre_mapping()
    all_movies = []
    
    url = 'https://api.themoviedb.org/3/discover/movie'
    headers = {
        'accept': 'application/json',
        'Authorization': f"Bearer {os.getenv('TMDB_API_KEY')}"
    }
    
    print(f"🎬 {start_year}년부터 {end_year}년까지의 모든 영화 수집을 시작합니다...")
    
    # 1. 연도별로 쪼개서 반복문을 돕니다.
    for year in range(start_year, end_year + 1):
        current_page = 1
        year_movie_count = 0
        
        while True:
            params = {
                'include_adult': False,
                'include_video': False,
                'language': 'ko-KR',
                'primary_release_year': year, # 특정 연도 지정
                'sort_by': 'popularity.desc', # 인기순으로 정렬해서 가져오기
                'page': current_page
            }
            
            response = requests.get(url, headers=headers, params=params)
            
            if response.status_code == 200:
                data = response.json()
                raw_data = data.get('results', [])
                
                # 결과가 없으면 해당 연도 탐색 종료
                if not raw_data:
                    break
                    
                for movie in raw_data:
                    genre_ids = movie.get('genre_ids', [])
                    movie['genre_names'] = [genre_mapping.get(g_id, "알 수 없음") for g_id in genre_ids]
                    
                all_movies.extend(raw_data)
                year_movie_count += len(raw_data)
                
                total_pages = data.get('total_pages', 1)
                
                # TMDB의 최대 한계치인 500페이지에 도달하거나, 전체 페이지를 다 읽으면 다음 연도로 넘어갑니다.
                if current_page >= total_pages or current_page >= 500:
                    break
                    
                current_page += 1
                time.sleep(0.1) # 서버 차단 방지
            else:
                print(f"API 요청 실패: 상태 코드 {response.status_code}")
                break
                
        print(f"✅ {year}년도 영화 {year_movie_count}개 수집 완료!")

    # 최종 저장 로직
    if all_movies:
        folder_name = "output"
        file_name = f"tmdb_all_movies_{start_year}_to_{end_year}.json"
        os.makedirs(folder_name, exist_ok=True)
        file_path = os.path.join(folder_name, file_name)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(all_movies, f, ensure_ascii=False, indent=4)
            
        print(f"\n🎉 대장정 완료: 총 {len(all_movies)}개의 영화 데이터가 '{file_path}'에 저장되었습니다.")

if __name__ == "__main__":
    # 원하는 연도를 설정하세요. 너무 넓게 잡으면(예: 1950~2024) 수집에 몇 시간이 걸릴 수 있습니다.
    # 우선 2020년부터 2024년까지의 영화만 수집 테스트를 해보시는 것을 추천합니다.
    get_all_movies_by_year(start_year=2020, end_year=2024)