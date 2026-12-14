// node cloudflare/upagain/tests/page-outcomes.test.mjs
// Runs the sales page's own inline script (dog-stairs-for-older-dogs.html) in node:vm with a pretend browser and a
// pretend PayPal, then presses the PayPal outcomes: approve, cancel, error. Each must send one counter call the way the
// visit is sent (sendBeacon to /count, the same src tag, the pack chosen), with no order id or payer id in it, and the
// capture must still be asked for after approve. No network, no PayPal, no money.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync(new URL("../public/dog-stairs-for-older-dogs.html", import.meta.url), "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]).filter(s => s.includes("paypal.Buttons"));
assert.equal(scripts.length, 1, "one inline script sets up the PayPal buttons");

// Any page element: every property is another element, calls and loops work, numbers read 0. Not a promise.
const el = (props = {}) => new Proxy(function () {}, {
  get: (t, k) => k in props ? props[k]
    : k === "then" ? undefined
    : k === Symbol.toPrimitive ? () => 0
    : k === Symbol.iterator ? function* () { yield el(); yield el(); yield el(); }
    : el(),
  set: (t, k, v) => { props[k] = v; return true; },
  apply: () => el(),
  construct: () => el(),
});

const ORDER = "ORDER7Q2XK", PAYER = "PAYER9ZM4";
const log = [];                      // every call out of the page, in order: { how, url, body }
let beaconThrows = false, handlers = null;
const ids = {}, added = [];
const document = el({
  getElementById: id => ids[id] ??= el(),
  querySelector: sel => sel === ".packs input:checked" ? el({ value: "2" }) : sel === ".colors input:checked" ? el({ value: "grey" }) : el(),
  createElement: () => el(),
  head: el({ appendChild: s => { added.push(s); } }),
});
const fetch = async (url, init = {}) => {
  log.push({ how: "fetch", url: String(url), body: String(init.body ?? "") });
  const u = String(url);
  const answer = u === "/pay" ? { client: "cid" } : u === "/pay?do=capture" ? { ok: true, pack: "2" } : {};
  return { json: async () => answer };
};
const sandbox = {
  document, fetch, URLSearchParams,
  location: { protocol: "https:", search: "?src=ig", href: "https://upagaindogs.com/dog-stairs-for-older-dogs.html?src=ig" },
  navigator: { webdriver: false, sendBeacon: (url, body) => {
    if (beaconThrows) throw new Error("beacon refused");
    log.push({ how: "beacon", url: String(url), body: String(body ?? "") }); return true; } },
  paypal: { Buttons: opts => { handlers = opts; return { render: async () => {} }; } },
  matchMedia: () => el({ matches: false }), addEventListener: () => {}, requestAnimationFrame: () => {},
  Image: function () { return el(); }, innerWidth: 400, innerHeight: 800,
};
sandbox.window = sandbox;
vm.createContext(sandbox);
vm.runInContext(scripts[0], sandbox);

const settle = () => new Promise(r => setTimeout(r, 0));
await settle();                                        // the page asked /pay for the client id and added PayPal's script
assert.equal(added.length, 1, "PayPal's script is added once the client id comes back");
added[0].onload();                                     // PayPal's script loaded: the page sets up the buttons
assert.ok(handlers && handlers.onApprove && handlers.onCancel && handlers.onError, "the three PayPal handlers exist");

const counter = () => log.filter(c => c.url.startsWith("/count"));
const parse = c => Object.fromEntries(new URLSearchParams(c.url.split("?")[1]));
assert.deepEqual(counter().map(parse), [{ e: "visit", src: "ig" }], "the visit is counted as before");

// Approve: counted first, then the capture is asked for, with the order id going only to /pay.
const before = log.length;
await handlers.onApprove({ orderID: ORDER, payerID: PAYER }, { restart: () => {} });
const after = log.slice(before);
const approveAt = after.findIndex(c => c.how === "beacon" && parse(c).e === "approve");
const captureAt = after.findIndex(c => c.how === "fetch" && c.url === "/pay?do=capture");
assert.ok(approveAt >= 0, "approve is counted");
assert.ok(captureAt > approveAt, "the capture is still asked for, after the approve count");
assert.equal(JSON.parse(after[captureAt].body).id, ORDER, "the capture carries the order id to /pay");
assert.equal(sandbox.location.href, "thanks.html?p=2", "a paid order still goes to the thanks page");

handlers.onCancel({ orderID: ORDER });
handlers.onError(new Error("pretend PayPal error"));
assert.equal(ids.payerr.hidden, false, "an error still shows the page's payment error line");
assert.equal(ids.placing.hidden, true, "an error still takes the busy line away");

// Exactly the three outcomes, in the visit's form: the event, the pack, the tag, nothing more.
assert.deepEqual(counter().map(parse), [
  { e: "visit", src: "ig" },
  { e: "approve", p: "2", src: "ig" },
  { e: "cancel", p: "2", src: "ig" },
  { e: "error", p: "2", src: "ig" },
]);
for (const c of counter()) {
  assert.equal(c.how, "beacon", "counter calls go by sendBeacon, as the visit does");
  for (const secret of [ORDER, PAYER]) assert.ok(!c.url.includes(secret) && !c.body.includes(secret), "no order or payer id in " + c.url);
}

// A counter that throws must not stop the payment.
beaconThrows = true;
const again = log.length;
await handlers.onApprove({ orderID: ORDER, payerID: PAYER }, { restart: () => {} });
assert.ok(log.slice(again).some(c => c.url === "/pay?do=capture"), "the capture runs even when the count fails");
assert.doesNotThrow(() => handlers.onCancel({ orderID: ORDER }));
assert.doesNotThrow(() => handlers.onError(new Error("x")));

console.log("page-outcomes: ok (approve, cancel and error counted with src ig and pack 2; no ids sent; capture unaffected)");
