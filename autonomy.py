#!/usr/bin/env python3
"""autonomy.py - what the agent may do when nobody is watching.

THE PROBLEM THIS SOLVES, STATED PLAINLY. Every dangerous write in this repo was
gated by "show the owner the specifics and wait for an explicit go". Read the
guardrails in CLAUDE.md closely and you find that most of them are not permission
checks at all. They are ARITHMETIC and HONESTY checks that happened to be performed
during the conversation where permission was asked:

    "compute post-discount net per variation tier ... if ANY tier lands under the
     floor, DO NOT SEND"
    "max 2-3 store-wide owner-facing actions/day"
    "never claim anything not already true of the listing"

Delete the human and you delete the arithmetic with them, because nothing else was
running it. That is the real risk of unattended operation here, and it is not "the
agent might do something the owner would have vetoed". It is that the checks STOP
HAPPENING and every write still looks fine on the way out.

So this module runs those checks in code and REFUSES. It never asks. There is nobody
to ask, and an autonomous agent that blocks on a question is just a broken cron job.

FOUR CLASSES ARE OWNER-ONLY AND NO SETTING IN THIS FILE UNLOCKS THEM.
  PURCHASE    the owner excluded it. Also structural: money leaving a bank has no
              undo, and the rule below is that nothing unwalkable runs unattended.
  TERMS       CLAUDE.md: "ACCEPTING TERMS stays owner-only, no exception." Accepting
              a contract on someone's behalf is not a capability question. Surface
              the prompt and wait, however long that takes.
  CREDENTIAL  rotating the eBay refresh token invalidates the owner's own access and
              cannot be undone from inside this repo. Not a thing to discover at 3am.
  ACCOUNT     return / payment / fulfilment policy and the store subscription are
              contractual and financial commitments, not merchandising.

UNDO IS A THREE-VALUED PROPERTY, NOT A BOOLEAN, AND GETTING THAT WRONG IS WHY THE
FIRST DRAFT OF THIS FILE WAS BROKEN. A price change has a literal reversing command.
A sent buyer message has none: it is in the buyer's inbox forever. But those are not
the same as a purchase, because a message CAN be corrected by a follow-up, and its
blast radius is one conversation. Collapsing all three into reversible=True/False
either bans buyer replies outright or pretends a payment can be walked back.

    "command"     a literal shell command puts it back. Must be supplied and is
                  recorded in the journal.
    "correction"  cannot be undone, but a follow-up can correct it, and the damage is
                  bounded by a check that runs BEFORE the send (honesty gate for
                  messages, margin floor for offers). Reactive classes only.
    "none"        nothing walks it back. Structurally owner-only, whatever the
                  disposition field says.

ACTIVATION IS DATED, NOT IMMEDIATE, AND THE DATE IS CURRENTLY A HOLDING DATE, NOT AN
AUTHORIZATION. It was authored as 2026-09-19. On 2026-09-17 the owner took this stack into
master to preserve the work but DEFERRED the arming, because auto-arming inside the
2026-10-16 freeze would be a standing pre-authorization, which the root CLAUDE.md's CRITICAL
rules otherwise refuse (one approval covers ONE action, never a later one). It is now
2026-10-17. MOVING THIS LINE IS AN OWNER DECISION, not a maintenance edit.
Until it opens this runs in SUPERVISED mode: autopilot proposes and journals, and the
commit still wants a human. The flip is automatic, but crossing it requires an
EXTERNAL date reading (see clock.py), because a container clock that jumps forward is
a documented fact in this repo and "the agent went live 4 days early because the VM
guessed" is a bad way to find out.

SINCE 2026-09-24 CROSSING ACTIVATION ARMS NOTHING BY ITSELF. Each class runs unattended only
when its dial in the owner's charter (product data/autonomy/charter.json) reads 'auto', and a
freeze in the charter beats any dial. See "approval dials" below.

HOW A CALLER USES IT:

    import autonomy
    d = autonomy.authorize("PRICING", "cruise-kit",
                           action="price 29.99 -> 28.99",
                           reversal="python reprice_apply.py cruise --price 29.99 --commit",
                           margin_after=0.19, price_change_pct=-0.033)
    if not d.ok:
        print(d.reason); return
    ... do the write ...
    journal.record(...)

    python autonomy.py                   # the whole policy, in human words
    python autonomy.py --preflight       # are the gates green right now
    python autonomy.py --stop "reason"   # engage the kill switch
    python autonomy.py --resume
    python autonomy.py --selftest
"""
import datetime as dt
import json
import os
import re
import sys
from collections import namedtuple
from pathlib import Path

import charter
import clock
import journal

HERE = Path(__file__).parent
DIR = HERE / "product data" / "autonomy"
STOP_FILE = DIR / "STOP"
STATE_FILE = DIR / "state.json"

ACTIVATION = dt.date(2026, 10, 17)  # deferred from 2026-09-19 on 2026-09-17, owner decision

# ---------------------------------------------------------------- approval dials
# WHAT MAY RUN WITHOUT A PER-ACTION YES IS THE OWNER'S CALL, AND IT LIVES IN THE CHARTER
# (`product data/autonomy/charter.json`, read through charter.py), ONE DIAL PER KIND OF ACTION:
# auto, batch, ask or never. Only 'auto' lets authorize() through; the rest want the owner.
#
# THIS REPLACED `SCOPED_GRANTS` ON 2026-09-24. The one grant it held (the brand re-skin, MEDIA
# only, owner 2026-09-19, expiring 2026-10-16) is now the MEDIA dial: 'auto' with an `until`
# date. The reasoning that made the grant safe carries over unchanged, because a dial is the
# same thing with a name the owner can read:
#   - it skips exactly ONE thing, the human confirm. Margin, honesty, velocity, the caps and
#     the price floors all still run on an 'auto' action, and a refusal on any of them refuses;
#   - it is dated, so it cannot quietly become the new normal;
#   - it is one line in one file, so closing it is one edit.
#
# AND IT CHANGES WHAT HAPPENS ON ACTIVATION, ON PURPOSE. Before the dials, crossing ACTIVATION
# armed all eight autonomous classes at once. Now crossing it only lets an OPEN-ENDED 'auto'
# dial (one with no `until`) take effect; a class whose dial reads 'ask' stays supervised
# after ACTIVATION exactly as before it. Nothing becomes more autonomous until the owner turns
# a dial. Owner go on docs/goal-driven-design.md, 2026-09-24.
#
# A FREEZE BEATS A DIAL. A listing the charter freezes is refused for the frozen kinds of
# action whatever its dial says (the 16 kits, while their freeze runs).


