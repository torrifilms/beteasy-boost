#!/usr/bin/env python3
"""Ставит шаблон Team Page Pro на все страницы команд."""

import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

TEMPLATE = "page-team-pro.php"

def main():
    with httpx.Client(timeout=30) as client:
        page = 1
        updated = 0
        while True:
            resp = client.get(
                f"{wp}/wp-json/wp/v2/pages",
                params={"per_page": 100, "page": page, "status": "publish"},
                auth=auth,
            )
            if resp.status_code != 200:
                break
            pages = resp.json()
            if not pages:
                break

            for p in pages:
                slug = p.get("slug", "")
                link = p.get("link", "")
                # Ищем страницы команд
                if "/team/" in link or slug in ("team", "teams") or "team-" in slug:
                    pid = p["id"]
                    current = p.get("template", "")
                    if current == TEMPLATE:
                        continue
                    r = client.post(
                        f"{wp}/wp-json/wp/v2/pages/{pid}",
                        auth=auth,
                        json={"template": TEMPLATE},
                    )
                    if r.status_code == 200:
                        print(f"Updated: {link}")
                        updated += 1
                    else:
                        print(f"Failed {pid}: {r.status_code}")

            if len(pages) < 100:
                break
            page += 1

        print(f"Done. Updated {updated} pages.")

if __name__ == "__main__":
    main()
