// The mask page's checkout (owner, 2026-11-17: "Deploy the website with the express checkout").
// LIVE since 2026-11-17 about 09:55 UTC (deployment 56a67942): docs/owner-decisions.md.
// Why it exists: docs/first-payment-2026-11-16.md. Its test: node cloudflare/pages/tests/pay.test.mjs
//
// PayPal's Standard Checkout, as its developer page describes it (read 2026-11-16,
// developer.paypal.com/studio/checkout/standard/integrate): the page shows PayPal's own buttons, one of them
// "Debit or Credit Card", and this function creates the order and captures the payment with the Orders v2 API.
// The price is set HERE, never taken from the browser.
//
//   GET  /pay                      -> { client }   the public client id, or "" while the account is not set up
//   POST /pay?do=create  {pack, face, src}  -> { id }       a PayPal order for that pack at today's price
//   POST /pay?do=capture {id}               -> { ok, pack } takes the money for an order the buyer approved
//
// Set on the Pages project by the owner, never in the repo or in chat:
//   PAYPAL_CLIENT_ID      public, also sent to the page
//   PAYPAL_CLIENT_SECRET  secret
//   PAYPAL_API            optional: https://api-m.sandbox.paypal.com for a test, default the live address
// With either of the first two missing every answer says "not set up" and the page keeps its old button.
//
// What is stored: one more on a plain daily total, "YYYY-MM-DD|paid|masks-N|source", in the same COUNTS store
// as the visit counts, so `python gift_counts.py` shows a payment beside the taps. Nothing about the buyer is
// stored here: the name, address and email stay with PayPal, where the owner reads them.

const LIVE = "https://api-m.paypal.com";

// The same prices the page shows. The sale window is the page's own (owner "yes, monday", 2026-11-15).
const PACKS = {
  1: { usd: "18.00", name: "Grumpy Old Man Ski Mask, one mask" },
  3: { usd: "39.99", name: "Grumpy Old Man Ski Mask, 3 pack (one of each face)" },
  5: { usd: "39.99", name: "Grumpy Old Man Ski Mask, Crew Kit (five faces)" },   // the Crew Kit, owner "I approve", 2026-11-29; $59.99 before
};
const SALE = { from: Date.UTC(2026, 10, 16, 5), to: Date.UTC(2026, 11, 1, 10), 3: "31.99" };
const FACES = { grin: "Toothless grin", moustache: "Big white moustache", cigarette: "Cigarette",
                laughing: "Laughing grandpa", stern: "Stern moustache" };
const SOURCES = new Set(["", "meta", "meta-film", "meta-still1", "meta-still2", "thanks", "ig", "fb", "dm", "dm-gift",
  "dm-real", "tt", "ttv", "yt", "auto", "th", "pin", "st"]);   // as in count.js (the free sources added 2026-11-29: a payment
  // from Instagram, Facebook, TikTok, YouTube and the rest was counted with no source before)

export function priceOf(pack, now) {
  const p = PACKS[pack];
  if (!p) return null;
  return now >= SALE.from && now < SALE.to && SALE[pack] ? SALE[pack] : p.usd;
}

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

async function token(env) {
  const r = await fetch((env.PAYPAL_API || LIVE) + "/v1/oauth2/token", {
    method: "POST",
    headers: { authorization: "Basic " + btoa(clean(env.PAYPAL_CLIENT_ID) + ":" + clean(env.PAYPAL_CLIENT_SECRET)),
               "content-type": "application/x-www-form-urlencoded" },
    body: "grant_type=client_credentials",
  });
  if (!r.ok) throw new Error("PayPal refused the key: " + r.status);
  return (await r.json()).access_token;
}

async function create(env, body, now) {
  const pack = String(body.pack || ""), usd = priceOf(pack, now);
  if (!usd) return json({ why: "unknown pack" }, 400);
  let name = PACKS[pack].name;
  if (pack === "1") {
    if (!FACES[body.face]) return json({ why: "unknown face" }, 400);
    name += ": " + FACES[body.face];
  }
  const src = SOURCES.has(body.src) ? body.src : "";
  const money = { currency_code: "USD", value: usd };
  const r = await fetch((env.PAYPAL_API || LIVE) + "/v2/checkout/orders", {
    method: "POST",
    headers: { authorization: "Bearer " + await token(env), "content-type": "application/json" },
    body: JSON.stringify({
      intent: "CAPTURE",
      purchase_units: [{
        description: name.slice(0, 127),
        custom_id: "masks-" + pack + "|" + src,           // read back at capture, so the count needs no memory
        amount: { ...money, breakdown: { item_total: money } },
        items: [{ name: name.slice(0, 127), quantity: "1", unit_amount: money, category: "PHYSICAL_GOODS" }],
      }],
    }),
  });
  const o = await r.json();
  return r.ok && o.id ? json({ id: o.id }) : json({ why: "PayPal did not open the order" }, 502);
}

async function capture(env, body, now) {
  const id = String(body.id || "");
  if (!/^[A-Z0-9]{8,32}$/.test(id)) return json({ ok: false, why: "bad order" }, 400);
  const r = await fetch((env.PAYPAL_API || LIVE) + "/v2/checkout/orders/" + id + "/capture", {
    method: "POST",
    headers: { authorization: "Bearer " + await token(env), "content-type": "application/json",
               "paypal-request-id": "cap-" + id },   // a second tap can never take the money twice
    body: "{}",
  });
  const o = await r.json();
  // A declined card: the page lets the buyer pick another way to pay (PayPal's INSTRUMENT_DECLINED).
  if (o.details && o.details[0] && o.details[0].issue === "INSTRUMENT_DECLINED") return json({ ok: false, why: "declined" });
  const unit = (o.purchase_units || [])[0] || {};
  const cap = ((unit.payments || {}).captures || [])[0] || {};
  if (!r.ok || o.status !== "COMPLETED" || cap.status !== "COMPLETED") return json({ ok: false, why: "not completed" }, 502);
  const [gift, src] = String(cap.custom_id || unit.custom_id || "").split("|");
  if (env.COUNTS && /^masks-[135]$/.test(gift) && SOURCES.has(src || "")) {
    const key = `${new Date(now).toISOString().slice(0, 10)}|paid|${gift}|${src || ""}`;
    await env.COUNTS.put(key, String((Number(await env.COUNTS.get(key)) || 0) + 1));
  }
  return json({ ok: true, pack: (gift || "").replace("masks-", "") });
}

// A key pasted into Cloudflare with a space or a line break after it (found 2026-11-23, on the brand project) still works.
const clean = (v) => (v || "").trim();

export async function onRequestGet({ env }) {
  return json({ client: clean(env.PAYPAL_CLIENT_ID) && clean(env.PAYPAL_CLIENT_SECRET) ? clean(env.PAYPAL_CLIENT_ID) : "" });
}

export async function onRequestPost({ request, env }) {
  if (!clean(env.PAYPAL_CLIENT_ID) || !clean(env.PAYPAL_CLIENT_SECRET)) return json({ ok: false, why: "not set up" }, 503);
  let body = {};
  try { body = await request.json(); } catch (_) {}
  const what = new URL(request.url).searchParams.get("do");
  try {
    if (what === "create") return await create(env, body, Date.now());
    if (what === "capture") return await capture(env, body, Date.now());
  } catch (e) {
    return json({ ok: false, why: "PayPal could not be reached" }, 502);
  }
  return json({ ok: false, why: "unknown request" }, 400);
}
