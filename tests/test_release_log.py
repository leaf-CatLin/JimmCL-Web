import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from api import GetDownloadLog as release
from app import create_app


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code

    def json(self):
        return self.payload


class FakeSession:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = []
        self.closed = False

    def get(self, url, **kwargs):
        self.calls.append((url, kwargs))
        result = next(self.responses)
        if isinstance(result, Exception):
            raise result
        return FakeResponse(result)

    def close(self):
        self.closed = True


class ReleaseNormalizationTests(unittest.TestCase):
    def test_github_normalization_and_draft_filter(self):
        session = FakeSession([[
            {
                "tag_name": "v3.0.0",
                "name": "Spring release",
                "body": "  New things.\r\n\r\n简体更新。  ",
                "published_at": "2027-02-01T08:00:00Z",
                "html_url": "https://github.com/J1mmyGu0/JimmCL/releases/tag/v3.0.0",
                "prerelease": False,
                "draft": False,
            },
            {
                "tag_name": "v3.0.1-pre.1",
                "name": "",
                "body": None,
                "created_at": "2027-02-02T08:00:00Z",
                "prerelease": True,
                "draft": False,
            },
            {"tag_name": "v9.0.0", "body": "draft secret", "draft": True},
        ]])
        releases = release.fetch_releases("github", session=session)
        self.assertEqual([item["tag"] for item in releases], ["v3.0.0", "v3.0.1-pre.1"])
        self.assertEqual(releases[0], {
            "tag": "v3.0.0",
            "title": "Spring release",
            "notes": "New things.\r\n\r\n简体更新。",
            "publishedAt": "2027-02-01T08:00:00Z",
            "url": "https://github.com/J1mmyGu0/JimmCL/releases/tag/v3.0.0",
            "prerelease": False,
        })
        self.assertEqual(releases[1]["title"], "v3.0.1-pre.1")
        self.assertEqual(releases[1]["notes"], "")
        self.assertEqual(releases[1]["publishedAt"], "2027-02-02T08:00:00Z")
        self.assertIn("/releases/tag/v3.0.1-pre.1", releases[1]["url"])
        self.assertTrue(releases[1]["prerelease"])

        url, options = session.calls[0]
        self.assertEqual(url, "https://api.github.com/repos/J1mmyGu0/JimmCL/releases")
        self.assertEqual(options["params"], {"per_page": 100, "page": 1})
        self.assertIn("application/vnd.github+json", options["headers"]["Accept"])
        self.assertFalse(session.closed)

    def test_github_pagination(self):
        first = [{"tag_name": f"v1.0.{i}", "body": "", "draft": False} for i in range(100)]
        second = [{"tag_name": "v1.0.100", "body": "", "draft": False}]
        session = FakeSession([first, second])
        releases = release.fetch_releases("github", session=session)
        self.assertEqual(len(releases), 101)
        self.assertEqual([call[1]["params"]["page"] for call in session.calls], [1, 2])

    def test_gitcode_normalization_and_pagination(self):
        session = FakeSession([
            {
                "page_num": 1,
                "page_count": 2,
                "content": [
                    {
                        "tag_name": "v3.0.0",
                        "name": "Spring release",
                        "description": "  GitCode notes.\r\n\r\n简体更新。  ",
                        "created_at": "2027-02-01T16:00:00+08:00",
                        "release_status": 2,
                    },
                    {
                        "tag_name": "v3.0.1-pre.1",
                        "name": "",
                        "description": None,
                        "created_at": "2027-02-02T16:00:00+08:00",
                    },
                ],
            },
            {"page_num": 2, "page_count": 2, "content": [{"tag_name": "v2.9.0", "description": "Older"}]},
        ])
        releases = release.fetch_releases("gitcode", session=session)
        self.assertEqual([item["tag"] for item in releases], ["v3.0.0", "v3.0.1-pre.1", "v2.9.0"])
        self.assertEqual(releases[0], {
            "tag": "v3.0.0",
            "title": "Spring release",
            "notes": "GitCode notes.\r\n\r\n简体更新。",
            "publishedAt": "2027-02-01T16:00:00+08:00",
            "url": "https://gitcode.com/J1mmyGu0/JimmCL/releases/tag/v3.0.0",
            "prerelease": False,
        })
        self.assertEqual(releases[1]["title"], "v3.0.1-pre.1")
        self.assertEqual(releases[1]["notes"], "")
        self.assertTrue(releases[1]["prerelease"])
        self.assertFalse(releases[2]["prerelease"])

        self.assertEqual(len(session.calls), 2)
        for page, (url, options) in enumerate(session.calls, 1):
            self.assertEqual(url, "https://web-api.gitcode.com/api/v2/projects/J1mmyGu0%2FJimmCL/releases")
            self.assertEqual(options["params"], {"page": page, "per_page": 100})
            self.assertEqual(options["headers"]["Origin"], "https://gitcode.com")
            self.assertIn("/J1mmyGu0/JimmCL/releases", options["headers"]["Referer"])

    def test_payload_shape_is_validated(self):
        with self.assertRaises(release.ReleaseFetchError):
            release.fetch_releases("github", session=FakeSession([{"message": "rate limited"}]))
        with self.assertRaises(release.ReleaseFetchError):
            release.fetch_releases("gitcode", session=FakeSession([{"content": "not-a-list"}]))
        with self.assertRaises(release.ReleaseFetchError):
            release.fetch_releases("gitcode", session=FakeSession([{"content": [{"tag_name": "v1"}], "page_count": "bad"}]))

    def test_http_errors_become_release_fetch_errors(self):
        for channel, response in (("github", FakeSession([requests.ConnectionError("offline")])),
                                  ("gitcode", FakeSession([requests.Timeout("slow")])),
                                  ("gitcode", FakeSession([FakeResponse({"error": "limited"}, 429)]))):
            with self.subTest(channel=channel), self.assertRaises(release.ReleaseFetchError):
                release.fetch_releases(channel, session=response)

    def test_release_map_compatibility_helper(self):
        log = {"channel": "gitcode", "releases": [{"tag": "v1", "notes": "first"}]}
        with patch.object(release, "fetch_releases", return_value=log["releases"]):
            self.assertEqual(release.fetch_release_map("gitcode"), {"v1": "first"})


class ReleaseCacheTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.cache = Path(self.temp.name)
        self.log = {
            "channel": "gitcode",
            "label": "GitCode",
            "repository": "J1mmyGu0/JimmCL",
            "sourceUrl": "https://gitcode.com/J1mmyGu0/JimmCL/releases",
            "releases": [{"tag": "v3.0.0", "title": "v3.0.0", "notes": "Notes", "publishedAt": None,
                          "url": "https://gitcode.com/J1mmyGu0/JimmCL/releases/tag/v3.0.0", "prerelease": False}],
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_default_cache_directory_is_fixed(self):
        with patch.dict("os.environ", {"JIMCL_CACHE_DIR": "D:/not-used"}):
            self.assertEqual(release.CACHE_DIRECTORY, "/tmp/JimmCLWEB")
            self.assertEqual(release._cache_directory(), Path("/tmp/JimmCLWEB"))

    def test_cache_is_per_channel_and_has_ttl(self):
        with patch.object(release, "fetch_release_log", return_value=self.log) as fetch:
            first = release.get_release_log("gitcode", cache_dir=self.cache, ttl=60)
            second = release.get_release_log("gitcode", cache_dir=self.cache, ttl=60)
            self.assertEqual(fetch.call_count, 1)
            self.assertFalse(first["stale"])
            self.assertFalse(second["stale"])
            self.assertEqual(first["releases"], second["releases"])
            self.assertIn("fetchedAt", first)
            self.assertTrue((self.cache / "release-log-gitcode.json").is_file())

            release.get_release_log("gitcode", cache_dir=self.cache, ttl=0)
            self.assertEqual(fetch.call_count, 2)
            release.get_release_log("gitcode", cache_dir=self.cache, ttl=60, refresh=True)
            self.assertEqual(fetch.call_count, 3)

    def test_stale_cache_survives_upstream_failure(self):
        with patch.object(release, "fetch_release_log", return_value=self.log) as fetch:
            fresh = release.get_release_log("gitcode", cache_dir=self.cache, ttl=60)
            fetch.side_effect = release.ReleaseFetchError("offline")
            stale = release.get_release_log("gitcode", cache_dir=self.cache, ttl=0)
            self.assertTrue(stale["stale"])
            self.assertEqual(stale["releases"], fresh["releases"])
            self.assertEqual(stale["fetchedAt"], fresh["fetchedAt"])

    def test_failure_without_cache_is_raised_and_corrupt_cache_is_ignored(self):
        (self.cache / "release-log-github.json").write_text("{broken", encoding="utf-8")
        with patch.object(release, "fetch_release_log", side_effect=release.ReleaseFetchError("offline")):
            with self.assertRaises(release.ReleaseFetchError):
                release.get_release_log("github", cache_dir=self.cache)

    def test_cache_write_failure_still_returns_live_data(self):
        with patch.object(release, "fetch_release_log", return_value=self.log), \
                patch.object(Path, "write_text", side_effect=OSError("read-only cache")):
            result = release.get_release_log("gitcode", cache_dir=self.cache)
            self.assertEqual(result["label"], "GitCode")


class ReleaseEndpointTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(Path(tempfile.gettempdir()) / "jimmcl-web-test-dist-missing")
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()
        self.payload = {"channel": "gitcode", "label": "GitCode", "releases": [], "stale": False}

    def test_post_defaults_to_github_and_supports_both_channels(self):
        with patch("api.get_release_log", return_value=self.payload) as fetch:
            for path, expected in (
                ("/api/download/log", "github"),
                ("/api/download/log?channel=GitCode", "gitcode"),
                # Client-supplied refresh flags must never reach the server-side refresh switch.
                ("/api/download/log?channel=github&refresh=1", "github"),
                ("/api/download/log?channel=github&refresh=true&force=1", "github"),
            ):
                with self.subTest(path=path):
                    response = self.client.post(path)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.mimetype, "application/json")
                    self.assertEqual(response.get_json(), self.payload)
                    self.assertEqual(fetch.call_args.args, (expected,))
                    self.assertEqual(fetch.call_args.kwargs, {})

    def test_get_is_not_supported(self):
        with patch("api.get_release_log") as fetch:
            response = self.client.get("/api/download/log?channel=gitcode")
            self.assertEqual(response.status_code, 405)
            self.assertEqual(response.mimetype, "application/json")
            self.assertEqual(response.get_json()["error"], "method_not_allowed")
            fetch.assert_not_called()

    def test_invalid_channel_is_rejected_without_fetching(self):
        with patch("api.get_release_log") as fetch:
            response = self.client.post("/api/download/log?channel=gitee")
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.get_json()["error"], "invalid_channel")
            self.assertEqual(response.get_json()["channels"], ["github", "gitcode"])
            fetch.assert_not_called()

    def test_upstream_failure_is_json_502(self):
        with patch("api.get_release_log", side_effect=release.ReleaseFetchError("offline")):
            response = self.client.post("/api/download/log?channel=gitcode")
            self.assertEqual(response.status_code, 502)
            self.assertEqual(response.mimetype, "application/json")
            self.assertEqual(response.get_json()["error"], "release_fetch_failed")
            self.assertIn("GitCode", response.get_json()["message"])

    def test_history_route_falls_back_to_frontend(self):
        response = self.client.get("/download/log?channel=gitcode")
        # The configured fake dist does not exist, but the SPA route must not be treated as API.
        self.assertEqual(response.mimetype, "application/json")
        self.assertEqual(response.get_json()["error"], "frontend_not_built")


if __name__ == "__main__":
    unittest.main()
