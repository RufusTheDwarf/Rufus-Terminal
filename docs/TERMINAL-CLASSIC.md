# Terminal Classic

A visual refresh inspired by personal websites and software directories from the 2000s. The default appearance is white, with neutral grey panels, blue links and an original retro computer icon. Night Forest remains available as an optional theme.

The existing static Python generator, public routes, catalogue, browser terminal and lab are preserved. Downloads point to official GitHub releases. Changes are reviewed on `terminal-classic` before any merge or deployment.

## Implementation

- White Classic appearance by default, with two optional historical themes.
- Original CRT computer SVG; compact navigation, sidebar, tables and panels.
- Curated release metadata in `src/projects.json`, pinned GitHub release assets and original routes retained.
- Six public educational and documentation entries added; unrelated forks excluded.
- Authentic Flash Archive v0.1.0 screenshots sourced from its tagged repository.
- Build with `python tools/build.py`; validate with `python tools/check.py`, `python tools/test_sync_github.py`, `python tools/browser_check.py` and `python tools/lab_check.py`.
- Version `0.9.0-dev` is a development label, not a published release.

The browser terminal remains simulated. No hosting or CSP change is required. The release page distinguishes software licensing from third-party game rights and checksums from executable signatures.

## Maintenance

`python tools/sync_github.py --check-releases` audits the curated public tags and assets; unlisted forks are reported separately. The review workflow builds the static pages and runs static checks, Chromium tests and the local lab checks. It is scoped to `terminal-classic`; it does not deploy.

## Validation record

The full review run [49811968770](https://github.com/RufusTheDwarf/Rufus-Terminal/actions/runs/49811968770) succeeded: 34 HTML documents, 33 indexable URLs, 24 projects, 1,074 internal references, five catalogue unit tests, 510 browser page/theme/viewport checks, and lab isolation and functionality tests. The run produced a preview artifact for Classic, Night Forest and Daylight Paper. After generating the checked-in pages, the workflow was reduced to read-only validation; it now fails if the generated `public/` tree differs from the committed output. No deployment was performed.
