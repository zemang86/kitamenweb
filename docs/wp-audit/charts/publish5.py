#!/usr/bin/env python3
"""Publish the batch-4 drafts (A6/A8/A10). Re-runs the gate first and refuses a failing post."""
import os, sys, json, base64, urllib.request, subprocess

A = base64.b64encode(f"{os.environ['WP_API_USERNAME']}:{os.environ['WP_API_PASSWORD']}".encode()).decode()
H = {"Authorization": f"Basic {A}", "Accept": "application/json", "Content-Type": "application/json",
     "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"}
B = "https://wordpress.hazman-3ba.workers.dev/wp-json/wp/v2"
IDS = json.load(open("ids5.json"))

gate = subprocess.run([sys.executable, "verify5.py"], capture_output=True, text=True)
print(gate.stdout)
assert "ALL GATES PASS" in gate.stdout, "gate failed - refusing to publish"

for k, pid in IDS.items():
    p = json.load(urllib.request.urlopen(urllib.request.Request(
        f"{B}/posts/{pid}", data=json.dumps({"status": "publish"}).encode(), headers=H, method="POST"), timeout=60))
    print(f"{k} #{pid} -> {p['status']}  {p['link']}")
