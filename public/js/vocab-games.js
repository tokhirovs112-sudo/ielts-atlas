// Matching game on the Vocabulary page (#games): match 10 words to their meanings against the clock.
// The words, their status and the review dates belong to js/vocabulary.js (window.EnglisityVocab).
// A missed word goes to the Learning list, is due today, and comes first in the next game.
(() => {
"use strict";
const V = window.EnglisityVocab, root = document.getElementById("vocabGame");
if (!V || !root) return;
const $ = id => document.getElementById(id);
const BEST = "englisity-vocab-games-v1";
const PER_GAME = 10, PER_BOARD = 5, SECONDS = 90, MAX_DUE = 6;

// Words whose short meanings are too close to tell apart. Two words from one line never share a board.
const TOO_CLOSE = [
 "consequently therefore thereby thus hence accordingly to-the-point-where",
 "contribute to|play a role in|trigger|spark|result-in|lead-to|bring-about|factor",
 "consequence|outcome|repercussion|result-in", "hinder|undermine|detrimental|deteriorate",
 "predominantly|primarily|by-and-large|basically|tend to", "roughly|approximately|more-or-less|to-some-extent",
 "moreover|furthermore|additionally|in-fact", "crucial|vital|essential|paramount|pivotal|significant|chief-among-them|outweigh",
 "substantial|considerably|enormous|profound|abundant|significant", "tiny|marginally|subtle|nuanced",
 "argue|contend|assert|believe|reckon|maintain|personally|arguably|convinced|assume", "acknowledge|concede|assume",
 "advocate|proponent|foster|boost|incentivize|reinforce", "stance|perspective|approach|perceive|in-terms-of",
 "decry|put-down|outcry", "drawback|pitfall|issue|dilemma|challenging|detrimental",
 "benefit|advantage|perk", "viable|feasible|thriving", "mitigate|alleviate", "tackle|address|measure|approach",
 "enforce|regulate|legislation|implement", "allocate|prioritize|coordinate",
 "illustrate|exemplify|instance|case", "evidence|data|statistics|research|study|survey",
 "shift|transition|trend|trajectory|evolve|unfold|adjust|variation|fluctuate|innovation", "surge|escalate|boost|broaden|reinforce",
 "decline|plummet|deteriorate", "gradually|accumulate|evolve|unfold", "however|nevertheless|conversely",
 "although|while|despite|nevertheless", "whereas|contrast|unlike|distinctive|conversely|variation", "trade-off|balance",
 "latter|former|respectively", "overall|given|ultimately|conclude|summarize", "regarding|in-terms-of|according-to|aware of",
 "ancient|conventional|heritage", "pinnacle|breakthrough|milestone", "sustained|sustainable|resilience",
 "hilarious|facetious|ludicrous", "ecstatic|pleasant|festive", "considerate|humane|hospitality", "skeptical|mixed-feelings|hesitation|reluctance",
 "seasonal|peak-season", "sub-zero|bitterly-cold", "occasional|frequent|tend to", "concentrate|captivate|engage in",
 "scrutiny|analytical|survey|research|study", "habitat|community", "steward|accountability", "endangered|fleeting", "realize|aware of|perceive"
].map(line => new Set(line.includes("|") ? line.split("|") : line.split(" ")));

// The first sense only, without notes such as "(noun)", so it can be read quickly.
const shortMeaning = w => w.meaning.replace(/\s*\([^)]*\)/g, "").split(";")[0].trim().replace(/\.$/, "").replace(/\. .*/, "");
const COMMON = new Set("something someone used that this with from than because which when have make about people thing things what your very more other another without after before".split(" "));
const keyWords = w => new Set(shortMeaning(w).toLowerCase().split(/[^a-z]+/).filter(t => t.length > 3 && !COMMON.has(t)).map(t => t.slice(0, 6)));
// Words added to the site later may not be in the list above, so meanings that share half their key words also count.
function tooClose(a, b) {
 if (shortMeaning(a).toLowerCase() === shortMeaning(b).toLowerCase()) return true;
 if (TOO_CLOSE.some(s => s.has(a.id) && s.has(b.id))) return true;
 const x = keyWords(a), y = keyWords(b), least = Math.min(x.size, y.size);
 return least > 0 && [...x].filter(t => y.has(t)).length / least >= .5;
}
function shuffle(a) { const x = a.slice(); for (let i = x.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [x[i], x[j]] = [x[j], x[i]]; } return x; }

// Words to use, best first: the chosen words, then any other word if there are not enough.
function wordOrder(deck) {
 const first = deck === "mix"
  ? [...shuffle(V.deck("due")).slice(0, MAX_DUE), ...shuffle(V.deck("new"))]
  : shuffle(V.deck(deck));
 return [...new Set([...first, ...shuffle(V.words)])];
}
function makeBoards(order) {
 const left = order.slice(), boards = [];
 while (boards.length < PER_GAME / PER_BOARD) {
  const board = [];
  for (let i = 0; i < left.length && board.length < PER_BOARD;) {
   if (board.some(w => tooClose(w, left[i]))) i++; else board.push(left.splice(i, 1)[0]);
  }
  boards.push(board);
 }
 return boards;
}

const clock = s => Math.floor(s / 60) + ":" + String(Math.floor(s % 60)).padStart(2, "0");
const readBest = () => { try { return JSON.parse(localStorage.getItem(BEST)) || null; } catch (e) { return null; } };
const isBetter = (a, b) => !b || a.right > b.right || (a.right === b.right && a.seconds < b.seconds);
const bestText = b => b.right + " of " + PER_GAME + " in " + clock(b.seconds);

let game = null, timer = 0, picked = null, lastTick = 0;

function show(part) {
 ["vgStart", "vgPlay", "vgDone"].forEach(id => { $(id).hidden = id !== part; });
 document.body.classList.toggle("vg-playing", part === "vgPlay");
}
// Scrolls to the game, below the site header and the tab bar when they stay on screen.
function toGame() {
 const sticky = [document.querySelector(".topbar"), $("vocabTabs")].filter(e => e && /sticky|fixed/.test(getComputedStyle(e).position));
 const already = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0;
 root.style.scrollMarginTop = Math.max(0, sticky.reduce((sum, e) => sum + e.offsetHeight, 12) - already) + "px";
 root.scrollIntoView({ block: "start", behavior: "instant" });
}
function fillDecks() {
 const sel = $("vgDeck"), old = sel.value;
 sel.replaceChildren(...[["mix", "Mix: review words, then new"], ...V.practiceDecks()].map(([k, l]) => new Option(l, k)));
 sel.value = old; if (!sel.value) sel.value = "mix";
}
function showStart() {
 clearInterval(timer); game = null; fillDecks();
 const best = readBest(); $("vgBest").hidden = !best; if (best) $("vgBest").textContent = "Your best: " + bestText(best);
 show("vgStart");
}

function start(words) {
 clearInterval(timer);
 const timed = $("vgClock").value === "timed";
 game = { boards: makeBoards(words || wordOrder($("vgDeck").value)), board: 0, matched: 0, seconds: 0, timed, wrong: new Set(), done: new Set(), saved: new Set(), waiting: false };
 if (window.EnglisityTrack && window.EnglisityTrack.add) window.EnglisityTrack.add("start", { item: "Vocabulary matching game" });
 $("vgLeft").hidden = $("vgBar").hidden = !timed;
 show("vgPlay"); drawBoard(); drawClock();
 toGame();
 lastTick = Date.now(); timer = setInterval(tick, 200);
}
// The clock stops while the student is on another tab of the page or of the browser, and between boards.
function tick() {
 const now = Date.now(), step = Math.min(now - lastTick, 1000) / 1000; lastTick = now;
 if (!game || game.waiting || document.hidden || !root.offsetParent) return;
 game.seconds += step; drawClock();
 if (game.timed && game.seconds >= SECONDS) finish(true);
}
function drawClock() {
 if (!game.timed) return;
 const left = Math.max(0, SECONDS - game.seconds), low = left <= 15;
 $("vgLeft").textContent = clock(Math.ceil(left)); $("vgLeft").classList.toggle("is-low", low);
 $("vgBar").classList.toggle("is-low", low); $("vgBar").firstElementChild.style.width = left / SECONDS * 100 + "%";
}
function tile(w, side) {
 const b = document.createElement("button"); b.type = "button"; b.className = "vg-tile vg-" + side; b.dataset.id = w.id; b.dataset.side = side;
 b.setAttribute("aria-pressed", "false");
 if (side === "word") { b.textContent = w.word; b.classList.toggle("is-long", w.word.split(/[\s-]/).some(t => t.length > 10)); const pos = document.createElement("small"); pos.textContent = w.pos; b.append(pos); }
 else b.textContent = shortMeaning(w);
 b.addEventListener("click", () => pick(b)); return b;
}
function drawBoard() {
 picked = null;
 const words = game.boards[game.board], el = $("vgBoard");
 el.style.gridTemplateRows = "repeat(" + words.length + ",auto)";
 el.replaceChildren(...shuffle(words).map(w => tile(w, "word")), ...shuffle(words).map(w => tile(w, "meaning")));
 drawCount();
}
function drawCount() { $("vgCount").textContent = game.matched + " of " + PER_GAME + " matched"; }
function setPicked(b) {
 if (picked) { picked.classList.remove("is-picked"); picked.setAttribute("aria-pressed", "false"); }
 picked = b; if (b) { b.classList.add("is-picked"); b.setAttribute("aria-pressed", "true"); }
}
function pick(b) {
 if (!game || game.waiting || b.classList.contains("is-matched")) return;
 if (b === picked) return setPicked(null);
 if (!picked || picked.dataset.side === b.dataset.side) return setPicked(b);
 const pair = [picked, b], word = pair.find(x => x.dataset.side === "word"); setPicked(null);
 const name = V.words.find(w => w.id === word.dataset.id).word;
 if (pair[0].dataset.id === pair[1].dataset.id) {
  pair.forEach(x => { x.classList.remove("is-wrong"); x.classList.add("is-matched"); x.setAttribute("aria-disabled", "true"); });
  game.matched++; game.done.add(word.dataset.id); drawCount(); $("vgSay").textContent = "Correct: " + name + ".";
  const board = game.boards[game.board];
  if (board.every(w => game.done.has(w.id))) nextBoard();
 } else {
  game.wrong.add(word.dataset.id); $("vgSay").textContent = "Not a match. Try another meaning for " + name + ".";
  pair.forEach(x => { x.classList.remove("is-wrong"); void x.offsetWidth; x.classList.add("is-wrong"); setTimeout(() => x.classList.remove("is-wrong"), 700); });
 }
}
function nextBoard() {
 const g = game; g.waiting = true;
 setTimeout(() => {
  if (game !== g) return;
  if (g.board + 1 === g.boards.length) return finish(false);
  g.board++; g.waiting = false; drawBoard(); $("vgBoard").firstElementChild.focus({ preventScroll: true });
 }, 700);
}

// Saves what happened so far, once per word: also when the student closes the page in the middle of a game.
function save(leftOver) {
 if (!game) return;
 const wrong = [], right = [], unfinished = [];
 game.boards.flat().forEach(w => {
  if (game.saved.has(w.id)) return;
  if (game.wrong.has(w.id)) wrong.push(w.id); else if (game.done.has(w.id)) right.push(w.id); else if (leftOver.includes(w)) unfinished.push(w.id); else return;
  game.saved.add(w.id);
 });
 if (wrong.length + right.length + unfinished.length) V.gameResult({ right, wrong, unfinished });
}
function finish(timeUp) {
 clearInterval(timer);
 // Only words the student has seen can be missed: a board that never opened does not count.
 const leftOver = timeUp ? game.boards[game.board].filter(w => !game.done.has(w.id)) : [];
 save(leftOver);
 const missed = game.boards.flat().filter(w => game.wrong.has(w.id) || leftOver.includes(w));
 const result = { right: [...game.done].filter(id => !game.wrong.has(id)).length, seconds: Math.round(Math.min(game.seconds, SECONDS)) };
 const old = readBest(), newBest = game.timed && result.right > 0 && isBetter(result, old);
 if (newBest) { try { localStorage.setItem(BEST, JSON.stringify(result)); } catch (e) {} }
 $("vgScore").textContent = (timeUp ? "Time’s up: " : "") + result.right + " of " + PER_GAME + " right first time";
 $("vgResult").textContent = !game.timed ? "You played without the clock."
  : newBest ? (old ? "New best! " : "Your first result: ") + bestText(result) + "." + (old ? " Before: " + bestText(old) + "." : "")
  : (timeUp ? "" : "Finished in " + clock(result.seconds) + ". ") + (old ? "Your best: " + bestText(old) + "." : "");
 $("vgMissed").hidden = $("vgCards").hidden = !missed.length;
 $("vgMissedNote").textContent = (missed.length === 1 ? "This word is" : "These " + missed.length + " words are") + " in your Learning list now and will come back in your next mixed game and in today’s review.";
 $("vgMissedList").replaceChildren(...missed.map(w => {
  const li = document.createElement("li"), b = document.createElement("strong"), m = document.createElement("span"), ex = document.createElement("em");
  b.textContent = w.word; m.textContent = shortMeaning(w); ex.textContent = "“" + w.example + "”"; li.append(b, m, ex); return li;
 }));
 show("vgDone"); $("vgScore").focus({ preventScroll: true }); toGame();
}

$("vgGo").addEventListener("click", () => start());
$("vgAgain").addEventListener("click", () => start());
$("vgChange").addEventListener("click", showStart);
$("vgStop").addEventListener("click", () => { save([]); showStart(); });
$("vgCards").addEventListener("click", () => V.reviewDue());
$("topicGame").addEventListener("click", () => {
 const slug = decodeURIComponent(location.hash).replace("#topic/", ""); if (game) save([]);
 showStart(); $("vgDeck").value = "topic:" + slug; location.hash = "games";
});
addEventListener("pagehide", () => save([]));
addEventListener("hashchange", () => { if (!game) fillDecks(); });
showStart();
})();
