# Question of the day (js/daily-question.js)

Built on 11 Dec 2026 from every TRUE/FALSE/NOT GIVEN and YES/NO/NOT GIVEN question in the Reading tests (72 questions, 13 passages).

1. With the site served on localhost:8765, read the stand-alone passage texts into `standalone.json` (Playwright: `#passageText p` on each passage page).
2. `node extract.js <repo>` → `qod-items.json` (statement, answer, explanation and a 1–3 sentence excerpt around the evidence).
3. Shuffle so that the same passage never repeats within 7 days and no answer comes up three days running; write `js/daily-question.js` with `start` = the first day.

The home page shows `days[n]` on day n after `start`; after the list ends it goes round again in a different order.
