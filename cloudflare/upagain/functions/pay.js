// Up Again's checkout (owner, 2026-12-01: "Yes, PayPal"). Built on the mask page's checkout
// (cloudflare/pages/functions/pay.js, live since 2026-11-17), for one product: Back on the Bed steps.
// Its test: node cloudflare/upagain/tests/pay.test.mjs
//
// PayPal's Standard Checkout: the page shows PayPal's own buttons, one of them "Debit or Credit Card", and this
// function creates the order and captures the payment with the Orders v2 API. The price is set HERE, never taken
// from the browser.
//
//   GET  /pay                          -> { client }   the public client id, or "" while not set up
//   POST /pay?do=create  {pack, color}  -> { id }       a PayPal order for that pack at today's price
//   POST /pay?do=capture {id}           -> { ok, pack } takes the money for an order the buyer approved
//
// Set on the Up Again Pages project by the owner, never in the repo or in chat:
//   PAYPAL_CLIENT_ID      public, also sent to the page
//   PAYPAL_CLIENT_SECRET  secret
//   PAYPAL_API            optional: https://api-m.sandbox.paypal.com for a test, default the live address
// With either of the first two missing every answer says "not set up" and the page shows no pay buttons.
//
// Nothing about the buyer is stored here: name, address and email stay with PayPal, where the owner reads them
// to place the order with the supplier (Petfairs item UUWWU0200502, docs/older-dog-offer-2026-12-01.md).
// It counts three steps for the price test (owner "Yes", 2026-12-03; count.js): "buy" when an order opens, "notus"
// when one is refused for its address, "paid" when the money is taken. A count that fails never stops a payment.

import { bump, source } from "./count.js";

const LIVE = "https://api-m.paypal.com";

// The prices the page shows (owner, 2026-12-01: "$69, launch price"; two sets "yes 119").
const PACKS = {
  1: { usd: "69.00", name: "Up Again Back on the Bed Steps, one set" },
  2: { usd: "119.00", name: "Up Again Back on the Bed Steps, two sets" },
};
const COLORS = { grey: "Grey", beige: "Beige", brown: "Brown" };

export function priceOf(pack) {
  const p = PACKS[pack];
  return p ? p.usd : null;
}

const json = (body, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json", "cache-control": "no-store" } });

const clean = (v) => (v || "").trim();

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

async function create(env, body, tally) {
  const pack = String(body.pack || ""), usd = priceOf(pack);
  if (!usd) return json({ why: "unknown pack" }, 400);
  const color = COLORS[body.color];
  if (!color) return json({ why: "unknown color" }, 400);
  const name = PACKS[pack].name + ", " + color;
  const money = { currency_code: "USD", value: usd };
  const r = await fetch((env.PAYPAL_API || LIVE) + "/v2/checkout/orders", {
    method: "POST",
    headers: { authorization: "Bearer " + await token(env), "content-type": "application/json" },
    body: JSON.stringify({
      intent: "CAPTURE",
      purchase_units: [{
        description: name.slice(0, 127),
        custom_id: "steps-" + pack + "|" + String(body.color),
        amount: { ...money, breakdown: { item_total: money } },
        items: [{ name: name.slice(0, 127), quantity: "1", unit_amount: money, category: "PHYSICAL_GOODS" }],
      }],
    }),
  });
  const o = await r.json();
  if (!r.ok || !o.id) return json({ why: "PayPal did not open the order" }, 502);
  await tally("buy", pack);
  return json({ id: o.id });
}

async function capture(env, body, tally) {
  const id = String(body.id || "");
  if (!/^[A-Z0-9]{8,32}$/.test(id)) return json({ ok: false, why: "bad order" }, 400);
  const url = (env.PAYPAL_API || LIVE) + "/v2/checkout/orders/" + id;
  const auth = "Bearer " + await token(env);
  // US addresses only (the page says so, and the supplier ships nowhere else): read the address BEFORE taking money.
  // An order with no readable US address is never charged.
  const look = await fetch(url, { headers: { authorization: auth } });
  const seen = await look.json();
  if (!look.ok) return json({ ok: false, why: "not completed" }, 502);
  const country = (((seen.purchase_units || [])[0] || {}).shipping || {}).address?.country_code;
  if (country !== "US") {
    await tally("notus");
    return json({ ok: false, why: "not_us" });
  }
  const r = await fetch(url + "/capture", {
    method: "POST",
    headers: { authorization: auth, "content-type": "application/json",
               "paypal-request-id": "cap-" + id },   // a second tap can never take the money twice
    body: "{}",
  });
  const o = await r.json();
  if (o.details && o.details[0] && o.details[0].issue === "INSTRUMENT_DECLINED") return json({ ok: false, why: "declined" });
  const unit = (o.purchase_units || [])[0] || {};
  const cap = ((unit.payments || {}).captures || [])[0] || {};
  if (!r.ok || o.status !== "COMPLETED" || cap.status !== "COMPLETED") return json({ ok: false, why: "not completed" }, 502);
  const [what] = String(cap.custom_id || unit.custom_id || "").split("|");
  const pack = /^steps-[12]$/.test(what) ? what.slice(6) : "";
  await tally("paid", pack);
  return json({ ok: true, pack });
}

export async function onRequestGet({ env }) {
  return json({ client: clean(env.PAYPAL_CLIENT_ID) && clean(env.PAYPAL_CLIENT_SECRET) ? clean(env.PAYPAL_CLIENT_ID) : "" });
}

export async function onRequestPost(context) {
  const { request, env } = context;
  if (!clean(env.PAYPAL_CLIENT_ID) || !clean(env.PAYPAL_CLIENT_SECRET)) return json({ ok: false, why: "not set up" }, 503);
  let body = {};
  try { body = await request.json(); } catch (_) {}
  const what = new URL(request.url).searchParams.get("do");
  // The count runs after the answer on Cloudflare (waitUntil); without it (the test) it is awaited. Never throws.
  const src = source(body.src, request.headers.get("user-agent"));
  const tally = (event, pack = "") => {
    const p = bump(env, event, pack, src).catch(() => {});
    return context.waitUntil ? context.waitUntil(p) : p;
  };
  try {
    if (what === "create") return await create(env, body, tally);
    if (what === "capture") return await capture(env, body, tally);
  } catch (e) {
    return json({ ok: false, why: "PayPal could not be reached" }, 502);
  }
  return json({ ok: false, why: "unknown request" }, 400);
}
