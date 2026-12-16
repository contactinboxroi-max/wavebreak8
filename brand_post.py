"""brand_post.py: post the Reel machine's finished films to a brand Instagram account.

The owner's yes, 2026-11-16 ("yes plan", docs/owner-decisions.md): on @oldmanwinterco, 4 Reels a day (2 until 2026-11-20) at
9:00 AM, 12:00 noon, 5:00 PM and 8:00 PM US Eastern, 1 Story a day (the noon Reel shared again until
2026-11-23; since then the selling card, owner "Yes, go live"), nothing else. The numbers live in the
charter (SOCIAL_POST dial, limit brand_reels_per_day). The research behind them:
docs/instagram-brand-research-2026-11.md.

    python brand_post.py check            read-only: the key, the account, Meta's quota, the next film, every gate
    python brand_post.py due              what would go out now, and why not if nothing would
    python brand_post.py due --commit     post at most ONE Reel if a slot is open, then the day's Story, then the link
                                          by message to every comment that says MASK and waits for it
    python brand_post.py status           every posted film with its views
    python brand_post.py board            every channel side by side: films out, films owed, what goes next (CHANNELS)
    python brand_post.py captions         laptop only: write the queued films' captions beside the films
    python brand_post.py story <card.jpg> [more] [--commit]   Story cards for the profile's Highlights, one each
    --brand=up-again                      any command for another brand in BRANDS (with none: old-man-winter)

How it reaches the account: it asks Meta for the brand Page's key at run time from META_ADS_TOKEN (me/accounts).
Nothing new is stored, and that key does not expire (docs/marketing/meta.md, 2026-11-16).
The film is sent as a file (upload_type=resumable), so it needs no public address. The queued films are in the
repo (brand/reels/<brand>/films/), so a cloud routine can post with the laptop closed.
Instagram has no delete for apps: a post is removed by hand in the Instagram app.
The record is product data/brand_posts.json. Commit it and the journal to master after every post.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zoneinfo
from unittest import mock
from pathlib import Path

from dotenv import load_dotenv

import charter

HERE = Path(__file__).parent
load_dotenv(HERE / ".env")
GRAPH = "https://graph.facebook.com/v21.0/"
RECORD = HERE / "product data" / "brand_posts.json"
ET = zoneinfo.ZoneInfo("America/New_York")
SLOTS_ET = (8, 9, 12, 13, 15, 16, 17, 20, 21, 22)   # the hours a Reel may go out, US Eastern (owner "yes plan",
                             # 2026-11-16: 12 and 20; owner "yes" to 4 a day, 2026-11-20: 9 and 17; owner "I also want
                             # 6 reels a day from now on", 2026-11-21: 15 and 22; owner "raise to 10 a day", 2026-11-26:
                             # 8, 13, 16 and 21, each at least an hour from the stills at 10:40 AM and 6:40 PM)
SIX_SLOTS_ET = (9, 12, 15, 17, 20, 22)   # the six of 2026-11-21 to 2026-11-26; TikTok at 6 a day still keys off them
# Films that must go out in one slot (owner "raise to 10 a day", 2026-11-26): ten slots a day would move them off the
# hour their test needs. The gift buyer films keep 3:00 PM a day apart (experts/brands/old-man-winter/briefs/
# 2026-11-26-gift-buyer-angle.md); each voice rule pair keeps one slot on two days (its first film posted there). In
# its slot a pinned film goes first; before it, it waits; once the slot has closed unposted, it rejoins the queue.
PINS = {"old-man-winter": {
    "gift-crew": ("2026-11-26", 15), "day-five": ("2026-11-26", 17), "no-matching": ("2026-11-26", 22),
    "turning-40": ("2026-11-27", 9), "not-ready": ("2026-11-27", 12), "gift-asked": ("2026-11-27", 15),
    "not-old": ("2026-11-28", 9), "gift-list": ("2026-11-28", 15), "gift-lied": ("2026-11-29", 15),
    # the real buyer films up from places 85 and 90 (owner "Yes", 2026-11-27 UTC; 9 AM holds turning-40, so 1 PM)
    "reviews": ("2026-11-27", 8), "reviews-turn": ("2026-11-27", 13)}}
STORY_ET = 12                # the day's Story goes out with the noon Reel: the selling card (story_card)
SLOT_OPEN_HOURS = 3      # a slot stays open this long, so a laptop that wakes late still posts
# The two stills a day (owner, 2026-11-22: "I'm thinking about going 8 per day, 6 reels + 2 stills on Instagram";
# charter brand_stills_per_day): 10:40 AM and 6:40 PM US Eastern, each 90 minutes from the Reels either side, open an
# hour. A still slot posts the queue's next still; a Reel slot skips stills.
STILL_SLOTS_ET = ((10, 40), (18, 40))
STILL_OPEN_MINUTES = 60
# Reel slots kept for a film posted by hand from the Instagram app (a real stitch, which the API cannot make): the
# routine posts no Reel in them, and the hand post is recorded in brand_posts.json as usual. A placeholder row would
# not do: its future time trips the gap rule for the still slot before it. Owner "sure", 2026-11-25.
HELD = {("2026-11-25", 12): "knows-hot", ("2026-11-25", 15): "paths"}
BRANDS = {"old-man-winter": {"page": "1506129595908671", "ig": "17841460421299786", "handle": "oldmanwinterco",
                             "key": "funny-face-balaclava-3pack"},      # key: the product record the posts belong to
           # Up Again: dog stairs for old dogs that can no longer get onto the bed (owner, 2026-12-02: "yes go
           # ahead" to making it the first goal and connecting it here). Page and account as Meta lists them under
           # META_ADS_TOKEN, read 2026-12-02. The product record does not exist yet: the key names the one to make.
           "up-again": {"page": "1401813039692469", "ig": "17841470527645488", "handle": "upagaindogs",
                        "key": "up-again-dog-stairs"}}
BRAND_DEFAULT = "old-man-winter"   # the brand a run with no --brand= posts for (the cloud routine's)
# The order films go out in.
# Batches 1 to 5 are not here: they are cut from other sellers' files (docs/reel-machine.md) and wait for a look.
QUEUE = {"old-man-winter": [
    # The three that went out under the plan of 2026-11-16 (short and long turn and turn about).
    "forty-years", "whole-crew", "senior",
    # From 2026-11-17 (owner: "Post alternating films with different durations, few different concepts of each, and
    # repeat them with many variations", then "Yes, post them" on seeing the six main films): three lengths, two
    # ideas at each, each idea three times with only its line changed (brand/reels/machine.py, batch 9). Long,
    # short, medium, turn and turn about; an idea comes round again every six posts, three days later.
    "whats-funny", "wait-a", "apres-a", "face-a",
    # The pull-back reveal (batch 12; owner "Yes, queue it", 2026-11-19), put in next.
    "pull-back",
    # Owner, 2026-11-20 ("Only your picks"): one version of each idea stays, the one on the queue page
    # (https://claude.ai/artifact/MixtmKDoUG9urdxDuyN4yk); the other 21 versions are out of the queue.
    # The GTA 6 launch-week film (owner "Queue it", 2026-11-20), next while the week is on.
    "gta-skip",
    "peek-a",
    # Owner, 2026-11-20 night ("Yes, do that"): the 19 posts left before the stop line go to different films, one per
    # picture. First the eight whose opening picture is not posted yet and not shared with another queued film; a new
    # film (pull-back-crew, would-you-wear, briefs of 2026-11-20) goes in above the repeats when it is made.
    "sick-day", "crew-drop", "gift-early",
    # Owner, 2026-11-21: "try a few ideas. queue the best ones. double down on the one's that did best." peek-a drew
    # 1,163 views and a 30.5% skip after 21 hours, the next best 439 (pull-back), the rest 144 to 260: its two other
    # lines go up, one in about every two posts, and the new films made in its shape go in among them (NEW FILMS):
    # batch 18, peek-a's shape with another person laughing (lift-laugh, door-laugh, wife-laugh) and pull-back with
    # the moustache (pull-stache). pull-stache and wife-laugh were pulled the same day on the owner's look: "pull-stache
    # has a wierd cut in it. wife laugh is wierd as well."
    # Owner, 2026-11-21 evening: "2" (more films like crew-drop, which drew 1,310 views and the most non-followers,
    # 1,074, in its first 2.5 hours), then "Yes" to the box landing already open. Batch 19: heli-drop and drone-drop,
    # crew-drop with only the carrier changed, one each among peek-a's lines. Both pulled the same evening on the
    # owner's look: "the box scene ... is too smooth and has wierd sounds and also it has cuts that make it not flow".
    # Re-cut twice (true speed, each clip's own sound at its own size) and put back the same night, owner: "It's much
    # better", then "Sure" to queueing both as they are.
    # Batch 21 (2026-11-22, brief experts/brands/old-man-winter/briefs/2026-11-22-versions-of-winners.md; owner "make
    # all of them. go"). Of the four rough cuts the owner said: "ski-trip and group-chat came out the most clean.
    # this-guy came out the wierdest, then lift-crew." The two clean ones go in next; the other two are not queued.
    # lift-crew was made again as one shot, goggles on, nothing taken off (owner the same day: "Lift-crew now better").
    "peek-c", "heli-drop", "lift-laugh", "group-chat", "ski-trip", "lift-crew",
    # Batch 22 (owner "Both", 2026-11-22, the remakes): dad-instant next while the skull cap trend peaks (candidate C).
    "dad-instant",
    "f-giftbox", "bf-receipt", "bf-airdrop", "peek-b",      # the two bf stills are dated (STILLS): Nov 27 and Nov 29 only
    "giveaway",     # the crew giveaway still (owner "Yes, all three", 2026-11-27): the first undated still left
    # Four stills for the empty picture slots (owner "Fill empty slots", then "Yes all" on seeing them, 2026-11-24).
    "real-buyers", "buddy-pick", "vs-plain", "vs-plain-grin",
    # Batch 22 (2026-11-22, brief experts/brands/old-man-winter/briefs/2026-11-22-research-shapes.md, idea 3; owner "Yes,
    # queue it"): a gift film from the research, after peek-b so candidates F and D alternate, out before Dec 8.
    "who-got-it",
    "drone-drop",
    # Batch 22 (owner "Both"): same-face, the third gift film, after drone-drop so the F films stay apart.
    "same-face",
    # Batch 23 (2026-11-23, owner "Queue all four"; brief experts/brands/old-man-winter/briefs/2026-11-23-seven-reels.md):
    # new lines over footage that travelled, put first (owner, 2026-11-20: "if we make better videos, they get queued
    # first"). wtf-is is on peek's shop footage like buddy-a and funny-c, so it goes after them, not beside them.
    "im-84", "dont-send", "giver-wins",
    "door-laugh",
    # Batch 23, the second three (owner "All three", 2026-11-24): aisle-stare next (new footage, the double take);
    # didnt-know (pull-back's reveal) a few posts on; life-with, the weakest (small faces), further back.
    "aisle-stare",
    # Batches 25 and 26 (owner "Yes all", 2026-11-24, on the six rough cuts; calendar loss-lines-batch, books-batch):
    # new lines, and one shorter cut, on the three pictures behind every film over 800 views (box-fall: socks-again,
    # send-short; dad-on: since-2009, old-man-name; shop-laugh: same-photos, laughing-at). Put first and spread among
    # the films already here, so no picture posts twice in a row.
    "socks-again", "since-2009",
    "first-a",
    # Batch 28 (owner "All eight", then "find a way to do this yourself", 2026-11-24): all eight from here. Seven
    # carry their reference reel's own sound inside the file (the caption names its creator), since "Use audio" and
    # Remix exist only in the app; spread so no opening picture posts twice in a row.
    "car-crash", "dopamine",
    # Read of 2026-11-23 (calendar batch-18-double-down-read; owner, 2026-11-21: "double down on the one's that did
    # best"): every film on peek-a's shop opening that has posted passed 800 views (peek-a 1,500, peek-c 1,305, peek-b
    # 845 in 9.5 hours) against 107 to 261 for most others, so the two left on that opening move up from the repeats.
    # surprise-line, paths and knows-hot are out until they are real stitches (owner, 2026-11-24: "This isn't what I
    # asked for. I told you to find a way")
    # Batch 24, the voice rule test voice-rule-2026-11 (owner "Do both, you have my yes", 2026-11-25), put first, six
    # Reels a day. The three real stitches take the 9:00, 12:00 and 15:00 slots of 2026-11-25 from the app
    # (surprise-line, knows-hot, then paths remade with a real stock send and crash: owner "2 doesn't flow right", then
    # "Yes, post it"; records in brand_posts.json), so this starts at 17:00 that day. Each pair sits six places apart,
    # so its two films post in the same slot on two different days: one-more-run then day-five (17:00), pov-ordered then
    # no-matching (22:00), normal-one then not-ready (12:00), turning-40 then not-old (9:00); the rule film first in two
    # pairs of four.
    # mirror-turn, line-pull and santa-crew are outside the pairs. No opening picture posts twice in a row.
    "one-more-run", "buddy-a", "pov-ordered", "mirror-turn", "normal-one", "gift-crew",
    "day-five", "line-pull", "no-matching", "turning-40", "not-ready", "gift-asked",
    # Films A and D, the gift swap two-shots (owner "Queue them", 2026-11-27, after "Set it this way" on the bar in
    # each piece's 1-idea.md; calendar gift-films-bar): next after gift-asked, apart by three posts.
    "santa-under-20",
    "send-short", "didnt-know", "santa-crew", "won-white-elephant",
    # The opening study, sources B and C (owner "Drop A and queue B and C", 2026-11-29; docs/opening-study-2026-11.md):
    # two posts apart so both go out the same US day; TikTok and YouTube follow by hand half an hour after each.
    "study-b-hot-tub",
    "not-old", "mask-tutorial",
    "study-c-dad-530",
    "gift-list",
    # Day 1 (batch 31, brief experts/brands/old-man-winter/briefs/2026-11-29-show-the-work.md; owner "c", 2026-11-29, on
    # seeing cuts b and c): the hand selling with true numbers. Put first: its count (5 messages, 0 replies, read again
    # 2026-11-29 about 14:10 UTC) is only true while nobody has written back (calendar day-1-c-count).
    "day-1-c",
    # Batch 32 (owner "queue all films", 2026-11-29, on the 19 rough cuts; brief experts/brands/old-man-winter/briefs/
    # 2026-11-29-winner-lines.md): new lines on the three openings behind every film past 1,000 views, one after each
    # film already here from old-man-name to apres-c, so no opening posts twice running. The dad-on and box-fall
    # lines come first; the six shop-laugh lines go later (that opening's last three posts drew 181, 172 and 147).
    # Batch 30, the chairlift unboxing (owner "yes", 2026-11-29 evening, on the two re-cut films with the moving middle
    # shot; brief 2026-11-29-lift-unbox.md): a new opening picture, so it goes out next; its two lines about a day apart.
    "old-man-name", "love-language", "lift-unbox-wife", "shortcut", "love-never", "same-photos", "crew-ordered",
    "three-faces", "stop-asking", "wtf-is", "wont-make-happy",
    # Batch 33 and the ticket window (owner, 2026-11-30, on the rough cuts: "no" to no-filter, kidnap-crew and
    # inner-voice, "yes rest"): four more lines on the winning openings, and one new opening picture.
    "old-guy-is-you", "ticket-window", "crew-not-chat", "little-hobby", "cops-knees",
    "gift-lied", "planner-crazy", "lift-unbox-boys", "laughing-at", "keep-up", "life-with", "pop-in",
    "dad-502", "grandpa-chat", "not-the-problem",
    # The gift buyer test (brief experts/brands/old-man-winter/briefs/2026-11-26-gift-buyer-angle.md, owner "ok",
    # 2026-11-26): gift-crew, gift-asked, gift-list and gift-lied took the 3:00 PM slot of 2026-11-26 to 2026-11-29, one
    # a day (noon holds the normal-one and not-ready pair), each in the place of a film that moved here unchanged:
    "im-both", "obsessed-crew", "new-instructor", "trip-needs", "funny-c", "soul-craves", "act-normal", "cant-take",
    # brings-this (the montage, 2026-11-21) was pulled the same day on seeing it, owner: "oh my god I hate this"
    # NEW FILMS GO HERE.
    # Repeats, moved down the same night: buddy-a and funny-c open on peek-a's shop scene, face-b on face-a's, wait-c
    # on wait-a's, apres-c on apres-a's, caught-up on whole-crew's hooded back, guess-wrong on senior's picture (its goggles-off reveal is new, its opening is not); which-one opens on three-faces' pack
    # in hands; watch-this is shortcut's footage; the last four are sick-day's chairlift shot with another line.
    # A seventh idea, added 2026-11-20 evening (owner: "what about the first film we made?", then "Ok do that"):
    # first-a is a 13 s cut of the store's first mask film. The eight older films that hold a mask "put on" by
    # playing its taking off backwards, or drinking through the mask, are out of the queue: started-going,
    # trip-days, apres-sip, every-trip, local-day, lodge-beer, send-buddy, local-seat.
    "caught-up", "no-enemies", "guess-wrong", "designer-crazy", "which-one", "born-old", "watch-this", "world-of",
    "face-b", "no-goggles", "wait-c", "happy-place", "apres-c",
    # LAST: batches 1 to 5, the 27 films cut partly from other sellers' listing videos (owner, 2026-11-20: "older
    # films should join the queue lastly. if we make better videos, they get queued first"). A new film goes in
    # ABOVE this line. None plays a clip backwards or shows drinking through the mask.
    "spot", "nothing-changed",
    "bar-down", "lodge-round", "catfish", "lot-local",
    "reviews",
    "gift-story", "crew-laughs", "apres-cabin", "summer-ride", "reviews-turn",
    "singles-wave", "pov-wife", "last-run", "guess-age",
    # Last of all since 2026-11-21 (double down, above): sick-day's chairlift shot under four other lines; sick-day
    # drew the worst skip so far, 76.1%.
    "last-run-local", "singles-local", "stash", "yesterday",
    # Held to the very end on 2026-11-26: their TikTok copies failed the jump check at a cut (7.80 s, 9.37 s, 6.23 s;
    # the Instagram cuts were made before that check). Calendar jump-check-five: read the frames at those cuts first.
    "send-this-stare", "pov-dad", "count", "not-his-face", "dont-buy"],
    # Up Again: empty on purpose. A film joins only after the owner has watched it and said yes (2026-12-02), so
    # until then every run for this brand stops at "the queue is empty".
    "up-again": []}


# A film that is posted as a finished file and is not one of the Reel tool's recipes: its caption is written here.
# first-film is reels/ads/balaclava-3pack/balaclava-3pack-film.mp4 (owner "It's perfect", 2026-11-12), copied into
# the films folder under this name.
PREBUILT = {"old-man-winter": {"first-film": "Wear it. Count the double takes."}}


# Stills (owner, 2026-11-22: "Free posts, for now. Stills made the right way. Put many tests out there and double down on
# what works."). A still goes out as an Instagram picture post. Meta takes a picture only from a public web address, so
# each still is copied into films/ beside the films and served from FILMS_URL; after adding one, deploy the folder:
# from brand/reels/<brand>, `npx wrangler pages deploy films --project-name wavebreak8 --branch films` (key from .env).
# Made by brand/reels/stills.py, which names the proven still each one copies.
FILMS_URL = "https://films.wavebreak8.pages.dev"
GIFT_TAGS = "#skimask #giftsforhim #christmasgifts #skiing #snowboarding"
STILLS = {"old-man-winter": {
    # Candidate F (experts/brands/old-man-winter/briefs/2026-11-22-wider-focus.md). The order-by date is the live mask
    # page's own ("Order by December 2 for Christmas", read 2026-11-22) on f-three-white. f-giftbox says December 8
    # (owner, 2026-11-23: "Change the date to December 8"): the last eBay order day for December 24 with no spare day
    # (research/findings/2026-11-22-q-0008.md). The live mask page still says December 2.
    "f-giftbox": dict(ai=True, caption="He said he wanted nothing for Christmas. For Christmas, order by December 8.",
                      label="AI-made picture. The print on it is copied from our real product photo."),
    # f-three-white is made and on the films host but not queued (owner, asked which stills go out: "Gift box").
    "f-three-white": dict(ai=False, caption="He said he wanted nothing for Christmas. Three faces in the pack. "
                                            "For Christmas, order by December 2.",
                          label="Real product photo: the three masks as they ship."),
    # The Black Friday receipt (owner "Yes reciept", then "Yes" to this caption and to Friday, 2026-11-23; the shape is
    # dusan_here's "receipt ad", docs/instagram-saves.md). `day`: it goes out only on that US Eastern day, ahead of the
    # undated stills. `whole`: the caption is the owner's, word for word, so no ask, sale line or tags are added.
    # Every number is the mask page's own sale (masks/index.html, SALE). Delete with the sale block below.
    "bf-receipt": dict(ai=False, whole=True, day="2026-11-27",
                       caption="Black Friday at Old Man Winter Co. 3 pack $39.99, now $31.99. 5 pack $59.99, now $47.99. "
                               "Free US shipping. Ends Monday, November 30. Link in bio."),
    # The Black Friday share prompt, the same way (owner "yes" to this caption and to Sunday, 2026-11-23). The masks
    # in it are the real product photo; the backdrop is an AI-made picture blurred to plain colour, so no AI label.
    # Made 2026-11-24 for the empty still slots (owner "Fill empty slots"; brief 2026-11-23-seven-reels.md, T2, T3,
    # C2 as one picture each; brand/reels/stills.py). All real photos, so no AI label.
    "real-buyers": dict(ai=False, caption="4.6 stars from 259 buyer ratings, and these are some of their own photos. "
                                          "Three faces in the 3 pack: the grin, the moustache and the cigarette.",
                        label="Buyers' own photos. The rating is from our supplier's listing."),
    "buddy-pick": dict(ai=False, caption="Which one is your ski buddy? Tag him. One of each face comes in the 3 pack.",
                       label="Real product photo."),
    "vs-plain": dict(ai=False, caption="Your ski mask. His ski mask. The 3 pack has his moustache, the grin and the "
                                       "cigarette.", label="Real product photos."),
    "vs-plain-grin": dict(ai=False, caption="Your ski mask. His ski mask. The 3 pack has his grin, the moustache and "
                                            "the cigarette.", label="Real product photos."),
    # The crew giveaway (owner "Yes, all three", 2026-11-27, brief experts/brands/old-man-winter/briefs/
    # 2026-11-27-mask-push.md move 5): the rules word for word. Winners drawn after 2026-12-01; delete then.
    "giveaway": dict(ai=False, whole=True,
                     caption="GIVEAWAY: 3 ski crews win a 3 pack. To enter: follow @oldmanwinterco, like this post, "
                             "and tag the friend who needs an old man face. Each comment with a tag is one entry, "
                             "up to 5.\n\nNo purchase necessary. Open to legal US residents 18+. Ends December 1, "
                             "2026, 11:59 PM ET. 3 winners picked at random from valid entries and messaged by "
                             "@oldmanwinterco within 48 hours; a winner who does not answer in 72 hours is replaced. "
                             "Prize: one 3 pack of masks (approx. retail value $39.99). This promotion is not "
                             "sponsored, endorsed or administered by, or associated with, Instagram."),
    "bf-airdrop": dict(ai=False, whole=True, day="2026-11-29",
                       caption="Grandpa sent you something. 3 pack $39.99, now $31.99. Free US shipping. "
                               "Ends Monday, November 30. Link in bio."),
}}

# WHAT GOES OUT, AND THE PACE TEST (owner "Yes", 2026-11-30, after reading 56 Reels at least 36 hours old: a film on a
# scene with no win gets about 160 views at any pace, a day's views come from its winning-scene films, and those passed
# 1,000 views 4 times in 6 on days of 3 to 5 posts and 6 times in 15 on days of 6 to 8; docs/owner-decisions.md).
# SHELVED: queued films whose opening scene was posted before with no film over 1,000 views. They leave the queue.
SHELVED = {"old-man-winter": (
    "life-with", "caught-up", "guess-wrong", "watch-this", "face-b", "wait-c", "apres-c", "nothing-changed", "bar-down",
    "last-run-local", "singles-local", "stash", "yesterday", "send-this-stare", "pov-dad", "count")}
QUEUE = {b: [n for n in q if n not in SHELVED.get(b, ())] for b, q in QUEUE.items()}
# PLAN: the Reels of a US Eastern day, in order, in place of the queue's next ones. Days of 3 winning-scene films and
# days of 6 take turns, each with 2 films on a scene not posted yet, the scenes spread alike (one dad-on, box-fall and
# shop-laugh on a 3 day, two of each on a 6 day as far as the supply goes). Read on 2026-12-05: how many winning-scene
# films passed 1,000 views on each kind of day. A day's slots are that many hours spread over SLOTS_ET (day_hours).
PLAN = {"old-man-winter": {
    "2026-11-30": ["stop-asking", "three-faces", "wont-make-happy", "dad-502", "wtf-is"],
    "2026-12-01": ["keep-up", "planner-crazy", "im-both", "laughing-at", "grandpa-chat", "obsessed-crew",
                   "new-instructor", "pop-in"],
    "2026-12-02": ["trip-needs", "act-normal", "soul-craves", "which-one", "funny-c"],
    "2026-12-03": ["no-enemies", "lift-unbox-boys", "spot", "cant-take", "born-old", "designer-crazy", "lodge-round",
                   "world-of"],
    # added 2026-11-30 with batch 33's four and the ticket window: two more days of 3 winning-scene films (the supply
    # left no fourth day of 6), so the test reads 12 films on days of 3 against 12 on days of 6
    "2026-12-04": ["old-guy-is-you", "ticket-window", "crew-not-chat", "catfish", "no-goggles"],
    "2026-12-05": ["little-hobby", "lot-local", "cops-knees", "gift-story", "happy-place"],
}}


def plan_of(brand, day):
    """The planned Reels of a US Eastern day (an ISO date), or None on a day with no plan."""
    return PLAN.get(brand, {}).get(day)


def spread_hours(n):
    """n posting hours a day, spread evenly over the Reel hours of SLOTS_ET (5: 8, 12, 15, 20, 22)."""
    if n >= len(SLOTS_ET):
        return list(SLOTS_ET)
    return [SLOTS_ET[round(i * (len(SLOTS_ET) - 1) / max(n - 1, 1))] for i in range(n)]


def day_hours(day):
    """The Reel hours of a US Eastern day: the plan's number spread over the day, or every Reel hour with no plan."""
    plan = next((p[day] for p in PLAN.values() if day in p), None)
    if not plan:
        return list(SLOTS_ET)
    # noon stays a Reel hour on every planned day: the day's Story goes out with the noon Reel (STORY_ET)
    return list({5: (8, 12, 15, 20, 22), 8: (8, 9, 12, 13, 15, 17, 20, 22)}.get(len(plan)) or spread_hours(len(plan)))


