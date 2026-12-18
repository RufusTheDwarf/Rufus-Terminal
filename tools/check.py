"""Check generated HTML, SEO metadata, links and sitemap without dependencies."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
from xml.etree import ElementTree as ET
import json
import re

from catalogue import PROJECTS, SOFTWARE, DIRECTORY, asset, href, events, safe_url

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'public'
SITE = json.loads((ROOT / 'site.json').read_text(encoding='utf-8'))
BASE = SITE['siteUrl'].rstrip('/')


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.links = []
        self.feeds = []
        self.icons = []
        self.main = False
        self.destinations = []

        self.meta = {}
        self.canonicals = []
        self.h1 = 0
        self.title = ''
        self.in_title = False
        self.lang = ''
        self.in_ld = False
        self.ld = []
        self.ld_text = ''
        self.heading_levels = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "main":
            self.main = True
        if tag == "a" and self.main:
            self.destinations.append(attrs["href"])
        if tag == "form" and "action" in attrs:
            self.links.append(attrs["action"])
        if tag == "use":
            self.icons.append(attrs["href"])
        if tag == "link" and attrs.get("type") == "application/rss+xml":
            self.feeds.append(attrs["href"])
        assert not any(k.startswith("on") for k in attrs), tag
        if attrs.get("target") == "_blank":
            assert "noopener" in attrs.get("rel", "").split()
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'html':
            self.lang = attrs.get('lang')
        if re.fullmatch(r'h[1-6]', tag):
            self.heading_levels.append(int(tag[1]))
        if tag == 'h1':
            self.h1 += 1
        if tag == 'title':
            self.in_title = True
        if tag == 'meta':
            key = attrs.get('name') or attrs.get('property')
            if key:
                self.meta[key] = attrs.get('content', '')
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonicals.append(attrs.get('href', ''))
        if tag in ('a', 'link') and attrs.get('href'):
            self.links.append(attrs['href'])
        if tag in ('script', 'img') and attrs.get('src'):
            self.links.append(attrs['src'])
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.in_ld = True
            self.ld_text = ''
        if tag == 'img':
            assert 'alt' in attrs, 'Image without alt'

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.in_ld:
            self.ld_text += data

    def handle_endtag(self, tag):
        if tag == 'main':
            self.main = False
        if tag == 'title':
            self.in_title = False
        if tag == 'script' and self.in_ld:
            self.ld.append(json.loads(self.ld_text))
            self.in_ld = False


def page_url(file):
    rel = file.relative_to(PUBLIC).as_posix()
    if rel == 'index.html':
        return '/'
    if rel.endswith('/index.html'):
        return '/' + rel[:-len('index.html')]
    return '/' + rel


def check_portal(pages):
    expected = "actualites telechargements projets guides laboratoires ressources jeux journal archives liens a-propos devlog plan-du-site aide credits technique recherche apps lab".split()
    assert {f"/{s}/" for s in expected} <= pages.keys()
    index = pages["/plan-du-site/"].destinations
    assert set(pages) - {"/404.html", "/plan-du-site/"} <= set(index)
    assert "/telechargements/" in pages["/apps/"].destinations
    search = pages["/recherche/"].destinations
    assert len(set(search)) == len(search)
    assert set(pages) - {"/404.html", "/apps/", "/recherche/"} <= set(search)
    assert all(f"/{route}/#{slug}" in search for route, groups in DIRECTORY.items()
               for _, _, links in groups for slug, *_ in links)
    icons = {"/assets/icons.svg#" + node.attrib["id"]
             for node in ET.parse(PUBLIC / "assets/icons.svg").getroot()}
    for page in pages.values():
        assert set(page.icons) <= icons
    for p in PROJECTS:
        assert p["public"] and href(p) in pages["/projets/"].destinations
        if p.get("archived"):
            assert href(p) in pages["/archives/"].destinations
    for p in SOFTWARE:
        for item in p["downloads"]:
            url = asset(p, item["asset"])
            assert pages[href(p)].destinations.count(url) == 1
            if item.get("primary") and not p.get("archived"):
                assert pages["/telechargements/"].destinations.count(url) == 1
    for name in ("rss.xml", "logiciels.xml"):
        root = ET.parse(PUBLIC / name).getroot()
        assert root.tag == "rss" and root.attrib["version"] == "2.0"
        items = root.findall("channel/item")
        rows = [row for row in events() if name == "rss.xml" or row[1] == "Logiciel"]
        assert len({item.findtext("guid") for item in items}) == len(items) == len(rows) > 0
        for item, (when, _, title, url, _) in zip(items, rows):
            assert item.findtext("link") == BASE + url and item.findtext("title") == title
            dest = urlsplit(url)
            assert dest.fragment in pages[dest.path].ids
            if len(when) > 10:
                from email.utils import parsedate_to_datetime
                assert parsedate_to_datetime(item.findtext("pubDate")).isoformat() == when.replace("Z", "+00:00")
            else:
                assert item.find("pubDate") is None


def main():
    pages = {}
    for file in sorted(PUBLIC.rglob('*.html')):
        p = Page()
        p.feed(file.read_text(encoding='utf-8'))
        pages[page_url(file)] = p
    urls, titles, descriptions = set(), set(), set()
    link_count = 0
    for path, p in pages.items():
        assert p.lang == 'fr-CH' and p.h1 == 1, path
        assert len(set(p.ids)) == len(p.ids), f'Duplicate ID: {path}'
        assert p.title and p.meta.get('description'), path
        assert 'contenu' in p.ids, path
        assert all(b <= a + 1 for a, b in zip(p.heading_levels, p.heading_levels[1:])), f'Heading jump: {path}'
        assert p.feeds == ["/rss.xml", "/logiciels.xml"], path
        if path in ("/404.html", "/apps/"):
            assert 'noindex' in p.meta['robots'] and not p.canonicals
        else:
            assert p.canonicals == [BASE + path], path
            assert p.meta['og:url'] == BASE + path, path
            assert p.title not in titles and p.meta['description'] not in descriptions, f'Duplicate metadata: {path}'
            assert p.ld and 'noindex' not in p.meta['robots'], path
            titles.add(p.title)
            descriptions.add(p.meta['description'])
            urls.add(BASE + path)
        for link in p.links + [p.meta['og:image'], p.meta['twitter:image']]:
            dest = urlsplit(link)
            if dest.scheme or dest.netloc:
                safe_url(link)
                if dest.netloc != urlsplit(BASE).netloc:
                    continue
            else:
                assert link.startswith(("/", "#")) and ".." not in dest.path, link
            target = unquote(dest.path) or path
            if target in pages:
                if dest.fragment:
                    assert dest.fragment in pages[target].ids, f'Broken fragment {path}: {link}'
            else:
                assert (PUBLIC / target.lstrip('/')).is_file(), f'Broken link {path}: {link}'
            link_count += 1
    check_portal(pages)
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    sitemap = [entry.text for entry in ET.parse(PUBLIC / 'sitemap.xml').findall('s:url/s:loc', ns)]
    assert set(sitemap) == urls and len(sitemap) == len(urls), 'Sitemap mismatch'
    assert f'Sitemap: {BASE}/sitemap.xml' in (PUBLIC / 'robots.txt').read_text()
    project_count = len(json.loads((ROOT / 'src/projects.json').read_text(encoding='utf-8')))
    assert len([path for path in pages if (path.startswith('/projets/') and path != '/projets/') or (path.startswith('/apps/') and path != '/apps/')]) == project_count
    assert '/apps/rux-netmap/' in pages and '/projets/rux-netmap/' not in pages
    assert '/projets/rux-netmap/ /apps/rux-netmap/ 301' in (PUBLIC / '_redirects').read_text()
    print(f'OK: {len(pages)} HTML pages, {len(urls)} indexable URLs, {project_count} projects, {link_count} internal link/asset references.')


if __name__ == '__main__':
    main()
