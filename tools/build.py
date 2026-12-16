"""Generate the static Terminal website. Python standard library only."""
from html import escape
import json
from pathlib import Path
import shutil
import re
import textwrap
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
PROJECTS = json.loads((ROOT / "src/projects.json").read_text(encoding="utf-8"))
BASE = SITE["siteUrl"].rstrip("/")
if urlparse(BASE).scheme != "https" or not urlparse(BASE).netloc or urlparse(BASE).path:
    raise ValueError("siteUrl must be an HTTPS origin without a path")
GITHUB = SITE["github"]
VERSION = SITE["version"]
BY_SLUG = {p["slug"]: p for p in PROJECTS}
APPS = [p for p in PROJECTS if p.get("section") == "apps"]
CATALOGUE = [p for p in PROJECTS if p.get("section") != "apps"]
CATEGORIES = {
    "infra": "Infrastructure", "security": "Sécurité & réseau",
    "dev": "Développement", "games": "Jeux & préservation", "guides": "Guides"
}
NAV = [("/", "Accueil"), ("/a-propos/", "À propos"), ("/projets/", "Projets"), ("/apps/", "Apps"),
       ("/jeux/", "Jeux"), ("/guides/", "Guides"), ("/journal/", "Journal"), ("/lab/", "Atelier")]
URLS = []


def e(value):
    return escape(str(value), quote=True)


def href(p):
    section = 'apps' if p.get('section') == 'apps' else 'projets'
    return f'/{section}/{p["slug"]}/'


def repo(p):
    return f'{GITHUB}/{p["repo"]}'


def format_html(content):
    """Wrap long prose and attributes without reformatting inline text or scripts."""
    lines = []
    in_script = False
    for line in content.splitlines():
        if "<script" in line and "</script>" not in line:
            in_script = True
        # Wrap simple paragraph and list-item text at spaces. HTML collapses this whitespace.
        match = re.fullmatch(r"(\s*)(<(?:p|li)(?: [^>]*)?>)([^<>]+)(</(?:p|li)>)", line)
        if not in_script and len(line) > 110 and match:
            indent, start, text, end = match.groups()
            lines.append(indent + start)
            lines.extend(textwrap.wrap(text, width=100, initial_indent=indent + "  ",
                                       subsequent_indent=indent + "  ", break_long_words=False,
                                       break_on_hyphens=False))
            lines.append(indent + end)
        else:
            lines.append(line)
        if "</script>" in line:
            in_script = False
    return "\n".join(lines)


def write(path, content):
    if path.suffix == ".html":
        content = format_html(content)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")


def jsonld(data):
    return json.dumps(data, ensure_ascii=False, indent=2).replace("<", "\\u003c")


def crumbs(items):
    parts = [f'<a href="{e(path)}">{e(label)}</a>' for path, label in items[:-1]]
    parts.append(f'<span aria-current="page">{e(items[-1][1])}</span>')
    return '<nav class="breadcrumb" aria-label="Fil d’Ariane">' + ' <span aria-hidden="true">›</span> '.join(parts) + '</nav>'


def breadcrumb_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": label, "item": BASE + path}
        for i, (path, label) in enumerate(items, 1)
    ]}


def lab_assets(path):
    if path != "/lab/":
        return ""
    return ('  <link rel="stylesheet" href="/assets/lab.css">\n'
            '  <script src="/assets/lab.js" defer></script>')


DOT = '<span class="cat-dot" aria-hidden="true"></span>'
FONT_PRELOADS = ('fraunces.woff2', 'plex-sans-400.woff2')

ICONS = {
    # Small hand-drawn style line icons, inherited colour, no external file.
    'journal': '<path d="M6 3.5h10.5a1.5 1.5 0 0 1 1.5 1.5v14a1.5 1.5 0 0 1-1.5 1.5H6z"/><path d="M6 3.5v17M9.5 8h5M9.5 11.5h5"/>',
    'games': '<path d="M7.5 8.5h9a4.5 4.5 0 0 1 4.3 5.8l-.9 3a2 2 0 0 1-3.4.8L14.8 16H9.2l-1.7 2.1a2 2 0 0 1-3.4-.8l-.9-3A4.5 4.5 0 0 1 7.5 8.5z"/><path d="M8 11v3M6.5 12.5h3M15.5 12h.01M17.5 13.5h.01"/>',
    'lab': '<rect x="3.5" y="4.5" width="17" height="13" rx="2"/><path d="M3.5 8h17M7 12l2 1.5L7 15M11.5 15H15M9 20.5h6"/>',
    'about': '<circle cx="12" cy="8.5" r="3.5"/><path d="M5 20c.8-3.6 3.6-5.5 7-5.5s6.2 1.9 7 5.5"/>',
    'github': '<path d="M9 19c-4 1.3-4-2-5.5-2.5M14.5 21v-3.2a2.8 2.8 0 0 0-.8-2.2c2.6-.3 5.3-1.3 5.3-5.8a4.5 4.5 0 0 0-1.2-3.1 4.2 4.2 0 0 0-.1-3.1s-1-.3-3.2 1.2a11 11 0 0 0-5.8 0C6.5 3.3 5.5 3.6 5.5 3.6a4.2 4.2 0 0 0-.1 3.1 4.5 4.5 0 0 0-1.2 3.1c0 4.5 2.7 5.5 5.3 5.8a2.8 2.8 0 0 0-.8 2.2V21"/>',
    'bug': '<path d="M8 9a4 4 0 0 1 8 0v5a4 4 0 0 1-8 0z"/><path d="M12 9v9M4 13h4M16 13h4M5 7.5l3 2M19 7.5l-3 2M5 19l3-2M19 19l-3-2"/>',
}


