#!/usr/bin/env python3
"""notifications_setup.py - subscribe this eBay account to Platform Notifications
so the store PUSHES events to the dashboard webhook (event-driven, no polling).

Run this ONCE after the Firebase function is deployed, passing its webhook URL:

    python notifications_setup.py https://YOUR-PROJECT.web.app/api/ebay-notify

Verify what's currently set:

    python notifications_setup.py --show

Events subscribed (all inventory-affecting):
  FixedPriceTransaction  a sale (qty down / sold up)
  ItemRevised            a listing edited
  ItemClosed             a listing ended
  ItemListed             a new listing
  ItemSold / ItemUnsold  sell-through outcome
"""

import sys

import list as L
from active_listings import trading, tag

EVENTS = ["FixedPriceTransaction", "ItemRevised", "ItemClosed",
          "ItemListed", "ItemSold", "ItemUnsold"]


def show(token):
    xml = trading("GetNotificationPreferences", token,
                  "<PreferenceLevel>User</PreferenceLevel>")
    print("Ack:", tag(xml, "Ack"))
    enabled = [m for m in __import__("re").findall(
        r"<NotificationEnable><EventType>(.*?)</EventType>"
        r"<EventEnable>(.*?)</EventEnable>", xml)]
    print("User event prefs:", enabled or "(none)")
    app = trading("GetNotificationPreferences", token,
                  "<PreferenceLevel>Application</PreferenceLevel>")
    print("App URL:", tag(app, "ApplicationURL"))
    print("App enabled:", tag(app, "ApplicationEnable"))


def setup(token, url):
    events = "".join(
        f"<NotificationEnable><EventType>{e}</EventType>"
        f"<EventEnable>Enable</EventEnable></NotificationEnable>" for e in EVENTS)
    inner = (
        f"<ApplicationDeliveryPreferences>"
        f"<ApplicationURL>{url}</ApplicationURL>"
        f"<ApplicationEnable>Enable</ApplicationEnable>"
        f"<DeviceType>Platform</DeviceType>"
        f"<AlertEnable>Enable</AlertEnable>"
        f"</ApplicationDeliveryPreferences>"
        f"<UserDeliveryPreferenceArray>{events}</UserDeliveryPreferenceArray>")
    xml = trading("SetNotificationPreferences", token, inner)
    ack = tag(xml, "Ack")
    print("SetNotificationPreferences Ack:", ack)
    if ack not in ("Success", "Warning"):
        print(tag(xml, "LongMessage") or xml[:600])
        sys.exit(1)
    print(f"Subscribed. eBay will POST events to:\n  {url}")
    print("\nCurrent state:")
    show(token)


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python notifications_setup.py <webhook-url> | --show")
    token = L.mint_access_token()
    print(f"ENV {L.env_name()}")
    if sys.argv[1] == "--show":
        show(token)
    else:
        setup(token, sys.argv[1])


if __name__ == "__main__":
    main()
