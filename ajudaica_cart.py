"""Reads aJudaica cart shipping to the US for one product (nothing is paid). Usage: python ajudaica_cart.py <product url> <option index or ->"""
import os, re, sys, json
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
px = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
u = urlparse(px) if px else None
proxy = {"server": f"{u.scheme}://{u.hostname}:{u.port}"} if u else None
if u and u.username: proxy.update(username=u.username, password=u.password or "")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/opt/pw-browsers/chromium" if os.path.exists("/opt/pw-browsers/chromium") else None, proxy=proxy, args=["--ignore-certificate-errors"])
    pg = b.new_page(ignore_https_errors=True) if False else b.new_context(ignore_https_errors=True).new_page()
    pg.goto(sys.argv[1], timeout=60000)
    print("title:", pg.title())
    if sys.argv[2] != "-": pg.click(f"#makat{sys.argv[2]}")
    pg.click("#add_to_cart")
    pg.wait_for_timeout(4000)
    pg.goto("https://www.ajudaica.com/cart", timeout=60000)
    pg.wait_for_timeout(3000)
    txt = pg.inner_text("body")
    i = txt.lower().find("shipping")
    print(re.sub(r"\s+", " ", txt)[:3000])
    pg.screenshot(path="/tmp/claude-0/cart.png", full_page=True)
    b.close()