def icon(name, size=22):
    return (f'<svg class="icon" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[name]}</svg>')


def status_tone(status):
    """Group free-form statuses into three honest visual states."""
    s = status.lower()
    if re.search(r'cours|développement|préparation|évolution', s):
        return 'wip'
    if re.search(r'guide|documentation|modèle', s):
        return 'doc'
    return 'live'


def status_pill(status):
    return f'<span class="status status-{status_tone(status)}">{e(status)}</span>'


def layout(path, title, description, content, *, schema=None, index=True, nav_path=None):
    canonical = BASE + path
    active = nav_path if nav_path is not None else path
    nav = "\n".join(
        f'          <li><a href="{url}"' + (' aria-current="page"' if active == url else '') + f'>{label}</a></li>'
        for url, label in NAV
    )
    preloads = "\n".join(f'  <link rel="preload" href="/assets/fonts/{name}" as="font" type="font/woff2" crossorigin>' for name in FONT_PRELOADS)
    structured = '' if not schema else f'  <script type="application/ld+json">\n{jsonld({"@context": "https://schema.org", "@graph": schema})}\n  </script>\n'
    canonical_meta = f'  <link rel="canonical" href="{e(canonical)}">\n  <meta property="og:url" content="{e(canonical)}">\n' if index else ''
    return f'''<!doctype html>
<html lang="fr-CH">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#e9e9e9">
  <meta name="color-scheme" content="dark light">
  <meta name="author" content="{e(SITE['author'])}">
  <meta name="robots" content="{'index, follow, max-image-preview:large' if index else 'noindex, follow'}">
  <title>{e("/>Terminal" if path == "/" else title.replace(" | Rufus Terminal", " | />Terminal"))}</title>
  <meta name="description" content="{e(description)}">
{canonical_meta}  <meta property="og:type" content="website">
  <meta property="og:locale" content="fr_CH">
  <meta property="og:site_name" content="Terminal">
  <meta property="og:title" content="{e(title.replace("Rufus Terminal", "Terminal"))}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:image" content="{e(BASE)}/assets/social-card.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Terminal : portfolio informatique de RufusTheDwarf">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title.replace("Rufus Terminal", "Terminal"))}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{e(BASE)}/assets/social-card.png">
  <meta name="twitter:image:alt" content="Identité visuelle Terminal">
  <link rel="icon" href="/favicon.ico" sizes="48x48">
  <link rel="icon" href="/assets/classic-computer.svg" type="image/svg+xml" sizes="any">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
{preloads}
  <script src="/assets/theme.js"></script>
  <link rel="stylesheet" href="/assets/style.css">
  <script src="/assets/site.js" defer></script>
{lab_assets(path)}
{structured}</head>
<body class="{'home-page' if path == "/" else 'inner-page'}">
  <a class="skip" href="#contenu">Aller au contenu</a>
  <div class="ambient" aria-hidden="true">
    <div class="ambient-map"></div>
    <div class="ambient-grain"></div>
  </div>
  <header class="topbar">
    <div class="wrap">
      <a class="brand" href="/" aria-label="Terminal, accueil"><b>/&gt;</b>Terminal<span class="brand-cursor" aria-hidden="true">_</span></a>
      <nav class="mainnav" aria-label="Navigation principale">
        <ul>
{nav}
          <li><a class="nav-external" href="{e(GITHUB)}">GitHub</a></li>
        </ul>
      </nav>
      <div class="theme-control" hidden>
        <label class="visually-hidden" for="theme-select">Thème</label>
        <select id="theme-select" aria-label="Thème du site">
          <option value="auto">Classique</option>
          <option value="dark">Night Forest</option>
          <option value="light">Daylight Paper</option>
        </select>
        <button class="motion-toggle" type="button" id="motion-toggle" aria-pressed="false" hidden>Pause décor</button>
      </div>
    </div>
  </header>
  <main id="contenu" class="wrap">
{content}
  </main>
  <footer class="footer">
    <div class="wrap">
      <div class="footer-sign">
        <p class="footer-brand"><b>/&gt;</b>Terminal</p>
        <p>Fait main par Rufus. Du HTML statique, un peu de Python pour le générer, aucun framework.</p>
      </div>
      <ul class="footer-links">
        <li><a href="/journal/">Journal</a></li>
        <li><a href="/devlog/">Versions du site</a></li>
        <li><a href="{e(GITHUB)}/Rufus-Terminal">Code source</a></li>
        <li><a href="{e(GITHUB)}/Rufus-Terminal/issues">Signaler un problème</a></li>
        <li><a href="{e(GITHUB)}/Rufus-Terminal/blob/main/LICENSE">Licence</a></li>
      </ul>
      <p class="footer-meta">© 2026 RufusTheDwarf · v{e(VERSION)}</p>
    </div>
  </footer>
</body>
</html>'''


def emit(path, title, description, body, **kwargs):
    file = PUBLIC / (path.strip('/') + '/index.html' if path != '/' else 'index.html')
    write(file, layout(path, title, description, body, **kwargs))
    if kwargs.get('index', True):
        URLS.append(BASE + path)


def download_anchors(project, indent='          '):
    """Link only to explicitly curated assets in GitHub Releases."""
    links = []
    for asset in project.get("downloads", []):
        filename = asset["asset"]
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", filename) or filename in (".", ".."):
            raise ValueError(f"Invalid release asset: {filename}")
        tag = project.get("release", {}).get("tag")
        if tag and not re.fullmatch(r"[A-Za-z0-9_.-]+", tag):
            raise ValueError(f"Invalid release tag: {tag}")
        url = f"{repo(project)}/releases/download/{tag}/{filename}" if tag else f"{repo(project)}/releases/latest/download/{filename}"
        classes = "btn primary" if asset.get("primary") else "btn"
        links.append(f'{indent}<a class="{classes}" href="{e(url)}">{e(asset["label"])}</a>')
    return links


