# Terminal Classic validation

16 December 2026 · review branch `terminal-classic` · comparison base `0d4f790`.

## Local checks

Python 3.14.7 on Windows, Playwright 1.66.0. The initial browser run and the visual captures used installed Chrome 158.0.8127.89. The final automated suite used Playwright Chromium 160.0.8195.19. Tests ran against local files and a loopback server.

| Check | Baseline | Personal Web |
| --- | --- | --- |
| Generator | 34 HTML documents | 46 HTML documents and two feeds |
| Static checks | 33 indexable, 24 projects, 1,074 internal references | 44 indexable, 24 projects, 2,874 internal references |
| GitHub unit tests | 5 passed | 8 passed |
| Portal unit tests | No separate suite | 6 passed, including clean-source reconstruction with byte-for-byte comparison |
| Chromium matrix | 510 isolated renders | 1,104 page, viewport and theme checks with the CSP applied |
| Text enlargement | No separate pass | 138 checks at 200% root text size |
| Without JavaScript | Catalogue checked | All 46 pages at 320 px plus catalogue, HTML map and index checks |
| Workspace | Passed | Passed, including opaque worker origin, denied IndexedDB, inert text, files, editor, trash, export and reset |
| JavaScript syntax | | Node checked site, theme and lab scripts |

The eight viewport sizes were 320 × 568, 375 × 812, 768 × 1024, 800 × 600, 1024 × 768, 1280 × 1024, 1440 × 900 and 1920 × 1080. Each page was resized through these sizes in Classic, Night Forest and Daylight Paper. The 200% text checks used a 768 × 1024 viewport. The suite also checks keyboard skip and search, terminal history and navigation, accent handling, query persistence, project filters, theme selection across page loads, image decoding and SVG symbols.

The local search index contains 84 destinations. The general feed contains 13 entries, including software announcements. The software feed contains six. Checks parse both feeds, verify GUID uniqueness, timestamps and targets, and compare the sitemap to canonical pages. The error page and the legacy application list are excluded. The static checker also verifies internal fragments, duplicate metadata, headings, download paths and safe external schemes.

### Review findings

| Finding | WCAG area | Priority | Change and check |
| --- | --- | --- | --- |
| File links clipped in the first narrow homepage table | 1.4.10 Reflow | High | Show the full link in three columns, test its container at 320 px and scope scrolling on wider tables |
| Secondary navigation distant on mobile | 2.4.1 Bypass blocks | High | Keep the skip link, add a directory shortcut and test both targets |
| Search previously limited to the catalogue | 2.4.5 Multiple ways | Medium | Add the search index and HTML map, check links without JavaScript |
| Old form and colour changes tested only on isolated documents | 2.1.1 Keyboard and 2.4.7 Focus visible | Medium | Exercise real tab navigation, search submission and persisted preferences on loopback |

This is a targeted review. Screen readers, physical touch devices and independent conformance testing remain outside this run.

## Screenshots

Full-page PNGs at 1024 × 768 and 375 × 812, Classic, reduced motion, on local HTTP. The two new indices have no corresponding old route. The old software directory was at `/apps/`. The old guide example was the Git signing project sheet. The new guide is a local, worked SHA-256 article.

| View | Previous branch | Personal Web |
| --- | --- | --- |
| Home | [Before](design/screens/before/home.png) | [After](design/screens/after/home.png) |
| News | New page | [After](design/screens/after/news.png) |
| Downloads | [Previous directory](design/screens/before/downloads.png) | [New centre](design/screens/after/downloads.png) |
| Flash Archive | [Before](design/screens/before/flash.png) | [After](design/screens/after/flash.png) |
| Catalogue | [Before](design/screens/before/catalogue.png) | [After](design/screens/after/catalogue.png) |
| Technical reading | [Project sheet](design/screens/before/guide.png) | [Worked guide](design/screens/after/guide.png) |
| Journal | [Before](design/screens/before/journal.png) | [After](design/screens/after/journal.png) |
| Archives | New page | [After](design/screens/after/archives.png) |
| Webmaster | [Before](design/screens/before/webmaster.png) | [After](design/screens/after/webmaster.png) |
| Workspace | [Before](design/screens/before/lab.png) | [After](design/screens/after/lab.png) |
| Development log | [Before](design/screens/before/devlog.png) | [After](design/screens/after/devlog.png) |
| Mobile home | [Before](design/screens/before/mobile.png) | [After](design/screens/after/mobile.png) |

The desktop homepage went from 4,058 to 1,197 px tall. The catalogue went from 3,637 to 1,977 px. The journal and webmaster pages now use a simpler reading column. The workspace keeps its own dock. See [iteration notes](design/DESIGN-GUIDELINES.md) for width comparisons, historical influences and mobile corrections.

## Homepage measurements

Five fresh browser contexts for each revision, same machine, 1024 × 768, reduced motion, Chrome 158, local Python HTTP server, no compression or throttling. The previous tree came from a Git archive of `0d4f790`. We waited for the load event and fonts, then sampled the Performance API. Body bytes sum `encodedBodySize` for the navigation and resource entries. Time figures are medians from navigation start.

| Metric | Before | After |
| --- | ---: | ---: |
| Body bytes | 212,310 | 47,988 |
| First contentful paint | 168 ms | 92 ms |
| Load event end | 134 ms | 71.2 ms |
| Font files on first visit | 4 | 0 |

This measures the cold local homepage. The after sample includes the small favicon. The real server, caching and a visitor's network will affect results. These are not production Web Vitals or Lighthouse scores.

## GitHub and integrity

The read-only audit listed 27 public repositories after excluding the account profile. All 24 non-forks were covered. Three unlisted forks were omitted. No matched repository was marked archived. The six reviewed tags contained 11 uploaded assets in total, including both RUX tags. The inspector checked current asset names, byte counts, digests and URLs, plus the previous tag's names. All 72 unique external links in rendered pages returned HTTP 200 after redirects on this run.

[Flash Archive v0.1.0](https://github.com/RufusTheDwarf/Play-old-Flash-games/releases/tag/v0.1.0) was the latest public release. Its checksum file and build report matched their API digests. Published hashes for the installer and portable ZIP matched GitHub's metadata. Both screenshots matched the tagged originals byte for byte. The report says both launcher and setup lack Authenticode signatures. We did not install or execute the binaries or test the games.

The CSP, lab worker source, MIT licence and Cloudflare configuration remained unchanged. The review workflow retains `contents: read` and disabled credential persistence. A local scan for common credential patterns found no matches in source, tooling or published files. This does not certify the absence of secrets. The deployment, live response headers, custom redirects, Python package loading, live Wikipedia search and external services inside the lab were not tested.

See [README](../README.md#checks-and-maintenance) to repeat the local tests. The [older root report](../VALIDATION.md) documents version 0.7.0 only.
