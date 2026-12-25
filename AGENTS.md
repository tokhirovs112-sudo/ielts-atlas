# Working with the owner (read first in a new chat)

- Owner: Tokhirov Saidalokhon, runs Englisity (free IELTS practice). Site: https://englisity.com since 16 Dec 2026 (old address englisity.tokhirovs112.workers.dev forwards there). Cloudflare Workers, deploys automatically on push to `main`.
- Standing instructions: improve and fix things directly, commit and push, then tell him plainly what changed (short, no jargon, with screenshots for visual changes). Priority: students and ease of use. Check every page/feature you touch on laptop and phone, light and dark mode.
- Content: no duplicate questions; fix grammar and say what you changed; if material is missing (e.g. a cut-off text, an answer key) ask for it, never invent it. Keep the site "halal": no copyrighted Cambridge material; check that articles are his own. Don't mention where materials come from (e.g. Telegram channels).
- Facts that can change (figures, prices, limits) are checked on the web before they go on the site.
- Before big layout changes, show him a picture/demo first.
- Secrets (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, STATS_PASSWORD, ANTHROPIC_API_KEY) are Cloudflare secrets only: never ask for them in chat, never commit them. His email is private.
- **Engineering rules (owner, 11 Dec): follow `docs/ENGINEERING-INSTRUCTIONS.md` on every task.** How it maps to this project as it is today:
  - Inspect → short plan → implement only the asked scope → verify → independent review of the diff → final report (what changed, files, what was kept, tests run/passed/failed, limits, what he needs to do). Unrelated problems found on the way: report them separately, don't silently widen the scope. Destructive or large changes: explain and get his OK first.
  - The real stack is plain HTML/CSS/JavaScript served as static files by a Cloudflare Worker (`worker/`), D1 for stats/feedback, Workers AI/Claude for marking; no accounts, progress lives in the browser. The Worker is TypeScript since 22 Dec 2026 (type check: `cd worker && npm ci && npm run check`); browser scripts in `js/` are plain JavaScript. Since 22 Dec 2026 Astro builds the site (see "Astro" at the end). There is no ESLint, Next.js or Prisma, so those checks can't run: say so in reports. Checks that exist: the type check, `python3 scripts/check-site.py`, `node tests/test-worker.mjs`, `node scripts/test-streak.js`, `node --check` on changed JS, `python3 tests/test-site.py` (browser, laptop + phone, light + dark).
  - The document lists Next.js/TypeScript/Postgres/Prisma as the target stack but also says not to migrate blindly. A migration is a large architectural change: it needs a written plan (cost, risk, what stays the same, URLs kept) and his explicit approval before any code. Decided 11 Dec: KEEP the current stack and apply all the quality rules; revisit only when he wants student accounts/logins.
- Commits: `git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit`, push with `git fetch -q origin main && git merge-base --is-ancestor origin/main HEAD && git push -q origin HEAD:main`, then watch the `deploy` and `browser-tests` check runs (`gh api repos/tokhirovs112-sudo/ielts-atlas/commits/<sha>/check-runs`).
- The full browser suite takes ~13 min (over the 10-min tool limit): run it in the background, or run `python3 tests/test-site.py <filters>` in two halves.
- Analytics/feedback database: D1 `584a0d1d-5cef-40f1-8fb9-99ed2f8d0128` (Cloudflare tool). AI self-test results: table `ai_selftest`.
- Generators and audit scripts are in `scripts/gen/` and `scripts/audit/` (not served). They were written with absolute paths `/home/claude/gen/…`, `/home/claude/audit/…` and `/home/claude/work/ielts-atlas`: copy them back there (or edit the paths) before running.
- Open items on 1 Dec: the owner said AI writing marks felt harsh after a Task 1 (doctors-pay) check gave 6.0; self-tests did not show harshness (see "AI writing calibration"). Asked him for that answer to compare. Speaking AI self-test with the official descriptors runs ~23:37 UTC; check `speaking-selftest` (old: 7/7/7/7 for a fairly simple answer, fair ≈ 6) and tighten like Writing if still high. Writing self-test v3: 5 / 7.5 / 8 against fair 5 / 7 / 8 (middle essay half a band generous on TR/CC). Ideas offered but not started: Question of the day pulling TRUE/FALSE/NOT GIVEN from all reading tests; saving question types/wrong answers for the progress page.

# Permanent project features

## Article learning system — DO NOT REMOVE

The article learning flow is a permanent Englisity feature. Do not delete, disable, replace, or remove it during unrelated updates unless the user explicitly asks for its removal.

Every article page must retain:
- A visible **Start article quiz** button in its static HTML inside `.article-end`.
- The `js/article-learning.js` script include with a cache-busting version.
- Its article-specific comprehension quiz (5 questions).
- Vocabulary flashcards.
- A vocabulary multiple-choice quiz.
- Separate comprehension and vocabulary scores saved in local storage.

When adding a new article:
1. Add its slug and article-specific quiz/vocabulary data to `js/article-learning.js`.
2. Add the static quiz-start button and script include to the article HTML.
3. Ensure the article contains both `.article-body` and `.article-end`.
4. Update the article-learning script cache-busting version in article pages and `sw.js`.
5. Keep the learning script in the service worker's core cache so the feature remains available offline.

When editing existing article pages or the shared learning script, preserve this feature and all existing article content. Never replace the static button with a JavaScript-generated button.

# Tests — run before every push

- `python tests/test-site.py` opens every page in a real browser (laptop, iPhone, Android sizes) and uses each feature: reading tests score full marks with their own answer keys, listening mocks score 40/40, every cue card has its points, every writing task opens, vocabulary, article quizzes, forms, streak and offline mode. Add a check here whenever a new feature is added.
- `node tests/test-worker.mjs` tests the form endpoint and audio byte ranges in `worker/index.ts`.
- GitHub runs both on every push (Site quality checks) and checks outside links (YouTube etc.) every Monday.

# Full Reading tests

- Each full test is `pages/full-test-NN.html` + `js/full-test-NN-data.js` (passages, questions, answers, evidence) and shares the engine `js/full-test.js`. Every question's `e` (evidence) must be copied exactly from its paragraph so "Show in passage" can highlight it; `tests/test-site.py` checks this for every reading test.
- "Show in passage" (exact-sentence highlight + "Back to question" bar) lives in `js/reading-exit.js` and works for every reading test that puts the evidence in a `<blockquote>` next to a `.view-in-test` link.

# Home page "Latest questions and tests"

- `index.html` has a "Latest questions and tests" list (`#latest`): five items, newest first, each with its date in `<time datetime="YYYY-MM-DD">`. Whenever new questions or tests go live, add a line at the top and remove the oldest one. `tests/test-site.py` checks the order.
- The Writing page's "Latest reported questions" list is built automatically from the four newest task cards (`data-sort-date`), and the Speaking page's "questions reported up to …" line from the newest date in the question bank, so they need no manual update.
- Speaking dates have no year: October–December are 2026 and January–September are 2027 (`monthIndex` in `pages/speaking.html`).

# Phones and readability

