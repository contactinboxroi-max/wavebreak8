"""comment_reply.py - read and answer comments on the store's own Facebook Pages and Instagram accounts.

Charter dial COMMENT_REPLY (auto since 2026-11-16, owner: "Yes comment replies without my yes"): a PLAIN
reply goes out with no yes. A comment about an order, a complaint, a refund, money, or anything angry or
legal is HELD: this tool will not answer it, and `list` shows it, for the session or routine that runs it to put
to the owner. Claude writes the
reply's words in a session (never a model call from here: copy is never routed); this tool only checks and sends.

    python comment_reply.py list [account] [days]        # read-only: every comment, as OPEN, HELD, answered or SKIP
    python comment_reply.py reply <account> <comment id> "<text>"            # DRY RUN: every gate, nothing sent
    python comment_reply.py reply <account> <comment id> "<text>" --commit   # sends ONE reply
    python comment_reply.py delete <account> <reply id> --commit             # takes one of our replies down
    python comment_reply.py dm <account> <comment id> [--test] [--commit]    # the link by message to one comment that says MASK
    python comment_reply.py --selftest

Accounts and their keys (a Page key reaches its own Page and the Instagram account linked to it):
    wavebreak8      META_PAGE_TOKEN
    oldmanwinterco  asked from Meta each run through META_ADS_TOKEN (key_of); META_PAGE_TOKEN_OMW, made by the
                    owner 2026-11-16, expired the same day (docs/marketing/meta.md)

EVERY GATE RUNS BEFORE A SEND: the dial, the comment found and still unanswered, the comment not HELD, the
day's cap, and the words (no dash, no banned product word, no figure of money or days, no promise, 300
characters at most). A send is written to the ledger with the command that deletes it.
"""
import datetime as dt
import glob
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
try:                                   # the laptop keeps its keys in .env; the cloud has them in the environment
    from dotenv import load_dotenv
    load_dotenv(HERE / ".env")
except ImportError:
    pass
GRAPH = "https://graph.facebook.com/v21.0/"
ACCOUNTS = {"wavebreak8": "META_PAGE_TOKEN", "oldmanwinterco": "META_PAGE_TOKEN_OMW", "upagaindogs": "META_PAGE_TOKEN_UPAGAIN"}
DAILY_CAP = 20   # replies a day, all accounts: a backstop if a session misfires, not a pace
MAX_CHARS = 300

# A comment that matches is the owner's: an order, a complaint, a refund, money, anger, the law.
HOLD = re.compile(
    r"\b(order(ed|s)?|refund(s|ed)?|return(s|ed|ing)?|money back|charge(d|back)?|paypal|paid|payment|"
    r"track(ing)?|where('?s| is) my|never (came|arrived|received|got|showed)|still waiting|not received|"
    r"scam(s|mer|mers)?|fraud|fake|rip.?off|stole|stolen|thie(f|ves)|broken|damaged|defective|wrong (item|size|one)|"
    r"cancel(led|ed)?|complain(t|ts|ing)?|report(ed|ing)?|lawyer|attorney|sue|lawsuit|bbb|dispute)\b", re.I)
# Words a reply never carries, whatever the product: a figure or a promise belongs to the page, not a comment.
REPLY_BANS = re.compile(r"(\$\s?\d|\d+\s*(day|days|week|weeks|%)|\bguarantee|\bpromise|\brefund|\bcure|\bbest price)", re.I)
# Up Again has its own claim words; another store's list (a cat bowl, a heating pad) must not block its replies.
UA_BANS = {"cure", "cures", "cured", "curing", "treat", "treats", "treated", "treating", "treatment",
           "prevent", "prevents", "prevented", "preventing", "heal", "heals", "healed", "healing",
           "medicine", "arthritis", "spine", "hip", "hips"}
DASHES = (chr(0x2013), chr(0x2014))   # written as numbers so this file holds no dash itself


def banned_words():
    """Every product's banned claim words, from the product files: a reply may name none of them."""
    out = set()
    for f in glob.glob(str(HERE / "product data" / "products" / "*.json")):
        try:
            out |= {w.lower() for w in (json.loads(Path(f).read_text(encoding="utf-8")).get("honesty") or {}).get("banned") or []}
        except (ValueError, OSError):
            continue
    return out