def download_links(project):
    links = download_anchors(project)
    if not links:
        return ""
    return '        <div class="actions">\n' + "\n".join(links) + "\n        </div>\n"


def card(p, level=3):
    """A catalogue row: name, what it is, where it stands."""
    return f'''      <article class="project cat-{e(p['category'])}" data-category="{e(p['category'])}">
        <div class="project-name">
          <h{level}><a href="{href(p)}">{e(p['name'])}</a></h{level}>
          <p class="project-category"><span class="cat-dot" aria-hidden="true"></span>{e(CATEGORIES[p['category']])}</p>
        </div>
        <div class="project-description">
          <p>{e(p['summary'])}</p>
          <p class="stack">{e(' · '.join(p['stack']))}</p>
        </div>
        <div class="project-meta">
          {status_pill(p['status'])}
          <a class="card-link" href="{e(repo(p))}" aria-label="Code source de {e(p['name'])} sur GitHub">Code source</a>
{download_links(p)}        </div>
      </article>'''


def grid(projects, level=3):
    return ('    <div class="project-grid">\n' + '\n'.join(card(p, level) for p in projects)
            + '\n    </div>')


def feature(p, level=3, large=False):
    """An editorial card used for highlights and related projects."""
    learning = f'\n        <p class="feature-learning"><span>Ce que j’y apprends</span>{e(p["learning"])}</p>' if large else ''
    return f'''      <article class="feature cat-{e(p['category'])}{' feature-large' if large else ''}">
        <div class="feature-top">
          <span class="cat-tag"><span class="cat-dot" aria-hidden="true"></span>{e(CATEGORIES[p['category']])}</span>
          {status_pill(p['status'])}
        </div>
        <h{level}><a href="{href(p)}">{e(p['name'])}</a></h{level}>
        <p class="feature-summary">{e(p['summary'])}</p>{learning}
        <p class="stack">{e(' · '.join(p['stack']))}</p>
      </article>'''


def features(projects, level=3, first_large=False):
    cards = [feature(p, level, first_large and i == 0) for i, p in enumerate(projects)]
    return '    <div class="feature-grid">\n' + '\n'.join(cards) + '\n    </div>'


def page_heading(items, kicker, title, description):
    note = f'\n      <p class="hand-note">{e(kicker)}</p>' if kicker else ''
    return f'''    {crumbs(items)}
    <header class="page-heading">{note}
      <h1>{e(title.replace("Rufus Terminal", "Terminal"))}</h1>
      <p class="lead">{e(description)}</p>
    </header>'''


PERSON = {
    "@type": "Person", "@id": BASE + "/a-propos/#rufus", "name": "RufusTheDwarf",
    "alternateName": "Rufus", "url": BASE + "/a-propos/", "sameAs": [GITHUB],
    "description": "Étudiant en informatique et développeur indépendant.",
    "knowsAbout": ["Infrastructure", "Linux", "Networking", "Cybersecurity", "Databases", "Software development", "Game development"]
}

SKILLS = [
    ("Infrastructure & DevOps", "Linux, Docker, Compose, K3s, Kubernetes, virtualisation, sauvegardes"),
    ("Réseau & sécurité", "TCP/IP, DNS, Nmap, iperf3, OpenSSH, pfSense, OPNsense, audit autorisé"),
    ("Développement", "Python, C#, .NET, TypeScript, JavaScript, Bash, PowerShell, HTML, CSS"),
    ("Bases de données", "SQL Server, MySQL, PostgreSQL, modélisation relationnelle, données synthétiques"),
    ("Création de jeux", "RPG éducatifs, tycoons, économie de jeu, progression, préservation Flash"),
    ("Open source & qualité", "Git, GitHub, documentation, automatisation, licences, commits signés"),
]



def release_url(p):
    return f"{repo(p)}/releases/tag/{p['release']['tag']}"


def software_table():
    """A compact directory of curated public releases, including a clearly labelled alpha."""
    rows = []
    for p in sorted((p for p in PROJECTS if p.get('release')), key=lambda p: p['release']['date'], reverse=True):
        r = p['release']
        primary = next((a for a in p.get('downloads', []) if a.get('primary')), None)
        link = (f'<a href="{e(repo(p))}/releases/download/{e(r["tag"])}/{e(primary["asset"])}">Télécharger</a>' if primary else f'<a href="{e(release_url(p))}">Release</a>')
        state = 'Alpha' if r.get('prerelease') else 'Publié'
        rows.append(f'<tr><td><a href="{href(p)}">{e(p["name"])}</a></td><td>{e(r["tag"])}</td><td>{e(r["platform"])}</td><td>{state}</td><td>{link}</td></tr>')
    return '<div class="classic-table-wrap" role="region" aria-label="Répertoire des téléchargements" tabindex="0"><table class="classic-table"><caption class="visually-hidden">Versions publiques et téléchargements</caption><thead><tr><th scope="col">Logiciel</th><th scope="col">Version</th><th scope="col">Plateforme</th><th scope="col">État</th><th scope="col">Accès</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'