def dial_allows(cls, m):
    """(ok, reason). Whether the charter lets this class run without a per-action yes."""
    value, entry = charter.dial(cls)
    until = (entry or {}).get("until")
    held = f"SUPERVISED until {ACTIVATION.isoformat()}. " if m == SUPERVISED else ""
    if value != "auto":
        ended = (f"its 'auto' ended {until}, so it " if until and (entry or {}).get("dial") == "auto"
                 else "")
        return False, (f"{held}The charter dial for {cls} reads '{value}': {ended}needs the "
                       f"owner's yes. The proposal is journalled; only an 'auto' dial runs "
                       f"without one.")
    if m == SUPERVISED and not until:
        return False, (f"{held}The {cls} dial is an open-ended 'auto', which takes effect only "
                       f"after that date. A dated 'auto' (with an until) works before it.")
    return True, f"charter dial {cls}=auto" + (f" until {until}" if until else "")


SUPERVISED = "SUPERVISED"
AUTONOMOUS = "AUTONOMOUS"
HALTED = "HALTED"

AUTO = "autonomous"
OWNER_ONLY = "owner-only"

BY_COMMAND = "command"
BY_CORRECTION = "correction"
NO_UNDO = "none"

Decision = namedtuple("Decision", "ok reason mode cls key")


# ---------------------------------------------------------------- action classes

# daily_cap is per calendar day, counted off the journal so a crashed run cannot
# forget what it already spent, and so the count and the audit trail can never
# disagree. THE NUMBERS LIVE IN THE CHARTER since 2026-10-28 (owner "Fix 1 to 7"), each as
# `daily_cap` on its kind's dial (python charter.py shows them); None below is filled from there
# just after this dict. The comments beside each kind keep the history of its number. undo=NO_UNDO forces owner-only regardless of the disposition field.
CLASSES = {
    "PRICING":    dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                       what="change a listing's price or volume-pricing tiers"),
    # PROMO 2 -> 25, LISTING 1 -> 5, MEDIA 18 -> 40, FULFILMENT 12 -> 50, SUPPLIER_SWAP 3 -> 20 and
    # DAILY_STORE_WIDE_CAP 18 -> 80 (owner, 2026-10-28: "yes 1 to 6"). Every dial and per-action check is unchanged.
    "PROMO":      dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                       what="change a promoted-listing bid, enrol or unenrol an ad"),
    # COPY 2 -> 25 (owner, 2026-10-28: "Increase the daily title change cap to 25"). Each change
    # still needs its own yes (charter dial COPY=ask); DAILY_STORE_WIDE_CAP still bounds the day.
    "COPY":       dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                       what="rewrite a title, aspect, description or cross-link"),
    "LISTING":    dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                       what="publish, republish or end a listing"),
    # MEDIA is at 18 because THAT IS THE CATALOGUE SIZE, and because the re-skin is bounded by
    # per-listing idempotency rather than by this number (see reskin_apply.already_done). The
    # other proactive caps stay LOWER ON PURPOSE and should not be raised to match: PRICING,
    # PROMO and COPY change what a buyer PAYS or what the listing SAYS, which is a different
    # risk from changing a picture. LISTING stays at 1 because publishing is the one action that
    # creates a new indexable page rather than editing an existing one.
    "MEDIA":      dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                       what="compose and attach gallery images or video"),
    "FULFILMENT": dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                       what="resolve an order to a prep plan, build the supplier cart, "
                            "fill the buyer's address. STOPS AT PAY."),

    # Cannot be unsent. Allowed because the damage is bounded BEFORE the send: the
    # honesty gate runs on the drafted text, the margin floor runs on the offer.
    # Records only: swaps a dead part's supplier and cost in fulfillment.json and listings.json,
    # never an eBay call. Undone by `backups.py undo`. Owner dial and 12% floor 2026-09-28.
    "SUPPLIER_SWAP": dict(disposition=AUTO, daily_cap=None, undo=BY_COMMAND,
                          what="swap a DEAD part to its same-photo backup in the records"),

    "MESSAGE":    dict(disposition=AUTO, daily_cap=None, undo=BY_CORRECTION,
                       what="reply to a buyer message"),
    "GROWTH":     dict(disposition=AUTO, daily_cap=None, undo=BY_CORRECTION,
                       what="send an offer to watchers or request feedback"),

    "PURCHASE":   dict(disposition=OWNER_ONLY, daily_cap=0, undo=NO_UNDO,
                       what="pay for anything. Excluded by the owner, and money out "
                            "of a bank has no undo."),
    "TERMS":      dict(disposition=OWNER_ONLY, daily_cap=0, undo=NO_UNDO,
                       what="accept eBay / AliExpress / Firebase terms or policy "
                            "changes. Owner-only with no exception, per CLAUDE.md."),
    "CREDENTIAL": dict(disposition=OWNER_ONLY, daily_cap=0, undo=NO_UNDO,
                       what="rotate or replace an API credential. Locks the owner out "
                            "if it goes wrong and cannot be undone from here."),
    "ACCOUNT":    dict(disposition=OWNER_ONLY, daily_cap=0, undo=NO_UNDO,
                       what="change return / payment / fulfilment policy or the store "
                            "subscription. Contractual and financial, not merchandising."),
}