def held(text):
    """Why a comment is the owner's to answer, or None when a plain reply may go out."""
    m = HOLD.search(text or "")
    return f"names {m.group(0).lower()!r}" if m else None


def text_problems(text, bans=None):
    """Every reason these words may not be sent; an empty list means they may."""
    out, low = [], (text or "").lower()
    if not (text or "").strip():
        out.append("no words")
    if len(text or "") > MAX_CHARS:
        out.append(f"{len(text)} characters, at most {MAX_CHARS}")
    if any(d in (text or "") for d in DASHES):
        out.append("a dash")
    m = REPLY_BANS.search(text or "")
    if m:
        out.append(f"a figure or a promise ({m.group(0).strip()!r}): point to the page instead")
    out += [f"banned product word {w!r}" for w in sorted(bans if bans is not None else banned_words())
            if re.search(r"\b" + re.escape(w) + r"\b", low)]
    return out


BRAND_OF = {"oldmanwinterco": "old-man-winter", "upagaindogs": "up-again"}   # the account's name in brand_post.py


def key_of(account):
    """The account's Page key. A brand account's is asked from Meta each run through META_ADS_TOKEN
    (brand_post.token), because the stored META_PAGE_TOKEN_OMW was the short-lived kind and expired on
    2026-11-16 at 16:00 UTC (docs/marketing/meta.md). The stored key is the fallback."""
    if account in BRAND_OF and os.environ.get("META_ADS_TOKEN"):
        import brand_post
        return brand_post.token(BRAND_OF[account])
    return os.environ.get(ACCOUNTS.get(account, ""))


def call(account, method, path, **params):
    import requests
    env = ACCOUNTS.get(account)
    if not env:
        sys.exit(f"no account {account!r}; known: {', '.join(ACCOUNTS)}")
    if not key_of(account):
        sys.exit(f"{env} is not in this environment, so {account} cannot be read or answered from here")
    params["access_token"] = key_of(account)
    r = requests.request(method, GRAPH + path, params=params if method == "GET" else None,
                         data=None if method == "GET" else params, timeout=60)
    body = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"Meta {method} {path}: {(body.get('error') or {}).get('message') or r.status_code}")
    return body


def rows(account, days=30, call=call):
    """Every comment on the account's posts of the last `days` days, on both networks:
    dicts of where, post, id, who, text, at, state (OPEN, HELD or answered) and why."""
    me = call(account, "GET", "me", fields="id,name,instagram_business_account{id,username}")
    since = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)
    out = []

    def add(where, post, c, text, who, at, ours):
        why = held(text)
        out.append(dict(where=where, post=post, id=c["id"], who=who or "name hidden", text=text or "", at=at,
                        state="answered" if ours else "HELD" if why else "OPEN" if (text or "").strip() else "SKIP",
                        why=why))   # SKIP: no words (a sticker or a picture), nothing to answer

    ig = me.get("instagram_business_account") or {}
    if ig:
        media = call(account, "GET", f"{ig['id']}/media", limit=50,
                     fields="id,caption,timestamp,comments.limit(50){id,text,username,timestamp,replies{username}}")
        for m in media.get("data") or []:
            if dt.datetime.fromisoformat(m["timestamp"].replace("+0000", "+00:00")) < since:
                continue
            for c in (m.get("comments") or {}).get("data") or []:
                if c.get("username") == ig.get("username"):
                    continue   # our own top-level comment
                ours = any(r.get("username") == ig.get("username") for r in (c.get("replies") or {}).get("data") or [])
                add("Instagram", (m.get("caption") or "")[:40], c, c.get("text"), c.get("username"), c.get("timestamp"), ours)
    posts = call(account, "GET", f"{me['id']}/posts", limit=50,
                 fields="id,message,created_time,comments.limit(50){id,message,from,created_time,comments{from}}")
    for p in posts.get("data") or []:
        if dt.datetime.fromisoformat(p["created_time"].replace("+0000", "+00:00")) < since:
            continue
        for c in (p.get("comments") or {}).get("data") or []:
            if (c.get("from") or {}).get("id") == me["id"]:
                continue
            ours = any((r.get("from") or {}).get("id") == me["id"] for r in (c.get("comments") or {}).get("data") or [])
            add("Facebook", (p.get("message") or "")[:40], c, c.get("message"), (c.get("from") or {}).get("name"),
                c.get("created_time"), ours)
    return out


