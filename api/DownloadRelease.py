"""Cache the latest GitHub release and download its non-source assets on demand."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import threading
import time
from typing import Any
from urllib.parse import quote

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

OWNER = "J1mmyGu0"
REPO = "JimmCL"
CACHE_DIRECTORY = "/tmp/JimmCLWEB"
CACHE_TTL_SECONDS = 30 * 60
CHECK_INTERVAL_SECONDS = 20
REQUEST_TIMEOUT = (6, 30)
DOWNLOAD_TIMEOUT = (6, 120)
CHUNK_SIZE = 256 * 1024
OS_NAMES = ("windows", "macos", "linux")
OS_ALIASES = {
    "windows": "windows", "win": "windows", "win32": "windows",
    "macos": "macos", "mac": "macos", "osx": "macos", "darwin": "macos",
    "linux": "linux",
}


class DownloadFetchError(RuntimeError):
    """GitHub or one of its assets could not be fetched."""


class AssetNotFound(LookupError):
    """The requested file is not a non-source asset of the cached latest release."""


def normalize_os(value: str | None) -> str:
    if value is None or not str(value).strip():
        raise ValueError("missing")
    name = OS_ALIASES.get(str(value).strip().lower())
    if name is None:
        raise ValueError("unsupported")
    return name


def _arch(name: str) -> str | None:
    lower = name.lower()
    if "arm64" in lower or "aarch64" in lower:
        return "arm64"
    if "x86_64" in lower or "x64" in lower or "amd64" in lower:
        return "x64"
    return None


def classify_asset(filename: str) -> tuple[str, str, str | None] | None:
    """Return ``(os, format, architecture)`` for a binary release asset.

    Checksum sidecars, signatures and GitHub's source archives are intentionally
    excluded. Unknown files are never cached or proxied.
    """
    lower = filename.lower()
    if not lower or "/" in filename or "\\" in filename or filename in {".", ".."}:
        return None
    if any(word in lower for word in ("source code", "sourcecode", "sources.")):
        return None
    if lower.endswith((".sha256", ".sha512", ".md5", ".sig", ".asc", ".tar.gz", ".tar.xz", ".tar.bz2")):
        return None
    if lower in {"sha256sums.txt", "checksums.txt"}:
        return None

    architecture = _arch(filename)
    if lower.endswith((".exe", ".msi")):
        return "windows", lower.rsplit(".", 1)[-1], architecture or "x64"
    if "-osx-" in lower or "-macos-" in lower or lower.endswith(".dmg"):
        fmt = "dmg" if lower.endswith(".dmg") else "zip"
        return "macos", fmt, architecture
    if lower.endswith(".appimage"):
        return "linux", "appimage", architecture
    if lower.endswith(".deb"):
        return "linux", "deb", architecture
    if lower.endswith(".rpm"):
        return "linux", "rpm", architecture
    if lower.endswith(".pkg.tar.zst"):
        return "linux", "pkg.tar.zst", architecture
    if lower.endswith(".zip") and ("-linux-" in lower or lower.startswith("jimmcl-")):
        return "linux", "zip", architecture
    return None


def _asset_url(asset: dict[str, Any]) -> str | None:
    for key in ("browser_download_url", "download_url", "url"):
        value = asset.get(key)
        if isinstance(value, str) and value.startswith(("https://", "http://")):
            return value
    return None


def normalize_release(payload: Any) -> dict[str, Any]:
    """Reduce GitHub's latest-release payload to the latest non-source assets."""
    if not isinstance(payload, dict):
        raise DownloadFetchError("GitHub returned an unexpected release payload")
    tag = str(payload.get("tag_name") or "").strip()
    raw_assets = payload.get("assets")
    if not tag or not isinstance(raw_assets, list):
        raise DownloadFetchError("GitHub release is missing a tag or assets")

    originals: dict[str, dict[str, Any]] = {}
    for item in raw_assets:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        url = _asset_url(item)
        if not name or not url or name in originals:
            continue
        try:
            size = int(item.get("size") or 0)
        except (TypeError, ValueError):
            size = 0
        originals[name] = {"name": name, "size": size, "upstreamUrl": url}

    by_lower = {name.lower(): name for name in originals}
    checksum_names: dict[str, str] = {}
    checksums: dict[str, dict[str, Any]] = {}
    for lower, actual in by_lower.items():
        if lower.endswith(".sha256") or lower in {"sha256sums.txt", "checksums.txt"}:
            checksums[actual] = originals[actual]
    global_checksum = by_lower.get("sha256sums.txt") or by_lower.get("checksums.txt")

    assets: list[dict[str, Any]] = []
    for name, raw in originals.items():
        classified = classify_asset(name)
        if classified is None:
            continue
        os_name, fmt, architecture = classified
        exact_checksum = by_lower.get(f"{name}.sha256".lower())
        checksum_name = exact_checksum or (global_checksum if os_name == "windows" else None)
        if checksum_name:
            checksum_names[name] = checksum_name
        assets.append({
            "name": name,
            "size": raw["size"],
            "upstreamUrl": raw["upstreamUrl"],
            "os": os_name,
            "format": fmt,
            "arch": architecture,
            "checksumName": checksum_name,
        })
    if not assets:
        raise DownloadFetchError("GitHub latest release contains no supported installers")

    return {
        "tag": tag,
        "name": str(payload.get("name") or "").strip() or tag,
        "publishedAt": payload.get("published_at") or payload.get("created_at"),
        "releaseUrl": payload.get("html_url") or f"https://github.com/{OWNER}/{REPO}/releases/tag/{quote(tag, safe='')}",
        "assets": assets,
        "checksums": checksums,
    }


