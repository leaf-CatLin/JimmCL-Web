import json
import tempfile
import unittest
from pathlib import Path

from app import create_app


class FlaskSiteTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.dist_dir = Path(self.temp_dir.name) / "dist"
        (self.dist_dir / "assets").mkdir(parents=True)
        (self.dist_dir / "api").mkdir()
        (self.dist_dir / "index.html").write_text(
            "<!doctype html><title>JimmCL</title><div id='app'></div>", encoding="utf-8"
        )
        (self.dist_dir / "assets" / "index-abc123.js").write_text(
            "console.log('JimmCL')", encoding="utf-8"
        )
        (self.dist_dir / "assets" / "index-abc123.css").write_text(
            "body{color:white}", encoding="utf-8"
        )
        (self.dist_dir / "logo.svg").write_text("<svg></svg>", encoding="utf-8")
        # Even a same-named static file must never shadow the Flask API.
        (self.dist_dir / "api" / "health").write_text("static file must not win", encoding="utf-8")

        self.app = create_app(self.dist_dir)
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()
        self.responses = []

    def tearDown(self):
        # Static responses wrap open files on Windows; close them before removing dist.
        for response in self.responses:
            response.close()
        self.temp_dir.cleanup()

    def open(self, path, **kwargs):
        response = self.client.open(path, **kwargs)
        self.responses.append(response)
        return response

    def test_api_index(self):
        for path in ("/api", "/api/"):
            with self.subTest(path=path):
                response = self.open(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, "application/json")
                self.assertEqual(response.get_json()["status"], "ok")
                self.assertEqual(response.get_json()["endpoints"]["health"], "/api/health")

    def test_api_health_overrides_dist_file(self):
        response = self.open("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_unknown_api_route_is_json_404(self):
        response = self.open("/api/does-not-exist")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.mimetype, "application/json")
        self.assertEqual(response.get_json()["error"], "not_found")
        self.assertNotIn(b"id='app'", response.data)

    def test_api_never_falls_back_to_static_files(self):
        response = self.open("/api/assets/index-abc123.js")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.mimetype, "application/json")

    def test_unsupported_api_method_is_json_405(self):
        response = self.open("/api/health", method="POST")
        self.assertEqual(response.status_code, 405)
        self.assertEqual(response.mimetype, "application/json")
        self.assertEqual(response.get_json()["error"], "method_not_allowed")

    def test_root_serves_built_index(self):
        response = self.open("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "text/html")
        self.assertIn(b"<div id='app'></div>", response.data)
        self.assertEqual(response.headers["Cache-Control"], "no-cache")

    def test_vue_history_routes_fall_back_to_index(self):
        for path in ("/about", "/tutorial", "/download", "/nested/client/route", "/about?from=test"):
            with self.subTest(path=path):
                response = self.open(path)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.mimetype, "text/html")
                self.assertIn(b"<div id='app'></div>", response.data)

    def test_built_assets_are_served_and_cached(self):
        for name, expected in (
            ("index-abc123.js", b"console.log('JimmCL')"),
            ("index-abc123.css", b"body{color:white}"),
        ):
            with self.subTest(name=name):
                response = self.open(f"/assets/{name}")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.data, expected)
                self.assertIn("max-age=31536000", response.headers["Cache-Control"])
                self.assertIn("immutable", response.headers["Cache-Control"])

        response = self.open("/logo.svg")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, b"<svg></svg>")

    def test_missing_asset_is_not_replaced_by_html(self):
        for path in ("/assets/missing.js", "/missing.png", "/assets/"):
            with self.subTest(path=path):
                response = self.open(path)
                self.assertEqual(response.status_code, 404)
                self.assertNotIn(b"<div id='app'></div>", response.data)

    def test_static_route_cannot_escape_dist(self):
        app_source = (Path(__file__).resolve().parents[1] / "app.py").read_text(encoding="utf-8")
        for path in ("/app.py", "/assets/../../app.py", "/%2e%2e/app.py"):
            with self.subTest(path=path):
                response = self.open(path)
                self.assertIn(response.status_code, (400, 404, 308))
                self.assertNotIn(app_source.encode("utf-8"), response.data)

    def test_head_request_has_no_body(self):
        response = self.open("/about", method="HEAD")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, b"")


class MissingBuildTestCase(unittest.TestCase):
    def test_missing_dist_returns_json_503_but_api_still_works(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            app = create_app(Path(temp_dir) / "not-built")
            app.config.update(TESTING=True)
            client = app.test_client()

            page = client.get("/")
            self.assertEqual(page.status_code, 503)
            self.assertEqual(json.loads(page.data)["error"], "frontend_not_built")
            page.close()
            health = client.get("/api/health")
            self.assertEqual(health.get_json(), {"status": "ok"})
            health.close()


if __name__ == "__main__":
    unittest.main()
