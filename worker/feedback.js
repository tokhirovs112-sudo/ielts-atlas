// Student feedback after a test (js/feedback.js).
// POST /api/feedback ← {vid, item, path, rating: bad|ok|great, reasons[], comment, score, total, exam}
// Saved in the STATS database (table feedback) and sent to the owner's Telegram (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID).
// feedbackSummary() adds the totals to /api/stats for the owner's stats page.

const RATINGS = { bad: "😞 Bad", ok: "😐 OK", great: "🤩 Amazing" };
const ID = /^[a-z0-9]{8,40}$/;
const PER_DEVICE_PER_DAY = 30;
const dayOf = ms => new Date(ms + 5 * 3600 * 1000).toISOString().slice(0, 10);
const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status,
  headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store" }
});
const esc = s => String(s).replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
const text = (v, n) => String(v ?? "").replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, "").trim().slice(0, n);

const SCHEMA = [
  "CREATE TABLE IF NOT EXISTS feedback (id INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER NOT NULL, day TEXT NOT NULL, vid TEXT NOT NULL, item TEXT, path TEXT, rating TEXT NOT NULL, reasons TEXT, comment TEXT, score INTEGER, total INTEGER, exam INTEGER, device TEXT, country TEXT)",
  "CREATE INDEX IF NOT EXISTS idx_feedback_day ON feedback(day)",
  "CREATE INDEX IF NOT EXISTS idx_feedback_vid_day ON feedback(vid, day)"
];
let ready = false;
export async function ensureFeedbackSchema(db) {
  if (ready) return;
  await db.batch(SCHEMA.map(s => db.prepare(s)));
  ready = true;
}

export async function handleFeedback(request, env) {
  if (request.method !== "POST") return json({ error: "method-not-allowed" }, 405);
  const origin = request.headers.get("Origin");
  if (origin && new URL(origin).host !== new URL(request.url).host) return json({ error: "forbidden" }, 403);
  let d;
  try {
    const raw = await request.text();
    if (raw.length > 8000) return json({ error: "too-large" }, 413);
    d = JSON.parse(raw);
  } catch { return json({ error: "bad-request" }, 400); }
  if (!d || typeof d !== "object" || !RATINGS[d.rating]) return json({ error: "bad-rating" }, 400);
  if (d.website) return json({ ok: true }); // hidden field filled in: a bot
  const vid = ID.test(String(d.vid || "")) ? d.vid : "anon";
  const reasons = (Array.isArray(d.reasons) ? d.reasons : []).map(r => text(r, 60)).filter(Boolean).slice(0, 10);
  const row = {
    item: text(d.item, 140) || "Unknown test",
    path: text(d.path, 140),
    rating: d.rating,
    reasons: reasons.join(" | "),
    comment: text(d.comment, 1500),
    score: Number.isFinite(+d.score) ? Math.round(+d.score) : null,
    total: Number.isFinite(+d.total) ? Math.round(+d.total) : null,
    exam: d.exam ? 1 : 0
  };
  const ua = request.headers.get("User-Agent") || "";
  const device = /iPad|Tablet/i.test(ua) ? "tablet" : /Mobi|iPhone|Android/i.test(ua) ? "phone" : "computer";
  const country = (request.cf && request.cf.country) || "";
  const now = Date.now(), day = dayOf(now);

  if (env.STATS) {
    try {
      await ensureFeedbackSchema(env.STATS);
      if (vid !== "anon") {
        const n = await env.STATS.prepare("SELECT COUNT(*) AS n FROM feedback WHERE vid = ? AND day = ?").bind(vid, day).first("n");
        if (n >= PER_DEVICE_PER_DAY) return json({ error: "limit" }, 429);
      }
      await env.STATS.prepare("INSERT INTO feedback (ts, day, vid, item, path, rating, reasons, comment, score, total, exam, device, country) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)")
        .bind(now, day, vid, row.item, row.path, row.rating, row.reasons || null, row.comment || null, row.score, row.total, row.exam, device, country || null).run();
    } catch (e) { /* still try Telegram */ }
  }

  if (env.TELEGRAM_BOT_TOKEN && env.TELEGRAM_CHAT_ID) {
    const lines = [`<b>Feedback: ${RATINGS[row.rating]}</b>`, `<b>Test:</b> ${esc(row.item)}`];
    if (row.total) lines.push(`<b>Score:</b> ${row.score}/${row.total}${row.exam ? " · exam mode" : ""}`);
    else if (row.exam) lines.push("<b>Mode:</b> exam");
    if (row.reasons) lines.push(`<b>${row.rating === "great" ? "Especially good" : row.rating === "bad" ? "What was bad" : "Picked"}:</b> ${esc(reasons.join(", "))}`);
    if (row.comment) lines.push("", esc(row.comment));
    lines.push("", `<i>${esc(row.path)} · ${device}${country ? " · " + esc(country) : ""}</i>`);
    const api = (env.TELEGRAM_API || "https://api.telegram.org").replace(/\/$/, "");
    try {
      await fetch(`${api}/bot${env.TELEGRAM_BOT_TOKEN}/sendMessage`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ chat_id: env.TELEGRAM_CHAT_ID, text: lines.join("\n").slice(0, 4000), parse_mode: "HTML", disable_web_page_preview: true })
      });
    } catch { /* saved anyway */ }
  }
  return json({ ok: true });
}

// Totals for the stats page: ratings per test, most-picked reasons, latest comments.
export async function feedbackSummary(db, from, exclude) {
  await ensureFeedbackSchema(db);
  const q = (sql, ...a) => db.prepare(sql).bind(...a);
  const [totals, perTest, reasons, latest] = await db.batch([
    q("SELECT COUNT(*) AS n, SUM(rating='bad') AS bad, SUM(rating='ok') AS ok, SUM(rating='great') AS great FROM feedback WHERE day >= ?1 AND vid IS NOT ?2", from, exclude),
    q("SELECT item, COUNT(*) AS n, SUM(rating='bad') AS bad, SUM(rating='ok') AS ok, SUM(rating='great') AS great FROM feedback WHERE day >= ?1 AND vid IS NOT ?2 GROUP BY item ORDER BY bad DESC, n DESC LIMIT 40", from, exclude),
    q("SELECT rating, reasons FROM feedback WHERE day >= ?1 AND vid IS NOT ?2 AND reasons IS NOT NULL LIMIT 5000", from, exclude),
    q("SELECT ts, item, rating, reasons, comment, score, total, device FROM feedback WHERE day >= ?1 AND vid IS NOT ?2 ORDER BY ts DESC LIMIT 40", from, exclude)
  ]);
  const count = { bad: {}, great: {} };
  for (const r of reasons.results || []) {
    if (!count[r.rating]) continue;
    for (const x of String(r.reasons).split(" | ").filter(Boolean)) count[r.rating][x] = (count[r.rating][x] || 0) + 1;
  }
  const top = o => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([reason, n]) => ({ reason, n }));
  return {
    totals: (totals.results && totals.results[0]) || {},
    per_test: perTest.results || [],
    bad_reasons: top(count.bad), good_reasons: top(count.great),
    latest: latest.results || []
  };
}
