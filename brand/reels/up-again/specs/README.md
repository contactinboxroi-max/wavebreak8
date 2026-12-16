# Film specs

A spec is one JSON file that describes a film. `spec_film.py` draws it from the named scenes in `../scenes.py`.

## Keys

- `film`: the film's name, and the name of its mp4. Must be new.
- `piece`: the piece folder it belongs to (`experts/brands/up-again/pieces/<piece>/`). Must be new, and the
  folder must exist (`python pieces.py new up-again <piece>`) with its idea file done, or the gate stops the render.
- `seconds`: the story's length, before the end card. The beats must cover 0 to `seconds` with no gap and no overlap.
- `beats`: a list, in order. Each has:
  - `scene`: one of the scene names below.
  - `from`, `to`: seconds. Each beat starts where the last one ended. The scene's own clock starts at 0 at `from`,
    so use one beat per scene.
  - `words`: up to 2 caption rows, each a short string (the winners' longest row is 30 characters). `[]` for no words.
    The words stay up for the whole beat.
  - `params`: scene settings. `{}` uses the scene's defaults; the keys are in each scene's docstring in `scenes.py`.
- `end_card`: `true` adds the 2.4 second "Link in bio" card after `seconds`.
- `sound`: `ticks` (paw ticks on or off) and `bell_at` (seconds from the start of the film, on the end card).

## What is refused

Unknown keys, an unknown scene name, a gap or overlap between beats, beats that do not end at `seconds`, more than
2 words rows in a beat, and a `film` or `piece` of `her-back`, `bed-days` or `his-chew` (rendering would overwrite
those films and their `4-cut.md`). Every new spec needs a new film slug and a new piece slug.

Words: nothing medical, no claim the product record (`experts/brands/up-again/product.md`) does not show, a small
old dog, no em dashes or en dashes.

## Scenes

- `waits-by-bed`: the old dog sits on the floor at the bed's side, looking up at it (from his-chew).
- `owner-lifts`: the owner's arms lift the dog onto the bed, then she straightens with a hand on her back (her-back).
- `climbs-steps`: the dog walks to the steps and climbs them tread by tread (bed-days).
- `settles-on-bed`: the dog turns on the mattress, walks to the pillow and sits, chin up (bed-days).
- `toy-bedtime`: the dog fetches his rope toy from his own bed, climbs the steps and lies down with it (his-chew).

## Render

    python brand/reels/up-again/spec_film.py brand/reels/up-again/specs/lifted-nightly.json
    python brand/reels/up-again/spec_film.py <spec> --at 3.1     a still of that moment
    python brand/reels/up-again/spec_film.py <spec> --sheet      a contact sheet

## The three specs here

`lifted-nightly` follows her-back (7.4 s), `stubborn-bed` follows bed-days (9.0 s), `chew-bedtime` follows
his-chew (9.0 s): their words and timing, built from scenes.
