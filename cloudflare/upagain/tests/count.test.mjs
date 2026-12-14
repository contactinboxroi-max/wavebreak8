// node cloudflare/upagain/tests/count.test.mjs
// Up Again's counter (functions/count.js) and the three counts pay.js adds, against a pretend KV and a pretend
// PayPal: no key, no network, no money.
import assert from "node:assert/strict";
import { bump, robot, source, onRequestPost as count } from "../functions/count.js";
import { onRequestPost as pay } from "../functions/pay.js";

const kv = () => { const m = new Map(); return { m, get: async k => m.get(k) ?? null, put: async (k, v) => { m.set(k, v); } }; };
const day = () => new Date().toISOString().slice(0, 10);
const IG = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Mobile/15E148 Instagram 300.0.0";
const FB = "Mozilla/5.0 (iPhone) Mobile/15E148 [FBAN/FBIOS;FBAV/450.0]";
const visit = (env, src, ua = "", e = "visit") =>
  count({ env, request: new Request("https://x/count?e=" + e + "&src=" + src, { method: "POST", headers: { "user-agent": ua } }) });

// Where a visit came from: our own tag first, else the in-app browser, else nothing.
assert.equal(source("ig", ""), "ig");
assert.equal(source("gs", ""), "gs");   // Google Shopping listings link with ?src=gs
assert.equal(source("dm", ""), "dm");   // the link sent by message to a DOG comment (2026-12-08)
assert.equal(source("TEST", ""), "test");
assert.equal(source("", IG), "ig");
assert.equal(source("", FB), "fb");
assert.equal(source("anything", FB), "fb");          // an unknown tag is never stored
assert.equal(source("", "Mozilla/5.0 Safari"), "");

// A film's own tag (d or y plus three digits), sp and yt are kept; anything else falls back as an unknown tag does.
for (const t of ["d012", "y003", "sp", "yt"]) assert.equal(source(t, FB), t, t);
assert.equal(source("D012", ""), "d012");
for (const t of ["d12", "x012", "d0123", "<script>", "y12", "d01a", " d012"]) {
  assert.equal(source(t, ""), "", t);
  assert.equal(source(t, IG), "ig", t);
}

// A visit adds 1 to a plain daily total; nothing else about the visitor is in the key.
let env = { COUNTS: kv() };
assert.equal((await visit(env, "test")).status, 204);
await visit(env, "test");
await visit(env, "", IG);
assert.deepEqual([...env.COUNTS.m], [[`${day()}|visit||test`, "2"], [`${day()}|visit||ig`, "1"]]);

// Robots and test browsers are not counted; people, in or out of the apps, still are.
for (const ua of ["Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
  "Mozilla/5.0 (Linux; Android 6.0.1; Nexus 5X) Chrome/131.0 Mobile Safari/537.36 (compatible; Googlebot/2.1)",
  "Mozilla/5.0 (compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm)", "AdsBot-Google (+http://www.google.com/adsbot.html)",
  "Mozilla/5.0 (X11; Linux x86_64) Storebot-Google/1.0", "Mozilla/5.0 AppleWebKit/537.36; compatible; GPTBot/1.1",
  "Mozilla/5.0 AppleWebKit/537.36; compatible; OAI-SearchBot/1.0", "Mozilla/5.0 AppleWebKit/537.36; compatible; ChatGPT-User/1.0",
  "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)", "facebookcatalog/1.0", "meta-externalagent/1.1",
  "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 HeadlessChrome/131.0.0.0 Safari/537.36",
  "Mozilla/5.0 (Linux; Android 11) Chrome/120 Mobile Safari/537.36 Chrome-Lighthouse", "Google-InspectionTool/1.0"]) {
  assert.equal(robot(ua), true, ua);
  await visit(env, "ig", ua);
}
for (const ua of [IG, FB, "Mozilla/5.0 (Linux; Android 11; CUBOT P40) Chrome/120 Mobile Safari/537.36",
  "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15", ""]) assert.equal(robot(ua), false, ua);
assert.equal(env.COUNTS.m.size, 2);
assert.equal(env.COUNTS.m.get(`${day()}|visit||ig`), "1");

// The browser may add only visits and checkout outcomes: a payment can be counted only by pay.js.
for (const e of ["paid", "buy", "notus", "nothing"]) assert.equal((await visit(env, "ig", "", e)).status, 204);
assert.equal(env.COUNTS.m.size, 2);

// Unknown events and packs are ignored; no KV, or a KV that fails, never breaks the page.
await bump(env, "paid", "7", "ig");
await bump(env, "click", "", "ig");
assert.equal(env.COUNTS.m.size, 2);
await bump({}, "visit");
assert.equal((await visit({}, "ig")).status, 204);
const broken = { COUNTS: { get: async () => { throw new Error("down"); }, put: async () => { throw new Error("down"); } } };
assert.equal((await visit(broken, "ig")).status, 204);