def show(account=None, days=30):
    n = {"OPEN": 0, "HELD": 0, "answered": 0, "SKIP": 0}
    for acc in ([account] if account else list(ACCOUNTS)):
        if not key_of(acc):
            print(f"{acc}: its key ({ACCOUNTS.get(acc)}) is not in this environment; not read")
            continue
        for r in rows(acc, days):
            n[r["state"]] += 1
            print(f"{r['state']:8} | {acc} | {r['where']} | {r['at']} | {r['who']} | {r['text']!r} | on {r['post']!r} | "
                  f"comment id {r['id']}" + (f" | held: {r['why']}" if r["why"] else ""))
    print(f"{n['OPEN']} open for a plain reply, {n['HELD']} held for the owner, {n['answered']} answered, "
          f"{n['SKIP']} with no words, last {days} days.")
    return n


def sent_today(journal):
    day = dt.datetime.now(dt.timezone.utc).date().isoformat()
    return sum(1 for e in journal.actions(cls="COMMENT_REPLY") if e.get("date") == day and e.get("action") == "reply")


def reply(account, comment_id, text, commit=False, call=call, rows=rows, tickets=None, journal=None, bans=None):
    """Run every gate, then send one reply. Returns (sent, reasons). Nothing is sent on a dry run or a refusal."""
    if tickets is None:
        import tickets
    if journal is None:
        import journal
    why = text_problems(text, bans if bans is not None else UA_BANS if account == "upagaindogs" else None)
    target = next((r for r in rows(account, 60, call=call) if r["id"] == comment_id), None)
    if not target:
        why.append("the comment was not found on this account's posts of the last 60 days")
    elif target["state"] == "answered":
        why.append("already answered")
    elif target["state"] == "HELD":
        why.append(f"held for the owner ({target['why']})")
    elif target["state"] == "SKIP":
        why.append("the comment has no words to answer")
    if sent_today(journal) >= DAILY_CAP:
        why.append(f"the day's cap of {DAILY_CAP} replies is reached")
    if why:
        return False, why
    if not commit:
        return False, [f"DRY RUN, nothing sent. Would answer {target['who']} on {target['where']}: {target['text']!r} with: {text!r}"]
    ok, reason, _card = tickets.allowed("COMMENT_REPLY", account, comment=comment_id, text=text)
    if not ok:
        return False, [reason]
    edge = "replies" if target["where"] == "Instagram" else "comments"
    new = call(account, "POST", f"{comment_id}/{edge}", message=text)
    journal.record("COMMENT_REPLY", account, "reply",
                   f"plain reply on {target['where']} to {target['who']}: {target['text'][:120]!r}",
                   f"python comment_reply.py delete {account} {new['id']} --commit",
                   before=target["text"], after=text)
    return True, [f"sent, reply id {new['id']}"]


# "Comment MASK and we send the link" (owner "yes 1 and 2", 2026-11-23, docs/owner-decisions.md). Meta's "Send a Private
# Reply to a Commenter": one message for each comment, within 7 days of it, POST <ig id>/messages with the comment's id.
# DM_LIVE False stops every send but a --test one. The dial is COMMENT_REPLY (tickets.allowed), as for a reply.
DM_WORD = re.compile(r"\bmasks?\b", re.I)
DM_TEXT = "Old Man Winter here. Your masks: https://oldmanwinterco.pages.dev/?src=dm"
# One word for each kind of film, so a stranger's interest is traced to the kind that drew it (owner "Yes",
# 2026-11-26, the free comment word test): MASK anywhere in a comment as before; GIFT or REAL only as the whole
# comment, so "is this real?" is not counted as the word. Same message, its own tag on the link.
DM_WORDS = ((DM_WORD, "dm"), (re.compile(r"^\W*gifts?\W*$", re.I), "dm-gift"), (re.compile(r"^\W*real\W*$", re.I), "dm-real"))


# Up Again (owner 2026-12-08: decision 10 "10. yes", "use DOG for the word", then "yes lift hold"): DOG only as the
# whole comment, its own message and its own switch, OFF until a test message has arrived and the owner says so.
UA_WORDS = ((re.compile(r"^\W*dogs?\W*$", re.I), "dm"),)
UA_TEXT = "Up Again here. The steps: https://upagaindogs.com/dog-stairs-for-older-dogs?src=dm"


