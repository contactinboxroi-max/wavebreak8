# The Reel machine (started 2026-11-15)

The owner, 2026-11-15: "find a way to make it repeatable. like, upload a lot of videos, some similar, some
different, explore different concepts and ideas, all free and high quality. not slop. high virality potential.
high in terms of hormozi value equation, passes mark's ad instructions, and qualifies in terms of taste."

This file is the method, the bar a film must pass, and the record of each batch. The tool is
`brand/reels/machine.py` (its top comment lists the commands). Nothing in the tool posts anything: a post is the
owner's yes, as before.

## Why it exists, in numbers

Read 2026-11-15 with `python meta_post.py stats`: since 2026-09-29 the store made 155 posts for 4,677 views and
18 clicks. The 25 Reels brought 3,088 of those views (about 124 each); the 130 photos and carousels brought 1,593
(about 12 each). The 3 Reels since 2026-11-12, the first cut from moving footage, have 1,240 views (about 413
each). So the work goes into Reels made of moving footage, and photo posts are not the way.

## The method: seven steps, the same for every product

1. **Find moving footage, free.** In this order: the store's own approved clips; the supplier's video
   (`python footage.py`); listing videos of the same item at other AliExpress sellers (the search of 2026-11-15 read
   56 listings of the masks through the API: 12 carried a video, 4 different films, 0 buyer videos). A creator's
   TikTok or Reel is never taken: it needs that person's yes.
2. **Look at every second against the product's record** (its honesty block, the store's listing photos, real
   buyers' photos). A shot stays only if it shows what ships. What this dropped for the masks is in the table
   below. This step is by eye and is never skipped: the charter says Claude checks every frame.
3. **Cut scenes** (`machine.py scenes`): each kept shot becomes one clean phone-shaped clip, every frame kept, any
   burned-in caption strip left outside the crop, small sources sharpened once by a free model.
4. **Write recipes.** A film is one idea: a line held on screen, scenes with lengths in beats of the music, the
   real masks at the end. Films that differ in one thing only are a pair, so the numbers can say which thing
   mattered. Hooks are written with `Skill(hooksmith)`.
5. **Render and check** (`machine.py films`). Every word is checked first against the product's bans and the
   store's. Every film is then checked by the tool: no repeated frame, no jump that is not a planned cut, 5 to 20
   seconds, under 10 MB.
6. **Judge.** A fresh reader (an AI model with no context, shown only time-stamped frames from
   `machine.py read`) scores each film. That catches a film nobody can follow. It does not predict a hit, and
   one reader's notes are noise (docs/reel-study-2026-11-14.md). Then the owner's eye on the batch sheet decides.
7. **Post, read at 72 hours, repeat.** Views, sends, saves, likes and watch time, each film beside the others.
   An idea that clearly leads gets three new versions (new opening, new line or new order). An idea that clearly
   trails is dropped. The rest get one more try with a different first shot. New footage means new scenes and
   new ideas. Under about 200 views a film cannot be judged at all, and that is said plainly.

### What a fresh reader is asked (step 6), word for word

One reader a film, each a new AI model run that is given only the film's `-read.jpg` sheet and these questions:

> You are looking at a short vertical video from a social media feed, shown as time-stamped frames (4 a second
> for the first 5 seconds, then 2 a second). You have no other context. 1. In one sentence: what is this video
> and who is it for? 2. What is being sold, if anything? 3. Stop score, 0 to 10: seeing only the first frame for
> one second in a feed, how likely is a US adult who skis or snowboards to stop scrolling? 4. Watch score, 0 to
> 10: how likely to watch to the end? 5. Send score, 0 to 10: how likely to send it to a friend? 6. The second
> where you would most likely swipe away, and why. 7. Anything confusing, fake-looking or off-putting.

The watch and send scores are the same two the study of 2026-11-14 used, so batches can be read side by side.
Then: the films of 2026-11-14 scored 5 and 6 of 10.

