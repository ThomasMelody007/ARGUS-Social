"""Local-only link classification, synthetic analytics and persistence."""
import json
import random
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit, urlunsplit

PLATFORMS = ("TikTok", "Instagram", "YouTube", "X")
DOMAINS = {
    "TikTok": ("tiktok.com",), "Instagram": ("instagram.com",),
    "YouTube": ("youtube.com", "youtu.be"), "X": ("x.com", "twitter.com"),
}
METRICS = ("views", "likes", "followers")


def resolve_link(raw):
    try:
        url = urlsplit(raw.strip())
        host = (url.hostname or "").lower().rstrip(".")
        if url.scheme != "https" or url.username or url.password or url.port or not host or len(raw) > 2048:
            raise ValueError
    except (AttributeError, ValueError):
        raise ValueError("Enter a valid HTTPS social link.") from None
    platform = next((p for p, domains in DOMAINS.items()
                     if any(host in {d, "www." + d, "m." + d, "mobile." + d} for d in domains)), None)
    if not platform:
        raise ValueError("Only TikTok, Instagram, YouTube and X are supported.")
    path = url.path.rstrip("/")
    handle = r"[A-Za-z0-9._-]+"
    video_id = r"[A-Za-z0-9_-]+"
    query = ""
    kind = None
    if platform == "TikTok":
        if re.fullmatch(rf"/@{handle}/(?:video|photo)/\d+", path):
            kind = "video"
        elif re.fullmatch(rf"/@{handle}", path):
            kind = "profile"
    elif platform == "Instagram":
        if re.fullmatch(rf"/(?:p|reel|reels|tv)/{video_id}", path):
            kind = "video"
        elif re.fullmatch(rf"/{handle}", path) and path[1:].lower() not in {
            "p", "reel", "reels", "tv", "stories", "explore", "accounts", "direct",
        }:
            kind = "profile"
    elif platform == "YouTube":
        if host == "youtu.be":
            if re.fullmatch(rf"/{video_id}", path):
                kind, query, path = "video", urlencode({"v": path[1:]}), "/watch"
        elif path == "/watch":
            ids = parse_qs(url.query).get("v", [])
            if len(ids) == 1 and re.fullmatch(video_id, ids[0]):
                kind, query = "video", urlencode({"v": ids[0]})
        elif re.fullmatch(rf"/(?:shorts|live)/{video_id}", path):
            kind, query, path = "video", urlencode({"v": path.rsplit("/", 1)[-1]}), "/watch"
        elif re.fullmatch(rf"/(?:@{handle}|(?:channel|user|c)/{handle})", path):
            kind = "profile"
    elif platform == "X":
        if re.fullmatch(rf"/{handle}/status/\d+", path):
            kind = "video"
        elif re.fullmatch(rf"/{handle}", path) and path[1:].lower() not in {
            "i", "home", "explore", "search", "settings", "intent", "notifications", "messages",
        }:
            kind = "profile"
    if not kind:
        raise ValueError("Use a full public profile or video/post URL; short redirect links are not resolved.")
    canonical_host = {"TikTok": "www.tiktok.com", "Instagram": "www.instagram.com",
                      "YouTube": "www.youtube.com", "X": "x.com"}[platform]
    if kind == "profile" and platform in {"Instagram", "X", "TikTok"}:
        path = path.lower()
    if platform == "X" and kind == "video":
        path = path.lower()
    return platform, kind, urlunsplit(("https", canonical_host, path, query, ""))


