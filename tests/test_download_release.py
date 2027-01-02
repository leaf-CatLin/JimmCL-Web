import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

from api import DownloadRelease as release
from app import create_app


def asset(name, size, url=None):
    return {"name": name, "size": size, "browser_download_url": url or f"https://github.com/J1mmyGu0/JimmCL/releases/download/v3.0.0/{name}"}


def latest_payload(tag="v3.0.0"):
    names = [
        ("JimmCL-v2.0.006.exe", 12),
        ("SHA256SUMS.txt", 4),
        ("JimmCL-v2.0.006-osx-arm64.zip", 10),
        ("JimmCL-v2.0.006-osx-arm64.zip.sha256", 5),
        ("JimmCL-v2.0.006-linux-x64.AppImage", 8),
        ("JimmCL-v2.0.006-linux-x64.AppImage.sha256", 6),
        ("JimmCL-v2.0.006-linux-arm64.deb", 7),
        ("JimmCL-v2.0.006-linux-arm64.deb.sha256", 5),
        ("jimmcl-2.0.006-1-x86_64.pkg.tar.zst", 9),
        ("jimmcl-2.0.006-1-x86_64.pkg.tar.zst.sha256", 5),
        ("JimmCL-v2.0.006-linux-x64.zip", 11),
        ("JimmCL-v2.0.006-linux-x64.zip.sha256", 5),
        ("Source code (zip)", 1),
        ("Source code (tar.gz)", 1),
        ("project-sources.tar.gz", 1),
        ("notes.md", 1),
    ]
    return {
        "tag_name": tag,
        "name": tag,
        "published_at": "2027-02-01T08:00:00Z",
        "html_url": f"https://github.com/J1mmyGu0/JimmCL/releases/tag/{tag}",
        "assets": [asset(name, size) for name, size in names],
    }


