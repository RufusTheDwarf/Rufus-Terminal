"""Editorial sections and collections. Only literal templates contain HTML."""
from catalogue import (BASE, BY_SLUG, DIRECTORY, GITHUB, JOURNAL, LOG, PROJECTS, SITE, SOURCE,
                       e, events, href, repo, swiss)
from layout import badge, icon, link
from projects import project_link, software_table
from publish import add_entry, page, pages


def group(keys):
    return "<dl>" + "".join(f'<dt>{project_link(p)} <small>{e(p["status"])}</small></dt>'
                            f'<dd>{e(p["summary"])}</dd>' for p in (BY_SLUG[k] for k in keys)) + "</dl>"


def home():
    headlines = []
    for day, kind, label, url, text in events():
        if kind == "Journal" or url.startswith("/archives/"):
            continue
        summary = f"<p>{e(text)}</p>" if not headlines else ""
        picture = ""
        if summary and url.startswith("/projets/flash-archive/"):
            picture = '<img width="40" height="40" src="/assets/flash-logo.svg" alt="">'
        headlines.append(f'<li>{picture}<time datetime="{day}">{swiss(day)}</time> {link(url, label)}{summary}</li>')
    recent = sorted((p for p in PROJECTS if not p.get("archived") and "release" not in p), key=lambda p: p["pushed"], reverse=True)
    changes = "".join(f'<li>{project_link(p)}<br><small>{swiss(p["pushed"])} · {e(p["status"])}</small></li>'
                      for p in recent[:4])
    notes = "".join(f'<li>{link("/journal/#"+n["id"], n["title"])}</li>' for n in JOURNAL[:3])
    current = "".join(f'<li><strong>{project_link(p)}</strong> · <span class="status">{e(p["status"])}</span></li>'
                      for p in recent if p["status"] in ("En cours", "En développement", "Jeu web en évolution"))
    page("/", "Accueil", "Le site personnel de Rufus. Logiciels à télécharger, projets, notes et expériences en informatique.",
         f"""<div id="accueil" class="home">
<div class="news">
<h1 id="hero-title">Bienvenue sur Terminal</h1>
<p id="apropos">Je m’appelle Rufus. J’étudie l’informatique et je développe des logiciels et des jeux.
Ici, je rassemble mes programmes, mes essais en réseau et les <a href="/guides/">guides</a> que j’écris au fil de mes projets.</p>
<h2>Dernières nouvelles</h2>
<ul class="dates">{"".join(headlines[:4])}</ul>
<p class="more"><a href="/actualites/">Toutes les actualités</a> · <a href="/rss.xml">Flux RSS</a></p>
<h2 id="applications">Logiciels à télécharger</h2>
{software_table(True)}
<p class="more"><a href="/telechargements/">Centre de téléchargement</a></p>
<h2 id="competences">À lire</h2>
<ul class="reading">
<li><a href="/guides/verifier-un-fichier/">Vérifier un téléchargement sous Windows</a><br>Comparer l’empreinte du fichier reçu à celle de la version publiée.</li>
<li><a href="/laboratoires/">Du réseau Docker au cloud privé</a><br>Les montages, les logiciels utilisés et ce qui reste à tester.</li>
<li><a href="/ressources/#http">Que signifie ce code HTTP ?</a> Les définitions de la RFC 9110.</li></ul>
<h2 id="maintenant">Projets en cours</h2><ul class="now-list">{current}</ul>
<section id="terminal"><h2>Terminal interactif</h2>
<div class="term-body">
<p id="terminal-welcome">Tapez help pour afficher les commandes de navigation.</p>
<div id="terminal-output" role="log" aria-label="Résultats du terminal" aria-live="polite"></div>
<form id="terminal-form" autocomplete="off" hidden><label for="terminal-input">guest:~$</label>
<input id="terminal-input" name="command" maxlength="100" spellcheck="false" autocapitalize="off" aria-label="Commande du terminal"></form>
<noscript>Les commandes nécessitent JavaScript. Le <a href="/plan-du-site/">plan du site</a> donne accès aux mêmes rubriques.</noscript></div>
<p class="meta">Pour manipuler des fichiers temporaires, ouvrez l’<a href="/lab/">atelier</a>.</p></section>
</div>
<aside class="side" aria-label="En bref">
<section><h2>Journal</h2><ul>{notes}</ul><a href="/journal/">Lire le journal</a></section>
<section id="projets"><h2>Dépôts mis à jour</h2><ul class="updates">{changes}</ul><a href="/projets/">Catalogue des projets</a></section>
<section><h2>Coin des jeux</h2><p>{icon("game")}<a href="/projets/code-quest/">Code Quest</a><br>Un jeu de rôle sous Windows où les questions d’informatique remplacent les coups d’épée.</p><a href="/jeux/">Tous les jeux</a></section>
<section><h2>Sur le site</h2><p>Dernière modification annoncée le {swiss(LOG[0]['date'])}.</p>
<a href="/devlog/">Historique</a> · <a href="/technique/">Technique</a></section>
</aside></div>""")


