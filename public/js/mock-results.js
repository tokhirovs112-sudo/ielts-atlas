// Full mock tests: every section page saves its result here, and pages/mock-tests.html reads it to
// show progress, "Resume" and the estimated band. Stored only on this device (localStorage).
(function () {
  const KEY = "englisity-mock-results-v1";
  const read = () => { try { return JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { return {}; } };
  const write = d => { try { localStorage.setItem(KEY, JSON.stringify(d)); } catch (e) {} };
  // Academic conversion tables (raw score out of 40 → band), as a guide only.
  const LISTENING = [[39, 9], [37, 8.5], [35, 8], [32, 7.5], [30, 7], [26, 6.5], [23, 6], [18, 5.5], [16, 5], [13, 4.5], [10, 4], [8, 3.5], [6, 3], [4, 2.5], [0, 0]];
  const READING = [[39, 9], [37, 8.5], [35, 8], [33, 7.5], [30, 7], [27, 6.5], [23, 6], [19, 5.5], [15, 5], [13, 4.5], [10, 4], [8, 3.5], [6, 3], [4, 2.5], [0, 0]];
  const fromRaw = (table, s) => table.find(([min]) => s >= min)[1];
  const roundBand = v => Math.floor(v * 2 + 0.5) / 2;   // IELTS rounding: .25 up to .5, .75 up to the next band
  const SECTIONS = ["listening", "reading", "writing", "speaking"];
  window.EnglisityMock = {
    SECTIONS,
    all: read,
    get: test => read()[test] || {},
    save(test, section, data) {
      const d = read();
      d[test] = d[test] || {};
      d[test][section] = Object.assign({ at: Date.now() }, data);
      write(d);
      try { window.EnglisityTrack && window.EnglisityTrack.finish(data.score || 0, data.total || 0, (section[0].toUpperCase() + section.slice(1)) + ": Full Mock Test " + parseInt(test.replace(/\D/g, ""), 10) + " · " + section[0].toUpperCase() + section.slice(1)); } catch (e) {}
    },
    clear(test) { const d = read(); delete d[test]; write(d); },
    // Like the real exam, scores and answers are shown only after all four parts are finished.
    complete: test => SECTIONS.every(s => (read()[test] || {})[s]),
    // A section page opened from the hub with ?review=1 after the whole mock is done shows the marked answers.
    reviewing: test => /[?&]review=1\b/.test(location.search) && SECTIONS.every(s => (read()[test] || {})[s]),
    listeningBand: s => fromRaw(LISTENING, s),
    readingBand: s => fromRaw(READING, s),
    roundBand,
    // Exam-day flow: after a section ends, the next one starts by itself after a short countdown.
    // The student can start at once or stay to review (the "Next section" button stays on the page).
    // After a section of a full mock: like exam day, one plain screen covers the test with the next part's countdown
    // and a single Skip button (owner, 10 Dec: no "Stay and review", no result pop-ups). opts.done names the part
    // just finished; opts.wait is a promise to wait for first (Writing waits for its AI marking).
    autoNext(url, label, seconds, opts) {
      seconds = seconds || 10; opts = opts || {};
      if (document.getElementById("mockAutoNext")) return;
      const box = document.createElement("div");
      box.id = "mockAutoNext"; box.className = "mock-next-screen";
      box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-labelledby", "mockNextTitle");
      const part = (location.pathname.match(/mock-\d+-(listening|reading|writing|speaking)/) || [])[1];
      const done = opts.done || (part ? part[0].toUpperCase() + part.slice(1) + " finished" : "Part finished");
      box.innerHTML = '<div class="mock-next-card"><h2 id="mockNextTitle"></h2><p class="mock-next-line" aria-live="polite"></p><a class="mock-next-skip" href="' + url + '">Skip →</a></div>';
      box.querySelector("h2").textContent = done;
      document.body.append(box); document.body.classList.add("mock-next-open");
      document.querySelectorAll("#resultModal").forEach(m => { m.hidden = true; });
      const line = box.querySelector(".mock-next-line"), skip = box.querySelector(".mock-next-skip");
      const go = () => { location.href = url; };
      const count = () => {
        let left = seconds;
        const show = () => { line.textContent = label + " starts in " + left + " s"; };
        show(); skip.hidden = false;
        const t = setInterval(() => { left--; if (left <= 0) { clearInterval(t); go(); } else show(); }, 1000);
      };
      if (opts.wait) { line.textContent = "Saving your answers…"; skip.hidden = true; Promise.resolve(opts.wait).then(count, count); }
      else count();
      skip.focus?.();
    },
    // Overall band from the sections that have a band; partial = fewer than four.
    overall(test) {
      const r = read()[test] || {};
      const bands = SECTIONS.map(s => r[s] && typeof r[s].band === "number" ? r[s].band : null).filter(b => b !== null);
      if (!bands.length) return null;
      const mean = bands.reduce((a, b) => a + b, 0) / bands.length;
      return { band: roundBand(mean), count: bands.length, done: SECTIONS.filter(s => r[s]).length };
    }
  };
})();
