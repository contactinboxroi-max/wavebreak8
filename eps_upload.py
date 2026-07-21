#!/usr/bin/env python3
"""eps_upload.py - mirror a kit's AliExpress image URLs into eBay Picture Services
(EPS) via Trading UploadSiteHostedPictures(<ExternalPictureURL>), then write the
returned EPS FullURLs back into the kit JSON.

Why: variation listings reject a mix of self-hosted (alicdn) + EPS URLs at publish
(error 25014). Hosting every image on EPS removes the mix.

    python eps_upload.py                       # dry-run: list what would upload
    python eps_upload.py --run                 # upload + write eps* fields to JSON
    python eps_upload.py --run --kit path.json # target a different kit

Writes: kit["epsGroupImageUrls"] and each variation["epsImageUrl"].
"""
import argparse
import re
import json
from pathlib import Path

import active_listings as A
import list as L

DEFAULT_KIT = Path(__file__).with_name("product data") / "kits" / "kids_snorkel_kit.json"


def upload_one(name, src_url, token):
    inner = (f"<PictureName>{name}</PictureName>"
             f"<PictureSet>Supersize</PictureSet>"
             f"<ExternalPictureURL>{src_url}</ExternalPictureURL>")
    xml = A.trading("UploadSiteHostedPictures", token, inner)
    ack = A.tag(xml, "Ack")
    full = A.tag(xml, "FullURL")
    if ack not in ("Success", "Warning") or not full:
        errs = "; ".join(re.findall(r"<LongMessage>(.*?)</LongMessage>", xml, re.S)) or xml[:400]
        raise RuntimeError(f"{name}: EPS upload failed ({ack}): {errs}")
    return full


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true", help="actually upload (else dry-run)")
    ap.add_argument("--kit", default=str(DEFAULT_KIT))
    args = ap.parse_args()

    kit_path = Path(args.kit)
    kit = json.loads(kit_path.read_text(encoding="utf-8"))

    jobs = []  # (name, src_url, target) target = ("group", idx) | ("var", idx)
    for i, u in enumerate(kit.get("groupImageUrls", [])):
        jobs.append((f"{kit['groupKey']}-g{i+1:02d}", u, ("group", i)))
    for i, v in enumerate(kit.get("variations", [])):
        jobs.append((f"{v['sku']}", v["imageUrl"], ("var", i)))

    print(f"ENV {L.env_name()}  kit {kit_path.name}  {len(jobs)} image(s)")
    for name, u, _ in jobs:
        print(f"  {name}  <-  {u}")

    if not args.run:
        print("\nDRY-RUN. Nothing uploaded. Pass --run to upload to EPS.")
        return

    token = L.mint_access_token()
    eps_group = list(kit.get("groupImageUrls", []))  # keep length, overwrite per idx
    for name, src, target in jobs:
        full = upload_one(name, src, token)
        print(f"  OK {name} -> {full}")
        kind, idx = target
        if kind == "group":
            eps_group[idx] = full
        else:
            kit["variations"][idx]["epsImageUrl"] = full

    kit["epsGroupImageUrls"] = eps_group
    kit_path.write_text(json.dumps(kit, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote EPS URLs into {kit_path.name} (epsGroupImageUrls + variation.epsImageUrl).")


if __name__ == "__main__":
    main()
