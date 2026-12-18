#!/usr/bin/env python3
"""Update team rosters with roles and photo placeholders"""
import os
import httpx
import json

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

ROSTERS = {
    "furia": [
        {"name": "FalleN", "role": "IGL", "country": "BR", "photo": ""},
        {"name": "KSCERATO", "role": "Rifler", "country": "BR", "photo": ""},
        {"name": "YEKINDAR", "role": "Entry", "country": "LV", "photo": ""},
        {"name": "molodoy", "role": "Rifler", "country": "KZ", "photo": ""},
        {"name": "yuurih", "role": "Rifler", "country": "BR", "photo": ""},
    ],
    "spirit": [
        {"name": "donk", "role": "Rifler", "country": "RU", "photo": ""},
        {"name": "sh1ro", "role": "AWPer", "country": "RU", "photo": ""},
        {"name": "magixx", "role": "Rifler", "country": "RU", "photo": ""},
        {"name": "zont1x", "role": "Support", "country": "RU", "photo": ""},
        {"name": "tN1R", "role": "IGL", "country": "RU", "photo": ""},
    ],
    "vitality": [
        {"name": "ZywOo", "role": "AWPer", "country": "FR", "photo": ""},
        {"name": "apEX", "role": "IGL", "country": "FR", "photo": ""},
        {"name": "ropz", "role": "Rifler", "country": "EE", "photo": ""},
        {"name": "flameZ", "role": "Entry", "country": "IL", "photo": ""},
        {"name": "mezii", "role": "Support", "country": "GB", "photo": ""},
    ],
    "navi": [
        {"name": "Aleksib", "role": "IGL", "country": "FI", "photo": ""},
        {"name": "b1t", "role": "Rifler", "country": "UA", "photo": ""},
        {"name": "w0nderful", "role": "AWPer", "country": "UA", "photo": ""},
        {"name": "iM", "role": "Entry", "country": "RO", "photo": ""},
        {"name": "makazze", "role": "Rifler", "country": "UA", "photo": ""},
    ],
    "team-spirit": [
        {"name": "Yatoro", "role": "Carry", "country": "UA", "photo": ""},
        {"name": "Larl", "role": "Mid", "country": "RU", "photo": ""},
        {"name": "Collapse", "role": "Offlane", "country": "RU", "photo": ""},
        {"name": "Miposhka", "role": "Support", "country": "RU", "photo": ""},
    ],
    "team-yandex": [
        {"name": "Saksa", "role": "Offlane", "country": "FI", "photo": ""},
        {"name": "ATF", "role": "Carry", "country": "DE", "photo": ""},
        {"name": "Malady", "role": "Support", "country": "RU", "photo": ""},
        {"name": "CHIRA_JUNIOR", "role": "Mid", "country": "RU", "photo": ""},
    ],
    "bayern": [
        {"name": "Мануэль Нойер", "role": "Вратарь", "country": "DE", "photo": ""},
        {"name": "Джошуа Киммих", "role": "Полузащита", "country": "DE", "photo": ""},
        {"name": "Джамал Мусиала", "role": "Полузащита", "country": "DE", "photo": ""},
        {"name": "Гарри Кейн", "role": "Нападающий", "country": "GB", "photo": ""},
        {"name": "Михаэль Олисе", "role": "Полузащита", "country": "FR", "photo": ""},
    ],
    "liverpool": [
        {"name": "Алиссон", "role": "Вратарь", "country": "BR", "photo": ""},
        {"name": "Вирджил ван Дейк", "role": "Защита", "country": "NL", "photo": ""},
        {"name": "Мохамед Салах", "role": "Нападающий", "country": "EG", "photo": ""},
        {"name": "Доминик Собослаи", "role": "Полузащита", "country": "HU", "photo": ""},
    ],
}

def main():
    client = httpx.Client(auth=auth, timeout=40)
    for slug, roster in ROSTERS.items():
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print(f"Not found: {slug}")
            continue
        pid = r.json()[0]["id"]
        print(f"Updating roster for {slug}")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={
            "meta": {"team_roster": json.dumps(roster, ensure_ascii=False)}
        })
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