def release_panel(p):
    r = p.get('release')
    if not r:
        return ''
    logo = f'<img src="/assets/{e(r["logo"])}" alt="{e(p["name"])}" loading="lazy">' if r.get('logo') else ''
    images = ''.join(f'<figure><img src="/assets/{e(s["file"])}" alt="{e(s["alt"])}" loading="lazy"><figcaption>{e(s["alt"])}</figcaption></figure>' for s in r.get('screenshots', []))
    doc = f' · <a href="{e(repo(p))}/blob/{e(r["tag"])}/{e(r["documentation"])}">Documentation</a>' if r.get('documentation') else ''
    return f'''    <section class="classic-panel classic-downloads">
      <h2>Version et téléchargements</h2>
      <div class="classic-panel-body">
        {logo}
        <p><strong>{e(r['tag'])}</strong> · <time datetime="{e(r['date'])}">{e(r['date'])}</time> · {e(r['platform'])} · {e(r['license'])}</p>
        <p><a href="{e(release_url(p))}">Notes de version officielles</a>{doc}</p>
        <div class="actions">
{chr(10).join(download_anchors(p))}
        </div>
        <p class="note">{e(p['limits'])}</p>
        {images}
      </div>
    </section>'''


def classic_intro():
    p = BY_SLUG['flash-archive']
    r = p['release']
    sidebar = (ROOT / 'src/classic-sidebar.html').read_text(encoding='utf-8')
    return f'''    <div class="classic-home" id="accueil">
      <div class="classic-main">
        <h1 id="hero-title">Terminal, le site personnel de Rufus</h1>
        <p>Étudiant en informatique et développeur indépendant. Logiciels, laboratoires, jeux, guides et notes de développement.</p>
        <section class="classic-panel">
          <h2>Dernières actualités</h2>
          <div class="classic-panel-body classic-release">
            <img src="/assets/flash-logo.svg" alt="" width="90" height="90">
            <div>
              <p class="classic-date"><time datetime="{e(r['date'])}">16 décembre 2026</time> / Publication</p>
              <h3><a href="{href(p)}">{e(p['name'])} {e(r['tag'])}</a></h3>
              <p>Première version Windows. 298 titres et 312 versions, Ruffle intégré.</p>
              <p><a class="btn primary" href="{href(p)}">Télécharger</a> <a href="{e(release_url(p))}">Notes de version</a></p>
            </div>
          </div>
        </section>
        <section class="classic-panel">
          <h2>Répertoire des logiciels</h2>
          <div class="classic-panel-body">{software_table()}<p><a href="/apps/">Toutes les applications</a> · <a href="/projets/">Catalogue complet</a></p></div>
        </section>
      </div>
{sidebar}
    </div>'''


def app_showcase(heading="h3"):
    """Featured application, with download links from the curated catalogue."""
    p = BY_SLUG['rux-netmap']
    return f'''      <article class="app-showcase">
        <figure class="app-visual">
          <img src="/assets/rux-diagram.svg" width="600" height="290" alt="Illustration schématique d’un inventaire IPv4, pas une capture de RUX" loading="lazy">
          <figcaption>Schéma d’illustration, données fictives.</figcaption>
        </figure>
        <div class="app-copy">
          <p class="app-platform">Windows x64 · v1.1.0 · {status_pill(p['status'])}</p>
          <{heading}><a href="{href(p)}">{e(p['name'])}</a></{heading}>
          <p class="lead">{e(p['summary'])}</p>
          <p class="app-why">Mon premier outil distribué en version téléchargeable : on lance un scan, on retrouve l’historique, on exporte.</p>
          <div class="chips"><span class="chip">Python</span><span class="chip">Qt</span><span class="chip">SQLite</span></div>
{download_links(p)}          <a class="text-link" href="{href(p)}">Lire la fiche complète</a>
        </div>
      </article>'''


def apps_page():
    items = [('/', 'Accueil'), ('/apps/', 'Applications')]
    body = page_heading(items, 'répertoire logiciel', 'Applications', 'Les logiciels et jeux que je publie en version téléchargeable. Les versions alpha restent indiquées séparément.')
    body += '\n    ' + software_table()
    emit('/apps/', 'Applications | Rufus Terminal', 'Répertoire des logiciels et jeux téléchargeables de Rufus : Flash Archive, RUX NetMap, Code Quest et Couteau Suisse.', body, schema=[breadcrumb_schema(items)])


