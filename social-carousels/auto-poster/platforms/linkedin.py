"""LinkedIn — personal profile par multi-image post (official API).

Rasta: "Share on LinkedIn" product (w_member_social scope) — self-serve,
koi app review nahi. Token sirf 60 din chalta hai; expire ho to poster
401 ko pehchan kar saaf alert de ga (poster.py din-50 warning bhi deta hai).

API version header waqt ke sath retire hota hai — LINKEDIN_API_VERSION
repo variable se set hota hai taake code badle baghair update ho jaye.
Setup ke waqt current version confirm karna hai (developer portal par).
"""

import os

from .common import PosterError, request_with_retry, require_env

API_BASE = "https://api.linkedin.com"


def _headers(token):
    version = os.environ.get("LINKEDIN_API_VERSION", "202502")
    return {
        "Authorization": f"Bearer {token}",
        "LinkedIn-Version": version,
        "X-Restli-Protocol-Version": "2.0.0",
        "Content-Type": "application/json",
    }


def _person_urn(token):
    """OpenID userinfo se apni person URN — koi alag secret nahi chahiye."""
    resp = request_with_retry("GET", f"{API_BASE}/v2/userinfo", headers=_headers(token))
    if resp.status_code != 200:
        raise PosterError(f"LinkedIn userinfo fail ({resp.status_code}): {resp.text[:300]}")
    sub = resp.json().get("sub")
    if not sub:
        raise PosterError("LinkedIn userinfo mein 'sub' nahi mila")
    return f"urn:li:person:{sub}"


def _upload_image(token, person_urn, image_path):
    """Ek image ka binary upload: initializeUpload -> PUT -> image URN."""
    headers = _headers(token)
    init = request_with_retry(
        "POST",
        f"{API_BASE}/rest/images?action=initializeUpload",
        headers=headers,
        json={"initializeUploadRequest": {"owner": person_urn}},
    )
    if init.status_code not in (200, 201):
        raise PosterError(f"LinkedIn image init fail ({init.status_code}): {init.text[:300]}")
    value = init.json()["value"]
    upload_url, image_urn = value["uploadUrl"], value["image"]

    with open(image_path, "rb") as f:
        put = request_with_retry(
            "PUT",
            upload_url,
            headers={"Authorization": f"Bearer {token}"},
            data=f.read(),
        )
    if put.status_code not in (200, 201, 204):
        raise PosterError(f"LinkedIn image upload fail ({put.status_code}): {put.text[:300]}")
    return image_urn


def post(package):
    """package: {"caption": str, "slides": [path, ...]} -> receipt dict."""
    token = require_env("LINKEDIN_ACCESS_TOKEN")
    person_urn = _person_urn(token)

    image_urns = [_upload_image(token, person_urn, p) for p in package["slides"]]
    if not image_urns:
        raise PosterError("LinkedIn: koi slide nahi mili")

    if len(image_urns) == 1:
        content = {"media": {"id": image_urns[0]}}
    else:
        content = {
            "multiImage": {
                "images": [{"id": urn, "altText": "Kreafy carousel slide"} for urn in image_urns]
            }
        }

    body = {
        "author": person_urn,
        "commentary": package["caption"],
        "visibility": "PUBLIC",
        "distribution": {
            "feedDistribution": "MAIN_FEED",
            "targetEntities": [],
            "thirdPartyDistributionChannels": [],
        },
        "content": content,
        "lifecycleState": "PUBLISHED",
        "isReshareDisabledByAuthor": False,
    }
    resp = request_with_retry("POST", f"{API_BASE}/rest/posts", headers=_headers(token), json=body)
    if resp.status_code == 401:
        raise PosterError(
            "LinkedIn token EXPIRE ho gaya hai (60-din wali had). "
            "README-SETUP.md ke LinkedIn hisse se 2-minute re-connect karo."
        )
    if resp.status_code not in (200, 201):
        raise PosterError(f"LinkedIn post fail ({resp.status_code}): {resp.text[:300]}")
    post_id = resp.headers.get("x-restli-id", "")
    return {"id": post_id, "url": f"https://www.linkedin.com/feed/update/{post_id}" if post_id else ""}