## The bar a film must pass

| Kind | The rule | Who checks |
|---|---|---|
| Technical | No repeated frame; every cut on a whole frame and on a beat; nothing sped up or slowed unevenly; no stray caption from another seller; 5 to 20 s; under 10 MB | `machine.py` |
| Honest | Only faces that ship; nothing the product does not have; no banned word; no warmth claim; AI-made scenes labelled on screen and with Instagram's AI label; ends on the real product photo (charter goal 7) | Claude by eye at step 2, `machine.py selftest` for words |
| First second | A face or an odd thing that reads with no sound; one line of 8 words or fewer that names the viewer or opens a question | reader, then owner |
| Value (Hormozi) | Dream outcome on screen: someone laughing or staring. Likelihood: the mask is seen coming off or held in a hand, so it is plainly a thing you can wear. Effort: the offer in seven words at the end. Time: the delivery record and the Christmas date go in the caption, from the page, never on the picture | Claude |
| Mark | One idea a film. Films differ a lot from each other, pairs differ in one thing. Plain words. The feeling first, then the reason, then the ask. A small yes asked of the viewer where it fits (send this, count them, spot it) | Claude |
| Taste (the owner's saves and words) | Moving footage, then two real buyers' photos and the real masks at the end, and no other still; no white product page (owner, 2026-11-11: "feels slop"); no voice; 12 seconds or less; cuts on the beat | owner |

## Old Man Winter Co. (the masks): what was dropped at step 2, and why

- **The moustache face in the sellers' films, seen close.** It has a cigarette and a grey moustache. The one we ship
  is pinker, with a lighter moustache and no cigarette (real buyers' photos in `footage/funny-face-balaclava-3pack/`).
  That removed the group shots, the three on the chairlift and the laughing selfie.
- **The cigarette face.** It is one of ours, but a cigarette in a picture is a risk if a Reel is ever boosted
  (`docs/balaclava-three-faces-2026-11-09.md`). It still shows at the end, in the real photo of the pack, as in the
  owner's approved film.
- **The shop walk** and the branded film with another company's logo.
- Kept from the sellers: three shots of the toothless grin. Kept from the store: the five shots of the owner's
  approved film (`reels/ads/balaclava-3pack/`), which show the moustache face made from our own listing photo.

All eight moving scenes are AI-made, or very likely so: the sellers' films show garbled jacket logos and a mask that looks
like skin. A real mask is printed fabric and looks flatter. Every film says "AI-made scene" on screen while such a scene is
on, carries Instagram's AI label, and ends on two real buyers' photos and the real photo of the pack. The films are honest about that, and still the real thing in a
real hand would beat them (docs/reel-study-2026-11-14.md: "Nothing made on this computer replaces it").

### The scenes (8 moving, 2 real photos), in `footage/scenes/old-man-winter/`

| Scene | What it shows | Made by |
|---|---|---|
| `lift-stare` | Chairlift selfie in the moustache mask; the woman beside him stares, wide-eyed, in the first 2 seconds | the store |
| `red-light` | The moustache mask on a motorcycle at a red light; a driver turns to stare | the store |
| `party` | He walks into a party in the moustache mask with a tray of drinks; the room cracks up | the store |
| `mask-off` | He pulls the hat and the moustache mask off: the same moustache underneath | the store |
| `beside-face` | He holds the moustache mask up beside his own, identical face | the store |
| `grin-reveal` | Chairlift selfie in the toothless grin: goggles up, then the mask pulled off | sellers |
| `grin-car` | The toothless grin leaning out of a car window | sellers |
| `grin-held` | A gloved hand lifts the toothless grin mask into the picture (cut tight, so the man holding it is out of frame: his moustache mask has a cigarette) | sellers |
| `buyer-grin` | A real buyer in the toothless grin under his own ski goggles, in a kitchen: a photo, 1.2 s with a slow push | a buyer at our supplier |
| `buyer-moustache` | The same for the moustache mask | a buyer at our supplier |

Two more seller shots were cut and then dropped on a closer look: the ski shop shot (the head sits at the very
top of the picture, under the held line) and the wide gondola shot (the cigarette again).

### Batch 1 (built 2026-11-15, none posted)

Films are in `footage/reels/old-man-winter/` (not in git: `python brand/reels/machine.py films` rebuilds them);
the sheet for the eye is `brand/reels/old-man-winter/batch-sheet.jpg`.

| # | Film | Held line | Scenes (then two real buyers' photos, then the real masks) | Length | Tests | Reader: stop, watch, send | Posted |
|---|---|---|---|---|---|---|---|
| 1 | `send-this-mask` | Send this to your ski buddy | grin-reveal, grin-held, lift-stare, grin-car | 10.5 s | the share line; opens on the mask being pulled (pair with the next) | 5, 6, 6 | no |
| 2 | `send-this-stare` | Send this to your ski buddy | lift-stare, grin-reveal, grin-held, grin-car | 10.5 s | the share line; opens on a stranger's stare | 6, 5, 5 | no |
| 3 | `pov-dad` | POV: your dad on the ski trip | lift-stare, party, mask-off | 10.5 s | a POV line: the viewer's own dad | 6, 5, 5 | no |
| 4 | `count` | Count the double takes | lift-stare, red-light, party | 9.0 s | a game: count along | 6, 5, 4 | no |
| 5 | `not-his-face` | That is not his face | grin-reveal, grin-car, grin-held | 10.5 s | an open question, answered by one long reveal | 7, 6, 5 | no |
| 6 | `dont-buy` | Do not buy your dad this | party, red-light, lift-stare, mask-off | 12.1 s | the Christmas gift, told as a warning | 6, 5, 5 | no |
| 7 | `spot` | One of these is a ski mask | beside-face, mask-off, grin-reveal | 10.9 s | a puzzle in the first frame: two identical faces | 7, 5, 5 | no |
| 8 | `nothing-changed` | Dad finally took the mask off | mask-off | 6.6 s | one gag in one shot, short enough to loop | 6, 5, 4 | no |

Every film passes `machine.py check` and `machine.py selftest`. Captions are in the tool (`caption_of`); each ends
"AI-made scenes. The two buyers' photos and the three masks at the end are real." and five plain hashtags.

**The first version, and what eight fresh readers said of it (2026-11-15).** One reader a film, scores of 10 for
stop, watch and send:

| Film (first version) | Stop | Watch | Send |
|---|---|---|---|
| send-this-mask | 6 | 5 | 6 |
| send-this-laugh (opened on the party) | 5 | 5 | 5 |
| pov-dad (lift, red light, party, mask off) | 5 | 4 | 4 |
| count | 6 | 5 | 4 |
| not-his-face | 7 | 6 | 5 |
| dont-buy | 6 | 6 | 5 |
| spot | 5 | 5 | 4 |
| crew ("One old man is funny. Three is a ski trip.") | 6 | 4 | 4 |

The averages were 5.8, 5.0 and 4.6: no better than the films of 2026-11-14 (5 and 6). What the readers agreed on:
all eight named the AI look and the "AI-made scene" label as a reason to distrust the film; all eight called the
ending flat, small or at odds with the AI scenes before it; six said the party and the red light have nothing to
do with a ski line; five found the second line of words too small; four said the mask is never seen on a real
person, and one that the peeling AI mask promises more than printed fabric gives.

**What the second version changed, for those points only.** Two real buyers' photos (the toothless grin and the
moustache, each under the buyer's own ski goggles, the same photos the owner approved in earlier posts) come
before the ending of every film, labelled "A real buyer's own photo": the films now end on six seconds of real
things. Each film stays in one setting (the ski lines keep to ski scenes; in pov-dad the party is "back at the
cabin"). The second line is larger, the ending's words are larger and appear at once. `crew` is gone: it promised
three men together and the footage cannot show them. `nothing-changed` takes its place.
The "AI-made scene" label stays: it is the store's rule, and the owner's to change.

**The second read (eight new readers, the same questions).** The scores are in the table at the top of this
section. The averages are 6.1, 5.3 and 4.9, against 5.8, 5.0 and 4.6: a third of a point up, which is inside one
reader's swing, so the honest reading is that the scores did not move. That matches 2026-11-14, when two rebuilds
of the same footage did not move them either. All eight still name the AI look. The buyers' photos split them:
three called them the best or most trusted part of the film, three called them a drop in energy after the
polished scenes. They stay, because they are the one part of each film that shows what a buyer gets.

**What this batch is, said plainly.** Eight clean, honest films from the footage there is, about 5 to 6 of 10 by
fresh readers. The readers' ceiling is the footage, not the cutting. The one real number the store has points
the other way: the owner's approved film, made of five of these same scenes, is the store's most watched Reel
(286 views, 9.5 s watched, 1 send). Only posting settles it. The readers' order, both rounds together:
`not-his-face` first (7, 6, 5 twice), then `send-this-mask`, `spot` and `dont-buy`.

**For batch 2.** A wider search on 2026-11-15 saved 17 more seller listing videos of the masks; none has been
looked at second by second yet (calendar `reel-machine-batch2-footage`). The search words that found them:
"funny old man ski mask toothless", "old man winter ski mask", "funny human face balaclava", "ugly face ski mask
funny", "funny balaclava beard teeth print", "3D realistic face balaclava snowboard funny", after "funny
balaclava moustache face mask ski", "old man face balaclava smoking cigarette" and "grandpa face ski mask".

## Posting

- **Today's way:** the owner names films; Claude posts each through the owner's Chrome on @oldmanwinterco (the
  create link, the file, the caption from `caption_of`, Instagram's AI switch on, share), at least an hour apart,
  and writes the link into the table above. A file must be under 10 MB; the tool keeps every film under 8.
- **A sound that is trending** cannot go inside the file. It can only be added in Instagram's phone app when the
  owner posts, or by a posting tool: Metricool's scheduler takes an Instagram sound, an AI label and a time for a
  Reel, but only for an Instagram account linked there and to a Facebook Page. On 2026-11-15 the owner's Metricool
  has Pinterest only. Linking @oldmanwinterco is the owner's step (the owner's login); its free plan was reported
  by outside pages as 20 posts a month, which Claude did not confirm on Metricool's own page.
- **The main account** (wavebreak8, posted by `meta_post.py`) may show each listing once in 7 days (charter goal
  7), so it cannot carry a batch. One film a week could go there; that is the owner's call.
- **After a post:** a 72 hour read goes in the calendar for that film: views, sends, saves, likes, comments and
  watch time, read in the owner's Chrome.


## What limits the machine

- **Footage.** Eight moving scenes make about eight films before they repeat. More films need more footage: another
  search, a sample filmed on a phone (the owner said "No samples" on 2026-11-15), or a creator's yes.
- **Music.** The track is free and licensed (`reels/music/README.md`). A trending song cannot be put in the file:
  it is not ours to use. Instagram adds one only inside its phone app, or through a posting tool on an account
  linked to a Facebook Page (see "Posting" below).
- **Readers are not viewers.** The only real test is posting.
- **Who made the sellers' films is not known.** Several sellers use the same files. If anyone ever claims one, the
  Reel that uses it comes down the same day.

## To add a product

1. Steps 1 and 2 above; put the kept shots in `SCENES` under a new brand name, with what each shows and who made it.
2. `python brand/reels/machine.py scenes --look`, look at the crops, then `scenes`.
3. Add the brand's product key to `KEY`, its caption ending to `TAIL`, and its recipes to `FILMS`.
4. `python brand/reels/machine.py films`, then `read`, then the readers, then the owner.
