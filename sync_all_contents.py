"""정제된 영화·도서·문화 데이터를 Django DB에 한 번에 누적 동기화한다.

프로젝트 루트에서 ``python sync_all_contents.py``로 실행한다. 기존 콘텐츠는
삭제하지 않으며 같은 외부 ID는 갱신하고 새로운 외부 ID와 관계만 추가한다.
취향 테스트 설정은 자동 동기화하지 않으며, 필요할 때 ``sync_taste_config``를
별도로 실행한다.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"


def main() -> None:
    sys.path.insert(0, str(BACKEND_DIR))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

    import django
    from django.core.management import call_command

    django.setup()
    call_command("sync_all_contents")


if __name__ == "__main__":
    main()