def history():
    news = []
    year = None
    for when, kind, label, url, text in events():
        if when[:4] != year:
            year = when[:4]
            news.append(f'<h2 id="an-{year}">{year}</h2>')
        topic = "news-" + url.split("#")[1]
        note = next((n for n in JOURNAL if n.get("project") and
                     label == n["title"] and n["date"] == when[:10]), None)
        more = link("/journal/#" + note["id"], "Lire l’annonce dans le journal") if note else ""
        news.append(f"""<article id="{topic}"><small><time datetime="{when}">{swiss(when)}</time> · {kind}</small>
<h3>{link(url,label)}</h3><p>{e(text)} {more}</p></article>""")
        add_entry("/actualites/#"+topic, label, text, "Actualités")
    page("/actualites/", "Actualités", "Annonces datées des publications de Rufus, des articles du journal et des changements du site.",
         '<h1>Actualités</h1><p>Suivre les <a href="/rss.xml">nouvelles du site</a> ou uniquement les <a href="/logiciels.xml">versions des logiciels</a> par RSS.</p>' + "".join(news))
    journal = []
    for n in JOURNAL:
        words = "".join(f"<p>{e(x)}</p>" for x in n["paragraphs"])
        related = project_link(BY_SLUG[n["project"]]) if "project" in n else ""
        journal.append(f"""<article id="{n["id"]}"><h2>{e(n["title"])}</h2>
<small>{e(n["category"])} · <time datetime="{n["date"]}">{swiss(n["date"])}</time></small>{words}{related}</article>""")
        add_entry("/journal/#"+n["id"], n["title"], " ".join(n["paragraphs"]), "Journal")
    page("/journal/", "Journal", "Notes personnelles de Rufus sur le site, ses activités et ses publications.",
         '<div class="diary"><h1>Journal de Rufus</h1>' + "".join(journal) +
         '<p><a href="/devlog/">Historique technique de Terminal</a></p></div>')
    log, archives = [], []
    for item in LOG:
        v = item["version"]
        label = v + " · " + item["title"]
        stamp = f'<small>Ajout au dépôt le {swiss(item["date"])}</small>' if "date" in item else ""
        log.append(f'<h2 id="{v}">{e(label)}</h2>{stamp}<p>{e(item["text"])}</p>')
        add_entry("/devlog/#"+v, label, item["text"], "Historique")
        if item is not LOG[0]:
            archives.append(f'<li>{link("/devlog/#"+v,label)}</li>')
    page("/devlog/", "Historique du site", "L’évolution de Terminal depuis sa première page, version après version.",
         '<h1>Historique du site</h1>' + "".join(log))
    old = []
    for p in PROJECTS:
        for row in p.get("previous", []):
            tag = row["tag"]
            key = p["slug"] + "-" + tag
            name = p["name"] + " " + tag
            old.append(f"""<li id="{key}">{swiss(row['published'])} · {link(repo(p)+'/releases/tag/'+tag, name)}
({e(', '.join(row['assets']))}) · Fiche actuelle · {project_link(p)}</li>""")
            add_entry("/archives/#"+key, name, "Ancienne version " + " ".join(row["assets"]), "Archives")
    archived = [p["slug"] for p in PROJECTS if p.get("archived")]
    page("/archives/", "Archives", "Anciennes versions encore proposées par leurs auteurs et notes historiques de Terminal.",
         '<h1>Archives</h1><h2>Anciennes versions sur GitHub</h2><ul>' + "".join(old) + "</ul>" +
         ("<h2>Projets archivés</h2>" + group(archived) if archived else "") +
         '<h2>Historique de Terminal</h2><p>Les notes de développement décrivent les versions précédentes.</p><ul class="index">' +
         "".join(archives) + '</ul><a href="/telechargements/">Voir les fichiers actuels</a>')


