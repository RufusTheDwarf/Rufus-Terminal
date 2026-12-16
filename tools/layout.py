"""The shared masthead, directory and document metadata."""
import json
from catalogue import BASE, GITHUB, SITE, SOURCE, e

NAV = [("/", "Accueil"), ("/actualites/", "Actualités"), ("/telechargements/", "Téléchargements"),
       ("/projets/", "Projets"), ("/guides/", "Guides"), ("/jeux/", "Jeux"),
       ("/journal/", "Journal"), ("/archives/", "Archives"), ("/lab/", "Atelier")]

SECTIONS = [
    ("Rubriques", [
        ("download", "/telechargements/", "Logiciels"),
        ("folder", "/projets/", "Tous les projets"),
        ("pc", "/laboratoires/", "Laboratoires"),
        ("book", "/guides/", "Guides pratiques"),
        ("game", "/jeux/", "Jeux et prototypes"),
        ("file", "/ressources/", "Ressources"),
        ("external", "/liens/", "Mes liens")]),
    ("Par sujet", [
        ("network", "/projets/?category=network", "Réseaux"),
        ("pc", "/projets/?category=infra", "Infrastructure"),
        ("lock", "/projets/?category=security", "Cybersécurité"),
        ("disk", "/projets/?category=dev", "Développement"),
        ("phone", "/projets/?category=android", "Android")]),
    ("Chez Rufus", [
        ("info", "/a-propos/", "Le webmaster"),
        ("book", "/journal/", "Journal personnel"),
        ("file", "/devlog/", "Historique du site"),
        ("pc", "/#terminal", "Terminal interactif"),
        ("external", GITHUB, "Profil GitHub")])
]


def icon(name):
    return f'<svg width="16" height="16" class="ico" aria-hidden="true"><use href="/assets/icons.svg#{name}"></use></svg>'


def link(url, title):
    return f'<a href="{e(url)}">{e(title)}</a>'


def badge(key, url, alt):
    return f'<a href="{url}"><img src="/assets/button-{key}.png" width="88" height="31" alt="{alt}"></a>'


def sidebar(path):
    blocks = []
    for label, entries in SECTIONS:
        rows = []
        for name, url, title in entries:
            current = ' aria-current="page"' if url == path else ''
            rows.append(f'<li><a href="{url}"{current}>{icon(name)}{title}</a></li>')
        blocks.append(f'<div class="menu"><strong>{label}</strong><ul>{"".join(rows)}</ul></div>')
    return '<nav id="rubriques" aria-label="Répertoire">' + "\n".join(blocks) + '</nav>'


def metadata(path, title, description, trail, index):
    url = BASE + path
    graph = [{"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/",
              "name": SITE["name"], "inLanguage": "fr-CH"},
             {"@type": "WebPage", "url": url, "name": title, "description": description,
              "isPartOf": {"@id": BASE + "/#website"}}]
    if path == "/a-propos/":
        graph[1].update({"@type": "ProfilePage", "mainEntity": {
            "@type": "Person", "name": SITE["author"], "alternateName": "Rufus", "sameAs": [GITHUB]}})
    if path != "/":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "item": BASE + route, "name": name}
            for i, (route, name) in enumerate(trail, 1)]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", r"\u003c")
    canonical = f'<link rel="canonical" href="{url}">' if index else ""
    title, description = e(title), e(description)
    return f"""<title>{title}</title>
<meta name="description" content="{description}">
<meta name="author" content="{e(SITE['author'])}">
<meta name="robots" content="{'index, follow, max-image-preview:large' if index else 'noindex, follow'}">
{canonical}
<meta property="og:url" content="{url}">
<meta property="og:locale" content="fr_CH">
<meta property="og:site_name" content="Terminal">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:image" content="{BASE}/assets/social-card.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Terminal, le site personnel de Rufus">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{BASE}/assets/social-card.png">
<meta name="twitter:image:alt" content="Terminal, le site personnel de Rufus">
<script type="application/ld+json">{data}</script>"""


def layout(path, label, description, body, parent=None):
    home = path == "/"
    wide = path in ("/lab/", "/404.html")
    trail = [NAV[0]] + ([parent] if parent else []) + [(path, label)]
    title = "Terminal | Le site personnel de Rufus" if home else label + " | Terminal"
    nav = []
    for url, name in NAV:
        state = ' aria-current="page"' if url == path else ' aria-current="location"' if parent and url == parent[0] else ""
        nav.append(f'<a href="{url}"{state}>{name}</a>')
    crumbs = "" if home else ('<nav class="crumbs" aria-label="Fil d’Ariane">' +
                               " &gt; ".join(link(*i) for i in trail[:-1]) + " &gt; " + e(label) + "</nav>")
    extra = ""
    if path == "/lab/":
        extra = '<link rel="stylesheet" href="/assets/lab.css">\n<script src="/assets/lab.js" defer></script>'
    return f"""<!doctype html>
<html lang="fr-CH">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#e9e9e9">
{metadata(path, title, description, trail, path not in ('/404.html', '/apps/'))}
<link rel="alternate" type="application/rss+xml" title="Terminal, actualités et journal" href="/rss.xml">
<link rel="alternate" type="application/rss+xml" title="Versions des logiciels" href="/logiciels.xml">
<link rel="icon" href="/favicon.ico" sizes="16x16">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<script src="/assets/theme.js"></script>
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/site.js" defer></script>
{extra}
</head>
<body>
<a class="skip" href="#contenu">Aller au contenu</a>
<div class="site" id="haut">
<header class="mast">
  <a class="brand" href="/"><img src="/assets/classic-computer.svg" alt="" width="64" height="60">
    <span>Terminal<small>Le site personnel de Rufus</small></span></a>
  <div class="utilities">
    <div>{'' if wide else '<a class="jump" href="#rubriques">Rubriques</a> '}<a href="/a-propos/">Webmaster</a> · <a href="/plan-du-site/">Plan du site</a> · <a href="/aide/">Aide</a> · <a href="/rss.xml" class="feed">RSS</a></div>
    <form action="/recherche/" role="search"><label for="portal-search">Recherche</label>
      <input type="search" id="portal-search" name="q" maxlength="100" size="17" required>
      <button type="submit">OK</button></form>
  </div>
</header>
<nav class="bar" aria-label="Navigation principale">{"".join(nav)}</nav>
{crumbs}
<div class="{'wide' if wide else 'columns'}">
  <main id="contenu" tabindex="-1">{body}</main>
{"" if wide else sidebar(path)}
</div>
<footer id="streams">
  <div class="footlinks"><a href="/technique/">Fiche technique</a> · <a href="/credits/">Crédits</a> · <a href="{SOURCE}/issues">Signaler un problème</a> · <a href="#haut">Haut de page</a></div>
  <div class="footline"><span>RufusTheDwarf · Terminal {e(SITE["version"])} · <a href="{SOURCE}/blob/main/LICENSE">Licence MIT</a></span>
    <label class="theme-control" hidden>Thème <select id="theme-select">
      <option value="auto">Classic</option><option value="dark">Night Forest</option><option value="light">Daylight Paper</option>
    </select></label>
    <div class="badges">{badge("terminal","/liens/#bouton","Bouton de Terminal")} {badge("source",SOURCE,"Code source sur GitHub")} {badge("rss","/rss.xml","Flux RSS 2.0")}</div>
  </div>
</footer>
</div>
</body>
</html>"""
