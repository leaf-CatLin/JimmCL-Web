"""Fetch, normalize and cache JimmCL release notes from GitHub and GitCode."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
from threading import RLock
import time
from typing import Any
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

OWNER = "J1mmyGu0"
REPO = "JimmCL"

GITHUB_API_BASE = "https://api.github.com"
GITCODE_WEB_API = "https://web-api.gitcode.com/api/v2/projects"

CHANNELS = {
    "github": {
        "label": "GitHub",
        "source_url": f"https://github.com/{OWNER}/{REPO}/releases",
    },
    "gitcode": {
        "label": "GitCode",
        "source_url": f"https://gitcode.com/{OWNER}/{REPO}/releases",
    },
}

DEFAULT_CACHE_TTL = 600
# All backend release caches live under this fixed, shared directory.
CACHE_DIRECTORY = "/tmp/JimmCLWEB"
REQUEST_TIMEOUT = (6, 25)
PER_PAGE = 100
MAX_PAGES = 30
_cache_lock = RLock()


class ReleaseFetchError(RuntimeError):
    """The upstream release service was unavailable or returned invalid data."""


def _normalize_channel(channel: str) -> str:
    name = channel.strip().lower()
    if name not in CHANNELS:
        raise ValueError("channel must be github or gitcode")
    return name


def _session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=2,
        connect=2,
        read=2,
        status=2,
        backoff_factor=.45,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    session.mount("http://", HTTPAdapter(max_retries=retry))
    return session


def _get_json(session: requests.Session, url: str, *, label: str, **kwargs: Any) -> Any:
    try:
        response = session.get(url, timeout=REQUEST_TIMEOUT, **kwargs)
    except requests.RequestException as exc:
        raise ReleaseFetchError(f"{label} release service could not be reached") from exc
    if not 200 <= response.status_code < 300:
        raise ReleaseFetchError(f"{label} release service returned HTTP {response.status_code}")
    try:
        return response.json()
    except ValueError as exc:
        raise ReleaseFetchError(f"{label} release service returned invalid JSON") from exc


def _prerelease(tag: str, flag: Any = False) -> bool:
    return bool(flag) or bool(re.search(r"-(?:pre|alpha|beta|rc)(?:[.\-]|\d|$)", tag, re.I))


def _fetch_github(session: requests.Session) -> list[dict[str, Any]]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "JimmCL-Web",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    releases: list[dict[str, Any]] = []
    for page in range(1, MAX_PAGES + 1):
        payload = _get_json(
            session,
            f"{GITHUB_API_BASE}/repos/{OWNER}/{REPO}/releases",
            label="GitHub",
            params={"per_page": PER_PAGE, "page": page},
            headers=headers,
        )
        if not isinstance(payload, list):
            raise ReleaseFetchError("GitHub release service returned an unexpected payload")
        for item in payload:
            if not isinstance(item, dict) or item.get("draft"):
                continue
            tag = str(item.get("tag_name") or "").strip()
            if not tag:
                continue
            title = str(item.get("name") or "").strip() or tag
            releases.append({
                "tag": tag,
                "title": title,
                "notes": str(item.get("body") or "").strip(),
                "publishedAt": item.get("published_at") or item.get("created_at"),
                "url": item.get("html_url") or f"{CHANNELS['github']['source_url']}/tag/{tag}",
                "prerelease": _prerelease(tag, item.get("prerelease")),
            })
        if len(payload) < PER_PAGE:
            break
    return releases


def _fetch_gitcode(session: requests.Session) -> list[dict[str, Any]]:
    # The public OpenAPI endpoint is heavily rate-limited for anonymous robots.
    # This is the endpoint used by GitCode's own release page and needs no token.
    encoded_repo = quote(f"{OWNER}/{REPO}", safe="")
    url = f"{GITCODE_WEB_API}/{encoded_repo}/releases"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Origin": "https://gitcode.com",
        "Referer": f"{CHANNELS['gitcode']['source_url']}",
    }

    releases: list[dict[str, Any]] = []
    for page in range(1, MAX_PAGES + 1):
        payload = _get_json(
            session,
            url,
            label="GitCode",
            params={"page": page, "per_page": PER_PAGE},
            headers=headers,
        )
        if not isinstance(payload, dict) or not isinstance(payload.get("content"), list):
            raise ReleaseFetchError("GitCode release service returned an unexpected payload")
        for item in payload["content"]:
            if not isinstance(item, dict):
                continue
            tag = str(item.get("tag_name") or "").strip()
            if not tag:
                continue
            title = str(item.get("name") or "").strip() or tag
            releases.append({
                "tag": tag,
                "title": title,
                "notes": str(item.get("description") or item.get("body") or "").strip(),
                "publishedAt": item.get("created_at") or item.get("published_at"),
                "url": f"{CHANNELS['gitcode']['source_url']}/tag/{quote(tag, safe='')}",
                "prerelease": _prerelease(tag, item.get("prerelease")),
            })
        try:
            page_count = int(payload.get("page_count") or 0)
        except (TypeError, ValueError):
            raise ReleaseFetchError("GitCode release service returned an invalid page count") from None
        if not payload["content"] or page >= page_count:
            break
    return releases


def fetch_releases(channel: str = "github", *, session: requests.Session | None = None) -> list[dict[str, Any]]:
    """Return normalized releases from one channel, newest first as published upstream."""
    name = _normalize_channel(channel)
    client = session or _session()
    try:
        return _fetch_github(client) if name == "github" else _fetch_gitcode(client)
    finally:
        if session is None:
            client.close()


def fetch_release_log(channel: str = "github", *, session: requests.Session | None = None) -> dict[str, Any]:
    """Build the public, channel-independent release-log payload."""
    name = _normalize_channel(channel)
    info = CHANNELS[name]
    return {
        "channel": name,
        "label": info["label"],
        "repository": f"{OWNER}/{REPO}",
        "sourceUrl": info["source_url"],
        "releases": fetch_releases(name, session=session),
    }


def fetch_release_map(channel: str = "github") -> dict[str, str]:
    """Compatibility helper returning ``{tag: notes}`` for one channel."""
    return {release["tag"]: release["notes"] for release in fetch_releases(channel)}


def _cache_directory(cache_dir: str | os.PathLike[str] | None = None) -> Path:
    if cache_dir is not None:
        return Path(cache_dir)
    return Path(CACHE_DIRECTORY)


def _ttl(ttl: float | None) -> float:
    if ttl is not None:
        return ttl
    try:
        return max(0.0, float(os.environ.get("JIMCL_RELEASE_TTL", DEFAULT_CACHE_TTL)))
    except ValueError:
        return DEFAULT_CACHE_TTL


def _read_cache(path: Path) -> dict[str, Any] | None:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(record, dict) or not isinstance(record.get("log"), dict):
            return None
        if not isinstance(record.get("cachedAt"), (int, float)):
            return None
        return record
    except (OSError, ValueError):
        return None


def _write_cache(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    try:
        temporary.write_text(json.dumps(record, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        os.replace(temporary, path)
    except OSError:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass


def get_release_log(
    channel: str = "github",
    *,
    cache_dir: str | os.PathLike[str] | None = None,
    session: requests.Session | None = None,
    ttl: float | None = None,
    refresh: bool = False,
) -> dict[str, Any]:
    """Return cached release info, refreshing it on expiry or explicit request.

    A stale successful cache is served with ``stale: true`` if a refresh fails.
    Cache storage is best-effort: a read-only disk never blocks a live result.
    """
    name = _normalize_channel(channel)
    path = _cache_directory(cache_dir) / f"release-log-{name}.json"
    lifetime = _ttl(ttl)
    with _cache_lock:
        cached = _read_cache(path)
        now = time.time()
        if cached and not refresh and now - float(cached["cachedAt"]) < lifetime:
            return {**cached["log"], "stale": False}
        try:
            log = fetch_release_log(name, session=session)
        except ReleaseFetchError:
            if cached:
                return {**cached["log"], "stale": True}
            raise
        now = time.time()
        payload = {
            **log,
            "fetchedAt": datetime.fromtimestamp(now, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "stale": False,
        }
        if lifetime > 0 or refresh:
            _write_cache(path, {"cachedAt": now, "log": payload})
        return payload
