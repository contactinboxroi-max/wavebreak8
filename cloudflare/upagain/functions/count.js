// Up Again's visit counter (owner "Yes", 2026-12-03: the price test needs page visits; docs/testing.md, and
// up-again-price-89-2026-12 in product data/brand_ab.json). The mask page's counter (cloudflare/pages/functions/count.js)
// for one page. The page sends POST /count?e=visit&src=<tag> each time it opens (a reload counts again). The browser may
// send only "visit": "buy" (a PayPal order opened), "paid" (the money taken) and "notus" (refused before any charge, not
// a US address) are counted by pay.js alone, so nobody can add a payment from outside.
// Each adds 1 to a plain daily total (UTC day) in the COUNTS KV namespace (upagain-counts, bound on the Pages project,
// not in a wrangler.toml, so the PayPal keys set there stay as they are). Nothing about the visitor is stored: no IP
// address, no cookie, nothing kept on the device, no identifier. The browser's name is looked at only to sort a visit
// as opened inside Instagram's app, Facebook's app, or neither. Key: "YYYY-MM-DD|event|pack|source".
// Read with `python gift_counts.py --up-again`. Its test: node cloudflare/upagain/tests/count.test.mjs
// The preview address (draft.upagaindogs.pages.dev) writes to the same totals: open a draft with ?src=test.
// KV has no "add one": two counts in the same moment can land as one, so a total can read a little low, never high.
// KV on the free plan takes 1,000 writes a day across the account: add an event only when its number will be used.

const EVENTS = new Set(["visit", "buy", "paid", "notus"]);
const PACKS = new Set(["", "1", "2"]);
const TAGS = new Set(["ig", "fb", "tt", "gs", "test"]);   // a ?src= tag we put on a link; gs = Google Shopping free listings (owner "Yes 123", 2026-12-06); "test" marks our own checks

export function source(tag, agent) {
  const t = String(tag || "").toLowerCase();
  if (TAGS.has(t)) return t;
  const a = String(agent || "");
  if (/Instagram/.test(a)) return "ig";
  if (/FBAN|FBAV|FB_IAB|FBIOS/.test(a)) return "fb";
  return "";
}

export async function bump(env, event, pack = "", src = "") {
  if (!env || !env.COUNTS || !EVENTS.has(event) || !PACKS.has(String(pack))) return;
  const key = `${new Date().toISOString().slice(0, 10)}|${event}|${pack}|${src}`;
  const n = Number(await env.COUNTS.get(key)) || 0;
  await env.COUNTS.put(key, String(n + 1));
}

export async function onRequestPost({ request, env }) {
  const q = new URL(request.url).searchParams;
  if (q.get("e") === "visit") {
    try { await bump(env, "visit", "", source(q.get("src"), request.headers.get("user-agent"))); } catch (_) {}
  }
  return new Response(null, { status: 204 });
}
