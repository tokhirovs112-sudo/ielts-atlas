"use strict";

const CACHE_NAME = "englisity-pwa-v163";
const APP_ROOT = new URL(self.registration.scope);

const CORE_FILES = [
  "./",
  "index.html",
  "css/tokens.css?v=20261221-grey",
  "assets/fonts/inter-latin-wght-normal.woff2",
  "css/style.css?v=20261222-1",
  "css/design.css?v=20261225-quick3",
  "css/mobile.css?v=20261211-brand",
  "js/app.js?v=20261221-grey",
  "js/features.js?v=20261225-quick3",
  "js/winter.js?v=20261225-1",
  "js/resources.js?v=20261222-podcasts2",
  "js/daily-plan.js?v=20261223-plan",
  "js/daily-question.js?v=20261211-1",
  "js/vocabulary.js?v=20261223-plan-games",
  "js/vocab-games.js?v=20261223-1",
  "js/article-learning.js?v=20261223-plan",
  "pages/level-test.html",
  "js/level-test.js?v=20261225-2",
  "pages/vocabulary.html",
  "articles/horse-training-science.html",
  "articles/corpse-flower-livestream.html",
  "articles/sindarov-world-champion.html",
  "articles/hobbies-mentally-sharp.html",
  "articles/us-dollar.html",
  "js/life-on-mars.js",
  "js/five-senses-data.js?v=20261222-check",
  "js/science-and-filmmaking-data.js?v=20261213-1",
  "js/art-data.js?v=20261222-1",
  "js/beatrix-potter.js",
  "js/halley-vi.js",
  "manifest.webmanifest",
  "assets/englisity-mark.svg?v=20261211-logo",
  "assets/englisity-mark-winter.svg?v=20261207",
  "assets/englisity-mark-winter-dark.svg?v=20261207",
  "assets/englisity-mark-dark.svg?v=20261128",
  "assets/englisity-app-icon.png?v=20261211-logo",
  "pages/reading.html",
  "pages/listening.html",
  "pages/writing.html",
  "images/task1/image_2026-11-09_15-50-02.webp",
  "images/task1/image_2026-11-09_15-50-03.webp",
  "images/task1/photo_2026-11-09_15-50-18.webp",
  "pages/speaking.html",
  "pages/listening-test-01.html",
  "pages/listening-test-02.html",
  "pages/listening-test-03.html",
  "pages/listening-test-04.html",
  "pages/listening-test-05.html",
  "pages/listening-test-06.html",
  "pages/full-tests.html",
  "js/speaking-mock.js?v=20261128-p1",
  "js/speaking-reports.js?v=20261214-1",
  "pages/full-test-01.html",
  "js/full-test-01-data.js?v=20261222-check",
  "pages/full-test-02.html",
  "js/full-test-02-data.js?v=20261222-check",
  "pages/full-test-06.html",
  "js/full-test-06-data.js?v=20261223-1",
  "pages/full-test-05.html",
  "js/full-test-05-data.js?v=20261222-check",
  "pages/full-test-04.html",
  "js/full-test-04-data.js?v=20261222-check",
  "pages/full-test-03.html",
  "js/full-test-03-data.js?v=20261222-check",
  "js/ielts-screen.js?v=20261221-dm",
  "js/ielts-listen.js?v=20261222-check",
  "js/ielts-write.js?v=20261221-dm",
  "js/ielts-practice-write.js?v=20261221-dm",
  "js/writing-mode.js?v=20261213-2",
  "js/feedback.js?v=20261130-1",
  "assets/emoji/bad.webp",
  "assets/emoji/ok.webp",
  "assets/emoji/great.webp",
  "js/full-test.js?v=20261223-why",
  "pages/about.html",
  "pages/progress.html",
  "pages/share.html",
  "js/share.js?v=20261111-visible-1",
  "js/listening-mini-player.js?v=20261221-grey",
  "js/word-lookup.js?v=20261221-grey",
  "images/richlands-station-map.webp",
  "pages/life-on-mars.html",
  "pages/five-senses.html",
  "pages/science-and-filmmaking.html",
  "pages/art.html",
  "pages/beatrix-potter.html",
  "pages/halley-vi.html"
].map(path => new URL(path, APP_ROOT).href);

// A response that came through a redirect must never be stored or served for a page visit: Chrome rejects it
// with ERR_FAILED (20 Dec: phones on englisity.com, where "/x.html" used to redirect to "/x"). clean() copies it
// into a plain response first.
const clean = async response => {
  if (!response || !response.redirected) return response;
  const body = await response.blob();
  return new Response(body, { status: response.status, statusText: response.statusText, headers: response.headers });
};
const storable = response => response && response.ok && response.type === "basic";

// Saves the offline copy after the page has its answer: waiting for the save held back every page and file (22 Dec).
const keepCopy = (event, response) => {
  if (!storable(response)) return;
  const copy = response.clone();
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    await cache.put(event.request, await clean(copy));
  })().catch(() => { /* storage full: the page itself still works */ }));
};

self.addEventListener("install", event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE_NAME);
    await Promise.all(CORE_FILES.map(async file => {
      try {
        // "no-cache" still asks the server about every file, but files the browser already has are not downloaded again.
        const response = await fetch(new Request(file, { cache: "no-cache" }));
        if (storable(response)) await cache.put(file, await clean(response));
      } catch (error) { /* one missing file must not stop the whole install */ }
    }));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(
        keys
          .filter(key => key.startsWith("englisity-pwa-") && key !== CACHE_NAME)
          .map(key => caches.delete(key))
      ))
      // The browser asks for the page while this worker is still starting up, instead of after it.
      .then(() => self.registration.navigationPreload && self.registration.navigationPreload.enable())
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const request = event.request;
  if (request.method !== "GET") return;

  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith((async () => {
      try {
        const response = (await event.preloadResponse) || await fetch(request);
        keepCopy(event, response);
        return response;
      } catch (error) {
        const cachedPage = await caches.match(request);
        if (cachedPage) return clean(cachedPage);
        return clean((await caches.match(APP_ROOT.href)) ||
          (await caches.match(new URL("index.html", APP_ROOT).href)));
      }
    })());
    return;
  }

  if (/\.(?:css|js|svg|png|jpe?g|webmanifest)$/i.test(url.pathname)) {
    // Prefer fresh assets while online, but keep a cached copy for offline use.
    // Cache-first here can leave installed users stuck on old JavaScript/CSS.
    event.respondWith((async () => {
      try {
        const response = await fetch(request);
        keepCopy(event, response);
        return response;
      } catch (error) {
        const cached = await caches.match(request);
        if (cached) return clean(cached);
        throw error;
      }
    })());
  }
});
