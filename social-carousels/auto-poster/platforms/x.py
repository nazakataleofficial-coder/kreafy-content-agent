"""X (Twitter) — OAuth 1.0a user tokens se post (official API, pay-per-use).

- OAuth 1.0a tokens expire NAHI hote (jab tak user khud revoke na kare).
- Ek post mein zyada se zyada 4 images — carousel ki pehli 4 slides jati hain.
- KHARCHE WALA RULE: post mein link (URL) ho to rate ~13 guna barh jata hai
  ($0.015 -> $0.20). Is liye caption mein link mile to post rok kar error
  do — link profile mein pehle se hai.
- OAuth 1.0a signing stdlib (hmac/hashlib) se hai, koi extra library nahi.
"""

import base64
import hashlib
import hmac
import os
import time
import uuid
from urllib.parse import quote

from .common import PosterError, request_with_retry, require_env

UPLOAD_URL = "https://upload.twitter.com/1.1/media/upload.json"
TWEET_URL = "https://api.x.com/2/tweets"


def _oauth_header(method, url, extra_params=None):
    consumer_key = require_env("X_API_KEY")
    consumer_secret = require_env("X_API_SECRET")
    access_token = require_env("X_ACCESS_TOKEN")
    access_secret = require_env("X_ACCESS_TOKEN_SECRET")

    params = {
        "oauth_consumer_key": consumer_key,
        "oauth_nonce": uuid.uuid4().hex,
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_token": access_token,
        "oauth_version": "1.0",
    }
    sign_params = dict(params)
    if extra_params:
        sign_params.update(extra_params)
    param_string = "&".join(
        f"{quote(str(k), safe='')}={quote(str(v), safe='')}" for k, v in sorted(sign_params.items())
    )
    base_string = "&".join([method.upper(), quote(url, safe=""), quote(param_string, safe="")])
    signing_key = f"{quote(consumer_secret, safe='')}&{quote(access_secret, safe='')}"
    signature = base64.b64encode(
        hmac.new(signing_key.encode(), base_string.encode(), hashlib.sha1).digest()
    ).decode()
    params["oauth_signature"] = signature
    header = ", ".join(
        f'{k}="{quote(str(v), safe="")}"' for k, v in sorted(params.items())
    )
    return f"OAuth {header}"


def _upload_media(image_path):
    """Simple media upload (chhoti PNGs ke liye kaafi hai)."""
    auth = _oauth_header("POST", UPLOAD_URL)
    with open(image_path, "rb") as f:
        resp = request_with_retry(
            "POST",
            UPLOAD_URL,
            headers={"Authorization": auth},
            files={"media": f},
        )
    if resp.status_code not in (200, 201):
        raise PosterError(f"X media upload fail ({resp.status_code}): {resp.text[:300]}")
    return resp.json()["media_id_string"]


def post(package):
    """package: {"caption": str, "slides": [path, ...]} -> receipt dict."""
    caption = package["caption"]
    if "http://" in caption or "https://" in caption:
        raise PosterError(
            "X caption mein LINK hai — kharche wale rule ki wajah se post roki gayi. "
            "Caption se link hata kar dobara queue karo."
        )

    media_ids = [_upload_media(p) for p in package["slides"][:4]]
    auth = _oauth_header("POST", TWEET_URL)
    resp = request_with_retry(
        "POST",
        TWEET_URL,
        headers={"Authorization": auth, "Content-Type": "application/json"},
        json={"text": caption, "media": {"media_ids": media_ids}},
    )
    if resp.status_code not in (200, 201):
        raise PosterError(f"X post fail ({resp.status_code}): {resp.text[:300]}")
    tweet_id = resp.json()["data"]["id"]
    return {"id": tweet_id, "url": f"https://x.com/i/status/{tweet_id}"}
