(() => {
  "use strict";
  const PAUSED_KEY = "englisity-reading-paused-test-v1";
  const page = location.pathname.split("/").pop() || "";
  const testId = page.replace(/\.html$/i, "");
  const isReadingTest = !!document.getElementById("exitTest") && !!document.querySelector(".test-main, #herdingTest, #dollsTest, #footPedalTest, #seaVisionTest, #fullTest, #seaTest, #halleyTest, #marsTest, #beatrixTest");

  function readPaused() {
    try { return JSON.parse(localStorage.getItem(PAUSED_KEY) || "null"); }
    catch (_) { return null; }
  }

  function clearTestStorage(id) {
    if (!id) return;
    try {
      Object.keys(localStorage).forEach(key => {
        if (key.startsWith("englisity-reading-") && key.toLowerCase().includes(id.toLowerCase())) {
          localStorage.removeItem(key);
        }
      });
    } catch (_) {}
  }

  function captureAnswers() {
    const fields = Array.from(document.querySelectorAll("input, select, textarea")).map((el, index) => ({
      index, id: el.id || "", name: el.name || "", tag: el.tagName.toLowerCase(),
      type: el.type || "", value: el.value, checked: !!el.checked
    }));
    const slots = Array.from(document.querySelectorAll(".drop-slot")).map((el, index) => ({
      index, text: el.textContent || "", word: el.dataset.word || "", value: el.dataset.value || "", className: el.className
    }));
    return { fields, slots };
  }

  function restoreAnswers(snapshot) {
    if (!snapshot) return;
    const fields = Array.from(document.querySelectorAll("input, select, textarea"));
    (snapshot.fields || []).forEach(saved => {
      const el = (saved.id && document.getElementById(saved.id)) || fields[saved.index];
      if (!el || el.tagName.toLowerCase() !== saved.tag) return;
      if (el.type === "checkbox" || el.type === "radio") el.checked = !!saved.checked;
      else el.value = saved.value ?? "";
    });
    const slots = Array.from(document.querySelectorAll(".drop-slot"));
    (snapshot.slots || []).forEach(saved => {
      const el = slots[saved.index];
      if (!el) return;
      el.textContent = saved.text;
      if (saved.word) el.dataset.word = saved.word;
      if (saved.value) el.dataset.value = saved.value;
      el.className = saved.className || el.className;
    });
    const usedWords = new Set(slots.map(el => el.dataset.value).filter(Boolean));
    document.querySelectorAll(".word-chip[data-value]").forEach(chip => chip.classList.toggle("used", usedWords.has(chip.dataset.value)));
    document.dispatchEvent(new Event("change", { bubbles: true }));
  }

  function makeModal() {
    const style = document.createElement("style");
    style.textContent = `
      .eng-exit-overlay[hidden]{display:none}
      .eng-exit-overlay{position:fixed;inset:0;z-index:5000;display:grid;place-items:center;padding:20px;background:rgba(13,17,25,.68);-webkit-backdrop-filter:blur(5px);backdrop-filter:blur(5px)}
      .eng-exit-dialog{width:min(480px,100%);padding:26px;border:1px solid var(--border,#dee2eb);border-radius:18px;background:var(--surface,#fff);color:var(--text,#2c305c);box-shadow:0 24px 70px rgba(0,0,0,.25)}
      .eng-exit-dialog h2{margin:0 0 9px;font-size:23px;color:inherit}
      .eng-exit-dialog p{margin:0 0 22px;line-height:1.65;color:var(--muted,#6b717d)}
      .eng-exit-actions{display:flex;flex-wrap:wrap;gap:9px;justify-content:flex-end}
      .eng-exit-actions button{min-height:42px;padding:10px 14px;border:1px solid var(--border,#dee2eb);border-radius:10px;background:var(--surface-soft,#f5f6fa);color:var(--text,#2c305c);font:inherit;font-weight:750;cursor:pointer}
      .eng-exit-actions .stay{display:none}
      .eng-exit-actions .save-leave{background:#494bb7;border-color:#494bb7;color:#fff}
      .eng-exit-actions .discard-leave{background:#fff;border-color:#d8a5a5;color:#9d3030}
      html[data-theme="dark"] .eng-exit-dialog{background:#151618;border-color:#353639;color:#f1f1f1}
      html[data-theme="dark"] .eng-exit-actions button{background:#1d1e20;border-color:#3d3e41;color:#ebebeb}
      html[data-theme="dark"] .eng-exit-actions .save-leave{background:#5557d2;border-color:#5557d2;color:#ffffff}
      html[data-theme="dark"] .eng-exit-actions .discard-leave{background:#212225;border-color:#8c555a;color:#ffdfe1}
    `;
    document.head.appendChild(style);
    const overlay = document.createElement("div");
    overlay.className = "eng-exit-overlay";
    overlay.hidden = true;
    overlay.innerHTML = '<section class="eng-exit-dialog" role="dialog" aria-modal="true" aria-labelledby="engExitTitle" aria-describedby="engExitDescription"><h2 id="engExitTitle">Leave this test?</h2><p id="engExitDescription">Your current answers have not been submitted.</p><div class="eng-exit-actions"><button type="button" class="stay">Stay in test</button><button type="button" class="save-leave">Save &amp; Leave</button><button type="button" class="discard-leave">Leave &amp; Don\'t Save</button></div></section>';
    document.body.appendChild(overlay);
    return overlay;
  }

  if (isReadingTest) {
    const exitButton = document.getElementById("exitTest");
    const overlay = makeModal();
    const close = () => { overlay.hidden = true; };
    overlay.querySelector(".stay").addEventListener("click", close);
    overlay.addEventListener("click", event => { if (event.target === overlay) close(); });
    function leave(save) {
      if (save) {
        const title = document.querySelector(".test-column h2, .passage-panel h2, main h2")?.textContent?.trim() || document.title;
        localStorage.setItem(PAUSED_KEY, JSON.stringify({
          id: testId, path: page, title, savedAt: Date.now(), answers: captureAnswers()
        }));
      } else {
        const paused = readPaused();
        if (paused?.id === testId) localStorage.removeItem(PAUSED_KEY);
        clearTestStorage(testId);
      }
      if (window.examTimer) clearInterval(window.examTimer);
      if (document.fullscreenElement) document.exitFullscreen?.().catch(() => {});
      location.href = "reading.html";
    }
    overlay.querySelector(".save-leave").addEventListener("click", () => leave(true));
    overlay.querySelector(".discard-leave").addEventListener("click", () => leave(false));
    document.addEventListener("click", event => { if (event.target.closest("#exitTest")) { event.preventDefault(); event.stopPropagation(); overlay.hidden = false; } }, true);
    const paused = readPaused();
    if (paused?.id === testId && paused.answers) restoreAnswers(paused.answers);
    const syncPausedAnswers = () => {
      const current = readPaused();
      if (current?.id !== testId) return;
      current.answers = captureAnswers();
      current.savedAt = Date.now();
      try { localStorage.setItem(PAUSED_KEY, JSON.stringify(current)); } catch (_) {}
    };
    document.addEventListener("input", syncPausedAnswers);
    document.addEventListener("change", syncPausedAnswers);
    document.getElementById("checkAnswers")?.addEventListener("click", () => {
      const current = readPaused();
      if (current?.id === testId) localStorage.removeItem(PAUSED_KEY);
    });
    document.getElementById("resetTest")?.addEventListener("click", () => {
      const current = readPaused();
      if (current?.id === testId) localStorage.removeItem(PAUSED_KEY);
    });
  }

  const chooser = document.getElementById("readingChooser");
  if (chooser) {
    const paused = readPaused();
    if (paused?.path && paused?.title) {
      const banner = document.createElement("section");
      banner.className = "panel";
      banner.style.cssText = "margin:0 0 22px;border:1px solid #afbafe;background:linear-gradient(120deg,#f2f6fd,#fff);";
      const heading = document.createElement("h2");
      heading.textContent = "You have a paused Reading test";
      const copy = document.createElement("p");
      copy.textContent = paused.title + " is waiting for you. Continue where you left off or discard your saved answers.";
      const actions = document.createElement("div");
      actions.style.cssText = "display:flex;flex-wrap:wrap;gap:10px;margin-top:16px";
      const resume = document.createElement("a");
      resume.href = paused.path;
      resume.className = "small-button primary";
      resume.textContent = "Continue paused test";
      const discard = document.createElement("button");
      discard.type = "button";
      discard.className = "small-button";
      discard.textContent = "Discard paused test";
      discard.addEventListener("click", () => {
        localStorage.removeItem(PAUSED_KEY);
        clearTestStorage(paused.id);
        banner.remove();
      });
      actions.append(resume, discard);
      banner.append(heading, copy, actions);
      chooser.parentNode.insertBefore(banner, chooser);
    }
  }
})();
// On phones the passage and questions are stacked, so offer a one-tap jump between them.
(() => {
  "use strict";
  const passage = document.getElementById("passageText");
  if (!passage || !document.getElementById("checkAnswers")) return;
  const questions = Array.from(document.querySelectorAll(".test-column")).find(col => !col.contains(passage)) ||
    document.getElementById("questionList");
  if (!questions) return;
  const style = document.createElement("style");
  style.textContent = ".reading-jump{position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom));z-index:60;display:none;align-items:center;gap:6px;min-height:44px;padding:10px 16px;border:0;border-radius:999px;background:#4a4eb1;color:#fff;font:inherit;font-size:.9rem;font-weight:700;box-shadow:0 6px 18px rgba(35,38,81,.25);cursor:pointer}.reading-jump.show{display:inline-flex}html[data-theme=\"dark\"] .reading-jump{background:#5753e6;color:#ffffff}@media print{.reading-jump{display:none!important}}";
  document.head.append(style);
  const button = document.createElement("button");
  button.type = "button";
  button.className = "reading-jump";
  document.body.append(button);
  let lastPassageY = 0;
  const stacked = () => questions.getBoundingClientRect().top - passage.getBoundingClientRect().top > 400 &&
    Math.abs(questions.getBoundingClientRect().left - passage.getBoundingClientRect().left) < 80;
  const gateOpen = () => { const gate = document.getElementById("modeGate"); return !!gate && !gate.hidden && getComputedStyle(gate).display !== "none"; };
  function update() {
    if (!stacked() || gateOpen()) { button.classList.remove("show"); return; }
    const inQuestions = questions.getBoundingClientRect().top < innerHeight * 0.5;
    button.textContent = inQuestions ? "↑ Passage" : "Questions ↓";
    button.setAttribute("aria-label", inQuestions ? "Back to the passage" : "Jump to the questions");
    button.classList.add("show");
  }
  button.addEventListener("click", () => {
    const inQuestions = questions.getBoundingClientRect().top < innerHeight * 0.5;
    if (inQuestions) window.scrollTo({ top: lastPassageY || passage.getBoundingClientRect().top + scrollY - 80, behavior: "smooth" });
    else { lastPassageY = scrollY; questions.scrollIntoView({ behavior: "smooth", block: "start" }); }
  });
  addEventListener("scroll", update, { passive: true });
  addEventListener("resize", update);
  document.addEventListener("click", () => setTimeout(update, 50));
  update();
})();
// "Show in passage" (right answers) and "Show me why" (wrong answers): light up the evidence and its sentence,
// scroll to it, and offer a one-tap way back to the question. For a wrong answer a card explains the mistake next to
// the lit-up sentence and steps through the other mistakes. Clicking the wrong answer itself opens it too.
// Works from what every test already draws: .question-feedback.incorrect with id f12 / feedback12.
(() => {
  "use strict";
  const passage = document.getElementById("passageText");
  if (!passage) return;
  const style = document.createElement("style");
  style.textContent = `
    .view-in-test{display:inline-flex!important;align-items:center;gap:7px;margin-top:8px!important;padding:8px 13px;border:1px solid #acb7fd;border-radius:999px;background:#fff;color:#4a4eb1!important;font-size:13px;font-weight:800!important;line-height:1.2;text-decoration:none!important;cursor:pointer;transition:background .15s,border-color .15s}
    .view-in-test:hover,.view-in-test:focus-visible{background:#ecf1fa;border-color:#4a4eb1;outline:none}
    .view-in-test:before{content:"";width:15px;height:15px;flex:0 0 15px;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z'/%3E%3C/svg%3E") center/contain no-repeat}
    #passageText mark.evidence-mark{background:#ffe27a;color:inherit;border-radius:0;padding:2px 0;animation:evidencePulse 1.8s ease-out 1}
    #passageText mark.evidence-line{background:#fff6cf;color:inherit;border-radius:0;padding:2px 0}
    #passageText p.evidence-para{background:#fffbea;outline:1px dashed #e3c75a}
    @keyframes evidencePulse{0%,35%{background:#f7c548}100%{background:#ffe27a}}
    .evidence-chip{position:fixed;left:50%;bottom:calc(18px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:70;display:flex;align-items:center;gap:4px;padding:5px;border-radius:999px;background:#252954;box-shadow:0 10px 28px rgba(19,25,38,.3);font-size:13px;max-width:calc(100vw - 24px)}
    .evidence-chip[hidden]{display:none}
    body.evidence-open .reading-jump{display:none!important}
    .evidence-chip button{border:0;border-radius:999px;background:transparent;color:#fff;font:inherit;font-weight:800;padding:9px 14px;cursor:pointer;white-space:nowrap}
    .evidence-chip .back{background:#fff;color:#252954}
    .evidence-chip .note{color:#d6dded;padding:0 8px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    html[data-theme="dark"] .view-in-test{background:#1a1b1d;border-color:#3c3d40;color:#a5b4fc!important}
    html[data-theme="dark"] #passageText mark.evidence-mark{background:#6b5a12;color:#fff8dc;animation:none}
    html[data-theme="dark"] #passageText p.evidence-para{background:#18191b;outline-color:#292c3b}
    html[data-theme="dark"] #passageText mark.evidence-line{background:#35301a;color:inherit}
    @media(max-width:600px){.evidence-chip:not(.why) .note{display:none}}
    .evidence-chip:not(.why) :is(.why-body,.step){display:none}
    .evidence-chip.why{display:block;box-sizing:border-box;width:min(560px,calc(100vw - 24px));padding:14px 16px 12px;border:1px solid #c9d0e6;border-radius:16px;background:#fff;color:#2c305c;font-size:14.5px;line-height:1.5}
    .evidence-chip.why[hidden]{display:none}
    .evidence-chip.why .note{display:block;padding:0 34px 6px 0;color:#5b6172;font-size:13px}
    .evidence-chip.why .why-body p{margin:0 0 6px;color:inherit}
    .evidence-chip.why .why-q{color:#5b6172!important;display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:3;overflow:hidden}
    .evidence-chip.why .yours b{color:#b3261e}
    .evidence-chip.why .right b{color:#157347}
    .evidence-chip.why .why-acts{display:flex;align-items:center;gap:8px;margin-top:10px}
    .evidence-chip.why button{min-height:40px;border:1px solid #c9d0e6;background:#fff;color:#3f43a6;padding:8px 13px;font-size:13.5px}
    .evidence-chip.why .back{margin-right:auto}
    .evidence-chip.why .next{background:#4a4eb1;border-color:#4a4eb1;color:#fff}
    .evidence-chip.why .step:disabled{opacity:.4;cursor:default}
    .evidence-chip.why .close{position:absolute;top:6px;right:6px;min-height:36px;width:36px;padding:0;border:0}
    .evidence-chip:not(.why) .why-acts{display:contents}
    html[data-theme="dark"] .evidence-chip.why{background:#212225;border-color:#46474b;color:#ececec}
    html[data-theme="dark"] .evidence-chip.why :is(.note,.why-q){color:#b9bac0!important}
    html[data-theme="dark"] .evidence-chip.why .yours b{color:#ff9d97!important}
    html[data-theme="dark"] .evidence-chip.why .right b{color:#7ddca6!important}
    html[data-theme="dark"] .evidence-chip.why button{background:#2b2c30;border-color:#46474b;color:#e4e4f7}
    html[data-theme="dark"] .evidence-chip.why .close{background:transparent!important}
    html[data-theme="dark"] body:not(#_):not(#_):not(#_) .evidence-chip.why .next{background:#5753e6!important;border-color:#5753e6!important;color:#fff!important}
    @media(max-width:600px){.evidence-chip.why .why-acts{gap:6px}.evidence-chip.why .why-acts button{padding:8px 9px;font-size:12.5px}}
    .question-card:has(.question-feedback.incorrect:not([hidden])),:is(.sm-card,.fc-gap).wrong,.dd-card:has(.wrong){cursor:pointer}
    :is(.question-card:has(.question-feedback.incorrect:not([hidden])),.sm-card.wrong,.fc-gap.wrong,.dd-card:has(.wrong)) :is(input,select,button):disabled{pointer-events:none}
    .why-start{display:flex;width:fit-content;align-items:center;min-height:44px;margin:12px 0 4px;padding:10px 18px;border:0;border-radius:999px;background:#4a4eb1;color:#fff;font:inherit;font-size:15px;font-weight:800;cursor:pointer}
    html[data-theme="dark"] body:not(#_):not(#_):not(#_) .why-start{background:#5753e6!important;color:#fff!important}
  `;
  document.head.append(style);

  const chip = document.createElement("div");
  chip.className = "evidence-chip";
  chip.hidden = true;
  chip.setAttribute("role", "region");
  chip.setAttribute("aria-label", "Why this is the answer");
  chip.innerHTML = '<span class="note"></span><div class="why-body" aria-live="polite"></div><div class="why-acts"><button type="button" class="back"></button><button type="button" class="step prev" aria-label="Previous mistake">‹</button><button type="button" class="step next">Next mistake ›</button></div><button type="button" class="close" aria-label="Clear highlight">✕</button>';
  document.body.append(chip);
  let returnTo = null;

  // Map passage text to a normalised string, remembering which text node each character came from.
  const normChar = c => {
    if (/[‘’ʼ`´]/.test(c)) return "'";
    if (/[“”„]/.test(c)) return '"';
    if (/[–—‑]/.test(c)) return "-";
    if (/\s/.test(c)) return " ";
    return c.toLowerCase();
  };
  function indexPassage() {
    const map = [];
    let text = "";
    const walker = document.createTreeWalker(passage, NodeFilter.SHOW_TEXT, {
      acceptNode: n => n.parentElement.closest(".para-number, .vocab-popup, .selection-toolbar, script, style, [hidden]") ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT
    });
    let node, lastBlock = null;
    while ((node = walker.nextNode())) {
      const block = node.parentElement.closest("p, li, h3, h4, div");
      if (block !== lastBlock && text && !text.endsWith(" ")) { text += " "; map.push(null); }
      lastBlock = block;
      const s = node.nodeValue;
      for (let i = 0; i < s.length; i++) {
        const c = normChar(s[i]);
        if (c === " " && text.endsWith(" ")) continue;
        text += c;
        map.push([node, i]);
      }
    }
    return { text, map };
  }
  const normalise = s => Array.from(String(s)).map(normChar).join("").replace(/\s+/g, " ").trim();

  // Find [start, end] ranges in the passage for the evidence text.
  function findRanges(evidence, text) {
    const pieces = evidence.split(/\s*(?:…|\.\.\.)\s*/).map(p => normalise(p).replace(/^[.,;:'"\s]+|[.,;:'"\s]+$/g, "")).filter(p => p.length > 3);
    const out = [];
    let from = 0;
    for (const piece of pieces) {
      let at = text.indexOf(piece, from);
      if (at < 0) at = text.indexOf(piece);
      if (at < 0) {
        // Try the longest run of leading words that still matches.
        const words = piece.split(" ");
        for (let n = words.length - 1; n >= 4 && at < 0; n--) {
          const sub = words.slice(0, n).join(" ");
          at = text.indexOf(sub);
          if (at >= 0) { out.push([at, at + sub.length]); from = at + sub.length; }
        }
        continue;
      }
      out.push([at, at + piece.length]);
      from = at + piece.length;
    }
    return out;
  }

  function clearMarks() {
    passage.querySelectorAll("mark.evidence-mark, mark.evidence-line").forEach(m => {
      const p = m.parentNode;
      while (m.firstChild) p.insertBefore(m.firstChild, m);
      m.remove();
      p.normalize();
    });
    passage.querySelectorAll(".evidence-para, .is-highlighted").forEach(p => p.classList.remove("evidence-para", "is-highlighted"));
  }

  // The whole sentence around a range, never leaving its paragraph (block borders are null in the map).
  function sentenceAround(text, map, start, end) {
    const stops = i => /[.!?]['")\]]*$/.test(text.slice(Math.max(0, i - 4), i)) && !/(?:\b(?:mr|mrs|ms|dr|st|prof|vs|etc|no|e\.g|i\.e)|\b[a-z])\.$/.test(text.slice(Math.max(0, i - 6), i));
    let a = start, b = end;
    while (a > 0 && map[a - 1] && !(text[a - 1] === " " && stops(a - 1))) a--;
    while (b < text.length && map[b] && !(text[b] === " " && stops(b))) b++;
    return [a, b];
  }

  function wrapRange(map, start, end, className) {
    // Group character positions by text node, then wrap each node's slice.
    const slices = new Map();
    for (let i = start; i < end; i++) {
      const at = map[i];
      if (!at) continue;
      const [node, offset] = at;
      const s = slices.get(node);
      if (s) s[1] = offset + 1; else slices.set(node, [offset, offset + 1]);
    }
    const marks = [];
    slices.forEach(([a, b], node) => {
      let target = node;
      if (a > 0) target = target.splitText(a);
      if (b - a < target.nodeValue.length) target.splitText(b - a);
      const mark = document.createElement("mark");
      mark.className = className;
      target.parentNode.insertBefore(mark, target);
      mark.append(target);
      marks.push(mark);
    });
    return marks;
  }

  function findParagraph(key) {
    if (!key) return null;
    return document.getElementById("para" + key) || document.getElementById(key) || document.getElementById("p" + key);
  }

  // ---------- Wrong answers ----------
  const numberOf = box => (box?.id || "").match(/^(?:f|feedback)(\d+)$/)?.[1];
  const mistakes = () => [...document.querySelectorAll(".question-feedback.incorrect")].filter(f => !f.hidden && f.querySelector(".view-in-test"));
  const sideBySide = () => innerWidth > 900;

  // Scroll one column only, so the passage and the question can move at the same time.
  function scrollToSpot(el, share) {
    let box = el.parentElement;
    while (box && box !== document.body && !(/auto|scroll/.test(getComputedStyle(box).overflowY) && box.scrollHeight > box.clientHeight)) box = box.parentElement;
    const behavior = matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
    const top = el.getBoundingClientRect().top;
    if (!box || box === document.body) window.scrollTo({ top: scrollY + top - innerHeight * share, behavior });
    else box.scrollTo({ top: box.scrollTop + top - box.getBoundingClientRect().top - box.clientHeight * share, behavior });
  }

  function fillWhy(box) {
    const line = (cls, label, value) => {
      const p = document.createElement("p"), b = document.createElement("b");
      p.className = cls; b.textContent = value; p.append(label, b);
      return p;
    };
    const body = chip.querySelector(".why-body"), paras = [...box.querySelectorAll("p")];
    const correct = paras.find(p => /^Correct answer/.test(p.textContent));
    const why = paras.find(p => p !== correct && !p.matches(".ft-yours") && !/^Evidence in the passage/.test(p.textContent));
    body.textContent = "";
    if (!sideBySide() && box.dataset.prompt) { const p = document.createElement("p"); p.className = "why-q"; p.textContent = box.dataset.prompt; body.append(p); }
    const yours = box.querySelector(".ft-yours b")?.textContent;
    if (yours) body.append(line("yours", "Your answer: ", yours === "—" ? "left blank" : box.dataset.yours || yours));
    if (correct) { const p = correct.cloneNode(true); p.className = "right"; if (box.dataset.right) p.querySelector("b").textContent = box.dataset.right; body.append(p); }
    if (why) body.append(why.cloneNode(true));
    if (/^Correct answer: NOT GIVEN/.test(correct?.textContent || "")) { const p = document.createElement("p"); p.className = "why-near"; p.textContent = "No sentence answers this question. The closest part is lit up."; body.append(p); }
    const all = mistakes(), at = all.indexOf(box);
    chip.querySelector(".note").textContent = "Question " + numberOf(box) + " · Mistake " + (at + 1) + " of " + all.length;
    chip.querySelector(".prev").disabled = at <= 0;
    chip.querySelector(".next").disabled = at >= all.length - 1;
  }

  // Computers: the card sits at the bottom of the passage column. Phones: above the bottom bar.
  function placeChip() {
    const why = chip.classList.contains("why") && !chip.hidden;
    ["left", "bottom", "width", "transform"].forEach(k => chip.style.removeProperty(k));
    passage.style.removeProperty("padding-bottom");
    if (!why) return;
    const panel = passage.closest(".passage-panel, .test-column") || passage, r = panel.getBoundingClientRect();
    if (sideBySide() && r.width < innerWidth * .8) {
      const width = Math.min(560, r.width - 32);
      chip.style.setProperty("width", width + "px");
      chip.style.setProperty("left", r.left + (r.width - width) / 2 + "px");
      chip.style.setProperty("transform", "none");
      chip.style.setProperty("bottom", Math.max(14, innerHeight - r.bottom + 14) + "px", "important");
    }
    passage.style.setProperty("padding-bottom", chip.offsetHeight + 120 + "px"); // room to lift the last lines above the card
  }
  addEventListener("resize", placeChip);

  function show(link) {
    clearMarks();
    const box = link.closest(".question-feedback") || link.parentElement;
    const quote = box?.querySelector("blockquote")?.textContent || "";
    const isWhy = !!box?.matches(".question-feedback.incorrect") && !!numberOf(box);
    let marks = [];
    if (quote.trim()) {
      const { text, map } = indexPassage();
      const ranges = findRanges(quote, text).sort((x, y) => x[0] - y[0]);
      // Colour the rest of each sentence softly. Wrap from the end backwards: wrapping splits text nodes, which only moves what comes after.
      const all = [];
      let done = 0;
      ranges.forEach(([a, b], i) => {
        const [from, to] = sentenceAround(text, map, a, b), limit = ranges[i + 1]?.[0] ?? Infinity;
        a = Math.max(a, done);
        if (Math.max(from, done) < a) all.push([Math.max(from, done), a, "evidence-line"]);
        if (a < b) all.push([a, b, "evidence-mark"]);
        done = Math.max(done, b);
        if (b < Math.min(to, limit)) { all.push([b, Math.min(to, limit), "evidence-line"]); done = Math.min(to, limit); }
      });
      all.reverse().forEach(([a, b, cls]) => wrapRange(map, a, b, cls));
      marks = [...passage.querySelectorAll("mark.evidence-mark")];
    }
    const para = marks[0]?.closest("p") || findParagraph(link.dataset.para);
    if (para && !marks.length) para.classList.add("evidence-para");
    const target = marks[0] || para;
    const num = numberOf(box) || (link.closest("[id^=q]")?.id || "").match(/\d+/)?.[0];
    returnTo = box;
    const label = para?.id ? (para.querySelector(".para-number")?.textContent || para.id.replace(/^para|^p/, "")) : "";
    chip.classList.toggle("why", isWhy);
    if (isWhy) fillWhy(box);
    else chip.querySelector(".note").textContent = marks.length ? "Evidence highlighted" + (label ? " · Paragraph " + label : "") : (label ? "Paragraph " + label : "");
    chip.querySelector(".back").textContent = num ? "← Back to question " + num : "← Back to question";
    chip.hidden = false;
    document.body.classList.add("evidence-open");
    placeChip();
    if (target) scrollToSpot(target, isWhy ? .25 : .45);
  }

  // Open one mistake from anywhere: turn to its passage first, and on computers bring its question into view beside it.
  function showQuestion(box) {
    const link = box?.querySelector(".view-in-test");
    if (!link) return;
    window.EnglisityFullTest?.turnTo(+numberOf(box));
    show(link);
    if (sideBySide()) scrollToSpot(box, .3);
  }
  const step = by => { const all = mistakes(), next = all[all.indexOf(returnTo) + by]; if (next) showQuestion(next); };
  chip.querySelector(".prev").addEventListener("click", () => step(-1));
  chip.querySelector(".next").addEventListener("click", () => step(1));

  // A click on the wrong answer itself (its number, text or box).
  document.addEventListener("click", event => {
    if (event.target.closest("a, .evidence-chip") || !getSelection()?.isCollapsed) return;
    const card = event.target.closest(".question-feedback.incorrect, .question-card, .sm-card, .fc-gap, .dd-card");
    if (!card || passage.contains(card)) return;
    const ids = String(card.dataset.q || card.id).match(/\d+/g) || [];
    const box = card.matches(".question-feedback") ? card :
      card.querySelector(".question-feedback.incorrect:not([hidden])") || ids.map(n => document.getElementById("f" + n)).find(f => f?.matches(".incorrect:not([hidden])"));
    const link = box?.querySelector(".view-in-test");
    if (link) show(link);
  });

  // Tests draw their feedback and score themselves, so name the button and add the start button when they appear.
  const dress = () => {
    const wrong = mistakes(), result = document.getElementById("testResult");
    wrong.forEach(f => { const a = f.querySelector(".view-in-test"); if (a.textContent !== "Show me why") a.textContent = "Show me why"; });
    if (!wrong.length || !result || result.hidden || result.querySelector(".why-start")) return;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "why-start";
    button.textContent = wrong.length === 1 ? "Show me why it was wrong" : "Show me why · " + wrong.length + " mistakes";
    button.addEventListener("click", () => showQuestion(mistakes()[0]));
    const under = result.querySelector(".ft-band") || result.querySelector("strong"); // near the score, where it is seen first
    if (under) under.after(button); else result.append(button);
  };
  const results = document.getElementById("testResult");
  if (results) new MutationObserver(dress).observe(results, { childList: true, attributes: true, attributeFilter: ["hidden"] });

  document.addEventListener("click", event => {
    const link = event.target.closest(".view-in-test");
    if (!link) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    show(link);
  }, true);
  const hideChip = () => { chip.hidden = true; document.body.classList.remove("evidence-open"); placeChip(); };
  chip.querySelector(".back").addEventListener("click", () => {
    hideChip();
    returnTo?.scrollIntoView({ behavior: "smooth", block: "center" });
    returnTo?.querySelector(".view-in-test")?.focus({ preventScroll: true });
  });
  chip.querySelector(".close").addEventListener("click", () => { hideChip(); clearMarks(); });
  document.getElementById("resetTest")?.addEventListener("click", () => { hideChip(); clearMarks(); });
  window.EnglisityEvidence = { show, showQuestion: n => showQuestion(document.getElementById("f" + n)), clear: () => { hideChip(); clearMarks(); } };
})();
// Touch screens: say "tap" instead of "click" in the test instructions.
(() => {
  "use strict";
  if (!window.matchMedia || !matchMedia("(pointer: coarse)").matches) return;
  const ends = { s: "s", ed: "ped", ing: "ping", S: "S", ED: "PED", ING: "PING" };
  const swap = t => t
    .replace(/\bCLICK(S|ED|ING)?\b/g, (m, end) => "TAP" + (ends[end] || ""))
    .replace(/\b([Cc])lick(s|ed|ing)?\b/g, (m, c, end) => (c === "C" ? "Tap" : "tap") + (ends[end] || ""));
  const fix = root => {
    if (!root) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) { const v = swap(node.nodeValue); if (v !== node.nodeValue) node.nodeValue = v; }
  };
  const LIVE = "#modeLabel, .mode-label, .passage-tools";
  document.querySelectorAll(".mode-card, .mode-gate, .test-instructions, " + LIVE).forEach(fix);
  // Mode labels change when a mode is chosen, so keep watching them.
  const observer = new MutationObserver(list => {
    for (const m of list) {
      const el = m.target.nodeType === 3 ? m.target.parentElement : m.target;
      const box = el && el.closest && el.closest(LIVE);
      if (box) fix(box);
    }
  });
  document.querySelectorAll(LIVE).forEach(el => observer.observe(el, { childList: true, characterData: true, subtree: true }));
})();