def dm_src(text, account=None):
    """The link's tag for a comment or message that says one of the account's words, else None."""
    words = UA_WORDS if account == "upagaindogs" else DM_WORDS
    return next((src for word, src in words if word.search(text or "")), None)


def dm_text(src="dm", account=None):
    return (UA_TEXT if account == "upagaindogs" else DM_TEXT).replace("?src=dm", "?src=" + src)
DM_LIVE = True    # owner "it arrived, switch it on", 2026-11-23, after two test messages arrived
DM_LIVE_UPAGAIN = True    # Up Again's own switch: owner "Yes" 2026-12-08 about 19:45 UTC, after the test message arrived
DM_DAILY_CAP = 50


def dm_live(account):
    return DM_LIVE_UPAGAIN if account == "upagaindogs" else DM_LIVE


def send_dm(account, comment_id, text=DM_TEXT):
    """Meta's send, as it worked on 2026-11-23: the Page's own message address with the Page key that Meta hands out
    for META_DM_TOKEN, the one key that holds instagram_manage_messages (the posting key does not, and the
    Instagram account's address answered "(#1) An unknown error" with either key)."""
    import requests
    user = os.environ.get("META_DM_TOKEN")
    if not user:
        raise RuntimeError("META_DM_TOKEN is not in this environment, so no message can be sent from here")
    acc = requests.get(GRAPH + "me/accounts", timeout=60,
                       params={"access_token": user, "limit": 50,
                               "fields": "id,access_token,instagram_business_account{username}"}).json()
    page = next((a for a in acc.get("data") or []
                 if (a.get("instagram_business_account") or {}).get("username") == account), None)
    if not page:
        raise RuntimeError(f"META_DM_TOKEN does not reach the Page of {account}")
    r = requests.post(GRAPH + f"{page['id']}/messages", params={"access_token": page["access_token"]}, timeout=60,
                      json={"recipient": {"comment_id": comment_id}, "message": {"text": text}})
    body = r.json() if r.content else {}
    if r.status_code >= 400 or "error" in body:
        raise RuntimeError(f"Meta POST messages: {(body.get('error') or {}).get('message') or r.status_code}")
    return body


def dm(account, comment_id, commit=False, test=False, rows=rows, journal=None, send=None, call=call, tickets=None):
    """Run every gate, then send the link once to the writer of one Instagram comment that holds the word."""
    if journal is None:
        import journal
    why = text_problems(dm_text(account=account).split("https://")[0])
    target = next((r for r in rows(account, 7, call=call) if r["id"] == comment_id), None)
    done = [e for e in journal.actions(cls="COMMENT_REPLY") if str(e.get("action", "")).startswith("dm ")]
    day = dt.datetime.now(dt.timezone.utc).date().isoformat()
    if not target:
        why.append("the comment was not found on this account's posts of the last 7 days")
    else:
        if target["where"] != "Instagram":
            why.append("only an Instagram comment can be messaged this way")
        if not dm_src(target["text"], account):
            why.append("the comment does not hold the word DOG on its own" if account == "upagaindogs"
                       else "the comment does not hold the word MASK, or GIFT or REAL on its own")
        if target["state"] == "HELD":
            why.append(f"held for the owner ({target['why']})")
        if (dt.datetime.now(dt.timezone.utc)
                - dt.datetime.fromisoformat(target["at"].replace("+0000", "+00:00"))).days >= 7:
            why.append("the comment is 7 days old or more")
    if any(e.get("action") == f"dm {comment_id}" for e in done):
        why.append("this comment already got its message")
    if sum(1 for e in done if e.get("date") == day) >= DM_DAILY_CAP:
        why.append(f"the day's cap of {DM_DAILY_CAP} messages is reached")
    if not (dm_live(account) or test):
        why.append("messages are not switched on yet: only the one test (--test) may send")
    if why:
        return False, why
    text = dm_text(dm_src(target["text"], account), account)
    if not commit:
        return False, [f"DRY RUN, nothing sent. Would message {target['who']} for {target['text']!r}: {text!r}"]
    if tickets is None:
        import tickets
    ok, reason, _card = tickets.allowed("COMMENT_REPLY", account, comment=comment_id, text=text)
    if not ok:
        return False, [reason]
    new = send_dm(account, comment_id, text) if send is None else send(account, comment_id)
    journal.record("COMMENT_REPLY", account, f"dm {comment_id}",
                   f"the link by message to {target['who']} for the comment {target['text'][:120]!r}", None,
                   before=target["text"], after=text)
    return True, [f"sent, message id {new.get('message_id')}"]


