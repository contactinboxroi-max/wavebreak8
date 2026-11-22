"""Build a new look of the mask page as a DRAFT, from the live page's own code.

    python cloudflare/pages/drafts/build_look.py lodge

Reads cloudflare/pages/drafts/base/index.html (the page before any look: its checkout, counters, picture viewer and the
"7 reasons" story are not touched) and writes cloudflare/pages/drafts/<look>/index.html with the look's colours,
letters, top strip, logo line, first picture and a row of real buyers. The product tiles are not touched. Every replaced piece must be
found exactly once, or the build stops: a silent miss would ship half a look.
The draft carries <base href="../../public/masks/"> so its pictures and links resolve in a preview
(python -m http.server from cloudflare/pages). To publish on the owner's yes: add --publish (it writes the live file), then deploy.
Owner, 2026-11-22: "start with 1 Lodge then move on to 2 Loud then 3 Clinic" (docs/owner-decisions.md).
"""
import io
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
LIVE = HERE / "base" / "index.html"   # the page before any look (saved 2026-11-22, when the Lodge went live); a change to the checkout or the story goes here AND to the live file

REGULARS = [  # face value, nickname, the page's own name for the face, the tag on the photo
    ("grin", "Earl", "Toothless grin", "Real buyer"),
    ("moustache", "Walt", "Big white moustache", "Real buyer"),
    ("cigarette", "Hank", "Cigarette", "Real buyer of this face"),
    ("laughing", "Gus", "Laughing grandpa", "Real buyer"),
    ("stern", "Frank", "Stern moustache", "Real buyer of this face"),
]

LOOKS = {
    "lodge": {
        "fonts": "family=Alfa+Slab+One&family=Work+Sans:wght@400;600;800",
        "vars": "--paper:#F3E9D2; --card:#FFFDF6; --deep:#24352B; --red:#C4551F; --ink:#24352B; --soft:#6A6455; --line:#DCCFAE; --star:#C4551F;",
        "body_font": '"Work Sans", Arial, Helvetica, sans-serif',
        "head_font": '"Alfa Slab One", Georgia, serif',
        "strip": "Free US shipping &middot; Arrives in 7 to 19 days &middot; 30 day full refund",
        "tagline": "Grumpy since this morning",
        "kicker": "&ldquo;Back in my day, we walked up the mountain.&rdquo;",
        "regulars_title": "Meet The Regulars",
        "regulars_line": "Five faces. All of them have seen things. These are buyers' own photos, not ours.",
        "extra_css": """
  .shipbar { background: var(--deep); color: var(--paper); font-weight: 600; letter-spacing: .6px; }
  .mast { font-family: "Alfa Slab One", Georgia, serif; text-transform: none; letter-spacing: .3px; font-size: 24px; padding: 14px 0 10px; border-bottom: 5px solid var(--red); }
  .mast small { display: block; font: 800 10.5px "Work Sans", Arial, sans-serif; letter-spacing: 3px; text-transform: uppercase; color: var(--red); margin-top: 2px; }
  .gal, .galwrap { background: var(--paper); }
  .gal img { border-radius: 10px; }
  h1 { letter-spacing: .2px; }
  .kick { font: italic 600 15px "Work Sans", Arial, sans-serif; color: var(--red); margin: 18px 0 0; }
  .buy, .stick .get { border-radius: 8px; border-bottom: 4px solid #8E3A12; letter-spacing: 1px; }
  .opt { border-width: 2px; border-radius: 10px; }
  .opt.on { background: #FFF6DD; }
  .top .shot img { border-radius: 10px; }
  .know { border-color: var(--deep); }
  blockquote { border-left: 4px solid var(--red); }
  .stat { color: var(--red); font-family: "Alfa Slab One", Georgia, serif; }
  .next li::before { background: var(--red); }
""",
    },
}

