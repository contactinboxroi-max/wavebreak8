// node cloudflare/upagain/tests/search-page.test.mjs
// The search page (public/dog-stairs-for-bed.html): aimed at "dog stairs for bed", canonical to itself, in the sitemap,
// the live page's contact block, no dash, no rating, and every count and payment step it sends tagged "sp", or "test"
// with ?src=test. The checkout part of its script runs here against a pretend browser and a pretend PayPal: no
// network, no money.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const PUBLIC = new URL("../public/", import.meta.url);
const FILE = "dog-stairs-for-bed.html";
const page = readFileSync(new URL(FILE, PUBLIC), "utf8");
const sitemap = readFileSync(new URL("sitemap.xml", PUBLIC), "utf8");
const live = readFileSync(new URL("dog-stairs-for-older-dogs.html", PUBLIC), "utf8");
const URL_SELF = "https://upagaindogs.com/" + FILE.replace(/\.html$/, "");   // Cloudflare Pages serves x.html at /x
const text = html => html.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();

// Aimed at the search: the title and the first heading carry the words.
const title = page.match(/<title>([^<]*)<\/title>/);
const h1 = page.match(/<h1[^>]*>([\s\S]*?)<\/h1>/);
assert.ok(title && /dog stairs for bed/i.test(title[1]), "title carries 'dog stairs for bed'");
assert.ok(h1 && /dog stairs for bed/i.test(text(h1[1])), "h1 carries 'dog stairs for bed'");
assert.equal(page.match(/<h1[\s>]/g).length, 1, "one h1");
const desc = page.match(/<meta name="description" content="([^"]*)">/);
assert.ok(desc && desc[1].length > 0 && desc[1].length < 160, "a meta description under 160 characters");

// Canonical to itself, in the live page's form (upagaindogs.com, no .html), and the sharing address the same.
const canon = [...page.matchAll(/<link rel="canonical" href="([^"]*)">/g)];
assert.equal(canon.length, 1, "one canonical");
assert.equal(canon[0][1], URL_SELF, "canonical names this page");
assert.ok(/<link rel="canonical" href="https:\/\/upagaindogs\.com\/[a-z-]+">/.test(live), "the live page's canonical has the same form");
assert.ok(page.includes(`<meta property="og:url" content="${URL_SELF}">`), "og:url names this page");
assert.ok(!page.includes("upagaindogs.pages.dev"), "only upagaindogs.com");

// The sitemap lists it, in the form of its other entries.
assert.ok(sitemap.includes(`<url><loc>${URL_SELF}</loc><lastmod>`), "sitemap.xml lists the page");

// Same offer as the live page: the product data's price is the live page's, and the page shows both prices.
const block = s => JSON.parse(s.match(/<script type="application\/ld\+json" id="product-data">([\s\S]*?)<\/script>/)[1]);
const data = block(page);
assert.equal(data.offers.price, block(live).offers.price, "same one-set price as the live page");
assert.equal(data.offers.url, URL_SELF, "product data url names this page");
assert.ok(page.includes("<span>$69</span>") && page.includes("<span>$119</span>"), "one set $69, two sets $119");

// Links: the live page once, the policies page, and the two PetMD articles the live page cites.
assert.equal(page.split('href="/dog-stairs-for-older-dogs"').length - 1, 1, "links to the live page once");
assert.ok(page.includes('<a href="policies.html">Shipping, refunds and privacy</a>'), "policies link");
for (const a of ["https://www.petmd.com/dog/general-health/does-my-dog-need-dog-stairs-dog-ramp", "https://www.petmd.com/dog/breeds/dachshund"])
  assert.ok(page.includes(`<a href="${a}">`) && live.includes(`<a href="${a}">`), "cites " + a);

// The live page's contact block: who runs the shop, beside the pay buttons, and the footer's address.
for (const s of ["Up Again is a small shop run by one person, Liron, trading as Wavebreak8.",
  "Hadudaim 26, Yokneam Hatzafon 2062625, Israel", '<a href="tel:+972584016667">+972 58 401 6667</a>',
  '<a href="mailto:hello@upagaindogs.com">hello@upagaindogs.com</a>'])
  assert.ok(page.includes(s) && live.includes(s), "contact block: " + s);

