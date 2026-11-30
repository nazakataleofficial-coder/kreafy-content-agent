"""Common helpers — retry wala HTTP (purane buffer_poster.py ke pattern par,
lekin Buffer ke baghair, seedha official APIs ke liye)."""

import time

import requests

REQUEST_TIMEOUT_SECONDS = 60
MAX_RETRIES = 3
RETRY_BACKOFF_SECONDS = 5  # 1st retry: 5s, 2nd: 10s, 3rd: 15s


class PosterError(RuntimeError):
    """Ek platform ki post fail hui — baqi platforms rukne nahi chahiyein."""


class MissingSecret(PosterError):
    """Zaroori secret set nahi — is platform ko skip karo, crash nahi."""


def request_with_retry(method, url, **kwargs):
    """Network/timeout par 3 dafa koshish. API ke apne error (4xx) par retry nahi —
    wo response wapas bhej do taake caller apna error message bana sake."""
    kwargs.setdefault("timeout", REQUEST_TIMEOUT_SECONDS)
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return requests.request(method, url, **kwargs)
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError) as e:
            last_error = e
            if attempt < MAX_RETRIES:
                wait = RETRY_BACKOFF_SECONDS * attempt
                print(f"  [retry] {method} {url} attempt {attempt} fail ({e}); {wait}s baad dobara...")
                time.sleep(wait)
    raise PosterError(f"{method} {url} — {MAX_RETRIES} attempts ke baad bhi connect nahi hua: {last_error}")


def require_env(name):
    import os

    value = os.environ.get(name, "").strip()
    if not value:
        raise MissingSecret(f"secret {name} set nahi hai")
    return value