// The PayPal button's outcomes are plain daily totals by event, pack and tag, like a visit. The pack comes from &p=
// (a visit keeps none); an unknown pack, an unknown event or a robot counts nothing; an order id is never stored.
const send = (env, query, ua = "") =>
  count({ env, request: new Request("https://x/count?" + query, { method: "POST", headers: { "user-agent": ua } }) });
const out = { COUNTS: kv() };
for (const e of ["approve", "cancel", "error"]) assert.equal((await send(out, `e=${e}&p=2&src=d012`)).status, 204);
await send(out, "e=approve&src=sp");
await send(out, "e=cancel&p=1&src=nonsense", IG);
await send(out, "e=error&p=1&src=yt&id=ORDER12345");
await send(out, "e=visit&p=2&src=y003");
assert.equal((await send(out, "e=approve&p=7&src=ig")).status, 204);
assert.equal((await send(out, "e=refund&p=1&src=ig")).status, 204);
assert.equal((await send(out, "e=approve&p=1&src=ig", "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)")).status, 204);
assert.equal((await send(out, "e=cancel&p=1&src=ig", "Mozilla/5.0 (X11; Linux x86_64) HeadlessChrome/131.0.0.0")).status, 204);
assert.deepEqual(Object.fromEntries(out.COUNTS.m), {
  [`${day()}|approve|2|d012`]: "1", [`${day()}|cancel|2|d012`]: "1", [`${day()}|error|2|d012`]: "1",
  [`${day()}|approve||sp`]: "1", [`${day()}|cancel|1|ig`]: "1", [`${day()}|error|1|yt`]: "1", [`${day()}|visit||y003`]: "1",
});
assert.equal((await send(broken, "e=approve&p=1&src=ig")).status, 204);
assert.equal((await send({}, "e=cancel&p=1&src=ig")).status, 204);

// pay.js: "buy" when PayPal opens an order, "notus" when one is refused for its address, "paid" when money is taken.
const answer = routes => { globalThis.fetch = async url => {
  const path = String(url).replace(/^https:\/\/[^/]+/, "");
  const a = routes[Object.keys(routes).find(k => path.startsWith(k))];
  return new Response(JSON.stringify(a.body), { status: a.status || 200 });
}; };
const TOKEN = { "/v1/oauth2/token": { body: { access_token: "t" } } };
const at = cc => ({ "/v2/checkout/orders/ORDER12345": { body: { purchase_units: [{ shipping: { address: { country_code: cc } } }] } } });
const done = { status: "COMPLETED", purchase_units: [{ payments: { captures: [{ status: "COMPLETED", custom_id: "steps-1|grey" }] } }] };
const keys = { PAYPAL_CLIENT_ID: "cid", PAYPAL_CLIENT_SECRET: "sec" };
const post = (what, body, e, more = {}) => pay({ env: e, ...more, request: new Request("https://x/pay?do=" + what, { method: "POST", body: JSON.stringify(body) }) });

env = { ...keys, COUNTS: kv() };
answer({ ...TOKEN, "/v2/checkout/orders": { body: { id: "ORDER12345" } } });
assert.deepEqual(await (await post("create", { pack: "2", color: "grey", src: "ig" }, env)).json(), { id: "ORDER12345" });
answer({ ...TOKEN, "/v2/checkout/orders": { status: 500, body: {} } });
assert.equal((await post("create", { pack: "1", color: "grey", src: "ig" }, env)).status, 502);   // not opened: not counted
answer({ ...TOKEN, ...at("CA") });
assert.deepEqual(await (await post("capture", { id: "ORDER12345", src: "ig" }, env)).json(), { ok: false, why: "not_us" });
answer({ ...TOKEN, "/v2/checkout/orders/ORDER12345/capture": { body: done }, ...at("US") });
assert.deepEqual(await (await post("capture", { id: "ORDER12345", src: "nonsense" }, env)).json(), { ok: true, pack: "1" });
assert.deepEqual(Object.fromEntries(env.COUNTS.m),
  { [`${day()}|buy|2|ig`]: "1", [`${day()}|notus||ig`]: "1", [`${day()}|paid|1|`]: "1" });

// A count that fails never stops a payment, and on Cloudflare it is handed to waitUntil, after the answer.
answer({ ...TOKEN, "/v2/checkout/orders/ORDER12345/capture": { body: done }, ...at("US") });
assert.deepEqual(await (await post("capture", { id: "ORDER12345" }, { ...keys, ...broken })).json(), { ok: true, pack: "1" });
const later = [];
env = { ...keys, COUNTS: kv() };
assert.deepEqual(await (await post("capture", { id: "ORDER12345" }, env, { waitUntil: p => later.push(p) })).json(), { ok: true, pack: "1" });
assert.equal(later.length, 1);
await Promise.all(later);
assert.equal(env.COUNTS.m.get(`${day()}|paid|1|`), "1");

console.log("upagain count.js: all checks passed");