def collections():
    page("/laboratoires/", "Laboratoires", "Travaux pratiques, documentation et projets de virtualisation, de réseau et de cloud privé.",
         f"""<h1>Laboratoires</h1><p>Les fiches précisent la configuration et les limites de chaque expérience.
L’<a href="/lab/">atelier dans le navigateur</a> est un espace séparé pour essayer des commandes.</p>
<h2>Montage opérationnel</h2>{group(["docker-network-toolkit"])}
<h2>En cours</h2>{group(["cloud-project-k3s"])}
<h2>Documentation et modèles</h2>{group(["openssh-security-lab","minecraft-server-template"])}
<h2>En préparation</h2>{group(["vagrant-learning","netrecon-lab"])}
<p>Pour aller plus loin, voir les <a href="/ressources/#systemes">références Docker, K3s et Linux</a>.</p>""")
    page("/jeux/", "Jeux", "Jeux Windows et web, documents de conception et préservation de jeux Flash.",
         f"""<h1>Jeux et prototypes</h1><h2>Créations</h2>{group(["code-quest","parfum-empire"])}
<h2>Préservation numérique</h2>{group(["flash-archive"])}
<h2>Conception de jeux</h2>{group(["roblox-tycoon-blueprint"])}""")
    for route, label, description in [
        ("ressources", "Ressources", "Manuels de référence, outils et protocoles utilisés dans les projets."),
        ("liens", "Liens", "Sites personnels, archives du Web et projets libres à parcourir.")]:
        body = f"<h1>{label}</h1>"
        for key, title, rows in DIRECTORY[route]:
            body += f'<h2 id="{key}">{e(title)}</h2><dl>'
            for slug, name, url, text in rows:
                body += f'<dt id="{slug}">{link(url,name)} {icon("external")}</dt><dd>{e(text)}</dd>'
                add_entry(f"/{route}/#{slug}", name, text, label)
            body += "</dl>"
        if route == "liens":
            button = '<a href="' + BASE + '/"><img src="terminal.png" width="88" height="31" alt="Terminal, le site de Rufus"></a>'
            body += f"""<h2 id="bouton">Un lien vers Terminal</h2>{badge("terminal","/assets/button-terminal.png","Ouvrir le bouton Terminal")}
<p>Enregistrez ce bouton sous <code>terminal.png</code> à côté de votre page, puis copiez ce lien dans son HTML.</p><pre>{e(button)}</pre>"""
        page("/"+route+"/", label, description, body)


