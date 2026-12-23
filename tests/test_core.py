import json
import tempfile
import sqlite3
import unittest
from pathlib import Path
from argus_social.core import Store, resolve_link, simulate


class LinkTests(unittest.TestCase):
    def test_platforms(self):
        for url, platform, kind in [
            ("https://www.tiktok.com/@abc/video/12", "TikTok", "video"),
            ("https://instagram.com/reel/abc", "Instagram", "video"),
            ("https://youtu.be/abc", "YouTube", "video"),
            ("https://x.com/abc/status/12", "X", "video"),
            ("https://youtube.com/@abc", "YouTube", "profile"),
            ("https://instagram.com/abc", "Instagram", "profile"),
            ("https://tiktok.com/@abc", "TikTok", "profile"),
            ("https://x.com/abc", "X", "profile"),
        ]:
            self.assertEqual(resolve_link(url)[:2], (platform, kind))

    def test_invalid_links(self):
        for url in ["http://x.com/x", "https://x.com.evil.test/a", "https://a@x.com/a",
                    "https://x.com:123/a", "https://youtube.com/watch", "https://instagram.com/explore",
                    "https://tiktok.com/", "https://youtu.be/", "file:///a"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                resolve_link(url)

    def test_canonical_query(self):
        self.assertEqual(resolve_link("https://youtube.com/watch?v=abc&tracking=1#x")[2],
                         "https://www.youtube.com/watch?v=abc")

    def test_aliases(self):
        expected = "https://www.youtube.com/watch?v=abc"
        for url in ("https://youtu.be/abc", "https://m.youtube.com/shorts/abc", "https://www.youtube.com/live/abc"):
            self.assertEqual(resolve_link(url)[2], expected)
        self.assertEqual(resolve_link("https://twitter.com/Example/status/12")[2], "https://x.com/example/status/12")
        self.assertEqual(resolve_link("https://www.tiktok.com/@abc/photo/123")[1], "video")
        with self.assertRaises(ValueError):
            resolve_link("https://untrusted.youtube.com/watch?v=abc")


class SimulationTests(unittest.TestCase):
    def test_series(self):
        data = simulate(1000, 100, 25)
        self.assertEqual(data[-1], {"step": 12, "views": 1000, "likes": 100, "followers": 25})
        self.assertEqual(data, simulate(1000, 100, 25))
        for a, b in zip(data, data[1:]):
            self.assertTrue(all(a[k] <= b[k] for k in ("views", "likes", "followers")))

    def test_bounds(self):
        for value in (-1, 1.5, True, 1_000_001):
            with self.assertRaises(ValueError):
                simulate(value, 0, 0)


class StoreTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "db.sqlite"
            store = Store(path)
            store.add_link("https://x.com/abc")
            with self.assertRaises(ValueError):
                store.add_link("https://x.com/abc/?t=a")
            store.run_simulation(100, 10, 1)
            store.close()
            store = Store(path)
            try:
                self.assertEqual(len(store.links("X")), 1)
                self.assertEqual(store.totals()["views"], 100)
                backup = Path(temp) / "backup.json"
                store.export(backup)
                self.assertEqual(json.loads(backup.read_text())["simulations"][0]["likes"], 10)
                store.remove_link(store.links()[0]["id"])
                self.assertFalse(store.links())
                store.clear()
                self.assertEqual(store.totals()["likes"], 0)
            finally:
                store.close()

    def test_migration_and_metadata_import(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "legacy.sqlite"
            with sqlite3.connect(path) as conn:
                conn.execute("CREATE TABLE links(id INTEGER PRIMARY KEY, platform TEXT, kind TEXT, url TEXT UNIQUE, created_at TEXT)")
                conn.execute("INSERT INTO links VALUES(1,'YouTube','video','https://youtu.be/abc','old')")
            store = Store(path)
            try:
                self.assertEqual(store.links()[0]["notes"], "")
                with self.assertRaises(ValueError):
                    store.add_link("https://youtube.com/watch?v=abc")
                store.edit_link(1, "Local note", "Sport, sport, Run", True)
                self.assertEqual(store.links()[0]["tags"], "sport, run")
                self.assertEqual(store.links()[0]["favorite"], 1)
                backup = Path(temp) / "links.json"
                backup.write_text(json.dumps({"links": [{"url": "https://youtu.be/abc"}, {"url": "https://instagram.com/test", "notes": "new", "tags": "test", "favorite": True}], "simulations": [{"views": 999}]}))
                self.assertEqual(store.import_links(backup), (1, 1))
                self.assertEqual(store.totals()["views"], 0)
                backup.write_text(json.dumps({"links": [{"url": "https://x.com/valid"}, {"url": "https://evil.test"}]}))
                with self.assertRaises(ValueError):
                    store.import_links(backup)
                self.assertEqual(len(store.links()), 2)
                with self.assertRaises(ValueError):
                    store.edit_link(1, "x"*1001, "", False)
            finally:
                store.close()


if __name__ == "__main__":
    unittest.main()