def home():
    wip = [p for p in PROJECTS if status_tone(p['status']) == 'wip']
    now_items = '\n'.join(
        f'''          <li class="cat-{e(p['category'])}">
            <a href="{href(p)}"><strong>{e(p['name'])}</strong>{status_pill(p['status'])}</a>
            <p>{e(p['summary'])}</p>
          </li>''' for p in wip)
    featured = [p for p in CATALOGUE if p.get('featured')]
    skills = '\n'.join(
        f'''          <div class="bench-row">
            <h3>{e(name)}</h3>
            <ul>{''.join(f'<li>{e(t.strip())}</li>' for t in tools.split(','))}</ul>
          </div>''' for name, tools in SKILLS)
    body = f'''{classic_intro()}
    <section class="desk" aria-label="En ce moment et terminal">
      <div class="now" id="maintenant">
        <h2>En ce moment sur l’établi</h2>
        <p class="now-intro">Les projets pas encore finis. Je les mets en avant exprès : c’est là que j’apprends le plus.</p>
        <ul class="now-list">
{now_items}
        </ul>
      </div>
      <div class="terminal" aria-label="Terminal interactif">
        <div class="term-head" aria-hidden="true">
          <span class="dot"></span><span class="dot"></span><span class="dot"></span>
          <span class="term-label">guest@rufus — ~</span>
        </div>
        <div class="term-body">
          <p class="term-welcome" id="terminal-welcome">Pour ceux qui préfèrent le clavier.</p>
          <p class="accent">guest:~$ ls</p>
          <p class="directory-links"><a href="/projets/">projets/</a> <a href="/apps/">apps/</a> <a href="/jeux/">jeux/</a> <a href="/guides/">guides/</a> <a href="/journal/">journal/</a> <a href="/devlog/">devlog/</a> <a href="/lab/">atelier/</a></p>
          <p class="muted">Tape <strong class="accent">help</strong>, <strong class="accent">whoami</strong> ou <strong class="accent">fortune</strong>.</p>
          <div id="terminal-output" class="term-output" role="log" aria-label="Résultats du terminal" aria-live="polite"></div>
          <form class="command" id="terminal-form" autocomplete="off" hidden>
            <label for="terminal-input">guest:~$</label>
            <input id="terminal-input" name="command" placeholder="help" maxlength="100" spellcheck="false" autocapitalize="off" aria-label="Commande du terminal">
            <button type="submit" aria-label="Exécuter la commande">↵</button>
          </form>
          <noscript><p>Le terminal nécessite JavaScript. Toutes les pages restent accessibles par les liens.</p></noscript>
        </div>
      </div>
    </section>
    <section class="section" id="projets" aria-labelledby="projets-title">
      <div class="section-heading">
        <div>
          <h2 id="projets-title">Ce que je construis</h2>
          <p class="intro">Une sélection. Il y a {len(CATALOGUE)} projets et ressources au total, des labos aux guides.</p>
        </div>
        <a class="text-link" href="/projets/">Tout le catalogue</a>
      </div>
{features(featured, 3, first_large=True)}
    </section>
    <section class="section app-section" id="applications" aria-labelledby="apps-title">
      <div class="section-heading">
        <h2 id="apps-title">Applications et téléchargements</h2>
        <a class="text-link" href="/apps/">Toutes les applications</a>
      </div>
{software_table()}
    </section>
    <section class="section personal-index" aria-labelledby="personal-title">
      <div class="personal-intro">
        <h2 id="personal-title">Et à côté du code&nbsp;?</h2>
        <p>Ce site grandit avec moi. Les projets techniques y ont leur place, mais il y a aussi des jeux, des notes et un petit bureau à explorer.</p>
      </div>
      <div class="personal-links">
        <a href="/journal/">{icon('journal')}<strong>Journal</strong><small>Notes, découvertes, activités</small></a>
        <a href="/jeux/">{icon('games')}<strong>Jeux et univers</strong><small>Création et préservation</small></a>
        <a href="/lab/">{icon('lab')}<strong>Atelier</strong><small>Un bureau qui tourne dans ton navigateur</small></a>
        <a href="/a-propos/">{icon('about')}<strong>À propos</strong><small>Ma démarche, en quelques lignes</small></a>
      </div>
    </section>
    <section class="section interests" id="competences" aria-labelledby="interests-title">
      <div class="interests-copy" id="apropos">
        <h2 id="interests-title">Ce qui m’intéresse</h2>
        <p class="big-question">Comment deux machines se parlent. Pourquoi un service ne répond plus. Comment déployer sans tout casser.</p>
        <p>C’est ce qui se passe derrière l’interface qui m’attire. Je publie mes expériences sur GitHub, et je préfère documenter une limite plutôt que faire passer un projet pour terminé alors qu’il ne l’est pas.</p>
        <a class="text-link" href="/a-propos/">Ma démarche en détail</a>
      </div>
      <div class="bench" aria-label="Outils et technologies">
{skills}
      </div>
    </section>
    <section class="section contact" id="streams" aria-labelledby="contact-title">
      <h2 id="contact-title">On se parle&nbsp;?</h2>
      <p>Le plus simple, c’est GitHub : le code, les issues, les contributions. Une erreur sur le site, un lien cassé, une idée&nbsp;? Une issue suffit.</p>
      <div class="actions">
        <a class="btn primary" href="{GITHUB}">{icon('github', 18)} Mon profil GitHub</a>
        <a class="btn" href="{GITHUB}/Rufus-Terminal/issues">{icon('bug', 18)} Signaler un problème</a>
      </div>
    </section>'''
    emit('/', 'Terminal | Espace personnel de Rufus', 'Espace personnel de RufusTheDwarf : projets, jeux, journal, applications et atelier expérimental dans le navigateur.', body,
         schema=[{"@type": "WebSite", "@id": BASE + "/#website", "name": "Terminal", "url": BASE + "/", "inLanguage": "fr-CH", "publisher": {"@id": PERSON["@id"]}}, PERSON])


def catalogue():
    items = [('/', 'Accueil'), ('/projets/', 'Projets')]
    counts = {'all': len(CATALOGUE), **{k: sum(p['category'] == k for p in CATALOGUE) for k in CATEGORIES}}
    buttons = '\n'.join(
        f'          <button type="button" class="filter{"" if k == "all" else " cat-" + k}" data-filter="{k}" aria-pressed="{str(k == "all").lower()}">'
        f'{"" if k == "all" else DOT}{e(v)} <span class="filter-count">{counts[k]}</span></button>'
        for k, v in {'all': 'Tous', **CATEGORIES}.items())
    body = page_heading(items, 'tout est là', 'Projets', 'Mes labos, logiciels, jeux et guides. Le statut de chaque projet dit honnêtement où il en est : fini, en cours ou simple documentation.') + f'''
    <div class="controls" id="project-controls" hidden>
      <div class="search-group">
        <label for="project-search">Chercher un projet ou une techno</label>
        <input class="search" type="search" id="project-search" maxlength="100" placeholder="Docker, SSH, TypeScript…">
      </div>
      <div class="filters" role="group" aria-label="Filtrer les projets">
{buttons}
      </div>
    </div>
    <p class="result-count" id="result-count" role="status">{len(CATALOGUE)} projets et ressources</p>
    <p class="empty" id="empty" hidden>Rien trouvé. Essaie un autre mot, ou retire le filtre.</p>
{grid(CATALOGUE, 2)}'''
    emit('/projets/', 'Projets informatiques | Rufus Terminal', 'Explore les projets de RufusTheDwarf : laboratoires Linux, Docker et K3s, sécurité, logiciels, bases de données et jeux.', body, schema=[breadcrumb_schema(items)])