// No dash, and no rating, review score or star of any kind (the ratings shown elsewhere are another store's).
assert.ok(!/[\u2013\u2014]|&[mn]dash;|&#821[12];|&#x201[34];/i.test(page), "no em dash or en dash");
assert.ok(!/ratingValue|aggregateRating|"review"/.test(page), "no rating or review data");
assert.ok(!/[\u2605\u2606\u2B50]|&#9733;|&#9734;|&#x260[56];|&starf?;/i.test(page), "no star characters");
assert.ok(!/amazon/i.test(page), "no borrowed reviews");

// The counting and checkout part of the script, run against a pretend browser and a pretend PayPal.
const script = page.slice(page.lastIndexOf("<script>") + 8, page.lastIndexOf("</script>"));
const part = script.slice(script.indexOf("const SRC ="));
assert.ok(script.includes("const SRC =") && part.includes("paypal.Buttons("), "the script has its count and checkout part");
const tick = () => new Promise(r => setTimeout(r, 0));

async function run(search, { webdriver = false, beaconThrows = false, pickThrows = false } = {}) {
  const log = [], el = () => ({ hidden: true, classList: { toggle() {} } });
  const els = {}, added = [];
  let config;
  const ctx = {
    URLSearchParams,
    location: { protocol: "https:", search, href: "" },
    navigator: { webdriver, sendBeacon: url => { if (beaconThrows) throw new Error("no beacon"); log.push({ beacon: url }); return true; } },
    pick: () => { if (pickThrows) throw new Error("no choice"); return { pack: "2", color: "beige" }; },
    document: { getElementById: id => (els[id] ||= el()), createElement: () => ({}), head: { appendChild: s => added.push(s) } },
    fetch: async (url, init) => {
      const body = init && init.body ? JSON.parse(init.body) : null;
      log.push({ fetch: url, body });
      const answer = url === "/pay" ? { client: "cid" } : url.endsWith("do=create") ? { id: "ORDER123" } : { ok: true, pack: "2" };
      return { json: async () => answer };
    },
    paypal: { Buttons: c => { config = c; return { render: async () => {} }; } },
  };
  vm.runInNewContext(part + "\n;this.SRC = SRC;", ctx);
  for (let i = 0; i < 5 && !added.length; i++) await tick();
  assert.equal(added.length, 1, "the PayPal script is added once /pay gives a client id");
  added[0].onload();
  return { ctx, log, config };
}
const beacons = log => log.filter(x => x.beacon).map(x => x.beacon);
const payBodies = log => log.filter(x => x.fetch && x.body).map(x => x.body);

for (const [search, tag] of [["", "sp"], ["?src=test", "test"], ["?src=TEST", "test"], ["?src=ig", "sp"], ["?src=sp", "sp"], ["?src=d012", "sp"]]) {
  const { ctx, log, config } = await run(search);
  assert.equal(ctx.SRC, tag, `src for "${search}"`);
  assert.deepEqual(beacons(log), [`/count?e=visit&src=${tag}`], "the visit is counted with its tag");

  await config.createOrder();
  const approveAt = log.length;
  await config.onApprove({ orderID: "ORDER123" }, { restart() {} });
  assert.equal(log[approveAt].beacon, `/count?e=approve&p=2&src=${tag}`, "approve is counted first, before the capture");
  assert.equal(log[approveAt + 1].fetch, "/pay?do=capture", "then the capture");
  assert.equal(ctx.location.href, "thanks.html?p=2", "a paid order goes to the thanks page");
  config.onCancel({ orderID: "ORDER123" });
  config.onError(new Error("x"));

  assert.deepEqual(beacons(log), [`/count?e=visit&src=${tag}`, `/count?e=approve&p=2&src=${tag}`,
    `/count?e=cancel&p=2&src=${tag}`, `/count?e=error&p=2&src=${tag}`], "visit, approve, cancel and error, each with its tag");
  for (const b of beacons(log)) assert.ok(!/ORDER|id=|orderID/i.test(b), "no order id or identifier in a count: " + b);
  assert.deepEqual(payBodies(log).map(b => b.src), [tag, tag], "pay create and capture carry the tag");
  assert.deepEqual(payBodies(log)[0], { pack: "2", color: "beige", src: tag }, "create sends the choice and the tag, nothing else");
}

// A count that fails never holds up or breaks a payment.
for (const opts of [{ beaconThrows: true }, { pickThrows: true }]) {
  const { ctx, log, config } = await run("", opts);
  await config.onApprove({ orderID: "ORDER123" }, { restart() {} });
  assert.ok(log.some(x => x.fetch === "/pay?do=capture"), "capture still runs: " + JSON.stringify(opts));
  assert.equal(ctx.location.href, "thanks.html?p=2");
  config.onCancel();
  config.onError(new Error("x"));
}

// A browser run by a program counts nothing, as on the live page.
{
  const { log, config } = await run("?src=test", { webdriver: true });
  await config.onApprove({ orderID: "ORDER123" }, { restart() {} });
  config.onCancel();
  config.onError(new Error("x"));
  assert.deepEqual(beacons(log), [], "no count from navigator.webdriver");
}

console.log("search page: ok");