# Store-wide ceiling across every proactive autonomous class in a day.
#
# RAISED 3 -> 6 -> 18 ON 2026-09-19, and 18 IS THE CATALOGUE SIZE RATHER THAN A ROUND NUMBER.
# That is the whole argument, and it is why this is the LAST raise that means anything: with the
# per-listing idempotency guard now enforced (see reskin_apply.already_done), a listing cannot be
# acted on twice, so a cap ABOVE the catalogue size would only ever permit repeats. 18 permits
# exactly one pass over every listing and nothing more.
#
# THE TWO BOUNDS, and they are different things:
#   * THIS CAP bounds BLAST RADIUS. It is what stops a runaway loop, and it is why the number
#     should never be removed: a guardrail that stops running is worse than one that refuses.
#   * IDEMPOTENCY bounds the WORK. Each listing can only be re-skinned once, so the ceiling is
#     the catalogue, not the cap. That is what makes a high cap safe to grant.
#
# WHAT THE EVIDENCE SAYS, in both directions:
#   FOR:
#     * "velocity flags kill accounts in rehab" was ASSERTED and NEVER MEASURED, and the rehab
#       label was retired on 2026-09-19 when the seller dashboard read ABOVE STANDARD with 0.00%
#       on all four defect metrics.
#     * 2026-09-16: THIRTY TWO offer PUTs across all 16 listings in ONE RUN, and the account was
#       fine afterwards. That is a full-catalogue revision, which is exactly what this cap now
#       permits.
#     * 2026-07-27: FOUR listings published in a single day, plus 2 on 07-26 and 2 on 07-25, and
#       the account still read Above Standard six days later.
#   AGAINST:
#     * Those precedents are PUBLISHES and POLICY CHANGES. Neither is a rapid run of GALLERY
#       revisions, which is what the re-skin is, so neither is a direct measurement of this.
#     * One data point at 32 is still one data point.
# SO THIS REMAINS A JUDGEMENT CALL, but a better-bounded one than the 6 it replaces: 18 is the
# size of the work, not a guess about the account. If the account ever shows a warning, a velocity
# notice or a defect uptick after a batch day, the FIRST thing to lower is this constant.
# RAISED 18 -> 80 on 2026-10-28 (owner "yes 1 to 6"): the catalogue had grown to 78 listings, so
# the argument above (the cap is the size of one pass over the catalogue) now gives about 80.
for _kind, _spec in CLASSES.items():
    if _spec["daily_cap"] is None:
        _spec["daily_cap"] = charter.daily_cap(_kind)
        if _spec["daily_cap"] is None:
            raise charter.CharterError(f"the charter's {_kind} dial has no daily_cap")
DAILY_STORE_WIDE_CAP = charter.limit("daily_actions_store_wide")   # the charter's, since 2026-10-28
REACTIVE = ("FULFILMENT", "MESSAGE")

# Classes whose actions change what the store earns per sale. For these the margin
# floor is mandatory rather than optional. COPY and MEDIA are absent on purpose: a
# title rewrite costs no margin, and demanding one there would freeze the thinnest
# listings out of the very changes most likely to fix them.
MONEY_CLASSES = ("PRICING", "PROMO", "GROWTH", "SUPPLIER_SWAP")


# ---------------------------------------------------------------------- the floors

# THE TWO MARGIN FLOORS LIVE IN THE CHARTER (limits autonomous_min_margin = 12% and
# offer_min_margin = 6%), read at call time by authorize(), since 2026-09-24. The reasoning is
# unchanged: the autonomous floor sits deliberately ABOVE the 6% offers floor, because that one
# was set for a human making one considered decision about one listing with the reasoning
# written down. An unattended agent repricing on a schedule needs more headroom, because the
# failure mode is not one bad offer, it is a slow drift toward the floor that nobody is reading.

# One price step, and total drift from the registry baseline before a human is wanted.
MAX_PRICE_STEP_PCT = 0.10
MAX_PRICE_DRIFT_PCT = 0.20
PRICE_FLOOR_ABS = 9.99           # below this the fixed-fee tier changes ($0.40 -> $0.30)

# Copy the store may never make. Every entry traces to a specific finding in CLAUDE.md,
# not to general caution, and the comment names which one. Unattended marketing copy is
# exactly where overclaim creeps in, and on an 83.3% feedback account one
# overclaim-driven return costs more than the sales the overclaim wins.
#
# BANS ARE SCOPED PER LISTING, AND THE FIRST VERSION OF THIS TABLE WAS NOT. That
# version banned "lanyard" store-wide because the FISHING kit ships no lanyard, and
# selfcheck.py immediately flagged the live dive-nav and cruise titles, both of which
# ship a lanyard and say so truthfully. That is exactly the aspect trap CLAUDE.md
# already documents: "aspect NAMES are category-specific, so a store-wide diff
# MANUFACTURES false positives". A ban is a fact about ONE product's bill of
# materials, not about the English language.
#
# GLOBAL entries are the ones that are undocumented for every component in the store,
# so they are unsafe to claim anywhere.
NEVER_CLAIM_GLOBAL = {
    r"\brust[\s-]?proof\b":     "no component is documented rustproof. The permitted "
                                "claim is 'stainless, corrosion resistant'.",
    r"\bsaltwater proof\b":     "not documented for any component",
    r"\b100%\s+waterproof\b":   "mesh and lined items are not submersible; only the "
                                "sealed pouch is, and only it may say so",
    r"\bunbreakable\b":         "not documented for any component",
    r"\bmilitary[\s-]?grade\b": "not documented for any component",
}

