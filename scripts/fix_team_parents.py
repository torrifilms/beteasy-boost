#!/usr/bin/env python3
"""Set parent=1356 for all team pages so URLs become /team/slug"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

PARENT_ID = 1356  # страница /team/

def main():
    client = httpx.Client(auth=auth, timeout=40)
    page = 1
    updated = 0
    while True:
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={
            "per_page": 100,
            "page": page,
            "status": "publish",
            "_fields": "id,slug,link,template,parent,title"
        })
        if r.status_code != 200:
            print(f"Error fetching pages: {r.status_code}")
            break
        pages = r.json()
        if not pages:
            break

        for p in pages:
            if p.get("template") != "page-team-pro.php":
                continue
            if p["id"] == PARENT_ID:
                continue
            title = p.get("title", {}).get("rendered", "")
            if "состав, новости" in title.lower():
                continue

            if p.get("parent") == PARENT_ID:
                print(f"Already correct: {p['slug']}")
                continue

            print(f"Updating parent for {p['slug']} (id={p['id']})")
            resp = client.post(f"{wp}/wp-json/wp/v2/pages/{p['id']}", json={"parent": PARENT_ID})
            if resp.status_code == 200:
                updated += 1
                print(f"  OK")
            else:
                print(f"  Failed: {resp.status_code} {resp.text[:200]}")

        if len(pages) < 100:
            break
        page += 1

    print(f"Done. Updated {updated} pages.")

if __name__ == "__main__":
    main()
