#!/usr/bin/env python3
"""Delete duplicate team pages that have garbage titles"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

GARBAGE = ["состав, новости", "состав новости", "— состав"]

def is_garbage(title: str) -> bool:
    t = title.lower()
    return any(g in t for g in GARBAGE)

def main():
    client = httpx.Client(auth=auth, timeout=40)
    page = 1
    deleted = 0
    while True:
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={
            "per_page": 100,
            "page": page,
            "status": "publish",
            "_fields": "id,slug,title,template"
        })
        if r.status_code != 200:
            print(f"Error: {r.status_code}")
            break
        pages = r.json()
        if not pages:
            break

        for p in pages:
            title = p.get("title", {}).get("rendered", "")
            if p.get("template") == "page-team-pro.php" and is_garbage(title):
                print(f"Deleting {p['id']} | {p['slug']} | {title}")
                resp = client.delete(f"{wp}/wp-json/wp/v2/pages/{p['id']}", params={"force": "true"})
                if resp.status_code in (200, 204):
                    deleted += 1
                    print("  Deleted")
                else:
                    print(f"  Failed: {resp.status_code}")

        if len(pages) < 100:
            break
        page += 1

    print(f"Done. Deleted {deleted} duplicate pages.")

if __name__ == "__main__":
    main()
