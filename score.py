#!/usr/bin/env python3
"""score.py - Wavebreak8 listing scorecard.

Implements the store's fee model and go/no-go thresholds (spec section 1).

Usage:
    python score.py --price 15.95 --landed 5.76
    python score.py -p 12.95 -l 4.11 --flags fit,fragile
    python score.py -p 20 -l 8        # amber example
"""

import argparse
import sys

# --- Fee model: measured from actual 2025 payouts (spec section 1) ---
FINAL_VALUE_FEE = 0.136
INTERNATIONAL_FEE = 0.0165   # seller registered in Israel, selling on ebay.com
REGULATORY_FEE = 0.003
PROMOTED_LISTINGS = 0.04     # current ad rate on all active listings
FEE_PCT = FINAL_VALUE_FEE + INTERNATIONAL_FEE + REGULATORY_FEE + PROMOTED_LISTINGS  # 0.1955
FIXED_PER_ORDER = 0.40

# --- Green thresholds ---
MIN_PROFIT_GREEN = 5.00
MIN_MARGIN_GREEN = 0.25
PRICE_MIN = 10.00
PRICE_MAX = 40.00

# --- Amber threshold ---
MIN_PROFIT_AMBER = 3.00

# Risk flags - each traces to a real refund in this store's history.
# Any flag present forces RED (spec section 1).
KNOWN_FLAGS = {
    "fit":         "Fit/size risk - buyer guesses a size, returns",
    "fragile":     "Fragile/electronics - high refund rate",
    "expectation": "Expectation gap - product underwhelms photos",
    "bulky":       "Bulky/heavy - shipping eats margin",
    "seasonal":    "Seasonal - niche already summer-weighted",
}


def compute(price, landed):
    fees = price * FEE_PCT
    profit = price - fees - FIXED_PER_ORDER - landed
    margin = profit / price if price else 0.0
    return fees, profit, margin


def grade(price, landed, flags):
    fees, profit, margin = compute(price, landed)

    reasons = []
    if flags:
        for f in flags:
            reasons.append(f"RISK FLAG: {KNOWN_FLAGS.get(f, f)}")
        verdict = "RED"
    elif profit >= MIN_PROFIT_GREEN and margin >= MIN_MARGIN_GREEN and PRICE_MIN <= price <= PRICE_MAX:
        verdict = "GREEN"
        reasons.append("Meets all green thresholds - list it.")
    elif profit >= MIN_PROFIT_AMBER:
        verdict = "AMBER"
        if profit < MIN_PROFIT_GREEN:
            reasons.append(f"Profit ${profit:.2f} < ${MIN_PROFIT_GREEN:.2f} green floor")
        if margin < MIN_MARGIN_GREEN:
            reasons.append(f"Margin {margin*100:.1f}% < {MIN_MARGIN_GREEN*100:.0f}% green floor")
        if not (PRICE_MIN <= price <= PRICE_MAX):
            reasons.append(f"Price ${price:.2f} outside ${PRICE_MIN:.0f}-${PRICE_MAX:.0f} band")
        reasons.append("Find a cheaper supplier first.")
    else:
        verdict = "RED"
        reasons.append(f"Profit ${profit:.2f} < ${MIN_PROFIT_AMBER:.2f} amber floor")

    return verdict, fees, profit, margin, reasons


def parse_flags(raw):
    if not raw:
        return []
    out = []
    for part in raw.split(","):
        f = part.strip().lower()
        if not f:
            continue
        if f not in KNOWN_FLAGS:
            sys.exit(f"Unknown flag '{f}'. Known: {', '.join(KNOWN_FLAGS)}")
        out.append(f)
    return out


def main():
    ap = argparse.ArgumentParser(description="Wavebreak8 listing scorecard")
    ap.add_argument("-p", "--price", type=float, required=True, help="Planned eBay sale price")
    ap.add_argument("-l", "--landed", type=float, required=True,
                    help="Supplier landed cost (AliExpress checkout total incl. Additional charges)")
    ap.add_argument("--flags", default="",
                    help=f"Comma-separated risk flags: {', '.join(KNOWN_FLAGS)}")
    args = ap.parse_args()

    if args.price <= 0:
        sys.exit("Price must be positive.")
    if args.landed < 0:
        sys.exit("Landed cost cannot be negative.")

    flags = parse_flags(args.flags)
    verdict, fees, profit, margin, reasons = grade(args.price, args.landed, flags)

    print(f"Price          ${args.price:.2f}")
    print(f"Landed cost    ${args.landed:.2f}")
    print(f"eBay fees      ${fees:.2f}  ({FEE_PCT*100:.2f}% + ${FIXED_PER_ORDER:.2f})")
    print(f"Profit         ${profit:.2f}")
    print(f"Margin         {margin*100:.1f}%")
    print(f"VERDICT        {verdict}")
    for r in reasons:
        print(f"  - {r}")

    sys.exit(0 if verdict == "GREEN" else 1)


if __name__ == "__main__":
    main()
