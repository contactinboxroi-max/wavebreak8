# 2. Chain: first-night-up

What the viewer asks at each beat. The rules: `experts/CONTEXT.md`, stage 2. Times are the plan's, before any cut exists:
the story is 8.4 s, then the earlier films' end card, 2.4 s (10.8 s in all). One wide room is held to the end, as in
bed-days from v9 (its readers lost the room when it changed between shots). Words: only two lines, set in
`studio.SAFE`: the opener (the one thing that differs between the two versions, see Versions below) above, from 0 s
to 2.5 s; "Years on the floor by her bed." from 0 s to the end card; "Tonight." from 2.5 s. No voice; she says nothing; her sound is breath and a pillow's soft tap, made in the script as in the other films.

| Beat | Shown | Answers | Leaves open |
|---|---|---|---|
| 0 to 1.4 s | One wide frame, night: a bedroom wall, a bed seen side on with its headboard and pillow at the left, her lying awake on her back on the pillow, her sweater and a hand resting on the blanket, slowly stroking it; below the bed on the wood floor a round dog bed, and on it a small old dog with a grey muzzle and grey brows, curled, his head up, eyes on the bed above him; the four grey steps stand against the bed's side to his right. Words: the opener, and "Years on the floor by her bed." under it. His chest breathes; one slow blink | Opens | Why is he still on the floor, with steps right there? |
| 1.4 to 2.5 s | He lifts his head and his ears rise; he gets up, front first, rear last, at his own pace; the opener is still up and goes out at 2.5 s; her hand keeps stroking, her eyes on the ceiling | He is going somewhere, tonight is not like the others | Where is he going, and does she see? |
| 2.5 to 3.5 s | "Tonight." comes in under the first line as he walks the few steps across the boards to the foot of the steps, even strides, and stops with his nose to the bottom step; the round bed behind him is empty | He means the steps | Will he really go up? |
| 3.5 to 5.3 s | He climbs the four steps one at a time, careful, a pause on each with his front paws up, then his hind paws follow (the climb of bed-days v12, 0.37 s a step); at the second step her eyes slide down to him, at the third her head turns, her hand stops mid stroke | Yes, and she has seen | What will she do? (the question about him has grown into one about her) |
| 5.3 to 6.2 s | His front paws reach the mattress, his hind paws come up onto the top step. Her whole frame goes still: the hand stopped, her breath held (her chest stops rising), her eyes on him, her lips a little apart. Held 0.6 s, the room's hush the only sound | He did it alone, and it means something to her | Is she going to cry, or is she glad? |
| 6.2 to 7.4 s | A smile grows slowly; her hand lifts off the blanket, comes down on the pillow beside her head and pats it twice, softly, the pillow dipping a little; her eyes still on him | She is glad, and she is asking him in | Will he come? |
| 7.4 to 8.4 s | He walks along the mattress to her, turns and lies down beside her, a slow blink, one thump of his tail; her hand rests on the pillow by him; the round dog bed on the floor below is empty in the same frame, and "Tonight." is still up | He came, and the floor bed is empty: the years on the floor are over | What are those steps? Who do I send this to? |
| 8.4 to 10.8 s | A buyer's own photo of the same 4 step unit at a real bed, labelled; "Bed steps for small old dogs"; "Link in bio" | What they are, and that they are real | Send it to the friend whose old dog sleeps on the floor, or tap the link |

## The five things it must earn
- **Stop:** recognition and a loop: an old dog on a floor bed looking up at a bed with steps beside him, and "Years on the
  floor by her bed." Weak, said first: nothing odd in the frame (`1-idea.md`, weak point 1).
- **Hold:** the chain above: why on the floor (0 s), where is he going (1.4 s), will he (2.5 s), what will she do (3.5 s,
  the question about him turns into one about her), is she glad (5.3 s), will he come (6.2 s). No beat without an open
  question; the one that grows is "will he?" into "what will she do?". The story's single pause is the 0.6 s stillness at
  5.3 s, the moment the whole film waits for.
