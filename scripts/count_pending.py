#!/usr/bin/env python3
"""Считает прогнозы со статусом Ожидается."""

import os
import httpx

wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    total = 0
    pending = 0
    examples = []
    page = 1

    with httpx.Client(timeout=60) as client:
        while True:
            resp = client.get(
                f"{wp_url}/wp-json/wp/v2/prediction",
                params={"per_page": 100, "status": "publish", "page": page},
                auth=auth,
            )
            if resp.status_code != 200:
                break
            posts = resp.json()
            if not posts:
                break

            for post in posts:
                total += 1
                acf = post.get("acf") or {}
                status = (acf.get("prediction_status") or "").lower()
                if status in ("", "pending", "ожидается"):
                    pending += 1
                    if len(examples) < 10:
                        t1 = acf.get("pr_team1", "?")
                        t2 = acf.get("pr_team2", "?")
                        dt = acf.get("match_datetime", "")
                        examples.append(f"{t1} — {t2} ({dt})")

            if len(posts) < 100:
                break
            page += 1

    print(f"Всего прогнозов: {total}")
    print(f"Со статусом Ожидается: {pending}")
    print(f"Процент: {pending / total * 100:.1f}%" if total else "Нет данных")
    print("\nПримеры:")
    for e in examples:
        print(f"  - {e}")

if __name__ == "__main__":
    main()
