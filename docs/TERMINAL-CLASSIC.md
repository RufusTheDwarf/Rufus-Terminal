# Terminal Classic

The `terminal-classic` branch develops the personal portal under the existing `0.9.0-dev` label. No public release, production configuration change or merge is part of this work.

## From the previous branch to this one

The first pass added a compact directory above the existing portfolio layout. Its homepage offered two software tables, large project features and several kinds of headings. A reader had to pass the first directory to find much of the personal site. The new homepage brings dated links, a single file table, the journal and project activity together. Long explanations live on their own pages.

The small CRT, blue floppy and alpine radio mast identify the site. The heading, local search, menu and page directory stay in familiar positions. A journal entry can use a reading column, a file sheet can use a table and the workspace can use the whole frame. Classic starts on white regardless of the device appearance. Night Forest and Daylight Paper retain their own artwork, typography and palette in the footer selector. The old moving background and its pause switch have been retired.

## Routes and scope

- The primary download index is `/telechargements/`. The old `/apps/` remains a functional, unindexed list by purpose. Neither the RUX nor Flash Archive detail URL changed. The older RUX aliases still have 301 rules.
- News and both RSS feeds follow reviewed dates. Year headings appear automatically. The archives list the earlier RUX release and historical site notes. No repository marked archived appeared among the 24 reviewed projects.
- The catalogue now includes RUX alongside the other projects. A project may have a second subject such as networking or Android. The local search page is also a readable index with scripting off.
- The webmaster's own notes remain separate from the technical log. The existing journal prose was retained. A new worked guide explains how to check a downloaded file.
- The experimental workspace and the homepage navigation terminal serve different purposes. The workspace worker implementation and CSP were left intact.

## Personal-web features

A reusable 88 × 31 button and an HTML example live at `/liens/#bouton`. A visitor can read feeds without signing up. The site has no visitor counter, cookie banner or advertising scripts.

A guestbook would require moderation, notifications and a policy for abusive or personal submissions. GitHub Issues would require a GitHub account and would mix visitors' messages with bug reports. A dedicated opt-in venue with a named moderator could be reviewed later. A reciprocal links section should wait for real agreements. No messages, counts or partners are seeded.

See [design decisions](design/DESIGN-GUIDELINES.md), [data maintenance](CONTENT-GUIDE.md) and [validation evidence](VALIDATION.md).