# Keyed by listings.json `key`. These are bans ONLY for that product.
NEVER_CLAIM_BY_LISTING = {
    "ski-snowboard-travel-kit": {
        r"\bpadded\b": "the bag is an UNPADDED polyester sleeve, and saying so is this "
                       "listing's entire moat. CLAUDE.md: do NOT add the word padded.",
    },
    "fishing-tool-kit": {
        r"\bsheath(s|ed)?\b": "no sheath ships. The supplier title says otherwise and "
                              "the gallery shows neither.",
        r"\blanyard\b": "no lanyard ships. The wire across the handles is the return spring.",
        r"\b([5-9]|1\d)[\s-]?(pc|pcs|piece)\b":
            "the piece count is 4 and must never grow. The lane pads counts; we do not.",
    },
    "scuba-mesh-gear-bag-kit": {
        r"\bxxl\b": "ours is 70x28x28cm. A 60L comp calls itself XXL, so the claim "
                    "would overclaim.",
        r"\bshoulder strap\b": "nothing in our records documents one.",
    },
}


# Copy that reads machine made to a buyer (audit 2026-10-25, owner "Yes all"). Not false claims, but
# the hype, the leaked back office words, the British spelling a US buyer trips on, and God's names
# written in full on paper that will be thrown away. Applies to every listing, post and Etsy text.
SLOP = {
    r"\beverything you need\b|\bzero risk\b|\bcrystal[\s-]?clear\b|\bgame[\s-]?changer\b|"
    r"\belevate\b|\bmust[\s-]?have\b|\bnext[\s-]?level\b|\beffortless(ly)?\b|\blook no further\b|"
    r"\bsay goodbye to\b|\bunleash\b|\bultimate\b|\bjust works\b|\bperforming like new\b":
        "hype a buyer reads as machine written: say what the thing does instead",
    r"\bsupplier'?s record\b|\bthe record (shows|says|describes)\b|"
    r"\bthe supplier'?s (own |material|spec|measure|length|size|images?)":
        "back office words: give the fact, or say 'about' when it is a stated size",
    r"\bcolour|\bflavour|\bfavourite|\btravell(er|ers|ing|ed)\b|\bfibre|"
    r"\bcentre\b|\bsterilised\b|\borganiser|\bjewellery\b|\baluminium\b|\bmetres?\b":
        "British spelling: the buyers are in the US",
    "\u05d9\u05d4\u05d5\u05d4|\u05d0\u05dc\u05d4\u05d9\u05e0\u05d5|\u05d0\u05dc\u05d5\u05d4\u05d9\u05e0\u05d5|"
    "\u05d0\u05dc\u05d4\u05d9\u05dd|\u05d0\u05dc\u05d5\u05d4\u05d9\u05dd":
        "God's name in full: write \u05d4\u05f3 and \u05d0\u05dc\u05e7\u05d9\u05e0\u05d5, as printed cards do",
}


def bans_for(key):
    """Every banned pattern that applies to this listing: global plus its own."""
    out = dict(NEVER_CLAIM_GLOBAL)
    out.update(SLOP)
    out.update(NEVER_CLAIM_BY_LISTING.get(key or "", {}))
    return out


# Kept as a name because selfcheck and docs refer to the full vocabulary size.
NEVER_CLAIM = dict(NEVER_CLAIM_GLOBAL)
for _scoped in NEVER_CLAIM_BY_LISTING.values():
    NEVER_CLAIM.update(_scoped)

# Claims that are fine in general but must be backed by the registry FOR THAT LISTING.
# The agent may not invent a material, a capacity or an IP rating it cannot cite.
NEEDS_EVIDENCE = (r"\bmaterial\b", r"\b\d+\s?l\b", r"\b\d+\s?litre", r"\bip\d{2}\b")


# --------------------------------------------------------------------- kill switch

def stopped():
    """(bool, reason). File-based so it survives a crash and a new session."""
    if os.environ.get("WAVEBREAK_AUTOPILOT", "").lower() in ("off", "0", "stop", "no"):
        return True, "WAVEBREAK_AUTOPILOT is set to off in the environment"
    if STOP_FILE.exists():
        try:
            return True, (STOP_FILE.read_text(encoding="utf-8").strip()
                          or "STOP file present, no reason recorded")
        except OSError:
            return True, "STOP file present but unreadable"
    return False, ""


def engage_stop(reason):
    STOP_FILE.parent.mkdir(parents=True, exist_ok=True)
    day, _ = clock.today_str()
    STOP_FILE.write_text(f"{day}: {reason}\n", encoding="utf-8")
    journal.record_note(f"AUTOPILOT STOPPED: {reason}", tag="stop")


def release_stop():
    if STOP_FILE.exists():
        STOP_FILE.unlink()
        journal.record_note("AUTOPILOT RESUMED", tag="resume")


# ------------------------------------------------------------------- circuit break

# Consecutive measured losses that trip the breaker. This is the self-improving loop
# growing teeth: an agent whose recent bets all lost should stop betting and let a
# human look, rather than keep spending the store's traffic on a theory that is not
# working.
LOSS_STREAK_HALT = 3


def loss_streak():
    outs = [e for e in journal.read_all() if e.get("type") == journal.OUTCOME]
    n = 0
    for e in reversed(outs):
        if e.get("verdict") == "loss":
            n += 1
        elif e.get("verdict") in ("win", "flat"):
            break
    return n


def mode():
    """SUPERVISED until activation, AUTONOMOUS after, HALTED if a gate says so."""
    halted, _ = stopped()
    if halted:
        return HALTED
    if loss_streak() >= LOSS_STREAK_HALT:
        return HALTED
    day, src = clock.today()
    if day is None or day < ACTIVATION:
        return SUPERVISED
    # Crossing the boundary demands an external reading ONCE, then it is cached, so a
    # later offline day cannot knock a live agent back into supervised mode.
    if src == clock.EXTERNAL:
        _mark_activated(day)
        return AUTONOMOUS
    return AUTONOMOUS if _activated_before() else SUPERVISED


def _state():
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _mark_activated(day):
    try:
        s = _state()
        if not s.get("activated_on"):
            s["activated_on"] = day.isoformat()
            STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
            STATE_FILE.write_text(json.dumps(s, indent=1), encoding="utf-8")
            journal.record_note(
                f"AUTONOMOUS mode activated on {day.isoformat()} (externally verified "
                f"date). Owner-only classes unchanged.", tag="activation")
    except OSError:
        pass


