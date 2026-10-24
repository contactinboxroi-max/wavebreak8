#!/usr/bin/env python3
"""deploy_card.py - put a static folder on Cloudflare Pages without wrangler or Node.

    python deploy_card.py cloudflare/card --project wavebreak8-card

The Pages Direct Upload API is four calls, and the asset key is not a plain hash:
blake3(base64(file) + extension).hex()[:32]. Everything else here is stdlib.
Needs CLOUDFLARE_API_TOKEN and CLOUDFLARE_ACCOUNT_ID in .env, and blake3 in .pylibs.
"""
import base64
import json
import mimetypes
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / ".pylibs"))
import blake3  # noqa: E402
from dotenv import dotenv_values  # noqa: E402

API = "https://api.cloudflare.com/client/v4"
SKIP = {"_worker.js", "_redirects", "_headers", "_routes.json", "functions"}


def cfg(name):
    d = dotenv_values(Path(__file__).parent / ".env")
    v = (d.get(name) or "").strip()
    if not v:
        sys.exit(f"Missing {name} in .env")
    return v


TOKEN = cfg("CLOUDFLARE_API_TOKEN")
ACCOUNT = cfg("CLOUDFLARE_ACCOUNT_ID")


def call(method, url, data=None, ctype=None, auth=None):
    headers = {"Authorization": f"Bearer {auth or TOKEN}"}
    if ctype:
        headers["Content-Type"] = ctype
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        sys.exit(f"{method} {url} -> {e.code}: {body[:400]}")


def multipart(fields, files):
    """fields: list of (name, value). files: list of (name, filename, bytes, ctype)."""
    b = "----wb" + uuid.uuid4().hex
    parts = []
    for name, value in fields:
        parts.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode())
    for name, filename, data, ctype in files:
        parts.append((f"--{b}\r\nContent-Disposition: form-data; name=\"{name}\"; "
                      f"filename=\"{filename}\"\r\nContent-Type: {ctype}\r\n\r\n").encode()
                     + data + b"\r\n")
    parts.append(f"--{b}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={b}"


def collect(root):
    files = {}
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.name in SKIP:
            continue
        rel = p.relative_to(root).as_posix()
        files[rel] = p.read_bytes()
    return files


def hash_file(data, rel):
    ext = Path(rel).suffix[1:]
    return blake3.blake3(base64.b64encode(data) + ext.encode()).hexdigest()[:32]


def deploy(root, project):
    files = collect(root)
    if not files:
        sys.exit(f"No files in {root}")
    hashes = {rel: hash_file(data, rel) for rel, data in files.items()}
    jwt = call("GET", f"{API}/accounts/{ACCOUNT}/pages/projects/{project}/upload-token")["result"]["jwt"]

    # assets go up under the JWT as JSON: key is the hash, value is base64 of the file
    payload = [{"key": h,
                "value": base64.b64encode(files[rel]).decode(),
                "metadata": {"contentType": mimetypes.guess_type(rel)[0] or "application/octet-stream"},
                "base64": True}
               for rel, h in hashes.items()]
    call("POST", f"{API}/pages/assets/upload", json.dumps(payload).encode(), "application/json", auth=jwt)
    call("POST", f"{API}/pages/assets/upsert-hashes",
         json.dumps({"hashes": list(hashes.values())}).encode(), "application/json", auth=jwt)

    manifest = {"/" + rel: h for rel, h in hashes.items()}
    body, ctype = multipart([("branch", "main"), ("manifest", json.dumps(manifest, separators=(",", ":")))], [])
    dep = call("POST", f"{API}/accounts/{ACCOUNT}/pages/projects/{project}/deployments", body, ctype)["result"]
    dep_id, url = dep["id"], dep["url"]
    for _ in range(30):
        time.sleep(2)
        got = call("GET", f"{API}/accounts/{ACCOUNT}/pages/projects/{project}/deployments/{dep_id}")["result"]
        if (got.get("latest_stage") or {}).get("status") == "success":
            print(f"deployed: {url} | files: {len(files)} | id {dep_id[:8]}")
            return url
    print(f"deployment {dep_id[:8]} did not report success in 60s; check the dashboard")
    return url


def main(argv):
    root = Path(argv[1] if len(argv) > 1 else "cloudflare/card")
    project = "wavebreak8-card"
    if "--project" in argv:
        project = argv[argv.index("--project") + 1]
    deploy(root, project)


if __name__ == "__main__":
    main(sys.argv)
