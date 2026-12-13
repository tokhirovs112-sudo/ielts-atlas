// Leaving a Writing practice task: ask only while a task is really open AND the answer box has writing in it.
// (Until 13 Dec the page remembered "a task is open" from the click that opened it, so after leaving another way,
// e.g. the browser's Back button, it asked again on the task list, and it asked even when nothing was written.)
(() => {
  "use strict";
  const warning = "Your writing in this task will be deleted if you leave. Do you want to leave?";
  const TASKS = [
    { ws: "task1Workspace", box: "task1Draft", type: "task1" },
    { ws: "task2Workspace", box: "task2Draft", type: "task2" }
  ];
  function openTask() {
    for (const t of TASKS) {
      const ws = document.getElementById(t.ws), box = document.getElementById(t.box);
      if (ws && box && !ws.hidden) return { ...t, wsEl: ws, boxEl: box };
    }
    return null;
  }
  document.addEventListener("click", event => {
    const target = event.target.closest("button, a");
    if (!target) return;
    const task = openTask();
    if (!task) return;
    const isTaskBack = target.matches("[data-back-to-task-library], [data-back-to-task2-library]");
    const href = target.matches("a[href]") ? target.getAttribute("href") : null;
    const isNavigation = href !== null && href !== "#" && !task.wsEl.contains(target);
    if (!isTaskBack && !isNavigation) return;
    if (!task.boxEl.value.trim()) return; // nothing written: leave without asking
    if (!confirm(warning)) {
      event.preventDefault();
      event.stopPropagation();
      return;
    }
    const id = task.boxEl.dataset.taskId;
    try { if (id) localStorage.removeItem("englisity-" + task.type + "-" + id + "-draft"); } catch (e) {}
    task.boxEl.value = "";
  }, true);
})();
