#!/usr/bin/env python3
"""dashboard.py - a small local web dashboard for the wavebreak8 eBay store.

Live-synced: every load (and the Sync button) pulls fresh from eBay -
  * active listings          (Trading GetMyeBaySelling)   -> price, qty, sold, watchers, thumb
  * business policies        (Sell Account API)           -> shipping / payment / return
  * merchant location        (Sell Inventory API)
No database, no cache: what you see is the account's current truth.

Run:  python dashboard.py           # serves http://localhost:8000
      python dashboard.py 9001      # custom port
Stop: Ctrl-C
"""

import json
import os
import re
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone

import list as L
from active_listings import trading

MARKETPLACE = "EBAY_US"
FULFILLMENT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "fulfillment.json")


# ---------- tiny XML helpers (attribute-tolerant) ----------

def xt(block, name):
    m = re.search(rf"<{name}\b[^>]*>(.*?)</{name}>", block, re.S)
    return m.group(1) if m else None


def unescape(s):
    if not s:
        return s
    return (s.replace("&amp;", "&").replace("&lt;", "<")
             .replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'"))


# ---------- live fetchers ----------

def fetch_listings(token):
    inner = ("<ActiveList><Include>true</Include>"
             "<Pagination><EntriesPerPage>200</EntriesPerPage>"
             "<PageNumber>1</PageNumber></Pagination></ActiveList>")
    xml = trading("GetMyeBaySelling", token, inner)
    items = []
    for it in re.findall(r"<Item>(.*?)</Item>", xml, re.S):
        head = it.split("<Variations>")[0]
        sell = re.search(r"<SellingStatus>(.*?)</SellingStatus>", head, re.S)
        sell = sell.group(1) if sell else ""
        price = xt(sell, "CurrentPrice") or xt(head, "BuyItNowPrice") or "0"
        nvar = len(re.findall(r"<Variation>", it))
        items.append({
            "id": xt(head, "ItemID"),
            "title": unescape(xt(head, "Title") or ""),
            "sku": xt(head, "SKU") or "",
            "price": float(price),
            "qty": int(xt(head, "QuantityAvailable") or xt(head, "Quantity") or 0),
            "sold": int(xt(sell, "QuantitySold") or 0),
            "watch": int(xt(head, "WatchCount") or 0),
            "nvar": nvar,
            "thumb": xt(head, "GalleryURL") or "",
            "url": xt(head, "ViewItemURL") or "",
            "has_sku": bool(xt(head, "SKU")),
        })
    return items


def fetch_policies(token):
    out = {}
    for path, key, idk, envk in (
        ("fulfillment_policy", "fulfillmentPolicies", "fulfillmentPolicyId", "EBAY_FULFILLMENT_POLICY_ID"),
        ("payment_policy", "paymentPolicies", "paymentPolicyId", "EBAY_PAYMENT_POLICY_ID"),
        ("return_policy", "returnPolicies", "returnPolicyId", "EBAY_RETURN_POLICY_ID"),
    ):
        ok, resp = L.api("GET",
                         f"/sell/account/v1/{path}?marketplace_id={MARKETPLACE}", token)
        active = L.cfg(envk)  # the policy this store actually uses
        pols = resp.get(key, []) if ok else []
        rows = [{"name": p.get("name"), "id": p.get(idk),
                 "active": p.get(idk) == active} for p in pols]
        rows.sort(key=lambda r: not r["active"])  # active one first
        out[path] = rows
    return out


def fetch_location(token):
    ok, resp = L.api("GET", "/sell/inventory/v1/location?limit=100", token)
    locs = resp.get("locations", []) if ok else []
    out = []
    for l in locs:
        addr = (l.get("location") or {}).get("address") or {}
        out.append({
            "key": l.get("merchantLocationKey"),
            "status": l.get("merchantLocationStatus"),
            "city": addr.get("city"), "country": addr.get("country"),
        })
    return out


def load_fulfillment():
    """Local reorder registry (fulfillment.json). Read-only, never hits eBay."""
    try:
        with open(FULFILLMENT_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return [p for p in data.get("products", []) if not str(p).startswith("_")]
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def snapshot():
    token = L.mint_access_token()
    listings = fetch_listings(token)
    fulfillment = load_fulfillment()
    have = {p.get("itemId") for p in fulfillment if p.get("itemId")}
    for it in listings:
        it["has_reorder"] = it["id"] in have
    return {
        "env": L.env_name(),
        "synced": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "active_location": L.cfg("EBAY_MERCHANT_LOCATION_KEY"),
        "listings": listings,
        "fulfillment": fulfillment,
        "policies": fetch_policies(token),
        "location": fetch_location(token),
        "totals": {
            "count": len(listings),
            "sold": sum(i["sold"] for i in listings),
            "watch": sum(i["watch"] for i in listings),
            "inventory_value": round(sum(i["price"] * i["qty"] for i in listings), 2),
            "needs_sku": sum(0 if i["has_sku"] else 1 for i in listings),
        },
    }


# ---------- web ----------

PAGE = r"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>wavebreak8 - live store</title>
<style>
:root{--bg:#0b1220;--card:#131c2e;--line:#22304a;--txt:#e7eef7;--dim:#8fa3bd;
--accent:#38bdf8;--good:#34d399;--warn:#fbbf24;--bad:#f87171}
*{box-sizing:border-box}
body{margin:0;font:15px/1.5 system-ui,Segoe UI,sans-serif;background:var(--bg);color:var(--txt)}
header{display:flex;align-items:center;gap:16px;padding:18px 26px;border-bottom:1px solid var(--line);
position:sticky;top:0;background:linear-gradient(180deg,#0d1526,#0b1220);z-index:5}
h1{font-size:19px;margin:0;letter-spacing:.3px}
.badge{font-size:11px;padding:3px 9px;border-radius:999px;background:#16324a;color:var(--accent);
text-transform:uppercase;letter-spacing:.5px}
.spacer{flex:1}
.sync{font-size:12px;color:var(--dim)}
button{background:var(--accent);color:#04263a;border:0;padding:9px 16px;border-radius:9px;
font-weight:600;cursor:pointer}button:disabled{opacity:.5;cursor:wait}
main{padding:22px 26px;max-width:1200px;margin:0 auto}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;margin-bottom:22px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.stat .n{font-size:26px;font-weight:700}
.stat .l{font-size:12px;color:var(--dim);text-transform:uppercase;letter-spacing:.5px}
section{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin-bottom:22px}
section h2{font-size:14px;margin:0 0 14px;color:var(--dim);text-transform:uppercase;letter-spacing:.6px}
.pol{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px}
.pol .p{border:1px solid var(--line);border-radius:10px;padding:12px}
.pol .p .k{font-size:11px;color:var(--dim);text-transform:uppercase}
.pol .p .v{font-weight:600;margin-top:3px}
.pol .p .id{font-size:11px;color:var(--dim);margin-top:3px;font-family:ui-monospace,monospace}
table{width:100%;border-collapse:collapse}
th{text-align:left;font-size:11px;color:var(--dim);text-transform:uppercase;letter-spacing:.5px;
padding:8px 10px;border-bottom:1px solid var(--line);cursor:pointer;user-select:none}
td{padding:9px 10px;border-bottom:1px solid #1a2740;vertical-align:middle}
tr:hover td{background:#16223a}
img.th{width:42px;height:42px;object-fit:cover;border-radius:8px;background:#0a101d}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.pill{font-size:11px;padding:2px 8px;border-radius:999px;background:#1c2c46;color:var(--dim)}
.pill.var{color:var(--accent)}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%}
.dot.g{background:var(--good)}.dot.b{background:var(--bad)}
.right{text-align:right}.mono{font-family:ui-monospace,monospace;font-size:12px;color:var(--dim)}
.err{color:var(--bad)}
.ff{border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-bottom:14px}
.ff>.h{display:flex;align-items:center;gap:10px;font-weight:600}
.ff .iid{font-size:11px;color:var(--dim);font-family:ui-monospace,monospace}
.tier{margin-top:10px;padding-left:12px;border-left:2px solid var(--accent)}
.tier>.t{font-size:12px;color:var(--accent);margin-bottom:6px}
.comp{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px;padding:4px 0}
.comp .cost{color:var(--good);font-family:ui-monospace,monospace;font-size:12px}
.comp .note{color:var(--dim);font-size:12px}
.comp .ch{font-size:10px;padding:1px 6px;border-radius:999px;background:#16324a;color:var(--accent)}
</style></head><body>
<header>
  <h1>wavebreak8</h1><span class=badge id=env>-</span>
  <div class=spacer></div>
  <span class=sync id=sync>never synced</span>
  <button id=btn onclick=load()>Sync</button>
</header>
<main>
  <div class=cards id=cards></div>
  <section><h2>Reorder on sale &mdash; AliExpress supplier links</h2><div id=ff></div></section>
  <section><h2>Business policies &amp; location</h2><div class=pol id=pol></div></section>
  <section>
    <h2>Active listings</h2>
    <table><thead><tr>
      <th></th><th data-k=title>Title</th><th data-k=price class=right>Price</th>
      <th data-k=qty class=right>Qty</th><th data-k=sold class=right>Sold</th>
      <th data-k=watch class=right>Watch</th><th data-k=nvar class=right>Vars</th>
      <th data-k=sku>SKU</th><th></th>
    </tr></thead><tbody id=rows></tbody></table>
  </section>
</main>
<script>
let data=null,sortK='sold',sortDir=-1;
function money(n){return '$'+n.toFixed(2)}
function esc(s){return (s||'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
async function load(){
  const b=document.getElementById('btn');b.disabled=true;b.textContent='Syncing...';
  try{
    const r=await fetch('/api/store');data=await r.json();
    render();
  }catch(e){document.getElementById('sync').innerHTML='<span class=err>sync failed: '+esc(''+e)+'</span>';}
  b.disabled=false;b.textContent='Sync';
}
function render(){
  document.getElementById('env').textContent=data.env;
  document.getElementById('sync').textContent='synced '+data.synced;
  const t=data.totals;
  const needs=t.needs_sku?`<span class=err>${t.needs_sku}</span>`:'0';
  document.getElementById('cards').innerHTML=[
    ['Active listings',t.count],['Units sold',t.sold],['Total watchers',t.watch],
    ['Inventory value',money(t.inventory_value)],['Missing SKU',needs],
  ].map(([l,n])=>`<div class=stat><div class=n>${n}</div><div class=l>${l}</div></div>`).join('');
  const P=data.policies,pc=[];
  const one=(k,arr)=>{const p=arr[0]||{};const extra=arr.length>1?` <span class=pill>+${arr.length-1} unused</span>`:'';
    pc.push(`<div class=p><div class=k><span class="dot g"></span> ${k}${extra}</div>
    <div class=v>${esc(p.name)||'—'}</div><div class=id>${p.id||''}</div></div>`)};
  one('Shipping',P.fulfillment_policy);one('Payment',P.payment_policy);one('Return',P.return_policy);
  (data.location||[]).sort((a,b)=>(a.key===data.active_location?-1:1)).forEach(l=>{
    const act=l.key===data.active_location;
    pc.push(`<div class=p><div class=k><span class="dot ${act?'g':'b'}"></span> Location${act?' (active)':''}</div>
    <div class=v>${esc(l.city)||''}, ${esc(l.country)||''}</div>
    <div class=id>${esc(l.key)} · ${esc(l.status)}</div></div>`)});
  document.getElementById('pol').innerHTML=pc.join('');
  drawFF();
  drawRows();
}
function drawFF(){
  const ff=data.fulfillment||[];
  if(!ff.length){document.getElementById('ff').innerHTML='<span class=note>No fulfillment registry (fulfillment.json).</span>';return}
  document.getElementById('ff').innerHTML=ff.map(p=>{
    const iid=p.itemId?`<span class=iid>${esc(p.itemId)}</span>`:'<span class=iid>not live</span>';
    const tiers=(p.tiers||[]).map(t=>{
      const comps=(t.components||[]).map(c=>`<div class=comp>
        <a href="${esc(c.supplierUrl)}" target=_blank rel=noopener>${esc(c.name)} ↗</a>
        ${c.cost!=null?`<span class=cost>$${(+c.cost).toFixed(2)}</span>`:''}
        ${c.isChoice?'<span class=ch>Choice</span>':''}
        ${c.note?`<span class=note>${esc(c.note)}</span>`:''}
      </div>`).join('');
      return `<div class=tier><div class=t>${esc(t.tier)}</div>${comps}</div>`;
    }).join('');
    return `<div class=ff><div class=h>${esc(p.title)} ${iid}</div>${tiers}</div>`;
  }).join('');
}
function drawRows(){
  const rows=[...data.listings].sort((a,b)=>{
    let x=a[sortK],y=b[sortK];
    if(typeof x==='string'){return sortDir*x.localeCompare(y)}
    return sortDir*((x||0)-(y||0));
  });
  document.getElementById('rows').innerHTML=rows.map(i=>`<tr>
    <td>${i.thumb?`<img class=th src="${esc(i.thumb)}">`:''}</td>
    <td>${esc(i.title)}</td>
    <td class=right>${money(i.price)}</td>
    <td class=right>${i.qty}</td>
    <td class=right>${i.sold}</td>
    <td class=right>${i.watch}</td>
    <td class=right>${i.nvar?`<span class="pill var">${i.nvar}</span>`:'<span class=pill>1</span>'}</td>
    <td><span class="dot ${i.has_sku?'g':'b'}"></span> <span class=mono>${esc(i.sku)||'—'}</span></td>
    <td><a href="${esc(i.url)}" target=_blank>view ↗</a>${i.has_reorder?' <a href="#ff" title="reorder links below">reorder ↓</a>':''}</td>
  </tr>`).join('');
}
document.querySelectorAll('th[data-k]').forEach(th=>th.onclick=()=>{
  const k=th.dataset.k;if(sortK===k)sortDir*=-1;else{sortK=k;sortDir=(k==='title'||k==='sku')?1:-1}
  drawRows();
});
load();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/store"):
            try:
                body = json.dumps(snapshot()).encode("utf-8")
            except Exception as e:
                body = json.dumps({"error": str(e)}).encode("utf-8")
                return self._send(500, body, "application/json")
            return self._send(200, body, "application/json")
        self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    url = f"http://localhost:{port}"
    print(f"wavebreak8 dashboard -> {url}  (Ctrl-C to stop)")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped.")


if __name__ == "__main__":
    main()