def is_still(brand, name):
    return name in STILLS.get(brand, {})


def still_caption(brand, name):
    s = STILLS[brand][name]
    if s.get("whole"):
        return s["caption"]
    return (f"{s['caption']}\n\nGrumpy old man ski masks. One for you, two for your crew. Link in bio.\n\n{s['label']}\n\n"
            f"Real buyers' own photos: the REAL BUYERS highlight on our profile.\n\n{GIFT_TAGS}")


class Stop(Exception):
    """A gate said no. The message is the reason, in plain words."""


def now():
    return dt.datetime.now(dt.timezone.utc)


def load():
    return json.loads(RECORD.read_text(encoding="utf-8")) if RECORD.exists() else {}


def posted(brand):
    return load().get(brand, [])


_KEYS = {}


def token(brand):
    """The brand Page's key, asked from Meta each run and kept only in memory."""
    if brand not in _KEYS:
        import requests
        user = os.environ.get("META_ADS_TOKEN")
        if not user:
            raise Stop("META_ADS_TOKEN is not in this environment")
        r = requests.get(GRAPH + "me/accounts", params={"fields": "id,access_token", "limit": 100,
                                                        "access_token": user}, timeout=60)
        pages = {p["id"]: p["access_token"] for p in (r.json().get("data") or [])}
        if BRANDS[brand]["page"] not in pages:
            raise Stop(f"Meta does not list the Page for {brand} under META_ADS_TOKEN "
                       f"({(r.json().get('error') or {}).get('message') or 'not ticked when the key was made'})")
        _KEYS[brand] = pages[BRANDS[brand]["page"]]
    return _KEYS[brand]


def call(brand, method, path, **params):
    import requests
    params["access_token"] = token(brand)
    r = requests.request(method, GRAPH + path, params=params if method == "GET" else None,
                         data=None if method == "GET" else params, timeout=60)
    body = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"Meta {method} {path}: {(body.get('error') or {}).get('message') or r.status_code}")
    return body


def send_file(brand, container, path, route="ig-api-upload"):
    import requests
    data = Path(path).read_bytes()
    r = requests.post(f"https://rupload.facebook.com/{route}/v21.0/{container}", data=data, timeout=300,
                      headers={"Authorization": f"OAuth {token(brand)}", "offset": "0", "file_size": str(len(data))})
    body = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"Meta upload: {(body.get('error') or {}).get('message') or r.status_code}")


def wait(brand, container):
    for _ in range(60):
        st = call(brand, "GET", container, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") == "ERROR":
            raise RuntimeError(f"Instagram refused the file: {st.get('status')}")
        time.sleep(5)
    raise RuntimeError(f"Instagram container {container} never finished")


def machine():
    sys.path.insert(0, str(HERE / "brand" / "reels"))
    import machine as m
    return m


def film_of(brand, name):
    return next(f for f in machine().FILMS[brand] if f["name"] == name)


def captions_path(brand):
    return HERE / "brand" / "reels" / brand / "films" / "captions.json"


# The comment word of a film that asks for another word than MASK (owner "Yes", 2026-11-26, the free comment word
# test; the same names carry word= in brand/reels/machine.py, which draws it on the film). comment_reply.DM_WORDS
# answers each word with the link's own tag. Undo: delete an entry.
FILM_WORD = {"gift-asked": "GIFT", "gift-lied": "GIFT", "gift-list": "GIFT", "gift-crew": "GIFT",
             "send-short-real": "REAL", "old-man-name-real": "REAL", "laughing-at-real": "REAL"}


def caption_for(brand, name):
    """The film's caption, from the file written on the laptop beside the films. Posting must not need the Reel
    tool: on 2026-11-16 the first cloud run crashed on its imports (No module named 'soundfile') before any
    gate ran, and nothing went out."""
    f = captions_path(brand)
    if STILLS.get(brand, {}).get(name, {}).get("whole"):
        return (json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}).get(name)
    raw = with_voice(name, (json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}).get(name))
    cap = ship_first(with_proof(with_sale(with_price(ask_first(raw)))))
    cap = line_first(cap) if name in VOICE_LINES else cap
    return cap.replace("Comment MASK", "Comment " + FILM_WORD[name], 1) if cap and name in FILM_WORD else cap


# The film's own line in the voice rule (owner "Do both, you have my yes", 2026-11-25; experts/brands/old-man-winter/
# voice.md). It takes the place of the line the Reel tool wrote (machine.py's caption=, still in captions.json) at
# posting time, so a laptop rewrite of captions.json cannot undo it. Undo: delete an entry. Each line is Old Man Winter
# talking, one loose sentence, someone else in it, no punchline, nothing about how the mask fits, looks or arrives.
VOICE_LINES = {
    "vs-plain": "My buddy has worn the same plain black ski mask since 2014 so this year I got him the moustache",
    "vs-plain-grin": "My brother in law still shows up in his plain black one every year so I got him the grin",
    "buddy-a": "I was in the ski shop 20 minutes looking at gloves and Mike found this in about 2",
    "im-both": "I'm 34 but my knees have felt 84 since the second run on Saturday",
    "send-short": "I sent it to the group chat at 11pm and woke up to 4 guys asking which face is theirs",
    "new-instructor": "My wife booked 3 lessons with the new instructor everybody at the lodge keeps talking about",
    "didnt-know": "I've skied in the same black balaclava for 11 years and not one guy in the group thought to mention this",
    "old-man-name": "My kids say I turn into a different person when I put it on and my wife isn't arguing with them",
    "mask-tutorial": "Dave keeps sending me ski tutorials like I haven't been doing this since 1998",
    "funny-c": "I sent my brother in law to the ski shop for one pair of gloves and he came back 40 minutes later with this",
    "shortcut": "Every trip since 2016 my buddy has said he knows a shortcut and I keep following him anyway",
    "same-photos": "I scrolled back through 6 years of trip photos in the group chat and honestly couldn't tell which year was which",
    "three-faces": "I got the 3 pack for me and the two guys who never miss the trip and Mike still hasn't given his back",
    "wtf-is": "Held it up in the shop and my buddy said that exact thing loud enough for the whole store to hear",
    "act-normal": "We agreed in the group chat to take one normal summit photo this year for our wives",
    "laughing-at": "I could hear my buddy laughing from the other end of the ski shop and knew exactly what he'd found",
    "life-with": "Mike packs it before his skis now and his wife has asked me twice where he got it",
    "dad-502": "My dad has said we leave at 5 every ski morning since I was 9 and he's still at the car by 4:50",
    "caught-up": "Took me two full runs to catch up to my buddy and this is what turned around",
    "guess-wrong": "My roommate from college turned 36 in March and he's complained about his back on every chairlift since",
    "which-one": "Me and the guys argued for most of the drive up about who gets the moustache",
    "watch-this": "Every trip my buddy says watch this about 4 times and I've stopped looking up from my phone",
    "face-b": "I wore it for one run on Saturday and the guys still bring it up every time we text",
    "wait-c": "My daughter was waiting at the bottom of the run and I could see her trying not to laugh from the lift",
    "apres-c": "I wore it into apres by accident and my wife didn't say a word for the first two seconds",
    "send-this-stare": "I sent this to Dave because he's had the same goggles since 2009 and he needs something new",
    "pov-dad": "My dad still skis at 71 and still insists on driving the whole way up himself",
    "count": "I counted 6 double takes on the walk from the parking lot to the lift and my wife counted 9",
    "not-his-face": "Wore my goggles over it all morning and the lift guys pretended not to notice",
    "dont-buy": "My dad says don't get me anything every December and I stopped listening a few years ago",
    "spot": "I took this photo with my brother in law at the top of the lift and the group chat has been arguing about it since",
    "nothing-changed": "My kids keep telling me I look exactly the same without it and I'm choosing not to ask what they mean",
    "bar-down": "My wife hates it when I drop the bar without warning and I've done it on every lift since 2012",
    "lodge-round": "I bought one round for the 5 of us at the lodge and it cost more than my lift ticket",
    "catfish": "At the end of the day my buddy takes his goggles off and somehow looks older than when he had them on",
    "lot-local": "I've cut the line on exactly one powder day in my life and I still think about the guy I cut",
    "reviews": "I wanted to see it on real people before I trusted it, so these are the buyers' own review photos",
    "gift-story": "I tell my wife don't get me anything every year and every year she ignores me",
    "crew-laughs": "I wore it from the parking lot to the last chair on Saturday and the guys didn't stop laughing once",
    "apres-cabin": "I forgot I still had it on when I walked into the cabin and it took me a minute to figure out why everyone went quiet",
    "summer-ride": "My wife caught me checking the snow report in July again",
    "reviews-turn": "These are the buyers' own review photos and the one real video, and the back of the head is my favorite",
    "singles-wave": "I took the singles line to save 15 minutes and rode up next to a guy who waved at everyone we passed",
    "pov-wife": "My wife wrapped it in the box from my old goggles so I'd think it was boring",
    "last-run": "Back in 2019 my buddy said last run out loud and we still don't let him forget it",
    "guess-age": "My cousin is 29 and has told everyone on this trip that his back is done",
    "last-run-local": "Dave said last run on the lift and the guy next to us slowly turned around",
    "singles-local": "I took the singles line on Saturday and ended up next to a local who didn't say one word the whole ride",
    "stash": "I've asked the same local where the powder is 3 years in a row and he's shaken his head 3 years in a row",
    "yesterday": "My father in law has told me it was better yesterday on every lift ride since 2015",
    # batch 24, the voice rule test (voice-rule-2026-11): the same treatment for both arms, so the first frame words
    # stay the only difference. Used once the laptop writes their captions.
    "day-five": "By day 5 of the trip I was the last one out of the cabin every morning and the guys stopped waiting",
    "one-more-run": "I told my wife one more run at 3:30 and got back to the car at 4:40",
    "not-old": "My 8 year old asked me on the lift if I was the oldest dad on the mountain",
    "turning-40": "I turned 40 in October and the guys planned this whole trip around it",
    "normal-one": "My wife sent me to the ski shop with a list and the words normal ski mask underlined twice",
    "not-ready": "I was in the ski shop for 10 minutes on Saturday and the kid at the register kept looking over",
    "santa-crew": "I drew all 3 names in our Secret Santa this year so I did them all at once",
    "pov-ordered": "I ordered for the whole crew without asking anyone and the group chat found out on Tuesday",
    "no-matching": "The group chat agreed on no matching gear this year and I read that message on Thursday",
    "mirror-turn": "I'm 34 and I still check my goggles in the car mirror before every first run",
    "line-pull": "I put it on in the lift line on Saturday and the guy behind me took a step back",
    # the show-the-work series: the "I" is Old Man Winter selling his own face (voice.md, one series outside the rule)
    "day-1-c": "Day 1. I messaged five ski crews. Nobody wrote back yet.",
}
ORDER_BY = re.compile(r"For Christmas, order by December \d+\.")


