#!/usr/bin/env python3
"""Create sport-specific team listing pages with SEO"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

PAGES = [
    {
        "title": "Команды CS2",
        "slug": "cs2",
        "content": "<!-- wp:shortcode -->[teams_by_sport sport=\"CS2\"]<!-- /wp:shortcode -->",
        "seo_title": "Команды CS2 — составы, результаты и статистика 2026",
        "seo_desc": "Все топовые команды CS2: FURIA, Spirit, Vitality, NaVi, MOUZ и другие. Составы, эмблемы, последние матчи и статистика на конец 2026 года."
    },
    {
        "title": "Команды Dota 2",
        "slug": "dota2",
        "content": "<!-- wp:shortcode -->[teams_by_sport sport=\"Dota 2\"]<!-- /wp:shortcode -->",
        "seo_title": "Команды Dota 2 — составы, результаты и рейтинг 2026",
        "seo_desc": "Лучшие команды Dota 2: Team Yandex, Spirit, PARIVISION, Liquid, Falcons. Актуальные составы, матчи и статистика на декабрь 2026."
    },
    {
        "title": "Футбольные клубы",
        "slug": "football",
        "content": "<!-- wp:shortcode -->[teams_by_sport sport=\"Футбол\"]<!-- /wp:shortcode -->",
        "seo_title": "Футбольные клубы — составы и результаты 2026",
        "seo_desc": "Топовые футбольные клубы: Бавария, Ливерпуль, Арсенал, Реал Мадрид, Барселона, Зенит. Составы, тренеры и последние матчи."
    },
]

def get_or_create_parent(client):
    r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": "teams", "per_page": 1})
    if r.status_code == 200 and r.json():
        return r.json()[0]["id"]
    resp = client.post(f"{wp}/wp-json/wp/v2/pages", json={
        "title": "Команды по спорту",
        "slug": "teams",
        "status": "publish",
        "content": "<p>Выберите дисциплину:</p><ul><li><a href=\"/teams/cs2/\">CS2</a></li><li><a href=\"/teams/dota2/\">Dota 2</a></li><li><a href=\"/teams/football/\">Футбол</a></li></ul>"
    })
    if resp.status_code in (200, 201):
        return resp.json()["id"]
    return 0

def main():
    client = httpx.Client(auth=auth, timeout=40)
    parent_id = get_or_create_parent(client)
    print(f"Parent ID: {parent_id}")

    for p in PAGES:
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": p["slug"], "per_page": 1})
        payload = {
            "title": p["title"],
            "content": p["content"],
            "status": "publish",
            "parent": parent_id,
            "meta": {
                "rank_math_title": p["seo_title"],
                "rank_math_description": p["seo_desc"],
            }
        }
        if r.status_code == 200 and r.json():
            pid = r.json()[0]["id"]
            print(f"Updating {p['slug']}")
            resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json=payload)
        else:
            print(f"Creating {p['slug']}")
            payload["slug"] = p["slug"]
            resp = client.post(f"{wp}/wp-json/wp/v2/pages", json=payload)
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