SHARED_CSS = """
  /* THE REGULARS: one real buyer's photo for each face (owner "find a real buyer image", "use all three", 2026-11-22). */
  .regs { display: flex; gap: 10px; overflow-x: auto; scroll-snap-type: x mandatory; scroll-padding: 0 22px; margin: 0 -22px; padding: 4px 22px 12px; scrollbar-width: none; }
  .regs::-webkit-scrollbar { display: none; }
  .regs figure { flex: 0 0 44%; margin: 0; scroll-snap-align: start; text-align: center; }
  .regs span { position: relative; display: block; }
  .regs img { width: 100%; aspect-ratio: 3 / 4; object-fit: cover; display: block; border-radius: 10px; border: 3px solid var(--deep); }
  .regs em { position: absolute; left: 8px; bottom: 8px; background: rgba(17,17,17,.75); color: #fff; font: 600 11px Arial, sans-serif; font-style: normal; padding: 2px 7px; border-radius: 3px; }
  .regs b { display: block; font-size: 19px; margin-top: 8px; }
  .regs i { font-style: normal; font-size: 13.5px; color: var(--soft); }
"""


# THE REGULARS MOVE ON THEIR OWN (owner, 2026-11-22: "I want these to move circularily so it shows each of them").
REGS_JS = """    <script>
    // The row glides without stopping, one buyer's width every 3.5 seconds, round and round. The five are copied once
    // behind themselves; past the fifth the row steps back by exactly five places, which looks the same, so the loop
    // has no visible end. The first version (one step every 2.5 seconds, 5 seconds of rest after any touch, click or
    // wheel turn over the row) read as standing still (owner, the same day: "don't carouselle by themselves"), and
    // its smooth step relied on the browser's own scrolling, which snap points can cancel. This one moves the row
    // itself, a little each frame, with the snap points off. It waits only while a finger is on the row and 1.5
    // seconds after, or after a sideways swipe on a trackpad; it rests off screen; it never starts for a visitor
    // whose device asks for less motion. Without JavaScript the row is swiped by hand, as before.
    (() => {
      const row = document.querySelector(".regs"), n = row.children.length;
      if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      [...row.children].forEach(f => { const c = f.cloneNode(true); c.setAttribute("aria-hidden", "true"); row.appendChild(c); });
      row.style.scrollSnapType = "none";
      let seen = true, down = false, wait = 0, last = 0, x = 0;
      if ("IntersectionObserver" in window) new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; }).observe(row);
      const lift = () => { down = false; wait = performance.now() + 1500; };
      row.addEventListener("touchstart", () => { down = true; }, { passive: true });
      row.addEventListener("touchend", lift);
      row.addEventListener("touchcancel", lift);
      row.addEventListener("wheel", e => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) wait = performance.now() + 1500; }, { passive: true });
      const tick = t => {
        requestAnimationFrame(tick);
        const dt = Math.min(t - last, 1000);   // by the clock, not by the frame: a slow screen moves in bigger steps, at the same speed
        last = t;
        if (!seen || down || t < wait) { x = row.scrollLeft; return; }
        const s = row.children[1].offsetLeft - row.children[0].offsetLeft;
        x += dt * s / 3500;
        if (x >= s * n) x -= s * n;
        row.scrollLeft = x;
      };
      requestAnimationFrame(tick);
    })();
    </script>
"""


def once(text, old, new):
    if text.count(old) != 1:
        sys.exit(f"build_look: expected exactly one of {old[:70]!r}, found {text.count(old)}")
    return text.replace(old, new)


