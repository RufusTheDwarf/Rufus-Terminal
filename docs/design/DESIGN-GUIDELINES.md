# Design guidelines

The point of reference is a maintained personal site circa 2006. The historical observations and their limits are in [Historical references](HISTORICAL-REFERENCES.md).

## Page construction

- Start with ordinary white, a grey outside margin, an underlined link and readable text. Use a line above or below a related group before reaching for another frame.
- A 956 px maximum at desktop leaves a visible gutter at 1024. The directory gets 170 px. Only the homepage has a second, 176 px rail. The centre can shrink independently. Long documents use the remaining width. The workspace takes the entire inner width.
- Keep the ordinary header short. The 64 × 60 CRT and keyboard, floppy, alpine lake and transmitter are original SVG drawings. Retain the light background under the search form. The favicon simplifies the screen at 16 px. The 16 px symbols share one local sprite. Only the footer and linking instructions need 88 × 31 buttons.
- Titles use Trebuchet MS at 24 px, text uses Verdana at 13 px and navigation and file tables use 12 px. Sizes are expressed in rem. The journal uses Georgia and the terminal uses Courier New. Classic does not request a font file.
- Blue names lead to documentation or project sheets. A small downward arrow and a file type or filename identify a direct download. Underlines, table headings and written statuses keep meaning independent of colour.
- Use the lighter grey bevel on menus and native controls. Keep the dark blue strip for section navigation and the amber edge for orientation. The terminal and the optional themes can use green.

## Choose a layout by task

| Page | Primary reading path |
| --- | --- |
| Homepage | Introduction, recent announcement, short dated links, software comparison, reading suggestions and terminal |
| Software | Requirements and tag, files, verification, installation, limitations and documentation |
| Guide | Linked contents, steps, copyable commands and related material |
| Catalogue | Filter controls followed by a real table. Every row exists in the HTML. |
| Journal | Continuous prose, dates and separators |
| Archives | Older release links and a separate index of past site notes |
| Lab | Native tools and a dark shell within the site frame |

## Evidence from the iterations

At a 1024 px viewport we compared 850, 900, 956 and 1000 px frames. These left 450, 500, 556 and 600 px respectively for the central column. At 850 the masthead touched the utility form. At 1000 there was little outside grey left. The 956 px version fits the file rows and still shows a 34 px gutter on either side. The artwork scales within the available gap.

The first implementation listed both RUX versions in the small homepage news area and repeated the Flash release in several places. The older RUX now appears in the chronology and archive. The newest announcement gets a short explanation. The journal link shares the corresponding news record. Recent repository activity gives space to work without a release.

Below 56 em, the secondary rail moves after the news. Below 44 em the main directory follows the content, with a direct link near the search form. The first mobile pass left part of the file link off screen. The compact homepage table now omits the date at narrow widths. Full tables retain their headings and scroll within a labelled, focusable region. Check the 320 px layout whenever a file name changes.

[Final captures and measurements](../VALIDATION.md)
