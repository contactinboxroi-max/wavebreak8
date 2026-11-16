// node brand/drafts/old-man-winter/checkout/pay.test.mjs
// Runs pay.js against a pretend PayPal: no key, no network, no money. It checks what the function sends and
// what it answers, not PayPal itself. The real test is one sandbox payment once the owner's account exists.
import assert from "node:assert/strict";
import { onRequestGet, onRequestPost, priceOf } from "./pay.js";

const ENV = () => ({ PAYPAL_CLIENT_ID: "cid", PAYPAL_CLIENT_SECRET: "sec", COUNTS: kv() });
const kv = () => { const m = new Map(); return { m, get: async k => m.get(k) ?? null, put: async (k, v) => void m.set(k, v) }; };
const post = (what, body, env) => onRequestPost({ env, request: new Request("https://x/pay?do=" + what, { method: "POST", body: JSON.stringify(body) }) });

let calls = [];
const paypal = answers => {
  calls = [];
  globalThis.fetch = async (url, init) => {
    calls.push({ url: String(url), init });
    const path = String(url).replace(/^https:\/\/[^/]+/, "");
    const a = answers[Object.keys(answers).find(k => path.startsWith(k))];
    return new Response(JSON.stringify(a.body), { status: a.status || 200 });
  };
};
const TOKEN = { "/v1/oauth2/token": { body: { access_token: "t" } } };

// Prices: the sale holds from 2026-11-16 05:00 UTC to 2026-12-01 10:00 UTC, packs only.
assert.equal(priceOf("3", Date.UTC(2026, 10, 16, 4, 59)), "39.99");
assert.equal(priceOf("3", Date.UTC(2026, 10, 16, 5)), "31.99");
assert.equal(priceOf("5", Date.UTC(2026, 10, 30, 23)), "47.99");
assert.equal(priceOf("5", Date.UTC(2026, 11, 1, 10)), "59.99");
assert.equal(priceOf("1", Date.UTC(2026, 10, 20)), "18.00");
assert.equal(priceOf("2", Date.UTC(2026, 10, 20)), null);

// Not set up: the page is told so and keeps its old button; nothing is sent to PayPal.
paypal({});
assert.deepEqual(await (await onRequestGet({ env: {} })).json(), { client: "" });
assert.equal((await post("create", { pack: "3" }, {})).status, 503);
assert.equal(calls.length, 0);
assert.deepEqual(await (await onRequestGet({ env: ENV() })).json(), { client: "cid" });

// Create: the amount comes from the table here, whatever the browser sends.
paypal({ ...TOKEN, "/v2/checkout/orders": { body: { id: "ORDER12345" } } });
let r = await post("create", { pack: "1", face: "stern", src: "meta-film", usd: "0.01", amount: "0.01" }, ENV());
assert.deepEqual(await r.json(), { id: "ORDER12345" });
let sent = JSON.parse(calls[1].init.body);
assert.equal(sent.intent, "CAPTURE");
assert.equal(sent.purchase_units[0].amount.value, "18.00");
assert.equal(sent.purchase_units[0].amount.currency_code, "USD");
assert.equal(sent.purchase_units[0].custom_id, "masks-1|meta-film");
assert.match(sent.purchase_units[0].items[0].name, /Stern moustache$/);
assert.equal(calls[1].url, "https://api-m.paypal.com/v2/checkout/orders");
assert.equal((await post("create", { pack: "1", face: "clown" }, ENV())).status, 400);
assert.equal((await post("create", { pack: "9" }, ENV())).status, 400);
assert.equal((await post("create", { pack: "3", src: "<script>" }, ENV())).status, 200);
assert.equal(JSON.parse(calls.at(-1).init.body).purchase_units[0].custom_id, "masks-3|");

// A test address is used when the owner sets one.
await post("create", { pack: "3" }, { ...ENV(), PAYPAL_API: "https://api-m.sandbox.paypal.com" });
assert.ok(calls.slice(-2).every(c => c.url.startsWith("https://api-m.sandbox.paypal.com/")));

// Capture: a completed payment is counted once on the day's total and the buyer's details are not kept.
const done = { status: "COMPLETED", payer: { email_address: "buyer@example.com" },
  purchase_units: [{ shipping: { name: { full_name: "A Buyer" } },
    payments: { captures: [{ id: "CAP1", status: "COMPLETED", custom_id: "masks-3|meta-film" }] } }] };
paypal({ ...TOKEN, "/v2/checkout/orders/ORDER12345/capture": { body: done, status: 201 } });
let env = ENV();
r = await post("capture", { id: "ORDER12345" }, env);
assert.deepEqual(await r.json(), { ok: true, pack: "3" });
assert.equal(calls[1].init.headers["paypal-request-id"], "cap-ORDER12345");
assert.equal(env.COUNTS.m.size, 1);
const [key, n] = [...env.COUNTS.m][0];
assert.match(key, /^\d{4}-\d\d-\d\d\|paid\|masks-3\|meta-film$/);
assert.equal(n, "1");
assert.ok(![...env.COUNTS.m].flat().some(v => /buyer|Buyer/.test(v)));

// A declined card: no count, and the page is told to let the buyer choose again.
paypal({ ...TOKEN, "/v2/checkout/orders/ORDER12345/capture": { status: 422, body: { details: [{ issue: "INSTRUMENT_DECLINED" }] } } });
env = ENV();
assert.deepEqual(await (await post("capture", { id: "ORDER12345" }, env)).json(), { ok: false, why: "declined" });
assert.equal(env.COUNTS.m.size, 0);

// Anything short of COMPLETED is not a payment.
paypal({ ...TOKEN, "/v2/checkout/orders/ORDER12345/capture": { body: { ...done, status: "PAYER_ACTION_REQUIRED" } } });
env = ENV();
assert.equal((await post("capture", { id: "ORDER12345" }, env)).status, 502);
assert.equal(env.COUNTS.m.size, 0);

// A made-up order id never reaches PayPal; a dead PayPal answers plainly.
paypal({});
assert.equal((await post("capture", { id: "../../v1/x" }, ENV())).status, 400);
assert.equal(calls.length, 0);
globalThis.fetch = async () => { throw new Error("down"); };
assert.equal((await post("create", { pack: "3" }, ENV())).status, 502);
assert.equal((await post("nothing", {}, ENV())).status, 400);

console.log("pay.js: all checks pass");