def _activated_before():
    return bool(_state().get("activated_on"))


# ------------------------------------------------------------------------ the gate

def copy_violations(text, key=None):
    """Every banned phrase present in text FOR THIS LISTING. Empty list means clean.

    key=None applies the global bans only. Passing the listing key is what stops a
    ban written about one product's bill of materials from condemning another
    product that truthfully ships the thing.
    """
    if not text:
        return []
    low = str(text).lower()
    out = [(pat, why) for pat, why in bans_for(key).items() if re.search(pat, low)]
    lines = [x.strip() for x in str(text).splitlines() if x.strip()]
    out += [("repeated line", f"{x!r} appears twice") for x in {x for x in lines if lines.count(x) > 1}]
    return out


def authorize(cls, key, action, reversal=None, correction=None, margin_after=None,
              price_change_pct=None, price_drift_pct=None, price_after=None,
              copy=None, evidence=None, eligible=None, is_offer=False,
              journal_refusal=True):
    """The single gate. Returns a Decision. Never prompts, never blocks, never asks.

    Order matters. The most absolute checks run first so a refusal reason names the
    most fundamental reason rather than an incidental one.
    """
    def no(reason):
        if journal_refusal:
            journal.record_refusal(cls, key, action, reason)
        return Decision(False, reason, mode(), cls, key)

    spec = CLASSES.get(cls)
    if not spec:
        return no(f"unknown action class {cls!r}. Add it to autonomy.CLASSES with a "
                  f"disposition, a cap and an undo path before using it.")

    if spec["disposition"] == OWNER_ONLY or spec["undo"] == NO_UNDO:
        return no(f"{cls} is OWNER-ONLY and no setting unlocks it: {spec['what']}")

    halted, why = stopped()
    if halted:
        return no(f"autopilot is STOPPED: {why}")

    streak = loss_streak()
    if streak >= LOSS_STREAK_HALT:
        return no(f"circuit breaker: {streak} measured losses in a row. Autopilot halts "
                  f"and wants a human read. Review `python journal.py --tail 30`, then "
                  f"clear with `python autonomy.py --resume`.")

    # The owner's charter: a freeze first (it beats any dial), then the dial for this class.
    # An unreadable charter REFUSES. Guessing a limit is how a check quietly stops running.
    try:
        fz = charter.frozen(key, cls)
        if fz:
            return no(f"FROZEN until {fz['until']} by the owner ({fz['id']}): {fz['plain']}")
        m = mode()
        allowed, dial_note = dial_allows(cls, m)
        if not allowed:
            return no(dial_note)
        floor = charter.limit("offer_min_margin" if is_offer else "autonomous_min_margin")
    except charter.CharterError as e:
        return no(f"the charter could not be read ({e}). Refusing rather than guessing a limit.")
    # Everything below still runs on an 'auto' action: the dial skips the human confirm and
    # nothing else.

    # An action nobody can walk back is never autonomous. This is the rule that makes
    # PURCHASE structurally impossible to authorize rather than merely disallowed.
    if spec["undo"] == BY_COMMAND and not reversal:
        return no(f"no reversal command supplied for this {cls} action. Every autonomous "
                  f"write records the literal command that undoes it.")
    if spec["undo"] == BY_CORRECTION:
        if cls not in REACTIVE and cls != "GROWTH":
            return no(f"{cls} cannot be undone by command and is not a reactive class, "
                      f"so it may not run unattended")
        if not (correction or reversal):
            return no(f"{cls} cannot be undone. Supply the correction path that would "
                      f"be used if this turns out wrong.")

    # Velocity. Rehab account: listing velocity flags are account-ending.
    spent = journal.spent_today(cls)
    if spent >= spec["daily_cap"]:
        return no(f"daily cap reached for {cls}: {spent}/{spec['daily_cap']} already "
                  f"committed today")
    if cls not in REACTIVE:
        wide = sum(journal.spent_today(c) for c in CLASSES
                   if c not in REACTIVE and CLASSES[c]["disposition"] == AUTO)
        if wide >= DAILY_STORE_WIDE_CAP:
            return no(f"store-wide daily cap reached: {wide}/{DAILY_STORE_WIDE_CAP} "
                      f"proactive actions already committed today (rehab velocity rule)")

    # Money. For a class that moves money the margin is REQUIRED, not optional. An
    # optional check is one a caller can skip by forgetting it, and this repo has been
    # bitten twice by exactly that shape (title_apply.py and promoted_bid_ab.py both
    # shipped without their registry write-back, so the registry rotted silently for
    # weeks). A COPY or MEDIA action legitimately does not touch margin and passes None.
    if cls in MONEY_CLASSES and margin_after is None:
        return no(f"{cls} moves money, so the post-action net margin must be supplied "
                  f"and checked. Refusing to act without it rather than assuming it is "
                  f"fine.")

    if margin_after is not None and margin_after < floor:
        return no(f"modelled net margin {margin_after:.1%} is under the "
                  f"{'offers' if is_offer else 'autonomous'} floor of {floor:.0%}")
    if price_after is not None and price_after < PRICE_FLOOR_ABS:
        return no(f"price {price_after} is below the {PRICE_FLOOR_ABS} floor (the fixed-fee "
                  f"tier changes underneath it)")
    if price_change_pct is not None and abs(price_change_pct) > MAX_PRICE_STEP_PCT:
        return no(f"price step {price_change_pct:+.1%} exceeds the {MAX_PRICE_STEP_PCT:.0%} "
                  f"single-step limit. Move in stages so each step stays measurable.")
    if price_drift_pct is not None and abs(price_drift_pct) > MAX_PRICE_DRIFT_PCT:
        return no(f"cumulative drift {price_drift_pct:+.1%} from the registry baseline "
                  f"exceeds {MAX_PRICE_DRIFT_PCT:.0%}. A repricing trend this large is a "
                  f"strategy change and wants a human.")

    # Honesty. The account cannot afford an overclaim-driven return.
    for pat, why in copy_violations(copy, key):
        return no(f"copy contains a banned claim ({pat}): {why}")
    if copy and evidence is not None and not evidence:
        for pat in NEEDS_EVIDENCE:
            hit = re.search(pat, str(copy).lower())
            if hit:
                return no(f"copy asserts {hit.group(0)!r} with no registry evidence cited. "
                          f"Do not invent a spec claim.")

    # eBay's own eligibility beats our arithmetic. CLAUDE.md records a whole approval
    # chain spent on a send eBay was never going to accept.
    if eligible is False:
        return no("eBay does not list this as eligible. Eligibility is eBay's call, not "
                  "ours, however good our own maths looks.")

    return Decision(True, f"allowed by the {dial_note} while {m}. Every class whose dial "
                          f"is not 'auto' still wants the owner's yes.", m, cls, key)


