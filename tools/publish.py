"""Serialize the local documents, search index, sitemap and feeds."""
from datetime import datetime
from email.utils import format_datetime
from xml.etree import ElementTree as ET

from catalogue import BASE, PUBLIC, e, events
from layout import layout, link

pages = {}
entries = {}


def write(name, data):
    target = PUBLIC / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(data.rstrip() + "\n", encoding="utf-8", newline="\n")


def add_entry(url, label, text, kind):
    if url in entries:
        raise ValueError(f"Duplicate search destination {url}")
    entries[url] = (label, text, kind)


def page(path, label, description, body, parent=None, *, kind="Rubrique", keywords=""):
    if path in pages:
        raise ValueError(f"Duplicate route {path}")
    pages[path] = label
    write(path.lstrip("/") + ("index.html" if path.endswith("/") else ""),
          layout(path, label, description, body, parent))
    if path not in ("/404.html", "/apps/", "/recherche/"):
        add_entry(path, label, description + " " + keywords, kind)


def search():
    rows = "\n".join(f'<li data-terms="{e(text)}">{link(url, label)} <small>{e(kind)}</small></li>'
                     for url, (label, text, kind) in entries.items())
    page("/recherche/", "Recherche", "Index local des projets, logiciels, guides, actualités et liens de Terminal.",
         f"""<h1>Recherche dans le site</h1>
<p id="hits" role="status">Index complet. Utilisez la recherche de votre navigateur pour parcourir les titres.</p>
<ul class="index" id="results">{rows}</ul>""")


def xml(name, root):
    ET.indent(root, space="  ")
    write(name, '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="unicode"))


def syndicate():
    for name, title, section in (("rss.xml", "Actualités et journal", "/actualites/"),
                                 ("logiciels.xml", "Logiciels", "/telechargements/")):
        root = ET.Element("rss", version="2.0")
        channel = ET.SubElement(root, "channel")
        ET.SubElement(channel, "title").text = "Terminal | " + title
        ET.SubElement(channel, "link").text = BASE + section
        ET.SubElement(channel, "description").text = pages[section] + " de RufusTheDwarf"
        ET.SubElement(channel, "language").text = "fr-CH"
        for when, kind, label, url, text in events():
            if name == "logiciels.xml" and kind != "Logiciel":
                continue
            item = ET.SubElement(channel, "item")
            ET.SubElement(item, "title").text = label
            ET.SubElement(item, "link").text = BASE + url
            # Release GUIDs survive a move from the current sheet to the archive.
            key = "release/" + url.split("#")[1] if kind == "Logiciel" else url
            ET.SubElement(item, "guid", isPermaLink="false").text = "terminal:" + key
            ET.SubElement(item, "description").text = text
            if len(when) > 10:
                stamp = datetime.fromisoformat(when.replace("Z", "+00:00"))
                ET.SubElement(item, "pubDate").text = format_datetime(stamp, usegmt=True)
        xml(name, root)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in pages:
        if path not in ("/404.html", "/apps/"):
            ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = BASE + path
    xml("sitemap.xml", sitemap)
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml")
    write("_redirects", "\n".join(f"/projets/rux-netmap{suffix} /apps/rux-netmap/ 301"
                                   for suffix in ("/", "", "/index.html")))
