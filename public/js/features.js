(() => {
  "use strict";
  const FEATURES_SRC = (document.currentScript && document.currentScript.src) || "";
  const KEY = "englisity-progress-v1";
  const BOOKMARKS = "englisity-bookmarks-v1";
  const STREAK_KEY = "englisity-quiz-streak-v1";
  // Winter (15 Dec – 10 Jan, or ?winter=1 / ?winter=0): the logo wears a snow cap on every page.
  const WINTER = (() => { const q = (String(location.search || "").match(/[?&]winter=([01])/) || [])[1], d = new Date(), m = d.getMonth(), day = d.getDate(); return q ? q === "1" : (m === 11 && day >= 15) || (m === 0 && day <= 10); })();
  const snowCap = root => { if (!WINTER) return; (root || document).querySelectorAll('img[src*="englisity-mark.svg"]').forEach(img => { img.src = img.getAttribute("src").replace(/englisity-mark\.svg(\?[^"]*)?$/, "englisity-mark-winter.svg?v=20261211-logo"); }); };
  // Question labels show only the number (owner, 20 Dec): "Question 27" -> "27", "Questions 19 and 20" -> "19–20".
  // Screen readers still hear "Question 27" (aria-label). Covers every test page, including cards drawn later.
  const tidyQNums = root => {
    const scope = root && root.querySelectorAll ? root : document;
    if (!scope || typeof scope.querySelectorAll !== "function") return;
    scope.querySelectorAll(".question-card .question-number:not([data-qn])").forEach(el => {
      const m = el.textContent.trim().match(/^Questions?\s+(\d+(?:\s*(?:and|,|–|-|to)\s*\d+)*)\.?$/i);
      el.dataset.qn = "1";
      if (!m) return;
      if (!el.getAttribute("aria-label")) el.setAttribute("aria-label", el.textContent.trim());
      el.textContent = m[1].replace(/\s*(?:and|to|-)\s*/gi, "–").replace(/\s*,\s*/g, ", ");
    });
  };
  tidyQNums(document);
  let qnQueued = false;
  try { new MutationObserver(() => { if (qnQueued) return; qnQueued = true; requestAnimationFrame(() => { qnQueued = false; tidyQNums(document); }); }).observe(document.body, { childList: true, subtree: true }); } catch (e) {}
  if (WINTER) { document.documentElement.classList.add("snowcap"); snowCap(); }
  // Winter extras on every page (snow, Snow on/off switch, New Year fireworks): js/winter.js.
  if (WINTER && FEATURES_SRC) { const ws = document.createElement("script"); ws.src = new URL("winter.js?v=20261225-1", FEATURES_SRC).href; ws.defer = true; document.head.appendChild(ws); }
  const read = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key)) ?? fallback; } catch { return fallback; } };
  const save = (key, value) => localStorage.setItem(key, JSON.stringify(value));
  const localDateKey = (date = new Date()) => [date.getFullYear(), String(date.getMonth()+1).padStart(2,"0"), String(date.getDate()).padStart(2,"0")].join("-");
  // Use local calendar dates for streaks, but UTC arithmetic for date shifting.
  // This avoids daylight-saving and month/year-boundary errors.
  function shiftDateKey(key, amount) {
    const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(key || ""));
    if (!match) return null;
    const year = Number(match[1]);
    const month = Number(match[2]);
    const day = Number(match[3]);
    const date = new Date(Date.UTC(year, month - 1, day));
    if (date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1 || date.getUTCDate() !== day) {
      return null;
    }
    date.setUTCDate(date.getUTCDate() + amount);
    return date.toISOString().slice(0, 10);
  }

  function readStreak() {
    const stored = read(STREAK_KEY, {});
    const currentValue = Number(stored && stored.current);
    const longestValue = Number(stored && stored.longest);
    const current = Number.isFinite(currentValue) ? Math.max(0, Math.floor(currentValue)) : 0;
    const longest = Number.isFinite(longestValue) ? Math.max(current, 0, Math.floor(longestValue)) : current;
    const lastActive = stored && typeof stored.lastActive === "string" &&
      /^\d{4}-\d{2}-\d{2}$/.test(stored.lastActive) ? stored.lastActive : null;
    return { current, longest, lastActive };
  }

  function getCurrentStreak() {
    const streak = readStreak();
    const today = localDateKey();
    const yesterday = shiftDateKey(today, -1);
    if (streak.lastActive !== today && streak.lastActive !== yesterday) {
      return { ...streak, current:0 };
    }
    return streak;
  }

  // A successful learning session records at most one active day, regardless
  // of how many times the event fires or how many quizzes are passed that day.
  function recordStreakActivity() {
    const stored = readStreak();
    const today = localDateKey();
    if (stored.lastActive === today) {
      const current = getCurrentStreak();
      updateStreakPill();
      renderDashboard();
      return current;
    }

    const current = stored.lastActive === shiftDateKey(today, -1)
      ? stored.current + 1
      : 1;
    const next = {
      current,
      longest: Math.max(stored.longest, current),
      lastActive: today
    };
    save(STREAK_KEY, next);
    updateStreakPill();
    renderDashboard();
    return next;
  }

  // A visitor has started learning once they have practised on any day, passed a quiz,
  // saved a resource or added words to learn. Until then the streak strip and the
  // empty dashboard are hidden, so a first visit starts with the content itself.
  function hasStarted() {
    const streak = readStreak();
    if (streak.lastActive || streak.longest > 0) return true;
    if ((read("englisity-vocab-stats-v1", {}).passed || 0) > 0) return true;
    if (read(BOOKMARKS, []).length) return true;
    const words = read("englisity-vocab-learning-v2", {});
    return !!(words && ((words.saved && words.saved.length) || (words.known && words.known.length)));
  }
  function syncStartedState() {
    const started = hasStarted();
    document.querySelectorAll(".eng-progress").forEach(el => { el.hidden = !started; });
    const dash = document.getElementById("myDashboard");
    if (dash) dash.hidden = !started && location.hash !== "#myDashboard";
  }
  window.addEventListener("hashchange", () => syncStartedState());

  window.EnglisityProgress = window.EnglisityProgress || {};
  window.EnglisityProgress.recordActivity = recordStreakActivity;
  window.EnglisityProgress.getStreak = getCurrentStreak;
  window.addEventListener("storage", event => {
    if (event.key === STREAK_KEY) {
      updateStreakPill();
      renderDashboard();
    }
  });
  window.addEventListener("pageshow", () => {
    updateStreakPill();
    renderDashboard();
  });
  const page = location.pathname.split("/").pop() || "index.html";
  const labels = { "index.html":"Home", "reading.html":"Reading", "listening.html":"Listening", "writing.html":"Writing", "speaking.html":"Speaking", "vocabulary.html":"Vocabulary", "articles.html":"Articles", "podcasts.html":"Podcasts" };
  const progress = read(KEY, { visits:{}, completed:{}, minutes:0 });
  progress.visits[page] = (progress.visits[page] || 0) + 1;
  save(KEY, progress);

  const styles = document.createElement("style");
  styles.textContent = `
    .eng-progress{max-width:1160px;margin:18px auto;padding:18px 22px;background:#fff;border:1px solid #e5eaf3;border-radius:16px;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
    .eng-progress strong{color:#272f40}.eng-progress small{display:block;color:var(--ink-759287,#818b9f);margin-top:3px}
    .eng-streak-pill{display:inline-flex;align-items:center;padding:8px 11px;border-radius:999px;background:#fff4df;color:#9a5b08;font-size:13px;font-weight:800;white-space:nowrap}
    .eng-progress a,.eng-progress button{border:1px solid #e5eaf4;background:#f7f9fd;color:#646cde;padding:9px 12px;border-radius:9px;font:inherit;font-size:13px;font-weight:700;cursor:pointer}
    .eng-progress-actions{display:flex;gap:8px;flex-wrap:wrap}
    .eng-dashboard{max-width:1160px;margin:0 auto 36px;padding:0 24px}
    .eng-dashboard-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
    .eng-stat,.eng-bookmarks{background:#fff;border:1px solid #e5eaf3;border-radius:15px;padding:18px}
    .eng-stat b{display:block;font-size:24px;color:#272f40}.eng-stat span,.eng-bookmarks p{color:var(--ink-759287,#818b9f);font-size:13px}
    .eng-bookmarks{grid-column:1/-1}.eng-bookmark-list{display:flex;flex-wrap:wrap;gap:9px}.eng-bookmark-list a{padding:8px 11px;border-radius:9px;background:#edf2ff;color:#646cde;font-size:13px;font-weight:700}
    .eng-save{border:1px solid #e5eaf4;background:#fff;color:#646cde;border-radius:8px;padding:7px 10px;font:inherit;font-size:12px;font-weight:700;cursor:pointer;margin-top:12px}
    .eng-save.saved{background:#eaf7ef;border-color:#bce4cb;color:#187344}
    .eng-timer{margin-top:16px;padding:14px;border-radius:12px;background:#f6f8fc;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
    .eng-timer output{font-size:20px;font-weight:800;font-variant-numeric:tabular-nums;color:#272f40;min-width:62px}
    .eng-timer button{border:1px solid #e5eaf4;background:#fff;border-radius:8px;padding:7px 10px;cursor:pointer}
    .eng-autosave{font-size:12px;color:var(--ink-759287,#818b9f);margin-top:7px}
    @media(max-width:650px){.eng-dashboard-grid{grid-template-columns:1fr}.eng-dashboard{padding:0 16px}.eng-progress{margin:14px 12px}}
  `;
  document.head.appendChild(styles);

  const nav = document.querySelector(".topbar");
  // Keep passage-test workspaces focused: do not inject the learning progress strip here.
  if (nav && !document.body.classList.contains("passage-test-page") && !/^listening-test-/.test(page) && page.replace(/\.html$/, "") !== "stats") {
    const vocabLink = document.createElement("a");
    vocabLink.href = page === "index.html" ? "pages/vocabulary.html" : "../pages/vocabulary.html";
    vocabLink.textContent = "Vocabulary";
    vocabLink.className = "eng-vocab-nav";
    const siteNav = nav.querySelector(".nav");
    if (siteNav && !siteNav.querySelector(".eng-vocab-nav")) siteNav.appendChild(vocabLink);
    const strip = document.createElement("section");
    strip.className = "eng-progress";
    strip.innerHTML = '<div><strong>My learning</strong><small>Progress is saved on this device.</small></div><div class="eng-progress-actions"><span class="eng-streak-pill" id="engStreakPill">🔥 0-day streak</span><a href="' + (page === "index.html" ? "pages/progress.html" : "../pages/progress.html") + '">My progress</a><a href="' + (page === "index.html" ? "pages/vocabulary.html" : "../pages/vocabulary.html") + '">Daily practice</a></div>';
    updateStreakPill();
    nav.insertAdjacentElement("afterend", strip);
    syncStartedState();
  }

  function bookmarkButton(element, title, url) {
    if (!title || !url || url === "#" || element.querySelector(".eng-save")) return;
    const id = url;
    const list = read(BOOKMARKS, []);
    const button = document.createElement("button");
    button.type = "button";
    button.className = "eng-save" + (list.some(x=>x.url===id) ? " saved" : "");
    button.textContent = list.some(x=>x.url===id) ? "Saved" : "Save resource";
    button.addEventListener("click", event => {
      // The button sits inside a clickable card (writing tasks): save only, don't open the task.
      event.stopPropagation();
      event.preventDefault();
      let items = read(BOOKMARKS, []);
      if (items.some(x=>x.url===id)) {
        items = items.filter(x=>x.url!==id);
        button.textContent = "Save resource";
        button.classList.remove("saved");
      } else {
        items.push({title, url:id});
        button.textContent = "Saved";
        button.classList.add("saved");
      }
      save(BOOKMARKS, items);
      renderDashboard();
    });
    element.appendChild(button);
  }

  function scanBookmarks() {
    document.querySelectorAll(".resource-card").forEach(card => {
      const link = card.querySelector('a[href]');
      const title = card.querySelector("h3")?.textContent?.trim();
      if (link && title) bookmarkButton(card,title,link.getAttribute("href"));
    });
    document.querySelectorAll(".task-library-card").forEach(card => {
      const title = card.querySelector("strong")?.textContent?.trim() || card.textContent.trim();
      const t1 = card.dataset.openTaskDetail, t2 = card.dataset.openTask2Detail;
      const oldId = location.pathname + "#" + (card.dataset.task1Category || card.dataset.task2Category || title.toLowerCase().replace(/[^a-z0-9]+/g,"-"));
      const id = t1 ? location.pathname + "#task1/" + t1 : t2 ? location.pathname + "#task2/" + t2 : oldId;
      // Move a bookmark saved with the old shared address to this task's own address.
      if (id !== oldId) {
        const items = read(BOOKMARKS, []);
        const old = items.find(x => x.url === oldId && x.title === title);
        if (old) { old.url = id; save(BOOKMARKS, items); }
      }
      bookmarkButton(card,title,id);
    });
  }

  function updateStreakPill() {
    const pill = document.getElementById("engStreakPill");
    if (!pill) return;
    const streak = getCurrentStreak();
    pill.textContent = "🔥 " + streak.current + "-day streak";
    pill.title = "Longest streak: " + (streak.longest || 0) + " days";
    syncStartedState();
  }

  function renderDashboard() {
    const target = document.getElementById("engDashboardContent");
    if (!target) return;
    const data = read(KEY,{visits:{},completed:{},minutes:0});
    const totalVisits = Object.values(data.visits || {}).reduce((a,b)=>a+b,0);
    const totalCompleted = Object.values(data.completed || {}).reduce((a,b)=>a+b,0);
    const vocabStats = read("englisity-vocab-stats-v1",{passed:0,words:[]});
    const saved = read(BOOKMARKS,[]);
    const streak = getCurrentStreak();
    target.innerHTML = '<div class="eng-dashboard-grid"><div class="eng-stat"><b>'+totalVisits+'</b><span>Page visits</span></div><div class="eng-stat"><b>'+(vocabStats.passed||0)+'</b><span>Vocabulary quizzes passed</span></div><div class="eng-stat"><b>🔥 '+streak.current+'</b><span>Current streak</span></div><div class="eng-stat"><b>'+(streak.longest||0)+'</b><span>Longest streak</span></div><div class="eng-stat"><b>'+saved.length+'</b><span>Saved resources</span></div><div class="eng-bookmarks"><strong>Saved resources</strong><div class="eng-bookmark-list">'+(saved.length?saved.map(x=>'<a href="'+String(x.url).replace(/&/g,"&amp;").replace(/"/g,"&quot;")+'">'+String(x.title).replace(/&/g,"&amp;").replace(/</g,"&lt;")+'</a>').join(""):'<p>You have not saved any resources yet. Use “Save resource” on an existing resource.</p>')+'</div></div></div>';
  }

  // The old home "dashboard" only counted page visits; My progress now lives on pages/progress.html.
  function addDashboard() {
    if (page === "index.html" && location.hash === "#myDashboard") location.replace("pages/progress.html");
  }

  function addTimer() {
    const timerConfigs = [
      { selector: "#task1Draft", label: "Task 1 timer", minutes: 20 },
      { selector: "#task2Draft", label: "Task 2 timer", minutes: 40 },
      { selector: "#writingDraft", label: "Writing timer", minutes: 40 }
    ];

    timerConfigs.forEach(({ selector, label, minutes }) => {
      const editor = document.querySelector(selector);
      if (!editor || document.querySelector(".mw-bar") || editor.parentElement.querySelector(".eng-timer")) return;

      const panel = document.createElement("div");
      panel.className = "eng-timer";
      panel.innerHTML = '<strong>' + label + '</strong><output aria-live="off">' +
        String(minutes).padStart(2, "0") + ':00</output><button type="button" class="eng-timer-start">Start</button><button type="button" class="eng-timer-reset">Reset</button><span class="helper">Optional practice timer. It does not affect your draft.</span>';
      editor.insertAdjacentElement("beforebegin", panel);

      let remaining = minutes * 60;
      let interval = null;
      const output = panel.querySelector("output");
      const startButton = panel.querySelector(".eng-timer-start");
      const resetButton = panel.querySelector(".eng-timer-reset");
      const paint = () => {
        output.textContent = String(Math.floor(remaining / 60)).padStart(2, "0") +
          ":" + String(remaining % 60).padStart(2, "0");
      };

      startButton.addEventListener("click", () => {
        if (interval) {
          clearInterval(interval);
          interval = null;
          startButton.textContent = "Resume";
          return;
        }
        if (remaining <= 0) remaining = minutes * 60;
        startButton.textContent = "Pause";
        interval = setInterval(() => {
          remaining = Math.max(0, remaining - 1);
          paint();
          if (remaining === 0) {
            clearInterval(interval);
            interval = null;
            startButton.textContent = "Start again";
          }
        }, 1000);
      });

      resetButton.addEventListener("click", () => {
        clearInterval(interval);
        interval = null;
        remaining = minutes * 60;
        paint();
        startButton.textContent = "Start";
      });

      paint();
    });
  }

  function initAutosave() {
    const fields=[...document.querySelectorAll("#task1Draft,#task2Draft,#writingDraft")];
    fields.forEach(field=>{
      let status=field.parentElement.querySelector(".eng-autosave");
      if(!status){status=document.createElement("div");status.className="eng-autosave";field.insertAdjacentElement("afterend",status);}
      field.addEventListener("input",()=>{
        let key = "atlas-writing-draft";
        if (field.id === "task1Draft") {
          key = field.dataset.taskId
            ? "englisity-task1-" + field.dataset.taskId + "-draft"
            : "englisity-task1-draft";
        } else if (field.id === "task2Draft" && field.dataset.taskId) {
          key = "englisity-task2-" + field.dataset.taskId + "-draft";
        }
        localStorage.setItem(key, field.value);
        status.textContent = "Autosaved in this browser.";
      });
    });
  }

  window.addEventListener("englisity:quiz-passed", recordStreakActivity);

  // Site footer on every page (like a normal website footer): practice links, learning links,
  // About / Share questions / Report a problem, and contact. Hidden inside full tests so students are not distracted.
  const ICON={
    home:'<path d="M3 10.5 12 3l9 7.5V20a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    book:'<path d="M2 5.5C4.5 4 8 4 12 6c4-2 7.5-2 10-.5V19c-2.5-1.5-6-1.5-10 .5-4-2-7.5-2-10-.5z"/><path d="M12 6v13.5"/>',
    headphones:'<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1v-6h3zM3 19a2 2 0 0 0 2 2h1v-6H3z"/>',
    pen:'<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    mic:'<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v4M8 21h8"/>',
    cards:'<rect x="3" y="6" width="14" height="14" rx="2"/><path d="M7 3h12a2 2 0 0 1 2 2v12"/>',
    news:'<path d="M4 4h13v16H6a2 2 0 0 1-2-2z"/><path d="M17 8h3v10a2 2 0 0 1-2 2M8 8h5M8 12h5M8 16h3"/>',
    podcast:'<circle cx="12" cy="11" r="3"/><path d="M12 14v7M6.3 16.5a8 8 0 1 1 11.4 0"/>',
    info:'<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>',
    share:'<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M12 7v6M9 10h6"/>',
    flag:'<path d="M4 21V4M4 4h12l-2 4 2 4H4"/>',
    send:'<path d="M22 2 11 13M22 2l-7 20-4-9-9-4z"/>',
    mail:'<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
    chart:'<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'
  };
  const icon=n=>'<svg class="sf-icon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'+ICON[n]+'</svg>';
  function addSiteFooter(){
    if(document.querySelector(".site-footer"))return;
    const inTest=!!document.querySelector("#resizableTest, #testArea, .test-main, #levelTest");
    if(inTest)return;
    const inSub=/\/(pages|articles)\//.test(location.pathname);
    const root=inSub?"../":"";
    const pg=root+"pages/";
    const title=(document.title||"").replace(/\s*[—|-]\s*Englisity.*$/i,"").trim()||"This page";
    const reportHref=()=>pg+"share.html?type=report&page="+encodeURIComponent(title+" ("+location.pathname+location.hash+")");
    const link=(href,ic,text,ext)=>'<a href="'+href+'"'+(ext?' target="_blank" rel="noopener"':'')+'>'+icon(ic)+'<span>'+text+'</span></a>';
    const col=(h,items)=>'<div class="sf-col"><h2>'+h+'</h2>'+items.join("")+'</div>';
    const f=document.createElement("footer");
    f.className="site-footer";
    f.innerHTML='<div class="sf-inner"><div class="sf-grid">'+
      col("Practice",[link(root+"index.html","home","Home"),link(pg+"reading.html","book","Reading"),link(pg+"listening.html","headphones","Listening"),link(pg+"writing.html","pen","Writing"),link(pg+"speaking.html","mic","Speaking")])+
      col("Learn",[link(pg+"vocabulary.html","cards","Vocabulary"),link(pg+"articles.html","news","Articles"),link(pg+"podcasts.html","podcast","Podcasts"),link(pg+"progress.html","chart","My progress")])+
      col("Englisity",[link(pg+"about.html","info","About Englisity"),link(pg+"share.html","share","Share your exam questions"),'<a href="'+reportHref()+'" data-report-link>'+icon("flag")+'<span>Report a problem</span></a>'])+
      col("Connect",[link("https://t.me/TokhirovEnglisity","send","Telegram channel",true),link("mailto:tokhirovs112@gmail.com","mail","Contact us")])+
      '</div><div class="sf-bottom"><a class="sf-brand" href="'+root+'index.html"><img src="'+root+'assets/englisity-mark.svg?v=20261211-logo" alt="" width="28" height="28"><span>Englisity</span></a><span class="sf-copy">© '+new Date().getFullYear()+' Englisity · Free IELTS practice</span></div></div>';
    f.querySelector("[data-report-link]").addEventListener("click",e=>{e.currentTarget.href=reportHref();});
    document.querySelectorAll("footer.footer, footer.home-footer, .eng-site-links").forEach(el=>el.remove());
    const scripts=document.body.querySelector(":scope > script");
    document.body.insertBefore(f,scripts||null);
  }
  const footerStyles=document.createElement("style");
  footerStyles.textContent=".site-footer{margin-top:48px;background:#e8ebf1;border-top:1px solid #d8dde6;color:#2c3546;font-size:15px}.sf-inner{max-width:1180px;margin:0 auto;padding:44px 24px 26px}.sf-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:28px}.sf-col h2{font-size:16px;font-weight:700;margin:0 0 14px;color:#2a2e5c;letter-spacing:0}.sf-col a{display:flex;align-items:center;gap:10px;padding:7px 0;color:#383e6c;text-decoration:none;line-height:1.3}.sf-col a:hover{color:#4a4eb1}.sf-col a:hover span{text-decoration:underline}.sf-icon{width:17px;height:17px;flex:none;color:#4e5594}.sf-bottom{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;margin-top:32px;padding-top:22px;border-top:1px solid #d5dae4}.sf-brand{display:flex;align-items:center;gap:10px;color:#2a2e5c;font-weight:700;font-size:17px;text-decoration:none}.sf-brand img{border-radius:7px}.sf-copy{color:#555d6d;font-size:14px}html[data-theme=\"dark\"] .site-footer{background:#161719;border-color:#232427;color:#dcdcdc}html[data-theme=\"dark\"] .sf-col h2,html[data-theme=\"dark\"] .sf-brand{color:#f2f2f2}html[data-theme=\"dark\"] .sf-col a{color:#cccccc}html[data-theme=\"dark\"] .sf-icon{color:#a2aefe}html[data-theme=\"dark\"] .sf-bottom{border-color:#232427}html[data-theme=\"dark\"] .sf-copy{color:#aaaaaa}@media(max-width:820px){.sf-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 18px}.sf-inner{padding:34px 20px 22px}}@media(max-width:380px){.sf-grid{grid-template-columns:1fr}}@media print{.site-footer{display:none}}";
  document.head.appendChild(footerStyles);

  // "Spot a mistake? Report it" next to test and quiz results, with this page filled in.
  const REPORT_TARGETS=[
    ["#testResult","inside"],
    ["#results > h2","after"],
    ["#articleLearning .al-score","after"],
    ["#quizArea .vocab-result > h3","after"]
  ];
  function addResultReportLinks(){
    if(page.replace(/\.html$/,"")==="share")return;
    const inSub=/\/(pages|articles)\//.test(location.pathname);
    const base=inSub?"../pages/":"pages/";
    REPORT_TARGETS.forEach(([selector,where])=>{
      document.querySelectorAll(selector).forEach(el=>{
        if(!el.textContent.trim()||el.hidden)return;
        const holder=where==="inside"?el:el.parentElement;
        if(holder.querySelector(":scope > .eng-report-inline"))return;
        const title=(document.title||"").replace(/\s*[—|-]\s*Englisity.*$/i,"").trim()||"This page";
        const a=document.createElement("a");
        a.className="eng-report-inline";
        a.href=base+"share.html?type=report&kind="+encodeURIComponent("Wrong answer in a test")+"&page="+encodeURIComponent(title+" ("+location.pathname+location.hash+")");
        a.textContent="Spot a mistake? Report it";
        if(where==="inside"){holder.appendChild(document.createElement("br"));holder.appendChild(a);}
        else el.insertAdjacentElement("afterend",a);
      });
    });
  }
  let reportLinkTimer=null;


  // ---- Private usage statistics (no cookies, no names; owner-only stats page) ----
  // Sends small anonymous events to /api/track on the live site only. Counts every visitor (owner, 17 Dec:
  // "track everything, even automated programs"): automated browsers are sent with bot:true and shown as
  // "Automated" on the stats page; only the owner's own devices ("don't count my visits") are left out.
  const NOOP={add(){},start(){},finish(){},view(){}};// (Track.finish is wrapped below to keep a local history)
  const Track=(()=>{try{
    if(typeof navigator==="undefined"||typeof crypto==="undefined"||!crypto.getRandomValues)return NOOP;
    let debug=false;try{debug=localStorage.getItem("englisity-track-debug")==="1";}catch(e){}
    const live=debug||(location.protocol==="https:"&&!/^(localhost|127\.|0\.0\.0\.0)/.test(location.hostname));
    const bot=!!navigator.webdriver;
    const slug=page.replace(/\.html$/,"");
    const inArticle=/\/articles\//.test(location.pathname);
    const SECTION_OF={index:"home",reading:"reading","passage-1":"reading","passage-2":"reading","passage-3":"reading","full-tests":"reading",listening:"listening",writing:"writing",speaking:"speaking",vocabulary:"vocabulary",articles:"articles",podcasts:"podcasts",about:"about",share:"share",stats:"stats"};
    const mockPart=(slug.match(/^mock-\d+-(listening|reading|writing|speaking)$/)||[])[1];
    const section=inArticle?"articles":SECTION_OF[slug]||mockPart||(document.getElementById("resizableTest")?"reading":/^listening-test/.test(slug)?"listening":"other");
    let ignored=false;try{ignored=localStorage.getItem("englisity-track-ignore")==="1";}catch(e){}
    // Not counted: the owner's own devices and the stats page itself.
    const enabled=live&&!ignored&&section!=="stats";
    const rid=()=>Array.from(crypto.getRandomValues(new Uint8Array(12)),b=>(b%36).toString(36)).join("");
    let vid="",sid="";
    try{vid=localStorage.getItem("englisity-vid")||"";if(!/^[a-z0-9]{8,40}$/.test(vid)){vid=rid();localStorage.setItem("englisity-vid",vid);}}catch(e){vid=rid();}
    try{sid=sessionStorage.getItem("englisity-sid")||"";if(!/^[a-z0-9]{8,40}$/.test(sid)){sid=rid();sessionStorage.setItem("englisity-sid",sid);}}catch(e){sid=rid();}
    const queue=[];
    const testName=(document.title||"").replace(/\s*[—|-]\s*(IELTS Reading|IELTS Listening)?\s*\|?\s*Englisity.*$/i,"").replace(/\s*[—|]\s*IELTS Reading$/i,"").trim();
    function flush(useBeacon){
      if(!enabled||!queue.length)return;
      const body=JSON.stringify(Object.assign({vid,sid,events:queue.splice(0,25)},bot?{bot:true}:{}));
      const url="/api/track";
      if(useBeacon&&navigator.sendBeacon){navigator.sendBeacon(url,new Blob([body],{type:"application/json"}));}
      else{fetch(url,{method:"POST",headers:{"Content-Type":"application/json"},body,keepalive:true}).catch(()=>{});}
      if(queue.length)flush(useBeacon);
    }
    function add(type,extra){if(!enabled)return;queue.push(Object.assign({type,section,path:location.pathname.slice(0,120)},extra||{}));if(queue.length>=10)flush(false);}
    // Active time: counted in 15-second steps while the page is visible and the student is busy.
    // During a test (between start and finish) every visible minute counts: students read a passage for
    // minutes without touching the screen (17 Dec: a 59-minute reading test was recorded as 9 minutes).
    // Elsewhere: a touch, scroll, key or playing audio in the last 3 minutes. Hidden tabs are not counted.
    let lastInput=Date.now(),activeSecs=0,testRunning=false;
    ["pointerdown","keydown","scroll","touchstart","wheel","input"].forEach(ev=>addEventListener(ev,()=>{lastInput=Date.now();},{passive:true,capture:true}));
    setInterval(()=>{
      if(document.visibilityState!=="visible")return;
      const playing=[...document.querySelectorAll("audio,video")].some(a=>!a.paused&&!a.ended);
      if(playing||testRunning||Date.now()-lastInput<180000){activeSecs+=15;if(activeSecs>=60){add("active",{seconds:activeSecs});activeSecs=0;}}
    },15000);
    const leave=()=>{if(activeSecs){add("active",{seconds:activeSecs});activeSecs=0;}flush(true);};
    addEventListener("pagehide",leave);
    document.addEventListener("visibilitychange",()=>{if(document.visibilityState==="hidden")leave();});
    setInterval(()=>flush(false),60000);
    return {
      add,
      start(){testRunning=true;add("start",{item:(section==="listening"?"Listening: ":section==="articles"?"Article quiz: ":section==="writing"?"Writing: ":section==="speaking"?"Speaking: ":"Reading: ")+testName});},
      finish(score,total,name,wrong){testRunning=false;add("finish",Object.assign({item:name||((section==="listening"?"Listening: ":section==="articles"?"Article quiz: ":section==="writing"?"Writing: ":section==="speaking"?"Speaking: ":"Reading: ")+testName),score,total},wrong?{wrong}:{}));},
      view(){add("view",{ref:document.referrer||""});}
    };
  }catch(e){return NOOP;}})();
  // Every finished test, quiz and AI check is also kept on this device for "My progress" (pages/progress.html).
  const sendFinish=Track.finish;
  Track.finish=function(score,total,name,wrong){
    try{
      const item=name||((/listening/.test(page)?"Listening: ":"Reading: ")+(document.title||"").replace(/\s*[—|-]\s*(IELTS Reading|IELTS Listening)?\s*\|?\s*Englisity.*$/i,"").trim());
      const h=read("englisity-history-v1",[]);const list=Array.isArray(h)?h:[];
      const last=list[list.length-1];
      if(!(last&&last.item===item&&last.score===score&&Date.now()-last.at<60000)){
        list.push({at:Date.now(),item:String(item).slice(0,140),score:+score||0,total:+total||0,path:location.pathname.slice(0,140),exam:document.body.classList.contains("exam-mode")||((document.getElementById("modeTitle")||{}).textContent||"").trim()==="Exam mode"});
        save("englisity-history-v1",list.slice(-300));
      }
    }catch(e){}
    askFeedback(name,score,total);
    return sendFinish.apply(this,arguments);
  };
  // "How was this test?" card (js/feedback.js, loaded only when needed), shortly after a result shows.
  function askFeedback(name,score,total){
    try{
      // Not after the 5-minute level test: a new student should see the result and the next step first.
      if(/^Quick start/.test(name||""))return;
      // Full mock tests: ask once, only after all four parts are finished (not between parts, like exam day).
      const mk=location.pathname.match(/\/mock-(\d+)-/);
      if(mk){
        if(!(window.EnglisityMock&&window.EnglisityMock.complete("mock-"+mk[1])))return;
        name="Full Mock Test "+parseInt(mk[1],10);
      }
      const item=String(name||((/listening/.test(page)?"Listening: ":"Reading: ")+(document.title||"").replace(/\s*[—|-]\s*(IELTS Reading|IELTS Listening)?\s*\|?\s*Englisity.*$/i,"").trim())).slice(0,140);
      const exam=document.body.classList.contains("exam-mode")||((document.getElementById("modeTitle")||{}).textContent||"").trim()==="Exam mode";
      const go=()=>window.EnglisityFeedback&&window.EnglisityFeedback.ask({item,score,total,exam});
      setTimeout(()=>{
        if(window.EnglisityFeedback)return go();
        if(!FEATURES_SRC)return;
        const s=document.createElement("script");s.src=new URL("feedback.js?v=20261130-1",FEATURES_SRC).href;s.onload=go;document.head.appendChild(s);
      },1500);
    }catch(e){}
  }
  window.EnglisityTrack=Track;
  function initTracking(){
    Track.view();
    // Test started: mode buttons on reading/listening tests and the article quiz button.
    document.addEventListener("click",e=>{
      const b=e.target.closest("#practiceModeButton,#examModeButton,#practice,#exam,#finishedReadingBtn");
      if(b)Track.start();
      const sq=e.target.closest("#questionList .question-item button");
      if(sq&&/speaking/.test(page)){const q=sq.closest(".question-item").querySelector(".question-text");if(q)Track.add("open",{item:q.textContent.trim().slice(0,160)});}
      const vs=e.target.closest("#startAllStudy,#startDueStudy,#startSavedStudy,#practiseShown");
      if(vs)Track.add("start",{item:"Vocabulary flashcards"});
    },true);
    // Writing task opened (via #task1/… or #task2/… links).
    const openWriting=()=>{const m=location.hash.match(/^#(task[12])\/([\w-]+)/);if(!m||!/writing/.test(page))return;setTimeout(()=>{const t=document.getElementById(m[1]+"TaskTitle");const name=(t&&t.textContent.trim())||m[2];Track.add("open",{item:(m[1]==="task1"?"Task 1: ":"Task 2: ")+name});},400);};
    addEventListener("hashchange",openWriting);openWriting();
    // Test finished: read the score when the result appears (once per result).
    const seen=new Set();
    const check=()=>{
      [["#testResult",/(\d+)\s*\/\s*(\d+)/],["#results > h2",/(\d+)\s*\/\s*(\d+)/],[".al-complete",/(\d+)\s*\/\s*(\d+)/]].forEach(([sel,re])=>{
        const el=document.querySelector(sel);if(!el||el.hidden||!el.offsetParent)return;
        const m=el.textContent.match(re);if(!m)return;const key=sel+"|"+m[0]+"|"+el.textContent.length;
        if(seen.has(key))return;seen.add(key);
        // Which question numbers were wrong (helps the owner spot hard questions or a wrong answer key).
        let wrong=[];
        if(sel==="#testResult")wrong=[...document.querySelectorAll(".question-feedback.incorrect,[id^=f].incorrect")].map(f=>(f.id.match(/^f(\d+)$/)||[])[1]).filter(Boolean);
        else if(sel==="#results > h2")wrong=[...document.querySelectorAll("#groups .q.bad[data-n]")].map(q=>q.dataset.n);
        Track.finish(+m[1],+m[2],null,[...new Set(wrong)].slice(0,60).join(",")||undefined);
      });
      const vq=document.querySelector("#quizArea .vocab-result > h3");
      if(vq&&!seen.has("vq|"+vq.textContent)){const m=vq.textContent.match(/(\d+)\s*\/\s*(\d+)/);if(m){seen.add("vq|"+vq.textContent);Track.finish(+m[1],+m[2],"Vocabulary quiz");}}
    };
    let t=null;new MutationObserver(()=>{clearTimeout(t);t=setTimeout(check,300);}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:["hidden"]});
  }
  document.addEventListener("DOMContentLoaded",()=>{
    try{initTracking();}catch(e){}
    addSiteFooter();
    new MutationObserver(()=>{clearTimeout(reportLinkTimer);reportLinkTimer=setTimeout(addResultReportLinks,150);}).observe(document.body,{childList:true,subtree:true});
    addDashboard();scanBookmarks();addTimer();initAutosave();
    const observer=new MutationObserver(()=>scanBookmarks());
    observer.observe(document.body,{childList:true,subtree:true});
  });
})();
// One menu on every device (A2, 11 Dec 2026): a left sidebar on laptops and desktops (≥1024px) and the SAME
// menu as a slide-in drawer on tablets and phones, opened by the top bar's ☰ button. Built from the page's
// own menu links, plus "Full mock tests" and "My progress". Settings (theme, install) sit apart from the links.
// Exam screens (reading and listening tests) keep the top bar so the test has the full width.
(function () {
  if (document.querySelector(".sb")) return;
  // The owner's statistics page uses the whole width (owner asked to remove the left menu there, 9 Dec).
  // Nor on the 5-minute level test, which fills the whole screen.
  if (/\/(stats|level-test)(\.html)?$/.test(location.pathname)) return;
  const nav = document.getElementById("navigation");
  const topbar = document.querySelector(".topbar");
  if (!nav || !topbar) return;
  // The sidebar now shows on test pages too (consistent menu everywhere); full-screen test views cover it themselves.
  const home = nav.querySelector('a[href$="index.html"]');
  const prefix = home ? home.getAttribute("href").replace(/index\.html$/, "") : "";
  const ICONS = {
    home: '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    mock: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    reading: '<path d="M3 5a2 2 0 0 1 2-2h5v17H5a2 2 0 0 0-2 2zM21 5a2 2 0 0 0-2-2h-5v17h5a2 2 0 0 1 2 2z"/>',
    listening: '<path d="M4 15v-3a8 8 0 0 1 16 0v3"/><rect x="3" y="14" width="4" height="7" rx="1.5"/><rect x="17" y="14" width="4" height="7" rx="1.5"/>',
    writing: '<path d="M4 20h4L19 9l-4-4L4 16z"/><path d="M14 6l4 4"/>',
    speaking: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>',
    vocabulary: '<rect x="3" y="5" width="13" height="15" rx="2"/><path d="M8 3h11a2 2 0 0 1 2 2v13"/>',
    articles: '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h8M8 15h4"/>',
    podcasts: '<circle cx="12" cy="11" r="3"/><path d="M6.5 16a8 8 0 1 1 11 0M12 14v7"/>',
    progress: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'
  };
  const icon = k => '<svg viewBox="0 0 24 24" aria-hidden="true">' + (ICONS[k] || ICONS.articles) + '</svg>';
  const here = location.pathname.replace(/\/index\.html$/, "/").replace(/\.html$/, "");
  const isHere = href => { try { const u = new URL(href, location.href); return u.pathname.replace(/\/index\.html$/, "/").replace(/\.html$/, "") === here && !u.hash; } catch (e) { return false; } };
  const linkFor = (label, href, key) => '<a href="' + href + '"' + (isHere(href) ? ' class="on" aria-current="page"' : "") + ">" + icon(key) + "<span>" + label + "</span></a>";
  const byText = t => [...nav.querySelectorAll("a")].find(a => a.textContent.trim().toLowerCase() === t);
  const hrefOf = (t, fallback) => (byText(t) && byText(t).getAttribute("href")) || fallback;
  const inPages = /\/pages\//.test(location.pathname);
  const P = name => (inPages ? "" : prefix + "pages/") + name + ".html";
  let streak = 0;
  try { streak = Math.max(0, Math.floor(Number((JSON.parse(localStorage.getItem("englisity-quiz-streak-v1") || "{}") || {}).current) || 0)); } catch (e) {}
  // Also count days in a row with any finished test (saved history), like the home page calendar.
  try {
    const k = d => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    const days = new Set((JSON.parse(localStorage.getItem("englisity-history-v1") || "[]") || []).filter(x => x && x.at).map(x => k(new Date(x.at))));
    const d = new Date(); if (!days.has(k(d))) d.setDate(d.getDate() - 1);
    let run = 0; while (days.has(k(d))) { run++; d.setDate(d.getDate() - 1); }
    streak = Math.max(streak, run);
  } catch (e) {}
  const aside = document.createElement("aside");
  aside.className = "sb";
  aside.id = "sbMenu";
  aside.setAttribute("aria-label", "Main menu");
  aside.innerHTML =
    '<div class="sb-top"><a class="sb-brand" href="' + prefix + 'index.html"><img src="' + prefix + 'assets/englisity-mark.svg?v=20261211-logo" alt=""><span>Englisity<small>LEARN WITH PURPOSE</small></span></a>' +
    '<button class="sb-collapse" type="button" aria-label="Hide menu" title="Hide menu"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="3"/><path d="M9 4v16"/></svg></button></div>' +
    '<nav class="sb-nav">' +
    linkFor("Home", prefix + "index.html", "home") +
    '<div class="sb-label">IELTS Practice</div>' +
    linkFor("Full mock tests", P("mock-tests"), "mock") +
    linkFor("Reading", hrefOf("reading", P("reading")), "reading") +
    linkFor("Listening", hrefOf("listening", P("listening")), "listening") +
    linkFor("Writing", hrefOf("writing", P("writing")), "writing") +
    linkFor("Speaking", hrefOf("speaking", P("speaking")), "speaking") +
    '<div class="sb-label">Learning Library</div>' +
    linkFor("Vocabulary", hrefOf("vocabulary", P("vocabulary")), "vocabulary") +
    linkFor("Articles", hrefOf("articles", P("articles")), "articles") +
    linkFor("Podcasts", hrefOf("podcasts", P("podcasts")), "podcasts") +
    '<div class="sb-label">You</div>' +
    linkFor("My progress", prefix + "pages/progress.html", "progress") +
    "</nav>" +
    '<div class="sb-foot"><div class="sb-streak"><b>' + (streak > 0 ? "🔥 " + streak + "-day streak" : "🔥 Start a streak today") + "</b><small>" + (streak > 0 ? "Practise today to keep it going" : "Finish any test to begin") + '</small></div>' +
    '<div class="sb-settings" role="group" aria-label="Settings"><div class="sb-label">Settings</div>' +
    '<div class="sb-appear" role="radiogroup" aria-label="Appearance">' +
    '<button type="button" role="radio" data-mode="light" aria-checked="false" title="Light"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg><span>Light</span></button>' +
    '<button type="button" role="radio" data-mode="dark" aria-checked="false" title="Dark"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg><span>Dark</span></button>' +
    '<button type="button" role="radio" data-mode="system" aria-checked="false" title="System: follows your device"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/></svg><span>System</span></button>' +
    '</div></div></div>';
  document.body.insertBefore(aside, document.body.firstChild);
  if (document.documentElement.classList.contains("snowcap")) aside.querySelectorAll('img[src*="englisity-mark.svg"]').forEach(img => { img.src = img.getAttribute("src").replace(/englisity-mark\.svg(\?[^"]*)?$/, "englisity-mark-winter.svg?v=20261211-logo"); });
  document.body.classList.add("has-sb");
  // "Hide menu" button: the sidebar shrinks to an icon rail; remembered on this device.
  try { if (localStorage.getItem("englisity-sb-mini") === "1") document.body.classList.add("sb-mini"); } catch (e) {}
  const colBtn = aside.querySelector(".sb-collapse");
  const colSync = () => { const mini = document.body.classList.contains("sb-mini"); colBtn.setAttribute("aria-label", mini ? "Show menu" : "Hide menu"); colBtn.title = mini ? "Show menu" : "Hide menu"; colBtn.setAttribute("aria-expanded", mini ? "false" : "true"); };
  colSync();
  const drawerMode = () => window.matchMedia("(max-width: 1023.98px)").matches;
  colBtn.addEventListener("click", () => { if (drawerMode()) return; const mini = document.body.classList.toggle("sb-mini"); try { localStorage.setItem("englisity-sb-mini", mini ? "1" : "0"); } catch (e) {} colSync(); });
  aside.querySelectorAll(".sb-nav a").forEach(a => a.title = a.textContent.trim());
  // While a test is running (the mode gate has gone), hide the sidebar: the exam gets the whole screen, nothing to click away to.
  const gate = document.querySelector(".mode-gate, #modeGate, #modeScreen");
  if (gate) {
    const sync = () => {
      const cs = getComputedStyle(gate);
      const running = gate.hidden || cs.display === "none" || cs.visibility === "hidden" || !gate.isConnected || !!document.fullscreenElement;
      document.body.classList.toggle("sb-test", running);
    };
    sync(); setInterval(sync, 400); document.addEventListener("fullscreenchange", sync);
  }
  // Appearance: Light / Dark / System (follows the device). The choice is saved by window.EnglisityTheme (js/app.js).
  const appear = aside.querySelector(".sb-appear");
  const currentMode = () => { try { const v = localStorage.getItem("englisity-theme"); return v === "light" || v === "dark" ? v : "system"; } catch (e) { return "system"; } };
  const label = () => { const m = currentMode(); appear.querySelectorAll("button").forEach(b => { const on = b.dataset.mode === m; b.setAttribute("aria-checked", on ? "true" : "false"); b.tabIndex = on ? 0 : -1; }); };
  label();
  appear.addEventListener("click", e => {
    const b = e.target.closest("button[data-mode]"); if (!b) return;
    if (window.EnglisityTheme) window.EnglisityTheme.set(b.dataset.mode);
    label();
  });
  appear.addEventListener("keydown", e => {
    if (!/^Arrow(Left|Right|Up|Down)$/.test(e.key)) return;
    e.preventDefault();
    const bs = [...appear.querySelectorAll("button")], i = bs.findIndex(b => b.getAttribute("aria-checked") === "true");
    const next = bs.at((i + (/Right|Down/.test(e.key) ? 1 : -1) + bs.length) % bs.length);
    next.click(); next.focus();
  });
  document.addEventListener("englisity:theme", label);
  // The "Install Englisity" button lives in the hidden top bar: show a copy in the sidebar while it is offered.
  const syncInstall = () => {
    const orig = topbar.querySelector(".pwa-install-button");
    let copy = aside.querySelector(".sb-install");
    if (orig && !orig.hidden && !orig.disabled && getComputedStyle(orig).display !== "none" || orig && orig.offsetParent) {
      if (!copy) { copy = document.createElement("button"); copy.type = "button"; copy.className = "sb-theme sb-install"; copy.addEventListener("click", () => orig.click()); aside.querySelector(".sb-settings").append(copy); }
      copy.textContent = orig.textContent.trim() || "Install Englisity";
    } else if (copy) copy.remove();
  };
  syncInstall();
  new MutationObserver(syncInstall).observe(topbar, { childList: true, subtree: true, attributes: true });
  // Tablets and phones: the ☰ button opens this menu as a drawer instead of the old drop-down list.
  const toggle = document.getElementById("menuToggle");
  const scrim = document.createElement("div");
  scrim.className = "sb-scrim"; scrim.hidden = true;
  document.body.appendChild(scrim);
  const closeBtn = document.createElement("button");
  closeBtn.type = "button"; closeBtn.className = "sb-close"; closeBtn.setAttribute("aria-label", "Close menu");
  closeBtn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  aside.querySelector(".sb-top").appendChild(closeBtn);
  const setOpen = open => {
    document.body.classList.toggle("sb-open", open);
    scrim.hidden = !open;
    if (toggle) toggle.setAttribute("aria-expanded", String(open));
    if (open) { const first = aside.querySelector(".sb-nav a.on") || aside.querySelector(".sb-nav a"); if (first) first.focus({ preventScroll: true }); }
    else if (toggle && aside.contains(document.activeElement)) toggle.focus();
  };
  if (toggle) {
    toggle.setAttribute("aria-controls", "sbMenu");
    toggle.setAttribute("aria-expanded", "false");
    // Capture phase, so the old drop-down handler in app.js never runs while this menu exists.
    toggle.addEventListener("click", e => { e.preventDefault(); e.stopImmediatePropagation(); setOpen(!document.body.classList.contains("sb-open")); }, true);
  }
  closeBtn.addEventListener("click", () => setOpen(false));
  scrim.addEventListener("click", () => setOpen(false));
  aside.addEventListener("click", e => { if (e.target.closest(".sb-nav a")) setOpen(false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && document.body.classList.contains("sb-open")) setOpen(false); });
  window.matchMedia("(min-width: 1024px)").addEventListener("change", e => { if (e.matches) setOpen(false); });
  // Phones: the top menu also gets the new "Full mock tests" link.
  if (!nav.querySelector('a[href$="mock-tests.html"]') && home) {
    const a = document.createElement("a");
    a.href = P("mock-tests"); a.textContent = "Mock tests"; a.className = "nav-mock";
    home.insertAdjacentElement("afterend", a);
  }
})();

// ---------- Section banners (dashboard look): every hub page's .page-hero becomes a green banner with one action,
// followed by stat cards with real counts. Numbers are checked by tests/test-site.py (data-count keys). ----------
(() => {
  const hero = document.querySelector("main .page-hero");
  if (!hero || hero.dataset.banner) return;
  const page = (location.pathname.split("/").pop() || "index.html").replace(/\.html$/, "");
  const C = (key, n) => '<b data-count="' + key + '">' + n + "</b>";
  const B = {
    reading: { pill: "Reading", cta: ["Start a full Reading test", "full-tests.html"], note: "60 minutes · 40 questions",
      stats: [[C("reading-passages", 13), "Practice passages", "About 20 minutes each. Every answer is shown in the text."], [C("reading-full", 6), "Full Reading tests", "Three passages and 40 questions, with an estimated band."], [C("mock-tests", 4), "Full mock tests", "Reading as part of a complete exam day."]] },
    listening: { pill: "Listening", cta: ["Start Listening Test 6", "listening-test-06.html"], note: "About 30 minutes", next: ["listening-test-06", "listening-test-05", "listening-test-04", "listening-test-03", "listening-test-02", "listening-test-01"], nextLabel: n => "Start Listening Test " + n.slice(-1),
      stats: [[C("listening-tests", 6), "Full listening tests", "40 questions in 4 parts, marked out of 40."], ["<b>4</b>", "Parts in every test", "From everyday conversations to academic lectures."], [C("mock-tests", 4), "Full mock tests", "Listening as part of a complete exam day."]] },
    writing: { pill: "Writing", cta: ["Browse writing tasks", "#taskChooser"],
      stats: [[C("writing-task1", 37), "Task 1 questions", "Charts, tables, maps and processes from recent exams."], [C("writing-task2", 57), "Task 2 questions", "Recent essay questions, newest first."], ["<b>4</b>", "Marking criteria", "Task response, coherence, vocabulary and grammar."]] },
    speaking: { pill: "Speaking", cta: ["Start a speaking mock test", "#mockSection"], note: "With an examiner voice",
      stats: [[C("speaking-cue", 63), "Part 2 cue cards", "Recent topics with their “You should say” points."], [C("speaking-mocks", 16), "Speaking mock tests", "Parts 1, 2 and 3 in one go, timed like the real exam."], ["<b>3</b>", "Parts to practise", "Record your answers and get AI feedback."]] },
    vocabulary: { pill: "Vocabulary", cta: ["Take the daily quiz", "#quiz"], note: "About 2 minutes",
      stats: [[C("vocab-words", 249), "IELTS words", "With examples, common combinations and typical mistakes."], [C("vocab-topics", 17), "Topics", "Education, environment, technology, health and more."], ["<b>6</b>", "Ways to practise", "Today, topics, a matching game, flashcards, quiz and your own word list."]] },
    articles: { pill: "Articles", cta: ["Browse articles", "#libraryResources"], note: "Three English levels",
      stats: [[C("articles", 13), "Articles", "Interesting topics to practise reading."], ["<b>3</b>", "English levels", "A1–A2, B1–B2 and C1–C2."], ["<b>5</b>", "Quiz questions each", "Plus flashcards for the new words."]] },
    podcasts: { pill: "Podcasts", cta: ["Browse podcasts", "#libraryResources"], note: "Three English levels",
      stats: [[C("podcasts", 16), "Podcasts and videos", "Real English to practise listening."], ["<b>3</b>", "English levels", "A1–A2, B1–B2 and C1–C2."]] },
    "full-tests": { pill: "Full Reading tests", cta: ["Start Full Reading Test 6", "full-test-06.html"], note: "60 minutes · 40 questions", next: ["full-test-06", "full-test-05", "full-test-04", "full-test-03", "full-test-02", "full-test-01"], nextLabel: n => "Start Full Reading Test " + n.slice(-1) },
    "passage-1": { pill: "Reading · Passage 1" }, "passage-2": { pill: "Reading · Passage 2" }, "passage-3": { pill: "Reading · Passage 3" },
    "mock-tests": { pill: "Full mock tests", cta: ["Start Full Mock Test 4", "mock-04-listening.html"], note: "About 2 h 45 min" },
    progress: { pill: "My progress" }, about: { pill: "About Englisity" }, share: { pill: "Share your questions" }
  }[page];
  if (!B) return;
  hero.dataset.banner = "1";
  hero.classList.add("sec-banner");
  hero.insertAdjacentHTML("afterbegin", '<span class="sec-circ sec-circ1" aria-hidden="true"></span><span class="sec-circ sec-circ2" aria-hidden="true"></span><span class="sec-pill">' + B.pill + "</span>");
  // Section pages (step 4, 11 Dec): the start button opens the newest test you have not finished yet.
  let hist = [];
  try { hist = JSON.parse(localStorage.getItem("englisity-history-v1")) || []; } catch (e) {}
  const doneSlug = slug => hist.some(x => x && typeof x.path === "string" && x.path.replace(/\.html$/, "").endsWith("/" + slug) && typeof x.score === "number");
  if (B.cta && B.next) { const n = B.next.find(x => !doneSlug(x)); if (n) B.cta = [B.nextLabel(n), n + ".html"]; }
  // Compact header: the real counts in one line instead of the big number cards (filler cards dropped).
  if (B.stats) {
    const facts = B.stats.filter(st => /data-count/.test(st[0])).map(st => st[0] + " " + (/^(Task|Part|IELTS)\b/.test(st[1]) ? st[1] : st[1].charAt(0).toLowerCase() + st[1].slice(1)));
    if (facts.length) hero.insertAdjacentHTML("beforeend", '<p class="sec-facts">' + facts.join(' <span aria-hidden="true">·</span> ') + "</p>");
  }
  if (B.cta) {
    hero.insertAdjacentHTML("beforeend", '<div class="sec-actions"><a class="sec-cta" href="' + B.cta[1] + '">' + B.cta[0] + ' <span aria-hidden="true">→</span></a>' + (B.note ? '<span class="sec-note">' + B.note + "</span>" : "") + "</div>");
    const cta = hero.querySelector(".sec-cta");
    if (page === "vocabulary") cta.addEventListener("click", e => { const t = document.querySelector('.vocab-tabs a[data-tab="quiz"]'); if (t) { e.preventDefault(); t.click(); t.scrollIntoView({ behavior: "smooth", block: "start" }); } });
    if (page === "speaking") cta.addEventListener("click", e => { const m = [...document.querySelectorAll("#mockSection a, #mockSection button, a, button")].find(x => /start a mock/i.test(x.textContent)); if (m) { e.preventDefault(); m.click(); } });
  }
  hero.classList.add("sec-compact");
  // Vocabulary: no "0 / 0 / 0" counters for a new visitor (shown again once they have learned words).
  const vo = hero.querySelector(".vocab-overview");
  if (vo) { const zero = () => [...vo.querySelectorAll(".vocab-stat b, .vocab-stat strong")].every(b => /^\s*0\s*$/.test(b.textContent)); const upd = () => { vo.hidden = zero(); }; upd(); new MutationObserver(upd).observe(vo, { subtree: true, childList: true, characterData: true }); }
  // A "Done" mark (with the last score) on every test you have finished, on the section pages.
  const card = a => a.closest(".listening-test-card, .library-card, .passage-card, .resource-card, article") || null;
  document.querySelectorAll('main a[href$=".html"]').forEach(a => {
    let path; try { path = new URL(a.href).pathname.replace(/\.html$/, ""); } catch (e) { return; }
    if (!/\/(listening-test-\d+|full-test-\d+|[a-z-]+)$/.test(path)) return;
    const last = hist.filter(x => x && typeof x.path === "string" && x.path.replace(/\.html$/, "") === path && typeof x.score === "number").pop();
    const c = card(a);
    if (!last || !c || c.querySelector(".sec-done")) return;
    const spot = c.querySelector(".listening-test-info") || c;
    spot.insertAdjacentHTML("afterbegin", '<span class="sec-done">✓ Done' + (last.total ? " · " + last.score + "/" + last.total : "") + "</span>");
  });
})();

// Exam timers flash in the last 10 minutes and again at 5 minutes, like the real computer-delivered IELTS (10 Dec).
// Works for every exam screen: reading (#timerDisplay) and writing (.ie-wtime b).
(function () {
  if (typeof setInterval !== "function") return;
  const parse = t => { const m = /(-?)(\d+):(\d{2})/.exec(t || ""); return m && !m[1] ? (+m[2]) * 60 + (+m[3]) : null; };
  setInterval(() => {
    document.querySelectorAll("#timerDisplay, .ie-wtime b").forEach(el => {
      const host = el.closest(".ie-time, .ie-wtime, .reading-timer") || el;
      const s = parse(el.textContent);
      const flash = s !== null && ((s <= 600 && s > 590) || (s <= 300 && s > 290));
      host.classList.toggle("ie-flash", flash);
      host.classList.toggle("ie-flash-on", flash && Math.floor(Date.now() / 500) % 2 === 0);
      host.classList.toggle("ie-low", s !== null && s <= 300);
    });
  }, 500);
})();

// ---------- Start screens (21 Dec, owner approved): Reading and Listening tests open with the SAME start screen:
// "Exam mode" first, "Practice mode" second, each with an icon, one line and a short tag. The pages differ in
// age, so the buttons are tidied here (ids and click handlers stay as they are). ----------
(() => {
  const PEN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h4L19 9a2.1 2.1 0 0 0-3-3L5 17v3Z"/><path d="M14.5 7.5l2 2"/></svg>';
  const CLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M9.5 2.5h5"/></svg>';
  const tidy = () => {
    // Reading (full tests, mock Reading, single passages)
    const ex = document.getElementById("examModeButton"), pr = document.getElementById("practiceModeButton");
    if (ex && pr && ex.parentNode === pr.parentNode) {
      if (pr.compareDocumentPosition(ex) & Node.DOCUMENT_POSITION_FOLLOWING) pr.parentNode.insertBefore(ex, pr);
      const se = ex.querySelector("strong"), sp = pr.querySelector("strong");
      if (se && /exam mode/i.test(se.textContent)) se.textContent = "Exam mode";
      if (sp && /practice mode/i.test(sp.textContent)) sp.textContent = "Practice mode";
    }
    // Listening (listening tests and mock Listening)
    const gate = document.getElementById("modeScreen"), le = document.getElementById("exam"), lp = document.getElementById("practice");
    if (gate && le && lp && le.parentNode === lp.parentNode && !gate.dataset.tidy) {
      gate.dataset.tidy = "1";
      gate.classList.add("gate-unified");
      if (lp.compareDocumentPosition(le) & Node.DOCUMENT_POSITION_FOLLOWING) lp.parentNode.insertBefore(le, lp);
      const wrap = (b, icon, tag) => {
        const strong = b.querySelector("strong"), line = b.querySelector(":scope > span");
        if (!strong || b.querySelector(".mode-icon")) return;
        b.innerHTML = '<span class="mode-icon">' + icon + '</span><span class="mode-copy"><strong>' + strong.innerHTML + "</strong><span>" + (line ? line.innerHTML : "") + '</span><b class="mode-feature">' + tag + "</b></span>";
      };
      wrap(le, CLOCK, "PLAYS ONCE · AUTO-SUBMIT");
      wrap(lp, PEN, "REPLAY AND SEEK · YOUR OWN PACE");
      const h2 = [...gate.children].find(x => x.tagName === "H2");
      if (h2) h2.classList.add("gate-ask");
    }
  };
  tidy();
  document.addEventListener("DOMContentLoaded", tidy);
})();
