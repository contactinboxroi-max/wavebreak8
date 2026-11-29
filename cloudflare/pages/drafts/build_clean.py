"""Build the CLEAN look of the mask page as a draft (owner, 2026-11-29: "cleaner, clearer, simpler, more focused,
easier, more trustworthy, professional, warmer ... human, not AI sloppy, based on real successful brands").

    python cloudflare/pages/drafts/build_clean.py            writes drafts/clean/index.html (a preview, nothing live)
    python cloudflare/pages/drafts/build_clean.py --publish  writes the live file public/masks/index.html (then deploy)

What it is: a new, short page around the SAME checkout. The page's script (packs, prices, PayPal's buttons, the
counters, the picture viewer) is taken from the live file as it stands, so the buying path is the one already
tested; only the words and the look around it are new. Read first hand that day at phone size (Goodr, BigFooties,
BlackStrap, Pit Viper, Liquid Death product pages): one big real photo, the product's name, the stars, the price, one
button, then a few short sections. So: real buyers' photos only (no AI-made picture, no film), the product's plain
name as the headline, three plain promises under the button, the buyers' words, the honest "good to know", four
questions, who we are. About a third of the old page's length.
Every replaced piece of the script must be found exactly once, or the build stops.
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
LIVE = HERE.parent / "public" / "masks" / "index.html"
src = LIVE.read_text(encoding="utf-8")


def once(s, a, b):
    assert s.count(a) == 1, (s.count(a), a[:80])
    return s.replace(a, b)


# The pieces kept as they are: the viewer's styles, the viewer's dialog, the main script.
ZOOM_END = "  #zoom [hidden] { display: none; }\n"
zoom_css = src[src.index("  .gal img, img.frame { cursor: zoom-in; }"):src.index(ZOOM_END) + len(ZOOM_END)]
dialog = src[src.index('<dialog id="zoom"'):src.index("</dialog>") + len("</dialog>")]
script = src[src.rindex("<script>"):src.rindex("</script>") + len("</script>")]


def patch(s, old, new):
    """Change one piece of the script, once: a rebuild from a live file that already has it changes nothing."""
    if new in s:
        return s
    return once(s, old, new)


# No film on this page: the film loader must not look for one.
script = patch(script, '  if ("IntersectionObserver" in window) new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { load(); o.disconnect(); } }, { rootMargin: "400px" }).observe(v);\n  else load();',
               '  if (!v) {}\n  else if ("IntersectionObserver" in window) new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { load(); o.disconnect(); } }, { rootMargin: "400px" }).observe(v);\n  else load();')
# No countdown: the Christmas date is said plainly (owner: "not pushy").
script = patch(script, 'else document.querySelector(".xmas").textContent = left === 0 ? "Last day to order for Christmas"\n  : left + (left === 1 ? " day" : " days") + " left to order for Christmas";',
               'else document.querySelector(".xmas").textContent = left === 0 ? "Today is the last day to order for Christmas." : "Order by December 5 for Christmas.";')
# The bar's button lands on the pay buttons themselves, not on the headline above them (owner "yes", 2026-11-29:
# "it's still not easy enough to buy"; PayPal gives this account no Apple Pay or Google Pay, so one scroll less is what there is).
script = patch(script, 'buy2.href = location.href.split("#")[0] + "#offer";       // the bar now brings the buyer back up to the buttons',
               'buy2.href = location.href.split("#")[0] + "#total";       // the bar brings the buyer straight to the pay buttons')
# FAULT, found 2026-11-29 while testing the line above (live since PayPal's buttons went on the page, 2026-11-17): every
# change of pack put the pack's OLD PayPal link back on the bar's button, so a buyer who switched pack and then tapped the
# bar left the page for PayPal's "Log in" screen. With PayPal's buttons drawn, the bar's button now always stays on the page.
script = patch(script, '  buy.href = buy2.href = p.href;',
               '  buy.href = p.href;\n  buy2.href = document.getElementById("pay").hidden ? p.href : location.href.split("#")[0] + "#total";')

CSS = """
  :root { --paper:#FAF7F0; --card:#FFFFFF; --deep:#24352B; --red:#C4551F; --ink:#1F2A24; --soft:#6B6A60; --line:#E6DFCF; --star:#C4551F; }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  body { font-family: "Work Sans", Arial, Helvetica, sans-serif; margin: 0; color: var(--ink); line-height: 1.6; font-size: 16.5px; background: var(--paper); padding-bottom: 84px; -webkit-font-smoothing: antialiased; }
  .wrap { max-width: 560px; margin: 0 auto; padding: 0 20px; }
  p { margin: 0 0 12px; }
  a { color: var(--deep); }
  .shipbar { background: var(--deep); color: #F3EEDF; text-align: center; font-size: 13.5px; font-weight: 600; letter-spacing: .3px; padding: 8px 12px; margin: 0; }
  .mast { display: block; text-align: center; text-decoration: none; font-family: "Alfa Slab One", Georgia, serif; font-size: 22px; letter-spacing: .3px; color: var(--deep); padding: 16px 0 12px; }
  .mast small { display: block; font: 600 10.5px "Work Sans", Arial, sans-serif; letter-spacing: 2.6px; text-transform: uppercase; color: var(--soft); margin-top: 2px; }

  /* The pictures: real buyers' own photos, one filling the screen's width, the next peeking in. */
  .galwrap { position: relative; max-width: 560px; margin: 0 auto; }
  .gal { display: flex; gap: 10px; overflow-x: auto; scroll-snap-type: x mandatory; padding: 0 20px; scrollbar-width: none; }
  .gal::-webkit-scrollbar { display: none; }
  .gal figure { flex: 0 0 88%; margin: 0; position: relative; scroll-snap-align: center; }
  .gal img { width: 100%; aspect-ratio: 4 / 5; object-fit: cover; display: block; border-radius: 14px; background: #ddd; }
  .gal figcaption { position: absolute; left: 10px; bottom: 10px; background: rgba(255,255,255,.92); color: var(--ink); font-size: 12px; font-weight: 600; line-height: 1.4; padding: 3px 9px; border-radius: 20px; }
  .galn { display: none; }
  .dots { display: flex; justify-content: center; gap: 7px; padding: 12px 0 0; }
  .dots i { width: 7px; height: 7px; border-radius: 50%; background: var(--line); }
  .dots i.on { background: var(--deep); }
  /* ARROWS (owner, 2026-11-29: "make it so that I can scroll the images not in zoomed mode"): with a mouse there was no way
     through the photos but opening the viewer. Shown where a mouse is; a phone swipes as before. The dots can be clicked too. */
  .garr { display: none; position: absolute; top: calc(50% - 34px); width: 42px; height: 42px; border: 0; border-radius: 50%; background: rgba(255,255,255,.95); color: var(--deep); font-size: 26px; line-height: 1; cursor: pointer; box-shadow: 0 1px 6px rgba(0,0,0,.28); }
  @media (hover: hover) and (pointer: fine) { .garr { display: block; } .dots i { cursor: pointer; } }
  .garr[hidden] { display: none; }
  .gprev { left: 30px; } .gnext { right: 30px; }

  h1 { font-family: "Alfa Slab One", Georgia, serif; font-weight: normal; color: var(--deep); font-size: clamp(27px, 7.4vw, 34px); line-height: 1.15; margin: 22px 0 8px; text-wrap: balance; }
  h2 { font-size: 21px; font-weight: 800; line-height: 1.25; color: var(--deep); margin: 0 0 12px; }
  .lede { font-size: 16.5px; margin: 0 0 10px; }
  .meta { font-size: 14px; color: var(--soft); margin: 0 0 4px; }
  .meta .st { color: var(--star); letter-spacing: 2px; }
  details.fine { margin: 0 0 4px; }
  details.fine summary { cursor: pointer; text-decoration: underline; font-size: 13px; }
  .fine { font-size: 13.5px; color: var(--soft); margin: 10px 0 0; }
  .fine b { color: var(--ink); }
  .sale { text-align: center; font-size: 14px; font-weight: 600; color: var(--deep); margin: 16px 0 0; }

  /* The choice */
  section.top { padding: 0; }
  .packs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 14px 0 10px; }
  .opt { position: relative; display: block; text-align: center; padding: 12px 4px 10px; border: 1.5px solid var(--line); border-radius: 12px; background: var(--card); cursor: pointer; line-height: 1.3; }
  .opt.on { border-color: var(--deep); box-shadow: inset 0 0 0 1px var(--deep); }
  .opt input { position: absolute; opacity: 0; width: 1px; height: 1px; }
  .opt:focus-within { outline: 2px solid var(--deep); outline-offset: 2px; }
  .opt b { display: block; font-size: 15.5px; font-weight: 800; color: var(--deep); }
  .opt span { font-size: 16px; color: var(--ink); }
  .opt s { display: block; font-size: 13px; color: var(--soft); }
  .opt small { display: block; font-size: 12px; color: var(--soft); margin-top: 2px; }
  .top .shot { position: relative; height: 220px; display: flex; align-items: center; align-content: center; justify-content: center; gap: 6px; margin: 0 0 6px; }
  .top .shot.n3 { height: auto; }
  .top .shot.n5 { flex-wrap: wrap; padding: 0 max(0px, calc((100% - 333px) / 2)); }
  .top .shot.n5 button { flex: 0 0 calc((100% - 12px) / 3); max-width: 107px; }
  .top .shot button { flex: 0 1 220px; min-width: 0; padding: 0; border: 0; background: none; cursor: zoom-in; }
  .top .shot img { width: 100%; aspect-ratio: 1 / 1; height: auto; display: block; border-radius: 10px; }
  .shot .zm { position: absolute; right: 0; bottom: 0; display: flex; align-items: center; gap: 5px; background: rgba(255,255,255,.92); color: var(--ink); font: 600 12px/1 "Work Sans", Arial, sans-serif; padding: 5px 9px; border-radius: 20px; pointer-events: none; }
  .pickrow { display: flex; align-items: center; justify-content: center; gap: 10px; min-height: 48px; margin: 0 0 10px; }
  .what { font-size: 14.5px; color: var(--soft); text-align: center; margin: 0; line-height: 1.3; }
  #face { font-size: 16px; padding: 11px 10px; border: 1.5px solid var(--line); border-radius: 10px; background: #fff; color: var(--ink); flex: 1 1 auto; min-width: 0; }
  .total { text-align: center; font-size: 16.5px; font-weight: 800; color: var(--deep); margin: 0 0 10px; }
  #pay { min-height: 110px; }
  #total { scroll-margin-top: 14px; }   /* the bar's button lands here: the total, then PayPal's buttons */
  .buy, .stick .get { display: block; background: var(--red); color: #fff; border-radius: 12px; padding: 17px 10px; font-size: 15px; font-weight: 800; letter-spacing: .8px; text-align: center; text-decoration: none; }
  .buy[hidden] { display: none; }
  .payerr { color: var(--red); font-weight: 600; }
  .next { display: none; }

  /* Three plain promises under the button */
  .assure { list-style: none; margin: 18px 0 0; padding: 0; background: var(--card); border: 1px solid var(--line); border-radius: 14px; }
  .assure li { display: flex; gap: 12px; align-items: flex-start; padding: 13px 14px; font-size: 15px; line-height: 1.45; }
  .assure li + li { border-top: 1px solid var(--line); }
  .assure svg { flex: 0 0 22px; width: 22px; height: 22px; margin-top: 1px; stroke: var(--deep); fill: none; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
  .assure b { color: var(--deep); }

  section { padding: 44px 0 0; }
  .kit { list-style: none; margin: 0; padding: 0; }
  .kit li { padding: 0 0 10px 26px; position: relative; font-size: 15.5px; }
  .kit li::before { content: ""; position: absolute; left: 4px; top: 9px; width: 8px; height: 8px; border-radius: 50%; background: var(--red); }
  .kit b { color: var(--deep); }

  .regs { display: flex; gap: 10px; overflow-x: auto; scroll-snap-type: x mandatory; scroll-padding: 0 20px; margin: 0 -20px; padding: 2px 20px 8px; scrollbar-width: none; }
  .regs::-webkit-scrollbar { display: none; }
  .regs figure { flex: 0 0 42%; margin: 0; scroll-snap-align: start; text-align: center; }
  .regs span { position: relative; display: block; }
  .regs img { width: 100%; aspect-ratio: 3 / 4; object-fit: cover; display: block; border-radius: 12px; }
  .regs em { display: none; }
  .regs b { display: block; font-family: "Alfa Slab One", Georgia, serif; font-weight: normal; font-size: 18px; color: var(--deep); margin-top: 8px; }
  .regs i { font-style: normal; font-size: 13.5px; color: var(--soft); }

  .said { margin: 0; padding: 16px; background: var(--card); border: 1px solid var(--line); border-radius: 14px; font-size: 16px; }
  .said + .said { margin-top: 10px; }
  .said small { display: block; font-size: 13px; color: var(--soft); margin-top: 6px; }
  .know p { font-size: 15px; }
  .know p b { color: var(--deep); }

  .faqs { border-top: 1px solid var(--line); }
  .faq { border-bottom: 1px solid var(--line); }
  .faq summary { cursor: pointer; list-style: none; padding: 14px 28px 14px 0; position: relative; font-size: 15.5px; font-weight: 600; color: var(--ink); }
  .faq summary::-webkit-details-marker { display: none; }
  .faq summary::after { content: "+"; position: absolute; right: 4px; top: 11px; font-size: 20px; font-weight: normal; color: var(--soft); }
  .faq[open] summary::after { content: "\\2212"; }
  .faq p { font-size: 14.5px; color: var(--soft); margin: 0 0 14px; }
  .faq p b { color: var(--ink); }

  .us { margin-top: 44px; padding: 20px 18px; background: var(--card); border: 1px solid var(--line); border-radius: 14px; }
  .us p { font-size: 15px; margin: 0 0 8px; }
  .us p:last-child { margin: 0; }
  .up { text-align: center; margin: 28px 0 0; font-size: 15px; }
  footer { text-align: center; padding: 34px 16px 26px; color: var(--soft); font-size: 13.5px; }

  .stick { position: fixed; left: 0; right: 0; bottom: 0; background: rgba(255,255,255,.97); border-top: 1px solid var(--line); padding: 10px 16px; display: flex; align-items: center; justify-content: center; gap: 16px; z-index: 5; }
  .stick[hidden] { display: none; }
  .stick .p { font-size: 14px; line-height: 1.25; color: var(--ink); text-decoration: none; }
  .stick .p b { display: block; font-size: 16px; color: var(--deep); }
  .stick .p u { color: var(--soft); }
  .stick .get { padding: 13px 18px; font-size: 14px; white-space: nowrap; flex: 0 0 auto; }

  /* The picture viewer, as on the page before */
"""

ICON = {
    "truck": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 6h11v10H2zM13 9h4l4 4v3h-8z"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>',
    "smile": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M8 14c1 1.6 2.4 2.4 4 2.4s3-.8 4-2.4M9 9.5h.01M15 9.5h.01"/></svg>',
    "gift": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h18v4H3zM5 13h14v8H5zM12 9v12M12 9c-1.5-3.5-6-3.5-5 0M12 9c1.5-3.5 6-3.5 5 0"/></svg>',
}

BODY = f"""
<p class="shipbar">Free US shipping &middot; 30 day refund</p>
<a class="mast" href="./">Old Man Winter Co.<small>Grumpy since this morning</small></a>

<!-- Real buyers' own photos only. The first is the one a visitor meets: one man, one mask, his own wall behind him. -->
<div class="galwrap">
<div class="gal" id="gal">
  <figure id="fig-buyers"><img src="img/real-earl.jpg" alt="A buyer's own photo: a man in a grey sweater wearing the toothless grin old man face mask with his sunglasses over the eye opening"><figcaption>A buyer&rsquo;s own photo</figcaption></figure>
  <figure><img loading="lazy" src="img/real-walt.jpg" alt="A buyer's own photo: a man in his kitchen wearing the big white moustache old man face mask with round sunglasses over the eye opening"><figcaption>A buyer&rsquo;s own photo</figcaption></figure>
  <figure><img loading="lazy" src="img/real-goggles.jpg" alt="A buyer's own photo: a man wearing the toothless grin old man face mask with mirrored ski goggles over the eye opening"><figcaption>A buyer&rsquo;s own photo</figcaption></figure>
  <figure><img loading="lazy" src="img/buyers.jpg" alt="Four buyers' own photos, three of them outdoors, each wearing an old man face mask with sunglasses, goggles or a helmet visor over the eye opening"><figcaption>Buyers&rsquo; own photos</figcaption></figure>
</div>
<button class="garr gprev" aria-label="Previous photo" hidden>&lsaquo;</button><button class="garr gnext" aria-label="Next photo">&rsaquo;</button>
<span class="galn" id="galn"></span>
<div class="dots" id="dots" aria-hidden="true"><i class="on"></i><i></i><i></i><i></i></div>
</div>
<script>
// The arrows and the dots move the strip one photo at a time; the arrow at either end hides.
(() => {{
  const gal = document.getElementById("gal"), figs = [...gal.children], prev = document.querySelector(".gprev"), next = document.querySelector(".gnext");
  const mid = f => f.offsetLeft + f.offsetWidth / 2;
  const at = () => {{ const m = gal.scrollLeft + gal.clientWidth / 2; let n = 0; figs.forEach((f, k) => {{ if (Math.abs(mid(f) - m) < Math.abs(mid(figs[n]) - m)) n = k; }}); return n; }};
  const go = k => {{ k = Math.max(0, Math.min(figs.length - 1, k)); gal.scrollTo({{ left: mid(figs[k]) - gal.clientWidth / 2, behavior: "smooth" }}); }};
  prev.addEventListener("click", () => go(at() - 1));
  next.addEventListener("click", () => go(at() + 1));
  [...document.getElementById("dots").children].forEach((d, k) => d.addEventListener("click", () => go(k)));
  const sync = () => {{ const n = at(); prev.hidden = n === 0; next.hidden = n === figs.length - 1; }};
  gal.addEventListener("scroll", sync, {{ passive: true }});
  sync();
}})();
</script>

<main class="wrap">
  <section class="top" id="offer">
    <h1>The Grumpy Old Man Ski Mask</h1>
    <p class="lede">A stretchy ski mask with an old man&rsquo;s face printed on it. Pull it on, say nothing, and wait for your friends to notice.</p>
    <p class="meta"><span class="st">&#9733;&#9733;&#9733;&#9733;&#9733;</span> 4.6 from 259 buyer ratings</p>
    <details class="fine"><summary>About the ratings</summary><p class="fine">They are the ratings of this same mask, in all its faces, at our supplier (4.6 from 259, read November 15, 2026). Of its newest 200, 183 were 5 stars. Most were written in Russian. Our own shop has 19 positive eBay ratings of 21, under the name wavebreak8.</p></details>

    <p class="sale" id="sale" hidden>Black Friday: 20% off the 3 pack. Ends Monday, November 30.</p>
    <div class="packs">
      <label class="opt on"><input type="radio" name="pack" value="1" checked><b>One Mask</b><span>$18.00</span></label>
      <label class="opt"><input type="radio" name="pack" value="3"><b>3 Pack</b><span>$39.99</span><small id="each3">$13.33 a mask</small></label>
      <label class="opt"><input type="radio" name="pack" value="5"><b>Crew Kit</b><span>$39.99</span><small id="each5">5 masks, $8.00 each</small></label>
    </div>
    <div class="shot" id="shot"><button aria-label="Big white moustache, open large"><img src="img/thumb-moustache.jpg" alt="Big white moustache face mask"></button><span class="zm" aria-hidden="true"><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round"><circle cx="10" cy="10" r="7"/><path d="M21 21l-5.5-5.5M10 7v6M7 10h6"/></svg>Zoom</span></div>
    <div class="pickrow">
    <p class="what" id="what">You pick the face</p>
    <select id="face" aria-label="Pick the face">
      <option value="moustache">Big white moustache</option>
      <option value="grin">Toothless grin</option>
      <option value="cigarette">Cigarette</option>
      <option value="laughing">Laughing grandpa</option>
      <option value="stern">Stern moustache</option>
    </select>
    </div>
    <p class="total" id="total" hidden></p>
    <div id="pay" hidden></div>
    <p class="fine payerr" id="payerr" hidden>The payment did not go through. Please try again, or write to us at hugi.liron@gmail.com.</p>
    <a class="buy" id="buy" data-g="masks-1" href="https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&amp;hosted_button_id=9YRMH7HP5P8EW&amp;on0=Face&amp;os0=Big%20white%20moustache">GET ONE MASK, $18.00 &rarr;</a>
    <ol class="next" id="next"><li>Tap the button</li><li>Pay with PayPal or a card</li><li>It comes to your door</li></ol>
    <p class="fine" id="nopp"><b>No PayPal account needed.</b> On the next screen, tap &ldquo;Pay with Debit or Credit Card&rdquo;.</p>
    <p class="fine" id="payname">At checkout you will see our shop&rsquo;s name, Wavebreak8. Old Man Winter Co. is its brand.</p>

    <ul class="assure">
      <li>{ICON["truck"]}<span><b>Free US shipping.</b> It arrives in 7 to 19 days.</span></li>
      <li>{ICON["smile"]}<span><b>Nobody laughs? It&rsquo;s free.</b> Write to us within 30 days of delivery for a full refund, and keep the masks.</span></li>
      <li class="xmas-promise">{ICON["gift"]}<span><b class="xmas">Order by December 5 for Christmas.</b> If it arrives after December 24, you get a full refund and keep the masks.</span></li>
    </ul>
    <span id="here" hidden></span>
  </section>

  <section>
    <h2>What comes in the Crew Kit</h2>
    <ul class="kit">
      <li><b>All five faces, one of each:</b> Earl, Walt, Hank, Gus and Frank.</li>
      <li><b>Four free printables</b>, with every order: a party game (30 Old Man Dares, photo signs and a Certificate of Grumpiness), a guide to winning the gift swap, a gift card to wrap, and a name card for each face.</li>
    </ul>
    <p class="fine">One Mask and the 3 Pack get the same printables. The 3 Pack is Earl, Walt and Hank.</p>
  </section>

  <section id="regulars">
    <h2>Meet the regulars</h2>
    <p>Five faces. These are buyers&rsquo; own photos, not ours.</p>
    <div class="regs">
      <figure><span><img loading="lazy" src="img/buyer-grin.jpg" alt="A real buyer wearing the toothless grin face mask, their own photo"><em>Real buyer</em></span><b>Earl</b><i>Toothless grin</i></figure>
      <figure><span><img loading="lazy" src="img/buyer-moustache.jpg" alt="A real buyer wearing the big white moustache face mask, their own photo"><em>Real buyer</em></span><b>Walt</b><i>Big white moustache</i></figure>
      <figure><span><img loading="lazy" src="img/buyer-cigarette.jpg" alt="A real buyer wearing the cigarette face mask, their own photo"><em>Real buyer of this face</em></span><b>Hank</b><i>Cigarette</i></figure>
      <figure><span><img loading="lazy" src="img/buyer-laughing.jpg" alt="A real buyer wearing the laughing grandpa face mask, their own photo"><em>Real buyer</em></span><b>Gus</b><i>Laughing grandpa</i></figure>
      <figure><span><img loading="lazy" src="img/buyer-stern.jpg" alt="A real buyer wearing the stern moustache face mask, their own photo"><em>Real buyer of this face</em></span><b>Frank</b><i>Stern moustache</i></figure>
    </div>
    <p class="fine">Hank and Frank are buyers of the same printed face from another seller. The other three bought from our supplier.</p>
  </section>

  <section>
    <h2>What buyers wrote</h2>
    <p class="said">&ldquo;Brilliant fun product, good quality.&rdquo;<small>A buyer of this mask, UK, October 2026</small></p>
    <p class="said">&ldquo;The mask is awesome, very detailed, I thought it would be much worse.&rdquo;<small>A buyer of this mask, Russia, October 2026 (translated)</small></p>
    <p class="said">&ldquo;I bought some different balaclavas for fun for my friends so we could snowboard together&rdquo;<small>A buyer of this mask, Russia, November 2026 (translated)</small></p>
  </section>

  <section class="know" id="know">
    <h2>Good to know before you buy</h2>
    <p>17 of the newest 200 ratings were under 5 stars. Here is why.</p>
    <p><b>The fit.</b> 6 buyers found it too big or hard to line up. 5 said it fit well. It is one size, made for a grown head, not a child&rsquo;s.</p>
    <p><b>The print.</b> 3 said it is less bright than the studio pictures. The buyers&rsquo; photos on this page show the real thing.</p>
    <p><b>The rest.</b> 1 found the fabric thick and hard to breathe in. 2 named a smell when new, and one of them said it washed out. 1 US buyer wrote that the parcel did not arrive.</p>
    <p class="fine">In every pack: polyester balaclavas, one size, each with one wide opening for the eyes. The pictures of the faces are studio pictures, and printed colors can vary a little. The cigarette is printed on the fabric. The masks come on their own: no goggles, hat, helmet or jacket.</p>
  </section>

  <section>
    <h2>Giving it as a gift?</h2>
    <p>It suits a white elephant swap or a Secret Santa: One Mask is $18.00, under the common $20 limit. The free gift card says &ldquo;Your old man is on his way&rdquo;, so there is something to wrap even while the parcel travels. <b class="xmas-line">For Christmas, order by December 5.</b></p>
  </section>

  <section>
    <h2>Questions</h2>
    <div class="faqs">
      <details class="faq"><summary>Will it fit me?</summary><p>One size, made for a grown head, not a child&rsquo;s. It stretches to fit most adults.</p></details>
      <details class="faq"><summary>Does it look like the pictures?</summary><p>The small pictures of the faces are studio pictures, and the print on the real mask can be a little less bright. The buyers&rsquo; photos are the real thing.</p></details>
      <details class="faq"><summary>When does it arrive?</summary><p><b>Fastest delivery so far: 7 days.</b> Our last 3 delivered orders arrived 7, 12 and 13 days after purchase. Please allow up to 19 days. Free US shipping.</p></details>
      <details class="faq"><summary>What if I do not like it?</summary><p>If nobody laughs, write to us within 30 days of delivery for a full refund, and keep the masks. For anything else, send it back within 30 days for a full refund, and we cover return shipping.</p></details>
    </div>
  </section>

  <div class="us">
    <h2>Who we are</h2>
    <p>Old Man Winter Co. is a small online shop. We try to be straight with you: buyers&rsquo; own photos, the bad reviews beside the good ones, and your money back if nobody laughs.</p>
    <p>A question before or after you order? Write to <a href="mailto:hugi.liron@gmail.com">hugi.liron@gmail.com</a> and a person answers.</p>
  </div>
  <p class="up"><a class="go" href="#offer">Back to the masks &uarr;</a></p>
</main>

<footer>
  Old Man Winter Co. is a name of the Wavebreak8 shop, a small online shop &middot; <a href="../privacy.html">Privacy and contact</a>
</footer>

<div class="stick" id="stick">
  <a class="p go" href="#offer"><b id="barwhat">One mask $18.00</b><u>packs</u></a>
  <a class="get" id="buy2" href="https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&amp;hosted_button_id=9YRMH7HP5P8EW&amp;on0=Face&amp;os0=Big%20white%20moustache">GET ONE MASK &rarr;</a>
</div>

"""

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<!-- THE LOOK "clean" (owner, 2026-11-29). Built by cloudflare/pages/drafts/build_clean.py: change that file, not only this one.
     Real buyers' photos only, the product's plain name, three promises under the button, short sections.
     Every number and quote is real and was on the page before; the page's record is product data/own_page_masks.json. -->
BASE<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Alfa+Slab+One&family=Work+Sans:wght@400;600;800&display=swap" rel="stylesheet">
<title>The Grumpy Old Man Ski Mask | Old Man Winter Co.</title>
<meta name="description" content="A full face ski mask printed with a grumpy old man's face. 4.6 from 259 buyer ratings. All five faces $39.99, free US shipping, 30 day full refund.">
<meta property="og:title" content="The Grumpy Old Man Ski Mask">
<meta property="og:description" content="Five old man faces, one of each. The Crew Kit $39.99, free US shipping.">
<meta property="og:image" content="https://oldmanwinterco.pages.dev/masks/img/real-earl.jpg">
<link rel="canonical" href="https://oldmanwinterco.pages.dev/masks/">
<meta property="og:url" content="https://oldmanwinterco.pages.dev/masks/">
<style>"""

publish = "--publish" in sys.argv
page = (HEAD.replace("BASE", "" if publish else '<base href="../../public/masks/">\n') + CSS + zoom_css + "</style>\n</head>\n<body>\n"
        + BODY + dialog + "\n\n" + script + "\n</body>\n</html>\n")
assert chr(8211) not in page and chr(8212) not in page, "a long dash in the page"
out = LIVE if publish else HERE / "clean" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(page, encoding="utf-8", newline="\n")
print("wrote", out, len(page), "characters")
