// Gift page counter (owner "Yes", 2026-11-04, the drop-off test in docs/shop.md). The page sends
// POST /count?e=<event>&g=<gift>&src=<ad> and this adds 1 to a plain daily total in the
// COUNTS KV namespace (bound on the Pages project, not in a wrangler.toml, so the project's
// VERIFICATION_TOKEN variable stays as it is). Nothing about the visitor is read or stored:
// no IP address, no cookie, no identifier. Key: "YYYY-MM-DD|event|gift|source". Read with
// `python gift_counts.py`.

// The picture maker (wavebreak8.pages.dev/friend, owner "Yes all", 2026-11-27): g=friend counts its visits ("visit"),
// pictures made ("see") and "Send it" taps ("share"); src=friend tags visits to the mask page from a shared picture.
// The small steps before a buy tap on the mask and necklace pages (2026-11-14): "offer" the buy button
// came into view, "pick" a pack was chosen, "face" a face was chosen, "ratings" the ratings note was
// opened. Each page sends each at most once a visit. KV on the free plan takes 1,000 writes a day, so
// add a new event only when its number will be used.
const EVENTS = new Set(["visit", "buy", "see", "offer", "pick", "face", "ratings", "cancel", "payfail", "share"]);   // cancel, payfail: where a started payment stops (2026-11-26)
const GIFTS = new Set(["", "daughter", "necklace", "rose", "oval-watch", "roman-watch", "heart-bracelet",
  "masks", "masks-1", "masks-3", "masks-5", "friend"]);   // the mask page, and which of its three buy buttons was tapped
const SOURCES = new Set(["", "meta", "meta-film", "meta-still1", "meta-still2", "thanks", "ig", "fb", "dm", "dm-gift", "dm-real", "tt", "friend"]);   // "ig": the brand Instagram profile link; "fb": the link in the brand Page's Facebook Reels; "dm": the link sent by message to a comment that says MASK; "tt": the Website link on the TikTok profile @oldmanwinterco

export async function onRequestPost({ request, env }) {
  const q = new URL(request.url).searchParams;
  const e = q.get("e") || "", g = q.get("g") || "", src = q.get("src") || "";
  if (env.COUNTS && EVENTS.has(e) && GIFTS.has(g) && SOURCES.has(src)) {
    const key = `${new Date().toISOString().slice(0, 10)}|${e}|${g}|${src}`;
    const n = Number(await env.COUNTS.get(key)) || 0;
    await env.COUNTS.put(key, String(n + 1));
  }
  return new Response(null, { status: 204 });
}