def with_voice(name, raw):
    """The raw caption with the film's own line swapped for its VOICE_LINES line; a Christmas order date that rode on
    the old line stays, on its own line under the new one."""
    old = film_line(raw)
    if name not in VOICE_LINES or not old or old not in (raw or ""):
        return raw
    date = ORDER_BY.search(old)
    return raw.replace(old, VOICE_LINES[name] + (f"\n{date.group(0)}" if date else ""), 1)


def line_first(caption):
    """The film's own line opens the caption; the ask, the price and the facts go under it (owner, 2026-11-25: a Reel
    shows the first line before "more", and the voice rule's line is what should be read)."""
    paras = (caption or "").split("\n\n")
    if len(paras) < 2 or ASK not in paras[0]:
        return caption
    i = next((k for k in range(1, len(paras)) if not paras[k].startswith(("Black Friday", "AI", "#"))), None)
    if i is None:
        return caption
    first, _, rest = paras[i].partition("\n")
    paras = paras[:i] + ([rest] if rest else []) + paras[i + 1:]
    return first + "\n" + "\n\n".join(paras)


# Free US shipping opens the caption (owner "Only in captions", 2026-11-25): a stranger asked by message at night "Do
# you ship in the United States???" because the films never say it and the caption had it at character 54, after the
# ask and the price, where a Reel cuts the caption off behind "more". The Story card and the films are unchanged.
SHIP = "Free US shipping. "
SHIP_IN_TAG = ", free US shipping"


def ship_first(caption):
    if not caption or not caption.startswith(ASK):
        return caption
    first, nl, rest = caption.partition("\n")
    return SHIP + first.replace(SHIP_IN_TAG, "", 1) + nl + rest


# The voice rule (owner "Yes, set it up", 2026-11-25; experts/brands/old-man-winter/voice.md): the parts a tool can
# read. It reports (python brand_post.py voice) and never stops a post: most of the queue was written before the rule.
FIRST_PERSON = re.compile(r"\b(i|i'm|i'll|i've|i'd|me|my|mine|we|we're|our|us)\b", re.I)
REVIEW_TALK = re.compile(r"\b(fits?|fitted|warm|soft|realistic|looks? real|quality|arrived|arrives?|delivery|shipping|fabric|material)\b", re.I)


def voice_problems(line):
    """Why a film's own line breaks the voice rule, as far as words show it; an empty list means it may pass. A real
    buyer's words pass only as a quote that says it is a review."""
    line = line or ""
    quote = bool(re.search(r"\breview", line, re.I)) and any(q in line for q in "\"'“")
    out = []
    if not quote and not FIRST_PERSON.search(line):
        out.append("no I, me, my or our: Old Man Winter is not the one talking")
    if not quote and REVIEW_TALK.search(line):
        out.append(f"says how the mask fits, looks or arrives ({REVIEW_TALK.search(line).group(0)!r}): a buyer's claim")
    if re.search(r"\btag\b", line, re.I):
        out.append("asks for the tag (bet 6)")
    return out


def film_line(raw):
    """A caption's own line, as written on file: the first paragraph that is not the shop text, the AI line or tags."""
    for p in (raw or "").split("\n\n"):
        if p.strip() and "Link in bio" not in p and not p.startswith(("#", "AI", "Real buyers", ASK)):
            return p.split("\n")[0]
    return ""


def voice_report(brand):
    caps = json.loads(captions_path(brand).read_text(encoding="utf-8"))
    done = {p["film"] for p in posted(brand)}
    n = bad = 0
    for name in QUEUE[brand]:
        if name in done or STILLS.get(brand, {}).get(name, {}).get("whole"):
            continue
        line = VOICE_LINES.get(name) or film_line(caps.get(name))
        why = voice_problems(line)
        n, bad = n + 1, bad + bool(why)
        print(f"{'BREAKS' if why else 'ok':6} {name:16} {line[:70]!r}" + (f"  ({'; '.join(why)})" if why else ""))
    print(f"{bad} of {n} queued captions break the voice rule as far as a tool can read it. A report, not a stop.")
    return 0


def same_head(caption):
    """What the double-post guard compares: the caption's start with the shipping words taken out wherever they sit,
    so a film posted under the older opening (before 2026-11-25) is still caught."""
    c = (caption or "").removeprefix(SHIP).replace(SHIP_IN_TAG, "", 1)
    return " ".join(c.split())[:HEAD]


# The caption opens on the ask (owner "yes 1 and 2", 2026-11-23; experts/brands/old-man-winter/results.md, the entry
# of that day: the big stores' captions are the ask and nothing else, ours hid "Link in bio" behind "more"). The
# ask is the first line; the film's own line stays under it so no two captions read alike, which the guard against
# posting a film twice needs; the "Grumpy old man ski masks ... Link in bio." paragraph and the buyers' photos line
# go; the AI line and the hashtags stay. Since the comment word works (owner "it arrived, switch it on", 2026-11-23) the ask is the word.
ASK = "Comment MASK if you want one \U0001F447"   # until 2026-11-23: "Get yours: link in bio"; the word is answered by comment_reply.py dm-due
HEAD = 240   # how much of a caption the double-post guard compares: past the ask, the price and the sale line, into the film's own line


def ask_first(caption):
    paras = (caption or "").split("\n\n")
    k = next((i for i, x in enumerate(paras) if "Link in bio." in x), None)
    if k is None:
        return caption
    return "\n\n".join([ASK] + paras[:k] + [x for x in paras[k + 1:] if not x.startswith("Real buyers' own photos")])


# The price shows before the page (owner "fix No price anywhere before the page", 2026-11-23: a stranger met no
# price in the film, the caption or the bio). It rides on the ask's own line, the one line a Reel shows before
# "more", and is read each time from the mask page's own record, so it is the sale price exactly while the page's
# sale runs and the usual price after. No record or an unreadable date: no price, never a guessed one.
PAGE_FACTS = HERE / "product data" / "own_page_masks.json"


# "Under $20" (owner "Yes all", 2026-11-27, brief experts/brands/old-man-winter/briefs/2026-11-27-mask-push.md move 6):
# the single is $18.00 on the page, so from the end of the Black Friday sale and its caption tests every caption names it
# beside the 3 pack. It starts after the tests read on 2026-12-01 so it does not change their captions mid-test.
UNDER20_FROM = dt.datetime(2026, 12, 1, 5, tzinfo=dt.timezone.utc)


def price_tag(t=None, facts=None):
    try:
        d = facts or json.loads(PAGE_FACTS.read_text(encoding="utf-8"))
        usual, sale = d["offers"]["3"]["price"], d.get("sale") or {}
        when = [dt.datetime.strptime(re.match(r"\d{4}-\d\d-\d\d \d\d:\d\d(?= UTC)", sale[k]).group(0), "%Y-%m-%d %H:%M")
                .replace(tzinfo=dt.timezone.utc) for k in ("from", "to")] if sale else None
        price = sale["3"]["price"] if when and when[0] <= (t or now()) < when[1] else usual
        one = float(d["offers"].get("1", {}).get("price") or 0)
        if UNDER20_FROM <= (t or now()) and 0 < one < 20:   # white elephant and Secret Santa limits are $20
            return f"3 pack ${float(price):.2f} or one mask ${one:.2f} (under $20), free US shipping"
        return f"3 pack ${float(price):.2f}, free US shipping"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def with_price(caption, t=None, facts=None):
    tag = price_tag(t, facts)
    if not caption or not tag or not caption.startswith(ASK):
        return caption
    return f"{ASK} {tag}{caption[len(ASK):]}"


# Black Friday 2026 (owner "Yes 2 and 3", 2026-11-23, after j.han7's guide, docs/instagram-saves.md): from Black
# Friday 00:00 to the end of Monday November 30, US Eastern, every caption carries the mask page's own sale line
# as its second paragraph. The page's sale runs 5 hours longer (masks/index.html, SALE), so the line is never
# out while the price is not. Delete this block and its selftest lines once the sale is over.
SALE_LINE = "Black Friday: 20% off the 3 pack. Ends Monday, November 30."   # the 5 pack left the sale 2026-11-29 (the Crew Kit, $39.99)
SALE_FROM = dt.datetime(2026, 11, 27, 5, tzinfo=dt.timezone.utc)
SALE_TO = dt.datetime(2026, 12, 1, 5, tzinfo=dt.timezone.utc)


# The loss or gain test (owner "Yes", 2026-11-24, after yuv.mehta's "fear edition" carousel, docs/instagram-saves.md):
# on the sale days half the posts carry the gain line above, half the same true deadline as a loss, the usual price
# read from the page record. Which one a post gets is fixed by its US Eastern day and hour, so each wording goes out at
# every hour across the four days; post() writes it on the post's row ("sale_frame", "story_frame"). Read on
# 2026-12-01 (calendar bf-loss-gain-read). Delete with the block above once the sale is over.
def usual_price():
    """The 3 pack's usual price as written on the page record ("$39.99"), or None when it cannot be read."""
    m = re.search(r"\$[\d.]+", price_tag(dt.datetime(2100, 1, 1, tzinfo=dt.timezone.utc)) or "")
    return m.group(0) if m else None


def sale_frame(t=None):
    """None outside the sale days; else "loss" or "gain", by the US Eastern day and hour of t."""
    t = t or now()
    if not SALE_FROM <= t < SALE_TO:
        return None
    e = t.astimezone(ET)
    return "loss" if (e.date().toordinal() + e.hour) % 2 and usual_price() else "gain"


def with_sale(caption, t=None):
    frame = sale_frame(t)
    if not caption or not frame:
        return caption
    line = f"Black Friday ends Monday. On Tuesday the 3 pack goes back to {usual_price()}." if frame == "loss" \
        else SALE_LINE
    first, _, rest = caption.partition("\n\n")
    return f"{first}\n\n{line}" + (f"\n\n{rest}" if rest else "")


# The proof test (owner "Yes all", 2026-11-24, the fourth of four tests from the classic books,
# research/findings/2026-11-24-q-0053.md): on every other US Eastern day from 2026-11-25 to 2026-11-30 the caption
# carries, on the line under the ask and the price (so it shows before "more"), the supplier's rating as the mask page
# gives it (read off that listing 2026-11-15). The days split 3 and 3, and across the Black Friday days the loss or gain
# line (which splits by hour) falls evenly on both. post() writes "proof" on the post's row. Read on 2026-12-01
# (calendar proof-line-read). Delete with the Black Friday block once the read is done.
PROOF_LINE = "4.6 out of 5 from 259 buyer ratings on our supplier's listing."
PROOF_FROM = dt.datetime(2026, 11, 25, 5, tzinfo=dt.timezone.utc)
PROOF_TO = dt.datetime(2026, 12, 1, 5, tzinfo=dt.timezone.utc)


def proof_day(t=None):
    """None outside the test; else True on the days the caption carries the rating, False on the others."""
    t = t or now()
    if not PROOF_FROM <= t < PROOF_TO:
        return None
    return t.astimezone(ET).date().toordinal() % 2 == 1


def with_proof(caption, t=None):
    if not caption or not caption.startswith(ASK) or not proof_day(t):
        return caption
    first, nl, rest = caption.partition("\n")
    return f"{first}\n{PROOF_LINE}{nl}{rest}"


# The daily Story card's sale line, shown only while the page record's sale price is the one price_tag reads (its
# window, own_page_masks.json "sale"). Delete with the block above once the sale is over.
STORY_SALE_LINE = "20% off until Monday, November 30."


def story_card(t=None, out=None):
    """The day's selling Story card as a JPEG (brand/render/omw_story.py), or None when the page record gives no
    price: no card is better than a wrong price."""
    import tempfile
    sys.path.insert(0, str(HERE / "brand" / "render"))
    import omw_story
    t = t or now()
    tag = price_tag(t)
    if not tag:
        return None
    usual = price_tag(dt.datetime(2100, 1, 1, tzinfo=dt.timezone.utc))      # a date past any sale: the usual price
    out = Path(out or Path(tempfile.gettempdir()) / f"story-{t.astimezone(ET).date()}.jpg")
    omw_story.card(omw_story.face_for(t.astimezone(ET).date()), tag,
                   None if tag == usual else f"Back to {usual_price()} on Tuesday." if sale_frame(t) == "loss"
                   else STORY_SALE_LINE).save(out, quality=92)
    return out


def write_captions(brand):
    """Laptop only: every queued film's caption, written out after the Reel tool's own word check passes."""
    m = machine()
    bad = [b for b in m.selftest() if any(n in b for n in QUEUE[brand] if not is_still(brand, n))]
    if bad:
        raise Stop("the Reel tool's own check fails: " + "; ".join(bad))
    pre = PREBUILT.get(brand, {})
    # a film another tool made (brand/reels/gift_two_shot.py: santa-under-20, won-white-elephant) has no recipe here:
    # its caption, written by hand when it was queued, is kept as it stands
    made = {f["name"] for f in m.FILMS[brand]}
    kept = json.loads(captions_path(brand).read_text(encoding="utf-8")) if captions_path(brand).exists() else {}
    lost = [n for n in QUEUE[brand] if not is_still(brand, n) and n not in pre and n not in made and n not in kept]
    if lost:
        raise Stop("no recipe and no caption on file for: " + ", ".join(lost))
    out = {n: still_caption(brand, n) if is_still(brand, n)
           else f"{pre[n]}\n\n{m.TAIL[brand]}{m.REAL_MASKS_ONLY}{m.TAGS}" if n in pre
           else m.caption_of(brand, film_of(brand, n)) if n in made else kept[n] for n in QUEUE[brand]}
    captions_path(brand).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(out)} captions written to {captions_path(brand).relative_to(HERE)}")


def film_path(brand, name):
    """The film as committed in the repo, so a cloud routine posts the same bytes the laptop would. A film enters
    this folder when it enters QUEUE: copy it from footage/reels/<brand>/ and commit it."""
    return HERE / "brand" / "reels" / brand / "films" / f"{name}.{'jpg' if is_still(brand, name) else 'mp4'}"


def slot_of(t):
    """(the US Eastern day, the slot's hour) if t falls inside an open slot, else None."""
    e = t.astimezone(ET)
    for h in reversed(day_hours(e.date().isoformat())):   # the latest slot that has begun: slots sit 2 hours apart, inside the
        if h <= e.hour < h + SLOT_OPEN_HOURS:   # 3 hours one stays open
            return e.date().isoformat(), h
    return None


def still_slot_of(t):
    """(the US Eastern day, "HH:MM") if t falls inside a still's slot, else None."""
    e = t.astimezone(ET)
    for h, m in STILL_SLOTS_ET:
        start = e.replace(hour=h, minute=m, second=0, microsecond=0)
        if start <= e < start + dt.timedelta(minutes=STILL_OPEN_MINUTES):
            return e.date().isoformat(), f"{h}:{m:02d}"
    return None


def turn(t):
    """Whose turn it is: ("still", slot) inside a still's slot, ("reel", slot) inside a Reel's, (None, None) outside."""
    s = still_slot_of(t)
    if s:
        return "still", s
    r = slot_of(t)
    return ("reel", r) if r else (None, None)


def kind_of(p):
    return p.get("kind") or "reel"        # posts recorded before stills began carry no kind: they are all Reels


def next_film(brand, still=False, t=None):
    """The queue's next piece not yet posted: the next still when still is True, else the next Reel. A still with a
    `day` goes out only on that US Eastern day, and first on it."""
    done = {p["film"] for p in posted(brand)}
    left = [n for n in QUEUE[brand] if n not in done and is_still(brand, n) == still]
    if still:
        today = (t or now()).astimezone(ET).date().isoformat()
        day = {n: STILLS[brand][n].get("day") for n in left}
        left = [n for n in left if day[n] == today] + [n for n in left if not day[n]]
    else:
        t = t or now()
        plan = plan_of(brand, t.astimezone(ET).date().isoformat())
        if plan is not None:              # a planned day posts its own films in its own order, and nothing else
            return next((n for n in plan if n not in done and film_path(brand, n).exists()), None)
        pins, slot = PINS.get(brand, {}), slot_of(t)
        closed = lambda p: dt.datetime.combine(dt.date.fromisoformat(p[0]), dt.time(p[1]), ET) \
            + dt.timedelta(hours=SLOT_OPEN_HOURS) <= t
        left = [n for n in left if pins.get(n) == slot] + \
               [n for n in left if n not in pins or (pins[n] != slot and closed(pins[n]))]
    # A queued film whose file is not in the repo yet waits its turn instead of stopping the slot: on 2026-11-28 one
    # missing file (won-white-elephant) held back six Reel slots (owner, 2026-11-29: "I want 10 scheduled posts on
    # each platform everyday"). With no film ready at all, the first one is named so gates() says which file to add.
    ready = [n for n in left if film_path(brand, n).exists()]
    return (ready or left)[0] if left else None


