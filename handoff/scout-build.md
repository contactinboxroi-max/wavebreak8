# Handoff: building scout.py (from the 2026-09-28 session)

Owner asked for this system on 2026-09-28 and wants it built in a new session. This branch is NOT
master: nothing here is a record until it lands on master with the owner's yes.

## The plan the owner read (from the chat, not yet approved in the words "build it")
1. Scout in the charter's order: US-warehouse products (group A), then eBay shops that resell
   AliExpress items and sell well (saved to a growing shop list: 6 to 16 day delivery, good sales),
   then AliExpress best-sellers.
2. Speed filter: skip eBay listings with fewer than 2 sales in 30 days before any supplier work
   (owner may pick another number). Skipped listings do not count toward 40 a day.
3. Photo match: AliExpress image search with the eBay seller's photo; read EVERY sku and its own
   photo (the cheapest option was a different item 3 times on 9/28: chainsaw stone, bits without
   wrench, punch tips); then eBay search_by_image with the supplier's photo so the price that
   sells includes cheap copies (the pot lid cup also sells at $9.72 to $15, not only $19.99+).
4. Every rule in docs/feedback-batch.md step 3 as a code check (stock 20+, no ONE-PER-BUYER promo,
   no brand in spec, delivery via shipping_policy_apply.policy_for, charter.new_product_net >= $1.00
   at 2% ad and buyer_tax_ceiling, show tax=0 and 12% too). Each failure writes its own
   batch_log.md line; goals.batch_day must count them.
5. Claude confirms survivors by eye (eBay photo beside the option photo), then tickets.py cards.
   route.py may sort eBay titles same-product or not with a stated check=; never copy or money.
6. Watchlist: near misses re-read daily, one call each (pot lid cup stock 17, V8 mug stock 17).
Proof before relying on it: re-run the 51 products logged 2026-09-28 and match the hand verdicts
or explain each difference; time it. Then compare checked per hour and passes with 9/27 (83, 4)
and 9/28 (51, 0).

## Tested and working on 2026-09-28
- eBay: POST {base_url}/buy/browse/v1/item_summary/search_by_image, JSON {"image": <base64>},
  app token from list.app_token(), header X-EBAY-C-MARKETPLACE-ID: EBAY_US, params limit.
- AliExpress: `aliexpress.ds.image.search` (V1) as a MULTIPART upload. V2 answers
  IMG_SEARCH_PARAM_MISS; a base64 param fails. Working call:
```python
import time, requests, aliexpress_api as A
key, secret = A.keys(); tok = A.token()
api = "aliexpress.ds.image.search"
app = {"product_cnt": "20", "target_currency": "USD", "target_language": "EN", "shpt_to": "US"}
sysp = {"app_key": key, "timestamp": str(int(time.time()*1000)), "sign_method": "sha256",
        "session": tok, "method": api}
sysp["sign"] = A.sign(secret, api, {**sysp, **app})   # the file is NOT in the signature
r = requests.post(f"{A.BASE}/sync", params=sysp, data=app,
                  files={"image_file_bytes": ("q.jpg", raw_bytes, "image/jpeg")}, timeout=60).json()
for p in A.as_list(A.find(r, "traffic_image_product_d_t_o")):
    p["product_id"], p["target_sale_price"], p["lastest_volume"], p["product_title"]
```
## Failures seen, which the build must survive
- ConnectionResetError mid-run and a 401 invalid_client on the eBay app token: `handoff/wm.py`
  retries requests.Session.request with backoff and caches the token.
- winner_match crashed when ae_must was nested lists (truck frame flusher, AC O-ring kit).
- The laptop stand lane's keyword spec excluded every listing: log NOT EVALUATED, never pass.
- `handoff/ph.py` reads eBay photos, aspects, sold count, variant groups, and AE sku photos,
  stock, promo limit and store ratings: the reads to fold into scout.py.
