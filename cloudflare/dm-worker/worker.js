// Sends the mask page link by Instagram message to anyone who comments MASK on @oldmanwinterco, within about a
// minute (owner, 2026-11-23: "Messages should be sent at the same moment. Not an hour later. No manychat.").
// Meta's own instant notice (a webhook for comments) needs App Review, which the app does not have, so this
// asks Meta for the newest comments once a minute instead. The rules are the ones of comment_reply.py: the word,
// the hold-back list, 7 days, 50 a day, one message for a comment. What it sent is kept in KV under "done";
// comment_reply.dm_due reads that into the ledger.
// Since 2026-11-23 (owner "Reply MASK, auto link"): a message that says MASK, such as a reply to the daily Story
// ("Reply MASK to this Story for the link"), gets the same link the same way. Instagram lets a business answer a
// message within 24 hours of it; its record in "done" is keyed "m:<message id>" so the ledger tells it from a comment.
// Since 2026-12-08 (owner "yes lift hold", decision 10 of docs/upagain-funnel-stress-test-2026-12-08.md, "use DOG
// for the word"): the same for @upagaindogs, with its own word, message, record ("done_upagaindogs") and on switch
// (DM_LIVE_UPAGAIN). Old Man Winter's word, message, record ("done") and switch (DM_LIVE) are as they were.
const GRAPH = "https://graph.facebook.com/v21.0/";
const ACCOUNT = "oldmanwinterco";
const PUBLIC = "Sent. Check your messages.";
const WORD = /\bmasks?\b/i;
export const BRANDS = {
  oldmanwinterco: {
    live: "DM_LIVE", key: "done",
    text: "Old Man Winter here. Your masks: https://oldmanwinterco.pages.dev/?src=dm",
    // One word for each kind of film (owner "Yes", 2026-11-26, the free comment word test): MASK anywhere as before;
    // GIFT or REAL only as the whole comment, so "is this real?" is not taken for the word. Same message, own tag.
    words: [[WORD, "dm"], [/^\W*gifts?\W*$/i, "dm-gift"], [/^\W*real\W*$/i, "dm-real"]],
  },
  upagaindogs: {
    live: "DM_LIVE_UPAGAIN", key: "done_upagaindogs", codes: "UPAGAIN_COUNTS",
    text: "Up Again here. The steps: https://upagaindogs.com/dog-stairs-for-older-dogs?src=dm",
    // DOG only as the whole comment: on a dog account "my dog loves this" must not be taken for the word.
    words: [[/^\W*dogs?\W*$/i, "dm"]],
  },
};
export const srcOf = (text, account = ACCOUNT) => (BRANDS[account].words.find(([w]) => w.test(text || "")) || [])[1] || null;
export const textFor = (src, account = ACCOUNT) => BRANDS[account].text.replace("?src=dm", "?src=" + (src || "dm"));
// The link tag for a comment: "d" plus the commented film's three digit code, read from the brand's code store (KV
// key "code|<media id>"). With no store, no media id, no code, a code that is not three digits, or a failed read, the
// tag is the word's own, so a store problem never stops a reply. Messages have no film and always use the word's tag.
export async function commentSrc(c, account, codes) {
  const src = srcOf(c.text, account);
  try {
    if (!codes || !c.media) return src;
    const code = await codes.get("code|" + c.media);
    return /^[0-9]{3}$/.test(code || "") ? "d" + code : src;
  } catch { return src; }
}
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
    if (!srcOf(c.text, account) || HOLD.test(c.text || "")) continue;
    if (now - Date.parse((c.timestamp || "").replace("+0000", "Z")) >= WEEK) continue;
    if (left-- <= 0) break;
    out.push(c);
  }
  return out;
}

