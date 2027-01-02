"""Run the JimmCL Web site with Flask.

Routing rules:
* ``/api`` and everything below it belongs to the Flask API blueprint.
* Existing files in ``dist`` are served as static assets.
* Other GET/HEAD paths fall back to ``dist/index.html`` for Vue Router history mode.
"""

from __future__ import annotations

import os
from pathlib import Path
from flask import Flask, Response, abort, jsonify, request, send_from_directory
import api
import threading
import time

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DIST_DIR = BASE_DIR / "dist"
api_prefix = "/api"


def create_app(dist_dir: str | os.PathLike[str] | None = None) -> Flask:
    """Create the Flask application.

    ``dist_dir`` (or the ``JIMCL_DIST_DIR`` environment variable) can point at
    another Vite build output directory; it defaults to ``<project>/dist``.
    """
    app = Flask(__name__, static_folder=None)
    configured_dist = dist_dir or os.environ.get("JIMCL_DIST_DIR") or DEFAULT_DIST_DIR
    app.config["DIST_DIR"] = Path(configured_dist).resolve()


    app.register_blueprint(api.api_bp)

    def is_api_request() -> bool:
        return request.path == api_prefix or request.path.startswith(f"{api_prefix}/")

    @app.get("/", defaults={"asset_path": ""})
    @app.get("/<path:asset_path>")
    def serve_frontend(asset_path: str) -> Response:
        dist_dir: Path = app.config["DIST_DIR"]

        if not dist_dir.is_dir():
            return (
                jsonify(
                    error="frontend_not_built",
                    message="dist directory is missing. Run `pnpm build` first.",
                ),
                503,
            )

        # /api is owned by Flask even if a same-named file exists in dist.
        if asset_path == "api" or asset_path.startswith("api/"):
            return jsonify(error="not_found", message="API endpoint does not exist"), 404

        if asset_path:
            candidate = (dist_dir / asset_path).resolve()
            try:
                relative_path = candidate.relative_to(dist_dir).as_posix()
            except ValueError:
                abort(404)

            if candidate.is_file():
                response = send_from_directory(dist_dir, relative_path)
                if relative_path.startswith("assets/"):
                    # Vite content-hashed assets never change at the same URL.
                    response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
                return response

            if candidate.is_dir() or Path(asset_path).suffix:
                # Never answer a missing asset (for example /assets/app.js) with HTML.
                abort(404)

        index_file = dist_dir / "index.html"
        if not index_file.is_file():
            return (
                jsonify(
                    error="frontend_not_built",
                    message="dist/index.html is missing. Run `pnpm build` first.",
                ),
                503,
            )

        # Vue Router history-mode routes all boot from the built index.html.
        response = send_from_directory(dist_dir, "index.html")
        response.headers["Cache-Control"] = "no-cache"
        return response

    @app.errorhandler(404)
    def handle_not_found(error):
        if is_api_request():
            return jsonify(error="not_found", message="API endpoint does not exist"), 404
        return error

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        if is_api_request():
            return jsonify(error="method_not_allowed", message="Method not allowed for this API"), 405
        return error

    return app


app = create_app()


def UpdateDownloadLogWhile():
    """Warm both release-log caches at startup and keep them fresh."""
    interval = max(60, api.GetDownloadLog.DEFAULT_CACHE_TTL)
    while True:
        for channel in api.GetDownloadLog.CHANNELS:
            try:
                api.GetDownloadLog.get_release_log(channel, refresh=True)
            except Exception as exc:  # A flaky upstream must never stop the site.
                app.logger.warning("Could not warm %s release log: %s", channel, exc)
        time.sleep(interval)


def CheckLatestDownloadRelease():
    """Poll the remote latest release tag every 20 seconds and refresh on change."""
    interval = api.DownloadRelease.CHECK_INTERVAL_SECONDS
    while True:
        try:
            result = api.DownloadRelease.download_cache.check_latest_version()
            if result.get("changed"):
                app.logger.info(
                    "Latest JimmCL release changed %s -> %s; download cache refreshed",
                    result.get("previous") or "(none)", result.get("version"),
                )
        except Exception as exc:
            app.logger.warning("Could not check the latest JimmCL release: %s", exc)
        time.sleep(interval)


if __name__ == "__main__":
    threading.Thread(target=UpdateDownloadLogWhile, name="release-log-warmer", daemon=True).start()
    threading.Thread(target=CheckLatestDownloadRelease, name="latest-release-checker", daemon=True).start()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "3400"))
    app.run(host=host, port=port)
