"""Publish the every-minute link sender (worker.js) to Cloudflare. Run from the repo root:
    python cloudflare/dm-worker/deploy.py            # DRY RUN: says what it would do
    python cloudflare/dm-worker/deploy.py --commit   # creates the storage, marks the ledger's sent comments, publishes
    python cloudflare/dm-worker/deploy.py --off --commit   # publishes it switched off (sends nothing)
Old Man Winter (MASK) is on unless --off. Up Again (DOG, since 2026-12-08) is OFF unless --upagain-on: switch it on only
on the owner's word after a test message has arrived (calendar up-again-dog-word-reply).
Needs CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN and META_DM_TOKEN in the environment. The key is stored on
Cloudflare as a secret; it is never printed."""
import datetime as dt, json, os, sys
from pathlib import Path
import requests
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from gift_counts import UP_AGAIN   # the Up Again counts namespace, where the film codes ("code|<media id>") live


def main():
    commit, live = "--commit" in sys.argv, "--off" not in sys.argv
    upagain = "--upagain-on" in sys.argv
    if not commit:
        print(f"DRY RUN: would publish wb8-dm, MASK {'ON' if live else 'OFF'}, Up Again DOG {'ON' if upagain else 'OFF'}, every minute")
        print(f"DRY RUN: would bind UPAGAIN_COUNTS to KV namespace {UP_AGAIN} (read only: film codes for the DOG link)")
        return 0
    import journal
    acct, head = os.environ["CLOUDFLARE_ACCOUNT_ID"], {"Authorization": "Bearer " + os.environ["CLOUDFLARE_API_TOKEN"]}
    base = f"https://api.cloudflare.com/client/v4/accounts/{acct}/"
    spaces = requests.get(base + "storage/kv/namespaces", headers=head, timeout=60).json()["result"]
    ns = next((x for x in spaces if x["title"] == "wb8-dm"), None)
    if not ns:
        ns = requests.post(base + "storage/kv/namespaces", headers=head, json={"title": "wb8-dm"}, timeout=60).json()["result"]
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    marked = 0
    for account, key in (("oldmanwinterco", "done"), ("upagaindogs", "done_upagaindogs")):   # each account's own record
        url = base + f"storage/kv/namespaces/{ns['id']}/values/{key}"
        r = requests.get(url, headers=head, timeout=60)
        done = r.json() if r.status_code == 200 else {}
        for e in journal.actions(cls="COMMENT_REPLY"):   # what comment_reply.py already sent is never sent again
            a = str(e.get("action", ""))
            if a.startswith("dm ") and (e.get("key") or "oldmanwinterco") == account:
                done.setdefault(a[3:], {"state": "sent", "who": "ledger", "text": str(e.get("before", ""))[:120], "at": now})
        requests.put(url, headers=head, data=json.dumps(done), timeout=60).raise_for_status()
        marked += len(done)
    meta = {"main_module": "worker.js", "compatibility_date": "2026-01-01", "bindings": [
        {"type": "kv_namespace", "name": "DM", "namespace_id": ns["id"]},
        {"type": "kv_namespace", "name": "UPAGAIN_COUNTS", "namespace_id": UP_AGAIN},
        {"type": "plain_text", "name": "DM_LIVE", "text": "1" if live else "0"},
        {"type": "plain_text", "name": "DM_LIVE_UPAGAIN", "text": "1" if upagain else "0"},
        {"type": "secret_text", "name": "META_DM_TOKEN", "text": os.environ["META_DM_TOKEN"]}]}
    r = requests.put(base + "workers/scripts/wb8-dm", headers=head, timeout=120, files={
        "metadata": (None, json.dumps(meta), "application/json"),
        "worker.js": ("worker.js", (HERE / "worker.js").read_text(encoding="utf-8"), "application/javascript+module")}).json()
    if not r.get("success"):
        print("NOT PUBLISHED:", [e.get("message") for e in r.get("errors") or []])
        return 1
    r = requests.put(base + "workers/scripts/wb8-dm/schedules", headers=head, json=[{"cron": "* * * * *"}], timeout=60).json()
    print(f"published wb8-dm, MASK {'ON' if live else 'OFF'}, Up Again DOG {'ON' if upagain else 'OFF'}; every minute: {r.get('success')}; {marked} comment(s) marked as answered")
    return 0 if r.get("success") else 1


if __name__ == "__main__":
    sys.exit(main())
