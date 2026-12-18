"""Local editorial records, publication dates and URL boundaries."""
from datetime import date, datetime
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
PUBLIC = ROOT / "public"


def read(file):
    return json.loads(file.read_text(encoding="utf-8"))


SITE = read(ROOT / "site.json")
BASE = SITE["siteUrl"].rstrip("/")
GITHUB = SITE["github"]
SOURCE = GITHUB + "/Rufus-Terminal"
PROJECTS = read(SRC / "projects.json")
BY_SLUG = {p["slug"]: p for p in PROJECTS}
JOURNAL = read(SRC / "journal.json")
LOG = read(SRC / "devlog.json")
DIRECTORY = read(SRC / "directory.json")
CATEGORIES = {"infra": "Infrastructure", "security": "Cybersécurité", "dev": "Développement",
              "games": "Jeux", "guides": "Guides", "network": "Réseaux", "android": "Android"}


def e(value):
    return escape(str(value), quote=True)


def href(p):
    return f'/{p.get("section", "projets")}/{p["slug"]}/'


def repo(p):
    return GITHUB + "/" + p["repo"]


def asset(p, filename):
    return f'{repo(p)}/releases/download/{p["release"]["tag"]}/{filename}'


def latest(p):
    return p["release"]["published"]


SOFTWARE = sorted((p for p in PROJECTS if "release" in p), key=latest, reverse=True)


def swiss(day):
    return date.fromisoformat(day[:10]).strftime("%d.%m.%Y")


def safe_url(url):
    if any(ord(c) < 33 or c == chr(92) for c in url):
        raise ValueError("Invalid URL characters")
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not re.fullmatch(r"[a-zA-Z0-9.-]+", parsed.netloc):
        raise ValueError("Expected public HTTPS address")
    return url


def part(value, pattern=r"[a-z0-9]+(?:-[a-z0-9]+)*"):
    if not re.fullmatch(pattern, value):
        raise ValueError(f"Unsafe path component {value!r}")


def validate(projects=PROJECTS):
    if urlsplit(safe_url(BASE)).path or BASE != "https://" + urlsplit(BASE).netloc:
        raise ValueError("Expected site origin")
    if GITHUB != "https://github.com/RufusTheDwarf":
        raise ValueError("Unexpected repository owner")
    slugs = {p["slug"] for p in projects}
    repos = {p["repo"].lower() for p in projects}
    if len(slugs) != len(projects) or len(repos) != len(projects):
        raise ValueError("Duplicate project")
    filename = r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*"
    for p in projects:
        if (p.get("public") is not True or p.get("private") or p.get("fork")
                or p.get("visibility", "public") != "public" or p["repo"].lower() == "rufusthedwarf"):
            raise ValueError("Only reviewed public projects may be built")
        part(p["slug"])
        part(p["repo"], filename)
        if p.get("section", "projets") not in ("apps", "projets"):
            raise ValueError("Unknown project section")
        if p["category"] not in CATEGORIES or p.get("topic", "dev") not in CATEGORIES:
            raise ValueError("Unknown category")
        if not set(p["related"]) <= slugs - {p["slug"]}:
            raise ValueError("Invalid related project")
        if p.get("archived") and not p.get("status", "").lower().startswith("archiv"):
            raise ValueError("Label archived projects explicitly")
        datetime.fromisoformat(p["pushed"].replace("Z", "+00:00"))
        if "release" not in p:
            if p.get("downloads") or p.get("previous"):
                raise ValueError("Missing release")
            continue
        release = p["release"]
        for row in [release, *p.get("previous", [])]:
            part(row["tag"], filename)
            datetime.strptime(row["published"], "%Y-%m-%dT%H:%M:%SZ")
            for name in row.get("assets", []):
                part(name, filename)
        if release.get("documentation"):
            for segment in release["documentation"].split("/"):
                part(segment, filename)
        for shot in release.get("screenshots", []):
            part(shot["file"], r"[a-z0-9-]+\.png")
        if len({d["asset"] for d in p["downloads"]}) != len(p["downloads"]):
            raise ValueError("Duplicate release asset")
        if sum(d.get("primary", False) for d in p["downloads"]) != 1:
            raise ValueError("Expected one primary file")
        for download in p["downloads"]:
            part(download["asset"], filename)
            part(download["sha256"], r"[0-9a-f]{64}")
            if not isinstance(download["size"], int) or download["size"] <= 0:
                raise ValueError("Invalid asset size")
    for note in JOURNAL:
        part(note["id"])
        date.fromisoformat(note["date"])
    for item in LOG:
        part(item["version"], filename)
    for groups in DIRECTORY.values():
        for key, _, links in groups:
            part(key)
            for slug, _, url, _ in links:
                part(slug)
                safe_url(url)


def events():
    """Use a stable destination per story. Only timestamped items get an RSS pubDate."""
    rows = []
    for p in SOFTWARE:
        for r in [p["release"], *p.get("previous", [])]:
            url = href(p) if r is p["release"] else "/archives/"
            rows.append((r["published"], "Logiciel", p["name"] + " " + r["tag"],
                         url + "#" + p["slug"] + "-" + r["tag"], r.get("note", p["summary"])))
    for n in JOURNAL:
        # One announcement can describe a release already included above.
        if n.get("project") and any(t[:10] == n["date"] and title == n["title"]
                                    for t, _, title, _, _ in rows):
            continue
        rows.append((n["date"], "Journal", n["title"], "/journal/#" + n["id"], n["paragraphs"][0]))
    for item in LOG:
        if item.get("date"):
            rows.append((item["date"], "Site", item["title"], "/devlog/#" + item["version"], item["text"]))
    return sorted(rows, key=lambda r: r[0], reverse=True)