- `tests/test-site.py` also checks every page on iPhone and Android sizes: tap targets at least 24px, no text under 9px, form fields at 16px (so iPhones don't zoom), no sentence squeezed into a narrow column, a short header when a phone is turned sideways, and text contrast of at least 4:1 in light and dark mode (plus no white boxes in dark mode).
- Grey helper text uses `var(--ink-XXXXXX,#XXXXXX)`: darker in light mode, the original shade in dark mode (defined at the end of `css/design.css`). Use these variables for new grey text instead of a lighter grey.

# AI writing check

- Writing page: "Check my writing with AI" (`js/writing-ai.js`) posts to `/api/writing-check` (`worker/writing-check.ts`), which marks against the official IELTS Writing band descriptors (full text in `worker/band-descriptors.ts`, from the PDFs the owner supplied on 1 Dec) and returns JSON (bands, overall, strengths, improvements, corrections). The overall band is calculated in the Worker, not by the AI.
- Provider: Cloudflare Workers AI (`ai` binding, model `@cf/openai/gpt-oss-120b`, free daily allowance) unless the secret `ANTHROPIC_API_KEY` is set, then Claude Haiku 5.5. Limits per day in table `ai_usage`: 5 per device, 12 per network, 30 in total on Workers AI (400 with Claude). 30 because the official-descriptor prompt (1 Dec) costs about 300 of the 10,000 free neurons a day per check.
- Every Task 1 task in `pages/writing.html` needs a `data:` line with the chart/table/map figures, so the AI can check the numbers. Add it whenever a Task 1 task is added.
- Live self-test: `GET /api/writing-check?selftest=0|1|2` marks built-in essays at about band 5, 6.5 and 8 (`worker/writing-samples.ts`); results are cached for 6 hours.
- Essays are never stored. Tests: `tests/test-worker.mjs` (endpoint, limits, rounding, Claude switch) and `test_ai_writing_check` in `tests/test-site.py`.

# AI speaking check

- Speaking page: "Check my answer with AI" under the practice recorder, and "Get my estimated band with AI" at the end of a mock test (only when recording was on). Client: `js/speaking-ai.js`; the mock keeps a second, low-bitrate recording per part (Part 2 only while talking) in `js/speaking-mock.js`.
- `/api/speaking-check` (`worker/speaking-check.ts`): multipart form (`meta` JSON + `audio0..2`), Whisper `@cf/openai/whisper-large-v3-turbo` for the transcript, then the same AI as the writing check, marked on FC, LR, GRA and P using the official Speaking band descriptors (full text in `worker/band-descriptors.ts`). Pronunciation is labelled a rough estimate (the AI only sees text). Recordings are never stored.
- Limits share the "all" daily pool with writing (an answer costs 1, a full mock 4); 8 speaking points per device and 16 per network a day.
- Daily self-test (cron): transcribes `assets/audio/selftest/answer.webm` and `.m4a` and marks the WebM one; result in `ai_selftest` (key `speaking-selftest`).

# Full mock tests and sidebar

- Hub: `pages/mock-tests.html` (estimated band, resume banner, a card per test). Each test has four section pages: `pages/mock-NN-listening.html` (listening engine copied from the listening mocks), `pages/mock-NN-reading.html` + `js/mock-NN-reading-data.js` (the shared `js/full-test.js` engine; data has `mock`, `next`, `nextLabel`), `pages/mock-NN-writing.html` (two tasks, 60-minute timer; NO AI help during the exam: both tasks are marked automatically only after Finish or time up, via `window.EnglisityWritingAI.check`), `pages/mock-NN-speaking.html` (`js/speaking-mock.js` with `window.ENGLISITY_CUSTOM_MOCK`).
- Section results are saved with `window.EnglisityMock.save(test, section, {band, ...})` (`js/mock-results.js`, localStorage key `englisity-mock-results-v1`). Overall band = mean of section bands, rounded like IELTS. Writing band = (Task 1 + 2 × Task 2) / 3 from the AI checks; Speaking band from the AI check at the end of the mock.
- Materials for upcoming tests are kept in `content-staging/` (ignored by git and never served). Audio files must stay under Cloudflare's 25 MiB limit (re-encode with ffmpeg, mono ~80 kbps, strip tags and cover art).
- ONE menu on every device (A2, 11 Dec): `js/features.js` builds the sidebar (`#sbMenu`) on every page except stats. Laptops/desktops (≥1024px) show it on the left (hidden while a test is running so the exam gets the whole screen); tablets and phones show the SAME menu as a slide-in drawer opened by the top bar's ☰ (`body.sb-open`, scrim, close button, Escape, focus returns to ☰); the old drop-down `#navigation` is hidden but kept in the HTML as the source of links. Groups: Home · IELTS Practice (Full mock tests, Reading, Listening, Writing, Speaking) · Learning Library (Vocabulary, Articles, Podcasts) · You (My progress); Settings (theme, install) sit in their own group under the streak card. No bottom navigation (owner: evaluate first). CSS block "ONE MENU ON EVERY DEVICE" at the end of design.css, token-based. The "My learning" strip is hidden when the sidebar shows. The top bar's theme and install buttons are proxied into the sidebar.
- When adding a mock test: add it to `TESTS` in `pages/mock-tests.html`, add its section slugs to `READING_TESTS` / `LISTENING_TESTS` in `tests/test-site.py`, and add a line to the home page "Latest" list.

## My progress (pages/progress.html)
- A static page with an inline script; no server data.
- Every `EnglisityTrack.finish(score, total, name)` call (test results, AI checks, vocabulary quizzes) is also saved on the device in `englisity-history-v1` (last 300). Full mock sections come from `englisity-mock-results-v1`.
- Bands: 40-question Listening/Reading via `EnglisityMock.listeningBand/readingBand`; AI checks send score = band × 2 out of 18. Each skill shows the average of its last 3 bands; overall only when all four skills have a band.
- The old home "dashboard" (page visits) is gone; `index.html#myDashboard` redirects here.

## Full Mock Test 2 and the mock generators
- Writing, Speaking and the hub for every mock come from `/home/claude/gen/mock_pages.py` (now kept in `scripts/gen/`; content per mock in `MOCKS`; shared code in `mock_body.py`, `mock_pages_pre.py`, `mock_pages_hub.py`). Reading: `mock02_reading.py`; Listening: `mock02_listening.py` (built from listening-test-03, the owner asked to reuse a site listening test, audio `listening-mock-03.mp3`).
- The hub lists the newest mock first. `ENGLISITY_CUSTOM_MOCK.n` sets the mock number shown on the Speaking page.
- Source texts are in `content-staging/mock-02/` (not deployed).

## Black mode (dark theme)
- Since 28 Nov the dark theme is black, not green: page `#000`, cards near-black grey, off-white text, mint/green kept for links, labels and buttons, and the dark logo `assets/englisity-mark-dark.svg` (swapped in by CSS `content:url()` on the logo images).
- Converted with `/home/claude/gen/blackify.py` (only rules for `html[data-theme="dark"]`). New dark styles: use neutral greys (#0b0b0b–#2a2a2a surfaces, #333–#444 borders), not dark greens.

## Design rules (refresh of 28 Nov, based on visitor data: phone visitors left within 20 s)
- Home (`index.html`, redesign 11 Dec, owner approved a preview): banner with greeting + TWO actions (new students since 25 Dec: see "Quick start" at the end; after the level test: `.dash-act-pri` "Take a full mock test", `.dash-act-sec` "Practise one skill" → #skills); returning students with an unfinished mock get the "Continue" card (`#dashNext`, hidden otherwise) AND the banner's main button becomes "Continue Mock Test N"; then the skill tiles (`.hm-skills`), Latest, Question of the day + calendar (new visitors: `.dash-cal-new` hides the zeros and shows `.dash-cal-invite`; the winter challenge stays), then "More ways to learn". CSS block "HOME REDESIGN" in design.css. `test_home_first_screen` checks button and skills on the first phone screen, no continue card/empty calendar for new visitors, and the returning-student button. No decorative pictures; the laptop-only "Example result" card is labelled as an example. Returning students get `#hmResume` (continue an unfinished mock or see the last result).
- Every number on the home page has `data-count="…"`; `test_home_first_screen` compares each with the real content and fails if it is out of date, so update the number when content is added.
- Section pages: `.page-hero` is now a compact header (breadcrumb, a plain title that says what the page is, one sentence). No slogans, no eyebrow (hidden), no decorative art. Keep new page titles plain, e.g. "IELTS Writing practice".
- Phone header: theme button is icon-only (`.tt-i`/`.tt-l` spans from `js/app.js`); tagline hidden under 520px. Phone footer hides the Practice/Learn lists (the menu has them).
- Shared tokens at the start of the refresh block in `css/design.css` (`--r-ink`, `--r-muted`, `--r-line`, `--r-card`, `--r-soft`, `--r-accent`…), with black-mode values. Use them for new components.
- The mock-tests hub styles live in `/home/claude/gen/mock_hub.css` (read by `mock_pages_hub.py`).

## Black mode buttons
- Filled green buttons are mint (#6ee7b7) with dark text in black mode. `/home/claude/gen/mintify.py` scans all CSS for green-filled buttons and writes the MINT BUTTONS block at the end of `css/design.css`; rerun it after adding button styles.

## Dashboard look and IELTS test screen (29 Nov, owner approved after a demo modelled on TopTierPrep's layout)
- Home (`index.html`) is a dashboard: green banner with greeting + date, "Continue / Take a full mock test" card (`#dashNext`, resumes an unfinished mock), Question of the day (real TRUE/FALSE/NOT GIVEN items from the site's reading tests, rotates daily, inline in the page script), practice calendar (days with any finished test, streak), skill tiles with last band, Latest, More ways to learn. Styles: "DASHBOARD LOOK" block in `css/design.css` (`--d-*` tokens).
- Full Reading tests and mock Reading (`js/full-test.js`) use a computer-delivered IELTS screen on ≥900px while a test runs: top bar (test name · time left · Text size · Exit), part bar ("Part 1 · Read the text and answer questions 1–13"), plain question groups with radio buttons and inline boxes, bottom bar with Review checkbox, Part 1/2/3 (current part shows its numbers), ‹ › and Finish. NOT the SAT layout (no one-question-per-screen, no "Question X of 40" pill). Start screen is a full-screen gate with exam mode first (light in light mode, dark in dark mode since 7 Dec).
- Single passages use the same screen via `js/ielts-screen.js` (8 pages with `.test-main#xxxTest` + `#questionList .question-card#qN`). `js/ielts-screen.js` also handles the older pages (redwoods: heading drop boxes + selects/inputs `id=qN`; keeping-healthy-at-work: `.question-card[data-q]`) and waits for questions rendered later. Follows the student's light/dark setting (since 21 Dec).
- Vocabulary has a Library tab (`#library`, in `js/vocabulary.js`): every word as a tile coloured by status (known green / learning yellow / new grey), topic/skill/status filters, a popup with details and Start learning / I know it. My progress (`pages/progress.html`, edited directly; `/home/claude/gen/progress_page.py` is outdated) shows a Band overview: rings per skill, latest results as bars (real results only, no invented question-type stats), recent test cards.
- Listening tests (`listening-test-01..04`, `mock-NN-listening`) use the same screen via `js/ielts-listen.js` (≥900px, while `#testArea` shows, `body.ie-listen`): top bar (test name · audio · Exit), part bar with the status line, plain questions, bottom bar with Review, Part 1–4, ‹ › and Submit. The test screen follows the student's light/dark setting (since 21 Dec). Start screen is the full-screen gate (follows light/dark) with exam first and a Back link.
- Mock Writing (`mock-NN-writing`) uses the same screen via `js/ielts-write.js` (≥900px, `body.ie-write`): top bar (test name · time left · Exit), part bar, task + chart on the left, answer box on the right, bottom bar with Task 1/Task 2 and Finish. The optional practice timer from `features.js` is not added on mock pages. The script tag is also in `/home/claude/gen/mock_body.py`.
- Section pages (reading, listening, writing, speaking, vocabulary, articles, podcasts…) get a green banner with a white CTA and stat cards from `js/features.js` (`.sec-banner`, `.sec-stats`, numbers per page in its map). The sidebar has a collapse button (`body.sb-mini`, saved in localStorage) and a Dark mode switch.

## Student feedback (30 Nov)
- After every `EnglisityTrack.finish` (tests, AI checks, quizzes) `js/features.js` loads `js/feedback.js`, which shows the "How was this test?" card: Bad / OK / Amazing (Microsoft Fluent 3D emoji, MIT, `assets/emoji/` with LICENSE.txt). Bad → "What exactly was bad?" chips (set per kind: reading, listening, writing, speaking, quiz) + comment; Amazing → "What was especially good?"; OK → "What would make it better?". Closing after a rating still sends the rating.
- Asked once per test (localStorage `englisity-feedback-v1`), at most once an hour; two closed cards in a row → pause a week. Hidden from automated browsers unless `localStorage.englisity-feedback-force` is set (so other tests are not covered by it).
- `/api/feedback` (`worker/feedback.ts`): table `feedback` in the STATS database, 30 per device a day, message to the owner's Telegram. The stats page shows a "Student feedback" panel (totals, reasons, per test, latest comments) from `feedbackSummary` in `/api/stats`.

## No flash of the old design (30 Nov)
- The sidebar, section banners and exam screens are built by scripts at the end of the page, so the plain HTML used to show for a moment first. Every page's `<head>` now has a small script (right after the theme script) that adds `html.pre-paint` (body hidden) and removes it on DOMContentLoaded, with a 1.5 s fail-safe. New pages copied from an existing page keep it; `test_demo_look_pages` checks every HTML file has it.
- The Cloudflare analytics beacon is `async` so it does not hold the page hidden.
- The passage start screen's CSS uses `main.test-main:not(#fullTest)` (not the script-added `.ie-screen`), so it is styled from the first paint.

## Exam screen buttons and passage cards (30 Nov)
- On computers the old "Submit answers / Try again" row is hidden inside exam screens: Finish in the bottom bar submits, and after marking it turns into "↻ Try again" (`.ie-retry`, clicks the page's own `#resetTest`). Tests use `submit_answers(page)` / `try_again(page)` helpers, which click what a student sees.
- `ielts-screen.js` gives a "Choose TWO letters" card both of its numbers (Seeing in the Sea 19–20, 21–22).
- Every passage card on passage-1/2/3 has a `.tag` ("13 QUESTIONS · 20 MIN"); `test_demo_look_pages` checks it.
- The mock "Next: Writing" pill sits above the exam bottom bar on computers.

## Vocabulary daily quiz (1 Dec)
- The daily quiz is really daily: `dailySet(todayIndex())` in `js/vocabulary.js` gives ten questions that are the same for everyone on the same date and change at midnight: 3 hand-written questions from `QUESTIONS` (fixed rotation, repeat after 15 days) + 7 made from the word list (fixed rotation of all 209 words, about a month before a word comes back; distractors from the same topic and part of speech). Adding words or questions automatically extends the rotation. `test_daily_vocab_quiz` checks same day = same set, next day = no overlap.

## AI marking follows the official descriptors (1 Dec)
- The owner said the AI bands were wrong and supplied the official Writing (May 2023) and Speaking band descriptors. `worker/band-descriptors.ts` holds them band by band (Task 1 TA, Task 2 TR, CC with the Task 2-only paragraphing notes, LR, GRA; Speaking FC, LR, GRA, P) plus the examiners' rules (must fully fit the positive features of a band; criteria marked independently; ≤20 words = Band 1; copied rubric not counted). The AI first writes a "reasons" line per criterion (which band fits and what is missing for the next band), then the bands. Self-test cache key is now `selftest:v2:…`.

## Writing practice uses the exam screen (1 Dec)
- On computers (≥900px) every Task 1 / Task 2 practice question on `pages/writing.html` opens in the same IELTS screen as mock Writing, built by `js/ielts-practice-write.js` (`body.ie-pwrite`, CSS block "IELTS SCREEN FOR WRITING PRACTICE" in `css/design.css`): top bar (Writing practice · time left · Exit = the task's back button), part bar (Task N · title, time/word advice), question box + chart left, answer box + word count right, bottom bar with Task / AI feedback tabs and "✦ Check my writing with AI".
- Owner's choices: the timer (20 min Task 1, 40 min Task 2) starts when the task opens; at 0 it says "Time's up" but students can keep writing. AI results show on the LEFT (the `.ai-check` box is moved there on computers, back under the answer on phones) so essay and corrections are side by side; view switching uses a class, never `hidden` (writing-ai.js clears results inside hidden boxes). Drafts autosave while typing. Phones keep the old page (wrappers are `display:contents`), including Save/Clear draft and the optional timer.
- The screen follows the student's light/dark setting (since 21 Dec). Tests: `test_writing` (laptop exam screen + phone page) and `test_ai_writing_check` (clicks `.ie-pcheck` on laptops).
- Full Mock Test 2 Task 1 is the same mobile phone graph as the practice task `phone-contract-costs` (owner OK'd keeping both). Its chart was redrawn on 1 Dec (`scripts/gen/charts/mock02_chart.py`) after "Demo"/swapped Sim TX–Alpha lines were found.

## AI writing calibration (1 Dec)
- Self-test essays (`worker/writing-samples.ts`): 0-2 Task 2 at about 5 / 7 / 8, 3-5 Task 1 doctors' pay at about 5.5 / 6.5 / 7.5, 6 a typical Task 2 at about 6. The hourly cron marks all of them once a day (20 h cache); results in `ai_selftest`, keys `selftest:<PROMPT_VERSION>:<n>:workers-ai`. Bump `PROMPT_VERSION` in `worker/writing-check.ts` whenever the prompt changes.
- To test a prompt change at once: open `/api/writing-check?selftest=N&stream=1` (keeps the connection with spaces, then JSON; the result is stored even if the client gives up) and read `ai_selftest`. `&bg=1` only works for marks under 30 s.
- Results (overall): v3 5 / 7.5 / 8 / 5 / 6.5 / 8.5 / 6.5; v4 (calibration example sentences per band, "give 6 not 5") 5 / 7.5 / 8 / 5 / 7 / 9 / 6.5 = more generous; v5 5.5 / 8 / 8 / 5 / 7.5 / 8; v6 (live: v3 + band 9 rare + signposting = CC 7 + Task 1 overview/approximate figures are fine) 5.5 / 7.5 / 8 / 5.5 / 6.5 / 8. Lesson: telling gpt-oss to be kinder inflates the top; keep rules factual.

## Full Mock Test 3 (6 Dec)
- Built by copying the CURRENT Mock 2 pages and swapping content (not by re-running `mock_pages.py`, which would undo later edits made directly to the mock pages): `scripts/gen/mock03_reading.py` (data + page, every evidence asserted against the passage), `mock03_listening.py` (question HTML from the helpers in `build_mock03.py`, KEY/PAIRS, audio `assets/audio/mock-03-listening.mp3`, re-encoded mono 80 kbps, 21 MiB), `mock03_pages.py` (Writing + Speaking). Sources in `content-staging/mock-03/`. Copy the Mock 3 scripts for Mock 4.
- Reading: The Igloo, Computer Viruses, Homeschooling. Listening: Watertown Community Centre, nature park events, the Varroa mite and bees, After Action Review (no transcript, so no evidence lines). Writing Task 1 is the drug company sales chart (also a practice task; the owner chose it because the European expectations chart he sent is already Mock 1's Task 1). Speaking Part 3 keeps only the 3 customer-service questions (owner's choice).
- When copying a speaking page, change `EnglisitySpeakingMock.show(N)` too (Mock 3 first opened Mock 2's number and showed a list). `test_full_mock_test` now opens every mock's Speaking page.
- Fixed in the passages: "spreadsheets", "1960s", "avalanche-prone". Short-answer questions need "______" in the prompt or the engine renders no answer box.

## AI calibration with the owner's samples (6 Dec)
- The owner said marks were too harsh and gave band 8-9 samples: two Task 2 essays (food imports, parenting courses) = writing self-tests 7-8; a Part 2 answer (microphone problem) and a Part 1 answer (keeping things tidy) = speaking self-tests 0-1 in `worker/speaking-samples.ts`, plus 2 (simple, about 6.5) and 3 (weak, about 5.5). Speaking self-tests mark the transcript only: `GET /api/speaking-check?selftest=N&stream=1`, keys `speaking:<SPEAKING_PROMPT_VERSION>:N:workers-ai`; the hourly cron runs them too.
- Speaking s4 (live): rules for natural spoken English (idioms, fillers and spoken grammar are not errors), FC includes topic development, `SPEAKING_REFERENCE` (the tidy Part 1 answer as band 8-9 + a simple band 6 answer), and Pronunciation set IN CODE to the nearest band of FC/LR/GRA unless the AI gives it 2+ bands lower. Results: microphone 7.5 → 8.0, tidy 7.0 → 8.0, simple 7.5 → 7.0, weak 5.5 → 5.5.
- Writing v9 (live) = v6 + "length above the minimum is not a band feature". A reference essay (v7) and "give 9 when only slips remain" (v8) did not help: the food essay got 7 in v7, v8 and v9 (8 once in v6), the parenting essay 8 every time. gpt-oss-120b does not separate band 8 from band 9 writing reliably; the next step would be Claude Haiku (secret `ANTHROPIC_API_KEY`, already supported) or marking twice and averaging. Offered to the owner; not done.
- WebFetch caches a URL for 15 minutes: add a dummy parameter (`&r=N`) when re-running a self-test after a prompt change.

## Winter touches (7 Dec, owner approved a preview)
- Home page only, set by the inline script in `index.html`: `html.winter` from 15 December to 10 January (short CSS snowfall in the banner, plays twice then stops, right side on computers, faint on phones, off with reduced motion; ❄ before the date; "…, 2027 is almost here" from 25 Dec; "Happy New Year!" 1–10 Jan) and `html.winter-cal` all December to 10 January (❄ on practised days and the "New Year challenge" box `#winterGoal` under the calendar). `?winter=1` / `?winter=0` force it on or off. Styles: "WINTER TOUCHES" block in `css/design.css`. Test: `test_winter_touches` (fixed dates).
- Vocabulary topic "Winter and New Year" (10 words, permanent, ❄️ in TOPIC_INFO): 219 words, 14 topics. Next winter: update the year in the greeting texts ("2027").
- Added 7 Dec (owner approved a preview): the snowfall plays on the first visit of the day only (localStorage `englisity-snow-day`; always with `?winter=1`); a countdown label `#dashCount` in the banner all December ("25 days until 2027 · One test a day?"); winter badges on My progress (`#winter` card, all December to 10 Jan: December days practised; First snowflake 3, Frosty week 7, Snowstorm 14, Blizzard 21, Winter champion 31) with "Next badge" + link in the home challenge box; a snow-cap logo on every page 15 Dec – 10 Jan (`js/features.js` swaps `englisity-mark.svg` for `assets/englisity-mark-winter.svg`, dark version via CSS `content:url`, class `html.snowcap`).

## Listening Mock Test 05 (7 Dec)
- `pages/listening-test-05.html`, built by `scripts/gen/listening05.py` from listening-test-04 (helpers from `build_mock03.py`). Audio `assets/audio/listening-mock-05.mp3` (mono 80 kbps). Key/evidence source in `content-staging/listening-05/key.txt`.
- Parts: airline job (Eurontas), Rook Hotel scholarship, Education House diagram + multiple choice, Textiles with Business Studies.
- Diagrams: use the owner's own picture (he asked why a redrawn one was used). Part 3's is `assets/listening/listening-05-education-house.png`, cropped from his screenshot and enlarged 3x. Don't redraw diagrams/maps he sends.
- When adding a listening test also update: `.listening-count` "N TESTS AVAILABLE" in `pages/listening.html`, `data-count="listening-tests"` (index.html) and `C("listening-tests", N)` (features.js), `LISTENING_TESTS` in tests, sw.js precache, home Latest. Also replace the uppercase "MOCK 04" labels when copying a page.

## Full Reading Test 3 and 6 November writing tasks (7 Dec)
- `pages/full-test-03.html` + `js/full-test-03-data.js`, built by `scripts/gen/ft3/build.py` (passage 1 in `p1.json` from the owner's text; passages 2-3 transcribed from his screenshots; every evidence and main text answer asserted against the passage). Andrea Palladio, Are Artists Liars?, Amateur Naturalists. Fixes: a missing dash in passage 1, "the artist tells", "Tanana River", Q2 wording, and the Q24-26 summary rewritten (old "He was deemed to have his victory" contradicted the passage). Answers unchanged.
- When adding a full reading test also update: `full-tests.html` card (move "NEW" tag), `reading.html` "N tests · 60 minutes" tag, `data-count="reading-full"`, `C("reading-full", N)` and the full-tests CTA in features.js, sw.js, READING_TESTS.
- Writing tasks reported 6 November: Task 1 library questionnaire (owner's picture, watermark removed, "Posrgraduate" fixed), trips by men/women 2007 (1:1 redraw, `scripts/gen/charts/trips_chart.py`: his copy had a watermark across the bars; light = women, dark = men per the owner; legend added), retirement ages 2004/2008 (owner's picture, cropped). Task 2: fuel prices, sport as big business. "Living with climate change" was already on the site (19 Nov), so it was not added again.
- Owner's image rule: use his picture; remove a watermark if possible; only if impossible redraw it 1:1.

## Owner's feedback on the test screens (7 Dec, evening) — what changed
- He was unhappy: too much empty space, start screens dark in light mode, maps too big, answers coming back after leaving, answers shown right after each mock section, and not using "the style he sent" (the plain computer-delivered IELTS look in his screenshots, not its colours or features). Don't drift from that look again.
- Listening screen (computers): "COMPACT LISTENING SCREEN" block at the end of `css/design.css`: full-width content (48px sides, text up to 1400px), no boxes around questions, small inline answer boxes showing the question number (placeholder set in `js/ielts-listen.js`), compact selects and options. Map/plan/diagram groups: `js/ielts-listen.js` wraps the picture and its questions in `.ie-mapgrid` (picture left, sticky, fits the screen; questions right).
- Start screens follow the theme: light overrides at the end of `css/design.css` (computers only; phones were already light).
- Fresh start: every test page has a head script (after the pre-paint one) that removes its autosaved answers unless the page was reloaded. Reading tests' "Save and leave" (`englisity-reading-paused-test-v1`) still restores. Gate text now says "Your answers are kept until you leave the test." New test pages copied from an existing one keep the script.
- Full mocks: listening/reading Submit saves the result WITH the answers (`answers` in `englisity-mock-results-v1`) and shows only "Your answers are saved…" + next section; no score, colours or correct answers. `EnglisityMock.complete(test)` / `reviewing(test)` (`?review=1` and all four done). The hub hides bands until all four are done, then shows them with "Review Listening/Reading answers" links (`?review=1` restores the saved answers and shows the marked test). Hub edited directly (and the sentence in `mock_pages_hub.py`). Tests updated: listening, reading, show in passage.

## Dark mode: one green (8 Dec, owner approved)
- Owner asked "is green in black odd?". Agreed fix: no dark forest-green surfaces in dark mode. Page banners (`.sec-banner`) and the home banner (`.dash-banner`) are near-black grey (#121212, border #262626) with a thin mint line on top (inset shadow), decorative circles hidden; streak box, skill icons and the Speaking mock icon grey; the Dark mode switch is mint. Mint #6ee7b7 is the only green, used for things to press or notice. Block "DARK MODE: ONE GREEN" at the end of `css/design.css`. Light mode unchanged.
- Home wording: practice tests "marked as soon as you finish"; the full mock card says "Results after all four parts, like exam day".

## Statistics page summary (9 Dec)
- Owner asked for a more convenient, more detailed stats page and chose "Summary on top" (from: summary, tabs, deeper test stats, study times). `pages/stats.html` now opens with a Summary panel: plain sentences built in the browser from the numbers (visitors vs the period before, new/returning, time and top section, tests started/finished, near-empty submissions, most started test, a ⚠ for a test started 3+ times and never finished, phone share, top source, ⚠ when 30%+ of visits leave within 15 s, feedback, ⚠ for a question wrong 80%+ of the time). The cards show ↑/↓ vs the period before.
- `/api/stats` (`worker/stats.ts`) adds `prev` (same-length period just before; null for All time or when it would start before the first recorded day, `first_day`), `tests_total` (started, finished, near_empty = under 10% right). Hardest questions now count only real attempts (score ≥ a quarter).
- Test names: `tname()` on the page shortens names and folds old/new names together (`mergeTests`). Fixed at the source too: full mock Listening/Writing/Speaking pages were tracked as "Reading: …" (`js/features.js` `mockPart`), and `js/mock-results.js` now logs finishes as "Listening: Full Mock Test 3 · Listening" (was "Full mock mock-03 listening").
- To preview the page with real data without the password: copy the `events` rows from D1 and run `handleStats` against `node:sqlite` with a tiny D1 shim (see session 9 Dec), then route `/api/stats` in Playwright to the saved JSON.
- 9 Dec, later: owner asked for a different layout; shown three mockups (A tabs, B menu on the left, C one screen) and chose A. `pages/stats.html` now has tabs Overview · Visitors · Tests · Feedback (badge = answers) · Traffic, remembered in the address (`stats.html#tests`). Overview: 5 number cards with ↑/↓, Summary + visitors-per-day chart side by side, then Time by section / Devices ring / Top pages (top 5 with "All … →" links to the right tab). The "count my own visits" box and "Lock this page" sit under every tab. Test `test_feedback_card` checks summary, arrows and tabs.
- 9 Dec: no left menu on the statistics page (owner asked): `js/features.js` skips the sidebar when the path ends in /stats(.html); the page keeps its top bar.

## Drag-and-drop summary (10 Dec)
- Owner sent a screenshot: Full Mock Test 3 Q14-18 should be a summary with numbered gaps and a "List of Words" box to drag from. `js/full-test.js` now supports a group flag `drag: true` (with `summary`, `box`, select questions whose `p` contains "______"; `br: true` on a question starts a new paragraph). Each gap is a button with a hidden `<select id="aN">` (so saving, marking, review and evidence work as before); words are draggable buttons, or tap a word then a gap (phones, keyboard); pressing a filled gap empties it; used words fade. `syncDrag()` keeps gaps and words in step after restore, submit and reset. Gap wrappers use `.dd-card`, not `.question-card` (the card style broke the inline layout). Styles: "DRAG-AND-DROP SUMMARY" block in `css/design.css`. Test: `test_drag_summary`.
- Only Mock 3 Q14-18 uses it so far (`drag`/`br` also set in `scripts/gen/mock03_reading.py`). Other summaries with a word box could use it by adding `drag: true`.
- Exam realism is LIVE (owner approved 10 Dec): exam-mode listening plays by itself once (volume only, time left, a "Start the recording" button only if the browser blocks autoplay), 2-minute check, then auto-submit; timers flash at 10 and 5 minutes.
- Full mock flow (10 Dec, owner): after each part a full-screen card shows "<Part> finished", "<Next> starts in N s" and ONE "Skip →" button (no "Stay and review", no next pill, no "your answers are saved" text). No "Try again" during a mock (body.ft-mock-test). Writing: marking runs off-screen ("Saving your answers…"), no rewrite/mark buttons; an earlier attempt is cleared when the page is opened fresh (only a reload keeps it).
- Listening: A/B/C radios sit on the same line as the letter; the bottom part bar on computers is a slim 48 px. All test pictures (maps, Task 1 charts) are WebP (lossless for charts when smaller), about 2 MB → 0.7 MB in total; listening maps load early, not lazily. Use WebP for new pictures.
- Timer: a roomy pill (6px 16px, fully rounded) that flashes red at 10 and 5 minutes. Listening check phase: one plain line "Time to check your answers 1:58" in the header; no pill, no second note, no page timers (the player alone auto-submits).
- Applies to EVERY test, not just mocks (owner, 11 Dec: "apply these changes to all"): exam mode never shows "Try again" (practice mode keeps it); the slim 48 px bottom bar is on all listening AND reading screens (full tests, mock reading, single passages); A/B/C options sit on one line; start-screen and hub icons are line SVGs, not text symbols or emoji. When adding a test or page, keep all of these.

## Design foundations (A1, 11 Dec, owner approved the audit roadmap)
- `css/tokens.css` is loaded FIRST on every page (before style.css), with a preload of `assets/fonts/inter-latin-wght-normal.woff2`. It holds colour (`--c-*`), type (`--fs-xs` 12 … `--fs-3xl` 36, minimum 12 px), spacing (`--sp-*`), corner (`--r-*`), shadow and motion tokens. Values match today's green look; new or redesigned components must use these tokens instead of new hex values.
- Inter is self-hosted (OFL, `assets/fonts/Inter-LICENSE.txt`), so every device shows the same text font. Latin-ext loads only when such characters appear.
- The indigo identity is prepared under `html[data-brand="indigo"]` but is NOT switched on anywhere until the owner approves the homepage preview.
- When bumping `?v=` versions, include `articles/*.html` too (they were left on old design.css/features.js versions until 11 Dec).

## Readable type and System theme (A3, 11 Dec)
- Nothing under 12 px anywhere (measured on all 58 pages at 390/820/1440 and in running exam screens). Block "READABLE TYPE (A3)" in design.css lists every label that was smaller; exam bar numbers and part tabs are 13 px, the listening Exit button 14 px. New labels: use `var(--fs-xs)` (12) as the floor; important text 14–16.
- Theme: Light / Dark / System. Nothing saved in `englisity-theme` = System (follows the device, changes live). The head pre-paint script on every page resolves System before the first paint (no flash). `window.EnglisityTheme.set("light"|"dark"|"system")` in `js/app.js`; the top-bar ☾/☀ button is a quick switch that saves an explicit light/dark. The menu's Settings group has the three-way control (`.sb-appear`, radiogroup, arrow keys). Tests in `test_dark_mode_and_menu` (incl. a new visitor on a dark device).
- Install the app button shows in the phone/tablet menu's Settings group when the browser offers it (still hidden on computers, as before).

## Indigo identity (LIVE since 11 Dec 2026, owner approved the preview and the logo)
- Logo: the owner's flowing-E idea, redrawn as a clean vector with a dot instead of the AI-style sparkle (`assets/englisity-mark.svg`, `-dark.svg`, winter `-winter.svg`/`-winter-dark.svg` with a snow cap; app icons and maskable PNG rendered from `docs/brand-preview/logo-app-icon.svg`; link preview `images/englisity-share.jpg?v=3`). Concepts and the redraw are on the owner's design canvas "Englisity logo concepts".
- Colours: indigo #4f46e5 / #4338ca, soft blue #2563eb, slate greys; dark mode deep navy (#0b0d17 page, #141726 cards). `css/tokens.css` holds the values. All older CSS/HTML/JS greens were converted by `scripts/gen/brand/indigo.py` (OKLCH: keeps perceived lightness so contrast is unchanged; greenish greys → slate; dark-theme rules' black/grey surfaces → navy via `navy_rewrite`). Green is KEPT only for meaning (rules whose selector/tag mentions correct, right, good, known, saved, done, complete, pass, ok, up…): correct answers, known words, saved, done, trends up. Run the script on any new file copied from an old green page.
- New colours: use the tokens, never green for brand things. "Before" screenshots are in `docs/baseline-2026-12-11/`.

## Section pages, daily question, mock feedback (11 Dec, evening, owner approved)
- Section pages: compact header (`.sec-compact`, one `.sec-facts` line instead of number cards), the CTA is the newest test not yet done, newest tests first, "Listening Test 1–5" (old "Listening Mock Test 0N" names are folded together on the stats page), `.sec-done` "✓ Done · score" marks (indigo, not green). Vocabulary hides its 0/0/0 counters for new visitors.
- Green is ONLY for correct answers and scores. Practised days on the home calendar, the New Year box and Done marks are indigo.
- Headings: Manrope was never loaded (Windows fell back to heavy Arial). Everything uses self-hosted Inter; the Google Fonts link is gone from the home page. The old neutral-grey dark layer in design.css (panels, options, timers, inputs) is navy now.
- Writing page: Task 1 / Task 2 cards first, then "Latest reported questions".
- Question of the day: `js/daily-question.js`, 72 real TFNG / YES-NO-NG questions from 13 passages, one per day from 2026-12-11, shuffled (same passage never within 7 days); then it goes round again in another order. Rebuild notes: scripts/gen/daily-questions/README.md.
- Full mocks: "How was this test?" is asked once, after all four parts are finished, never between parts (askFeedback in features.js).
- Podcast and article card titles end with one modern emoji (js/resources.js); article page titles stay plain.

## Articles from the owner (12 Dec)
- New article: articles/sindarov-world-champion.html (B2, owner's own text, facts checked against FIDE/Chess.com/ChessBase). Added one word ("showed his resilience") so every listed word appears in the text.
- Discussion questions are NOT quiz questions: they go in a separate "Talk about it" section (`.article-discuss`) after the article.
- The article's words also go into the Vocabulary section (js/vocabulary.js: new topic in TOPIC_INFO + full entries + a few QUESTIONS with unique wording). Update the data-count numbers in index.html and features.js (articles, vocab-words, vocab-topics).
- Articles copied from magazines (e.g. Reader's Digest) are not published as-is: owner's own text, permission, or our own retelling with credit.
- 22 Dec: two articles added, `horse-training-science` (C1) and `corpse-flower-livestream` (B2). The owner sent two magazine columns; these are our own articles on the same topics (own structure and wording, no quotes from the columns, a one-line credit under the text), with facts checked on the web. Two new vocabulary topics of 10 words each ("Animals and ethics", "Nature and the internet").
- Give every hand-written vocabulary question its own wording: "Choose the correct sentence." is already used, and `test_daily_vocab_quiz` fails when two questions in one day share the same text.
- Daily vocabulary quiz: each day uses its own block of 10 words, so two days in a row never share a word.

## Speaking reports list (13 Dec)
- New reported Speaking questions go in `js/speaking-reports.js` (one entry per report: date, part, topic, q, says for cue cards). The page merges them by itself: new questions join their topic, repeats only get the newer date, the "reported up to" note follows. Guide: `docs/SPEAKING-QUESTIONS.md`. Test: `test_speaking_reports`.
- No predicted or invented questions: a January–April 2027 list could not be verified in December (the season had not started). Add real reports from early January.

## Writing practice modes, exit question, daily-question colours (13 Dec)
- Every Writing practice task opens with a start screen (`js/writing-mode.js`, same look as the Reading gate, `#writingModeGate`): Practice mode (clock as a guide, AI check any time, keep writing after time) or Exam mode (no AI button while writing, "Finish" in the exam screen's bottom bar on computers / under the answer on phones; Finish or time up locks the answer and marks it with AI). The clock starts on the choice (`wm:start` event to `js/ielts-practice-write.js`, which sends `wm:timeup`); phones get their own clock (`.wm-clock`); the old optional timer is hidden in writing tasks. Test: `test_writing_modes`; other writing tests click `#wmPractice` first.
- Leaving a task asks "Your writing in this task will be deleted…" only while a task is open AND has writing (`js/writing-exit.js`). It used to ask on the task list after leaving with the browser's Back button.
- Question of the day: chosen/right answers no longer fade (disabled buttons kept at full strength); dark mode has dark green/red answer colours.

## Passage 3 singles, Full Reading Test 4, mock band wording (13 Dec, owner approved)
- `js/full-test.js` now also runs single passages: question count and numbers come from the data (e.g. 28–40), `minutes`, `back`/`backLabel` for the gate's back link, no band for under 40 questions. Pages `five-senses.html`, `science-and-filmmaking.html` (built by `scripts/gen/p3-dec13/build.py`), listed first on passage-3.html. Use this engine (not the old single-passage pages) for new passages.
- Engine also supports "Choose THREE" (a pick group with 3 questions) and headings inside a passage (`["h1", "Heading", "h"]` in `paras`).
- Full Reading Test 4 (`full-test-04`, `scripts/gen/ft4/build.py`): Culture and Thought, Eco-Resort Management Practices, The Future of the World's Languages. The owner sent no key: the key was worked out from the passages; uncertain items (Q9, Q18, Q36, Q38) were sent to him to confirm. Text fixes are listed in the build script.
- Mock hub band card: "YOUR MOCK BAND" and "ALL 4 PARTS DONE" / "N OF 4 PARTS · ROUGH GUIDE" (owner: the old "LOW/MEDIUM CONFIDENCE" wording was too close to another site).

## Writing tasks of 27 Nov – 13 Dec (14 Dec)
- 14 new Task 1 tasks (owner: publish without waiting; no watermarks; redraw only if 1:1). Watermarks were removed from his pictures, never redrawn: blue "@…" text by undoing the colour blend or turning only the blue pixels white and continuing straight lines from both sides; grey shadow text by `content-staging/writing-dec14/clean_grey.py`; the pineapple diagram and water table were cropped. Banana chart: the USA legend marker was hidden under grey text, so the × marker was copied from the chart's own line. Australian workforce title fixed ("5 countries" → "5 industries").
- Skipped: the housing estate maps (watermark covered tree/grass symbols, can't be restored 1:1), the young people's sectors table and noise pollution chart (picture did not match / no legend). Already on the site, only re-dated: waste production, Shalton, and four Task 2 questions.
- The owner resent his typed list the same day: 15 new Task 2 questions and Speaking reports added (`js/speaking-reports.js`), Task 1 instructions switched to his wording. Four cue cards came without 'You should say' points (family member to work with, place when bored, a law to change, childhood friend): skipped (every card needs 3+ points); their Part 3 questions were added. 'Person good at learning languages' matches an existing card, so it only got the new date.
- Pineapple diagram says "ethaline" (should be ethylene); the study-abroad table is total spending and the bars are weekly averages. Both noted in the task's `data` line.

## Own domain englisity.com (16 Dec)
- Bought by the owner in the same Cloudflare account (auto-renew on). `wrangler.jsonc` has `routes` with `custom_domain: true` for englisity.com and www.englisity.com; `workers_dev` stays on.
- `worker/move.ts` (runs first for every request: `run_worker_first: true`): www → 301 to englisity.com; on the old workers.dev address the API and audio keep answering, files and search engines get a 301 to the same path, and a browser's FIRST page visit gets a tiny page that packs its `englisity-*`/`atlas-*` localStorage (not the stats password or session id) into the URL fragment and opens `englisity.com/_move`, which copies keys in without overwriting and continues to the same page (localStorage belongs to one address, so a plain redirect would have looked like lost progress). A cookie `englisity-moved=1` makes later visits plain 301s. Tests in `tests/test-worker.mjs`.
- Link previews (`og:url`, `og:image`) point to englisity.com. Students who "installed" the app from the old address may need to add it again from englisity.com.

## Winter, bigger (16 Dec, owner: "make it bigger and more noticeable", applied without a preview at his request)
- Home banner 15 Dec – 10 Jan: night sky with stars, snowy hills (`.dash-hills`), banner snow on every visit and all the time; live countdown "15 days · 4 h · 1 min until 2027" (`#dashCount`, ticks every 20 s, becomes "Happy New Year!" at midnight); "New Year challenge · N of 10 tests before 2027" bar in the banner (`#dashNY`, counts `englisity-history-v1` entries since 1 December). Styles: "WINTER, BIGGER" block at the end of design.css.
- `js/winter.js` (loaded by features.js on winter days): snow canvas over calm pages only (home, section lists, articles, progress; never test pages, exam screens, an open writing task, the speaking mock or the vocabulary quiz; 22/38/55 flakes by screen width; off for reduced motion; paused when the tab is hidden), a "❄ Snow On/Off" switch in the menu's Settings (localStorage `englisity-snow`), fireworks at midnight with the home page open and on the first home visit of 1–3 January (`englisity-fireworks-day`). Frosty streak card in the menu.
- Test: `test_winter_touches` (countdown, challenge bar, hills, snow every visit, Snow off switch, no snow on a test page).
- After 10 January everything switches off by date; next winter update the year texts.

## Test lists side by side (16 Dec, owner approved a preview)
- `pages/listening.html`: the test cards sit in `<div class="lt-grid">`; each card has `.lt-head` (h3 + number badge) at the top; "PRACTICE TEST" tag removed. Passage 1/2/3 lists (`#testGrid`) use the same 3/2/1-column grid. CSS block "TEST LISTS SIDE BY SIDE" in design.css. When adding a listening test, copy an existing card inside `.lt-grid`.

## Search engines (16 Dec)
- `sitemap.xml` (every public page except stats, short URLs without .html, lastmod from git) and `robots.txt` (blocks /api/, /pages/stats, /_move) at the root. Every page has `<link rel="canonical">` and `og:url` with the short englisity.com URL. When adding a page: add its canonical tag and a line in sitemap.xml.
- The owner was asked to add englisity.com to Google Search Console and Bing Webmaster Tools and submit the sitemap.

## Statistics: count everything, full test time (17 Dec, owner)
- Owner: "track everything, even automated programs". `js/features.js` no longer skips "Do Not Track" or automated browsers; automated ones send `bot:true` (and headless/bot user agents are detected in `worker/stats.ts` `deviceOf`), stored as device `bot`, shown as "Automated" on the stats page. Only the owner's own devices ("don't count my visits") and the stats page are left out. Test in tests/test-worker.mjs.
- Active time: during a test (between `Track.start` and `Track.finish`) every visible 15 s counts, even without touches (a friend's 59-minute Full Reading Test 4 on a phone had been recorded as ~9 minutes). Elsewhere the idle limit is 3 minutes (was 1). Data before 17 Dec undercounts test time.

## Phone timer on older single passages (17 Dec)
- Owner: no timer in Life on Mars practice mode. On phones every older single passage (`js/ielts-screen.js` pages) lost its timer: it was moved into the exam top bar, which only shows on ≥900px. Now the timer moves there only on computers (and back on resize), and on phones it is a fixed "Time 19:58" pill bottom-left during a test (CSS "PHONE TIMER ON OLDER SINGLE PASSAGES"; covers `#readingTimer` and Redwoods' `.timer`). Test: `test_phone_passage_timer`.

## Winter banners on every page (20 Dec, owner: "I need consistency")
- While `html.snowcap` is on (15 Dec – 10 Jan, set by features.js) every section banner (`.page-hero.sec-banner`) has the home banner's night sky, stars (::before) and snowy hills (::after); the old decorative circles on those pseudo-elements are reset. CSS block "WINTER BANNERS ON EVERY PAGE". After 10 January all banners are indigo again together.

## Full Reading Test 5 (20 Dec)
- `full-test-05` (`scripts/gen/ft5/build.py`): Health in the Wild, Speaking of Nothing, Changes to the Soviet Union's Working Week; owner's key. Passage 3 headings: owner's sheet marked Paragraph C as the example, but heading vi and Paragraph E had no question, so E is the example (vi) and Q29 (C, iii) is a normal question. Q14–19 "Paragraph 14…19" fixed to A…F; split words joined. Listed in full-tests.html (NEW), counts 5, sitemap, sw, READING_TESTS, home Latest.
- Fixed a regression from 17 Dec: the phone timer pill CSS matched the full-test engine's `#readingTimer` too and hid its timer behind the Part bar on phones (Full Reading Tests, newer passages, mock Reading) for 3 days. The pill now only applies to `main.test-main:not(#fullTest)`. `test_phone_passage_timer` checks both engines and that nothing covers the timer.

## Question numbers only (20 Dec, owner)
- Question labels show just the number ("13"), not "13 QUESTION 13" / "Question 13". `js/full-test.js` writes the number (aria-label "Question N"); `js/features.js` `tidyQNums` rewrites any `.question-card .question-number` that says "Question(s) N" on every page, including cards drawn later ("Questions 19 and 20" → "19–20"). The old CSS `::before` copy is off; phones show a small round badge. CSS block "QUESTION NUMBERS ONLY". Test: `test_question_numbers`. New page scripts may keep writing "Question N"; it is tidied automatically.
- Also fixed: Life on Mars Q27–31 group was labelled "TRUE / FALSE / NOT GIVEN" but is YES / NO / NOT GIVEN.

## ERR_FAILED on phones: no more redirects for .html pages (20 Dec)
- A visitor's phone showed ERR_FAILED on englisity.com/pages/reading.html. Cause: the assets layer answers "/x.html" with a 307 to "/x"; the service worker precached and stored those redirected responses, and Chrome rejects a redirected response served for a page visit (seen when the network blips, e.g. mobile data / Telegram's browser).
- Fix: `worker/index.ts` `servePage` serves "/x.html" directly from "/x" (200, no redirect; "/index.html" → "/"); `sw.js` never stores redirected/non-basic responses and cleans any it finds (`clean()`, `storable()`), installs file by file (one failure no longer breaks install), cache v138 so old caches are deleted. Worker tests cover it.


- 20 Dec 2026: AI limits per device per day lowered (owner agreed): writing 3 (DAILY.device in worker/writing-check.ts), speaking 4 credits (SPEAK.deviceVoice; a full mock costs 4, one answer 1). Per-address limits (12 / 16) and the site-wide daily cap are unchanged. GET /api/ai-left?vid= returns what is left; js/writing-ai.js and js/speaking-ai.js show "N AI checks left today" (.ai-left) under each AI button, and before the laptop exam-bar button (.ie-pbar .ai-left-bar). The local test server in tests/test-site.py answers /api/ai-left with full allowances.

## Every test follows light/dark (21 Dec, owner chose)
- Owner chose: every test follows the student's light/dark setting, on laptops too (before, laptop Reading/Listening/Writing exam screens were forced white while phones followed the setting). The theme swaps in `js/ielts-listen.js`, `ielts-screen.js`, `ielts-write.js`, `ielts-practice-write.js` and the "test screen is always white" CSS are gone.
- Listening/Writing exam CSS now uses `var(--ie-bg,#fff)`, `--ie-field-line`, `--ie-ph`, `--ie-good/--ie-bad`, `--ie-low`; dark values in the block "DARK MODE IN EVERY TEST" at the end of `css/design.css` (same navy as the Reading screen). Charts and maps stay on white. New exam styles: use these variables, never a fixed #fff. Test: `test_every_test_follows_theme` (laptop, light + dark, 8 screens).


## Design polish (21 Dec, owner approved all 7 items)
- One banner colour all year: every `.dash-banner` and `.page-hero.sec-banner` uses the navy-to-indigo sky (dark mode: deep navy). Winter only adds stars, hills and snow. The small pill above section titles is hidden (it repeated the title). CSS block "DESIGN POLISH" at the end of design.css.
- Phones (≤600px): short banners (23px title, no CTA note, small hills) so tests show on the first screen.
- No repeated labels: Writing CTA is "Browse writing tasks" (heading "Choose a writing task" stays); home skills heading is "Choose a skill" (button "Practise one skill" stays).
- One start screen: `js/features.js` ("Start screens") puts Exam mode first and names the choices "Exam mode" / "Practice mode" on every Reading gate (`#examModeButton`/`#practiceModeButton`), and gives Listening gates (`#modeScreen`, `#exam`/`#practice`) the Reading card look (icon, line, tag; logo tile on laptops). Ids and handlers are unchanged.
- Vocabulary tabs: 3 × 2 grid on phones (≤760px).
- Laptop home: no gap above Question of the day; for a new visitor the streak card is a slim strip under the question.
- My progress for a new student: "Start here" (#pgEmpty, four `.pg-step` links + a labelled Example band overview + full mock button) instead of empty rings; Habits hidden while everything is 0.
- Test: `test_design_polish`.

## Dark mode: neutral grey (21 Dec, owner approved)
- Owner felt dark mode was odd (all navy, washed-out lilac buttons, white hills). Now: page, cards, menu and borders are near-neutral charcoal (same lightness as before, so contrast is unchanged); filled buttons are strong indigo #5753e6 with white text; banners keep the navy-purple sky; snowy hills are faint (opacity .18) in dark mode; Listening number tiles are dark.
- Converted by `scripts/gen/brand/charcoal.py` (only rules whose selector mentions "dark"; right/wrong/known/banner/streak/winter rules keep their surface colours). Run it on any new page copied from an old navy one. New dark styles: use neutral greys, not navy; lilac (#a5b4fc) only for text and links.

## Server code in TypeScript (22 Dec, owner approved)
- All of `worker/` is `.ts` in strict mode; shared types are in `worker/types.ts` (`Env` = bindings and secrets; everything except ASSETS is optional, so check before use). Behaviour did not change: the bundle built from the `.ts` files was identical to the old one apart from comments.
- No build step: Cloudflare (`wrangler.jsonc` `main: worker/index.ts`) and Node 22.18+ (`node tests/test-worker.mjs`) read `.ts` directly. Import with the `.ts` ending and use only type syntax that can be stripped (no `enum`, no `namespace`); the type check enforces this.
- `worker/package.json` is only for the type check and deliberately not in the root, so the Cloudflare deploy installs nothing extra. GitHub's static-checks job runs it on every push.
- Next, separately: Astro for the pages.

## Passage 2 single test: ART (22 Dec)
- `pages/art.html` + `js/art-data.js`, built by `scripts/gen/p2-dec22/build.py` from the owner's text, questions and key (he has permission to use the text). Numbered 14–26 like the other Passage 2 tests; text and question fixes are listed in the build script. First Passage 2 single on the `js/full-test.js` engine.
- `js/full-test.js` data can now have `glossary` (word in lower case → simple meaning). Practice-mode look-up shows it first ("In this passage"), for names and words the online dictionary misses. Test: `test_passage_glossary`.

## Start screens: "Practice mode" was invisible (22 Dec)
- On laptops in light mode the "Practice mode" title was white on white on all 21 Reading and 8 Listening start screens. Fixed in the light start-screen block of design.css (both `#practiceModeButton *` and `#modeScreen .mode-choice strong`). Test: `test_gate_text_visible` measures the contrast on every start screen, laptop and phone, light and dark.

## Full check (22 Dec)
- Listening exam mode (`js/ielts-listen.js`): it now starts in the same moment as the click (before, a recording that ended at once could be missed) and the 2-minute checking time follows the clock instead of counting ticks, so a slowed-down background tab gets no extra time. The test looked at a fixed 1.2 s, too tight for a slow computer: the likely cause of the on-and-off "no 2-minute checking time" failure on GitHub (never seen directly). It now waits for the countdown itself. Test: `test_full_mock_test`.
- English fixed (answers unchanged): Full Reading Test 2 Passage 1 (passage and Q1, 2, 4, 5, 7–13), Test 5 Q26, single sentences in Tests 1, 3, 4, Mock 3 Reading, Five Senses, Halley VI, Power from the Sea, Redwoods, and the climate, cancer and AI articles. Data files and build sources were changed together (Mock 3 has only the data file).
- `pages/about.html` no longer says that "Do Not Track" visitors are not counted (untrue since 17 Dec).

## Astro (22 Dec, owner approved the plan)
- Astro builds the site into `dist/` (`npm ci && npm run build`), and only `dist/` is published. `public/` is copied as it is: `css/`, `js/`, `images/`, `assets/`, `sw.js`, `sitemap.xml` and so on. Paths like `js/…` or `css/…` in the older notes above now mean `public/js/…`, `public/css/…`.
- Cloudflare runs `npm run build` through `build.command` in `wrangler.jsonc`. If the build fails, nothing is published and the live version stays.
- `check-site.py`, `test-site.py` and `check-external-links.py` read `dist/`, so build first.
- `astro` is pinned in the root `package.json`. Do not add `wrangler` there: with it `npm ci` fails (npm 10 lock-file bug), and Cloudflare brings its own. `.node-version` sets Node for Cloudflare and GitHub.
- The old copy at tokhirovs112-sudo.github.io/ielts-atlas only shows the README now (`_config.yml` keeps GitHub from failing on the Astro files); the owner confirmed on 22 Dec that nobody uses it.
- Scripts in `scripts/gen/` and `scripts/audit/` still have the old folder layout inside; change their paths before running one.
- Pages are `src/pages/**.astro`, one file per address. The frame every page shares (page settings, link preview, theme script, styles, visit counter) is `src/layouts/Page.astro`; the top bar is `src/components/TopBar.astro`. Page titles, descriptions and the highlighted menu item are set at the top of each page file. The canonical tag and `og:url` come from `path`.
- `?v=` versions live in one place, `src/data/versions.ts`: change the number there, not in the pages, and the same line in `public/sw.js`. In a page, write `src={asset("../js/name.js")}`.
- In `.astro` files every `<script>` and `<style>` keeps `is:inline`, so Astro leaves it exactly as written. Every tag must be closed, and a literal `{` in text must be written `&#123;`. Text given to a template (`heading="Sport & Achievement"`) is used as written: type `&`, not `&amp;`.
- Test templates (a new test = one short page file, no copied screens): `src/layouts/ReadingTest.astro` (js/full-test.js engine: full tests, mock Reading, newer single passages), `ListeningTest.astro` (tests 2-5 and mock Listening; answers, pairs and evidence at the top of the page file, engine in `src/scripts/listening-engine.js`), `MockWriting.astro` and `MockSpeaking.astro` (only the tasks and questions are in the page file). Listening Test 1 has its own older engine and stays a page of its own. `store` in a listening page is the browser's storage name: never change it for a live test.
- Articles: `src/layouts/Article.astro` holds the banner, quiz button and scripts, so a new article is its text plus a few settings (steps for the quiz and words are still in "Article learning system" above; the quiz button is static HTML from the layout). Styles of its own go in `<Fragment slot="head">`; without them it gets the plain look.
- Older single passages: `ExamPassage.astro` (Halley VI, Life on Mars, Seeing in the Sea) and `SimplePassage.astro` (Dolls, Foot Pedal Irrigation, Herding). Use `ReadingTest.astro` for new passages. Pages that exist once (Writing, Speaking, Vocabulary, My progress, statistics, passage lists and so on) keep their own content inside `Page.astro`.
- `check-site.py` also fails when a `?v=` in `sw.js` differs from the one the pages use.

## Moving between pages is faster (22 Dec)
- Cause: every script, stylesheet, font and picture was checked with the server again on every page (Cloudflare's default `max-age=0`), and `sw.js` held each answer back until its offline copy was saved. The Astro move was not the cause: same speed before and after it.
- `worker/index.ts` `keepFor`: fonts are kept 30 days; pictures and css/js with `?v=` 1 day. Pages, `sw.js` and css/js without `?v=` are checked every time. So after changing a css/js file ALWAYS change its version in `src/data/versions.ts` (`mobile.css`: in `js/app.js`; `winter.js` and `feedback.js`: in `js/features.js`), or students can see the old file for a day or more. A replaced picture needs a new file name or a `?v=`.
- `sw.js`: `keepCopy()` saves offline copies in the background; navigation preload is on; the install re-checks files instead of downloading them all again.
- `src/layouts/Page.astro` has speculation rules (Chrome, Edge, Android): the next page is downloaded when a student points at or touches its link. Prefetch only, never prerender: prerender would run the page's scripts and count visits that did not happen.

## Full Reading Test 6 (23 Dec)
- `full-test-06` (`scripts/gen/ft6/build.py`, run from the repo root): Traditional Farming in Zambia's Luapula Province, Babies Cry in Their Mother Tongue, Ancient Rome; owner's text, questions and key. Four answers in his key contradicted the passage and were changed: Q1 need, Q4 series of ridges, Q6 A (Fish), Q11 NOT GIVEN. Text fixes (missing words, missing paragraph letter I) are listed in the build script.

## Full Mock Test 4 (23 Dec)
- `mock-04-*`: Reading data built by `scripts/gen/mock04/build.py` (Building a Castle, A Study of Western Celebrity, Some Views on the Use of Headphones; no key came with it, so the key was worked out from the passages; text fixes are listed in the build script). Listening: farm centre, student vacation jobs, voice training, food safety standards; the owner's key was checked against the recording: only Q10 changed (SH12LLQ → SH12 1LQ). Writing Task 1 is the urban residents tables (also a practice task, same picture; as printed, two 1980 rows do not add up to 100). Speaking: the "You should say" points were written for this test at the owner's request.
- Flow charts (23 Dec, owner sent the original picture of Q8–13 and wants ours to look like it): `js/full-test.js` group key `flow` draws boxes with arrows, e.g. `"flow": [[8, 9], [10], "text without a box", {"split": [[12], [13]]}]`. CSS block "FLOW CHART"; test: `test_flow_chart`. Use it for every new flow chart.

## Cozy questions (23 Dec, owner: "make it cozier", like the printed paper)
- Every Reading test: question text 15 px and normal weight (was 16.5 px and semi-bold on laptops), passage 15.5 px on laptops, no dividers or boxes around questions, instructions in italics on laptops. One CSS block, "COZY QUESTIONS", at the end of `design.css`; `--q` is the question size and "Aa Text size" raises it to 18 px. Fields stay 16 px on phones (iPhones zoom in otherwise).
- `js/full-test.js`: matching questions get `.q-row` (number, text, drop-down on one line; `.q-long` when the drop-down lists whole headings; on phones a long statement has its drop-down underneath). A group with `summary` whose kind is SUMMARY COMPLETION (or none) is drawn by `renderSummary` as one paragraph with the gaps inside, so write its questions as sentences that follow each other. NOTE, TABLE and FLOW-CHART groups keep one line per question.
- Gaps in a summary use `.sm-card`, not `.question-card`. Test: `test_cozy_questions`. Redwoods has its own older question layout and only got the smaller passage text.

## Vocabulary matching game (23 Dec)
- Vocabulary has a Games tab (`#games`, `js/vocab-games.js`; styles in the head of `src/pages/pages/vocabulary.astro`): two boards of five words, 90 seconds or no clock, best result in `englisity-vocab-games-v1`. It reads words and saves results only through `window.EnglisityVocab` in `js/vocabulary.js`.
- A wrong match sends the word to Learning, due today; a word left when time runs out only becomes due (it is not taken off Memorized). The mixed game starts with due words, so missed words come back; matched first time, a due word moves on in the flashcard schedule. The game does not touch the streak and is not saved as a test result.
- When adding vocabulary words: if a meaning is close to that of another word, add both ids to a line of `TOO_CLOSE` in `js/vocab-games.js`, so they never share a board. Test: `test_vocab_game`.

## Show me why (23 Dec, owner chose it from the interactive ideas)
- `js/reading-exit.js`: after marking, a wrong answer can be clicked anywhere (number, text, box, "Show me why" button, "Review these questions" numbers; on laptops also its red number in the bottom bar). The passage scrolls to the evidence (strong yellow) and its whole sentence (soft yellow), and a card (`.evidence-chip.why`) shows the student's answer, the correct one, the reason (`why` in the data) and ‹ / "Next mistake". The score box gets a "Show me why · N mistakes" button (`.why-start`). Right answers keep the small "Show in passage" bar.
- It works from the feedback every engine draws (`.question-feedback.incorrect`, id `f12` or `feedback12`), so a new test needs nothing extra. `js/full-test.js` adds the question and the options' words (`data-prompt`, `data-yours`, `data-right`) and `window.EnglisityFullTest.turnTo`. NOT GIVEN answers say that no sentence answers the question and light up the closest part.
- Redwoods has no per-question feedback, so it does not have this. Test: `test_show_me_why`.

## Today's plan (home page, 23 Dec, owner asked for it)
- `js/daily-plan.js` draws the card under the banner (`#plan`): 1. Question of the day, 2. daily vocabulary quiz, 3. a Speaking card or a short article, taking turns by date (doing the other one instead also counts). It starts again at the student's own midnight. Styles: "TODAY'S PLAN" at the end of design.css.
- A task ticks when it is finished, whatever the score: `EnglisityPlan.done("qod" | "vocab" | "speaking" | "article")` is called from the home page, `vocabulary.js`, `speaking.astro` (recording of 20 s or more) and `article-learning.js` (after the 5 questions). `EnglisityPlan.strip(host)` adds the "2 of 3 done, next: …" line.
- Saved in `englisity-plan-v1` `{date, done, days}`; `days` also fills the home calendar and the winter badges. Every finished task counts for the streak, so finishing the vocabulary quiz below 8/10 now does too (its texts say so).
- `ARTICLES` holds only articles of up to about 900 words: add new short ones there. `speaking.html#today` opens the Part 2 card of the day.
- On phones the plan now comes before the four skills. Test: `test_todays_plan`.

## Listening Test 6 (24 Dec)
- `listening-test-06`: poppy reserve, Iron Age village, jobs of the future, health on the night shift. Audio `listening-mock-06.mp3` (mono 80 kbps from the owner's file). No key came with it: the answers were worked out from his transcript and checked against the recording. Doubtful: Q31 ("the number of"; the printed line had lost its first word, "increase" was restored) and Q40 (friends / peer group, both accepted).
- Text fixes: "stage" → "sage", "employees's" → "employees’", "Close- up" → "Close-up", "24-hour shopping/services" → "24-hour shops/services", and two notes that had run together were split.
- Side by side (owner: "yonma yon"): `.side-by-side` puts the answer box (`.sbs-box`) next to its questions (`.sbs-main`) from 700 px wide, and on top of them on phones. Notes (`.nt`), gaps inside a line (`.nt-gap`) and multiple choice without boxes on phones (`.nt-mcqs`) are in the same CSS block at the end of `design.css`. Use them for every new listening test: the page file shows how to write notes as plain lines with `{31}` for a gap. Test: `test_listening_side_by_side`.

## Quick start: 5-minute level test (25 Dec, owner approved the idea)
- Why: most new visitors opened one page and never tried a test. The owner chose look B of three ("Question first"): the home banner of a new student (`.dash-banner.is-new`, `#dashQuick`) is only a headline and the first question. No date, greeting, countdown or New Year challenge until a test is finished (any history, mock part or level test): then the usual banner is back.
- The home page's answers are links to `pages/level-test.html#first-<n>`, which opens at question 2. The question is written twice (`src/pages/index.astro` and `js/level-test.js`): change both.
- `pages/level-test.html` + `js/level-test.js`: full screen on the night-blue sky, no menu or footer (`features.js` skips both). 6 vocabulary questions (site words in new sentences) and 6 reading questions copied exactly from Full Reading Tests 4, 5, 6 and Five Senses. If one of those changes, change it here too (`test_level_test` compares them).
- Right answers → level: 0-4 A2, 5-7 B1 (band 4-5), 8-10 B2 (5.5-6.5), 11-12 C1 (7+). These limits are a judgement, not measured, so the page says "rough level" and "not an IELTS score". One next step per level (`LEVELS`).
- Saved in `englisity-level-v1`. It counts as "Quick start: level test" on the stats page, in My progress (never as a Reading result), for the streak and the New Year challenge. No "How was this test?" card after it.
