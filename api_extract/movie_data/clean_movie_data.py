"""TMDB 장르별 raw JSON을 서비스/DB 적재용 JSON으로 정제한다.

원본 ``raw`` 파일은 변경하지 않는다. 같은 영화가 여러 장르 파일에 반복되므로
TMDB 영화 ID를 기준으로 병합하고, 영화/장르/영화-장르 관계를 별도 파일로 저장한다.
"""

from __future__ import annotations

import json
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
OUTPUT_DIR = BASE_DIR / "output"
LANGUAGE_FILE = BASE_DIR / "tmdb_languages.json"

REQUIRED_SCALAR_FIELDS = (
    "id",
    "title",
    "original_language",
    "original_title",
    "overview",
    "poster_path",
    "release_date",
    "vote_average",
)
REQUIRED_LIST_FIELDS = ("genre_ids", "genre_names")
OPTIONAL_FIELDS = (
    "adult",
    "backdrop_path",
    "popularity",
    "softcore",
    "video",
    "vote_count",
)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_json(data: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def normalize_optional(value: Any) -> Any:
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


def required_missing_reason(movie: dict[str, Any]) -> str | None:
    for field in REQUIRED_SCALAR_FIELDS:
        value = movie.get(field)
        if value is None:
            return f"missing_required:{field}"
        if isinstance(value, str) and not value.strip():
            return f"missing_required:{field}"

    movie_id = movie["id"]
    if isinstance(movie_id, bool) or not isinstance(movie_id, int):
        return "invalid:id"

    vote_average = movie["vote_average"]
    if isinstance(vote_average, bool) or not isinstance(vote_average, (int, float)):
        return "invalid:vote_average"

    try:
        datetime.strptime(movie["release_date"], "%Y-%m-%d")
    except (TypeError, ValueError):
        return "invalid:release_date"

    for field in REQUIRED_LIST_FIELDS:
        value = movie.get(field)
        if not isinstance(value, list) or not value:
            return f"missing_required:{field}"

    if len(movie["genre_ids"]) != len(movie["genre_names"]):
        return "invalid:genre_pair_length"

    for genre_id, genre_name in zip(movie["genre_ids"], movie["genre_names"]):
        if isinstance(genre_id, bool) or not isinstance(genre_id, int):
            return "invalid:genre_id"
        if not isinstance(genre_name, str) or not genre_name.strip():
            return "invalid:genre_name"

    return None


def load_language_map() -> dict[str, str]:
    languages = load_json(LANGUAGE_FILE)
    if not isinstance(languages, list):
        raise ValueError(f"언어 목록이 배열이 아닙니다: {LANGUAGE_FILE}")

    result: dict[str, str] = {}
    for language in languages:
        if not isinstance(language, dict):
            continue
        code = language.get("iso_639_1")
        english_name = language.get("english_name")
        if isinstance(code, str) and code and isinstance(english_name, str) and english_name:
            result[code] = english_name
    return result


def merge_movie(existing: dict[str, Any], incoming: dict[str, Any]) -> None:
    """동일 영화의 장르를 합치고 비어 있는 선택값을 가능한 경우 보완한다."""
    genre_pairs = dict(zip(existing["genre_ids"], existing["genre_names"]))
    for genre_id, genre_name in zip(incoming["genre_ids"], incoming["genre_names"]):
        genre_pairs.setdefault(genre_id, genre_name.strip())

    existing["genre_ids"] = list(genre_pairs)
    existing["genre_names"] = list(genre_pairs.values())

    for field in OPTIONAL_FIELDS:
        if normalize_optional(existing.get(field)) is None:
            existing[field] = normalize_optional(incoming.get(field))


def clean_all() -> dict[str, Any]:
    language_map = load_language_map()
    source_files = sorted(RAW_DIR.glob("tmdb_*.json"))
    if not source_files:
        raise FileNotFoundError(f"TMDB raw JSON이 없습니다: {RAW_DIR}")

    movies_by_tmdb_id: dict[int, dict[str, Any]] = {}
    removed_reasons: Counter[str] = Counter()
    input_count = 0
    valid_row_count = 0

    for source_file in source_files:
        raw_movies = load_json(source_file)
        if not isinstance(raw_movies, list):
            raise ValueError(f"영화 목록 JSON이 아닙니다: {source_file}")

        for raw_movie in raw_movies:
            input_count += 1
            if not isinstance(raw_movie, dict):
                removed_reasons["invalid:not_object"] += 1
                continue

            reason = required_missing_reason(raw_movie)
            if reason is not None:
                removed_reasons[reason] += 1
                continue

            valid_row_count += 1
            movie = dict(raw_movie)
            for field in REQUIRED_SCALAR_FIELDS:
                if isinstance(movie[field], str):
                    movie[field] = movie[field].strip()
            movie["genre_names"] = [name.strip() for name in movie["genre_names"]]
            for field in OPTIONAL_FIELDS:
                movie[field] = normalize_optional(movie.get(field))

            existing = movies_by_tmdb_id.get(movie["id"])
            if existing is None:
                movies_by_tmdb_id[movie["id"]] = movie
            else:
                merge_movie(existing, movie)

    genres: dict[int, str] = {}
    movie_details: list[dict[str, Any]] = []
    movie_genres: list[dict[str, int]] = []
    language_unmapped_count = 0

    for tmdb_id in sorted(movies_by_tmdb_id):
        movie = movies_by_tmdb_id[tmdb_id]
        english_name = language_map.get(movie["original_language"])
        if english_name is None:
            language_unmapped_count += 1

        detail = {
            "tmdb_id": movie["id"],
            "title": movie["title"],
            "original_language": movie["original_language"],
            "english_name": english_name,
            "original_title": movie["original_title"],
            "overview": movie["overview"],
            "poster_path": movie["poster_path"],
            "release_date": movie["release_date"],
            "vote_average": movie["vote_average"],
            **{field: movie[field] for field in OPTIONAL_FIELDS},
        }
        movie_details.append(detail)

        for genre_id, genre_name in sorted(
            zip(movie["genre_ids"], movie["genre_names"]), key=lambda pair: pair[0]
        ):
            known_name = genres.get(genre_id)
            if known_name is not None and known_name != genre_name:
                raise ValueError(
                    f"장르 ID {genre_id}의 이름이 충돌합니다: {known_name!r}, {genre_name!r}"
                )
            genres[genre_id] = genre_name
            movie_genres.append({"tmdb_id": tmdb_id, "tmdb_genre_id": genre_id})

    genre_names = [
        {"tmdb_genre_id": genre_id, "name": name}
        for genre_id, name in sorted(genres.items())
    ]

    summary = {
        "source_file_count": len(source_files),
        "input_row_count": input_count,
        "valid_row_count_before_deduplication": valid_row_count,
        "duplicate_row_count": valid_row_count - len(movie_details),
        "saved_movie_count": len(movie_details),
        "removed_row_count": sum(removed_reasons.values()),
        "removed_reasons": dict(sorted(removed_reasons.items())),
        "genre_count": len(genre_names),
        "movie_genre_relation_count": len(movie_genres),
        "language_mapped_count": len(movie_details) - language_unmapped_count,
        "language_unmapped_count": language_unmapped_count,
    }

    save_json(movie_details, OUTPUT_DIR / "movie_details.json")
    save_json(genre_names, OUTPUT_DIR / "genre_names.json")
    save_json(movie_genres, OUTPUT_DIR / "movie_genres.json")
    save_json(summary, OUTPUT_DIR / "cleaning_summary.json")
    return summary


def main() -> None:
    summary = clean_all()
    print("영화 데이터 정제가 완료되었습니다.")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"저장 위치: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
