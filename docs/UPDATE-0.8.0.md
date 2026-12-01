# Update 0.8.0 — A more human interface

The goal of this release is to remove the "generated template" feel of 0.7: monospace everywhere, numbered lists, shell-style kickers, identical hairline sections and defensive copy. Content, URLs, SEO metadata and the test suite are unchanged.

## Visual system

- **Typography**: Fraunces (display and annotations), IBM Plex Sans (reading), IBM Plex Mono (terminal, stacks and code only). Fonts are self-hosted in `src/fonts/` (SIL OFL, licences included) because the CSP only allows `font-src 'self'`. About 220 KB in total; two files are preloaded.
- **Colour**: the moss green is now paired with a warm amber accent for the hand-written notes, ongoing work and focus rings. Each domain has its own colour (infra, security, dev, games, guides) for dots, card borders and filters.
- **Statuses**: free-form statuses from `projects.json` are grouped by `status_tone()` in `tools/build.py` into three visual states: `live`, `wip` (pulsing dot) and `doc`. Matching rules: *cours / développement / préparation / évolution* → wip; *guide / documentation / modèle* → doc; anything else → live.
- **Texture**: SVG paper grain (data URI, allowed by `img-src data:`), a framed and slightly rotated hero illustration, soft shadows. The terminal stays a dark CRT in both themes, now with scanlines and a glow.

## Structure

- Home: personal first-person hero, "En ce moment sur l’établi" generated from the `wip` projects, terminal beside it, editorial cards for the featured projects (the first one large, with its "what I learn"), RUX showcase, personal links with icons, interests + workbench, contact.
- Project pages: domain + status in the header, GitHub button as the main action, human section titles, highlighted "what I learn", sticky summary card, previous / next navigation, related projects as cards.
- Catalogue: filters with counts and domain colours, search with an icon, coloured rows on hover.
- Devlog as a timeline (versions now live in the `DEVLOG` list in `build.py`), framed journal entries, a 404 page with a bit of personality, a summary card on the About page.

## Terminal

New commands: `cd <dossier>`, `now`, `fortune` (quotes from the About page), `date`, `bonjour`, `exit`, `rm …`. Clicking the terminal focuses the input. A short greeting is typed once; it is skipped with `prefers-reduced-motion` and when the visitor starts typing.

## Checks

```powershell
py tools/build.py
py tools/check.py
py tools/browser_check.py
py tools/lab_check.py
```

All four pass (280 page/viewport checks, 320 px to 1440 px, dark and light themes).