def build(name):
    L = LOOKS[name]
    t = io.open(LIVE, encoding="utf-8").read()
    t = once(t, '<meta name="viewport" content="width=device-width, initial-scale=1">',
             '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
             f'<!-- DRAFT of the look "{name}", built by drafts/build_look.py. Not published. -->\n'
             '<base href="../../public/masks/">\n<meta name="robots" content="noindex">\n'
             '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
             '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             f'<link href="https://fonts.googleapis.com/css2?{L["fonts"]}&display=swap" rel="stylesheet">')
    t = once(t, "  :root { --paper:#FBF9F5; --card:#FFFFFF; --deep:#22262B; --red:#C8102E; --ink:#1C2430; --soft:#6B7280; --line:#E8E2D6; --star:#D9A514; }",
             "  :root { " + L["vars"] + " }")
    t = once(t, "body { font-family: Arial, Helvetica, sans-serif;", "body { font-family: " + L["body_font"] + ";")
    t = once(t, 'h1, h2, .num, .stat { font-family: Georgia, "Times New Roman", serif; color: #111; font-weight: normal; }',
             "h1, h2, .regs b { font-family: " + L["head_font"] + "; color: var(--deep); font-weight: normal; }\n"
             '  .num, .stat { font-family: Georgia, "Times New Roman", serif; color: var(--deep); font-weight: normal; }')
    t = once(t, "</style>\n</head>", SHARED_CSS + L["extra_css"] + "</style>\n</head>")
    t = once(t, '<p class="shipbar">Free US shipping on every order &middot; 30 day full refund</p>',
             f'<p class="shipbar">{L["strip"]}</p>')
    t = once(t, 'Old Man Winter <span style="color:var(--red)">Co.</span></a>',
             f'Old Man Winter Co.<small>{L["tagline"]}</small></a>')
    # the first picture: the campaign photo (AI-made, labelled), in place of the chairlift selfie
    t = once(t, '<figure><img src="img/chair-laugh.jpg" alt="A man in the grumpy old man moustache face mask and black goggles on a chairlift, staring into the camera, the two friends beside him laughing out loud and pointing at him"><figcaption>AI-made picture</figcaption></figure>',
             '<figure><img src="img/lift.jpg" alt="Three skiers sitting stiff on a chairlift like a family portrait, each in a different old man face mask with ski goggles over the eye opening"><figcaption>AI-made picture</figcaption></figure>')
    t = once(t, "    <h1>One for you. Two for your crew.</h1>",
             f'    <p class="kick">{L["kicker"]}</p>\n    <h1>One for you. Two for your crew.</h1>')
    # the product tiles stay the live page's own studio pictures, untouched (owner, 2026-11-22: "I never asked for
    # that to be swapped"). Only the campaign photo opens the page for every visitor; the buyers' photos come second.
    t = once(t, 'if (!AD) document.getElementById("gal").prepend(document.getElementById("fig-buyers"));', '')
    figs = "\n".join(
        f'      <figure><span><img loading="lazy" src="img/buyer-{v}.jpg" alt="A real buyer wearing the {face.lower()} face mask, their own photo"><em>{tag}</em></span><b>{nick}</b><i>{face}</i></figure>'
        for v, nick, face, tag in REGULARS)
    t = once(t, '  <h2 class="story">7 Reasons',
             f'  <section id="regulars">\n    <h2>{L["regulars_title"]}</h2>\n    <p>{L["regulars_line"]}</p>\n    <div class="regs">\n{figs}\n    </div>\n' + REGS_JS +
             '    <p class="fine">Hank and Frank are buyers of the same printed face from another seller. The other three bought from our supplier.</p>\n  </section>\n\n'
             '  <h2 class="story">7 Reasons')
    out = HERE / name / "index.html"
    out.parent.mkdir(exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(t)
    print("wrote", out)


def publish(name):
    """Write the built look over the live file, without the draft's three head lines. Deploying is a separate step."""
    t = io.open(HERE / name / "index.html", encoding="utf-8").read()
    for line in (f'<!-- DRAFT of the look "{name}", built by drafts/build_look.py. Not published. -->\n',
                 '<base href="../../public/masks/">\n', '<meta name="robots" content="noindex">\n'):
        t = once(t, line, "")
    t = once(t, '<meta name="viewport" content="width=device-width, initial-scale=1">\n',
             '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
             f'<!-- THE LOOK "{name}", live. Built by cloudflare/pages/drafts/build_look.py from drafts/base/index.html;\n'
             '     change those, not only this file. -->\n')
    live = HERE.parent / "public" / "masks" / "index.html"
    io.open(live, "w", encoding="utf-8", newline="\n").write(t)
    print("wrote", live)


if __name__ == "__main__":
    look = sys.argv[1] if len(sys.argv) > 1 else "lodge"
    build(look)
    if "--publish" in sys.argv:      # only on the owner's yes for that look
        publish(look)
