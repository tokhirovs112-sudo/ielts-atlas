// Computer-delivered IELTS screen for the mock Writing section (laptops/computers, ≥900px): top bar
// (test name · time left · Exit), part bar ("Task 1 · Spend about 20 minutes…"), the task on the left and the
// answer box on the right, and the bottom bar with Task 1 / Task 2 and Finish. Marking stays in the page script.
(() => {
  "use strict";
  const bar = document.querySelector(".mw-bar"), timer = document.getElementById("mwTimer");
  if (!bar || !timer) return;
  const main = bar.closest("main");
  main.classList.add("ie-wmain");
  const eb = (document.querySelector(".page-hero .eyebrow")?.textContent || "").split("·")[0].trim().toLowerCase();
  const name = (eb ? eb.charAt(0).toUpperCase() + eb.slice(1) + " · " : "") + "Writing";
  const top = document.createElement("div");
  top.className = "ie-wtop";
  top.innerHTML = '<div class="ie-wname"><i aria-hidden="true"></i><b></b></div><div class="ie-wtime"><b>60:00</b><span>left</span></div><div class="ie-wtools"><a href="mock-tests.html">Exit</a></div>';
  top.querySelector(".ie-wname b").textContent = name.replace(/full mock test/i, "Full Mock Test");
  const part = document.createElement("div");
  part.className = "ie-wpart"; part.setAttribute("aria-live", "polite");
  bar.parentNode.insertBefore(top, main.querySelector(".mw-task"));
  top.after(part);
  // two columns: task on the left, answer on the right
  main.querySelectorAll(".mw-task").forEach(t => {
    const left = document.createElement("div"), right = document.createElement("div");
    left.className = "ie-wleft"; right.className = "ie-wright";
    t.querySelectorAll(":scope > .mw-q, :scope > .mw-chart").forEach(e => left.append(e));
    t.querySelectorAll(":scope > label, :scope > textarea, :scope > .mw-count").forEach(e => right.append(e));
    t.append(left, right);
  });
  const time = top.querySelector(".ie-wtime b");
  const copy = () => { time.textContent = timer.textContent; time.classList.toggle("low", timer.classList.contains("low")); };
  new MutationObserver(copy).observe(timer, { childList: true, characterData: true, subtree: true, attributes: true });
  copy();
  const renderPart = () => {
    const t = [...main.querySelectorAll(".mw-task")].find(x => !x.hidden);
    if (!t) return;
    const n = t.id.replace(/\D/g, "");
    part.innerHTML = "<b>Task " + n + "</b><span></span>";
    part.querySelector("span").textContent = t.querySelector(".mw-meta")?.textContent || "";
  };
  main.querySelectorAll(".mw-task").forEach(t => new MutationObserver(renderPart).observe(t, { attributes: true, attributeFilter: ["hidden"] }));
  renderPart();
  // The test screen is always white: switch a dark page to light while writing (computers only), then restore.
  const wide = matchMedia("(min-width:900px)"), root = document.documentElement;
  let swapped = false;
  const sync = () => {
    const on = !bar.hidden && wide.matches;
    document.body.classList.toggle("ie-write", on);
    document.body.classList.toggle("sb-test", on || document.body.classList.contains("sb-test"));
    if (on && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; }
    else if (!on && swapped) { swapped = false; root.dataset.theme = "dark"; }
  };
  new MutationObserver(sync).observe(bar, { attributes: true, attributeFilter: ["hidden"] });
  // the theme script may run after this one: keep the test screen light while writing
  new MutationObserver(() => { if (document.body.classList.contains("ie-write") && root.dataset.theme === "dark") { swapped = true; root.dataset.theme = "light"; } }).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  wide.addEventListener?.("change", sync);
  sync();
})();