def gates(brand, t=None, online=True):
    """Every reason nothing may go out now, as a list (empty: it may). A Reel slot posts the queue's next Reel, a
    still slot its next still."""
    t = t or now()
    why = []
    hist = posted(brand)
    kind, slot = turn(t)
    still = kind == "still"
    what = "still" if still else "Reel"
    name = next_film(brand, still, t)
    if charter.dial("SOCIAL_POST")[0] == "never":
        why.append("the SOCIAL_POST dial reads never")
    plan = None if still else plan_of(brand, t.astimezone(ET).date().isoformat())
    if not name:
        return why + ([f"today's {len(plan)} planned Reels are out (PLAN)"] if plan else
                      [f"the queue is empty: every {what} in QUEUE has been posted"])
    if not slot:
        why.append(f"no slot is open: it is {t.astimezone(ET):%H:%M} US Eastern and Reels go out at "
                   + " and ".join(f"{h}:00" for h in SLOTS_ET) + ", stills at "
                   + " and ".join(f"{h}:{m:02d}" for h, m in STILL_SLOTS_ET))
    elif any(p.get("slot") == list(slot) for p in hist):
        why.append(f"the {slot[1] if still else str(slot[1]) + ':00'} slot of {slot[0]} already has its {what}")
    elif not still and tuple(slot) in HELD:
        why.append(f"the {slot[1]}:00 slot of {slot[0]} is held for {HELD[tuple(slot)]}, posted by hand from the app")
    day =t.astimezone(ET).date().isoformat()
    cap = charter.limit("brand_stills_per_day" if still else "brand_reels_per_day")
    if plan:
        cap = min(cap, len(plan))
    if sum(p.get("slot", [None])[0] == day and kind_of(p) == ("still" if still else "reel") for p in hist) >= cap:
        why.append(f"{cap} {what}s already went out today (the charter's number)")
    gap = charter.limit("social_post_min_gap_minutes")
    if hist and (t - dt.datetime.fromisoformat(hist[-1]["at"])).total_seconds() < gap * 60:
        why.append(f"the last post went out under {gap} minutes ago")
    path = film_path(brand, name)
    if not path.exists():
        why.append(f"the film is not on this computer: {path.relative_to(HERE)} (copy it from footage/reels and commit "
                   "it, docs/reel-machine.md)")
    import pieces          # the piece stages (experts/CONTEXT.md); only the words are read, footage is not in git
    staged = pieces.gate(brand, name, 6, on_disk=False)
    if staged:
        why.append(f"{name} has not passed its six stages (experts/CONTEXT.md): " + "; ".join(staged))
    caption = caption_for(brand, name)
    if not caption:
        return why + [f"no caption on file for {name}: run python brand_post.py captions on the laptop and commit it"]
    if chr(8211) in caption or chr(8212) in caption:
        why.append("the caption holds a dash")
    if online and not why and is_still(brand, name):
        import urllib.request
        try:
            # The host answers 403 to Python's own name (read 2026-11-23: no still had gone out), 200 to a browser's.
            urllib.request.urlopen(urllib.request.Request(f"{FILMS_URL}/{name}.jpg", method="HEAD",
                                                          headers={"User-Agent": "Mozilla/5.0"}), timeout=20)
        except Exception as e:
            why.append(f"the still does not answer at {FILMS_URL}/{name}.jpg ({e}): deploy the films folder (see STILLS)")
    if online and not why:
        used = (call(brand, "GET", f"{BRANDS[brand]['ig']}/content_publishing_limit",
                     fields="quota_usage,config").get("data") or [{}])[0]
        if int(used.get("quota_usage") or 0) >= int((used.get("config") or {}).get("quota_total") or 1):
            why.append("Meta's own daily posting limit is used up")
        head = same_head(caption)
        live = call(brand, "GET", f"{BRANDS[brand]['ig']}/media", fields="caption", limit=50).get("data") or []
        if any(same_head(x.get("caption")) == head for x in live):
            why.append(f"a post with this caption is already live on @{BRANDS[brand]['handle']}: {name} may have "
                       "gone out without being recorded. Look at the account before posting again")
    return why


def publish(brand, kind, path, caption=None, ai=True):
    """One Reel or one Story from a local file, or one picture post from its public address, with the AI label when
    the picture is AI-made. Returns Meta's id for it."""
    ig = BRANDS[brand]["ig"]
    if kind == "IMAGE":
        box = call(brand, "POST", f"{ig}/media", image_url=f"{FILMS_URL}/{path.name}", caption=caption,
                   is_ai_generated="true" if ai else "false")["id"]
        wait(brand, box)
        return call(brand, "POST", f"{ig}/media_publish", creation_id=box)["id"]
    extra = {"caption": caption, "share_to_feed": "true"} if kind == "REELS" else {}
    box = call(brand, "POST", f"{ig}/media", media_type=kind, upload_type="resumable",
               is_ai_generated="true" if ai else "false", **extra)["id"]
    send_file(brand, box, path)
    wait(brand, box)
    return call(brand, "POST", f"{ig}/media_publish", creation_id=box)["id"]


# TikTok (charter tiktok_films_per_day): the same films in the same order, half an hour after each Reel slot, scheduled
# by hand in TikTok's own web upload in the owner's Chrome. This tool only says what goes next, when, from which file and
# under which words; it posts nothing. A film whose row in tiktok_posts.json carries "failed" counts as not out.
TIKTOK_RECORD = HERE / "product data" / "tiktok_posts.json"
# Off for the test of 2026-12-03 (owner "sure", 2026-11-29): every film since TikTok stopped showing ours in For You
# carried the price and Black Friday lines, so the test posts go out without them (calendar tiktok-shorts-accounts).
TIKTOK_PRICE_LINE = False


def tiktok_caption(brand, name, t=None):
    """The price line and "Link in bio." where Instagram has the comment ask (nothing answers a comment on TikTok;
    the format of 2026-11-24), the sale line while the sale runs, then the film's line, the AI line and the tags."""
    raw = with_voice(name, json.loads(captions_path(brand).read_text(encoding="utf-8")).get(name))
    paras = [p for p in (raw or "").split("\n\n") if "Link in bio." not in p and not p.startswith("Real buyers' own photos")]
    tag, sale = price_tag(t), (with_sale("x", t) or "").partition("\n\n")[2]
    if not TIKTOK_PRICE_LINE:
        tag = sale = ""
    return "\n\n".join([(f"{tag}. " if tag else "") + "Link in bio."] + ([sale] if sale else []) + paras)


def tiktok_file(brand, name):
    """TikTok's own cut (machine.py films <name> --tiktok: the ask reads "Link in bio"), or None when it is not made."""
    f = HERE / "footage" / "reels" / brand / "tiktok" / f"{name}.mp4"
    return f if f.exists() and f.stat().st_size > 10000 else None


def tiktok_times(per_day=None):
    """TikTok's posting times as (hour, minute), US Eastern. At 6 a day, half past each Reel hour. Above 6 (owner "Yes 1
    and 2", 2026-11-26: TikTok at 10 to 20 a day), the day from 7:00 AM to 11:30 PM split evenly, to the minute."""
    n = int(per_day or charter.limit("tiktok_films_per_day"))
    if n <= len(SIX_SLOTS_ET):
        return [(h, 30) for h in SIX_SLOTS_ET[:n]]
    step = (23 * 60 + 30 - 7 * 60) / (n - 1)
    return [divmod(round(7 * 60 + i * step), 60) for i in range(n)]


def tiktok_plan(brand, n=6, t=None, rows=None):
    """The next n films for TikTok as (film, when in UTC, file or None, caption): QUEUE order, no stills, none that is
    out or waiting there, each in the next free slot at least 20 minutes on."""
    t = t or now()
    rows = json.loads(TIKTOK_RECORD.read_text(encoding="utf-8")).get(brand, []) if rows is None else rows
    live = [r for r in rows if not r.get("failed")]
    out, taken = {r["film"] for r in live}, {r.get("scheduled_for") for r in live}
    films = owed(brand, "tiktok", out)
    plan, day = [], t.astimezone(ET).date()
    while len(plan) < min(n, len(films)):
        for h, m in tiktok_times():
            at = dt.datetime.combine(day, dt.time(h, m), ET).astimezone(dt.timezone.utc)
            if at > t + dt.timedelta(minutes=20) and at.isoformat() not in taken and len(plan) < min(n, len(films)):
                name = films[len(plan)]
                plan.append((name, at, tiktok_file(brand, name), tiktok_caption(brand, name, at)))
        day += dt.timedelta(days=1)
    return plan


# YouTube Shorts (charter youtube_shorts_per_day, owner "Yes" to matching all platforms, 2026-11-28): the films already
# out on Instagram, in QUEUE order, uploaded by Claude in YouTube Studio in the owner's Chrome. Like TikTok, this tool
# only says what goes next and under which words; it posts nothing. product data/youtube_posts.json is the record.
YOUTUBE_RECORD = HERE / "product data" / "youtube_posts.json"
# Each brand's channel, link and words. A link's ?src=yt is counted apart (owner "Yes 1-8", 2026-11-29). Up Again
# (q-0201, owner "Yes" to start on YouTube Shorts with buyer words, 2026-12-07): the title opens with what buyers type,
# the description says what the steps are in their words; facts from the page, no rating, no health claim. Its own
# channel and key (env names end in _UP_AGAIN): the mask channel's key must never post a dog film.
YT = {"old-man-winter": dict(channel="@OldManWinterCo", key="", category="22", link="https://oldmanwinterco.pages.dev/masks/?src=yt",
                             title="{line}", about="Grumpy old man ski masks. One for you, two for your crew.",
                             terms="Free US shipping, 30 day refund.", tags="#shorts #skimask #skiing #giftsforhim"),
      "up-again": dict(channel="Up Again", key="_UP_AGAIN", category="15", link="https://upagaindogs.com/?src=yt",
                       title="Dog stairs for older dogs: {hook}",
                       about=("Bed steps for small old dogs (up to 25 lb) who can't jump onto the bed anymore. Four wide foam "
                              "steps, 18 inches to the top, for beds up to about 23 inches. The cover zips off and goes in "
                              "the wash, and the non slip bottom stays put on wood and tile."),
                       terms="Free US shipping. Your dog uses them within 14 days, or your money back. Keep the steps.",
                       tags="#shorts #seniordog #dogstairs #olddog")}


def youtube_file(brand, name):
    """YouTube's own cut (machine.py films <name> --youtube: the ask reads "Link on our channel"), or None when it is
    not made. A Short has no bio and its description link cannot be tapped, so the TikTok and Instagram cuts ("Link in
    bio", "Comment MASK") point nowhere there (2026-11-29: 8 of the first 10 Shorts said "Link in bio", 2 "Comment
    MASK")."""
    f = HERE / "footage" / "reels" / brand / "youtube" / f"{name}.mp4"
    return f if f.exists() and f.stat().st_size > 10000 else None


def youtube_link(brand, name):
    """The Short's shop link. Up Again's ?src=yt becomes ?src=y<code> with the film's three digit code from
    filmcodes' codes file; a film without a code keeps ?src=yt."""
    link = YT[brand]["link"]
    if brand != "up-again":
        return link
    import filmcodes                           # filmcodes imports this module, so it is read here
    code = next((c["code"] for c in filmcodes._load(filmcodes.CODES) if c["film"] == name), "")
    return link.replace("?src=yt", "?src=y" + code) if re.fullmatch(r"\d{3}", code) else link


def youtube_words(brand, name):
    """(title, description) for a Short: the film's own line + #shorts; the line, the shop link, shipping and refund,
    the film's AI line, four tags."""
    y = YT[brand]
    if captions_path(brand).exists():          # films made by machine.py
        raw = with_voice(name, json.loads(captions_path(brand).read_text(encoding="utf-8")).get(name)) or ""
    else:                                      # films made by hand (Up Again): the caption they went out with
        rows = json.loads((HERE / "product data" / "reel_schedule.json").read_text(encoding="utf-8"))["entries"]
        raw = next((r["caption"] for r in rows if r["brand"] == brand and r["film"] == name), "")
    if not raw.strip():
        return "", ""                          # no caption on file: youtube_upload refuses it
    paras = [p.strip() for p in raw.split("\n\n") if p.strip()]
    line = paras[0].split("\n")[0]
    # the film's own line without Up Again's photo note, an AI note or tags (the description keeps them all)
    hook = re.sub(r"\s*The last photo is .*$|\s*\(AI-made[^)]*\)|\s*#\S+", "", line).strip()
    ai = next((p for p in paras if p.startswith(("AI-made", "Nothing here is AI-made"))), "")
    title = y["title"].format(line=line, hook=hook)
    if y["title"] == "{line}":                 # the mask channel's titles as they were (cut at 88 characters)
        title = title[:88]
    elif len(title) > 88:                      # end on a whole sentence if one fits, else a whole word
        cut = title[:89]
        end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
        title = cut[:end + 1] if end > 40 else cut.rsplit(" ", 1)[0].rstrip(",:;")
    title = (title + " #shorts").strip()
    desc = "\n\n".join(x for x in [line, y["about"] + "\nShop: the link on our channel page, " + youtube_link(brand, name),
                                   y["terms"], ai, y["tags"]] if x)
    return title, desc


def youtube_hours(n=None):
    """The US Eastern hours a Short is released at: the charter's number of them, spread evenly over the Reel hours
    (4 a day: 8 AM, 1 PM, 5 PM, 10 PM; owner "yes", 2026-11-29, after bulk uploads did worse)."""
    return spread_hours(int(n or charter.limit("youtube_shorts_per_day")))


def youtube_times(t, taken, k):
    """The next k release times for Shorts, as UTC datetimes: the Reel hours of SLOTS_ET on the hour, US Eastern, at
    least 30 minutes after t, one Short a slot, skipping times already taken (owner "Yes", 2026-11-29: scheduled across
    the day in Studio, not all at once)."""
    out, day = [], t.astimezone(ET).date()
    while len(out) < k:
        for h in youtube_hours():
            at = dt.datetime.combine(day, dt.time(h, 0), ET).astimezone(dt.timezone.utc)
            if at >= t + dt.timedelta(minutes=30) and at.isoformat() not in taken and len(out) < k:
                out.append(at)
        day += dt.timedelta(days=1)
    return out


def youtube_plan(brand, n=10, t=None, rows=None):
    """The next n films for YouTube: out on Instagram, not yet on YouTube, best first, each with its release time.
    (film, file, title, words, when in UTC). Rows uploaded with a release time carry it as "scheduled_for"."""
    if rows is None:
        rows = json.loads(YOUTUBE_RECORD.read_text(encoding="utf-8")).get(brand, []) if YOUTUBE_RECORD.exists() else []
    done = {r["film"] for r in rows if not r.get("failed")}
    taken = {r.get("scheduled_for") for r in rows if not r.get("failed")}
    films = [f for f in owed(brand, "youtube", done)                         # best first (the brief of 2026-11-27, move 9)
             if f in QUEUE[brand] or not QUEUE[brand]]      # Up Again has no queue: its films are made and posted by hand
    files = {name: youtube_file(brand, name) for name in films}
    ready = [f for f in films if files[f]][:n]      # a film with no YouTube cut takes no release time
    when = dict(zip(ready, youtube_times(t or now(), taken, len(ready))))
    return [(name, files[name], *youtube_words(brand, name), when.get(name))   # file None: cut it first (--youtube)
            for name in films[:n]]


YT_SCOPES = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"


def yt_env(brand):
    """The .env names of a brand's YouTube keys: YOUTUBE_CLIENT_ID, _CLIENT_SECRET, _REFRESH_TOKEN, each ending in the
    brand's YT key (nothing for the mask channel, _UP_AGAIN for Up Again). A Google key belongs to one channel."""
    return [f"YOUTUBE_{k}{YT[brand]['key']}" for k in ("CLIENT_ID", "CLIENT_SECRET", "REFRESH_TOKEN")]


def youtube_save_token(client_json, brand=BRAND_DEFAULT):
    """One time per channel, on the laptop (owner "Now", 2026-11-29): read the client file Google gave the owner
    (Desktop app), open Google's permission page in the browser, catch the answer on this computer, and write the
    brand's three YouTube keys (yt_env) into .env. Prints nothing secret."""
    import http.server
    import requests
    import webbrowser
    c = json.loads(Path(client_json).read_text(encoding="utf-8"))["installed"]
    got = {}

    class Catch(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            got.update(urllib.parse.parse_qsl(urllib.parse.urlparse(self.path).query))
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Done. You can close this tab and go back to Claude.")

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), Catch)
    back = f"http://127.0.0.1:{srv.server_port}"
    webbrowser.open("https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": c["client_id"], "redirect_uri": back, "response_type": "code", "scope": YT_SCOPES,
        "access_type": "offline", "prompt": "consent"}))
    print(f"Google's permission page is open in the browser: choose the {YT[brand]['channel']} channel and allow.")
    while "code" not in got and "error" not in got:
        srv.handle_request()
    if "code" not in got:
        raise SystemExit(f"Google did not give permission: {got.get('error')}")
    tok = requests.post("https://oauth2.googleapis.com/token", data={
        "code": got["code"], "client_id": c["client_id"], "client_secret": c["client_secret"], "redirect_uri": back,
        "grant_type": "authorization_code"}, timeout=30).json()
    if "refresh_token" not in tok:
        raise SystemExit(f"Google gave no lasting key: {tok.get('error_description') or tok.get('error') or 'no refresh_token'}")
    env = HERE / ".env"
    names = yt_env(brand)
    keep = [l for l in env.read_text(encoding="utf-8").splitlines() if not l.startswith(tuple(n + "=" for n in names))]
    keep += [f"{n}={v}" for n, v in zip(names, (c["client_id"], c["client_secret"], tok["refresh_token"]))]
    env.write_text("\n".join(keep) + "\n", encoding="utf-8")
    print(f"YouTube keys for {YT[brand]['channel']} saved in .env. Now delete the downloaded client file.")


def youtube_key(brand):
    """A short-lived access key for the brand's channel from its stored one (yt_env, in .env or the environment)."""
    import requests
    cid, sec, ref = (os.environ[n] for n in yt_env(brand))
    tok = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": cid, "client_secret": sec, "refresh_token": ref, "grant_type": "refresh_token"}, timeout=30).json()
    if "access_token" not in tok:      # in Google's "Testing" mode the stored key ends after about 7 days
        raise Stop(f"YouTube refused the stored key ({tok.get('error')}): the owner runs python brand_post.py "
                   f"youtube-auth <client file> --brand={brand} again")
    return {"Authorization": "Bearer " + tok["access_token"]}


def youtube_read(brand):
    """Each Short's exact view count from YouTube into the record (views, read_at). Returns how many were read."""
    import requests
    d = json.loads(YOUTUBE_RECORD.read_text(encoding="utf-8"))
    rows = {r["url"].rstrip("/").rsplit("/", 1)[-1]: r for r in d.get(brand, []) if r.get("url") and not r.get("failed")}
    ids, key, n = list(rows), youtube_key(brand), 0
    for i in range(0, len(ids), 50):
        got = requests.get("https://www.googleapis.com/youtube/v3/videos", headers=key, timeout=30,
                           params={"part": "statistics", "id": ",".join(ids[i:i + 50])}).json()
        for v in got.get("items", []):
            r = rows[v["id"]]
            r["views"], r["read_at"] = int(v["statistics"].get("viewCount") or 0), now().isoformat()
            r.pop("views_as_shown", None)
            n += 1
    YOUTUBE_RECORD.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return n


