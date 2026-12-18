#!/usr/bin/env python3
"""Clear old content from team pages so only template blocks remain"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    client = httpx.Client(auth=auth, timeout=40)
    page = 1
    while True:
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={
            "per_page": 50,
            "page": page,
            "meta_key": "_wp_page_template",
            "meta_value": "page-team-pro.php",
        })
        if r.status_code != 200:
            break
        pages = r.json()
        if not pages:
            break
        for p in pages:
            pid = p["id"]
            title = p["title"]["rendered"]
            print(f"Clearing content: {title}")
            resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"content": ""})
            print(f"  → {resp.status_code}")
        page += 1
        if len(pages) < 50:
            break

if __name__ == "__main__":
    main()
