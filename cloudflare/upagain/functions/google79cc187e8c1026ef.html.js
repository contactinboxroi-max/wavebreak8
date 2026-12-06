// Google Search Console ownership file (owner, 2026-11-01). Pages serves public/*.html only after a
// 308 to the address without .html; Google reads the exact address, so this answers it directly.
// Keep it: Google re-checks it, and removing it unverifies the site.
export function onRequest() {
  return new Response("google-site-verification: google79cc187e8c1026ef.html", {
    headers: { "content-type": "text/html; charset=utf-8" },
  });
}