def project_pages():
    ordered = CATALOGUE + APPS
    for i, p in enumerate(PROJECTS):
        path = href(p)
        parent = '/apps/' if p.get('section') == 'apps' else '/projets/'
        parent_label = 'Applications' if parent == '/apps/' else 'Projets'
        items = [('/', 'Accueil'), (parent, parent_label), (path, p['name'])]
        bullets = '\n'.join(f'          <li>{e(text)}</li>' for text in p['details'])
        chips = '\n'.join(f'            <span class="chip">{e(t)}</span>' for t in p['stack'])
        actions = [f'          <a class="btn primary" href="{e(repo(p))}">{icon("github", 18)} Voir le code sur GitHub</a>'] + ([] if p.get('release') else download_anchors(p))
        if p.get('downloads'):
            actions[0] = actions[0].replace('btn primary', 'btn')
        pos = ordered.index(p)
        prev_p, next_p = ordered[pos - 1], ordered[(pos + 1) % len(ordered)]
        body = f'''    {crumbs(items)}
    <header class="page-heading project-hero cat-{e(p['category'])}">
      <p class="project-kicker"><span class="cat-tag"><span class="cat-dot" aria-hidden="true"></span>{e(CATEGORIES[p['category']])}</span>{status_pill(p['status'])}</p>
      <h1>{e(p['name'])}</h1>
      <p class="lead">{e(p['summary'])}</p>
      <div class="actions">
{chr(10).join(actions)}
      </div>
    </header>
{release_panel(p)}
    <article class="detail-layout">
      <div class="prose">
        <h2>Pourquoi ce projet</h2>
        <p>{e(p['context'])}</p>
        <h2>Ce qu’il y a dedans</h2>
        <ul class="checklist">
{bullets}
        </ul>
        <h2>Ce que j’y apprends</h2>
        <blockquote class="learning"><p>{e(p['learning'])}</p></blockquote>
        <h2>Où ça en est</h2>
        <p class="note">{e(p['limits'])}</p>
        <p class="repo-hint">La doc, les versions et la licence propres au projet sont dans <a href="{e(repo(p))}">le dépôt GitHub de {e(p['name'])}</a>.</p>
      </div>
      <aside class="sidebar" aria-label="Fiche technique">
        <h2>En bref</h2>
        <dl>
          <dt>Domaine</dt><dd>{e(CATEGORIES[p['category']])}</dd>
          <dt>Statut</dt><dd>{status_pill(p['status'])}</dd>
          <dt>Technologies</dt>
          <dd class="chips">
{chips}
          </dd>
          <dt>Source</dt><dd><a href="{e(repo(p))}">{e(p['repo'])}</a></dd>
        </dl>
        <a class="text-link back-link" href="{parent}">Retour {'aux applications' if parent == '/apps/' else 'au catalogue'}</a>
      </aside>
    </article>
    <nav class="pager" aria-label="Autres projets">
      <a class="pager-prev" href="{href(prev_p)}"><small>Précédent</small><span>{e(prev_p['name'])}</span></a>
      <a class="pager-next" href="{href(next_p)}"><small>Suivant</small><span>{e(next_p['name'])}</span></a>
    </nav>
    <section class="related">
      <h2>Dans la même veine</h2>
{features([BY_SLUG[s] for s in p['related']])}
    </section>'''
        emit(path, p['name'] + ' | Terminal', p['summary'], body, nav_path=parent, schema=[breadcrumb_schema(items), {"@type": "WebPage", "name": p['name'], "url": BASE + path, "description": p['summary'], "inLanguage": "fr-CH", "isPartOf": {"@id": BASE + "/#website"}}])


def collection(path, title, description, projects, extra='', note=''):
    items = [('/', 'Accueil'), (path, title)]
    body = page_heading(items, note, title, description) + '\n' + extra + '\n' + grid(projects, 2)
    emit(path, title + ' | Rufus Terminal', description, body, schema=[breadcrumb_schema(items)])