# ---------------------------------------------------------------------- preflight

def preflight(check_drift=True):
    """Gates that must be green before an unattended run does ANYTHING.

    Drift is the important one. listings.json is the input to every margin calculation
    in this repo, so if it disagrees with live eBay then the floors above are being
    evaluated against fiction.
    """
    out, ok = [], True

    day, src = clock.today()
    out.append(f"  clock          {day} ({src})")
    if src != clock.EXTERNAL:
        out.append("                 WARN no external reading. Dated decisions are suspect "
                   "and the activation gate will not open on a fallback date.")

    halted, why = stopped()
    out.append(f"  kill switch    {'ENGAGED: ' + why if halted else 'clear'}")
    ok = ok and not halted

    streak = loss_streak()
    out.append(f"  loss streak    {streak} (halts at {LOSS_STREAK_HALT})")
    ok = ok and streak < LOSS_STREAK_HALT

    # THE CREDENTIAL IS THE WHOLE SYSTEM'S SINGLE POINT OF FAILURE, and its remedy is
    # OWNER-ONLY by design, so it needs the longest possible warning. It does not BLOCK
    # a run: a token with 30 days left works perfectly today, and refusing to operate
    # would be an outage we caused ourselves. It escalates loudly instead.
    try:
        import cred_health
        lvl, left, msg = cred_health.status()
        out.append(f"  credential     {lvl}: {msg[:88]}")
        if lvl == cred_health.CRITICAL:
            out.append("                 ACT NOW. Rotation is owner-only and every script "
                       "in this repo stops when it expires.")
    except Exception as e:
        out.append(f"  credential     COULD NOT CHECK ({type(e).__name__}). Not a pass.")

    out.append(f"  mode           {mode()}")

    spent = {c: journal.spent_today(c) for c in CLASSES if CLASSES[c]["disposition"] == AUTO}
    wide = sum(v for c, v in spent.items() if c not in REACTIVE)
    detail = ", ".join(f"{c}={v}" for c, v in spent.items() if v)
    out.append(f"  budget today   {wide}/{DAILY_STORE_WIDE_CAP} proactive"
               + (f"  ({detail})" if detail else ""))

    if check_drift:
        drift_ok, note = _drift_clean()
        out.append(f"  registry       {note}")
        ok = ok and drift_ok

    return ok, out


def _drift_clean():
    """verify.py IN SYNC? A failed check is NOT a pass. That distinction is the whole
    lesson of the '0 aspects' false alarm and the phantom missing video."""
    import contextlib
    import io
    try:
        import verify
        buf = io.StringIO()
        rc = 0
        try:
            with contextlib.redirect_stdout(buf):
                rc = verify.main()
        except SystemExit as e:
            rc = e.code if isinstance(e.code, int) else 0
        text = buf.getvalue()
        if "IN SYNC" in text and rc in (0, None):
            return True, "IN SYNC (verify.py)"
        if not text.strip():
            return False, "COULD NOT CHECK (no output). Treated as a blocker, not a pass."
        first = next((l.strip() for l in text.splitlines() if "DRIFT" in l), "drift reported")
        return False, f"DRIFT: {first[:80]}"
    except Exception as e:
        return False, f"COULD NOT CHECK ({type(e).__name__}: {e}). Treated as a blocker."


# ----------------------------------------------------------------------- reporting

def describe():
    day, src = clock.today()
    m = mode()
    lines = ["WAVEBREAK8 AUTONOMY POLICY", "",
             f"  today   {day} ({src})",
             f"  mode    {m}"]
    if m == SUPERVISED and day:
        lines.append(f"          open-ended 'auto' dials take effect from "
                     f"{ACTIVATION.isoformat()} ({(ACTIVATION - day).days} days)")
    lines += ["", "  CAPABLE OF RUNNING UNATTENDED. Whether each one may is its charter dial "
                  "(python charter.py)"]
    for c, s in CLASSES.items():
        if s["disposition"] == AUTO:
            ok, _ = dial_allows(c, m)
            lines.append(f"    {c:<11} {'RUNS' if ok else 'wants a yes':<12} cap "
                         f"{s['daily_cap']}/day  undo by {s['undo']:<10} {s['what']}")
    lines += ["", "  OWNER-ONLY (no setting in this file unlocks these)"]
    for c, s in CLASSES.items():
        if s["disposition"] == OWNER_ONLY:
            lines.append(f"    {c:<11} {s['what']}")
    lines += ["",
              f"  store-wide proactive cap   {DAILY_STORE_WIDE_CAP}/day "
              f"(reactive classes {', '.join(REACTIVE)} exempt)",
              f"  net margin floor           "
              f"{charter.limit('autonomous_min_margin'):.0%} "
              f"({charter.limit('offer_min_margin'):.0%} for watcher offers), from the charter",
              f"  price step / total drift   {MAX_PRICE_STEP_PCT:.0%} / "
              f"{MAX_PRICE_DRIFT_PCT:.0%}, absolute floor ${PRICE_FLOOR_ABS}",
              f"  banned claims              {len(NEVER_CLAIM_GLOBAL)} global + "
              f"{sum(len(v) for v in NEVER_CLAIM_BY_LISTING.values())} listing-scoped, "
              f"see autonomy.bans_for()",
              f"  circuit breaker            halts after {LOSS_STREAK_HALT} measured "
              f"losses in a row"]
    return "\n".join(lines)


