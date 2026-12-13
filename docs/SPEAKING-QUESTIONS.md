# Adding reported Speaking questions

New reports go in `js/speaking-reports.js`, one entry per report, added at the END of the list:

```js
{ date: "2027-01-08", part: 1, topic: "Hometown", q: ["Where is your hometown?", "Has it changed in recent years?"] },
{ date: "2027-01-08", part: 2, topic: "People", q: "Describe a person who taught you something useful.",
  says: ["who this person is", "what they taught you", "how they taught you", "and explain why it was useful."] },
{ date: "2027-01-08", part: 3, topic: "Learning", q: ["Who are better teachers, parents or schools?"] },
```

- `date`: the day it was reported, `YYYY-MM-DD`. Dates must be between October 2026 and September 2027 (the page's date order has no year; extend `monthIndex` in `pages/speaking.html` before October 2027).
- `part`: 1, 2 or 3.
- `topic`: use the name of an existing topic on the site when it fits (exact spelling, e.g. "Places", "People", "Objects and possessions"); a new name creates a new topic.
- `q`: one question or a list. Write it the way the examiner asks it, with correct grammar.
- `says`: Part 2 only, the cue card's "You should say" points (last one starts with "and explain…"). A cue card without them shows no points.

What happens on the page:
- A question that is already on the site (same wording, ignoring punctuation and capitals) is not added twice; it only gets the newer date.
- New questions show "Last reported in IELTS: <date>", and the note under the part chooser moves to the newest date.
- Parts 1 and 3 stay in alphabetical topic order.
- A broken entry (missing date, part, topic or question) is skipped, with a warning in the browser console.

After editing: bump `?v=` of `speaking-reports.js` in `pages/speaking.html` and `sw.js` (and the sw cache name), run `python3 tests/test-site.py speaking`, then push.

Rule: only questions candidates actually reported. No predicted or invented questions.