def about():
    path = '/a-propos/'
    items = [('/', 'Accueil'), (path, 'À propos')]
    body = page_heading(items, 'whoami, version longue', 'À propos de moi', 'Étudiant en informatique et développeur indépendant. Ce qui m’attire, ce sont les fondations : ce qui se passe sous l’interface.') + f'''
    <div class="about-layout">
      <div class="prose">
        <h2>Un espace qui évolue avec moi</h2>
        <p>Terminal, c’est mon coin du web. J’y rassemble mes projets, mes centres d’intérêt et mes découvertes. Et je veux pouvoir y parler de choses qui n’ont rien à voir avec le développement.</p>
        <p>Le <a href="/journal/">journal</a>, les <a href="/jeux/">jeux</a> et l’<a href="/lab/">atelier</a> sont trois bonnes portes d’entrée.</p>
        <h2>Comprendre ce qui se passe derrière l’interface</h2>
        <p>Je fais des expériences pratiques autour de Linux, des réseaux, de la virtualisation, des bases de données, de la cybersécurité et du développement. Ce qui m’intéresse surtout : comment les machines communiquent, comment fonctionnent les permissions, comment on déploie un service et comment les pièces d’un système coopèrent.</p>
        <p>Je développe aussi des applications et des jeux pour me frotter à des problèmes concrets : gestion des états, validation des entrées, persistance, tests, interfaces, progression.</p>
        <h2>Ma façon de travailler</h2>
        <ul class="checklist">
          <li>Lire la documentation et le code avant de toucher à une configuration.</li>
          <li>Comprendre comment une techno fonctionne, pas juste recopier des commandes.</li>
          <li>Construire des expériences reproductibles, et noter leurs limites.</li>
          <li>Partager ce que je fais, et l’améliorer petit à petit.</li>
        </ul>
        <h2>Open source, mais pas n’importe comment</h2>
        <p>J’aime rendre les connaissances compréhensibles et accessibles. Publier du code n’est qu’une partie du travail : la documentation, la licence, l’attribution et le respect des droits des autres comptent autant. Un dépôt public n’est pas automatiquement sous licence libre.</p>
        <p>Mes travaux de sécurité se font en laboratoire, ou sur des systèmes où l’analyse est autorisée. Et je sépare toujours ce que j’ai observé de ce qui reste à vérifier.</p>
        <h2>Où trouver mon travail</h2>
        <p>Mon <a href="{GITHUB}">profil GitHub</a> donne accès aux dépôts, à leur historique et à leur doc. Le <a href="/projets/">catalogue</a> les range par domaine et raconte leur contexte.</p>
      </div>
      <aside class="about-card" aria-label="En résumé">
        <p class="about-card-title">En résumé</p>
        <dl>
          <dt>Je suis</dt><dd>Étudiant en informatique</dd>
          <dt>J’aime</dt><dd>Réseau, systèmes, sécurité, jeux</dd>
          <dt>Je publie</dt><dd>{len(PROJECTS)} projets et ressources</dd>
          <dt>Langue du site</dt><dd>Français</dd>
        </dl>
        <a class="btn primary" href="{GITHUB}">{icon('github', 18)} GitHub</a>
      </aside>
    </div>'''
    emit(path, 'À propos de RufusTheDwarf | Rufus Terminal', 'Découvre le profil de RufusTheDwarf, étudiant en informatique et développeur indépendant : systèmes, sécurité, logiciel et open source.', body, schema=[breadcrumb_schema(items), {"@type": "ProfilePage", "url": BASE + path, "mainEntity": PERSON}])


DEVLOG = [
    ("v0.9.0-dev", "Terminal Classic (branche de travail)", ["Portail personnel blanc, navigation compacte, annuaire logiciel et fiches de téléchargement. Night Forest et Daylight Paper restent disponibles. Cette version n’est pas déployée."]),
    ("v0.8.0", "Une interface plus humaine", ["Nouvelle typographie (Fraunces, IBM Plex) hébergée localement, couleurs par domaine, statuts lisibles d’un coup d’œil et textes réécrits à la première personne. L’accueil met en avant les projets en cours, les fiches ont une navigation précédent / suivant. Les adresses et le contenu des projets ne changent pas."]),
    ("v0.7.0", "Espace personnel et atelier", ["Nouvelle ambiance de jour, accueil plus personnel et bureau expérimental avec fichiers temporaires, éditeur, shell virtuel et exécution de code dans le navigateur."]),
    ("v0.6.0", "Répertoire personnel", ["Catalogue en liste, accueil condensé, verre réservé au terminal, décor réduit à une seule animation et textes plus directs. Le contenu et les adresses des projets restent les mêmes."]),
    ("v0.5.0", "Terminal / Workstation", ["Nouvelle interface large, décor animé désactivable, surfaces vitrées, identité Terminal et espace Applications. RUX dispose de sa propre adresse et de liens de téléchargement."]),
    ("v0.4.1", "Catalogue et qualité", ["Ajout de RUX NetMap et SkyConnect-DB, téléchargement de RUX depuis GitHub Releases, contrôle des dépôts publics et restauration des outils de qualité et de formatage."]),
    ("v0.4.0", "Retro Glass / Sage Day", ["Deux thèmes inspirés des terminaux rétro : forêt et verre fumé en mode sombre, crème et vert sauge en mode clair. Le thème suit les préférences système ou un choix manuel mémorisé localement."]),
    ("v0.3.0", "Architecture statique multipage", ["Les fiches de projets, le catalogue, le profil et les ressources deviennent des pages HTML individuelles, générées à partir d’un catalogue JSON et d’un modèle partagé. Métadonnées, liens canoniques, sitemap, fil d’Ariane, page 404 et contrôles automatiques arrivent avec."]),
    ("v0.2.0", "Catalogue de projets", ["Les seize projets et ressources sont regroupés sur une page unique, avec recherche, filtres, terminal interactif et domaines techniques."]),
    ("v0.1.0", "Première interface", ["Le tout premier prototype : identité sombre et verte, premières cartes de projets et navigation inspirée d’un terminal."]),
]


def devlog():
    path = '/devlog/'
    items = [('/', 'Accueil'), (path, 'DevLog')]
    entries = '\n'.join(
        f'''      <li class="{'current' if i == 0 else ''}">
        <p class="version">{e(v)}</p>
        <h2>{e(t)}</h2>
{chr(10).join(f'        <p>{e(x)}</p>' for x in paras)}
      </li>''' for i, (v, t, paras) in enumerate(DEVLOG))
    body = page_heading(items, 'git log, en plus lisible', 'Journal de développement', 'Comment ce site a évolué, version après version. Les vrais détails sont dans l’historique Git.') + f'''
    <ol class="timeline">
{entries}
    </ol>
    <div class="prose devlog-foot">
      <p>Les commits et les issues sur <a href="{GITHUB}">GitHub</a> restent la référence pour suivre les changements réels de chaque dépôt. Les pages du site en sont des résumés relus à la main.</p>
      <p><a href="{GITHUB}/Rufus-Terminal/commits/main/">Historique du portfolio</a> · <a href="/projets/">Catalogue des projets</a></p>
    </div>'''
    emit(path, 'Journal de développement | Rufus Terminal', 'Suivre les versions de Terminal, son architecture web et les évolutions de mes projets informatiques.', body, schema=[breadcrumb_schema(items)])