def worker_sent(account="oldmanwinterco"):
    """What cloudflare/dm-worker sent or was refused, read from its Cloudflare storage. Empty when this machine
    holds no Cloudflare key or the sender is not published: dm_due then sends as it always did."""
    import requests
    acct, key = os.environ.get("CLOUDFLARE_ACCOUNT_ID"), os.environ.get("CLOUDFLARE_API_TOKEN")
    if not (acct and key):
        return {}
    try:
        base, head = f"https://api.cloudflare.com/client/v4/accounts/{acct}/storage/kv/namespaces", {"Authorization": "Bearer " + key}
        ns = next((n["id"] for n in requests.get(base, headers=head, timeout=30).json().get("result") or [] if n["title"] == "wb8-dm"), None)
        key = "done_upagaindogs" if account == "upagaindogs" else "done"   # each account's own record (2026-12-08)
        r = requests.get(f"{base}/{ns}/values/{key}", headers=head, timeout=30) if ns else None
        return r.json() if r is not None and r.status_code == 200 else {}
    except Exception:
        return {}


def dm_due(account, commit=False, rows=rows, journal=None, send=None, tickets=None):
    """Every Instagram comment of the last 7 days that holds the word and has no message yet gets one. For the
    routine: python comment_reply.py dm-due oldmanwinterco --commit. Sends nothing while DM_LIVE is False."""
    if journal is None:
        import journal
    done = {str(e.get("action", ""))[3:] for e in journal.actions(cls="COMMENT_REPLY") if str(e.get("action", "")).startswith("dm ")}
    if commit and send is None:
        for cid, d in worker_sent(account).items():       # what the every-minute sender on Cloudflare did goes into the ledger
            if cid not in done and d.get("state") in ("sent", "refused", "answered"):
                done.add(cid)
                if d["state"] == "sent":
                    what = d.get("kind") or "message" if cid.startswith("m:") else "comment"   # m: a Story reply or message (2026-11-23)
                    journal.record("COMMENT_REPLY", account, f"dm {cid}", f"the link by message to {d.get('who')} for the "
                                   f"{what} {d.get('text', '')!r}, sent by cloudflare/dm-worker at {d.get('at')}", None,
                                   before=d.get("text"), after=dm_text(dm_src(d.get("text"), account) or "dm", account))
    todo = [r for r in rows(account, 7) if r["where"] == "Instagram" and dm_src(r["text"], account)
            and r["state"] != "HELD" and r["id"] not in done]
    out = []
    for r in todo:
        ok, why = dm(account, r["id"], commit, rows=lambda a, d, call=None: todo, journal=journal, send=send, tickets=tickets)
        out.append(f"{'SENT' if ok else 'NOT SENT'} to {r['who']} for {r['text'][:60]!r}: {'; '.join(why)}")
    return out or ["no comment with the word is waiting for its message"]


def delete(account, reply_id, commit=False, call=call):
    if not commit:
        return f"DRY RUN: would delete {reply_id} on {account}"
    call(account, "DELETE", reply_id)
    return f"deleted {reply_id} on {account}"


