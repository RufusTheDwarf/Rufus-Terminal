# Static build

Run `python tools/build.py` in a fresh process. It reads UTF-8 files, uses the standard library and makes no network requests. The checked-in tree can be rebuilt with only `src/`, `site.json` and `tools/`.

| Module | Responsibility |
| --- | --- |
| `catalogue.py` | Load records, validate identifiers, review flags, URLs, dates and downloads, derive events |
| `layout.py` | Shared shell, navigation, breadcrumb trail, JSON-LD, search form and feed discovery |
| `projects.py` | Catalogue rows, software tables, file sheets, previous and next links |
| `sections.py` | Homepage, journal, history, directories, guides, information pages and HTML map |
| `publish.py` | Emit documents in order, collect search destinations and write RSS, XML sitemap, redirects and robots |
| `build.py` | Validate, copy assets and headers, coordinate sections, include the lab template and error page |
| `check.py`, `test_*.py` | Parse the output, check metadata, links, privacy constraints and deterministic generation |
| `sync_github.py` | Optional live comparison with public repositories and releases |

The generator updates files in place. The clean-source test rebuilds in a temporary directory and compares all file names and SHA-256 values. A stale file fails that check. When removing a published item, choose a migration path and review the old output explicitly.

## Data flow

A reviewed release supplies the homepage, download centre, detail sheet, timeline and feeds. Only the primary file gets a direct link in the comparison table. Every uploaded file for the current tag has its own link, size and SHA-256 on the detail page. Prior releases link to their tagged GitHub page.

The HTML site map is produced after collecting the main pages. The search index is an HTML list on `/recherche/` with escaped searchable terms. It costs no additional request on other pages. `site.js` normalises accents and case, then filters list items or catalogue rows. The GET form and catalogue query parameters work as bookmarks. Without scripting the list remains available for browser search.

The feed GUID for a software announcement uses the project slug and tag, independent of its eventual archive URL. Journal and site entries use stable fragment identifiers. A journal entry covering the same tagged release on the same day is linked alongside the announcement. UTC release times are emitted as RSS publication times. Records known only to the day are sorted by that date and omit the optional time.

## Browser boundaries

Classic is the CSS default. `theme.js` reads only the saved `rufus-theme` preference before CSS loads. Unavailable storage falls back to Classic. Interactive controls are progressively enabled. Search queries are visible in URLs and may appear in browsing history or host access logs.

The navigation terminal uses an allowlist of destinations and appends plain text. The optional workspace loads its own CSS and JS on `/lab/` only. See [WORKSPACE.md](WORKSPACE.md) for limits and external requests. Its separate policy in `src/_headers` permits opaque data workers and the existing runtime hosts. Ordinary pages load assets from this site. No analytics or new production dependency is involved.

Cloudflare Workers serves `public/` with `auto-trailing-slash` and `404-page` as configured in `wrangler.jsonc`. The browser checks serve files on loopback and apply the two CSP values by route. They do not reproduce Cloudflare edge behaviour. The review workflow uses read-only contents access and a checkout with credential persistence disabled.