def guides():
    page("/guides/", "Guides", "Index des guides de Rufus sur Windows, Git, Android, les serveurs et les jeux.",
         f"""<h1>Guides</h1>
<p><a href="#windows">Windows et Git</a> · <a href="#android">Android</a> · <a href="#autres">Serveurs, jeux et notes</a></p>
<h2 id="windows">Windows et Git</h2>
<p><a href="/guides/verifier-un-fichier/">Calculer et comparer une empreinte SHA-256</a></p>
{group(["git-signed-commits-windows","verified-by-default"])}
<h2 id="android">Android</h2>{group(["outside-the-store","unknown-sources","google-detox","first-apk"])}
<h2 id="autres">Serveurs, jeux et notes</h2>{group(["minecraft-server","roblox-tycoon-blueprint","obsidian-ai-setup"])}""")
    page("/guides/verifier-un-fichier/", "Vérifier un fichier sous Windows",
         "Contrôler l’empreinte SHA-256 d’un téléchargement avec PowerShell, exemple de Flash Archive.",
         r"""<h1>Vérifier un fichier sous Windows</h1>
<p>Une empreinte SHA-256 permet de comparer le fichier reçu à celui que l’éditeur a publié. Il faut disposer de la valeur attendue pour le même fichier et la même version.</p>
<strong>Sommaire</strong><ol><li><a href="#source">Trouver la référence</a></li>
<li><a href="#calcul">Calculer l’empreinte</a></li><li><a href="#lecture">Lire le résultat</a></li></ol>
<h2 id="source">1. Trouver la référence</h2>
<p>Sur la <a href="/projets/flash-archive/">fiche de Flash Archive</a>, choisissez l’installateur Windows et ouvrez aussi <code>SHA256SUMS.txt</code>. Repérez la ligne de <code>FlashArchive-Setup.exe</code>. L’archive portable et le programme extrait ont chacun leur propre valeur.</p>
<h2 id="calcul">2. Calculer l’empreinte</h2>
<p>Ouvrez PowerShell dans le dossier du téléchargement. Cette commande lit le fichier sans le lancer.</p>
<pre><code>Get-FileHash -LiteralPath .\FlashArchive-Setup.exe -Algorithm SHA256 | Select-Object -ExpandProperty Hash</code></pre>
<h2 id="lecture">3. Lire le résultat</h2>
<p>Comparez les 64 caractères, sans tenir compte des majuscules. Si une lettre ou un chiffre diffère, laissez le programme fermé. Vérifiez la version, le nom du fichier et sa provenance avant de le télécharger à nouveau.</p>
<p>Une correspondance ne garantit ni l’identité de l’auteur ni l’innocuité du programme. Une signature numérique donne d’autres informations sur son origine.</p>
<p><a href="/ressources/#sha256">Manuel de Get-FileHash</a> · <a href="/projets/git-signed-commits-windows/">À lire ensuite, la signature des commits Git</a></p>""",
         ("/guides/", "Guides"), kind="Guide")