def youtube_source(brand, name):
    """The YouTube cut as a file: on this computer, or fetched from the films site (FILMS_URL/youtube/) where a cloud run
    has no footage folder. None when neither has it."""
    f = youtube_file(brand, name)
    if f:
        return f
    import tempfile
    try:
        req = urllib.request.Request(f"{FILMS_URL}/youtube/{name}.mp4", headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=120).read()
    except Exception:
        return None
    if len(data) < 10000:
        return None
    f = Path(tempfile.gettempdir()) / f"yt-{name}.mp4"
    f.write_bytes(data)
    return f


def youtube_upload(brand, name, when=None):
    """Upload one Short through Google's own upload method (owner "Now", 2026-11-29; public is allowed for a project
    Google has not reviewed, read on its page the same day). With `when` it is held private and released at that time.
    The AI label is set where the film's words say AI-made. Writes the record and the ledger; returns the video id."""
    import journal
    import requests
    f = youtube_source(brand, name)
    if not f:
        raise Stop(f"{name} has no YouTube cut here or on the films site")
    title, desc = youtube_words(brand, name)
    if not title:
        raise Stop(f"{name} has no caption on file, so no YouTube words")
    ai = "AI-made" in desc
    status = {"privacyStatus": "private" if when else "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": ai}
    if when:
        status["publishAt"] = when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    key = youtube_key(brand)
    start = requests.post("https://www.googleapis.com/upload/youtube/v3/videos", headers=key, timeout=60,
                          params={"uploadType": "resumable", "part": "snippet,status"},
                          json={"snippet": {"title": title, "description": desc, "categoryId": YT[brand]["category"]}, "status": status})
    if "Location" not in start.headers:
        raise Stop(f"YouTube did not open an upload for {name}: {start.text[:300]}")
    done = requests.put(start.headers["Location"], headers={**key, "Content-Type": "video/mp4"}, data=f.read_bytes(),
                        timeout=600).json()
    if "id" not in done:
        raise Stop(f"YouTube did not take {name}: {str(done)[:300]}")
    d = json.loads(YOUTUBE_RECORD.read_text(encoding="utf-8")) if YOUTUBE_RECORD.exists() else {}
    row = {"film": name, "at": now().isoformat(), "via": "YouTube's upload method, by brand_post.py", "title": title,
           "url": f"https://youtube.com/shorts/{done['id']}", "ai_label": ai, "cut": "youtube (Link on our channel)"}
    if when:
        row["scheduled_for"] = when.isoformat()
    d.setdefault(brand, []).append(row)
    YOUTUBE_RECORD.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    journal.record("SOCIAL_POST", BRANDS[brand]["key"], f"uploaded Short {name} on {YT[brand]['channel']}: {row['url']}"
                   + (f", released {status['publishAt']}" if when else ""),
                   "owner 'Yes. Start working', 2026-11-28 (charter youtube_shorts_per_day); by itself: owner 'Now', 2026-11-29",
                   f"delete it in YouTube Studio: {row['url']}", metric="views", window_days=3)
    return done["id"]


def youtube_due(brand):
    """The routine's YouTube step: at most one Short a run, under the charter's number for its release day, never a stop
    for the Instagram run. Does nothing where the keys are not in the environment."""
    if not all(os.environ.get(n) for n in yt_env(brand)):
        return
    try:
        rows = json.loads(YOUTUBE_RECORD.read_text(encoding="utf-8")).get(brand, []) if YOUTUBE_RECORD.exists() else []
        for name, f, _, _, when in youtube_plan(brand, 10):
            if when is None:
                continue
            day = when.astimezone(ET).date()
            same = sum(1 for r in rows if not r.get("failed") and r.get("scheduled_for")
                       and dt.datetime.fromisoformat(r["scheduled_for"]).astimezone(ET).date() == day)
            if same >= int(charter.limit("youtube_shorts_per_day")):
                return
            print(f"YOUTUBE out: {name} https://youtube.com/shorts/{youtube_upload(brand, name, when)} (released {when:%Y-%m-%d %H:%M} UTC)")
            return
    except (SystemExit, Exception) as e:          # YouTube failing must not stop the Instagram posting
        print(f"YOUTUBE step failed: {e}")


def link_file(brand, name):
    """The "link" cut (machine.py films <name> --link: the ask reads "Want one? Tap the link"), for Facebook, Threads and
    Pinterest, where the post itself carries the link (owner "do what you can. go", 2026-11-29). None when not made."""
    f = HERE / "footage" / "reels" / brand / "link" / f"{name}.mp4"
    return f if f.exists() and f.stat().st_size > 10000 else None


# Threads (charter threads_posts_per_day; owner "Yes. Start working", 2026-11-28; the token waits on the owner adding the
# Threads use case to the Meta app). Every Threads post carries a tappable link (Meta's developer pages): one tap to the
# page. The film must be at a public address: the "link" cut, deployed under films/link/ on FILMS_URL.
THREADS = "https://graph.threads.net/v1.0/"
TH_LINK = "https://oldmanwinterco.pages.dev/masks/?src=th"
TH_REDIRECT = "https://oldmanwinterco.pages.dev/"


def threads_auth_url():
    """The page the owner opens once to let the app post on @oldmanwinterco's Threads (THREADS_APP_ID in .env)."""
    q = urllib.parse.urlencode({"client_id": os.environ["THREADS_APP_ID"], "redirect_uri": TH_REDIRECT,
                                "scope": "threads_basic,threads_content_publish", "response_type": "code"})
    return "https://threads.net/oauth/authorize?" + q


def threads_save_token(code):
    """Swap the one-time code from the permission page for a 60 day key, and write THREADS_TOKEN and THREADS_USER_ID into
    .env. Prints nothing secret."""
    import requests
    short = requests.post("https://graph.threads.net/oauth/access_token", data={
        "client_id": os.environ["THREADS_APP_ID"], "client_secret": os.environ["THREADS_APP_SECRET"],
        "grant_type": "authorization_code", "redirect_uri": TH_REDIRECT, "code": code.split("#")[0]}, timeout=30).json()
    if "access_token" not in short:
        raise SystemExit(f"Threads refused the code: {short.get('error_message') or short}")
    long = requests.get("https://graph.threads.net/access_token", params={
        "grant_type": "th_exchange_token", "client_secret": os.environ["THREADS_APP_SECRET"],
        "access_token": short["access_token"]}, timeout=30).json()
    env = HERE / ".env"
    lines = [l for l in env.read_text(encoding="utf-8").splitlines() if not l.startswith(("THREADS_TOKEN=", "THREADS_USER_ID="))]
    lines += [f"THREADS_TOKEN={long.get('access_token') or short['access_token']}", f"THREADS_USER_ID={short['user_id']}"]
    env.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"THREADS key saved for user {short['user_id']}, good for about {int(long.get('expires_in', 3600)) // 86400} days")


def threads_text(name):
    """The Threads post: the film's own line, the link, shipping, the AI line (Threads posts may carry up to 5 links)."""
    raw = with_voice(name, json.loads(captions_path("old-man-winter").read_text(encoding="utf-8")).get(name)) or ""
    paras = [p.strip() for p in raw.split("\n\n") if p.strip()]
    line = paras[0].split("\n")[0] if paras else ""
    ai = next((p for p in paras if p.startswith(("AI-made", "Nothing here is AI-made"))), "")
    return "\n\n".join(x for x in [line, "Get yours: " + TH_LINK, "Free US shipping, 30 day refund.", ai] if x)[:500]


def threads_post(name, video_url, text):
    """One video post on Threads: make the container, wait for Threads to fetch the film, publish. Returns the post id."""
    import requests
    uid, tok = os.environ["THREADS_USER_ID"], os.environ["THREADS_TOKEN"]
    box = requests.post(f"{THREADS}{uid}/threads", params={"media_type": "VIDEO", "video_url": video_url, "text": text,
                                                           "access_token": tok}, timeout=60).json()
    if "id" not in box:
        raise SystemExit(f"Threads refused {name}: {box}")
    for _ in range(40):
        st = requests.get(f"{THREADS}{box['id']}", params={"fields": "status,error_message", "access_token": tok},
                          timeout=30).json()
        if st.get("status") == "FINISHED":
            break
        if st.get("status") in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Threads could not take {name}: {st}")
        time.sleep(15)
    out = requests.post(f"{THREADS}{uid}/threads_publish", params={"creation_id": box["id"], "access_token": tok},
                        timeout=60).json()
    if "id" not in out:
        raise SystemExit(f"Threads did not publish {name}: {out}")
    return out["id"]


TH_RECORD = HERE / "product data" / "threads_posts.json"


def threads_publish(brand, name):
    """Post one film's link cut on Threads, write it to threads_posts.json and the ledger. Returns the post id."""
    import journal
    url = f"{FILMS_URL}/link/{name}.mp4"
    pid = threads_post(name, url, threads_text(name))
    d = json.loads(TH_RECORD.read_text(encoding="utf-8")) if TH_RECORD.exists() else {}
    d.setdefault(brand, []).append({"film": name, "at": now().isoformat(), "id": pid, "video": url})
    TH_RECORD.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    journal.record("SOCIAL_POST", BRANDS[brand]["key"], f"posted {name} on Threads (post {pid})",
                   "owner 'Yes. Start working', 2026-11-28 (Threads, charter threads_posts_per_day); 'do what you can. go', "
                   "2026-11-29", "delete it in the Threads app", metric="views", window_days=3)
    return pid


def threads_next(brand, t=None, rows=None, ready=None):
    """The film Threads should get in this run, or None: under the charter's number for the US Eastern day, at least an
    hour after the last one, out on Instagram already, not yet on Threads, best Instagram views first, its link cut
    answering at FILMS_URL/link/ (ready(name) checks that; the self test passes its own)."""
    t = t or now()
    if rows is None:
        rows = json.loads(TH_RECORD.read_text(encoding="utf-8")).get(brand, []) if TH_RECORD.exists() else []
    day = t.astimezone(ET).date()
    if sum(1 for r in rows if dt.datetime.fromisoformat(r["at"]).astimezone(ET).date() == day) >= \
            int(charter.limit("threads_posts_per_day")):
        return None
    if rows and t - dt.datetime.fromisoformat(rows[-1]["at"]) < dt.timedelta(minutes=60):
        return None
    if ready is None:
        def ready(name):
            try:
                # The host answers 403 to Python's own name and 200 to a browser's (as for the stills, gates()):
                # without this header no film ever read as ready and the daily run posted nothing on Threads.
                urllib.request.urlopen(urllib.request.Request(f"{FILMS_URL}/link/{name}.mp4", method="HEAD",
                                                              headers={"User-Agent": "Mozilla/5.0"}), timeout=20)
                return True
            except Exception:
                return False
    return next((f for f in owed(brand, "threads", {r["film"] for r in rows}) if ready(f)), None)


def threads_due(brand):
    """The daily run's Threads step: one film at most, and never a stop for the Instagram run."""
    if not os.environ.get("THREADS_TOKEN"):
        return
    try:
        name = threads_next(brand)
        if name:
            print(f"THREADS out: {name} {threads_publish(brand, name)}")
    except (SystemExit, Exception) as e:          # Threads failing must not stop the Instagram posting
        print(f"THREADS step failed: {e}")


FB_LINK = "Get yours: https://oldmanwinterco.pages.dev/?src=fb"   # takes the place of ASK on Facebook


def facebook_caption(caption):
    """Facebook has no bio, and a Reel's description there may carry a real link (owner "yes Facebook link",
    2026-11-23): the ask becomes the mask page's address, tagged fb so its visits are counted apart."""
    cap = caption or ""
    for word in set(FILM_WORD.values()):           # a film's own word (GIFT, REAL) is answered on Instagram only
        cap = cap.replace(ASK.replace("MASK", word, 1), ASK)
    return cap.replace(ASK + " 3 pack", FB_LINK + "\n3 pack").replace(ASK, FB_LINK)   # the price takes its own line under the link


def facebook_reel(brand, path, caption, ai=False):
    """The same film as a Facebook Reel on the brand Page (owner "Yes", 2026-11-22, a 14 day test after
    research/findings/2026-11-22-q-0004.md: Meta allows the same content on your own Pages). Meta's three steps:
    start, upload the file, finish with the caption. ai: Meta's own AI label (is_ai_generated, on Facebook Page Reels
    since June 2026, docs/marketing/meta.md; meta_post.fb_reel sends it the same way). Returns Facebook's id."""
    page = BRANDS[brand]["page"]
    caption = facebook_caption(caption)
    vid = call(brand, "POST", f"{page}/video_reels", upload_phase="start")["video_id"]
    send_file(brand, vid, path, route="video-upload")
    call(brand, "POST", f"{page}/video_reels", upload_phase="finish", video_id=vid, video_state="PUBLISHED",
         description=caption, **({"is_ai_generated": "true"} if ai else {}))
    return vid


def facebook_room(rows, day):
    """Whether one more Facebook Reel fits today (US Eastern), under the charter's facebook_reels_per_day. The stills
    on the Page are not Reels and do not count."""
    return sum(1 for p in rows if p.get("fb") and kind_of(p) == "reel" and (p.get("slot") or [None])[0] == day) < \
        charter.limit("facebook_reels_per_day")


def facebook_photo(brand, name, caption):
    """The still as a photo post on the brand Page (owner "Yes", 2026-11-24), from the same public address the
    Instagram post used, with the Facebook caption (the link in place of the ask). Returns Facebook's photo id."""
    return call(brand, "POST", f"{BRANDS[brand]['page']}/photos", url=f"{FILMS_URL}/{name}.jpg",
                caption=facebook_caption(caption), published="true")["id"]


# ONE PROCESS, FIVE CHANNELS (owner, 2026-11-29: "Make the posting process for all platforms more abstract. I feel like
# it's unsynced"). A film goes out on Instagram first, and every other channel owes each film Instagram has had.
# Everything a channel differs in is one row here: its number in the charter, who posts it, the order it takes films in
# ("queue": the queue's order; "best": most Instagram views first; "proven": first the queued films Instagram has not had
# yet whose opening scene has won there, then best), its own cut of the film (None: Instagram's file),
# its record, and a date before which nothing new is scheduled. `python brand_post.py board` reads them side by side.
CHANNELS = {
    "instagram": dict(per_day="brand_reels_per_day", how="by itself (the cloud routine)", order="queue", cut=None),
    "facebook": dict(per_day="facebook_reels_per_day", how="by itself, with each Instagram Reel", order="best",
                     cut=link_file),
    "tiktok": dict(per_day="tiktok_films_per_day", how="by hand: TikTok Studio in the owner's Chrome", order="queue",
                   cut=tiktok_file, record=TIKTOK_RECORD, hold=dt.date(2026, 12, 3)),   # owner "sure", 2026-11-29
    "youtube": dict(per_day="youtube_shorts_per_day", how="by itself where the keys and the cut are (the laptop today); else by hand in YouTube Studio",
                    order="proven",                                  # owner "yes", 2026-11-29: all 6 YouTube wins are on those scenes
                    cut=youtube_file, record=YOUTUBE_RECORD),
    "threads": dict(per_day="threads_posts_per_day", how="by itself, one a run", order="best", cut=link_file,
                    record=TH_RECORD),
}


def out_on(brand, channel):
    """{film: its row} for every Reel out or scheduled on a channel. A row marked failed is not out."""
    rec = CHANNELS[channel].get("record")
    if rec:
        rows = json.loads(rec.read_text(encoding="utf-8")).get(brand, []) if rec.exists() else []
    else:
        rows = [p for p in posted(brand) if kind_of(p) == "reel" and (channel == "instagram" or p.get("fb"))]
    return {r["film"]: r for r in rows if not r.get("failed")}


def owed(brand, channel, done=None):
    """The films a channel has not had yet, in that channel's order: the queue's, or the films out on Instagram with
    the most viewed first. done: the films already out there (default: read from the channel's record)."""
    done = out_on(brand, channel) if done is None else done
    if CHANNELS[channel]["order"] == "queue":
        return [f for f in QUEUE[brand] if f not in done and not is_still(brand, f)]
    views = {p["film"]: p.get("views") or 0 for p in posted(brand)}
    best = sorted((f for f in views if f not in done and not is_still(brand, f)), key=lambda f: -views[f])
    if CHANNELS[channel]["order"] != "proven":
        return best
    won, first = won_scenes(brand)      # the queued films on a winning scene that Instagram has not had yet go first
    lead = [f for f in QUEUE[brand] if first.get(f) in won and f not in done and f not in views and not is_still(brand, f)]
    return lead + best


def won_scenes(brand):
    """(the opening scenes whose films passed WIN_VIEWS on Instagram, {film: its opening scene}). Both empty where the
    Reel tool cannot load (a cloud run without the sound library): the order then falls back to best first."""
    try:
        first = {f["name"]: f["parts"][0]["scene"] for f in machine().FILMS[brand]}
    except Exception:
        return set(), {}
    return {first.get(p["film"]) for p in posted(brand) if (p.get("views") or 0) > WIN_VIEWS} - {None}, first


def board(brand, today=None):
    """Every channel in one shape: how it posts, its number a day, how many films are out, how many films that are out
    on Instagram it still owes, its next three (a film whose cut is not made is marked), its most viewed film where the
    record holds views, and its hold date while that is ahead."""
    today = today or now().astimezone(ET).date()
    ig = set(out_on(brand, "instagram"))
    rows = []
    for name, c in CHANNELS.items():
        out = out_on(brand, name)
        nxt = owed(brand, name, out)
        best = max(out.values(), key=lambda r: r.get("views") or 0, default={})
        rows.append({"channel": name, "how": c["how"], "per_day": int(charter.limit(c["per_day"])), "out": len(out),
                     "behind": len(nxt) if name == "instagram" else len(ig - set(out)),
                     # Facebook takes a film only together with a new Instagram Reel, so it has no "next" of its own,
                     # and its rows are Instagram's rows: the views on them are Instagram's.
                     "next": [] if name == "facebook" else
                             [f + ("" if not c["cut"] or c["cut"](brand, f) else " (not cut)") for f in nxt[:3]],
                     "best": (best["film"], best["views"]) if best.get("views") and name != "facebook" else None,
                     "hold": c.get("hold") if c.get("hold") and c["hold"] > today else None})
    return rows


def board_line(brand):
    """One line for the daily message: each channel's films out and how far it is behind Instagram."""
    return "; ".join(f"{r['channel']} {r['out']} out" + (f", {r['behind']} behind" if r["channel"] != "instagram" else
                                                        f", {r['behind']} queued")
                     + (f", paused to {r['hold']}" if r["hold"] else "")
                     + (f", best {r['best'][1]:,} views" if r["best"] else "") for r in board(brand)) \
        + " (python brand_post.py board)"