- **Send:** one person, a friend whose old dog sleeps on the floor; the film is a message to her ("this is what your
  floor could turn into"). The sender's sentence is in `1-idea.md`.
- **Replay:** the last frame holds the same wide room as the first with the floor bed empty and the dog on the bed, so a
  second look rewards: it shows what the first frame was missing. The first words, "Years on the floor by her bed.", are
  still on screen at the end, now untrue.
- **Speak:** easy to say back: where does your old dog sleep tonight? A post caption can ask it (not in the film, and
  the caption is written later; an ask for a tag or a share is not used, `carried-over.md`, section 3, the "No ask"
  row). Comments about their own dog are the likelier answer than a send (3% tag, `research/findings/2026-12-02-q-0196.md`).

## Drawing cost: what the rig has, and what it does not (read from the docstrings and the earlier reels)
Exists, no new drawing: the bed seen side on with the pillow and headboard at the left (`ink.bed(head_left=True)`), the
four steps as built (`ink.steps`), the dog standing, sitting, lying, walking over the floor and the steps
(`dog.walk`, `dog.lying`, `dog.steps_between`), the climb and the walk along the mattress (bed-days), her lying awake on
the pillow with a head that turns, looks and smiles (`ink.her_head`: awake, turn, look, smile; her-back's `her_c`), her
arm and hand as a path (`ink.arm`), the camera, the film's grain and the end card. This is the same cast as her-back and
his-chew: the dog and her, nobody new.

Does not exist, to be drawn or written:
1. **The round dog bed.** It is drawn inside `brand/reels/up-again/reel_his_chew.py` (line 98 on), not in `ink.py`. It
   must be copied into this film's script, or moved to ink.py, and put at the foot of the steps (his-chew has it far
   from them, 490 px left of the headboard, a walk of about 500 px). Here it is about 200 px from the bottom step so he
   reaches the steps in 1 s. Small work, untested at that spot.
2. **Her breath and a held breath.** The dog has a `breath(t)`; her torso in `her_c` is one fixed shape, so there is no
   chest that rises and then stops. A small rise of the torso shape and its stop is new, and so is the hand's slow
   stroke on the blanket. This is the beat the film rests on, and it may read as nothing at phone size.
3. **Her hand patting.** `ink.arm` takes any path so the pat is only a path animated, but her-back has her hands behind
   her head and his-spot's arm bends over the bed's edge; a hand lying on the blanket, lifting and tapping the pillow
   twice, is not drawn yet. The pillow dipping is new too (the pillow is one shape in `ink.bed`).
4. **Her awake and facing us on the pillow with the head turning to the dog** over the whole story; her-back shows her
   lying awake on the pillow only in its last shot (C). Her face is small in a wide frame: bed-days needed the dog at 0.25 of the frame's width or
   more for a face to read; hers needs the same, and holding the round dog bed, the steps and her head in one frame may
   not allow it. Fallback: a slightly tighter fixed frame that crops the bed's foot end; to be measured as bed-days did.
5. **No limp:** bed-days v11 gave the dog "slow and stiff, a hitch on one hind leg". That is a limp. Here the walk is
   slow with even strides and no hitch.
6. **Reader risk the rig cannot fix:** at phone size a held stillness has no motion to show it. If a fresh reader sees
   nothing at 5.3 to 6.2 s, the film has no payoff; this is checked in stage 5 with stills and blind readers.

## Read off the chain
- Joke: none: this is the tender one. The one true thing: after years on the floor by her bed, he climbs the four steps
  by himself, and she goes still, then pats the pillow.
- Hook: the first frame, silent: an old dog with a grey muzzle curled on a round floor bed, eyes up at the bed above him
  where she lies awake, four steps beside him, "Years on the floor by her bed." The thumb stops on recognition (their own
  old dog at the bedside) and on the question of why he is still down there with the steps right beside him.
- Payoff on the product: "Tonight." and then he climbs all four steps alone, she goes still, then pats the pillow, he
  lies down by her and the floor bed is empty; then the buyer's real photo of the same steps. It tops the hook's
  question by turning the answer ("he can") into the feeling ("what it does to her").
- Proven hook, moved: E10 (1.3M views, 4,041 shares, 3,982 followers; `../../evidence.md`, line 22), a dog on a bed for the
  first time ending on the snuggle; kept: the first time up and the snuggle; moved: an old dog, steps and not a lift,
  alone, and the person's reaction as the beat. E7 (5.5M views, 25.4K shares; line 19) as the second reference: the
  words write the floor in as his place, and what he does contradicts it.

## Versions
The same film in two versions: only the opener and the caption's first line change, everything else (drawing, sound,
timing, "Years on the floor by her bed.", "Tonight.", the end card) stays the same. The child version is the same film
with other opening words. The opener is shown from 0 to about 2.5 s and is gone by 3.4 s.
- **Owner opener:** "His climb up, alone." (4 words, speaks to the person who lives with the old dog).
- **Child opener:** "Mom's dog climbs up alone." (5 words, speaks to a grown child whose mom lives with the old dog).
  Both fit inside `studio.SAFE` words (the longer one is set a little smaller than 72 px so it fits, the same size
  in both versions). The draft "first night up" was changed to "climb up": "First night" is never on screen, it
  would read as a claim about how soon a dog uses the steps (`1-idea.md`).
- **Owner caption, first line:** "He climbed up alone, and she patted the pillow." (9 words).
- **Child caption, first line:** "Mom's dog climbed up alone, and she patted the pillow." (10 words).
- **Both captions, the rest:** the same: "The last photo is a buyer's own photo of the same steps." then the last line "Comment DOG and we will message you the link", then the hashtags as on her-back. No price line, no sale line, no claim
  about how long a dog takes, nothing medical (`../../product.md`, "Limits and banned claims").
- **Timing:** story 8.4 s plus the end card 2.4 s (a buyer's own photo of the steps, "Link in bio") is 10.8 s in all,
  inside 7 to 14 s. The opener sits in the first beat and the next, so no beat moves; only "Tonight." now comes in at
  2.5 s instead of 1.4 s, so that three lines are never up together.
