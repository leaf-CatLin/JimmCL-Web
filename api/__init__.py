"""JimmCL Web API blueprint.

All HTTP handlers in this package are mounted under ``/api`` by ``app.py``.
Frontend files in ``dist`` are never used as a fallback for API requests.
"""

from flask import Blueprint, jsonify

api_bp = Blueprint("api", __name__, url_prefix="/api")


@api_bp.get("")
@api_bp.get("/")
def api_index():
    """Small discovery endpoint for the API root."""
    return jsonify(
        service="JimmCL Web API",
        status="ok",
        endpoints={"health": "/api/health"},
    )


@api_bp.get("/health")
def api_health():
    """Health check used by deployments and monitoring."""
    return jsonify(status="ok")


@api_bp.get("/<path:unmatched_path>")
def api_not_found(unmatched_path: str):
    """Keep unknown API routes as JSON 404s instead of returning index.html."""
    return jsonify(error="not_found", message="API endpoint does not exist"), 404
