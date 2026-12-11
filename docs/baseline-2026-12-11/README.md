# "Before" baseline — 11 December 2026

Kept so every redesign stage can be compared with how Englisity looked and worked before it (owner's request, 11 Dec).
Not served on the site (`docs/` is in `.assetsignore`).

## Screenshots (`screens/`)

From the UI/UX audit, taken before A1–A3 went live. File names: `<page>-<size>-<theme>.webp`.

- Pages: index, reading, listening, writing, speaking, full-tests, mock-tests, articles, podcasts, vocabulary, progress, about, share, passage-1, herding, full-test-01, listening-test-01, mock-01-reading, mock-01-writing, mock-01-speaking, articles/sleep.
- Sizes: laptop 1440×900, tablet 820×1180, phone 390×844. Light and dark. Phone light shots are full pages, cut at 4,000 px.
- Scaled to half width on laptop/tablet and saved as WebP (quality 70) to keep the folder small.
- `menu-phone-before.png`: the old phone drop-down menu.

## Measurements (`measurements.json`)

Per page and size: horizontal overflow, tap targets under 32 px, text under 12 px (with examples), distinct font sizes, button styles, fonts.

Headline numbers from the audit:

| Measure | Before |
| --- | --- |
| Home: skill cards start (phone) | 1,973 px down |
| Home page height (phone) | 4,017 px |
| First article (phone) | 1,182 px down |
| Labels under 12 px | up to 34 per page, smallest 9 px |
| Menus | 3 different (computer sidebar, tablet top row, phone drop-down); no My progress on tablet/phone |
| CSS | 5,612 lines in 3 files, 3,075 `!important`, 1,527 `:not(#_)` boosts, 738 hex colours, 43 radii |
| Text font | Inter named but not loaded |
| Theme | Light/Dark only, no System |

## Visitors (stats database, 27 Nov – 10 Dec 2026, 14 days)

| Measure | Before |
| --- | --- |
| Visitors | 22 |
| Sessions | 32 |
| Sessions that left within 15 s after one page | 10 (31%) |
| Tests started | 13 |
| Tests finished | 11 |
| Visitors who came back on another day | 4 (18%) |

Small numbers: compare trends, not single days. The owner's main yardstick: how quickly a new student finds an exercise, finishes it, understands their mistakes and comes back.
