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
    autoNext(url, label, seconds) {
      seconds = seconds || 15;
      if (document.getElementById("mockAutoNext")) return;
      const box = document.createElement("div");
      box.id = "mockAutoNext";
      box.className = "mock-autonext";
      box.setAttribute("role", "status");
      box.innerHTML = '<div><b></b><small>Like the real exam, the next part starts automatically.</small></div><button type="button" class="stay">Stay and review</button><a class="go" href="' + url + '">Start now →</a>';
      document.body.append(box);
      const b = box.querySelector("b");
      let left = seconds;
      const show = () => { b.textContent = label + " starts in " + left + " s"; };
      show();
      const t = setInterval(() => { left--; if (left <= 0) { clearInterval(t); location.href = url; } else show(); }, 1000);
      // Staying to review: the countdown stops, but a small "Next" button stays in the corner so the student can move on when ready.
      const stop = () => {
        clearInterval(t); box.remove(); document.removeEventListener("click", review, true);
        if (document.getElementById("mockNextPill")) return;
        const pill = document.createElement("a");
        pill.id = "mockNextPill"; pill.className = "mock-next-pill"; pill.href = url;
        pill.innerHTML = '<small>When you are ready</small><b>Next: ' + label + ' →</b>';
        document.body.append(pill); document.body.classList.add("has-next-pill");
        // Sit above any bar fixed to the bottom of the screen (e.g. question numbers + Submit); re-checked as the page changes.
        const place = () => {
          let lift = 0;
          document.querySelectorAll("nav, footer, div, section, aside").forEach(el => {
            if (el === pill || pill.contains(el)) return;
            const cs = getComputedStyle(el);
            if ((cs.position !== "fixed" && cs.position !== "sticky") || cs.display === "none" || cs.visibility === "hidden") return;
            const r = el.getBoundingClientRect();
            if (r.height > 0 && r.height < 160 && r.width > innerWidth * 0.4 && innerHeight - r.bottom < 4) lift = Math.max(lift, r.height);
          });
          pill.style.bottom = lift ? (lift + 12) + "px" : "";
        };
        place(); setInterval(place, 700); addEventListener("resize", place);
      };
      // Reviewing answers ("Show in passage", "View in test", question numbers) means the student wants to stay.
      const review = e => { if (!box.contains(e.target) && e.target.closest && e.target.closest(".view-in-test, .review-transcript, .ft-review, .qnav-btn, [data-view-question], [data-go]")) stop(); };
      document.addEventListener("click", review, true);
      box.querySelector(".stay").addEventListener("click", stop);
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
