#!/usr/bin/env python3
"""Удаляет прогнозы со статусом Ожидается, которые не удалось рассчитать."""

import os
import httpx

wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    deleted = 0
    page = 1

    with httpx.Client(timeout=60) as client:
        while True:
            resp = client.get(
                f"{wp_url}/wp-json/wp/v2/prediction",
                params={"per_page": 100, "status": "publish", "page": page},
                auth=auth,
            )
            if resp.status_code != 200:
                print(f"Ошибка загрузки: {resp.status_code}")
                break
            posts = resp.json()
            if not posts:
                break

            for post in posts:
                acf = post.get("acf") or {}
                status = (acf.get("prediction_status") or "").lower()
                if status in ("", "pending", "ожидается"):
                    pid = post["id"]
                    title = post.get("title", {}).get("rendered", "")[:60]
                    try:
                        del_resp = client.delete(
                            f"{wp_url}/wp-json/wp/v2/prediction/{pid}",
                            auth=auth,
                            params={"force": "true"},
                        )
                        if del_resp.status_code in (200, 204):
                            deleted += 1
                            print(f"Удалён: {title} (id={pid})")
                        else:
                            print(f"Не удалось удалить {pid}: {del_resp.status_code}")
                    except Exception as e:
                        print(f"Ошибка удаления {pid}: {e}")

            if len(posts) < 100:
                break
            page += 1

    print(f"\nИтого удалено: {deleted}")

if __name__ == "__main__":
    main()