def simulate(views, likes, followers, steps=12, seed=17):
    targets = dict(zip(METRICS, (views, likes, followers)))
    if any(type(v) is not int or not 0 <= v <= 1_000_000 for v in targets.values()):
        raise ValueError("Use whole numbers from 0 to 1,000,000.")
    if type(steps) is not int or not 1 <= steps <= 100:
        raise ValueError("Steps must be between 1 and 100.")
    rng = random.Random(seed)
    series = [{"step": 0, **dict.fromkeys(METRICS, 0)}]
    for step in range(1, steps + 1):
        current = {"step": step}
        for key, target in targets.items():
            estimate = round(target * min(1, max(0, step / steps + rng.uniform(-.045, .045))))
            current[key] = target if step == steps else max(series[-1][key], estimate)
        series.append(current)
    return series


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        with self.db:
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS links (
                    id INTEGER PRIMARY KEY, platform TEXT NOT NULL, kind TEXT NOT NULL,
                    url TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS simulations (
                    id INTEGER PRIMARY KEY, views INTEGER NOT NULL, likes INTEGER NOT NULL,
                    followers INTEGER NOT NULL, series TEXT NOT NULL, created_at TEXT NOT NULL
                );
            """)
            columns = {row[1] for row in self.db.execute("PRAGMA table_info(links)")}
            for name, declaration in (("notes", "TEXT NOT NULL DEFAULT ''"),
                                      ("tags", "TEXT NOT NULL DEFAULT ''"),
                                      ("favorite", "INTEGER NOT NULL DEFAULT 0")):
                if name not in columns:
                    self.db.execute(f"ALTER TABLE links ADD COLUMN {name} {declaration}")

    @staticmethod
    def metadata(notes="", tags="", favorite=False):
        if not isinstance(notes, str) or len(notes) > 1000:
            raise ValueError("Notes must contain at most 1,000 characters.")
        if not isinstance(tags, str) or len(tags) > 250:
            raise ValueError("Tags must contain at most 250 characters.")
        if type(favorite) is not bool and (type(favorite) is not int or favorite not in (0, 1)):
            raise ValueError("Favourite must be true or false.")
        values = list(dict.fromkeys(t.strip().casefold() for t in tags.split(",") if t.strip()))
        if len(values) > 12 or any(len(t) > 40 for t in values):
            raise ValueError("Use up to 12 comma-separated tags, each at most 40 characters.")
        return notes.strip(), ", ".join(values), int(favorite)

    def existing_urls(self):
        urls = set()
        for row in self.db.execute("SELECT url FROM links"):
            try:
                urls.add(resolve_link(row["url"])[2])
            except ValueError:
                urls.add(row["url"])
        return urls

    def add_link(self, raw):
        platform, kind, url = resolve_link(raw)
        if url in self.existing_urls():
            raise ValueError("This link is already saved.")
        try:
            with self.db:
                self.db.execute("INSERT INTO links(platform,kind,url,created_at) VALUES(?,?,?,?)",
                                (platform, kind, url, timestamp()))
        except sqlite3.IntegrityError:
            raise ValueError("This link is already saved.") from None

    def edit_link(self, identifier, notes, tags, favorite):
        values = self.metadata(notes, tags, favorite)
        with self.db:
            result = self.db.execute("UPDATE links SET notes=?,tags=?,favorite=? WHERE id=?",
                                     (*values, identifier))
            if not result.rowcount:
                raise ValueError("Link no longer exists.")

    def import_links(self, path):
        # Import only links, never measured or simulated engagement.
        path = Path(path)
        if path.stat().st_size > 2_000_000:
            raise ValueError("Link backups must be 2 MB or smaller.")
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        rows = data.get("links") if isinstance(data, dict) else None
        if not isinstance(rows, list) or len(rows) > 2000:
            raise ValueError("Select an ARGUS JSON backup with up to 2,000 links.")
        prepared = []
        for i, row in enumerate(rows, 1):
            try:
                if not isinstance(row, dict):
                    raise ValueError("Expected a link record.")
                platform, kind, url = resolve_link(row.get("url"))
                metadata = self.metadata(row.get("notes", ""), row.get("tags", ""), row.get("favorite", False))
                prepared.append((platform, kind, url, *metadata))
            except ValueError as exc:
                raise ValueError(f"Link {i}: {exc}") from None
        known = self.existing_urls()
        added = duplicates = 0
        with self.db:
            for platform, kind, url, notes, tags, favorite in prepared:
                if url in known:
                    duplicates += 1
                    continue
                self.db.execute("INSERT INTO links(platform,kind,url,created_at,notes,tags,favorite) VALUES(?,?,?,?,?,?,?)",
                                (platform, kind, url, timestamp(), notes, tags, favorite))
                known.add(url)
                added += 1
        return added, duplicates

    def links(self, platform="All"):
        sql = "SELECT * FROM links"
        args = ()
        if platform != "All":
            sql += " WHERE platform=?"
            args = (platform,)
        return [dict(r) for r in self.db.execute(sql + " ORDER BY id DESC", args)]

    def remove_link(self, identifier):
        with self.db:
            self.db.execute("DELETE FROM links WHERE id=?", (identifier,))

    def run_simulation(self, views, likes, followers):
        series = simulate(views, likes, followers)
        with self.db:
            self.db.execute("INSERT INTO simulations(views,likes,followers,series,created_at) VALUES(?,?,?,?,?)",
                            (views, likes, followers, json.dumps(series), timestamp()))
        return series

    def simulations(self):
        result = []
        for r in self.db.execute("SELECT * FROM simulations ORDER BY id DESC"):
            row = dict(r)
            row["series"] = json.loads(row["series"])
            result.append(row)
        return result

    def totals(self):
        row = self.db.execute("SELECT COALESCE(SUM(views),0), COALESCE(SUM(likes),0), COALESCE(SUM(followers),0) FROM simulations").fetchone()
        return dict(zip(METRICS, row))

    def export(self, path):
        Path(path).write_text(json.dumps({"format": "argus-social-python-v1", "links": self.links(),
                                         "simulations": self.simulations()}, indent=2), encoding="utf-8")

    def clear(self):
        with self.db:
            self.db.execute("DELETE FROM links")
            self.db.execute("DELETE FROM simulations")

    def close(self):
        self.db.close()
