// "How was this test?" card, shown after a finished test, quiz or AI check (called from EnglisityTrack.finish in js/features.js).
// Step 1: Bad / OK / Amazing. Step 2: Bad → what exactly was bad; Amazing → what was especially good; OK → what would make it better.
// Sent to /api/feedback (worker/feedback.js): saved for the stats page and sent to the owner's Telegram.
// Asked once per test, at most once an hour, never while a test is running; after two closed cards in a row it waits a week.
(() => {
  "use strict";
  if (window.EnglisityFeedback) return;
  const KEY = "englisity-feedback-v1";
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } };
  const write = s => { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) {} };
  const base = (document.currentScript && document.currentScript.src) || location.href;
  const img = n => new URL("../assets/emoji/" + n + ".webp", base).href;
  const HOUR = 3600e3, WEEK = 7 * 24 * HOUR;

  const kindOf = (item, path) => {
    const t = (item + " " + path).toLowerCase();
    if (/speaking/.test(t)) return "speaking";
    if (/writing/.test(t)) return "writing";
    if (/listening/.test(t)) return "listening";
    if (/vocab|article/.test(t)) return "quiz";
    return "reading";
  };
  const REASONS = {
    bad: {
      reading: ["Questions were wrong or unclear", "Answer key was wrong", "Too hard", "Too easy", "Hard to use on my device", "Something didn't work", "Other"],
      listening: ["Audio problem", "Questions were wrong or unclear", "Answer key was wrong", "Too hard", "Too easy", "Something didn't work", "Other"],
      writing: ["The AI mark was unfair", "The AI feedback wasn't useful", "The task was unclear", "Something didn't work", "Other"],
      speaking: ["The AI mark was unfair", "The AI feedback wasn't useful", "Recording didn't work", "Questions were unclear", "Something didn't work", "Other"],
      quiz: ["Questions were wrong or unclear", "Answer key was wrong", "Too hard", "Too easy", "Something didn't work", "Other"]
    },
    great: {
      reading: ["Felt like the real exam", "Good explanations", "Easy to use", "Right level of difficulty", "Show in passage helped", "Other"],
      listening: ["Felt like the real exam", "Clear audio", "Easy to use", "Right level of difficulty", "Transcript helped", "Other"],
      writing: ["Useful AI feedback", "Fair mark", "Felt like the real exam", "Easy to use", "Other"],
      speaking: ["Useful AI feedback", "Fair mark", "Felt like the real exam", "Easy to use", "Other"],
      quiz: ["I learned new words", "Good explanations", "Easy to use", "Right level of difficulty", "Other"]
    }
  };
  const FACES = [["bad", "Bad"], ["ok", "OK"], ["great", "Amazing"]];

  let card = null, ctx = null, rating = null, sent = false;

  function ask(info) {
    try {
      const item = String(info && info.item || "").slice(0, 140);
      if (!item || card) return;
      // automated browsers (the site's own tests) only see it when they ask for it
      try { if (navigator.webdriver && !localStorage.getItem("englisity-feedback-force")) return; } catch (e) {}
      const s = read(), now = Date.now();
      s.asked = s.asked || {};
      if (s.asked[item]) return;
      if (s.last && now - s.last < HOUR) return;
      if (s.pauseUntil && now < s.pauseUntil) return;
      ctx = { item, score: info.score, total: info.total, exam: !!info.exam, path: location.pathname.slice(0, 140), kind: kindOf(item, location.pathname) };
      s.asked[item] = now; s.last = now;
      const keys = Object.keys(s.asked); if (keys.length > 300) keys.slice(0, keys.length - 300).forEach(k => delete s.asked[k]);
      write(s);
      show();
    } catch (e) {}
  }

  function show() {
    rating = null; sent = false;
    card = document.createElement("section");
    card.className = "fb-card";
    card.setAttribute("aria-label", "Feedback on this test");
    card.innerHTML =
      '<button type="button" class="fb-x" aria-label="Close">×</button>' +
      '<div class="fb-step1"><h2 class="fb-h">How was this test?</h2><p class="fb-sub"></p>' +
      '<div class="fb-faces" role="group" aria-label="Rate this test">' +
      FACES.map(([v, l]) => '<button type="button" class="fb-face" data-v="' + v + '" aria-pressed="false"><img src="' + img(v) + '" alt="" width="56" height="56" decoding="async"><span>' + l + '</span></button>').join("") +
      '</div></div><div class="fb-step2" hidden></div>';
    card.querySelector(".fb-sub").textContent = ctx.item.replace(/^AI (writing|speaking) check: /i, "AI-marked $1: ");
    document.body.append(card);
    requestAnimationFrame(() => card.classList.add("in"));
    card.querySelector(".fb-x").addEventListener("click", close);
    card.querySelectorAll(".fb-face").forEach(b => b.addEventListener("click", () => pick(b.dataset.v)));
  }

  function pick(v) {
    rating = v;
    card.classList.add("picked");
    card.querySelectorAll(".fb-face").forEach(b => { const on = b.dataset.v === v; b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); });
    const step = card.querySelector(".fb-step2");
    const list = v === "ok" ? [] : REASONS[v][ctx.kind] || REASONS[v].reading;
    const q = v === "bad" ? "What exactly was bad?" : v === "great" ? "What was especially good?" : "What would make it better?";
    const ph = v === "bad" ? "Tell us more, e.g. which question number" : v === "great" ? "Tell us more (optional)" : "Your idea (optional)";
    step.innerHTML = '<p class="fb-q" id="fbQ">' + q + (list.length ? ' <small>Pick all that apply</small>' : "") + '</p>' +
      (list.length ? '<div class="fb-chips" role="group" aria-labelledby="fbQ">' + list.map(r => '<button type="button" class="fb-chip" aria-pressed="false"></button>').join("") + "</div>" : "") +
      '<label class="fb-sr" for="fbText">' + ph + '</label><textarea id="fbText" class="fb-text" rows="3" maxlength="1500"></textarea>' +
      '<input type="text" class="fb-hp" tabindex="-1" autocomplete="off" aria-hidden="true">' +
      '<div class="fb-acts"><button type="button" class="fb-send">Send</button><button type="button" class="fb-skip">Skip</button></div><p class="fb-err" role="alert" hidden></p>';
    step.querySelectorAll(".fb-chip").forEach((c, i) => { c.textContent = list[i]; c.addEventListener("click", () => c.setAttribute("aria-pressed", String(c.getAttribute("aria-pressed") !== "true"))); });
    step.querySelector(".fb-text").placeholder = ph;
    step.hidden = false;
    step.querySelector(".fb-send").addEventListener("click", () => send(true));
    step.querySelector(".fb-skip").addEventListener("click", () => { send(false); });
    (step.querySelector(".fb-chip") || step.querySelector(".fb-text")).focus({ preventScroll: true });
  }

  async function send(full) {
    if (!rating || sent) return finish();
    sent = true;
    const step = card.querySelector(".fb-step2");
    const reasons = full ? [...step.querySelectorAll('.fb-chip[aria-pressed="true"]')].map(c => c.textContent) : [];
    const comment = full ? step.querySelector(".fb-text").value.trim() : "";
    let vid = ""; try { vid = localStorage.getItem("englisity-vid") || ""; } catch (e) {}
    const body = { vid, item: ctx.item, path: ctx.path, rating, reasons, comment, score: ctx.score, total: ctx.total, exam: ctx.exam, website: step.querySelector(".fb-hp").value };
    const s = read(); s.closed = 0; write(s);
    const thanks = () => {
      card.innerHTML = '<div class="fb-thanks"><img src="' + img(rating) + '" alt="" width="64" height="64"><h2 class="fb-h">Thank you!</h2><p class="fb-sub">' +
        (rating === "bad" ? "We'll look at it and fix it." : rating === "great" ? "Glad it helped. Good luck in your exam!" : "Thanks, this helps us improve.") + "</p></div>";
      setTimeout(finish, 2600);
    };
    try {
      const r = await fetch("/api/feedback", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body), keepalive: true });
      if (!r.ok && r.status !== 429 && full) throw new Error("HTTP " + r.status);
      thanks();
    } catch (e) {
      if (!full) return finish();
      sent = false;
      const err = step.querySelector(".fb-err");
      err.textContent = "Couldn't send. Check your internet and try again.";
      err.hidden = false;
    }
  }

  function close() {
    if (rating && !sent) return send(false); // a rating without details still counts
    if (!rating) { const s = read(); s.closed = (s.closed || 0) + 1; if (s.closed >= 2) { s.pauseUntil = Date.now() + WEEK; s.closed = 0; } write(s); }
    finish();
  }
  function finish() {
    if (!card) return;
    const c = card; card = null;
    c.classList.remove("in");
    setTimeout(() => c.remove(), 250);
  }
  document.addEventListener("keydown", e => { if (e.key === "Escape" && card && card.contains(document.activeElement)) close(); });
  window.EnglisityFeedback = { ask };
})();
