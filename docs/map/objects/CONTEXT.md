# objects: the nouns

One card per thing you might need to change. Three clusters, grouped by how an editor asks:

- **`registries/`** the JSON files that carry state. This is where the store's truth lives, and
  where it rots when nothing writes back.
- **`ebay-entities/`** what eBay owns. You do not edit these files; you edit them through an API,
  and the card says which one is authoritative for which field.
- **`spine/`** the shared code path. 97 of 173 tracked root scripts import `list.py` and 31 import
  `active_listings.py` (`active_listings.py:25`) (re-counted 2026-09-22; `python _meta/gen-index.py`
  prints all three numbers), so a change here is never local. `list.py` is the REST library,
  `active_listings.py` the Trading-XML library; `video_guard.py` hooks the REST path, and
  `credentials.md` covers how every script authenticates.

## Reading

Open `_index.md`, pick one card, stop. The index is generated; do not hand-edit it.

## Writing a card

Copy `../_templates/object.md`. Fill all seven sections. The one that earns the map its keep is
**If you change this**, split into Hits and Does not hit. First-order only. "Does not hit" names
the obvious next noun that is the wrong one, because that is the guess a cold agent actually makes.

`status: verified` needs a date and a `path:line`. Otherwise leave it `stub`. Then run
`python ../_meta/gen-index.py`, which rebuilds the index and fails any card claiming more than it
cites.
