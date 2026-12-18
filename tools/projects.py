"""Catalogue, individual project documents and the download centre."""
from catalogue import BY_SLUG, CATEGORIES, PROJECTS, SOFTWARE, asset, e, href, latest, repo, swiss
from layout import icon, link
from publish import page


def project_link(p):
    return link(href(p), p["name"])


def size(value):
    for divisor, unit in [(1_000_000, "Mo"), (1_000, "ko")]:
        if value >= divisor:
            return f"{value / divisor:.2f}".replace(".", ",") + " " + unit
    return str(value) + " o"


def table(label, headings, rows):
    head = "".join(f'<th scope="col">{e(col)}</th>' for col in headings)
    return f"""<div class="scroll" tabindex="0" role="region" aria-label="{e(label)}">
<table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>"""


def software_table(compact=False):
    rows = []
    columns = ["Logiciel", "Version", "Parution", "Fichier"]
    if not compact:
        columns[3:3] = ["Système", "Licence"]
    for p in SOFTWARE:
        r = p["release"]
        if p.get("archived"):
            continue
        d = next(d for d in p["downloads"] if d.get("primary"))
        extra = "" if compact else f'<td>{e(r["platform"])}</td><td>{e(r["license"])}</td>'
        filetype = d["asset"].split(".")[-1].upper()
        download = f'{filetype} ({size(d["size"])})'
        rows.append(f"""<tr><th scope="row">{project_link(p)}</th><td>{e(r['tag'])}</td>
<td>{swiss(latest(p))}</td>{extra}<td><a href="{asset(p,d['asset'])}" aria-label="{e(d['asset'])}, {download}">{icon("download")}{download}</a></td></tr>""")
    return table("Versions proposées au téléchargement", columns, rows)


def downloads():
    page("/telechargements/", "Téléchargements", "Fichiers Windows, archives et versions publiées par RufusTheDwarf sur GitHub.",
         f"""<h1>Téléchargements</h1>
<p>Le nom ouvre la fiche du logiciel. Le lien EXE ou ZIP télécharge directement le fichier de la version indiquée sur GitHub.</p>
{software_table()}
<p>{icon("info")} Les autres éditions, les empreintes SHA-256 et les notes d’installation figurent sur chaque fiche.
Une version alpha est une version de travail.</p>
<h2>Avant de lancer un programme</h2>
<ul><li><a href="/guides/verifier-un-fichier/">Contrôler le fichier reçu sous Windows</a></li>
<li><a href="/aide/#licences">Lire les conditions d’utilisation</a></li></ul>
<h2>Suivre les versions</h2>
<p><a href="/logiciels.xml">Flux RSS des logiciels</a> · <a href="/archives/">Anciennes versions</a> · <a href="/projets/">Projets sans installateur et code source</a></p>""")
    # Retain a useful, locally browsable legacy address, outside the sitemap.
    links = ""
    for p in SOFTWARE:
        primary = next(d for d in p["downloads"] if d.get("primary"))
        file = link(asset(p, primary["asset"]), primary["asset"])
        links += f'<dt>{project_link(p)}</dt><dd>{e(p["summary"])}<br>{icon("download")}{file}</dd>'
    page("/apps/", "Applications", "Répertoire des applications par usage et accès aux fiches techniques.",
         f"""<h1>Applications</h1><p>Pour choisir un fichier par système ou version, consultez le
<a href="/telechargements/">centre de téléchargement</a>.</p><dl>{links}</dl>""")


def flash():
    p = BY_SLUG["flash-archive"]
    docs = repo(p) + "/blob/" + p["release"]["tag"] + "/"
    return f"""<h2>Installer et jouer</h2>
<ol><li>Après vérification, ouvrez l’installateur pour votre compte Windows ou extrayez le ZIP entier dans un nouveau dossier. Dans ce dernier cas, ouvrez <code>FlashArchive.exe</code> dans ce dossier.</li>
<li>Connectez-vous à Internet pour la première synchronisation. Dans <b>Settings</b>, choisissez <b>Français</b> puis redémarrez le lanceur.</li>
<li>Dans <b>Disponibles</b>, choisissez un jeu que vous avez le droit d’utiliser puis <b>Télécharger</b>. Retrouvez-le dans <b>Installés</b> et choisissez <b>Jouer</b>. La touche F5 actualise la liste.</li></ol>
<h2>Où sont les sauvegardes ?</h2>
<p>Les deux éditions utilisent <code>%LOCALAPPDATA%\\FlashArchive</code> sur le même compte Windows.
Fermez le jeu, puis ouvrez <b>Bibliothèque → Progression sauvegardée</b> pour exporter ou restaurer une sauvegarde ZIP.</p>
<p>{link(docs+'docs/SAVES.md','Gestion des sauvegardes')} · {link(docs+'docs/CATALOG_SYNC.md','Sources du catalogue')} · {link(docs+'THIRD_PARTY_NOTICES.md','Droits des tiers')}</p>"""


