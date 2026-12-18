#!/usr/bin/env python3
"""Удаляет 50% прогнозов со статусом lost."""

import os
import httpx
import random

wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    lost_ids = []
    page = 1

    with httpx.Client(timeout=60) as client:
        # Сначала собираем все lost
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
                acf = post.get("acf") or {}
                status = (acf.get("prediction_status") or "").lower()
                if status in ("lost", "проигран"):
                    lost_ids.append(post["id"])

            if len(posts) < 100:
                break
            page += 1

        total_lost = len(lost_ids)
        to_delete = total_lost // 2
        print(f"Всего прогнозов lost: {total_lost}")
        print(f"Будет удалено 50%: {to_delete}")

        if to_delete == 0:
            print("Нечего удалять")
            return

        # Случайно выбираем половину
        random.shuffle(lost_ids)
        ids_to_delete = lost_ids[:to_delete]

        deleted = 0
        for pid in ids_to_delete:
            try:
                del_resp = client.delete(
                    f"{wp_url}/wp-json/wp/v2/prediction/{pid}",
                    auth=auth,
                    params={"force": "true"},
                )
                if del_resp.status_code in (200, 204):
                    deleted += 1
                    if deleted % 20 == 0:
                        print(f"Удалено: {deleted}/{to_delete}")
            except Exception as e:
                print(f"Ошибка удаления {pid}: {e}")

        print(f"\nИтого удалено: {deleted} из {total_lost} lost")

if __name__ == "__main__":
    main()
