#!/usr/bin/env python3
"""Исправляет email в политике конфиденциальности."""

import os
import httpx

wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    with httpx.Client(timeout=30) as client:
        # Ищем страницу privacy-policy
        resp = client.get(
            f"{wp_url}/wp-json/wp/v2/pages",
            params={"slug": "privacy-policy", "per_page": 1},
            auth=auth,
        )
        if resp.status_code != 200 or not resp.json():
            print("Страница не найдена")
            return

        page = resp.json()[0]
        pid = page["id"]
        content = page.get("content", {}).get("rendered", "")

        # Заменяем защищённый email на нормальный
        new_content = content.replace(
            "[email protected]",
            "partners@easybet.ru"
        ).replace(
            "[[email protected]](/cdn-cgi/l/email-protection)",
            "partners@easybet.ru"
        )

        if new_content == content:
            print("Email уже корректный или не найден для замены")
            # Пробуем просто вставить
            new_content = content.replace(
                "электронную почту:",
                "электронную почту: <strong>partners@easybet.ru</strong>"
            )

        update = client.post(
            f"{wp_url}/wp-json/wp/v2/pages/{pid}",
            auth=auth,
            json={"content": new_content},
        )
        if update.status_code == 200:
            print(f"Страница обновлена (id={pid})")
        else:
            print(f"Ошибка: {update.status_code}")

if __name__ == "__main__":
    main()
