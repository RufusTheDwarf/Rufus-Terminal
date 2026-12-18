# Terminal

[Personal website](https://terminal.rutsumello.workers.dev/) · [RufusTheDwarf](https://github.com/RufusTheDwarf) · [Source](https://github.com/RufusTheDwarf/Rufus-Terminal)

Terminal is my personal site in Swiss French. I keep software releases, network experiments, games, practical guides and a journal here. I want someone who comes for a download to be able to find its source, check the file and follow a related project.

**Terminal Classic** is the working version on `terminal-classic`. The public URL above can still serve an earlier version. The [branch notes](docs/TERMINAL-CLASSIC.md) explain the changes. [See the comparison and test results](docs/VALIDATION.md).

[![The Terminal Classic homepage, with its software directory and navigation terminal](docs/design/screens/after/home.png)](docs/design/screens/after/home.png)

## Preview

Python 3.10 or newer is sufficient for the site. From the repository root, run the following commands and open [localhost:8000](http://localhost:8000/).

```sh
python tools/build.py
python tools/check.py
python -m http.server 8000 --bind 127.0.0.1 --directory public
```

Use `py` on Windows or `python3` on Unix if needed. The preview server serves files locally. Cloudflare routing, redirects and response headers require separate verification.

## Finding things

| Section | Purpose |
| --- | --- |
| `/`, `/actualites/`, `/journal/`, `/devlog/` | Recent work, dated announcements, personal writing and site history |
| `/telechargements/`, `/archives/` | Reviewed GitHub files, versions, hashes and available older releases |
| `/projets/`, `/jeux/`, `/laboratoires/` | Project catalogue, games and lab reports |
| `/guides/`, `/ressources/`, `/liens/` | Local articles, manuals and bookmarks |
| `/a-propos/`, `/technique/`, `/credits/`, `/aide/` | Webmaster, implementation, privacy, authorship and help |
| `/recherche/`, `/plan-du-site/` | Local search index and plain HTML site map |
| `/lab/` | Temporary browser workspace |
| `/rss.xml`, `/logiciels.xml` | General and software-only RSS feeds |

The catalogue includes all 24 reviewed projects. Try `/projets/?category=infra` or `/recherche/?q=docker`. The software index links directly to versioned GitHub assets. Existing bookmarks to `/apps/`, `/apps/rux-netmap/` and `/projets/flash-archive/` still work.

The homepage terminal understands `help`, `whoami`, `ls`, `cd guides`, `projects`, `apps`, `games`, `journal`, `now`, `search docker`, `filter infra`, `github`, `contact` and `clear`. Up and Down recall recent commands. It has no access to the host shell.

The [workspace](docs/WORKSPACE.md) has its own virtual files, editor, notes, trash and export. JavaScript runs in an isolated worker. Python and compatible packages load on demand through Pyodide and micropip. External requests require a network connection. Export before leaving the page.

## Repository

| Location | Contents |
| --- | --- |
| `site.json` | Version, origin and account |
| `src/*.json` | Manually reviewed projects, journal, development history and links |
| `src/` | Styles, scripts, original artwork, optional fonts, lab template and HTTP headers |
| `tools/` | Offline generator, checks and read-only GitHub audit |
| `public/` | Generated and committed static files for Cloudflare Workers |
| `docs/` | Development notes, design references and evidence |
| `.github/workflows/terminal-classic.yml` | Read-only validation on the review branch |
| `wrangler.jsonc` | Static asset directory, trailing slash handling and 404 configuration |

[Architecture](docs/ARCHITECTURE.md) describes the build. [Content guide](docs/CONTENT-GUIDE.md) explains the data, editorial review and release updates. [Design guidelines](docs/design/DESIGN-GUIDELINES.md) and [historical references](docs/design/HISTORICAL-REFERENCES.md) cover the visual decisions.

## Checks and maintenance

```sh
python tools/build.py
python tools/check.py
python tools/test_sync_github.py
python tools/test_portal.py
python -m pip install playwright
python -m playwright install chromium
python tools/browser_check.py
python tools/lab_check.py
```

Playwright and Chromium are test tools only. Use `--chromium PATH` to supply an existing browser. The optional `--screenshot terminal-classic.png` on the browser check writes a preview for each theme. If Node.js is available, run `node --check` on each of the three scripts in `src/`.

For a live read-only review, run `python tools/sync_github.py --check-releases`. It writes a local report to `github-catalogue-report.json`. The generator never reads the report automatically.

## Contributions and licence

Edit the sources, regenerate, run the tests and review the changes in both source and output. Include the updated public files with any generated change. Explain the source of new descriptions, version claims or images. Use a trusted signing identity when available. See the [Windows signing guide](https://github.com/RufusTheDwarf/git-signed-commits-windows) and [Verified by Default](https://github.com/RufusTheDwarf/verified-by-default).

Report security issues privately as described in [SECURITY.md](SECURITY.md). Keep private repositories, credentials, personal files and internal infrastructure out of contributions.

Terminal's source is available under the [MIT licence](LICENSE). IBM Plex and Fraunces include their SIL Open Font Licence texts in [src/fonts](src/fonts/). [Flash Archive](https://github.com/RufusTheDwarf/Play-old-Flash-games/tree/v0.1.0) has its own licence and third-party notices. Its screenshots and icon are credited on the site. The licences for linked software and games are independent of Terminal's licence.