def board_report(brand):
    for r in board(brand):
        print(f"{r['channel'].upper():<10} {r['per_day']} a day, {r['how']}" + (f"; PAUSED until {r['hold']}" if r["hold"] else ""))
        print(f"           out: {r['out']} films; " + (f"{r['behind']} left in the queue" if r["channel"] == "instagram"
              else f"{r['behind']} films that are on Instagram are not here yet")
              + (f"; most viewed: {r['best'][0]}, {r['best'][1]:,} views" if r["best"] else "; views not in the record"))
        print("           next: " + (", ".join(r["next"]) or ("each new Instagram Reel" if r["channel"] == "facebook" else "nothing")))
    return 0


def post(brand):
    import journal
    t = now()
    kind, slot = turn(t)
    name = next_film(brand, kind == "still")
    caption = caption_for(brand, name)
    path = film_path(brand, name)
    still = is_still(brand, name)
    mid = (publish(brand, "IMAGE", path, caption, ai=STILLS[brand][name]["ai"]) if still
           else publish(brand, "REELS", path, caption))
    seen = call(brand, "GET", mid, fields="permalink,is_ai_generated")
    entry = {"film": name, "at": t.isoformat(), "slot": list(slot), "id": mid, "url": seen.get("permalink"),
             "ai_label": seen.get("is_ai_generated") is True, "kind": "still" if still else "reel"}
    if sale_frame(t):
        entry["sale_frame"] = sale_frame(t)                                     # the loss or gain test, on its row
    if proof_day(t) is not None and caption and ASK in caption.split("\n\n")[0]:
        entry["proof"] = proof_day(t)                                           # the rating line test, on its row
    data = load()
    data.setdefault(brand, []).append(entry)
    RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")       # saved before anything else can fail
    journal.record("SOCIAL_POST", BRANDS[brand]["key"], f"posted {'still' if still else 'Reel'} {name} on @{BRANDS[brand]['handle']}: {entry['url']}",
                   "owner 'yes plan' 2026-11-16; how many a day: charter brand_reels_per_day",
                   f"remove by hand in the Instagram app (no delete for apps): {entry['url']}",
                   metric="views", window_days=3)
    print(f"POSTED {name}: {entry['url']}" + ("" if entry["ai_label"] or (still and not STILLS[brand][name]["ai"])
                                             else "  WITHOUT the AI label: add it in the app now"))
    if not still and facebook_room(data[brand], slot[0]):                       # the Instagram Reel is live either way
        try:
            entry["fb"] = facebook_reel(brand, link_file(brand, name) or path, caption, ai=bool(entry.get("ai_label")))   # "Tap the link" cut if made
            print(f"FACEBOOK REEL out: video {entry['fb']}")
            journal.record("SOCIAL_POST", BRANDS[brand]["key"], f"posted Facebook Reel {name} on the Page "
                           f"{BRANDS[brand]['page']} (video {entry['fb']})",
                           "owner 'Yes', 2026-11-22: the same films as Facebook Reels, a 14 day test; how many a day: "
                           "charter facebook_reels_per_day",
                           f"delete video {entry['fb']} on the Page (Meta Business Suite, or DELETE /{entry['fb']} with "
                           "the Page key)", metric="views", window_days=3)
        except Exception as e:
            entry["fb_error"] = str(e)
            print(f"The Facebook Reel did not go out: {e}")
        RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    if still:                                                                   # the Instagram still is live either way
        try:
            entry["fb"] = facebook_photo(brand, name, caption)
            print(f"FACEBOOK PHOTO out: {entry['fb']}")
            journal.record("SOCIAL_POST", BRANDS[brand]["key"], f"posted Facebook photo {name} on the Page "
                           f"{BRANDS[brand]['page']} (photo {entry['fb']})",
                           "owner 'Yes', 2026-11-24: the stills go to the Facebook Page too; how many a day: charter "
                           "brand_stills_per_day",
                           f"delete photo {entry['fb']} on the Page (Meta Business Suite, or DELETE /{entry['fb']} with "
                           "the Page key)", metric="views", window_days=3)
        except Exception as e:
            entry["fb_error"] = str(e)
            print(f"The Facebook photo did not go out: {e}")
        RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    if slot[1] == STORY_ET and not still:              # the day's Story: the selling card (owner "Yes, go live", 2026-11-23)
        try:
            card = story_card(t)
            if card is None:
                raise Stop("no price in the page record, so no card")
            entry["story"], entry["story_card"] = send_story(brand, still_film(card)), card.name
            if sale_frame(t):
                entry["story_frame"] = sale_frame(t)
            print(f"STORY out: the selling card {card.name} ({entry['story']})")
        except Exception as e:                                                    # the Reel is live either way
            entry["story_error"] = str(e)
            print(f"The Story did not go out: {e}")
        RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return entry


STORIES = HERE / "product data" / "brand_stories.json"     # its own file, so it never collides with the Reels' record


def still_film(src):
    """A JPEG as a 5 second still film: Meta takes a Story picture only from a public web address, and a film from
    the file itself."""
    import tempfile
    import imageio_ffmpeg
    film = Path(tempfile.gettempdir()) / (Path(src).stem + ".mp4")
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-loop", "1", "-i", str(src),
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-t", "5", "-r", "30",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart",
                    str(film)], check=True)
    return film


def send_story(brand, film):
    """One Story from a film file, with no AI label (the cards are words and real photos). Returns Meta's id."""
    ig = BRANDS[brand]["ig"]
    box = call(brand, "POST", f"{ig}/media", media_type="STORIES", upload_type="resumable")["id"]
    send_file(brand, box, film)
    wait(brand, box)
    return call(brand, "POST", f"{ig}/media_publish", creation_id=box)["id"]


def story(brand, picture, commit=False, why="owner 'Yes, go ahead' 2026-11-16: the profile kit's Story cards, for the Highlights"):
    """One Story card (a JPEG from brand/drafts/<brand>/instagram/) as a 5 second still film, sent as a file.
    Meta takes a Story picture only from a public web address, and a film from the file itself, so the card
    goes up as a film. No AI label: the cards are words and the real product photo. For the profile's Highlights
    (owner, 2026-11-16: "Yes, go ahead"); the day's selling Story is post()'s."""
    import journal
    src = Path(picture)
    done = json.loads(STORIES.read_text(encoding="utf-8")) if STORIES.exists() else {}
    if any(x["card"] == src.name for x in done.get(brand, [])):
        raise Stop(f"{src.name} already went out as a Story")
    if charter.dial("SOCIAL_POST")[0] == "never":
        raise Stop("the SOCIAL_POST dial reads never")
    if not commit:
        print(f"WOULD POST the Story card {src.name} to @{BRANDS[brand]['handle']} (dry run; --commit posts it)")
        return None
    mid = send_story(brand, still_film(src))
    done.setdefault(brand, []).append({"card": src.name, "at": now().isoformat(), "id": mid})
    STORIES.write_text(json.dumps(done, indent=1) + "\n", encoding="utf-8")
    journal.record("SOCIAL_POST", BRANDS[brand]["key"], f"posted Story card {src.name} on @{BRANDS[brand]['handle']} (id {mid})",
                   why,
                   "a Story leaves by itself after 24 hours; sooner, remove it by hand in the Instagram app")
    print(f"STORY out: {src.name} ({mid})")
    return mid


TRAVELLED = 800      # views: posted Reels fall in two groups, 89 to 566 and 845 to 2,151 (results.md, 2026-11-24)


def film_vars(f):
    """What a film's recipe says about it, as named variables. Read from the recipe, never typed by hand, except
    `angle` (who the first line speaks to: "buyer" or the default "skier"), which only the brief knows."""
    parts, line = f["parts"], (f.get("line") or "").replace("\n", " ")
    form = ("POV" if line.startswith("POV") else "first person" if re.match(r"(I'm|I |Me |My |Same )", line)
            else "question" if "?" in line else "statement")
    return {"picture": parts[0]["scene"], "angle": f.get("angle", "skier"), "line form": form,
            "cuts": "1" if len(parts) == 1 else "2-3" if len(parts) <= 3 else "4+",
            "music": "track" if f.get("track") or f.get("music") else "none",
            "voice": "spoken" if any(x.get("say") for x in parts) else "none",
            "ending": "end card" if f.get("end") or f.get("end_shot") or f.get("end_photo") else "last scene",
            "ask": f.get("ask") or "none", "word": f.get("word") or "MASK",
            "proof": "real buyer" if f.get("end_photo") or any(x["scene"].startswith("buyer-") for x in parts) else "none"}


WIN_VIEWS = 1000      # a Reel over this many views counts as one that travelled (11 of 62 on 2026-11-29)


def supply(brand, rows=None, queue=None, opening=None):
    """How long the Reels in QUEUE last at the charter's pace, and which opening scenes the Reels that travelled
    share (owner, 2026-11-29: new films and the best ones again, "tell me if something doesn't add up"). Read only.
    A film's opening is the first scene of its recipe; a film made outside the Reel machine has none. Returns
    {"left", "days", "table": [(opening, posted, over WIN_VIEWS, median views, queued)], "queued": {kind: count}}."""
    import statistics
    if opening is None:
        first = {f["name"]: f["parts"][0]["scene"] for f in machine().FILMS[brand]}
        opening = lambda n: first.get(n, "(made outside the machine)")
    rows = [p for p in (posted(brand) if rows is None else rows) if kind_of(p) == "reel"]
    out = {p["film"] for p in rows}
    left = [n for n in (QUEUE[brand] if queue is None else queue) if n not in out and not is_still(brand, n)]
    seen = {}
    for p in rows:
        seen.setdefault(opening(p["film"]), []).append(p.get("views") or 0)
    waiting = {}
    for n in left:
        waiting[opening(n)] = waiting.get(opening(n), 0) + 1
    table = sorted(((o, len(v), sum(x > WIN_VIEWS for x in v), statistics.median(v), waiting.get(o, 0))
                    for o, v in seen.items()), key=lambda r: (-r[2], -r[3]))
    won = {o for o, _, wins, _, _ in table if wins}
    kinds = {"winning": sum(c for o, c in waiting.items() if o in won),
             "tried": sum(c for o, c in waiting.items() if o in seen and o not in won),
             "new": sum(c for o, c in waiting.items() if o not in seen)}
    return {"left": len(left), "days": len(left) / charter.limit("brand_reels_per_day"), "table": table, "queued": kinds,
            "posted": len(rows), "wins": sum(r[2] for r in table)}


def supply_line(brand):
    """One line for the daily message."""
    s = supply(brand)
    q = s["queued"]
    return (f"{s['left']} Reels left, {s['days']:.1f} days at {charter.limit('brand_reels_per_day')} a day; "
            f"{q['winning']} of them open on a scene that has passed {WIN_VIEWS:,} views, {q['tried']} on a scene that "
            f"has not, {q['new']} on a scene not posted yet (python brand_post.py supply)")


def supply_report(brand):
    s = supply(brand)
    print(supply_line(brand))
    print(f"{s['wins']} of {s['posted']} posted Reels passed {WIN_VIEWS:,} views. By opening scene (views from the last status):")
    print(f"  {'opening scene':28s} posted  over {WIN_VIEWS:,}  median views  queued")
    for o, n, wins, mid, q in s["table"]:
        print(f"  {o:28s} {n:6d} {wins:11d} {mid:13.0f} {q:7d}")
    return 0


def vars_report(brand, min_hours=48):
    """Which variable goes with a Reel travelling (TRAVELLED views or more), from the numbers last read by status.
    A picture is PROVEN once 2 films on it travelled; every other variable is read twice, on proven pictures and
    on the rest, so the picture (the strongest variable so far) does not hide or fake the others."""
    import statistics as st
    films = {f["name"]: f for f in machine().FILMS[brand]}
    t, rows = now(), []
    for p in posted(brand):
        f = films.get(p["film"])
        if kind_of(p) != "reel" or not f or (t - dt.datetime.fromisoformat(p["at"])).total_seconds() < min_hours * 3600:
            continue
        rows.append({"film": p["film"], "views": p.get("views") or 0, "skip": p.get("reels_skip_rate"),
                     "length": "7 s or less" if (p.get("length_s") or 0) <= 7 else "over 7 s", **film_vars(f)})
    wins = {}
    for r in rows:
        wins[r["picture"]] = wins.get(r["picture"], 0) + (r["views"] >= TRAVELLED)
    proven = {k for k, n in wins.items() if n >= 2}
    print(f"{len(rows)} Reels at least {min_hours} hours old; travelled = {TRAVELLED}+ views; "
          f"proven pictures: {', '.join(sorted(proven)) or 'none'}")
    for var in ("picture", "angle", "proof", "word", "line form", "length", "cuts", "music", "voice", "ending", "ask"):
        print(f"\n{var.upper()}")
        for label, group in (("proven pictures", [r for r in rows if r["picture"] in proven]),
                             ("other pictures", [r for r in rows if r["picture"] not in proven])):
            if var == "picture" and label == "other pictures":
                continue
            src = rows if var == "picture" else group
            levels = {}
            for r in src:
                levels.setdefault(r[var], []).append(r)
            if len(levels) < 2 and var != "picture":
                print(f"  {label}: one level only ({next(iter(levels), 'none')}), nothing to compare")
                continue
            for lvl, rs in sorted(levels.items(), key=lambda kv: -st.median(x["views"] for x in kv[1])):
                skips = [x["skip"] for x in rs if x["skip"] is not None]
                print(f"  {'' if var == 'picture' else label + ': '}{lvl}: {sum(x['views'] >= TRAVELLED for x in rs)} of "
                      f"{len(rs)} travelled, median {st.median(x['views'] for x in rs):.0f} views"
                      + (f", skip {st.median(skips):.1f}%" if skips else ""))
    print("\nRead a level as a lead only with 4 or more films in it, and as a difference only when the travelled counts "
          "are far apart (3 of 4 against 0 or 1 of 4). Anything closer is noise at this account's size.")
    return 0


def status(brand):
    data = load()
    rows = data.get(brand, [])
    for p in rows:
        try:
            got = call(brand, "GET", f"{p['id']}/insights",
                       metric="views,reach,shares,saved,likes,comments" if p.get("kind") in ("still", "carousel")
                       else "views,reach,shares,saved,likes,comments,ig_reels_avg_watch_time,reels_skip_rate")
            p.update({d["name"]: (d.get("values") or [{}])[0].get("value") for d in got.get("data", [])})
            p["read_at"] = now().isoformat()
        except Exception as e:
            p["read_error"] = str(e)
        if "length_s" not in p and p.get("kind") not in ("still", "carousel"):
            try:
                import imageio_ffmpeg
                p["length_s"] = round(imageio_ffmpeg.count_frames_and_secs(str(film_path(brand, p["film"])))[1], 1)
            except Exception:
                pass
        watch = p.get("ig_reels_avg_watch_time")
        watch = f"{watch / 1000:.1f}s of {p.get('length_s', '?')}s" if watch is not None else "?"
        kept = (p.get("shares") or 0) + (p.get("saved") or 0)
        print(f"{p['at'][:16]}  {p['film']:<16} views {p.get('views')}  reach {p.get('reach')}  "
              f"skip {p.get('reels_skip_rate')}%  watch {watch}  shares {p.get('shares')}  saves {p.get('saved')}  "
              f"sent+kept/100 {100 * kept / (p.get('reach') or 1):.1f}  comments {p.get('comments')}  {p.get('url')}")
    if rows:
        RECORD.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    best = max((p.get("views") or 0 for p in rows), default=0)
    print(f"{len(rows)} of {len(QUEUE[brand])} films posted; the most seen has {best} views")


