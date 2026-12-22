// Moving from englisity.com to englisity.com (16 Dec 2026).
//
// Students' progress lives in the browser's localStorage, which belongs to ONE address.
// A plain redirect would make englisity.com look empty to returning students, so the
// first time a browser opens a page on the old address it gets a tiny page that packs
// the site's localStorage into the URL fragment (never sent to any server) and opens
// englisity.com/_move, which copies it in and continues to the same page.
// After that (cookie) and for search engines, link previews and files: a plain 301.

export const NEW_HOST = "englisity.com";
// Briefly paused on 16 Dec 2026 while internet providers caught up with the new domain;
// back on the same evening after englisity.com opened on Wi-Fi and on mobile data.
// Set to false to stop forwarding the old address.
export const FORWARD_OLD = true;
const NEW_ORIGIN = "https://" + NEW_HOST;
const BOT = /bot|crawl|spider|slurp|bing|google|yandex|baidu|duckduck|facebookexternalhit|telegram|whatsapp|preview|curl|wget|python/i;

const html = (body: string): Response => new Response(body, {
  headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store", "X-Robots-Tag": "noindex" }
});

// Old page: collect englisity-*/atlas-* keys and go to the new address.
function oldPage(path: string): Response {
  const target = NEW_ORIGIN + path;
  return html(`<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Englisity has moved to englisity.com</title>
<link rel="canonical" href="${target}">
<noscript><meta http-equiv="refresh" content="0;url=${target}"></noscript>
<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;color:#1e1b4b;background:#fff}a{color:#4338ca}</style>
</head><body><p>Englisity has moved to <a href="${target}">englisity.com</a>…</p>
<script>
(function () {
  var path = ${JSON.stringify(path)}, data = {}, n = 0;
  try {
    for (var i = 0; i < localStorage.length; i++) {
      var k = localStorage.key(i);
      if ((k.indexOf("englisity-") === 0 || k.indexOf("atlas-") === 0) && k !== "englisity-stats-pw" && k !== "englisity-sid") {
        data[k] = localStorage.getItem(k); n++;
      }
    }
  } catch (e) {}
  document.cookie = "englisity-moved=1; Max-Age=31536000; Path=/; Secure; SameSite=Lax";
  if (!n) { location.replace(${JSON.stringify(NEW_ORIGIN)} + path); return; }
  var packed = btoa(unescape(encodeURIComponent(JSON.stringify(data))));
  location.replace(${JSON.stringify(NEW_ORIGIN)} + "/_move#to=" + encodeURIComponent(path) + "&d=" + encodeURIComponent(packed));
})();
</script></body></html>`);
}

// New address: copy the keys in (never overwriting what is already there), then continue.
function movePage(): Response {
  return html(`<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>Englisity</title>
<style>body{font:16px/1.5 system-ui,sans-serif;margin:0;display:grid;place-items:center;min-height:100vh;color:#1e1b4b;background:#fff}</style>
</head><body><p>Bringing your progress across…</p>
<script>
(function () {
  var to = "/";
  try {
    var p = new URLSearchParams(location.hash.slice(1));
    var t = p.get("to") || "/";
    if (t.charAt(0) === "/" && t.charAt(1) !== "/" && t.indexOf("\\\\") < 0) to = t;
    var raw = p.get("d");
    if (raw) {
      var data = JSON.parse(decodeURIComponent(escape(atob(raw))));
      Object.keys(data).forEach(function (k) {
        if ((k.indexOf("englisity-") === 0 || k.indexOf("atlas-") === 0) && typeof data[k] === "string" && localStorage.getItem(k) === null) {
          localStorage.setItem(k, data[k]);
        }
      });
    }
  } catch (e) {}
  location.replace(to);
})();
</script></body></html>`);
}

// Returns a Response when the request must be redirected, otherwise null.
export function handleMove(request: Request, url: URL): Response | null {
  if (url.hostname === "www." + NEW_HOST) {
    return Response.redirect(NEW_ORIGIN + url.pathname + url.search, 301);
  }
  if (url.hostname === NEW_HOST) {
    return url.pathname === "/_move" ? movePage() : null;
  }
  if (!url.hostname.endsWith(".workers.dev") || !FORWARD_OLD) return null;
  // The API and audio keep answering on the old address (pages still open there, cached copies).
  if (url.pathname.startsWith("/api/") || url.pathname.startsWith("/assets/audio/")) return null;
  const path = url.pathname + url.search;
  const isPage = request.method === "GET" && (request.headers.get("Accept") || "").includes("text/html");
  const moved = /(?:^|;\s*)englisity-moved=1/.test(request.headers.get("Cookie") || "");
  if (isPage && !moved && !BOT.test(request.headers.get("User-Agent") || "")) return oldPage(path);
  return Response.redirect(NEW_ORIGIN + path, 301);
}