def software(p):
    r = p["release"]
    base = repo(p)
    tag = r["tag"]
    rows, sums = [], []
    for d in p["downloads"]:
        name = d["asset"]
        rows.append(f"""<tr><th scope="row">{e(d["label"])}</th>
<td><a href="{asset(p,name)}">{icon("download")}{name}</a></td><td>{size(d["size"])}</td></tr>""")
        sums.append(f'<dt>{name}</dt><dd><code>{d["sha256"]}</code></dd>')
    manual = link(f'{base}/blob/{tag}/{r["documentation"]}', "Documentation") if r.get("documentation") else link(base + "/tree/" + tag, "Sources de la version")
    pictures = "".join(f"""<figure><a href="/assets/{i['file']}"><img src="/assets/{i['file']}" loading="lazy" alt="{e(i['alt'])}"></a>
<figcaption>{e(i['alt'])}</figcaption></figure>""" for i in r.get("screenshots", []))
    if pictures:
        pictures = f'<h2>Captures à agrandir</h2><div class="shots">{pictures}</div>'
    pict = '<img class="program" src="/assets/flash-logo.svg" width="48" height="48" alt="">' if p["slug"] == "flash-archive" else ""
    signature = r.get("signature", "Signature Authenticode non vérifiée." if any(
        d["asset"].endswith(".exe") for d in p["downloads"]) else "")
    warning = f'<p>{icon("warning")} {e(signature)}</p>' if signature else ""
    langs = " · " + e(r["languages"]) if "languages" in r else ""
    return f"""{pict}<h1 id="{p['slug']}-{tag}">{e(p['name'])} <small>{tag}</small></h1>
<p class="meta">{swiss(r["published"])} · {e(r["platform"])}{langs} · {e(r["license"])} · {e(p["status"])}</p>
<p>{e(p["summary"])}</p>
{table("Fichiers publiés", ["Édition", "Télécharger sur GitHub", "Taille"], rows)}
{warning}
<details><summary>Empreintes SHA-256 publiées par GitHub</summary><dl class="hashes">{"".join(sums)}</dl></details>
<p><a href="/guides/verifier-un-fichier/">Vérifier un fichier</a> · {manual} · {link(base+"/releases/tag/"+tag, "Notes de version")} · {link(base+"/releases","Historique")}</p>
<h2>Fonctionnalités</h2><p>{e(p["context"])}</p>{bullets(p)}
{flash() if p["slug"] == "flash-archive" else "<h2>Installation</h2><p>" + e(r["install"]) + "</p>"}
{pictures}"""


def bullets(p):
    return "<ul>" + "".join(f"<li>{e(item)}</li>" for item in p["details"]) + "</ul>"


def catalogue():
    options = "".join(f'<button type="button" data-filter="{key}">{title}</button>'
                      for key, title in {"all": "Tous", **CATEGORIES}.items())
    rows = []
    for p in PROJECTS:
        topic = p.get("topic", "")
        keywords = e(" ".join(p["stack"]) + " " + CATEGORIES.get(topic, ""))
        rows.append(f"""<tr class="project" data-category="{p['category']}" data-topic="{topic}" data-terms="{keywords}">
<th scope="row">{project_link(p)}<small>{e(p['summary'])}</small></th>
<td>{CATEGORIES[p['category']]}</td><td>{e(p['status'])}</td></tr>""")
    page("/projets/", "Projets", "Catalogue par sujet, langage et état d’avancement des projets de Rufus.",
         f"""<h1>Projets</h1><div id="project-controls" hidden>
<label for="project-search">Filtrer la liste</label> <input id="project-search" type="search" maxlength="100">
<span id="result-count" role="status"></span><div class="filters">{options}</div></div>
<p hidden id="empty">Aucun résultat. Essayez un autre mot ou choisissez « Tous ».</p>
{table("Catalogue complet", ["Projet", "Domaine", "État"], rows)}""")
    for idx, p in enumerate(PROJECTS):
        slug = p["slug"]
        parent = ("/projets/", "Projets")
        kind = CATEGORIES[p["category"]]
        if p.get("release"):
            parent, kind = ("/telechargements/", "Téléchargements"), "Logiciel"
            body = software(p)
        else:
            body = f"""<h1>{e(p['name'])}</h1>
<p class="meta">{kind} · {e(p["status"])} · {e(", ".join(p["stack"]))}</p>
<p>{e(p["summary"])}</p>
<p>{icon("external")} {link(repo(p), "Consulter le dépôt et sa documentation")}</p>
<h2>Contexte</h2><p>{e(p["context"])}</p>
<h2>Contenu du projet</h2>{bullets(p)}"""
        related = " · ".join(project_link(BY_SLUG[s]) for s in p["related"])
        prev = PROJECTS[idx - 1]
        nxt = PROJECTS[(idx + 1) % len(PROJECTS)]
        body += f"""<h2>Limites</h2><p>{e(p['limits'])}</p>
<h2>Ce que j’apprends</h2><p>{e(p['learning'])}</p>
<p class="meta">Dernière mise à jour relevée sur GitHub le {swiss(p["pushed"])} · {link(repo(p),p['repo'])}</p>
<h2>À voir aussi</h2><p>{related}</p>
<nav class="pager" aria-label="Fiches du catalogue">{link(href(prev),"‹ "+prev["name"])} {link(href(nxt),nxt["name"]+" ›")}</nav>"""
        page(href(p), p["name"], p["summary"], body, parent, kind=kind,
             keywords=" ".join([kind, p["repo"], p["status"], *p["stack"], CATEGORIES.get(p.get("topic"), ""),
                                p.get("release", {}).get("tag", ""), *[d["asset"] for d in p.get("downloads", [])]]))
