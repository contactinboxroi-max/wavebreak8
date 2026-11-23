// Sends the mask page link by Instagram message to anyone who comments MASK on @oldmanwinterco, within about a
// minute (owner, 2026-11-23: "Messages should be sent at the same moment. Not an hour later. No manychat.").
// Meta's own instant notice (a webhook for comments) needs App Review, which the app does not have, so this
// asks Meta for the newest comments once a minute instead. The rules are the ones of comment_reply.py: the word,
// the hold-back list, 7 days, 50 a day, one message for a comment. What it sent is kept in KV under "done";
// comment_reply.dm_due reads that into the ledger.
const GRAPH = "https://graph.facebook.com/v21.0/";
const ACCOUNT = "oldmanwinterco";
const TEXT = "Old Man Winter here. Your masks: https://oldmanwinterco.pages.dev/?src=dm";
const PUBLIC = "Sent. Check your messages.";
const WORD = /\bmasks?\b/i;
const HOLD = /\b(order(ed|s)?|refund(s|ed)?|return(s|ed|ing)?|money back|charge(d|back)?|paypal|paid|payment|track(ing)?|where('?s| is) my|never (came|arrived|received|got|showed)|still waiting|not received|scam(s|mer|mers)?|fraud|fake|rip.?off|stole|stolen|thie(f|ves)|broken|damaged|defective|wrong (item|size|one)|cancel(led|ed)?|complain(t|ts|ing)?|report(ed|ing)?|lawyer|attorney|sue|lawsuit|bbb|dispute)\b/i;
const DAY_CAP = 50, WEEK = 7 * 86400e3, TRIES = 5;

// Which comments get a message now. Pure, so the test can run it.
export function due(comments, done, now, account = ACCOUNT) {
  const today = new Date(now).toISOString().slice(0, 10);
  let left = DAY_CAP - Object.values(done).filter((d) => d.state === "sent" && (d.at || "").slice(0, 10) === today).length;
  const out = [];
  for (const c of comments) {
    const d = done[c.id];
    if (d && (d.state !== "retry" || d.tries >= TRIES)) continue;
    if ((c.username || "").toLowerCase() === account) continue;
    if (!WORD.test(c.text || "") || HOLD.test(c.text || "")) continue;
    if (now - Date.parse((c.timestamp || "").replace("+0000", "Z")) >= WEEK) continue;
    if (left-- <= 0) break;
    out.push(c);
  }
  return out;
}

async function get(path, token) {
  const r = await fetch(GRAPH + path + (path.includes("?") ? "&" : "?") + "access_token=" + encodeURIComponent(token));
  const body = await r.json();
  if (body.error) throw new Error("Meta GET: " + body.error.message);
  return body;
}

export async function run(env, now = Date.now()) {
  if (env.DM_LIVE !== "1") return "off";
  const acc = await get("me/accounts?limit=50&fields=id,access_token,instagram_business_account{id,username}", env.META_DM_TOKEN);
  const page = (acc.data || []).find((a) => (a.instagram_business_account || {}).username === ACCOUNT);
  if (!page) throw new Error("the key does not reach the Page of " + ACCOUNT);
  const media = await get(page.instagram_business_account.id + "/media?limit=30&fields=comments.limit(50){id,text,username,timestamp}", page.access_token);
  const comments = (media.data || []).flatMap((m) => (m.comments || {}).data || []);
  const done = JSON.parse((await env.DM.get("done")) || "{}");
  let changed = false;
  for (const c of due(comments, done, now)) {
    const r = await fetch(GRAPH + page.id + "/messages?access_token=" + encodeURIComponent(page.access_token), {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ recipient: { comment_id: c.id }, message: { text: TEXT } }),
    });
    const body = await r.json().catch(() => ({}));
    const at = new Date(now).toISOString();
    if (r.ok && !body.error) {
      done[c.id] = { state: "sent", who: c.username, text: (c.text || "").slice(0, 120), at, message: body.message_id };
      // A public answer under the comment, so the next viewer sees the word works (owner "4. yes", 2026-11-23).
      // It never holds up or undoes the message: a refusal is only written down.
      const p = await fetch(GRAPH + c.id + "/replies?access_token=" + encodeURIComponent(page.access_token), {
        method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ message: PUBLIC }),
      }).then((x) => x.json()).catch((e) => ({ error: { message: String(e) } }));
      if (p.id) done[c.id].reply = p.id; else done[c.id].replyWhy = ((p.error || {}).message || "no id").slice(0, 200);
    }
    else if (/already has a reply/i.test((body.error || {}).message || "")) {
      // Meta's words when comment_reply.py (the posting run) got there first: answered, nothing to retry
      done[c.id] = { state: "answered", who: c.username, text: (c.text || "").slice(0, 120), at };
    } else {
      const tries = ((done[c.id] || {}).tries || 0) + 1;
      done[c.id] = { state: tries >= TRIES ? "refused" : "retry", tries, who: c.username, text: (c.text || "").slice(0, 120), at, why: ((body.error || {}).message || String(r.status)).slice(0, 200) };
    }
    changed = true;
  }
  for (const [id, d] of Object.entries(done)) if (now - Date.parse(d.at) > WEEK + 2 * 86400e3) { delete done[id]; changed = true; }
  if (changed) await env.DM.put("done", JSON.stringify(done));
  return changed ? "changed" : "nothing new";
}

export default {
  // "last" in KV says whether the newest run worked, written only when that changes (KV's free plan takes 1,000
  // writes a day, and there are 1,440 runs): comment_reply.py reads it, so a silent failure shows.
  async scheduled(event, env, ctx) {
    ctx.waitUntil((async () => {
      const state = await run(env).then((r) => (r === "off" ? "off" : "ok"), (e) => "error: " + e.message.slice(0, 300));
      if (state !== (await env.DM.get("last"))) await env.DM.put("last", state);
    })());
  },
  async fetch() { return new Response("ok"); },
};
