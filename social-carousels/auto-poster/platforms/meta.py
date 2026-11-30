"""Meta — Facebook Page + Instagram (official Graph API).

- Facebook: sirf PAGE par post hoti hai (profile par API posting Meta ne
  band ki hui hai). Slides binary upload hoti hain (published=false),
  phir ek feed post mein attached_media ke tor par judti hain.
- Instagram: IG Business/Creator account jo Page se linked ho. IG API ko
  PUBLIC image URLs chahiyein — repo PUBLIC hai, is liye slides ke
  raw.githubusercontent.com URLs istemal hote hain (yehi wajah hai ke
  queue/ packages ka repo mein hona lazmi hai).
- Token: long-lived Page token — kabhi expire nahi hota.
- Graph version repo variable META_GRAPH_VERSION se (setup par confirm).
"""

import os
import time
from urllib.parse import quote

from .common import PosterError, request_with_retry, require_env


def _version():
    return os.environ.get("META_GRAPH_VERSION", "v21.0")


def _base():
    return f"https://graph.facebook.com/{_version()}"


def _check(resp, what):
    if resp.status_code != 200:
        raise PosterError(f"Meta {what} fail ({resp.status_code}): {resp.text[:300]}")
    data = resp.json()
    if "error" in data:
        raise PosterError(f"Meta {what} error: {data['error'].get('message')}")
    return data


def post_facebook(package):
    """package: {"caption": str, "slides": [path, ...]} -> receipt dict."""
    token = require_env("META_PAGE_ACCESS_TOKEN")
    page_id = require_env("META_PAGE_ID")

    media_ids = []
    for path in package["slides"]:
        with open(path, "rb") as f:
            resp = request_with_retry(
                "POST",
                f"{_base()}/{page_id}/photos",
                data={"access_token": token, "published": "false"},
                files={"source": f},
            )
        media_ids.append(_check(resp, "FB photo upload")["id"])

    resp = request_with_retry(
        "POST",
        f"{_base()}/{page_id}/feed",
        data={
            "access_token": token,
            "message": package["caption"],
            "attached_media": str([{"media_fbid": mid} for mid in media_ids]).replace("'", '"'),
        },
    )
    post_id = _check(resp, "FB post")["id"]
    return {"id": post_id, "url": f"https://www.facebook.com/{post_id}"}


def _public_url(repo_rel_path):
    """Repo ke andar wali file ka public raw URL (IG ke liye lazmi)."""
    repo = require_env("GITHUB_REPOSITORY")  # Actions khud set karta hai: owner/repo
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    return f"https://raw.githubusercontent.com/{repo}/{branch}/{quote(repo_rel_path)}"


def post_instagram(package):
    """package: {"caption": str, "slides": [path,...], "repo_paths": [repo-relative,...]}"""
    token = require_env("META_PAGE_ACCESS_TOKEN")
    ig_id = require_env("META_IG_USER_ID")
    repo_paths = package.get("repo_paths") or []
    if len(repo_paths) != len(package["slides"]):
        raise PosterError("Instagram: repo_paths slides se match nahi karte (queue repo mein hai?)")

    child_ids = []
    for rel in repo_paths:
        resp = request_with_retry(
            "POST",
            f"{_base()}/{ig_id}/media",
            data={
                "access_token": token,
                "image_url": _public_url(rel),
                "is_carousel_item": "true",
            },
        )
        child_ids.append(_check(resp, "IG item container")["id"])

    resp = request_with_retry(
        "POST",
        f"{_base()}/{ig_id}/media",
        data={
            "access_token": token,
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": package["caption"],
        },
    )
    container_id = _check(resp, "IG carousel container")["id"]

    # Container tayyar honay mein kuch seconds lag sakte hain
    for _ in range(10):
        resp = request_with_retry(
            "GET",
            f"{_base()}/{container_id}",
            params={"access_token": token, "fields": "status_code"},
        )
        status = _check(resp, "IG container status").get("status_code")
        if status == "FINISHED":
            break
        if status == "ERROR":
            raise PosterError("Instagram container ERROR state mein gaya")
        time.sleep(3)

    resp = request_with_retry(
        "POST",
        f"{_base()}/{ig_id}/media_publish",
        data={"access_token": token, "creation_id": container_id},
    )
    media_id = _check(resp, "IG publish")["id"]
    return {"id": media_id, "url": f"https://www.instagram.com/p/{media_id}"}