def _session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=2,
        connect=2,
        read=2,
        status=2,
        backoff_factor=.4,
        status_forcelist=(500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
        raise_on_status=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def _iso(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _safe_version(tag: str) -> str:
    value = re.sub(r"[^A-Za-z0-9._-]", "_", tag).strip(".")
    if not value or value in {".", ".."}:
        return hashlib.sha256(tag.encode("utf-8")).hexdigest()[:16]
    return value


class DownloadCache:
    """Disk-backed latest-release metadata and on-demand binary cache."""

    def __init__(
        self,
        cache_dir: str | os.PathLike[str] | None = None,
        *,
        ttl: float = CACHE_TTL_SECONDS,
        session_factory=_session,
        now=time.time,
    ):
        self._explicit_dir = Path(cache_dir) if cache_dir is not None else None
        self.ttl = ttl
        self._session_factory = session_factory
        self._now = now
        self._lock = threading.RLock()
        self._fetch_lock = threading.Lock()
        self._download_lock = threading.Lock()
        self._loaded = False
        self._record: dict[str, Any] | None = None
        self._etag: str | None = None
        self._client: requests.Session | None = None

    def _directory(self) -> Path:
        if self._explicit_dir is not None:
            return self._explicit_dir
        return Path(CACHE_DIRECTORY)

    def _metadata_path(self) -> Path:
        return self._directory() / "download-latest.json"

    def _session(self):
        if self._client is None:
            self._client = self._session_factory()
        return self._client

    def _load_locked(self) -> None:
        if self._loaded:
            return
        self._loaded = True
        try:
            record = json.loads(self._metadata_path().read_text(encoding="utf-8"))
            if (isinstance(record, dict) and isinstance(record.get("cachedAt"), (int, float))
                    and isinstance(record.get("release"), dict)
                    and isinstance(record["release"].get("tag"), str)
                    and isinstance(record["release"].get("assets"), list)):
                self._record = record
                self._etag = record.get("etag")
        except (OSError, ValueError):
            pass

    def _save_locked(self) -> None:
        if self._record is None:
            return
        path = self._metadata_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
        try:
            temporary.write_text(json.dumps(self._record, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            os.replace(temporary, path)
        except OSError:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass

    def _purge_locked(self, current_tag: str) -> None:
        root = self._directory() / "download-files"
        keep = _safe_version(current_tag)
        try:
            children = list(root.iterdir())
        except OSError:
            return
        for child in children:
            if child.name == keep:
                continue
            try:
                if child.is_dir():
                    shutil.rmtree(child)
                else:
                    child.unlink()
            except OSError:
                pass  # A file may still be open by a Windows download; retry on the next check.

    def _fetch_latest(self, etag: str | None) -> tuple[dict[str, Any] | None, str | None]:
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "JimmCL-Web",
        }
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if etag:
            headers["If-None-Match"] = etag
        try:
            response = self._session().get(
                f"https://api.github.com/repos/{OWNER}/{REPO}/releases/latest",
                headers=headers,
                timeout=REQUEST_TIMEOUT,
            )
        except requests.RequestException as exc:
            raise DownloadFetchError("GitHub release service could not be reached") from exc
        if response.status_code == 304:
            return None, etag
        if response.status_code != 200:
            raise DownloadFetchError(f"GitHub release service returned HTTP {response.status_code}")
        try:
            payload = response.json()
        except ValueError as exc:
            raise DownloadFetchError("GitHub release service returned invalid JSON") from exc
        headers_obj = getattr(response, "headers", {}) or {}
        new_etag = headers_obj.get("ETag") or headers_obj.get("etag") or etag
        return normalize_release(payload), new_etag

    def _ensure_fresh(self) -> tuple[dict[str, Any], bool]:
        # Network I/O is serialized separately from short state/file operations so
        # the frequent tag poller never blocks manifest reads or cached file hits.
        with self._lock:
            self._load_locked()
            record = self._record
            if record is not None and self._now() - float(record["cachedAt"]) < self.ttl:
                return record, False
        with self._fetch_lock:
            with self._lock:
                record = self._record
                now = self._now()
                if record is not None and now - float(record["cachedAt"]) < self.ttl:
                    return record, False
                etag = self._etag
            try:
                release, etag = self._fetch_latest(etag)
            except DownloadFetchError:
                with self._lock:
                    if self._record is not None:
                        return self._record, True
                raise

            with self._lock:
                record = self._record
                now = self._now()
                if release is None:
                    if record is None:
                        raise DownloadFetchError("GitHub returned 304 without a cached release")
                    record["cachedAt"] = now
                    record["etag"] = etag
                    self._etag = etag
                    self._save_locked()
                    return record, False

                previous = record["release"]["tag"] if record else None
                self._record = {"cachedAt": now, "etag": etag, "release": release}
                self._etag = etag
                if previous != release["tag"]:
                    self._purge_locked(release["tag"])
                self._save_locked()
                return self._record, False

    def check_latest_version(self) -> dict[str, Any]:
        """Poll GitHub and replace all cached release data when the latest tag changes."""
        with self._fetch_lock:
            with self._lock:
                self._load_locked()
                previous = self._record["release"]["tag"] if self._record else None
                etag = self._etag
            release, etag = self._fetch_latest(etag)
            with self._lock:
                self._etag = etag
                if release is None:
                    return {"changed": False, "version": previous}
                if previous == release["tag"]:
                    self._purge_locked(release["tag"])
                    return {"changed": False, "version": previous}
                self._record = {"cachedAt": self._now(), "etag": etag, "release": release}
                self._purge_locked(release["tag"])
                self._save_locked()
                return {"changed": True, "previous": previous, "version": release["tag"]}

    @staticmethod
    def _file_url(os_name: str, filename: str) -> str:
        return f"/api/download/file?os={os_name}&name={quote(filename, safe='')}"

    def get_info(self, os_name: str) -> dict[str, Any]:
        name = normalize_os(os_name)
        record, stale = self._ensure_fresh()
        with self._lock:
            release = record["release"]
            self._purge_locked(release["tag"])
            cached_at = float(record["cachedAt"])
            assets = []
            for asset in release["assets"]:
                if asset.get("os") != name:
                    continue
                checksum = asset.get("checksumName")
                assets.append({
                    "name": asset["name"],
                    "size": asset["size"],
                    "format": asset["format"],
                    "arch": asset.get("arch"),
                    "downloadUrl": self._file_url(name, asset["name"]),
                    "checksumUrl": self._file_url(name, checksum) if checksum else None,
                    "upstreamUrl": asset["upstreamUrl"],
                })
            return {
                "os": name,
                "version": release["tag"],
                "name": release["name"],
                "publishedAt": release.get("publishedAt"),
                "releaseUrl": release["releaseUrl"],
                "source": "github",
                "cachedAt": _iso(cached_at),
                "expiresAt": _iso(cached_at + self.ttl),
                "ttlSeconds": self.ttl,
                "stale": stale,
                "assets": assets,
            }

    def _download(self, upstream_url: str, destination: Path, expected_size: int) -> None:
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary = destination.with_name(f".{destination.name}.{os.getpid()}.part")
        try:
            response = self._session().get(
                upstream_url,
                headers={"User-Agent": "JimmCL-Web", "Accept": "application/octet-stream"},
                timeout=DOWNLOAD_TIMEOUT,
                stream=True,
            )
            if response.status_code not in (200, 206):
                raise DownloadFetchError(f"GitHub asset returned HTTP {response.status_code}")
            written = 0
            with temporary.open("wb") as output:
                for chunk in response.iter_content(CHUNK_SIZE):
                    if chunk:
                        output.write(chunk)
                        written += len(chunk)
            if expected_size and written != expected_size:
                raise DownloadFetchError("GitHub asset size did not match release metadata")
            os.replace(temporary, destination)
        except requests.RequestException as exc:
            raise DownloadFetchError("GitHub asset could not be downloaded") from exc
        finally:
            try:
                temporary.unlink(missing_ok=True)
            except OSError:
                pass

    def get_file(self, os_name: str, filename: str) -> tuple[Path, int]:
        """Return the local cached path for a binary or its checksum, downloading lazily."""
        name = normalize_os(os_name)
        if not filename or Path(filename).name != filename or "/" in filename or "\\" in filename:
            raise AssetNotFound(filename)
        self._ensure_fresh()
        with self._download_lock:
            self._ensure_fresh()
            with self._lock:
                record = self._record
                if record is None:
                    raise DownloadFetchError("No cached latest release")
                release = record["release"]
                binary = next((item for item in release["assets"] if item.get("os") == name and item["name"] == filename), None)
                if binary is not None:
                    upstream, expected = binary["upstreamUrl"], int(binary.get("size") or 0)
                else:
                    checksum = next((item for item in release["assets"]
                                     if item.get("os") == name and item.get("checksumName") == filename), None)
                    if checksum is None or filename not in release.get("checksums", {}):
                        raise AssetNotFound(filename)
                    info = release["checksums"][filename]
                    upstream, expected = info["upstreamUrl"], int(info.get("size") or 0)
                tag = release["tag"]
                destination = self._directory() / "download-files" / _safe_version(tag) / filename

            fresh = False
            try:
                stat = destination.stat()
                fresh = destination.is_file() and (not expected or stat.st_size == expected) and time.time() - stat.st_mtime < self.ttl
            except OSError:
                pass
            if not fresh:
                self._download(upstream, destination, expected)
            with self._lock:
                current = self._record["release"]["tag"] if self._record else None
                if current != tag:
                    try:
                        destination.unlink(missing_ok=True)
                    except OSError:
                        pass
                    raise DownloadFetchError("Latest release changed while downloading; retry required")
                return destination, destination.stat().st_size

    def close(self) -> None:
        with self._lock:
            if self._client is not None:
                self._client.close()
                self._client = None


download_cache = DownloadCache()