def information():
    page("/a-propos/", "Le webmaster", "RufusTheDwarf, étudiant en informatique et développeur indépendant.",
         f"""<h1 id="rufus">Le webmaster</h1>
<p>Je suis Rufus, étudiant en informatique et développeur indépendant. Sur GitHub, vous me trouverez sous le nom de {link(GITHUB,"RufusTheDwarf")}.</p>
<p>Terminal, c’est mon coin du Web. J’y rassemble mes projets, mes centres d’intérêt et mes découvertes.
Je veux aussi pouvoir y parler de choses qui n’ont rien à voir avec le développement.</p>
<h2>Ce qui m’intéresse</h2>
<p>Comment les machines communiquent-elles ? Où vont les données quand on remplace un service ?
Mes <a href="/laboratoires/">laboratoires</a> me servent à explorer ces questions avec Linux, Docker et des machines virtuelles.</p>
<p>Je développe aussi des <a href="/jeux/">jeux</a>. Je m’intéresse à la progression, aux sauvegardes et à la préservation des jeux Flash.</p>
<h2>Ma façon de travailler</h2>
<p>Je commence par lire la documentation et le code. J’essaie ensuite de construire une expérience reproductible, en précisant ce que j’ai pu vérifier et ce qui reste à faire. Pour les travaux de sécurité, je m’en tiens aux laboratoires et aux systèmes autorisés.</p>
<p><a href="/journal/">Mon journal</a> · <a href="/liens/">Mes liens</a> · {link(SOURCE+"/issues","Signaler une erreur sur le site")}</p>""")
    page("/aide/", "Aide", "Navigation au clavier, recherche, téléchargements, empreintes, licences et préférences.",
         """<h1>Aide</h1><h2>Comment retrouver une fiche ?</h2>
<p>La recherche accepte les mots sans accents. Pour garder un résultat, ajoutez son adresse à vos favoris.
Sans JavaScript, utilisez Ctrl+F dans l’<a href="/recherche/">index</a> ou le <a href="/plan-du-site/">plan du site</a>. Tab passe au lien suivant et Entrée l’ouvre.</p>
<h2>Quelle version choisir ?</h2><p>Le <a href="/telechargements/">répertoire</a> donne la version retenue pour chaque logiciel. Une alpha peut être incomplète. Les <a href="/archives/">archives</a> renvoient aux anciennes versions encore disponibles.</p>
<p>Vérifiez le système requis et suivez le <a href="/guides/verifier-un-fichier/">guide SHA-256</a> avant d’ouvrir un programme.</p>
<h2 id="licences">Puis-je redistribuer un fichier ?</h2><p>Consultez sa licence dans le dépôt de la version concernée. Les jeux, images et données peuvent avoir des conditions distinctes.</p>
<h2>Terminal ou atelier ?</h2><p>Sur l’accueil, tapez <code>help</code> dans le terminal pour naviguer. Dans l’<a href="/lab/">atelier</a>, exportez la session avant de quitter la page. Les fichiers sont temporaires.</p>
<h2>Comment changer de thème ?</h2><p>Le sélecteur en bas de page mémorise votre choix dans ce navigateur si le stockage local est autorisé.</p>""")
    page("/technique/", "Fiche technique", "Génération, hébergement, confidentialité et fonctionnement de Terminal.",
         f"""<h1>Fiche technique</h1><dl><dt>Version de travail</dt><dd>{e(SITE['version'])} · <a href="/devlog/">Historique</a></dd>
<dt>Générateur</dt><dd>Python et sa bibliothèque standard. Les pages HTML, les index et les flux RSS proviennent de données locales.</dd>
<dt>Hébergement</dt><dd>Fichiers statiques sur Cloudflare Workers.</dd>
<dt>Code</dt><dd>{link(SOURCE,'Rufus-Terminal')} · Licence MIT</dd></dl>
<h2>Confidentialité</h2>
<p>Le site n’ajoute ni traceur ni cookie. Le thème est enregistré localement. La recherche filtre l’index dans le navigateur. Comme toute adresse de page, l’adresse de recherche peut figurer dans l’historique et les journaux de l’hébergeur.</p>
<p>L’atelier conserve les fichiers en mémoire. Python, les paquets et les recherches Web contactent des services externes à la demande. N’y saisissez aucune donnée confidentielle.</p>
<h2>Sans JavaScript</h2><p>Les pages, les fichiers et les flux restent accessibles. Les filtres, le choix du thème, le terminal et l’atelier demandent JavaScript.</p>""")
    page("/credits/", "Crédits", "Auteur, licences du code et des illustrations, polices et contributions.",
         f"""<h1>Crédits</h1><p>Le site et ses illustrations en pixels sont maintenus par {link(GITHUB,"RufusTheDwarf")}.</p>
<p>{link(SOURCE+"/graphs/contributors","Contributions sur GitHub")} · {link(SOURCE+"/blob/main/LICENSE","Licence MIT du site")}</p>
<h2>Logiciels et images</h2>
<p>Flash Archive a été créé et publié par Onlyrutsuu et développé par RufusTheDwarf.
Son lanceur est distribué sous GPL-3.0-or-later. Les captures et le pictogramme proviennent du {link(repo(BY_SLUG["flash-archive"])+"/tree/v0.1.0","dépôt de la version 0.1.0")}. Les jeux et leurs illustrations appartiennent à leurs ayants droit.</p>
<p>Les thèmes facultatifs utilisent des polices sous licence SIL Open Font License :
<a href="/assets/fonts/OFL-Fraunces.txt">Fraunces</a> et <a href="/assets/fonts/OFL-IBM-Plex.txt">IBM Plex</a>.</p>
<h2>Remerciements</h2><p>Merci aux personnes qui entretiennent les <a href="/liens/#memoire">archives du Web</a> et les documentations libres citées dans les <a href="/ressources/">ressources</a>.</p>""")


def site_map():
    sections = "".join(f"<li>{link(url,title)}</li>" for url, title in pages.items()
                       if url not in {href(p) for p in PROJECTS} and url != "/404.html")
    projects = "".join(f"<li>{project_link(p)}</li>" for p in sorted(PROJECTS, key=lambda p: p["name"].lower()))
    page("/plan-du-site/", "Plan du site", "Liste de toutes les rubriques et fiches de Terminal, classées par titre.",
         f"""<h1>Plan du site</h1><h2>Rubriques</h2><ul class="index">{sections}
<li><a href="/recherche/">Recherche</a></li></ul><h2>Fiches des projets et logiciels</h2>
<ul class="index">{projects}</ul><h2>Abonnements</h2><p><a href="/rss.xml">Actualités et journal</a> · <a href="/logiciels.xml">Logiciels</a></p>""")
