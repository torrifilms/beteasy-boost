#!/usr/bin/env python3
"""Fill Rank Math SEO for team pages"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    client = httpx.Client(auth=auth, timeout=40)
    page = 1
    while True:
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={
            "per_page": 50,
            "page": page,
            "meta_key": "_wp_page_template",
            "meta_value": "page-team-pro.php",
        })
        if r.status_code != 200:
            break
        pages = r.json()
        if not pages:
            break
        for p in pages:
            pid = p["id"]
            title = p["title"]["rendered"]
            game = p.get("meta", {}).get("team_game", "Киберспорт")
            country = p.get("meta", {}).get("team_country", "")
            
            seo_title = f"{title} — состав, матчи и статистика 2026"
            seo_desc = f"Актуальный состав {title} ({game}), последние матчи, винрейт и турниры 2026 года."
            if country:
                seo_desc = f"Актуальный состав {title} ({game}, {country}), последние матчи, винрейт и турниры 2026 года."
            keyword = title
            
            print(f"Updating SEO for: {title}")
            resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={
                "meta": {
                    "rank_math_title": seo_title,
                    "rank_math_description": seo_desc,
                    "rank_math_focus_keyword": keyword,
                }
            })
            print(f"  → {resp.status_code}")
        page += 1
        if len(pages) < 50:
            break

if __name__ == "__main__":
    main()
