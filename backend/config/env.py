import os

from django.core.exceptions import ImproperlyConfigured


TRUE_VALUES = {"1", "true", "yes", "on"}
FALSE_VALUES = {"0", "false", "no", "off"}


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"필수 환경변수 {name}가 설정되지 않았습니다.")
    return value


def env_bool(name: str, default: bool = False) -> bool:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    normalized = raw_value.strip().lower()
    if normalized in TRUE_VALUES:
        return True
    if normalized in FALSE_VALUES:
        return False

    raise ImproperlyConfigured(
        f"환경변수 {name}는 true/false, 1/0, yes/no, on/off 중 하나여야 합니다."
    )


def env_list(name: str, default: str = "") -> list[str]:
    return [
        item.strip()
        for item in os.getenv(name, default).split(",")
        if item.strip()
    ]


def env_int(name: str, default: int, minimum: int | None = None) -> int:
    raw_value = os.getenv(name, str(default)).strip()
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise ImproperlyConfigured(f"환경변수 {name}는 정수여야 합니다.") from exc

    if minimum is not None and value < minimum:
        raise ImproperlyConfigured(
            f"환경변수 {name}는 {minimum} 이상의 정수여야 합니다."
        )
    return value


def env_float(name: str, default: float, minimum: float | None = None) -> float:
    raw_value = os.getenv(name, str(default)).strip()
    try:
        value = float(raw_value)
    except ValueError as exc:
        raise ImproperlyConfigured(f"환경변수 {name}는 숫자여야 합니다.") from exc

    if minimum is not None and value < minimum:
        raise ImproperlyConfigured(
            f"환경변수 {name}는 {minimum} 이상의 숫자여야 합니다."
        )
    return value


def allowed_hosts(debug: bool) -> list[str]:
    hosts = env_list("DJANGO_ALLOWED_HOSTS")
    if not debug and not hosts:
        raise ImproperlyConfigured(
            "운영 모드에서는 DJANGO_ALLOWED_HOSTS를 하나 이상 설정해야 합니다."
        )
    return hosts