class FakeResponse:
    def __init__(self, payload=None, status_code=200, headers=None, content=b""):
        self.payload = payload
        self.status_code = status_code
        self.headers = headers or {}
        self.content = content

    def json(self):
        return self.payload

    def iter_content(self, size):
        for start in range(0, len(self.content), max(1, size // 2)):
            yield self.content[start:start + max(1, size // 2)]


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
        return result

    def close(self):
        self.closed = True


class AssetClassificationTests(unittest.TestCase):
    def test_classifies_current_release_names_and_rejects_sources(self):
        cases = {
            "JimmCL-v2.0.006.exe": ("windows", "exe", "x64"),
            "JimmCL-v2.0.006-osx-arm64.zip": ("macos", "zip", "arm64"),
            "JimmCL-v2.0.006-osx-x64.zip": ("macos", "zip", "x64"),
            "JimmCL-v2.0.006-linux-arm64.AppImage": ("linux", "appimage", "arm64"),
            "JimmCL-v2.0.006-linux-x64.deb": ("linux", "deb", "x64"),
            "JimmCL-v2.0.006-linux-arm64.rpm": ("linux", "rpm", "arm64"),
            "JimmCL-v2.0.006-linux-x64.zip": ("linux", "zip", "x64"),
            "jimmcl-2.0.006-1-aarch64.pkg.tar.zst": ("linux", "pkg.tar.zst", "arm64"),
            "jimmcl-2.0.006-1-x86_64.pkg.tar.zst": ("linux", "pkg.tar.zst", "x64"),
        }
        for name, expected in cases.items():
            with self.subTest(name=name):
                self.assertEqual(release.classify_asset(name), expected)
        for name in ("Source code (zip)", "Source code (tar.gz)", "project-sources.tar.gz", "SHA256SUMS.txt",
                     "JimmCL-v2.0.006.exe.sha256", "notes.md", "../evil.exe"):
            with self.subTest(name=name):
                self.assertIsNone(release.classify_asset(name))

    def test_normalizes_only_latest_non_source_assets(self):
        normalized = release.normalize_release(latest_payload())
        names = [item["name"] for item in normalized["assets"]]
        self.assertEqual(len(names), 6)
        self.assertNotIn("Source code (zip)", names)
        self.assertNotIn("SHA256SUMS.txt", names)
        self.assertFalse(any(name.endswith(".sha256") for name in names))
        windows = next(item for item in normalized["assets"] if item["os"] == "windows")
        self.assertEqual(windows["arch"], "x64")
        self.assertEqual(windows["checksumName"], "SHA256SUMS.txt")
        mac = next(item for item in normalized["assets"] if item["os"] == "macos")
        self.assertEqual(mac["checksumName"], "JimmCL-v2.0.006-osx-arm64.zip.sha256")
        self.assertIn("SHA256SUMS.txt", normalized["checksums"])
        self.assertEqual(normalized["publishedAt"], "2027-02-01T08:00:00Z")
        with self.assertRaises(release.DownloadFetchError):
            release.normalize_release({"tag_name": "v1", "assets": [asset("Source code (zip)", 1)]})
        with self.assertRaises(release.DownloadFetchError):
            release.normalize_release([])

    def test_os_parameter_is_required_and_normalized(self):
        self.assertEqual(release.normalize_os("Windows"), "windows")
        self.assertEqual(release.normalize_os("macOS"), "macos")
        self.assertEqual(release.normalize_os(" Linux "), "linux")
        self.assertEqual(release.normalize_os("darwin"), "macos")
        for value in (None, "", "   ", "android", "windows;rm"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                release.normalize_os(value)


class DownloadCacheTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.clock = [1000.0]

    def tearDown(self):
        self.temp.cleanup()

    def cache(self, session, ttl=1800):
        return release.DownloadCache(self.root, ttl=ttl, session_factory=lambda: session, now=lambda: self.clock[0])

    def test_ttl_revalidation_and_filtered_manifest(self):
        session = FakeSession([
            FakeResponse(latest_payload(), headers={"ETag": '"tag-v3"'}),
            FakeResponse(status_code=304, headers={"ETag": '"tag-v3"'}),
        ])
        cache = self.cache(session)
        first = cache.get_info("Windows")
        self.assertEqual(first["version"], "v3.0.0")
        self.assertEqual(first["ttlSeconds"], 1800)
        self.assertEqual(first["cachedAt"], "1970-01-01T00:16:40Z")
        self.assertEqual(first["expiresAt"], "1970-01-01T00:46:40Z")
        self.assertFalse(first["stale"])
        self.assertEqual(len(first["assets"]), 1)
        exe = first["assets"][0]
        self.assertEqual(exe["name"], "JimmCL-v2.0.006.exe")
        self.assertEqual(exe["format"], "exe")
        self.assertEqual(exe["downloadUrl"], "/api/download/file?os=windows&name=JimmCL-v2.0.006.exe")
        self.assertIn("SHA256SUMS.txt", exe["checksumUrl"])
        self.assertEqual(exe["size"], 12)
        self.assertEqual(len(session.calls), 1)
        self.assertEqual(session.calls[0][0], "https://api.github.com/repos/J1mmyGu0/JimmCL/releases/latest")

        self.clock[0] += 1799
        cache.get_info("windows")
        self.assertEqual(len(session.calls), 1)
        self.clock[0] += 2
        revalidated = cache.get_info("macos")
        self.assertEqual(len(session.calls), 2)
        self.assertEqual(session.calls[1][1]["headers"]["If-None-Match"], '"tag-v3"')
        self.assertEqual(revalidated["cachedAt"], "1970-01-01T00:46:41Z")
        self.assertEqual(len(revalidated["assets"]), 1)
        self.assertEqual(revalidated["assets"][0]["arch"], "arm64")
        self.assertEqual(revalidated["assets"][0]["format"], "zip")
        self.assertTrue(revalidated["assets"][0]["checksumUrl"].endswith(".sha256"))

    def test_default_cache_directory_is_fixed(self):
        with patch.dict("os.environ", {"JIMCL_CACHE_DIR": "D:/not-used"}):
            cache = release.DownloadCache(session_factory=lambda: FakeSession([]))
            self.assertEqual(release.CACHE_DIRECTORY, "/tmp/JimmCLWEB")
            self.assertEqual(cache._directory(), Path("/tmp/JimmCLWEB"))

    def test_manifest_for_linux_is_filtered_by_os(self):
        session = FakeSession([FakeResponse(latest_payload())])
        info = self.cache(session).get_info("linux")
        self.assertEqual({(item["format"], item["arch"]) for item in info["assets"]},
                         {("appimage", "x64"), ("deb", "arm64"), ("pkg.tar.zst", "x64"), ("zip", "x64")})
        self.assertTrue(all("os=linux" in item["downloadUrl"] for item in info["assets"]))

    def test_stale_manifest_is_served_when_refresh_fails(self):
        session = FakeSession([
            FakeResponse(latest_payload(), headers={"ETag": '"one"'}),
            requests.ConnectionError("offline"),
        ])
        cache = self.cache(session, ttl=10)
        first = cache.get_info("linux")
        self.clock[0] += 20
        stale = cache.get_info("linux")
        self.assertTrue(stale["stale"])
        self.assertEqual(stale["version"], first["version"])
        self.assertEqual(stale["cachedAt"], first["cachedAt"])
        with self.assertRaises(release.DownloadFetchError):
            release.DownloadCache(self.root / "empty", session_factory=lambda: FakeSession([requests.Timeout("slow")])).get_info("linux")

    def test_poller_force_refreshes_and_purges_old_version_on_new_tag(self):
        old_dir = self.root / "download-files" / "v2.0.006"
        other_dir = self.root / "download-files" / "v1.0.0"
        old_dir.mkdir(parents=True)
        other_dir.mkdir(parents=True)
        (old_dir / "old.exe").write_bytes(b"old")
        (other_dir / "older.exe").write_bytes(b"older")
        session = FakeSession([
            FakeResponse(latest_payload("v2.0.006"), headers={"ETag": '"v1"'}),
            FakeResponse(latest_payload("v2.0.006"), headers={"ETag": '"v1"'}),
            FakeResponse(latest_payload("v3.0.0"), headers={"ETag": '"v2"'}),
        ])
        cache = self.cache(session)
        initialized = cache.check_latest_version()
        self.assertEqual(initialized, {"changed": True, "previous": None, "version": "v2.0.006"})
        self.assertEqual(cache.get_info("windows")["version"], "v2.0.006")
        self.assertEqual(len(session.calls), 1)
        self.assertFalse(any((self.root / "download-files").glob("v1.0.0")))
        # Drop a file for the current version after the monitor populated it.
        old_dir.mkdir(parents=True, exist_ok=True)
        (old_dir / "old.exe").write_bytes(b"old")

        self.clock[0] += 20
        same = cache.check_latest_version()
        self.assertEqual(same, {"changed": False, "version": "v2.0.006"})
        self.assertEqual(session.calls[1][1]["headers"]["If-None-Match"], '"v1"')
        self.clock[0] += 20
        updated = cache.check_latest_version()
        self.assertEqual(updated, {"changed": True, "previous": "v2.0.006", "version": "v3.0.0"})
        self.assertEqual(len(session.calls), 3)
        self.assertEqual(session.calls[2][1]["headers"]["If-None-Match"], '"v1"')
        self.assertFalse((self.root / "download-files" / "v2.0.006").exists())
        info = cache.get_info("windows")
        self.assertEqual(info["version"], "v3.0.0")
        self.assertEqual(len(session.calls), 3)
        stored = (self.root / "download-latest.json").read_text(encoding="utf-8")
        self.assertIn("v3.0.0", stored)
        self.assertIn('"cachedAt":1040.0', stored)
        self.assertNotIn("Source code (zip)", stored)

    def test_304_poll_keeps_current_cache(self):
        session = FakeSession([
            FakeResponse(latest_payload(), headers={"ETag": '"same"'}),
            FakeResponse(status_code=304, headers={"ETag": '"same"'}),
        ])
        cache = self.cache(session)
        cache.check_latest_version()
        result = cache.check_latest_version()
        self.assertEqual(result, {"changed": False, "version": "v3.0.0"})

    def test_asset_download_is_lazy_cached_and_excludes_sources(self):
        binary = b"EXE-CONTENTS"
        session = FakeSession([
            FakeResponse(latest_payload(), headers={"ETag": '"v"'}),
            FakeResponse(content=binary),
        ])
        cache = self.cache(session)
        path, size = cache.get_file("windows", "JimmCL-v2.0.006.exe")
        self.assertEqual(path.read_bytes(), binary)
        self.assertEqual(size, len(binary))
        self.assertEqual(len(session.calls), 2)
        self.assertTrue(session.calls[1][1]["stream"])
        self.assertEqual(session.calls[1][0], "https://github.com/J1mmyGu0/JimmCL/releases/download/v3.0.0/JimmCL-v2.0.006.exe")
        cache.get_file("windows", "JimmCL-v2.0.006.exe")
        self.assertEqual(len(session.calls), 2)
        for name in ("Source code (zip)", "SHA256SUMS.txt.invalid", "../x.exe", "notes.md"):
            with self.subTest(name=name), self.assertRaises(release.AssetNotFound):
                cache.get_file("windows", name)

    def test_checksum_companion_can_be_fetched_for_matching_os(self):
        digest = b"abc123"
        session = FakeSession([FakeResponse(latest_payload()), FakeResponse(content=digest)])
        cache = self.cache(session)
        path, size = cache.get_file("linux", "JimmCL-v2.0.006-linux-x64.AppImage.sha256")
        self.assertEqual(path.read_bytes(), digest)
        self.assertEqual(size, len(digest))
        with self.assertRaises(release.AssetNotFound):
            cache.get_file("macos", "JimmCL-v2.0.006-linux-x64.AppImage.sha256")

    def test_size_mismatch_does_not_publish_partial_file(self):
        session = FakeSession([FakeResponse(latest_payload()), FakeResponse(content=b"short")])
        cache = self.cache(session)
        with self.assertRaises(release.DownloadFetchError):
            cache.get_file("windows", "JimmCL-v2.0.006.exe")
        target = self.root / "download-files" / "v3.0.0" / "JimmCL-v2.0.006.exe"
        self.assertFalse(target.exists())
        self.assertEqual(list(target.parent.glob("*.part")), [])


class DownloadEndpointTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app(Path(tempfile.gettempdir()) / "jimmcl-web-test-dist-missing")
        self.app.config.update(TESTING=True)
        self.client = self.app.test_client()
        self.manifest = {"os": "windows", "version": "v3.0.0", "assets": [], "stale": False}

    def test_os_is_required_for_info_and_file(self):
        with patch("api.download_cache.get_info") as info, patch("api.download_cache.get_file") as file:
            for method, path in (("GET", "/api/download"), ("POST", "/api/download"), ("GET", "/api/download?os=%20")):
                with self.subTest(method=method, path=path):
                    response = self.client.open(path, method=method)
                    self.assertEqual(response.status_code, 400)
                    self.assertEqual(response.get_json()["error"], "missing_os")
            response = self.client.get("/api/download/file")
            self.assertEqual(response.status_code, 400)
            self.assertEqual(response.get_json()["error"], "missing_os")
            info.assert_not_called()
            file.assert_not_called()

    def test_invalid_os_is_rejected(self):
        for path in ("/api/download?os=android", "/api/download?os=../../etc"):
            with self.subTest(path=path):
                response = self.client.post(path)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.get_json()["error"], "unsupported_os")
                self.assertEqual(response.get_json()["supported"], ["windows", "macos", "linux"])

    def test_get_and_post_return_latest_manifest(self):
        with patch("api.download_cache.get_info", return_value=self.manifest) as info:
            for method, path, expected in (
                ("GET", "/api/download?os=windows", "windows"),
                ("POST", "/api/download?os=Windows", "windows"),
                ("POST", "/api/download?os=macOS", "macos"),
                ("GET", "/api/download?os=linux", "linux"),
                # Client refresh flags are ignored: only the background monitor forces refresh.
                ("POST", "/api/download?os=windows&refresh=1", "windows"),
                ("GET", "/api/download?os=linux&force=true", "linux"),
            ):
                with self.subTest(method=method, path=path):
                    response = self.client.open(path, method=method)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.mimetype, "application/json")
                    self.assertEqual(response.get_json(), self.manifest)
                    self.assertEqual(info.call_args.args, (expected,))

    def test_info_fetch_failure_is_json_502(self):
        with patch("api.download_cache.get_info", side_effect=release.DownloadFetchError("offline")), \
                patch.object(self.app.logger, "warning"):
            response = self.client.get("/api/download?os=windows")
            self.assertEqual(response.status_code, 502)
            self.assertEqual(response.get_json()["error"], "download_fetch_failed")

    def test_file_endpoint_streams_cached_asset_as_attachment(self):
        path = Path(self._testMethodName + ".bin")
        path = Path(tempfile.gettempdir()) / "jimmcl-web-test-download.exe"
        self.addCleanup(lambda: path.unlink(missing_ok=True))
        path.write_bytes(b"MZ-test")
        with patch("api.download_cache.get_file", return_value=(path, 7)) as fetch:
            response = self.client.get("/api/download/file?os=windows&name=JimmCL-v2.0.006.exe")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.mimetype, "application/octet-stream")
            self.assertEqual(response.data, b"MZ-test")
            self.assertIn("attachment", response.headers["Content-Disposition"])
            self.assertIn("JimmCL-v2.0.006.exe", response.headers["Content-Disposition"])
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            self.assertEqual(fetch.call_args.args, ("windows", "JimmCL-v2.0.006.exe"))
            response.close()

    def test_file_endpoint_errors_are_json(self):
        with patch("api.download_cache.get_file", side_effect=release.AssetNotFound("x")):
            response = self.client.get("/api/download/file?os=linux&name=Source%20code%20(zip)")
            self.assertEqual(response.status_code, 404)
            self.assertEqual(response.get_json()["error"], "asset_not_found")
        response = self.client.get("/api/download/file?os=linux")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "missing_name")
        with patch("api.download_cache.get_file", side_effect=release.DownloadFetchError("offline")), \
                patch.object(self.app.logger, "warning"):
            response = self.client.get("/api/download/file?os=windows&name=x.exe")
            self.assertEqual(response.status_code, 502)
            self.assertEqual(response.get_json()["error"], "download_failed")

    def test_cache_constants_match_product_requirements(self):
        self.assertEqual(release.CACHE_TTL_SECONDS, 1800)
        self.assertEqual(release.CHECK_INTERVAL_SECONDS, 20)


if __name__ == "__main__":
    unittest.main()
