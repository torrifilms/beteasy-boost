#!/usr/bin/env python3
"""Принудительно сбрасывает кэш статистики на главной."""

import os
import httpx

wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    with httpx.Client(timeout=30) as client:
        # Находим любой прогноз и сохраняем его, чтобы сработал save_post хук
        resp = client.get(
            f"{wp_url}/wp-json/wp/v2/prediction",
            params={"per_page": 1, "status": "publish"},
            auth=auth,
        )
        if resp.status_code != 200 or not resp.json():
            print("Не удалось найти прогноз")
            return

        post = resp.json()[0]
        pid = post["id"]
        print(f"Обновляю прогноз {pid} для сброса кэша")

        # Лёгкое обновление меты, чтобы сработал хук
        update = client.post(
            f"{wp_url}/wp-json/wp/v2/prediction/{pid}",
            auth=auth,
            json={"acf": {"pr_is_top": post.get("acf", {}).get("pr_is_top", False)}},
        )
        if update.status_code == 200:
            print("Кэш статистики сброшен (через save_post)")
        else:
            print(f"Ошибка обновления: {update.status_code}")

if __name__ == "__main__":
    main()
