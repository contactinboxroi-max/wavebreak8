// node cloudflare/upagain/tests/count.test.mjs
// Up Again's counter (functions/count.js) and the three counts pay.js adds, against a pretend KV and a pretend
// PayPal: no key, no network, no money.
import assert from "node:assert/strict";
import { bump, source, onRequestPost as count } from "../functions/count.js";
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
assert.equal(source("TEST", ""), "test");
assert.equal(source("", IG), "ig");
assert.equal(source("", FB), "fb");
assert.equal(source("anything", FB), "fb");          // an unknown tag is never stored
assert.equal(source("", "Mozilla/5.0 Safari"), "");

// A visit adds 1 to a plain daily total; nothing else about the visitor is in the key.
let env = { COUNTS: kv() };
assert.equal((await visit(env, "test")).status, 204);
await visit(env, "test");
await visit(env, "", IG);
assert.deepEqual([...env.COUNTS.m], [[`${day()}|visit||test`, "2"], [`${day()}|visit||ig`, "1"]]);

// The browser may add only visits: a payment can be counted only by pay.js.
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
