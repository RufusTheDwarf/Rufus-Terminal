# Maintaining Terminal

Write public content in Swiss French. Keep personal accounts in Rufus's own words and distinguish a prototype, an operational lab, a document and a published binary. Repository documentation is in English.

## Editorial files

| File | How to edit |
| --- | --- |
| `src/projects.json` | Stable lowercase slug, GitHub repository name, category, optional topic, stack, status, summary, context, details, learning, limits and related slugs. Add only after a public review. |
| `src/journal.json` | Newest first. Supply a permanent fragment ID, title, category, ISO date and plain-text paragraphs. The optional project slug adds a link. |
| `src/devlog.json` | Newest version first. Use the original version as the fragment. Supply a date when evidenced. The current entry needs a date for the homepage. |
| `src/directory.json` | Separate manuals from personal bookmarks. Each group contains an ID, heading and list of ID, label, HTTPS URL and reason for visiting. |
| `tools/sections.py` | Curated collections and longer HTML articles, including local guides. Register each new document before building the site map and search index. |
| `site.json` | Update the canonical origin and development version deliberately. |

Keep JSON values as text, with no embedded formatting. Escape new values at the template boundary with `e()`. Use `link()` with a validated URL. Add a new project to the relevant curated collection where useful. For an archived repository, set `archived` to true and give it an explicit French archived status. Preparing a guide does not imply a completed procedure.

## Public GitHub audit

```sh
python tools/sync_github.py --check-releases --output github-catalogue-report.json
```

The command reads the owner's public listing and skips the profile. It reports unlisted forks separately. For non-forks already in the catalogue it checks published releases, including prereleases, and excludes drafts. The report includes declared language, licence, homepage, repository links, last push, archive status and release metadata. The README link is a navigation hint. Inspect documentation manually.

Exit 0 means the comparison found no blocking discrepancy. Exit 1 indicates a request or input error. Exit 2 requests review of missing or newly listed projects, changed archive or fork state, or release discrepancies. Ordinary activity timestamps and descriptions are informational. Public API quotas apply. An optional GitHub token belongs in the process environment. Keep reports out of commits.

Review each proposed addition separately. Set `public` to true only after checking visibility, ownership and the actual public material. Do not add confidential information, the profile or unrelated forks. The builder checks the recorded decision offline. Only a new online audit can detect a later change of visibility. Keep the editorial description when refreshing `pushed`, which records repository activity and can include other branches.

## Updating software

1. Check the official release, UTC `published_at`, tag, asset names, byte counts, digests and documentation at that tag. Verify licences separately, including third-party data.
2. Record the tag, `published`, platform, licence and any prerelease flag in `release`. Supply an installation note, or a dedicated section for a complex package. Add a short `note` to describe the actual change. Each download needs its exact asset name, plain label, positive size and lowercase SHA-256. Choose one primary file.
3. Match publisher checksum files against the asset metadata when available. An integrity value and a publisher signature answer different questions. Document uncertainty about compatibility and signing. Keep a screenshot only when its source is known.
4. When superseding a release, move the previous tag, timestamp, release note and still-available asset names to `previous`. Keep the same slug and tag. Review broken or withdrawn links before rebuilding.
5. Regenerate and run the [validation commands](../README.md#checks-and-maintenance). Review both source and generated changes. Never edit the generated pages in isolation.

## Evidence used for this edition

Release times and file metadata came from GitHub's public API on 16 December 2026. The two journal dates correspond to commits `d088a5a` and `1bfbc1d`. The development log uses the date the version appeared in `site.json` for `1a9e0f1`, `5a6c49c`, `f51ea7a`, `d088a5a`, `2215875` and `1bfbc1d`. Older entries without that evidence remain undated. These dates describe repository activity, with no assumption about production deployment.

The [Flash Archive v0.1.0 release](https://github.com/RufusTheDwarf/Play-old-Flash-games/releases/tag/v0.1.0), [installation guide](https://github.com/RufusTheDwarf/Play-old-Flash-games/blob/v0.1.0/docs/INSTALLATION_FR.md) and [synchronisation notes](https://github.com/RufusTheDwarf/Play-old-Flash-games/blob/v0.1.0/docs/CATALOG_SYNC.md) describe the launcher's own library and the separate approved catalogue. The title grouping follows the release note. The manifest has 312 builds and the approved list has zero games at that tag. Use the project's [third-party notices](https://github.com/RufusTheDwarf/Play-old-Flash-games/blob/v0.1.0/THIRD_PARTY_NOTICES.md).