def selftest():
    fails = []

    def want(label, cond):
        print(f"  {label} {'OK' if cond else 'FAIL'}")
        if not cond:
            fails.append(label)

    want("an order question is held", held("Where is my order?") and held("I want a refund") and held("total scam"))
    want("a joke is not held", held("lol my dad needs this") is None and held("that moustache though") is None)
    bans = {"wool", "thermal"}
    want("plain words pass", text_problems("Ha, he has been waiting since first chair.", bans) == [])
    want("a dash is refused", text_problems("Yes " + chr(0x2014) + " it is a mask", bans) != [])
    want("MASK anywhere, GIFT and REAL only on their own, each with its tag",
         dm_src("I want a mask!") == "dm" and dm_src("GIFT") == "dm-gift" and dm_src(" real 🔥") == "dm-real"
         and dm_src("is this real?") is None and dm_src("great gift idea") is None
         and dm_text("dm-gift").endswith("?src=dm-gift") and dm_text().endswith("?src=dm"))
    want("Up Again: DOG only on its own, its own message; MASK is not its word, DOG is not Old Man Winter's",
         dm_src("DOG", "upagaindogs") == "dm" and dm_src("my dog loves this", "upagaindogs") is None
         and dm_src("mask", "upagaindogs") is None and dm_src("dog") is None
         and dm_text(account="upagaindogs") == UA_TEXT and not text_problems(UA_TEXT.split("https://")[0], bans)
         and dm_live("upagaindogs") is DM_LIVE_UPAGAIN and dm_live("oldmanwinterco") is DM_LIVE)
    want("a banned product word is refused", any("wool" in p for p in text_problems("Soft wool, you will love it", bans)))
    want("a price or a number of days is refused", text_problems("It is $31.99", bans) and text_problems("Arrives in 7 days", bans))
    want("Up Again replies use its own list: dog, 25, years and pain pass, treats arthritis fails",
         not any("banned product word" in p for p in text_problems("Bella the dog, up to 25 lb, years of love, pain free", UA_BANS))
         and any("banned product word" in p for p in text_problems("It treats arthritis", UA_BANS)))
    want("a promise is refused", text_problems("We guarantee you will laugh", bans) != [])
    want("too long is refused", text_problems("a" * 301, bans) != [])
    want("pointing to the page passes", text_problems("The price and the delivery times are on the page in our bio.", bans) == [])

    me = {"id": "P1", "name": "Page", "instagram_business_account": {"id": "I1", "username": "us"}}
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")
    media = {"data": [{"id": "m1", "caption": "a film", "timestamp": now, "comments": {"data": [
        {"id": "c1", "text": "lol tagging my dad", "username": "amy", "timestamp": now},
        {"id": "c2", "text": "where is my order", "username": "bob", "timestamp": now},
        {"id": "c3", "text": "nice", "username": "cat", "timestamp": now, "replies": {"data": [{"username": "us"}]}},
        {"id": "c4", "text": "our own note", "username": "us", "timestamp": now},
        {"id": "c5", "text": "", "username": "eve", "timestamp": now}]}}]}
    posts = {"data": [{"id": "p1", "message": "a post", "created_time": now, "comments": {"data": [
        {"id": "f1", "message": "ha", "from": {"id": "U9", "name": "Dan"}, "created_time": now}]}}]}
    sent = []

    def fake(account, method, path, **p):
        if method == "POST":
            sent.append((path, p["message"]))
            return {"id": "r1"}
        return me if path == "me" else media if path.endswith("/media") else posts

    got = {r["id"]: r["state"] for r in rows("wavebreak8", 30, call=fake)}
    want("comments read as open, held and answered, ours left out",
         got == {"c1": "OPEN", "c2": "HELD", "c3": "answered", "c5": "SKIP", "f1": "OPEN"})
    want("a comment with no words is not answered", reply("wavebreak8", "c5", "Thanks!", commit=True, call=fake, rows=rows,
                                                         tickets=None.__class__, journal=type("J0", (), {"actions": staticmethod(lambda cls=None: [])}), bans=bans)[0] is False)

    class T:
        ok = True

        @staticmethod
        def allowed(kind, key, **f):
            return (T.ok, "the dial says no", None)

    class J:
        log = []

        @staticmethod
        def actions(cls=None):
            return J.log

        @staticmethod
        def record(cls, key, action, reason, reversal, **k):
            J.log.append({"date": dt.datetime.now(dt.timezone.utc).date().isoformat(), "action": action, "reversal": reversal})

    k = dict(call=fake, rows=rows, tickets=T, journal=J, bans=bans)
    want("a dry run sends nothing", reply("wavebreak8", "c1", "Tag him twice.", **k)[0] is False and not sent)
    want("a held comment is never answered", reply("wavebreak8", "c2", "On its way!", commit=True, **k)[0] is False and not sent)
    want("an answered comment is not answered again", reply("wavebreak8", "c3", "Thanks!", commit=True, **k)[0] is False and not sent)
    want("an unknown comment is refused", reply("wavebreak8", "zz", "Thanks!", commit=True, **k)[0] is False and not sent)
    T.ok = False
    want("the dial's no stops a send", reply("wavebreak8", "c1", "Tag him twice.", commit=True, **k)[0] is False and not sent)
    T.ok = True
    ok, _ = reply("wavebreak8", "c1", "Tag him twice.", commit=True, **k)
    want("a plain reply goes to Instagram's replies edge and is recorded with its undo",
         ok and sent == [("c1/replies", "Tag him twice.")] and "delete wavebreak8 r1 --commit" in J.log[-1]["reversal"])
    reply("wavebreak8", "f1", "Ha indeed.", commit=True, **k)
    want("a Facebook reply goes to the comments edge", sent[-1] == ("f1/comments", "Ha indeed."))
    J.log = [{"date": dt.datetime.now(dt.timezone.utc).date().isoformat(), "action": "reply"}] * DAILY_CAP
    n = len(sent)
    want("the day's cap stops a send", reply("wavebreak8", "c1", "Tag him twice.", commit=True, **k)[0] is False and len(sent) == n)
    J.log = []
    mrows = lambda a, d, call=None: [dict(where="Instagram", post="p", id="m1", who="x", text="MASK please", at=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000"), state="OPEN", why=None),
                                     dict(where="Instagram", post="p", id="m2", who="y", text="lol", at="2026-11-23T00:00:00+0000", state="OPEN", why=None)]
    mk = dict(call=fake, rows=mrows, journal=J, send=lambda a, c: {"message_id": "x"}, tickets=T)
    live = DM_LIVE
    globals()["DM_LIVE"] = False
    want("no message goes out while messages are switched off, unless it is the test",
         dm("wavebreak8", "m1", commit=True, **mk)[0] is False and dm("wavebreak8", "m1", commit=False, test=True, **mk)[1][0].startswith("DRY RUN"))
    want("a comment without the word gets no message", any("MASK" in w for w in dm("wavebreak8", "m2", commit=True, test=True, **mk)[1]))
    want("the message is recorded and never sent twice for one comment",
         dm("wavebreak8", "m1", commit=True, test=True, **mk)[0] and J.log[-1]["action"] == "dm m1"
         and dm("wavebreak8", "m1", commit=True, test=True, **mk)[0] is False)
    J.log = []
    want("the routine's run messages only the waiting comment with the word, and nothing while switched off",
         dm_due("wavebreak8", commit=True, rows=mrows, journal=J, send=mk["send"], tickets=T)[0].startswith("NOT SENT to x") and len(dm_due("wavebreak8", rows=mrows, journal=J)) == 1)
    globals()["DM_LIVE"] = True
    want("switched on, the routine's run sends to the waiting comment once and to nobody the second time",
         dm_due("wavebreak8", commit=True, rows=mrows, journal=J, send=mk["send"], tickets=T)[0].startswith("SENT to x")
         and dm_due("wavebreak8", commit=True, rows=mrows, journal=J, send=mk["send"], tickets=T)[0].startswith("no comment"))
    globals()["DM_LIVE"] = live
    want("a delete without --commit deletes nothing", delete("wavebreak8", "r1", call=fake).startswith("DRY RUN"))
    print("comment_reply selftest:", "FAIL " + "; ".join(fails) if fails else "all pass")
    return not fails


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--selftest":
        sys.exit(0 if selftest() else 1)
    commit = "--commit" in a
    test = "--test" in a
    a = [x for x in a if x not in ("--commit", "--test")]
    if a[0] == "list":
        show(next((x for x in a[1:] if x in ACCOUNTS), None), next((int(x) for x in a[1:] if x.isdigit()), 30))
    elif a[0] == "reply" and len(a) == 4:
        ok, why = reply(a[1], a[2], a[3], commit)
        print(("SENT: " if ok else "NOT SENT: ") + "; ".join(why))
        sys.exit(0 if ok or not commit else 1)
    elif a[0] == "dm-due" and len(a) == 2:
        print("\n".join(dm_due(a[1], commit)))
    elif a[0] == "dm" and len(a) == 3:
        ok, why = dm(a[1], a[2], commit, test)
        print(("SENT: " if ok else "NOT SENT: ") + "; ".join(why))
        sys.exit(0 if ok or not commit else 1)
    elif a[0] == "delete" and len(a) == 3:
        print(delete(a[1], a[2], commit))
    else:
        sys.exit(__doc__)
