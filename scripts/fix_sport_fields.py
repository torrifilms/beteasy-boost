#!/usr/bin/env python3
"""Одноразовое исправление поля sport у всех прогнозов на английские ключи."""

import os
import sys
import httpx

WP_URL = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
WP_USER = os.environ.get("WP_USERNAME")
WP_PASS = os.environ.get("WP_APP_PASSWORD")

if not (WP_USER and WP_PASS):
    print("Нужны WP_USERNAME и WP_APP_PASSWORD")
    sys.exit(1)

MAP = {
    "футбол": "football",
    "хоккей": "hockey",
    "баскетбол": "basketball",
    "теннис": "tennis",
    "cs2": "cs2",
    "dota2": "dota2",
    "football": "football",
    "hockey": "hockey",
    "basketball": "basketball",
    "tennis": "tennis",
}

def main():
    client = httpx.Client(timeout=30, auth=(WP_USER, WP_PASS))
    page = 1
    updated = 0
    checked = 0

    while True:
        resp = client.get(
            f"{WP_URL}/wp-json/wp/v2/prediction",
            params={"per_page": 50, "page": page, "status": "publish", "_fields": "id,acf"},
        )
        if resp.status_code != 200:
            break
        posts = resp.json()
        if not posts:
            break

        for post in posts:
            checked += 1
            acf = post.get("acf") or {}
            current = (acf.get("sport") or "").strip().lower()
            new_val = MAP.get(current)
            if new_val and new_val != current:
                r = client.post(
                    f"{WP_URL}/wp-json/wp/v2/prediction/{post['id']}",
                    json={"acf": {"sport": new_val}},
                )
                if r.status_code == 200:
                    updated += 1
                    print(f"ID {post['id']}: {current} → {new_val}")
                else:
                    print(f"Ошибка ID {post['id']}: {r.status_code}")

        page += 1
        if len(posts) < 50:
            break

    print(f"\nГотово. Проверено: {checked}, обновлено: {updated}")

if __name__ == "__main__":
    main()