// Which messages get the link now: in each conversation, the newest message from the other person, if it says the
// word, is not held, is under 24 hours old and has no message of ours after it. Pure, so the test can run it.
export function dueMessages(convs, done, now, account = ACCOUNT) {
  const today = new Date(now).toISOString().slice(0, 10);
  let left = DAY_CAP - Object.values(done).filter((d) => d.state === "sent" && (d.at || "").slice(0, 10) === today).length;
  const out = [];
  for (const conv of convs) {
    const msgs = ((conv.messages || {}).data || []);                     // newest first, as Meta gives them
    const first = msgs.findIndex((m) => ((m.from || {}).username || "").toLowerCase() !== account);
    if (first < 0) continue;
    if (msgs.slice(0, first).length) continue;                           // we already wrote after it
    const m = msgs[first];
    const d = done["m:" + m.id];
    if (d && (d.state !== "retry" || d.tries >= TRIES)) continue;
    if (!srcOf(m.message, account) || HOLD.test(m.message || "")) continue;
    if (now - Date.parse((m.created_time || "").replace("+0000", "Z")) >= 86400e3) continue;
    if (!(m.from || {}).id) continue;
    if (left-- <= 0) break;
    out.push(m);
  }
  return out;
}

async function get(path, token) {
  const r = await fetch(GRAPH + path + (path.includes("?") ? "&" : "?") + "access_token=" + encodeURIComponent(token));
  const body = await r.json();
  if (body.error) throw new Error("Meta GET: " + body.error.message);
  return body;
}

// Each account that is switched on, one after the other; one account's failure does not stop the next.
export async function run(env, now = Date.now()) {
  const on = Object.keys(BRANDS).filter((a) => env[BRANDS[a].live] === "1");
  if (!on.length) return "off";
  const acc = await get("me/accounts?limit=50&fields=id,access_token,instagram_business_account{id,username}", env.META_DM_TOKEN);
  const results = [], errors = [];
  for (const account of on) {
    try { results.push(await runOne(env, acc, account, now)); }
    catch (e) { errors.push(account + ": " + e.message); }
  }
  if (errors.length) throw new Error(errors.join("; "));
  return results.includes("changed") ? "changed" : "nothing new";
}

async function runOne(env, acc, account, now) {
  const b = BRANDS[account];
  const page = (acc.data || []).find((a) => (a.instagram_business_account || {}).username === account);
  if (!page) throw new Error("the key does not reach the Page of " + account);
  const media = await get(page.instagram_business_account.id + "/media?limit=30&fields=id,comments.limit(50){id,text,username,timestamp}", page.access_token);
  const comments = (media.data || []).flatMap((m) => ((m.comments || {}).data || []).map((c) => ({ ...c, media: m.id })));
  const done = JSON.parse((await env.DM.get(b.key)) || "{}");
  let changed = false;
  for (const c of due(comments, done, now, account)) {
    const text = textFor(await commentSrc(c, account, b.codes && env[b.codes]), account);
    const r = await fetch(GRAPH + page.id + "/messages?access_token=" + encodeURIComponent(page.access_token), {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ recipient: { comment_id: c.id }, message: { text } }),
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
  // Messages: a Story reply or any message that says the word (owner "Reply MASK, auto link", 2026-11-23).
  // A failure here must not lose what the comments loop already sent (it would be sent again a minute later):
  // the record is saved first and the error raised after.
  let convs = { data: [] }, msgError = null;
  try {
    convs = await get(page.id + "/conversations?platform=instagram&limit=25&fields=messages.limit(5){id,created_time,from,message,story}", page.access_token);
  } catch (e) { msgError = e; }
  for (const m of dueMessages(convs.data || [], done, now, account)) {
    const r = await fetch(GRAPH + page.id + "/messages?access_token=" + encodeURIComponent(page.access_token), {
      method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ recipient: { id: m.from.id }, message: { text: textFor(srcOf(m.message, account), account) } }),
    });
    const body = await r.json().catch(() => ({}));
    const at = new Date(now).toISOString(), key = "m:" + m.id, kind = m.story ? "story reply" : "message";
    if (r.ok && !body.error) done[key] = { state: "sent", kind, who: m.from.username, text: (m.message || "").slice(0, 120), at, message: body.message_id };
    else {
      const tries = ((done[key] || {}).tries || 0) + 1;
      done[key] = { state: tries >= TRIES ? "refused" : "retry", kind, tries, who: m.from.username, text: (m.message || "").slice(0, 120), at, why: ((body.error || {}).message || String(r.status)).slice(0, 200) };
    }
    changed = true;
  }
  for (const [id, d] of Object.entries(done)) if (now - Date.parse(d.at) > WEEK + 2 * 86400e3) { delete done[id]; changed = true; }
  if (changed) await env.DM.put(b.key, JSON.stringify(done));
  if (msgError) throw new Error("messages not read (comments done): " + msgError.message);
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
