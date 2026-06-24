from django.conf import settings
from django.utils import timezone

from .candidate_selector import select_candidates
from .gms_client import GMSClient, GMSResponseError, GMSUnavailableError
from .profile_builder import build_user_profile


CONTENT_TYPES = ("movie", "book", "culture")


def _default_reason(profile, candidate):
    metadata = candidate["metadata"]
    labels = (
        metadata.get("genres")
        or metadata.get("categories")
        or [metadata.get("sub_category")]
    )
    labels = [label for label in labels if label]
    label_text = ", ".join(labels[:2])
    if label_text:
        return f"{profile['taste_label']} 취향과 잘 맞는 {label_text} 콘텐츠입니다."
    return f"{profile['taste_label']} 취향과 인기도를 함께 고려한 추천입니다."


def _validate_and_fill(ai_result, candidates, profile, per_type):
    raw_recommendations = ai_result.get("recommendations", {})
    validated = {}
    used_ids = set()

    for content_type in CONTENT_TYPES:
        candidate_by_id = {
            row["content_item_id"]: row for row in candidates[content_type]
        }
        selected = []
        raw_rows = raw_recommendations.get(content_type, [])
        if not isinstance(raw_rows, list):
            raw_rows = []

        for raw in raw_rows:
            if not isinstance(raw, dict):
                continue
            try:
                content_id = int(raw.get("content_item_id"))
            except (TypeError, ValueError):
                continue
            if content_id in used_ids or content_id not in candidate_by_id:
                continue
            candidate = candidate_by_id[content_id]
            reason = str(raw.get("reason") or "").strip()[:300]
            selected.append((candidate, reason or _default_reason(profile, candidate)))
            used_ids.add(content_id)
            if len(selected) >= per_type:
                break

        for candidate in candidates[content_type]:
            content_id = candidate["content_item_id"]
            if len(selected) >= per_type:
                break
            if content_id in used_ids:
                continue
            selected.append((candidate, _default_reason(profile, candidate)))
            used_ids.add(content_id)
        validated[content_type] = selected
    return validated


def _serialize_recommendation(candidate, reason):
    content = candidate["content_item"]
    return {
        "content_item_id": content.id,
        "content_type": content.content_type,
        "title": content.title,
        "summary": content.summary,
        "thumbnail_url": content.thumbnail_url,
        "source_url": content.source_url,
        "popularity_score": content.popularity_score,
        "reason": reason,
        "metadata": candidate["metadata"],
    }


def generate_recommendations(user, taste_type=None, per_type=3):
    profile = build_user_profile(user, requested_taste_type=taste_type)
    candidates = select_candidates(
        profile,
        limit_per_type=max(settings.GMS_CANDIDATES_PER_TYPE, per_type),
    )

    source = "gms"
    warning = None
    client = GMSClient()
    try:
        ai_result = client.generate(profile, candidates, per_type)
    except (GMSUnavailableError, GMSResponseError) as error:
        source = "database_fallback"
        warning = str(error)
        ai_result = {"recommendations": {}}

    selected = _validate_and_fill(ai_result, candidates, profile, per_type)
    return {
        "source": source,
        "warning": warning,
        "generated_at": timezone.now(),
        "profile": {
            "taste_type": profile["taste_type"],
            "taste_label": profile["taste_label"],
            "keywords": profile["keywords"],
        },
        "recommendations": {
            content_type: [
                _serialize_recommendation(candidate, reason)
                for candidate, reason in selected[content_type]
            ]
            for content_type in CONTENT_TYPES
        },
    }
