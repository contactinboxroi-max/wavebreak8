// node cloudflare/upagain/tests/pay.test.mjs
// Runs Up Again's pay.js against a pretend PayPal: no key, no network, no money. The real test is one sandbox
// payment once the owner sets the keys on the Pages project.
import assert from "node:assert/strict";
import { onRequestGet, onRequestPost, priceOf } from "../functions/pay.js";

const ENV = () => ({ PAYPAL_CLIENT_ID: "cid", PAYPAL_CLIENT_SECRET: "sec" });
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

// Prices: the owner's.
assert.equal(priceOf("1"), "69.00");
assert.equal(priceOf("2"), "119.00");
assert.equal(priceOf("3"), null);

// The page's product data block (what Google and ChatGPT read) shows the same one-set price as checkout, and no rating
// (the page's 994 ratings are Amazon's, not ours). Owner "Yes" to the SEO changes, 2026-12-06.
{
  const { readFileSync } = await import("node:fs");
  const page = readFileSync(new URL("../public/dog-stairs-for-older-dogs.html", import.meta.url), "utf8");
  const block = page.match(/<script type="application\/ld\+json" id="product-data">([\s\S]*?)<\/script>/);
  assert.ok(block, "the page has its product data block");
  const data = JSON.parse(block[1]);
  assert.equal(data.offers.price, priceOf("1"), "product data price must equal pay.js one-set price");
  assert.ok(!("aggregateRating" in data) && !("review" in data), "no rating or review in the product data");
  // Return policy and delivery time match policies.html: 14 days, full refund, nothing to send back; arrives in 3 to 8
  // days (Search Console non-critical notes, owner "ok yes", 2026-12-08).
  const rp = data.offers.hasMerchantReturnPolicy, dt = data.offers.shippingDetails.deliveryTime;
  assert.equal(rp.merchantReturnDays, 14, "return window matches policies.html");
  assert.equal(dt.handlingTime.minValue + dt.transitTime.minValue, 3, "fastest delivery matches policies.html");
  assert.equal(dt.handlingTime.maxValue + dt.transitTime.maxValue, 8, "slowest delivery matches policies.html");
  // One address for search engines: upagaindogs.com (the domain job, 2026-12-07). The canonical, the sharing address and
  // the product data name it, and nothing on the page, the sitemap or robots.txt names upagaindogs.pages.dev.
  const HOME = "https://upagaindogs.com/dog-stairs-for-older-dogs";
  assert.ok(page.includes(`<link rel="canonical" href="${HOME}">`), "canonical names upagaindogs.com");
  assert.ok(page.includes(`<meta property="og:url" content="${HOME}">`), "og:url names upagaindogs.com");
  assert.equal(data.offers.url, HOME, "product data url names upagaindogs.com");
  for (const f of ["dog-stairs-for-older-dogs.html", "sitemap.xml", "robots.txt"]) {
    const text = readFileSync(new URL("../public/" + f, import.meta.url), "utf8");
    assert.ok(!text.includes("upagaindogs.pages.dev"), f + " must not name upagaindogs.pages.dev");
  }
  // The ChatGPT product feed (Business Hub, q-0201): one row per colour checkout sells, at checkout's one-set price,
  // linking only to upagaindogs.com, and no rating or review columns (the Amazon ratings are not ours).
  const feed = readFileSync(new URL("../public/chatgpt-products.csv", import.meta.url), "utf8").trim().split(/\r?\n/);
  assert.ok(!/rating|review/i.test(feed[0]), "no rating or review column in the feed");
  assert.equal(feed.length - 1, 3, "one feed row per colour: grey, beige, brown");
  for (const row of feed.slice(1)) {
    assert.ok(row.includes(`,${priceOf("1")} USD,`), "feed price must equal pay.js one-set price");
    assert.ok(row.includes(`,${HOME},`), "feed links to upagaindogs.com");
  }
}

// Not set up: no client id, nothing sent to PayPal.
paypal({});
assert.deepEqual(await (await onRequestGet({ env: {} })).json(), { client: "" });
assert.equal((await post("create", { pack: "1", color: "grey" }, {})).status, 503);
assert.equal(calls.length, 0);
assert.deepEqual(await (await onRequestGet({ env: ENV() })).json(), { client: "cid" });

// Create: the amount comes from the table here, whatever the browser sends.
paypal({ ...TOKEN, "/v2/checkout/orders": { body: { id: "ORDER12345" } } });
let r = await post("create", { pack: "2", color: "brown", usd: "0.01" }, ENV());
assert.deepEqual(await r.json(), { id: "ORDER12345" });
let sent = JSON.parse(calls[1].init.body);
assert.equal(sent.intent, "CAPTURE");
assert.equal(sent.purchase_units[0].amount.value, "119.00");
assert.equal(sent.purchase_units[0].custom_id, "steps-2|brown");
assert.match(sent.purchase_units[0].items[0].name, /two sets, Brown$/);
assert.equal(calls[1].url, "https://api-m.paypal.com/v2/checkout/orders");
assert.equal((await post("create", { pack: "1", color: "pink" }, ENV())).status, 400);
assert.equal((await post("create", { pack: "9", color: "grey" }, ENV())).status, 400);

// A test address is used when the owner sets one.
await post("create", { pack: "1", color: "grey" }, { ...ENV(), PAYPAL_API: "https://api-m.sandbox.paypal.com" });
assert.ok(calls.slice(-2).every(c => c.url.startsWith("https://api-m.sandbox.paypal.com/")));

// Capture: completed, declined, and a bad id.
const done = { status: "COMPLETED", purchase_units: [{ payments: { captures: [{ status: "COMPLETED", custom_id: "steps-1|grey" }] } }] };
// The address is read first; the fake answers the longer path first.
const at = cc => ({ "/v2/checkout/orders/ORDER12345": { body: { purchase_units: [{ shipping: { address: { country_code: cc } } }] } } });
const cap = answer => ({ ...TOKEN, "/v2/checkout/orders/ORDER12345/capture": answer, ...at("US") });
paypal(cap({ body: done }));
assert.deepEqual(await (await post("capture", { id: "ORDER12345" }, ENV())).json(), { ok: true, pack: "1" });
assert.equal(calls[2].init.headers["paypal-request-id"], "cap-ORDER12345");
paypal(cap({ status: 422, body: { details: [{ issue: "INSTRUMENT_DECLINED" }] } }));
assert.deepEqual(await (await post("capture", { id: "ORDER12345" }, ENV())).json(), { ok: false, why: "declined" });

// Outside the US, or no address: no money is taken.
for (const answers of [at("CA"), at("IL"), { "/v2/checkout/orders/ORDER12345": { body: {} } }]) {
  paypal({ ...TOKEN, ...answers });
  assert.deepEqual(await (await post("capture", { id: "ORDER12345" }, ENV())).json(), { ok: false, why: "not_us" });
  assert.ok(!calls.some(c => c.url.endsWith("/capture")));
}
// The address cannot be read: no money is taken.
paypal({ ...TOKEN, "/v2/checkout/orders/ORDER12345": { status: 500, body: {} } });
assert.equal((await post("capture", { id: "ORDER12345" }, ENV())).status, 502);
assert.ok(!calls.some(c => c.url.endsWith("/capture")));
assert.equal((await post("capture", { id: "x" }, ENV())).status, 400);

console.log("upagain pay.js: all checks passed");
