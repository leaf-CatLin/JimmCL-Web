"""JimmCL Web API blueprint.

All HTTP handlers in this package are mounted under ``/api`` by ``app.py``.
Frontend files in ``dist`` are never used as a fallback for API requests.
"""

from flask import Blueprint, current_app, jsonify, request, send_file

from api.DownloadRelease import (
    AssetNotFound,
    DownloadFetchError,
    download_cache,
    normalize_os,
)
from api.GetDownloadLog import CHANNELS, ReleaseFetchError, get_release_log

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("")
@api_bp.get("/")
def api_index():
    """Small discovery endpoint for the API root."""
    return jsonify(
        service="JimmCL Web API",
        status="ok",
        endpoints={
            "health": "/api/health",
            "download_log": "/api/download/log?channel=github",
            "download": "/api/download?os=windows",
        },
    )


@api_bp.get("/health")
def api_health():
    """Health check used by deployments and monitoring."""
    return jsonify(status="ok")


def _download_os() -> tuple[str | None, tuple | None]:
    raw = request.args.get("os")
    try:
        return normalize_os(raw), None
    except ValueError as exc:
        if str(exc) == "missing":
            return None, (jsonify(
                error="missing_os",
                message="必须提供 os 参数，可选值：windows、macos、linux。",
            ), 400)
        return None, (jsonify(
            error="unsupported_os",
            message="不支持的 os 参数，可选值：windows、macos、linux。",
            os=raw,
            supported=["windows", "macos", "linux"],
        ), 400)


@api_bp.route("/download", methods=["GET", "POST"])
def download_info():
    """Return the cached latest release manifest for the required OS parameter."""
    os_name, failure = _download_os()
    if failure:
        return failure
    try:
        return jsonify(download_cache.get_info(os_name))
    except DownloadFetchError as exc:
        current_app.logger.warning("Latest release fetch failed for %s: %s", os_name, exc)
        return jsonify(
            error="download_fetch_failed",
            os=os_name,
            message="暂时无法获取 GitHub 最新版本信息，请稍后重试。",
        ), 502


@api_bp.get("/download/file")
def download_file():
    """Serve a cached non-source asset (or its checksum) of the latest release."""
    os_name, failure = _download_os()
    if failure:
        return failure
    filename = request.args.get("name")
    if not filename:
        return jsonify(error="missing_name", message="必须提供要下载的文件名 name。"), 400
    try:
        path, _ = download_cache.get_file(os_name, filename)
    except AssetNotFound:
        return jsonify(error="asset_not_found", message="该文件不在最新版的可用下载列表中。"), 404
    except DownloadFetchError as exc:
        current_app.logger.warning("Release asset download failed for %s: %s", filename, exc)
        return jsonify(error="download_failed", message="暂时无法从 GitHub 获取该文件，请稍后重试。"), 502
    response = send_file(path, mimetype="application/octet-stream", as_attachment=True,
                         download_name=filename, conditional=True)
    response.headers["Cache-Control"] = "no-store"
    return response


@api_bp.post("/download/log")
def download_log():
    """Return normalized release notes for the selected official channel."""
    channel = (request.args.get("channel") or "github").strip().lower()
    if channel not in CHANNELS:
        return jsonify(
            error="invalid_channel",
            message="channel 仅支持 github 或 gitcode",
            channels=list(CHANNELS),
        ), 400
    try:
        # Cache refresh is owned by the server (TTL + background monitor).
        # Never forward a client-supplied refresh flag to the upstream fetcher.
        return jsonify(get_release_log(channel))
    except ReleaseFetchError as exc:
        current_app.logger.warning("Release log fetch failed for %s: %s", channel, exc)
        return jsonify(
            error="release_fetch_failed",
            channel=channel,
            message=f"暂时无法获取 {CHANNELS[channel]['label']} 的发布信息，请稍后重试。",
        ), 502


@api_bp.get("/download/log")
def download_log_method_not_allowed():
    """The release-log endpoint is POST-only."""
    return jsonify(error="method_not_allowed", message="This API only supports POST for release logs"), 405


@api_bp.get("/<path:unmatched_path>")
def api_not_found(unmatched_path):
    """Keep unknown API routes as JSON 404s instead of returning index.html."""
    return jsonify(error="not_found", message="API endpoint does not exist"), 404
