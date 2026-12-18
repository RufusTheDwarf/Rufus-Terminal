"""Build Terminal offline, using the Python standard library."""
import shutil

from catalogue import PUBLIC, SRC, validate
from projects import catalogue, downloads
from publish import page, pages, search, syndicate
from sections import collections, guides, history, home, information, site_map


def main():
    validate()
    assets = PUBLIC / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for file in SRC.iterdir():
        if file.name in ("favicon.ico", "favicon.svg", "apple-touch-icon.png", "_headers"):
            shutil.copyfile(file, PUBLIC / file.name)
        elif file.suffix in (".css", ".js", ".svg", ".png"):
            shutil.copyfile(file, assets / file.name)
    shutil.copytree(SRC / "fonts", assets / "fonts", dirs_exist_ok=True)
    home()
    history()
    downloads()
    catalogue()
    guides()
    collections()
    information()
    page("/lab/", "Atelier", "Bureau virtuel avec fichiers temporaires, éditeur et interpréteurs dans le navigateur.",
         (SRC / "lab.html").read_text(encoding="utf-8"))
    page("/404.html", "Page introuvable", "Cette adresse ne correspond à aucune page de Terminal.",
         '<h1>404 · Page introuvable</h1><p>Retrouvez une rubrique dans le <a href="/plan-du-site/">plan du site</a> ou revenez à l’<a href="/">accueil</a>.</p>')
    site_map()
    search()
    syndicate()
    print(f"Generated {len(pages)} documents and two RSS feeds.")


if __name__ == "__main__":
    main()
