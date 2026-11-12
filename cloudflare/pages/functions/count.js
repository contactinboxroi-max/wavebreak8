// Gift page counter (owner "Yes", 2026-11-04, the drop-off test in docs/shop.md). The page sends
// POST /count?e=visit|buy|see&g=<gift>&src=<ad> and this adds 1 to a plain daily total in the
// COUNTS KV namespace (bound on the Pages project, not in a wrangler.toml, so the project's
// VERIFICATION_TOKEN variable stays as it is). Nothing about the visitor is read or stored:
// no IP address, no cookie, no identifier. Key: "YYYY-MM-DD|event|gift|source". Read with
// `python gift_counts.py`.

const EVENTS = new Set(["visit", "buy", "see"]);
const GIFTS = new Set(["", "daughter", "necklace", "rose", "oval-watch", "roman-watch", "heart-bracelet",
  "masks", "masks-1", "masks-3", "masks-5"]);   // the mask page, and which of its three buy buttons was tapped
const SOURCES = new Set(["", "meta", "meta-film", "meta-still1", "meta-still2"]);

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
