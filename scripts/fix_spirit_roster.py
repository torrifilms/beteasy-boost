#!/usr/bin/env python3
import os, httpx, json
wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"): wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME",""), os.environ.get("WP_APP_PASSWORD",""))

ROSTER = [
    {"name": "Yatoro", "role": "Carry", "country": "UA"},
    {"name": "Larl", "role": "Mid", "country": "RU"},
    {"name": "Collapse", "role": "Offlane", "country": "RU"},
    {"name": "Miposhka", "role": "Support", "country": "RU"},
    {"name": "rue", "role": "Support", "country": "RU"},
]

client = httpx.Client(auth=auth, timeout=40)
r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": "team-spirit", "per_page": 1})
if r.status_code != 200 or not r.json():
    r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": "spirit", "per_page": 1})
if r.status_code == 200 and r.json():
    pid = r.json()[0]["id"]
    print("Found page", pid)
    resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={
        "meta": {"team_roster": json.dumps(ROSTER, ensure_ascii=False)}
    })
    print("Roster updated:", resp.status_code)
else:
    print("Page not found")