def journal():
    path = "/journal/"
    items = [("/", "Accueil"), (path, "Journal")]
    entries = json.loads((ROOT / "src/journal.json").read_text(encoding="utf-8"))
    body = page_heading(items, "carnet ouvert", "Journal", "Mes notes, mes activités et mes découvertes, y compris en dehors de l’informatique.")
    for entry in entries:
        paragraphs = "\n".join(f"      <p>{e(text)}</p>" for text in entry["paragraphs"])
        body += f'''\n    <article class="prose journal-entry">
      <p class="journal-cat">{e(entry['category'])}</p>
      <h2>{e(entry['title'])}</h2>
{paragraphs}
    </article>'''
    body += '\n    <p class="journal-more">D’autres notes arrivent. En attendant, l’<a href="/devlog/">historique technique du site</a> est à jour.</p>'
    emit(path, "Journal personnel | Terminal", "Notes personnelles, activités et découvertes de RufusTheDwarf, avec un espace distinct du journal technique.", body, schema=[breadcrumb_schema(items)])


def lab():
    path = "/lab/"
    items = [("/", "Accueil"), (path, "Atelier")]
    body = (ROOT / "src/lab.html").read_text(encoding="utf-8")
    emit(path, "Atelier virtuel | Terminal", "Bureau expérimental avec fichiers temporaires, éditeur de texte, JavaScript et Python dans le navigateur.", body, schema=[breadcrumb_schema(items)])


def main():
    assert len(BY_SLUG) == len(PROJECTS), 'Duplicate slugs'
    for p in PROJECTS:
        assert all(s in BY_SLUG and s != p['slug'] for s in p['related']), p['slug']
    PUBLIC.mkdir(exist_ok=True)
    (PUBLIC / 'assets').mkdir(exist_ok=True)
    # Update generated pages in place. The checker detects obsolete project pages;
    # remove them explicitly when deleting an entry from the catalogue.
    for name in ('style.css', 'site.js', 'theme.js', 'forest-terminal.svg', 'day-terminal.svg', 'ambient-map.svg', 'rux-diagram.svg', 'lab.css', 'lab.js', 'classic-computer.svg', 'flash-header.svg', 'flash-logo.svg', 'flash-launcher.png', 'flash-setup.png'):
        shutil.copyfile(ROOT / 'src' / name, PUBLIC / 'assets' / name)
    # Self-hosted fonts (SIL OFL): the CSP only allows font-src 'self'.
    (PUBLIC / 'assets/fonts').mkdir(exist_ok=True)
    for font in (ROOT / 'src/fonts').iterdir():
        shutil.copyfile(font, PUBLIC / 'assets/fonts' / font.name)
    home()
    catalogue()
    apps_page()
    # Remove the obsolete generated project page after moving RUX to /apps/.
    old_rux = PUBLIC / 'projets/rux-netmap/index.html'
    if old_rux.exists():
        old_rux.unlink()
    write(PUBLIC / '_redirects', '/projets/rux-netmap/ /apps/rux-netmap/ 301\n/projets/rux-netmap /apps/rux-netmap/ 301\n/projets/rux-netmap/index.html /apps/rux-netmap/ 301')
    project_pages()
    about()
    lab()
    journal()
    collection('/jeux/', 'Jeux et prototypes', 'Création de jeux, RPG éducatifs, tycoons et préservation numérique : mes projets et expériences autour du jeu.', [p for p in PROJECTS if p['category'] == 'games'] + [BY_SLUG['roblox-tycoon-blueprint']], note='mon côté joueur')
    collection('/guides/', 'Guides et ressources techniques', 'Documentation pratique sur Git, SSH, l’hébergement de serveurs Minecraft et la conception de tycoons Roblox.', [p for p in PROJECTS if p['category'] == 'guides'] + [BY_SLUG['verified-by-default']], note='ce que j’aurais aimé trouver')
    devlog()
    write(PUBLIC / '404.html', layout('/404.html', 'Page introuvable | Rufus Terminal', 'Cette page n’existe pas ou a été déplacée.', '''    <header class="page-heading lost">
      <p class="lost-code" aria-hidden="true">404</p>
      <p class="hand-note">oups.</p>
      <h1>Cette page s’est perdue dans la forêt.</h1>
      <p class="lead">L’adresse ne mène nulle part. Elle a peut-être été déplacée, ou elle n’a jamais existé.</p>
      <p class="lost-shell"><span>guest:~$ cd ./cette-page</span><span>cd: aucun fichier ou dossier de ce nom</span></p>
      <div class="actions"><a class="btn primary" href="/">Retour à l’accueil</a><a class="btn" href="/projets/">Explorer les projets</a></div>
    </header>''', index=False))
    namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', namespace)
    root = ET.Element(f'{{{namespace}}}urlset')
    for url in URLS:
        entry = ET.SubElement(root, f'{{{namespace}}}url')
        ET.SubElement(entry, f'{{{namespace}}}loc').text = url
    ET.indent(root, space='  ')
    write(PUBLIC / 'sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding='unicode'))
    write(PUBLIC / 'robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml')
    print(f'Generated {len(URLS)} indexable pages and one 404 page.')


if __name__ == '__main__':
    main()
