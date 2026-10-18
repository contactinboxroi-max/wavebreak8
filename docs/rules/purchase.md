# Rules: purchases and reorders (a cart plan; paying is the owner's)

Read `every-write.md` first.

<!-- Split out of docs/rules.md on 2026-09-24 (efficiency item 1, owner go), VERBATIM. Lines keep their original indentation: a line that starts inside a list belonged to the rule named in the note above it. docs/rules.md was itself moved verbatim out of the root CLAUDE.md the same day. -->

<!-- docs/rules.md lines 72-76 -->
Guardrail 2 of the EXPANDED AUTONOMY rule in `every-write.md`:
  2. **Purchases/reorders** - show the exact cart (components, per-unit cost, whether the components
     pool under the ship-to-country free-ship threshold per fulfillment.json), which buyer/order it
     fulfills, and total spend, before asking for the go. Per-listing pooling notes still apply
     (e.g. scuba-gear-bag, surf-changing-mat are PLANNED-not-cart-verified) - reconfirm live at
     checkout, never assume the planned total holds. STOP at cart if anything drifts from plan.

<!-- docs/rules.md lines 151-155 -->
From the cloud-capability part of the EXPANDED AUTONOMY rule (`cloud-writes.md`):
  - **A cloud session still cannot pay, and cannot build an AliExpress cart in a browser** (its
    chromium reaches AliExpress, but the datacenter IP gets a CAPTCHA wall, `docs/environments.md`),
    so a cart total is never confirmed from here, which trips guardrail 2's own "if any guardrail
    cannot be evaluated, STOP and hand off".
  - **CORRECTED 2026-10-01 (owner "yes, build it"):** a cloud session CAN now create the order
    UNPAID through the API (`order_prep.py <buyer> --place`, then `--commit` on an approved
    SUPPLIER_ORDER card; `docs/fulfillment.md`). It still cannot pay, and the landed total is still
    confirmed by the owner at payment and recorded with `--cart=`. PURCHASE stays `never`.
