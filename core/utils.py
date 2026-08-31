import hashlib
import json
import re
from html import escape
from urllib.parse import urlencode

from django.conf import settings
from django.core.cache import cache
from django.utils.safestring import mark_safe

PHONE_RE = re.compile(r"^[+()\-\s\d]{6,40}$")


def client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "") or ""


def hash_ip(ip: str) -> str:
    if not ip:
        return ""
    salt = settings.SECRET_KEY[:32]
    return hashlib.sha256(f"{salt}:{ip}".encode()).hexdigest()


def rate_limit(request, scope: str, limit: int, window_seconds: int) -> bool:
    """Return True when request is within rate limit, False when blocked."""
    identity = client_ip(request) or request.META.get("HTTP_USER_AGENT", "anonymous")[:120]
    key = f"rl:{scope}:{hashlib.sha256(identity.encode()).hexdigest()}"
    count = cache.get(key)
    if count is None:
        cache.set(key, 1, timeout=window_seconds)
        return True
    if count >= limit:
        return False
    try:
        cache.incr(key)
    except ValueError:
        cache.set(key, count + 1, timeout=window_seconds)
    return True


def safe_jsonld(data: dict | list) -> str:
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return mark_safe(raw.replace("</", "<\\/"))


def add_query(url: str, **kwargs) -> str:
    clean = {k: v for k, v in kwargs.items() if v not in (None, "")}
    return f"{url}?{urlencode(clean)}" if clean else url