def selftest():
    import tempfile
    ok = True
    with tempfile.TemporaryDirectory() as td:
        os.environ["WAVEBREAK_JOURNAL"] = str(Path(td) / "j.jsonl")
        # DERIVED FROM ACTIVATION, NOT HARDCODED. The first draft hardcoded these and moving
        # the activation date silently broke every AUTONOMOUS-path assertion below, because a
        # faked "today" that no longer lands past ACTIVATION puts mode() back in SUPERVISED.
        os.environ["WAVEBREAK_FAKE_TODAY"] = (ACTIVATION + dt.timedelta(days=1)).isoformat()
        globals()["STOP_FILE"] = Path(td) / "STOP"
        globals()["STATE_FILE"] = Path(td) / "state.json"

        def check(label, d, want):
            nonlocal ok
            if d.ok is want:
                print(f"  {label} OK")
            else:
                print(f"  FAIL {label}: ok={d.ok} reason={d.reason}")
                ok = False

        # THE SAFETY PROPERTY FIRST, BEFORE ANY ACTIVATION STATE EXISTS. A date past
        # activation that came from a FALLBACK reading must NOT open the gate. This is
        # the container-clock-jump defence and it is the reason the first draft of this
        # selftest failed: a faked date is deliberately not an external one.
        if mode() != SUPERVISED:
            print("  FAIL: post-activation FALLBACK date opened the gate with no prior "
                  "external crossing")
            ok = False
        else:
            print("  fallback date alone does NOT activate OK")

        # Now record the crossing the way production records it: once, externally, then
        # cached. Everything below tests the AUTONOMOUS path.
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps({"activated_on": ACTIVATION.isoformat()}), encoding="utf-8")
        if mode() != AUTONOMOUS:
            print(f"  FAIL: cached activation did not take (mode={mode()})")
            ok = False
        else:
            print("  cached activation survives an offline day OK")

        # THE DIALS, AGAINST THE REAL CHARTER. Crossing ACTIVATION no longer arms a class
        # whose dial reads 'ask'. This is the property the owner approved on 2026-09-24:
        # nothing becomes more autonomous until the owner turns a dial.
        good = dict(action="x", reversal="python undo.py", margin_after=0.28)
        d = authorize("PRICING", "k", **good)
        check("an 'ask' dial still refuses after ACTIVATION", d, False)
        if "dial" not in d.reason:
            print(f"  FAIL: wrong reason for the ask dial: {d.reason}")
            ok = False
        # The real charter holds no freeze since 2026-10-20 (owner), so the freeze checks below
        # read a copy of it, real dials unchanged, with one test freeze added.
        fz = json.loads(charter.PATH.read_text(encoding="utf-8"))
        fz["freezes"] = [{"id": "test", "plain": "test", "keys": ["cruise-kit", "dive-nav-kit"],
                          "classes": ["COPY", "MEDIA", "LISTING"], "until": "2026-11-15",
                          "source": "test"}]
        (Path(td) / "frozen.json").write_text(json.dumps(fz), encoding="utf-8")
        os.environ["WAVEBREAK_CHARTER"] = str(Path(td) / "frozen.json")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-10-01"
        check("a frozen kit is refused for COPY inside the freeze",
              authorize("COPY", "cruise-kit", action="x", reversal="u"), False)
        d = authorize("FULFILMENT", "cruise-kit", **good)
        if "FROZEN" in d.reason:
            print(f"  FAIL: the kit freeze leaked into FULFILMENT: {d.reason}")
            ok = False
        else:
            print("  the kit freeze does not touch FULFILMENT OK")
        os.environ["WAVEBREAK_FAKE_TODAY"] = "2026-09-20"
        check("the dated MEDIA dial runs while SUPERVISED",
              authorize("MEDIA", "remote-organizer-4", action="x", reversal="u"), True)
        check("the MEDIA dial still loses to the kit freeze",
              authorize("MEDIA", "dive-nav-kit", action="x", reversal="u"), False)
        os.environ.pop("WAVEBREAK_CHARTER", None)
        # The day after MEDIA's own `until`, read from the charter: the owner moves that date.
        os.environ["WAVEBREAK_FAKE_TODAY"] = (dt.date.fromisoformat(
            charter.load()["dials"]["MEDIA"]["until"]) + dt.timedelta(days=1)).isoformat()
        check("the MEDIA dial is closed after its until date",
              authorize("MEDIA", "remote-organizer-4", action="x", reversal="u"), False)
        (Path(td) / "broken.json").write_text("{", encoding="utf-8")
        os.environ["WAVEBREAK_CHARTER"] = str(Path(td) / "broken.json")
        check("an unreadable charter refuses (fails closed)",
              authorize("MEDIA", "remote-organizer-4", action="x", reversal="u"), False)

        # Everything below tests the MECHANISM, so it runs on a copy of the charter with every
        # non-'never' dial turned to auto, on a day after every freeze has ended. Testing today's
        # settings is the charter's own job.
        charter.test_copy(td)
        ends = [dt.date.fromisoformat(f["until"]) for f in charter.load()["freezes"]]
        os.environ["WAVEBREAK_FAKE_TODAY"] = (max(ends + [ACTIVATION]) + dt.timedelta(days=1)).isoformat()

        good = dict(action="x", reversal="python undo.py", margin_after=0.28)
        check("plain pricing action allowed", authorize("PRICING", "k", **good), True)
        check("PURCHASE refused", authorize("PURCHASE", "k", **good), False)
        check("TERMS refused", authorize("TERMS", "k", **good), False)
        check("CREDENTIAL refused", authorize("CREDENTIAL", "k", **good), False)
        check("ACCOUNT refused", authorize("ACCOUNT", "k", **good), False)
        check("unknown class refused", authorize("NOPE", "k", **good), False)
        check("no reversal refused",
              authorize("PRICING", "k", action="x", margin_after=0.28), False)
        check("MESSAGE allowed with a correction path",
              authorize("MESSAGE", "k", action="reply", correction="send a follow-up"), True)
        check("MESSAGE refused with no correction path",
              authorize("MESSAGE", "k", action="reply"), False)
        check("thin margin refused",
              authorize("PRICING", "k", action="x", reversal="u", margin_after=0.04), False)
        check("offer allowed at the 6pct offer floor",
              authorize("GROWTH", "k", action="x", correction="offer expires",
                        margin_after=0.07, is_offer=True), True)
        check("big price step refused",
              authorize("PRICING", "k", action="x", reversal="u", price_change_pct=-0.25), False)
        check("price under the absolute floor refused",
              authorize("PRICING", "k", action="x", reversal="u", price_after=8.50), False)
        check("scoped ban refused on the listing it applies to",
              authorize("COPY", "ski-snowboard-travel-kit", action="x", reversal="u",
                        copy="Padded ski bag protects your gear"), False)
        check("that same word is ALLOWED on a listing it was never about",
              authorize("COPY", "cruise-kit", action="x", reversal="u",
                        copy="Padded shoulder rest included"), True)
        check("global ban refused anywhere",
              authorize("COPY", "cruise-kit", action="x", reversal="u",
                        copy="Rustproof stainless pliers"), False)
        check("piece-count inflation refused on the fishing kit",
              authorize("COPY", "fishing-tool-kit", action="x", reversal="u",
                        copy="7 piece angler set"), False)
        check("a truthful lanyard claim survives on a kit that ships one",
              authorize("COPY", "cruise-kit", action="x", reversal="u",
                        copy="Cruise kit with lanyard and badge holder"), True)
        check("uncited litre claim refused",
              authorize("COPY", "scuba", action="x", reversal="u",
                        copy="Huge 60L mesh duffle", evidence=""), False)
        check("clean copy allowed with NO margin supplied",
              authorize("COPY", "ski", action="x", reversal="u",
                        copy="Unpadded polyester ski sleeve, honestly described"), True)
        check("money class refused when margin is omitted",
              authorize("PROMO", "k", action="bid up", reversal="u"), False)
        check("pro-dive at its real 10.3pct refused for a money action",
              authorize("PROMO", "pro-dive-kit", action="bid up", reversal="u",
                        margin_after=0.103), False)
        check("ineligible refused",
              authorize("GROWTH", "k", action="x", correction="c", eligible=False), False)

        engage_stop("selftest")
        check("kill switch refuses everything", authorize("PRICING", "k", **good), False)
        release_stop()
        check("resume restores", authorize("PRICING", "k", **good), True)

        os.environ["WAVEBREAK_FAKE_TODAY"] = (ACTIVATION - dt.timedelta(days=30)).isoformat()
        d = authorize("PRICING", "k", **good)
        check("supervised before activation", d, False)
        if "SUPERVISED" not in d.reason:
            print(f"  FAIL: wrong supervised reason: {d.reason}")
            ok = False
        os.environ["WAVEBREAK_FAKE_TODAY"] = (ACTIVATION + dt.timedelta(days=1)).isoformat()

        # Velocity. THE ASSERTIONS ARE AGAINST THE CONSTANTS, NOT AGAINST LITERAL NUMBERS.
        # The first version hardcoded "the third call is refused" and "record one more and the
        # store-wide cap bites", which was correct at a cap of 3 and went stale the moment the
        # owner raised it to 6 on 2026-09-19. A self-test that fails when a POLICY changes is
        # testing the policy rather than the mechanism, which is not its job. Now it fills to
        # whatever the cap actually is, so it keeps working at any number and still proves the
        # cap bites.
        for i in range(CLASSES["PRICING"]["daily_cap"]):
            journal.record("PRICING", f"k{i}", "x", "r", "u")
        check("daily class cap refuses the next one", authorize("PRICING", "k", **good), False)

        # Top the store-wide count up to its own limit with a different class, then check that
        # yet another class is refused.
        already = sum(journal.spent_today(c) for c in CLASSES
                      if c not in REACTIVE and CLASSES[c]["disposition"] == AUTO)
        for i in range(DAILY_STORE_WIDE_CAP - already):
            journal.record("COPY", f"c{i}", "x", "r", "u")
        check("store-wide cap refuses a different class too",
              authorize("PROMO", "k", **good), False)
        check("reactive class exempt from the store-wide cap",
              authorize("FULFILMENT", "k", **good), True)

        for i in range(LOSS_STREAK_HALT):
            a = journal.record("PROMO", f"z{i}", "x", "r", "u")
            journal.record_outcome(a["id"], "loss")
        check("circuit breaker halts even a reactive class",
              authorize("FULFILMENT", "k", **good), False)

        for k in ("WAVEBREAK_JOURNAL", "WAVEBREAK_FAKE_TODAY", "WAVEBREAK_CHARTER"):
            os.environ.pop(k, None)
    return ok


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return 0 if selftest() else 1
    if "--stop" in a:
        i = a.index("--stop")
        engage_stop(a[i + 1] if i + 1 < len(a) else "stopped by hand")
        print("Autopilot STOPPED. Nothing will commit until --resume.")
        return 0
    if "--resume" in a:
        release_stop()
        print("Autopilot resumed.")
        return 0
    if "--preflight" in a:
        ok, lines = preflight()
        print("PREFLIGHT")
        print("\n".join(lines))
        print(f"\n  -> {'GREEN, autopilot may run' if ok else 'BLOCKED, autopilot will not commit'}")
        return 0 if ok else 10
    print(describe())
    return 0


if __name__ == "__main__":
    sys.exit(main())
