// Winter on every page (15 Dec – 10 Jan, loaded by js/features.js; ?winter=1 / ?winter=0 to preview or turn off).
// - Light snow drifting over the page (fewer flakes on phones), never on test or exam screens, never
//   for people who turned animations off on their device, paused when the tab is hidden.
// - "Snow" on/off switch in the menu's Settings (localStorage englisity-snow = "off").
// - Fireworks: once when the clock passes midnight into the new year with the home page open, and on
//   the first home visit of each day from 1 to 3 January.
(() => {
  "use strict";
  if (window.__englisityWinter) return;
  window.__englisityWinter = true;
  const OFF_KEY = "englisity-snow";
  const isOff = () => { try { return localStorage.getItem(OFF_KEY) === "off"; } catch (e) { return false; } };
  const reduced = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const path = location.pathname.replace(/\/+$/, "/");
  // Only calm pages get snow: the home page, section lists, articles, progress. Every test page is left alone.
  const CALM = /(^\/$|\/index(\.html)?$|\/pages\/(reading|listening|writing|speaking|vocabulary|articles|podcasts|progress|mock-tests|full-tests|passage-[123]|about|share)(\.html)?$|\/articles\/[^/]+$)/;
  const calmPage = CALM.test(path);
  const busy = () => {
    const b = document.body;
    if (!b) return true;
    if (/(^|\s)(ie-[a-z]+|exam-mode|ft-running|sb-open)(\s|$)/.test(b.className)) return true; // exam screens, open menu
    if (/\/pages\/writing/.test(path) && /^#task/.test(location.hash)) return true;           // a writing task is open
    if (/\/pages\/speaking/.test(path) && (/mock/i.test(location.hash) || document.querySelector(".is-recording, .recording"))) return true;
    if (/\/pages\/vocabulary/.test(path) && /quiz|games/.test(location.hash)) return true;
    return false;
  };

  // ---------- Snow ----------
  let canvas = null, ctx = null, flakes = [], raf = 0, last = 0;
  const dark = () => document.documentElement.getAttribute("data-theme") === "dark";
  const size = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = innerWidth * dpr; canvas.height = innerHeight * dpr;
    canvas.style.width = innerWidth + "px"; canvas.style.height = innerHeight + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  const makeFlake = top => ({
    x: Math.random() * innerWidth, y: top ? -10 : Math.random() * innerHeight,
    r: 1.2 + Math.random() * 2.6, vy: 0.35 + Math.random() * 0.7, sway: Math.random() * Math.PI * 2,
    a: 0.45 + Math.random() * 0.45
  });
  const frame = t => {
    raf = requestAnimationFrame(frame);
    if (t - last < 33) return; // about 30 frames a second is plenty for snow
    const dt = Math.min((t - last) / 16.7, 3); last = t;
    if (busy()) { ctx.clearRect(0, 0, innerWidth, innerHeight); return; }
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    const col = dark() ? "255,255,255" : "120,136,196";
    for (const f of flakes) {
      f.sway += 0.012 * dt; f.y += f.vy * dt; f.x += Math.sin(f.sway) * 0.35 * dt;
      if (f.y > innerHeight + 6) Object.assign(f, makeFlake(true));
      if (f.x < -6) f.x = innerWidth + 4; else if (f.x > innerWidth + 6) f.x = -4;
      ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.2832);
      ctx.fillStyle = "rgba(" + col + "," + (dark() ? f.a : f.a * 0.75) + ")"; ctx.fill();
    }
  };
  const startSnow = () => {
    // Not over the level test's first question (new students on the home page): the banner has its own snow behind it.
    if (canvas || !calmPage || isOff() || reduced() || document.getElementById("dashQuick")) return;
    canvas = document.createElement("canvas");
    canvas.className = "winter-snow"; canvas.setAttribute("aria-hidden", "true");
    document.body.appendChild(canvas);
    ctx = canvas.getContext("2d"); size();
    const n = innerWidth < 600 ? 22 : innerWidth < 1100 ? 38 : 55;
    flakes = Array.from({ length: n }, () => makeFlake(false));
    last = performance.now(); raf = requestAnimationFrame(frame);
    addEventListener("resize", size);
  };
  const stopSnow = () => {
    if (!canvas) return;
    cancelAnimationFrame(raf); removeEventListener("resize", size);
    canvas.remove(); canvas = null; ctx = null; flakes = [];
  };
  document.addEventListener("visibilitychange", () => {
    if (!canvas) return;
    if (document.hidden) cancelAnimationFrame(raf); else { last = performance.now(); raf = requestAnimationFrame(frame); }
  });

  // ---------- Snow on/off switch in the menu's Settings ----------
  const addSwitch = () => {
    const settings = document.querySelector(".sb-settings");
    if (!settings || settings.querySelector(".sb-snow")) return !!settings;
    const btn = document.createElement("button");
    btn.type = "button"; btn.className = "sb-snow"; btn.setAttribute("role", "switch");
    const sync = () => { const on = !isOff(); btn.setAttribute("aria-checked", on ? "true" : "false"); btn.innerHTML = '<span aria-hidden="true">❄</span> Snow <i>' + (on ? "On" : "Off") + "</i>"; };
    sync();
    btn.addEventListener("click", () => {
      try { localStorage.setItem(OFF_KEY, isOff() ? "on" : "off"); } catch (e) {}
      sync();
      if (isOff()) { stopSnow(); document.documentElement.classList.add("snow-off"); }
      else { document.documentElement.classList.remove("snow-off"); startSnow(); }
    });
    settings.appendChild(btn);
    return true;
  };

  // ---------- Fireworks ----------
  const fireworks = (ms = 4500) => {
    if (reduced()) return;
    const c = document.createElement("canvas"), g = c.getContext("2d");
    c.className = "winter-fireworks"; c.setAttribute("aria-hidden", "true");
    document.body.appendChild(c);
    const W = c.width = innerWidth, H = c.height = innerHeight;
    const COLS = ["#a5b4fc", "#f9a8d4", "#fde68a", "#6ee7b7", "#93c5fd", "#ffffff"];
    let parts = [], end = performance.now() + ms, nextBurst = 0;
    const burst = () => {
      const x = W * (0.15 + Math.random() * 0.7), y = H * (0.12 + Math.random() * 0.35), col = COLS[(Math.random() * COLS.length) | 0];
      const n = innerWidth < 600 ? 40 : 70;
      for (let i = 0; i < n; i++) { const a = (i / n) * 6.2832, s = 1.5 + Math.random() * 3.2; parts.push({ x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s, life: 1, col }); }
    };
    const step = t => {
      if (t > nextBurst && t < end - 800) { burst(); nextBurst = t + 380 + Math.random() * 420; }
      g.clearRect(0, 0, W, H);
      parts = parts.filter(p => p.life > 0);
      for (const p of parts) {
        p.x += p.vx; p.y += p.vy; p.vy += 0.045; p.vx *= 0.985; p.life -= 0.013;
        g.globalAlpha = Math.max(p.life, 0); g.fillStyle = p.col;
        g.beginPath(); g.arc(p.x, p.y, 2.1, 0, 6.2832); g.fill();
      }
      if (t < end || parts.length) requestAnimationFrame(step); else c.remove();
    };
    requestAnimationFrame(step);
  };
  window.EnglisityWinter = { fireworks };

  const onHome = /(^\/$|\/index(\.html)?$)/.test(path);
  const start = () => {
    startSnow();
    if (!addSwitch()) { let tries = 0; const iv = setInterval(() => { if (addSwitch() || ++tries > 40) clearInterval(iv); }, 150); }
    if (onHome) {
      const d = new Date();
      // First home visit of the day from 1 to 3 January.
      if (d.getMonth() === 0 && d.getDate() <= 3) {
        let seen = null; try { seen = localStorage.getItem("englisity-fireworks-day"); localStorage.setItem("englisity-fireworks-day", d.toDateString()); } catch (e) {}
        if (seen !== d.toDateString()) setTimeout(() => fireworks(), 600);
      }
      // Home page open at midnight on 31 December: fireworks the moment the year changes.
      if (d.getMonth() === 11 && d.getDate() === 31) {
        const ny = new Date(d.getFullYear() + 1, 0, 1).getTime();
        const wait = ny - Date.now();
        if (wait > 0 && wait < 864e5) setTimeout(() => { fireworks(9000); try { localStorage.setItem("englisity-fireworks-day", new Date().toDateString()); } catch (e) {} }, wait + 200);
      }
    }
  };
  if (isOff()) document.documentElement.classList.add("snow-off");
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