def selftest():
    """The rules this tool holds while it posts with no yes, checked with no network and no post: the two slots,
    one Reel a slot, the charter's number a day, the gap, the caption, the dial, the AI label,
    and that every film still waiting in the queue is in the repo with its caption."""
    ok = True

    def want(label, cond):
        nonlocal ok
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        ok = ok and bool(cond)

    brand = "old-man-winter"
    g = globals()
    real = {k: g[k] for k in ("posted", "caption_for", "film_path", "call", "send_file", "wait")}
    real_dial, real_limit = charter.dial, charter.limit
    hist = []
    g["posted"] = lambda b: hist
    g["caption_for"] = lambda b, n: "POV: the local. Link in bio. AI-made film."
    g["film_path"] = lambda b, n: HERE / "brand_post.py"            # any file that is surely here
    utc = dt.timezone.utc
    noon = dt.datetime(2026, 11, 16, 17, 10, tzinfo=utc)             # 12:10 US Eastern
    night = dt.datetime(2026, 11, 17, 1, 10, tzinfo=utc)             # 8:10 PM US Eastern, still November 16 there

    def said(text, t=noon):
        return any(text in w for w in gates(brand, t, online=False))

    def row(film, at, slot, views=0):
        return {"film": film, "at": at.isoformat(), "slot": list(slot), "views": views}
    try:
        want("12:10 US Eastern is the noon slot of that day", slot_of(noon) == ("2026-11-16", 12))
        want("01:10 UTC is the 8 PM slot of the day before, as US Eastern counts it", slot_of(night) == ("2026-11-16", 20))
        # Six slots a day since 2026-11-21 sit 2 to 3 hours apart, so a slot now stays open until the next begins;
        # the 3 hours only show after the last one (22:00) and before the first (9:00).
        want("a slot stays open until the next one begins: 12:55 US Eastern is still the noon slot, 13:55 the 1 PM one",
             slot_of(noon + dt.timedelta(minutes=45)) == ("2026-11-16", 12)
             and slot_of(noon + dt.timedelta(hours=1, minutes=45)) == ("2026-11-16", 13))
        want("no slot is open in the small hours: 03:10 US Eastern",
             slot_of(dt.datetime(2026, 11, 16, 8, 10, tzinfo=utc)) is None)
        want("summer time moves the slot with the clock: 16:10 UTC in July is 12:10 Eastern",
             slot_of(dt.datetime(2026, 7, 1, 16, 10, tzinfo=utc)) == ("2026-07-01", 12))
        want("with nothing posted, a film and a caption on file, a Reel may go out at noon", gates(brand, noon, online=False) == [])
        HELD[("2026-11-16", 12)] = "a stitch"
        want("a held slot takes no Reel from the routine", said("is held for a stitch"))
        want("a hold is one slot: the 8 PM slot of the same day is free", gates(brand, night, online=False) == [])
        del HELD[("2026-11-16", 12)]
        want("outside the slots nothing goes out (7:00 US Eastern)", said("no slot is open", dt.datetime(2026, 11, 16, 12, 0, tzinfo=utc)))
        hist[:] = [row(QUEUE[brand][0], noon - dt.timedelta(minutes=5), ("2026-11-16", 12))]
        want("a slot that has its Reel takes no second one", said("already has its Reel"))
        want("a Reel under 60 minutes after the last one is refused", said("minutes ago"))
        hist[:] = [row(QUEUE[brand][0], noon, ("2026-11-16", 12))]
        want("the evening slot of the same day is free after the noon Reel", gates(brand, night, online=False) == [])
        cap = charter.limit("brand_reels_per_day")
        hist[:] = [row(QUEUE[brand][i], noon + dt.timedelta(minutes=70 * i), ("2026-11-16", 12)) for i in range(cap)]
        want("the charter's number of Reels a day is the cap", said("already went out today", night))
        charter.limit = lambda name, today=None: 1 if name == "brand_reels_per_day" else real_limit(name, today)
        hist[:] = [row(QUEUE[brand][0], noon, ("2026-11-16", 12))]
        want("the cap is read from the charter, not written here: at 1 a day the evening Reel is refused",
             said("already went out today", night))
        charter.limit = real_limit
        days = [noon - dt.timedelta(days=d + 1) for d in range(60)]
        hist[:] = [row(f"old-{i}", d, (d.astimezone(ET).date().isoformat(), 12), views=9999) for i, d in enumerate(days)]
        want("no stop line: 60 Reels under 10,000 views do not stop the posting (owner, 2026-11-21: \"We are not stopping "
             "until we get the bag\")", gates(brand, noon, online=False) == [])
        want("each of the six slots is its own: 15:10 Eastern is the 15:00 slot, not the noon one",
             slot_of(dt.datetime(2026, 11, 16, 20, 10, tzinfo=utc)) == ("2026-11-16", 15))
        hist[:] = []
        early = dt.datetime(2026, 11, 16, 15, 45, tzinfo=utc)          # 10:45 US Eastern
        late = dt.datetime(2026, 11, 16, 23, 45, tzinfo=utc)           # 18:45 US Eastern
        want("10:45 and 18:45 US Eastern are the two stills' slots (owner, 2026-11-22: \"6 reels + 2 stills\")",
             turn(early) == ("still", ("2026-11-16", "10:40")) and turn(late) == ("still", ("2026-11-16", "18:40")))
        want("a still slot takes the queue's next still, a Reel slot never does",
             is_still(brand, next_film(brand, True) or "") and not is_still(brand, next_film(brand, False) or ""))
        want("with a still queued and nothing posted, a still may go out at 10:45", gates(brand, early, online=False) == [])
        hist[:] = [dict(row("an-older-still", early - dt.timedelta(minutes=70), ("2026-11-16", "10:40")), kind="still")]
        want("a still's slot that has its still takes no second one", said("already has its still", early))
        hist[:] = [dict(row(f"s{i}", early - dt.timedelta(hours=9 + i), ("2026-11-16", f"x{i}")), kind="still") for i in range(2)]
        want("the charter's number of stills a day is their cap", said("stills already went out today", late))
        want("stills do not count against the Reels' cap", gates(brand, noon, online=False) == [])
        hist[:] = []
        g["caption_for"] = lambda b, n: "The local " + chr(8212) + " link in bio"
        want("a caption with a dash is refused", said("holds a dash"))
        g["caption_for"] = lambda b, n: None
        want("a film with no caption on file is refused", said("no caption on file"))
        g["caption_for"] = lambda b, n: "ok"
        g["film_path"] = lambda b, n: HERE / "no-such-film.mp4"
        want("a film that is not in the repo is refused", said("the film is not on this computer"))
        g["film_path"] = lambda b, n: HERE / "brand_post.py"
        charter.dial = lambda kind, today=None: ("never", None)
        want("a SOCIAL_POST dial that reads never stops everything", said("dial reads never"))
        charter.dial = real_dial
        hist[:] = [row(n, noon, ("2026-01-01", 12)) for n in QUEUE[brand]]
        want("an empty queue posts nothing", said("the queue is empty", noon))
        hist[:] = []
        sent = []
        g["call"] = lambda b, method, path, **p: sent.append((method, path, p)) or {"id": "x1"}
        g["send_file"] = lambda b, box, path, route="ig-api-upload": sent.append(("UPLOAD", route, {"to": box}))
        g["wait"] = lambda b, box: None
        publish(brand, "REELS", "film.mp4", "a caption")
        made = next(p for m, path, p in sent if path.endswith("/media"))
        want("every Reel is sent with Instagram's AI label on", made.get("is_ai_generated") == "true"
             and made.get("media_type") == "REELS" and made.get("caption") == "a caption")
        sent.clear()
        publish(brand, "STORIES", "film.mp4")
        want("the day's Story of a Reel carries the AI label too",
             next(p for m, path, p in sent if path.endswith("/media")).get("is_ai_generated") == "true")
        sent.clear()
        g["call"] = lambda b, method, path, **p: sent.append((method, path, p)) or {"id": "x1", "video_id": "v9"}
        vid = facebook_reel(brand, "film.mp4", "a caption")
        steps = [(m, path, p.get("upload_phase")) for m, path, p in sent]
        want("a Facebook Reel is started, uploaded to Facebook's own video route, then finished with its caption",
             vid == "v9" and steps[0][2] == "start" and steps[1] == ("UPLOAD", "video-upload", None)
             and steps[2][2] == "finish" and sent[2][2].get("description") == "a caption"
             and sent[2][2].get("video_state") == "PUBLISHED")
        fb_cap = charter.limit("facebook_reels_per_day")
        day_rows = [dict(row(f"f{i}", noon, ("2026-11-16", 12)), fb=f"v{i}") for i in range(fb_cap)]
        want("the charter's facebook_reels_per_day is the Facebook cap", not facebook_room(day_rows, "2026-11-16")
             and facebook_room(day_rows[:-1], "2026-11-16") and facebook_room(day_rows, "2026-11-17"))
        still_rows = [dict(row(f"s{i}", noon, ("2026-11-16", "10:40")), fb=f"p{i}", kind="still") for i in range(2)]
        want("the stills on the Facebook Page do not use up the Facebook Reels cap",
             facebook_room(day_rows[:-1] + still_rows, "2026-11-16"))
        sent.clear()
        g["call"] = lambda b, method, path, **p: sent.append((method, path, p)) or {"id": "p9", "post_id": "pg_p9"}
        pid = facebook_photo(brand, "real-buyers", f"{ASK} 3 pack $31.99, free US shipping\n\nJoke.")
        m, path, p = sent[0]
        want("a still goes to the Page as a photo from its public address, the link in place of the ask",
             pid == "p9" and m == "POST" and path.endswith("/photos") and p.get("url") == f"{FILMS_URL}/real-buyers.jpg"
             and p.get("caption") == f"{FB_LINK}\n3 pack $31.99, free US shipping\n\nJoke." and p.get("published") == "true")
    finally:
        g.update(real)
        charter.dial, charter.limit = real_dial, real_limit
    # The real queue, as it stands in the repo: what an unattended run will meet.
    q = QUEUE[brand]
    want("no film is in the queue twice", len(q) == len(set(q)))
    done = {p["film"] for p in posted(brand)}
    left = [n for n in q if n not in done]
    want(f"every film still to post is in the repo ({len(left)} left)", all(film_path(brand, n).exists() for n in left))
    caps = {n: caption_for(brand, n) for n in left}
    want("every film still to post has its caption on file", all(caps.values()))
    want("a Facebook caption carries the mask page's address in place of the ask, and every caption to post opens on the ask",
         facebook_caption(f"{ASK}\n\nJoke.\n\nLabel.") == f"{FB_LINK}\n\nJoke.\n\nLabel."
         and facebook_caption(f"{ASK.replace('MASK', 'GIFT')} 3 pack $1\n\nJoke.") == f"{FB_LINK}\n3 pack $1\n\nJoke."
         and all(SHIP + ASK.replace("MASK", FILM_WORD.get(n, "MASK"), 1) in (c or SHIP + ASK).split("\n\n")[0]
                 for n, c in caps.items() if not STILLS[brand].get(n, {}).get("whole")))
    want("every queued caption in VOICE_LINES opens on its voice line, and every voice line passes the voice check, "
         "carries no dash and no banned product word",
         all(c.split("\n")[0] == VOICE_LINES[n] for n, c in caps.items() if n in VOICE_LINES)
         and not [n for n, v in VOICE_LINES.items() if voice_problems(v) or chr(8211) in v or chr(8212) in v
                  or any(re.search(r"\b" + re.escape(w) + r"\b", v.lower()) for w in ("wool", "fleece", "thermal", "windproof", "waterproof", "anti-fog"))])
    vo = with_voice("pov-wife", "Old line. For Christmas, order by December 5.\n\nMasks. Link in bio.\n\nAI-made scenes.\n\n#a")
    want("a voice line takes the old line's place, keeps its Christmas date under it, and opens the caption above the ask",
         vo.startswith(VOICE_LINES["pov-wife"] + "\nFor Christmas, order by December 5.")
         and line_first(f"{SHIP}{ASK} 3 pack $31.99\n\n{SALE_LINE}\n\nMy line\nFor Christmas, order by December 5.\n\nAI-made scenes.\n\n#a")
         == f"My line\n{SHIP}{ASK} 3 pack $31.99\n\n{SALE_LINE}\n\nFor Christmas, order by December 5.\n\nAI-made scenes.\n\n#a"
         and line_first("A whole caption.") == "A whole caption.")
    on_sale = {"offers": {"3": {"price": "39.99"}}, "sale": {"from": "2026-11-16 05:00 UTC", "to": "2026-12-01 10:00 UTC", "3": {"price": "31.99"}}}
    shipped = ship_first(with_price(f"{ASK}\n\nJoke.", dt.datetime(2026, 11, 25, 12, tzinfo=dt.timezone.utc), on_sale))
    want("a caption opens on Free US shipping, says it once, and the Facebook one keeps it above the link",
         shipped == f"{SHIP}{ASK} 3 pack $31.99\n\nJoke." and shipped.lower().count("free us shipping") == 1
         and facebook_caption(shipped) == f"{SHIP}{FB_LINK}\n3 pack $31.99\n\nJoke."
         and ship_first("Owner's own words.") == "Owner's own words." and ship_first(None) is None
         and same_head(shipped) == same_head(f"{ASK} 3 pack $31.99, free US shipping\n\nJoke."))
    want("the voice check passes Old Man Winter talking and a labeled review quote, and flags a line with no I, a "
         "buyer's claim about the mask and a tag ask",
         voice_problems("Me after 'just one more run'") == [] and voice_problems("I'm 34.") == []
         and voice_problems('A buyer\'s review of this mask: "my wife got scared and threw it away"') == []
         and voice_problems("Nobody in the ski shop was ready for this") != []
         and any("fits" in p for p in voice_problems("It fits my head perfectly"))
         and any("tag" in p for p in voice_problems("Every ski crew has a Dave. Tag yours."))
         and film_line("He found it first.\n\nMasks. Link in bio.\n\nAI-made scenes.\n\n#a") == "He found it first.")
    fri = dt.datetime(2026, 11, 27, 15, 45, tzinfo=dt.timezone.utc)      # 10:45 AM US Eastern on Black Friday
    want("the receipt still is the next still on Black Friday only, and its caption is the owner's, word for word",
         "bf-receipt" in done or (next_film(brand, True, fri) == "bf-receipt"
                                  and next_film(brand, True, fri - dt.timedelta(days=1)) != "bf-receipt"
                                  and next_film(brand, True, fri + dt.timedelta(days=1)) != "bf-receipt"
                                  and caption_for(brand, "bf-receipt") == STILLS[brand]["bf-receipt"]["caption"]))
    want("the share prompt still is the next still on Sunday November 29 only",
         "bf-airdrop" in done or (next_film(brand, True, fri + dt.timedelta(days=2)) == "bf-airdrop"
                                  and next_film(brand, True, fri) != "bf-airdrop"
                                  and next_film(brand, True, fri + dt.timedelta(days=3)) != "bf-airdrop"))
    want("a caption opens on the ask, keeps the film's line, the AI line and the tags, and drops the rest",
         ask_first("Joke.\n\nMasks. Link in bio.\n\nAI-made.\n\nReal buyers' own photos: x.\n\n#a") == f"{ASK}\n\nJoke.\n\nAI-made.\n\n#a"
         and ask_first("No ask here.") == "No ask here." and ask_first(None) is None)
    want("no caption on file holds a dash", not any(chr(8211) in (c or "") or chr(8212) in (c or "") for c in caps.values()))
    day = lambda d, h: dt.datetime(2026, 11 if d < 31 else 12, d if d < 31 else d - 30, h, tzinfo=dt.timezone.utc)
    loss_line = f"Black Friday ends Monday. On Tuesday the 3 pack goes back to {usual_price()}."
    both = {with_sale("Joke.\n\nRest.", day(27, h)) for h in (5, 6)}
    want("a caption carries a Black Friday line as its second paragraph on the sale days, and not before or after",
         both == {f"Joke.\n\n{SALE_LINE}\n\nRest.", f"Joke.\n\n{loss_line}\n\nRest."}
         and with_sale("Joke.\n\nRest.", day(27, 4)) == "Joke.\n\nRest." == with_sale("Joke.\n\nRest.", day(31, 5))
         and with_sale(None, day(28, 0)) is None)
    days = [proof_day(dt.datetime(2026, 11, d, 12, tzinfo=ET)) for d in range(25, 31)]
    cap = f"{ASK} 3 pack $31.99, free US shipping\n\nJoke."
    on = next(dt.datetime(2026, 11, d, 12, tzinfo=ET) for d in range(25, 31) if proof_day(dt.datetime(2026, 11, d, 12, tzinfo=ET)))
    want("the rating line goes under the ask and the price on 3 of the 6 test days, never before or after, never on a "
         "caption without the ask", days.count(True) == days.count(False) == 3
         and with_proof(cap, on) == f"{ASK} 3 pack $31.99, free US shipping\n{PROOF_LINE}\n\nJoke."
         and with_proof(cap, dt.datetime(2026, 11, 24, 12, tzinfo=ET)) == cap == with_proof(cap, dt.datetime(2026, 12, 1, 12, tzinfo=ET))
         and with_proof("Owner's own words.", on) == "Owner's own words.")
    sale_days = [d for d in (27, 28, 29, 30)]
    split = {flag: [sale_frame(dt.datetime(2026, 11, d, h, 5, tzinfo=ET)) for d in sale_days for h in SLOTS_ET
                    if proof_day(dt.datetime(2026, 11, d, 12, tzinfo=ET)) is flag] for flag in (True, False)}
    want("on the Black Friday days the loss and the gain line fall half and half on the proof days and on the others",
         all(v and v.count("loss") == v.count("gain") == len(v) // 2 for v in split.values()))
    reel_slots = [dt.datetime(2026, 11, d, h, 5, tzinfo=ET) for d in (27, 28, 29, 30) for h in SLOTS_ET]
    frames = [sale_frame(x) for x in reel_slots]
    want(f"the loss and the gain line each go out {len(frames) // 2} times in the {len(frames)} sale-day Reel slots, each "
         "hour both ways, the loss line naming the page record's usual price", frames.count("loss") == frames.count("gain") == len(frames) // 2
         and all({sale_frame(dt.datetime(2026, 11, d, h, 5, tzinfo=ET)) for d in (27, 28, 29, 30)} == {"loss", "gain"}
                 for h in SLOTS_ET) and usual_price() == "$39.99" and "\u2014" not in loss_line)
    facts = {"offers": {"3": {"price": "39.99"}}, "sale": {"from": "2026-11-16 05:00 UTC (moved)", "to": "2026-12-01 10:00 UTC", "3": {"price": "31.99"}}}
    want("the first caption line carries the mask page's own 3 pack price: the sale price while the page's sale runs, the usual one after, none when the record cannot be read",
         with_price(f"{ASK}\n\nJoke.", day(23, 12), facts) == f"{ASK} 3 pack $31.99, free US shipping\n\nJoke."
         and with_price(f"{ASK}\n\nJoke.", dt.datetime(2026, 12, 1, 10, tzinfo=dt.timezone.utc), facts) == f"{ASK} 3 pack $39.99, free US shipping\n\nJoke."
         and with_price(f"{ASK}\n\nJoke.", dt.datetime(2026, 12, 1, 10, tzinfo=dt.timezone.utc), {**facts, "offers": {**facts["offers"], "1": {"price": "18.00"}}}) == f"{ASK} 3 pack $39.99 or one mask $18.00 (under $20), free US shipping\n\nJoke."
         and with_price(f"{ASK}\n\nJoke.", day(23, 12), {"offers": {}}) == f"{ASK}\n\nJoke."
         and with_price(f"{ASK}\n\nJoke.", day(23, 12), {"offers": {"3": {"price": "39.99"}}, "sale": {"from": "soon", "to": "later", "3": {"price": "1"}}}) == f"{ASK}\n\nJoke."
         and with_price("A whole caption.", day(23, 12), facts) == "A whole caption." and with_price(None) is None
         and facebook_caption(with_price(f"{ASK}\n\nJoke.", day(23, 12), facts)) == f"{FB_LINK}\n3 pack $31.99, free US shipping\n\nJoke.")
    import pieces          # the piece stages (experts/CONTEXT.md): a piece made since 2026-11-22 posts only after all six
    unstaged = {n: pieces.gate(brand, n, 6, on_disk=False) for n in left}
    unstaged = {n: v for n, v in unstaged.items() if v}
    want(f"every piece still to post has passed its six stages or was made before them (not yet: {sorted(unstaged)})",
         not unstaged)
    want("the ten slots are 8 and 9 AM, noon, 1, 3, 4, 5, 8, 9 and 10 PM US Eastern (owner, 2026-11-26: \"raise to 10 a "
         "day\"), at least as many as the charter's brand_reels_per_day (8 since 2026-11-30), none within an hour of a still",
         SLOTS_ET == (8, 9, 12, 13, 15, 16, 17, 20, 21, 22) and len(SLOTS_ET) >= charter.limit("brand_reels_per_day")
         and all(abs(h * 60 - (sh * 60 + sm)) >= 60 for h in SLOTS_ET for sh, sm in STILL_SLOTS_ET))
    fake = [{"film": "a1", "views": 1500}, {"film": "a2", "views": 100}, {"film": "b1", "views": 200},
            {"film": "s1", "views": 9000, "kind": "still"}]
    s = supply(brand, rows=fake, queue=["a1", "a3", "b2", "c1", "c2"], opening=lambda n: n[0])
    want("supply counts the Reels left and sorts them by whether their opening scene has passed 1,000 views: 4 left, "
         "1 on a winning opening, 1 on a tried one, 2 on a new one; a still is not counted",
         s["left"] == 4 and s["queued"] == {"winning": 1, "tried": 1, "new": 2} and s["table"][0][:3] == ("a", 2, 1)
         and s["wins"] == 1 and s["posted"] == 3)
    late = dt.datetime(2027, 1, 5, 6, 0, tzinfo=dt.timezone.utc)      # after every pin's slot has closed
    first, real_path = next_film(brand, False, late), film_path
    if first:
        g["film_path"] = lambda b, n: HERE / "no-such-film.mp4" if n == first else real_path(b, n)
        try:
            after = next_film(brand, False, late)
        finally:
            g["film_path"] = real_path
        want("a queued film whose file is not in the repo does not stop the slot: the next ready film goes out "
             "(2026-11-28: one missing file held back six slots)",
             after != first or len([n for n in left if not is_still(brand, n)]) < 2)
    if "turning-40" not in {p["film"] for p in posted(brand)}:      # pinned to 9 AM on 2026-11-27
        at = lambda h, m: dt.datetime(2026, 11, 27, h, m, tzinfo=dt.timezone.utc)
        want("a pinned film waits outside its slot and goes first inside it",
             next_film(brand, False, at(13, 30)) != "turning-40" and next_film(brand, False, at(14, 5)) == "turning-40")
    for b in QUEUE:     # the poster refuses a caption already live, so two queued films opening alike stall the queue
        heads = {}
        for n in QUEUE[b]:
            cap = caption_for(b, n)
            if cap:
                heads.setdefault(" ".join(cap.split())[:HEAD], []).append(n)
        same = [names for names in heads.values() if len(names) > 1]
        want(f"no two films in {b}'s queue open their captions alike (found: {same})", not same)
    # The daily selling Story (owner "Yes, go live", 2026-11-23): drawn from the page record's price, no card without it.
    import tempfile
    tmp = Path(tempfile.gettempdir())
    try:
        on = story_card(dt.datetime(2026, 11, 25, 17, tzinfo=dt.timezone.utc), tmp / "selftest-story-sale.jpg")
        off = story_card(dt.datetime(2026, 12, 2, 17, tzinfo=dt.timezone.utc), tmp / "selftest-story-after.jpg")
        want("the daily Story card draws, in the sale and after it", on and off and on.exists() and off.exists())
    except Exception as e:
        want(f"the daily Story card draws ({e})", False)
    g["price_tag"], real = (lambda t=None, facts=None: None), g["price_tag"]
    try:
        want("no price in the record means no Story card", story_card(dt.datetime(2026, 11, 25, 17, tzinfo=dt.timezone.utc)) is None)
    finally:
        g["price_tag"] = real
    sys.path.insert(0, str(HERE / "brand" / "render"))
    import omw_story
    want("the Story photos are the three faces of the 3 pack, one a day in turn",
         set(omw_story.FACES) == {"moustache", "grin", "cigarette"}
         and len({omw_story.face_for(dt.date(2026, 11, d)) for d in (24, 25, 26)}) == 3)
    want("the Story card asks for a reply, the word the link sender answers",
         "Reply MASK" in omw_story.ASK.replace("\n", " "))
    # TikTok's plan (2026-11-25): a refused film comes back, a film out there does not, no still, slots half past
    t0 = dt.datetime(2026, 11, 26, 5, tzinfo=dt.timezone.utc)
    q = [f for f in QUEUE[brand] if not is_still(brand, f)]
    tp = tiktok_plan(brand, 7, t0, rows=[{"film": q[0]}, {"film": q[1], "failed": "refused"}])
    want("tiktok plan: a refused film is planned again, a film out there is not, no still",
         tp[0][0] == q[1] and q[0] not in [x[0] for x in tp] and not any(is_still(brand, x[0]) for x in tp))
    per = int(charter.limit("tiktok_films_per_day"))
    first = [f"{h:02d}:{m:02d}" for h, m in tiktok_times()]
    want(f"tiktok plan: {per} a day from the charter, the next film the next day",
         [x[1].astimezone(ET).strftime("%H:%M") for x in tp] == (first * 7)[:7]
         and len({x[1].astimezone(ET).date() for x in tp}) == -(-7 // per))
    want("tiktok times: six a day is half past the Reel hours; ten a day runs 7:00 AM to 11:30 PM, at least 1 hour apart",
         tiktok_times(6) == [(h, 30) for h in SIX_SLOTS_ET] and tiktok_times(10)[0] == (7, 0)
         and tiktok_times(10)[-1] == (23, 30) and len(tiktok_times(20)) == 20)
    yt0 = dt.datetime(2026, 11, 29, 13, 45, tzinfo=dt.timezone.utc)          # 8:45 AM US Eastern
    ys = youtube_times(yt0, {dt.datetime(2026, 11, 29, 14, 0, tzinfo=dt.timezone.utc).isoformat()}, 12)
    want("youtube times: one Short a Reel hour, on the hour, 30 minutes on at least, a taken time skipped, the next day after 10 PM",
         [x.astimezone(ET).hour for x in ys[:len([h for h in youtube_hours() if h >= 12])]] == [h for h in youtube_hours() if h >= 12]
         and ys[0] - yt0 >= dt.timedelta(minutes=30) and all(x.minute == 0 for x in ys) and len(set(ys)) == 12
         and ys[len([h for h in youtube_hours() if h >= 12])].astimezone(ET).date() == dt.date(2026, 11, 30)
         and ys[len([h for h in youtube_hours() if h >= 12])].astimezone(ET).hour == youtube_hours()[0])
    want("youtube hours: the charter's number a day, spread over the Reel hours; ten a day is every Reel hour",
         youtube_hours(4) == [8, 13, 17, 22] and youtube_hours(10) == list(SLOTS_ET) and len(youtube_hours()) == min(
             int(charter.limit("youtube_shorts_per_day")), len(SLOTS_ET)))
    ut, ud = youtube_words("up-again", "her-back")
    want("youtube words: Up Again's title opens with buyer words and its own line, its words carry its own link and no "
         "mask word, and its key is not the mask channel's",
         ut == "Dog stairs for older dogs: She's lifted him every night for two years. #shorts"
         and re.search(r"https://upagaindogs\.com/\?src=(yt|y\d{3})\b", ud) and not re.search(r"mask|\bski|oldmanwinter", (ut + ud).lower())
         and not set(yt_env("up-again")) & set(yt_env(brand)) and youtube_words("up-again", "no-such-film") == ("", ""))
    import filmcodes, tempfile
    with tempfile.TemporaryDirectory() as td:
        cf = Path(td) / "codes.json"
        cf.write_text(json.dumps([{"film": "her-back", "id": "1", "code": "042"}]), encoding="utf-8")
        with mock.patch.object(filmcodes, "CODES", cf):
            coded, bare = youtube_words("up-again", "her-back")[1], youtube_link("up-again", "other-film")
    want("youtube link: a film with a code links ?src=y<code>, a film without one keeps ?src=yt",
         "https://upagaindogs.com/?src=y042" in coded and "?src=yt" not in coded
         and bare == "https://upagaindogs.com/?src=yt" and youtube_link("old-man-winter", "her-back").endswith("?src=yt"))
    planned = [n for d in PLAN[brand].values() for n in d]
    want("plan: every planned Reel is in the queue, once, never a still or a shelved film; no shelved film is queued",
         len(planned) == len(set(planned)) and all(n in QUEUE[brand] and not is_still(brand, n) for n in planned)
         and not set(SHELVED[brand]) & set(QUEUE[brand]))
    pt = dt.datetime(2026, 12, 1, 14, 30, tzinfo=dt.timezone.utc)                 # 9:30 AM US Eastern, a planned day of 8
    want("plan: a planned day posts its own films first to last at its own hours, and stops at its number",
         len(day_hours("2026-12-01")) == 8 and STORY_ET in day_hours("2026-12-01") and STORY_ET in day_hours("2026-11-30")
         and slot_of(pt) == ("2026-12-01", 9)
         and len(day_hours("2026-11-30")) == 5 and day_hours("2026-11-20") == list(SLOTS_ET)
         and plan_of(brand, "2026-12-01")[0] == "keep-up" and plan_of(brand, "2026-11-20") is None)
    bd = {r["channel"]: r for r in board(brand, dt.date(2026, 11, 30))}
    want("board: all five channels in one shape, each with the charter's number; TikTok held until its date",
         list(bd) == list(CHANNELS) and all(r["per_day"] == int(charter.limit(CHANNELS[c]["per_day"])) for c, r in bd.items())
         and bd["tiktok"]["hold"] == dt.date(2026, 12, 3) and bd["instagram"]["hold"] is None)
    seen_ig = {p["film"] for p in posted(brand)}
    yo = owed(brand, "youtube", set())
    want("owed: a queue channel keeps the queue's order, a best channel takes only films out on Instagram, none twice; "
         "a proven channel leads with films Instagram has not had, then films it has",
         owed(brand, "tiktok", {q[0]})[0] == q[1] and set(owed(brand, "threads", set())) <= seen_ig
         and not set(owed(brand, "threads")) & set(out_on(brand, "threads")) and len(yo) == len(set(yo))
         and [f in seen_ig for f in yo] == sorted(f in seen_ig for f in yo))
    tc = tiktok_caption(brand, q[1], t0)
    want("tiktok caption: link in bio first, no comment ask, no highlight line, the AI line kept",
         tc.split("\n\n")[0].endswith("Link in bio.") and "Comment MASK" not in tc and "REAL BUYERS" not in tc and "AI-made" in tc)
    want("tiktok caption: no em or en dash", not re.search("[–—]", tc))
    tz0 = dt.datetime(2026, 11, 29, 15, 0, tzinfo=dt.timezone.utc)
    real_posted, g["posted"] = g["posted"], lambda b: [{"film": "a", "views": 5}, {"film": "b", "views": 9}, {"film": "c", "views": 1}]
    try:
        r1 = [{"film": "b", "at": (tz0 - dt.timedelta(hours=2)).isoformat()}]
        want("threads next: best views first, not twice, only a film whose link cut answers",
             threads_next(brand, tz0, rows=r1, ready=lambda n: n != "a") == "c"
             and threads_next(brand, tz0, rows=r1, ready=lambda n: True) == "a")
        want("threads next: at least an hour apart, and no more than the charter's number a day",
             threads_next(brand, tz0, rows=[{"film": "b", "at": (tz0 - dt.timedelta(minutes=30)).isoformat()}],
                          ready=lambda n: True) is None
             and threads_next(brand, tz0, rows=[{"film": f"x{i}", "at": (tz0 - dt.timedelta(hours=2, minutes=i)).isoformat()}
                                                for i in range(int(charter.limit("threads_posts_per_day")))],
                              ready=lambda n: True) is None)
    finally:
        g["posted"] = real_posted
    tt = threads_text(q[1])
    want("threads text: the film's line and the tagged link, no long dash",
         TH_LINK in tt and chr(0x2013) not in tt and chr(0x2014) not in tt)
    print("brand_post selftest: " + ("all pass" if ok else "FAILED"))     # last, so it counts every check above
    return ok


def messages(brand):
    """The captions ask viewers to comment MASK; every committed run also sends the link to the comments that wait
    for it (comment_reply.dm_due; owner "it arrived, switch it on", 2026-11-23). It lives here because the Reels
    routine's own text can only be changed by the owner, and that routine already runs this command six times a
    day and pushes the ledger afterwards. Meta takes one message for a comment, so a lost ledger line cannot send
    twice. A failure here never stops or fails the posting."""
    try:
        import comment_reply
        for line in comment_reply.dm_due(BRANDS[brand]["handle"], commit=True):
            print("MESSAGES: " + line)
    except Exception as e:
        print(f"MESSAGES: could not run: {e}")


def main():
    if "--selftest" in sys.argv:
        return 0 if selftest() else 1
    brand = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--brand=")), BRAND_DEFAULT)
    if brand not in BRANDS:
        raise SystemExit(f"unknown brand {brand!r}: one of {', '.join(BRANDS)}")
    sys.argv = [a for a in sys.argv if not a.startswith("--brand=")]
    cmd = sys.argv[1] if len(sys.argv) > 1 else "due"
    if cmd == "status":
        return status(brand)
    if cmd == "captions":
        return write_captions(brand)
    if cmd == "supply":       # read-only: Reels left at the charter's pace, and the opening scenes the winners share
        return supply_report(brand)
    if cmd == "vars":         # read-only: which variables go with a Reel travelling (numbers from the last status)
        return vars_report(brand)
    if cmd == "voice":
        return voice_report(brand)
    if cmd == "board":        # read-only: every channel side by side (CHANNELS)
        return board_report(brand)
    if cmd == "tiktok":      # read-only: what to schedule next in TikTok's web upload
        hold = CHANNELS["tiktok"].get("hold")
        if hold and now().astimezone(ET).date() < hold:
            print(f"TikTok is PAUSED until {hold}: schedule nothing (calendar tiktok-shorts-accounts)")
            return 0
        for name, at, f, cap in tiktok_plan(brand, int(sys.argv[2]) if len(sys.argv) > 2 else 6):
            print(f"\n{name} | {at:%Y-%m-%d %H:%M} UTC ({at.astimezone(ET):%I:%M %p} US Eastern) | "
                  f"{f or 'NOT CUT: python brand/reels/machine.py films ' + name + ' --tiktok'}\n{cap}")
        return 0
    if cmd == "threads-auth":     # the permission page the owner opens once (after the Threads use case is on the app)
        print(threads_auth_url())
        return 0
    if cmd == "threads-token":    # threads-token [code]: saves the key to .env. With no code, takes the one the brand
        if len(sys.argv) > 2:     # site caught after Allow (functions/_middleware.js) from the private store, and deletes it
            threads_save_token(sys.argv[2])
            return 0
        import requests
        acct, tok = os.environ["CLOUDFLARE_ACCOUNT_ID"], os.environ["CLOUDFLARE_API_TOKEN"]
        kv = (f"https://api.cloudflare.com/client/v4/accounts/{acct}/storage/kv/namespaces/"
              f"7f4b570e7a3d4dae8679252da058839b/values/" + urllib.parse.quote("oauth|threads|code|", safe=""))
        r = requests.get(kv, headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        if r.status_code != 200 or not r.text:
            raise SystemExit("No Threads code waiting: open the permission page (threads-auth) and press Allow first")
        threads_save_token(r.text)
        requests.delete(kv, headers={"Authorization": f"Bearer {tok}"}, timeout=30)
        return 0
    if cmd == "threads":          # threads <film> [--commit]: one film on Threads, its link cut from FILMS_URL/link/
        name = sys.argv[2]
        url, text = f"{FILMS_URL}/link/{name}.mp4", threads_text(name)
        print(f"THREADS {name}\n{url}\n{text}")
        if "--commit" in sys.argv:
            print(f"THREADS out: {threads_publish(brand, name)}")
        return 0
    if cmd == "youtube-auth":     # youtube-auth <client file from Google>: the one-time permission, keys into .env
        youtube_save_token(sys.argv[2], brand)
        return 0
    if cmd == "youtube-read":     # each Short's exact views from YouTube into the record
        print(f"{youtube_read(brand)} Shorts read into {YOUTUBE_RECORD.name}")
        return board_report(brand)
    if cmd == "youtube-post":     # youtube-post [film] [--commit]: one Short, the plan's next one when no film is named
        plan = {p[0]: p for p in youtube_plan(brand, 10)}
        name = next((x for x in sys.argv[2:] if not x.startswith("--")), None) or next((n for n, p in plan.items() if p[4]), None)
        if name not in plan or plan[name][4] is None:
            raise Stop(f"{name}: not in the YouTube plan with a cut and a release time (python brand_post.py youtube)")
        _, f, title, _, when = plan[name]
        print(f"YOUTUBE {name} | {f}\nTITLE: {title}\nRELEASE: {when.astimezone(ET):%a %b %d %I:%M %p} US Eastern")
        if "--commit" in sys.argv:
            print(f"YOUTUBE out: https://youtube.com/shorts/{youtube_upload(brand, name, when)}")
        return 0
    if cmd == "youtube":     # read-only: the next Shorts to upload in YouTube Studio
        il = zoneinfo.ZoneInfo("Asia/Jerusalem")
        for name, f, title, desc, when in youtube_plan(brand, int(sys.argv[2]) if len(sys.argv) > 2 else 10):
            at = (f"SCHEDULE {when.astimezone(ET):%a %b %d %I:%M %p} US Eastern = {when.astimezone(il):%a %b %d %H:%M} Israel"
                  f" ({when.isoformat()})") if when else "no time: not cut"
            print(f"\n{name} | {f or 'NOT CUT: python brand/reels/machine.py films ' + name + ' --youtube'}\n"
                  f"{at}\nTITLE: {title}\n{desc}")
        return 0
    if cmd == "story":
        why = next((x[6:] for x in sys.argv if x.startswith("--why=")), None)     # the yes behind these cards, for the ledger
        for pic in [x for x in sys.argv[2:] if not x.startswith("--")]:
            story(brand, pic, "--commit" in sys.argv, **({"why": why} if why else {}))
        return 0
    if cmd == "check":
        me = call(brand, "GET", "me", fields="name,instagram_business_account{username,followers_count,media_count}")
        acct = me.get("instagram_business_account") or {}
        print(f"KEY ok: Page {me.get('name')}, Instagram {acct.get('username')} "
              f"({acct.get('followers_count')} followers, {acct.get('media_count')} posts)")
    why = gates(brand)
    name = next_film(brand, turn(now())[0] == "still")
    if why:
        print(f"NOTHING GOES OUT (next film: {name}):")
        for w in why:
            print("  - " + w)
        if cmd == "due" and "--commit" in sys.argv:
            messages(brand)
            threads_due(brand)
            youtube_due(brand)
        return 0
    if cmd == "due" and "--commit" in sys.argv:
        post(brand)
        messages(brand)
        threads_due(brand)
        youtube_due(brand)
        return 0
    print(f"WOULD POST {name} now to @{BRANDS[brand]['handle']} (dry run; --commit posts it)")
    print(caption_for(brand, name))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        print(f"STOP: {e}")
        sys.exit(1)
