# Two drafted fixes to the mask page (2026-11-17). NOT live, no owner yes yet

Record: `docs/owner-decisions.md`, 2026-11-17, "two page fixes drafted".

- `swipe_hint.py <page in> <page out> base|nobase`: adds the "1 / 4" label and the dots to the top pictures.
- `no_jump.py <page in> <page out> <picture address>`: one height for every pack. The picture address is
  `img/pack5row.jpg` for the live page; copy `pack5row.jpg` to `cloudflare/pages/public/masks/img/` with it.
- On a yes: apply to `cloudflare/pages/public/masks/index.html`, deploy, check the live page at phone width
  with PayPal's buttons drawn (the button's height must be the same for the three packs), record, delete this folder.
