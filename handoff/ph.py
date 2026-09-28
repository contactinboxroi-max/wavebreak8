#!/usr/bin/env python3
"""Photos for a match: ph.py ebay <legacyId>... | ph.py ae <pid> [skuId]
Saves images into ./photos and prints spec (AE) or item specifics (eBay)."""
import json, sys, os, time, pathlib, requests
sys.path.insert(0, "/home/user/wavebreak8")
import list as L
import aliexpress_api as A
SP = pathlib.Path(__file__).parent / "photos"; SP.mkdir(exist_ok=True)
def get(url, dst):
    for i in range(4):
        try:
            r = requests.get(url, timeout=40, headers={"User-Agent": "Mozilla/5.0"})
            if r.status_code == 200:
                dst.write_bytes(r.content); return True
        except Exception as e:
            time.sleep(2)
    return False
mode = sys.argv[1]
if mode == "ebay":
    tok = None
    for i in range(5):
        try: tok = L.app_token(); break
        except SystemExit: time.sleep(3)
    for lid in sys.argv[2:]:
        r = requests.get(f"{L.base_url()}/buy/browse/v1/item/get_item_by_legacy_id", params={"legacy_item_id": lid},
                         headers={"Authorization": f"Bearer {tok}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"}, timeout=40)
        d = r.json() if r.status_code == 200 else {}
        if r.status_code != 200:
            g = requests.get(f"{L.base_url()}/buy/browse/v1/item/get_items_by_item_group", params={"item_group_id": lid},
                             headers={"Authorization": f"Bearer {tok}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"}, timeout=40)
            if g.status_code != 200:
                print(lid, "status", r.status_code, g.status_code, g.text[:200]); continue
            items = g.json().get("items", [])
            for it in items:
                print(f"   variant ${it.get('price',{}).get('value')} | " + "; ".join(f"{a['name']}={a['value']}" for a in it.get('localizedAspects', []) if a['name'] in ('Color','Size','Pack Size','Quantity','Style','Model')))
            d = items[0] if items else {}
        imgs = [d.get("image", {}).get("imageUrl")] + [x.get("imageUrl") for x in d.get("additionalImages", [])]
        print(f"\n{lid} ${d.get('price',{}).get('value')} {d.get('seller',{}).get('username')} | {d.get('title')}")
        asp = {a['name']: a['value'] for a in d.get("localizedAspects", [])}
        print("   aspects:", json.dumps(asp)[:600])
        est = d.get("estimatedAvailabilities", [{}])[0]
        print("   sold:", est.get("estimatedSoldQuantity"), "avail:", est.get("estimatedAvailableQuantity"), "loc:", d.get("itemLocation", {}).get("country"))
        n = int(os.environ.get("N", "3"))
        for k, u in enumerate([u for u in imgs if u][:n]):
            get(u, SP / f"eb_{lid}_{k}.jpg")
else:
    pid = sys.argv[2]
    raw = pathlib.Path(f"/home/user/wavebreak8/product data/ae_api/{pid}.product.json")
    if not raw.exists():
        A.product(pid, A.token())
    rep = json.loads(raw.read_text())
    base = A.find(rep, "ae_item_base_info_dto") or {}
    print(pid, base.get("subject"))
    props = A.as_list(A.find(rep, "ae_item_properties"))
    print("   spec:", "; ".join(f"{p.get('attr_name')}={p.get('attr_value')}" for p in props)[:900])
    store = A.find(rep, "ae_store_info") or {}
    print("   store:", store.get("store_name"), store.get("store_id"), "rating", store.get("item_as_described_rating"), store.get("communication_rating"), store.get("shipping_speed_rating"))
    print("   avg eval:", base.get("avg_evaluation_rating"), "evals:", base.get("evaluation_count"), "sales:", base.get("sales_count"))
    mm = A.find(rep, "ae_multimedia_info_dto") or {}
    imgs = (mm.get("image_urls") or "").split(";")
    n = int(os.environ.get("N", "3"))
    for k, u in enumerate([u for u in imgs if u][:n]):
        get(u, SP / f"ae_{pid}_{k}.jpg")
    for s in A.as_list(A.find(rep, "ae_item_sku_info_dtos")):
        pr = A.as_list(s.get("ae_sku_property_dtos"))
        name = " / ".join(str(p.get("property_value_definition_name") or p.get("sku_property_value")) for p in pr)
        img = next((p.get("sku_image") for p in pr if p.get("sku_image")), None)
        lim = s.get("buy_amount_limit_set_by_promotion")
        print(f"   sku {s.get('sku_id')} ${s.get('offer_sale_price')} (list {s.get('sku_price')}) stock {s.get('sku_available_stock')} limit {lim} | {name}")
        want = sys.argv[3:]
        if img and (not want or str(s.get("sku_id")) in want):
            get(img, SP / f"ae_{pid}_sku_{s.get('sku_id')}.jpg")
