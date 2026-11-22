"""Build a new look of the mask page as a DRAFT, from the live page's own code.

    python cloudflare/pages/drafts/build_look.py lodge

Reads cloudflare/pages/public/masks/index.html (the live page: its checkout, counters, picture viewer and the
"7 reasons" story are not touched) and writes cloudflare/pages/drafts/<look>/index.html with the look's colours,
letters, top strip, logo line, first picture, product tiles and a row of real buyers. Every replaced piece must be
found exactly once, or the build stops: a silent miss would ship half a look.
The draft carries <base href="../../public/masks/"> so its pictures and links resolve in a preview
(python -m http.server from cloudflare/pages). To publish, copy it over the live file and take the <base> line out.
Owner, 2026-11-22: "start with 1 Lodge then move on to 2 Loud then 3 Clinic" (docs/owner-decisions.md).
"""
import io
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
LIVE = HERE.parent / "public" / "masks" / "index.html"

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
        "strip": "Free US shipping &middot; 30 day full refund &middot; No funny business",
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
  .tick { background: #E0B23A; color: var(--deep); font: 400 15px "Alfa Slab One", Georgia, serif; text-align: center; padding: 9px 10px; letter-spacing: .3px; }
  .know { border-color: var(--deep); }
  blockquote { border-left: 4px solid var(--red); }
  .stat { color: var(--red); font-family: "Alfa Slab One", Georgia, serif; }
  .next li::before { background: var(--red); }
""",
    },
}

SHARED_CSS = """
  /* THE REGULARS: one real buyer's photo for each face (owner "find a real buyer image", "use all three", 2026-11-22). */
  .regs { display: flex; gap: 10px; overflow-x: auto; scroll-snap-type: x mandatory; margin: 0 -22px; padding: 4px 22px 12px; scrollbar-width: none; }
  .regs::-webkit-scrollbar { display: none; }
  .regs figure { flex: 0 0 44%; margin: 0; scroll-snap-align: center; text-align: center; }
  .regs span { position: relative; display: block; }
  .regs img { width: 100%; aspect-ratio: 3 / 4; object-fit: cover; display: block; border-radius: 10px; border: 3px solid var(--deep); cursor: zoom-in; }
  .regs em { position: absolute; left: 8px; bottom: 8px; background: rgba(17,17,17,.75); color: #fff; font: 600 11px Arial, sans-serif; font-style: normal; padding: 2px 7px; border-radius: 3px; }
  .regs b { display: block; font-size: 19px; margin-top: 8px; }
  .regs i { font-style: normal; font-size: 13.5px; color: var(--soft); }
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
    # product tiles: the studio pictures with the background and the white inside of the hood taken out
    t = once(t, '<img src="img/thumb-moustache.jpg" alt="Big white moustache face mask">',
             '<img src="img/lthumb-moustache.jpg" alt="Big white moustache face mask">')
    t = once(t, 'src: "img/big-" + v + ".jpg", thumb: "img/thumb-" + v + ".jpg"', 'src: "img/lbig-" + v + ".jpg", thumb: "img/lthumb-" + v + ".jpg"')
    t = once(t, 'im.src = "img/thumb-" + v + ".jpg";', 'im.src = "img/lthumb-" + v + ".jpg";')
    t = once(t, "The pictures of the faces are studio pictures, and printed colors can vary a little.",
             "The pictures of the faces are studio pictures with the background taken out: the dark slot is the eye opening. Printed colors can vary a little.")
    figs = "\n".join(
        f'      <figure><span><img loading="lazy" src="img/buyer-{v}.jpg" alt="A real buyer wearing the {face.lower()} face mask, their own photo"><em>{tag}</em></span><b>{nick}</b><i>{face}</i></figure>'
        for v, nick, face, tag in REGULARS)
    t = once(t, '  <h2 class="story">7 Reasons',
             f'  <p class="tick" style="margin:36px -22px 0">More than 3,000 sold &middot; 183 of the newest 200 ratings are 5 stars</p>\n'
             f'  <section id="regulars">\n    <h2>{L["regulars_title"]}</h2>\n    <p>{L["regulars_line"]}</p>\n    <div class="regs">\n{figs}\n    </div>\n'
             '    <p class="fine">Hank and Frank are buyers of the same printed face from another seller. The other three bought from our supplier.</p>\n  </section>\n\n'
             '  <h2 class="story">7 Reasons')
    out = HERE / name / "index.html"
    out.parent.mkdir(exist_ok=True)
    io.open(out, "w", encoding="utf-8", newline="\n").write(t)
    print("wrote", out)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "lodge")
