#!/usr/bin/env python3
"""Заполняет мета-данные страниц команд (CS2, Dota 2, футбол)."""

import os
import json
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

TEAMS = {
    # CS2
    "navi": {
        "team_game": "CS2", "team_country": "Украина", "team_founded": "2009",
        "team_prize": "$5.4M", "team_majors": "2", "team_winrate": "71%",
        "team_roster": [
            {"nick": "Aleksib", "name": "Aleksi Virolainen", "role": "IGL", "country": "FI"},
            {"nick": "b1t", "name": "Valerii Vakhovskyi", "role": "Rifler", "country": "UA"},
            {"nick": "iM", "name": "Mihai Ivan", "role": "Entry", "country": "RO"},
            {"nick": "w0nderful", "name": "Ihor Zhdanov", "role": "AWPer", "country": "UA"},
            {"nick": "makazze", "name": "Mykhailo Belchenko", "role": "Rifler", "country": "UA"},
        ],
        "team_coach": "B1ad3",
    },
    "vitality": {
        "team_game": "CS2", "team_country": "Франция", "team_founded": "2018",
        "team_prize": "$4.8M", "team_majors": "1", "team_winrate": "68%",
        "team_roster": [
            {"nick": "ZywOo", "name": "Mathieu Herbaut", "role": "AWPer", "country": "FR"},
            {"nick": "apEX", "name": "Dan Madesclaire", "role": "IGL", "country": "FR"},
            {"nick": "flameZ", "name": "Shahar Shushan", "role": "Entry", "country": "IL"},
            {"nick": "mezii", "name": "William Merriman", "role": "Rifler", "country": "GB"},
            {"nick": "Spinx", "name": "Lotan Giladi", "role": "Rifler", "country": "IL"},
        ],
        "team_coach": "XTQZZZ",
    },
    "faze": {
        "team_game": "CS2", "team_country": "Европа", "team_founded": "2016",
        "team_prize": "$6.1M", "team_majors": "1", "team_winrate": "64%",
        "team_roster": [
            {"nick": "karrigan", "name": "Finn Andersen", "role": "IGL", "country": "DK"},
            {"nick": "rain", "name": "Håvard Nygaard", "role": "Rifler", "country": "NO"},
            {"nick": "broky", "name": "Helvijs Saukants", "role": "AWPer", "country": "LV"},
            {"nick": "frozen", "name": "David Čerňanský", "role": "Rifler", "country": "SK"},
            {"nick": "ropz", "name": "Robin Kool", "role": "Lurker", "country": "EE"},
        ],
        "team_coach": "NEO",
    },
    "spirit": {
        "team_game": "CS2", "team_country": "Россия", "team_founded": "2015",
        "team_prize": "$2.9M", "team_majors": "0", "team_winrate": "66%",
        "team_roster": [
            {"nick": "chopper", "name": "Leonid Vishnyakov", "role": "IGL", "country": "RU"},
            {"nick": "donk", "name": "Danil Kryshkovets", "role": "Rifler", "country": "RU"},
            {"nick": "magixx", "name": "Boris Vorobiev", "role": "Rifler", "country": "RU"},
            {"nick": "zont1x", "name": "Myroslav Plakhotia", "role": "Rifler", "country": "UA"},
            {"nick": "sh1ro", "name": "Dmitry Sokolov", "role": "AWPer", "country": "RU"},
        ],
        "team_coach": "hally",
    },
    # Dota 2
    "team-spirit": {
        "team_game": "Dota 2", "team_country": "Россия", "team_founded": "2015",
        "team_prize": "$3.2M", "team_majors": "2", "team_winrate": "62%",
        "team_roster": [
            {"nick": "Yatoro", "name": "Illya Mulyarchuk", "role": "Carry", "country": "UA"},
            {"nick": "Larl", "name": "Denis Sigitov", "role": "Mid", "country": "RU"},
            {"nick": "Collapse", "name": "Magomed Khalilov", "role": "Offlane", "country": "RU"},
            {"nick": "Mira", "name": "Magomed Khalilov", "role": "Support", "country": "RU"},
            {"nick": "Miposhka", "name": "Yaroslav Naidenov", "role": "Support", "country": "RU"},
        ],
        "team_coach": "Silent",
    },
    "gaimin-gladiators": {
        "team_game": "Dota 2", "team_country": "Европа", "team_founded": "2022",
        "team_prize": "$2.1M", "team_majors": "1", "team_winrate": "59%",
        "team_roster": [
            {"nick": "dyrachyo", "name": "Anton Shkredov", "role": "Carry", "country": "RU"},
            {"nick": "Quinn", "name": "Quinn Callahan", "role": "Mid", "country": "US"},
            {"nick": "Ace", "name": "Marcus Hoelgaard", "role": "Offlane", "country": "DK"},
            {"nick": "tOfu", "name": "Erik Engel", "role": "Support", "country": "DE"},
            {"nick": "Seleri", "name": "Melchior Hillenkamp", "role": "Support", "country": "DE"},
        ],
        "team_coach": "—",
    },
    "team-gaimin-gladiators": {
        "team_game": "Dota 2", "team_country": "Европа", "team_founded": "2022",
        "team_prize": "$2.1M", "team_majors": "1", "team_winrate": "59%",
        "team_roster": [
            {"nick": "dyrachyo", "name": "Anton Shkredov", "role": "Carry", "country": "RU"},
            {"nick": "Quinn", "name": "Quinn Callahan", "role": "Mid", "country": "US"},
            {"nick": "Ace", "name": "Marcus Hoelgaard", "role": "Offlane", "country": "DK"},
            {"nick": "tOfu", "name": "Erik Engel", "role": "Support", "country": "DE"},
            {"nick": "Seleri", "name": "Melchior Hillenkamp", "role": "Support", "country": "DE"},
        ],
        "team_coach": "—",
    },
    # Football
    "real-madrid": {
        "team_game": "Футбол", "team_country": "Испания", "team_founded": "1902",
        "team_prize": "—", "team_majors": "15", "team_winrate": "—",
        "team_roster": [
            {"nick": "Courtois", "name": "Thibaut Courtois", "role": "Вратарь", "country": "BE"},
            {"nick": "Carvajal", "name": "Dani Carvajal", "role": "Защитник", "country": "ES"},
            {"nick": "Rüdiger", "name": "Antonio Rüdiger", "role": "Защитник", "country": "DE"},
            {"nick": "Bellingham", "name": "Jude Bellingham", "role": "Полузащитник", "country": "EN"},
            {"nick": "Vinícius", "name": "Vinícius Júnior", "role": "Нападающий", "country": "BR"},
        ],
        "team_coach": "Carlo Ancelotti",
    },
    "barcelona": {
        "team_game": "Футбол", "team_country": "Испания", "team_founded": "1899",
        "team_prize": "—", "team_majors": "5", "team_winrate": "—",
        "team_roster": [
            {"nick": "ter Stegen", "name": "Marc-André ter Stegen", "role": "Вратарь", "country": "DE"},
            {"nick": "Araújo", "name": "Ronald Araújo", "role": "Защитник", "country": "UY"},
            {"nick": "Pedri", "name": "Pedri González", "role": "Полузащитник", "country": "ES"},
            {"nick": "Gavi", "name": "Pablo Gavi", "role": "Полузащитник", "country": "ES"},
            {"nick": "Lewandowski", "name": "Robert Lewandowski", "role": "Нападающий", "country": "PL"},
        ],
        "team_coach": "Hansi Flick",
    },
    "zenit": {
        "team_game": "Футбол", "team_country": "Россия", "team_founded": "1925",
        "team_prize": "—", "team_majors": "0", "team_winrate": "—",
        "team_roster": [
            {"nick": "Кержаков", "name": "Михаил Кержаков", "role": "Вратарь", "country": "RU"},
            {"nick": "Дуглас Сантос", "name": "Douglas Santos", "role": "Защитник", "country": "BR"},
            {"nick": "Барриос", "name": "Wendel Barrios", "role": "Полузащитник", "country": "BR"},
            {"nick": "Кассиерра", "name": "Claudinho", "role": "Полузащитник", "country": "BR"},
            {"nick": "Мостовой", "name": "Андрей Мостовой", "role": "Нападающий", "country": "RU"},
        ],
        "team_coach": "Сергей Семак",
    },
}

def find_page(client, slug):
    # Сначала точный slug
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1}, auth=auth)
    if resp.status_code == 200 and resp.json():
        return resp.json()[0]
    # Потом ищем по части slug
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"search": slug, "per_page": 5}, auth=auth)
    if resp.status_code == 200:
        for p in resp.json():
            if slug in p.get("slug", "") or slug in p.get("link", ""):
                return p
    return None

def main():
    with httpx.Client(timeout=30) as client:
        updated = 0
        for slug, data in TEAMS.items():
            page = find_page(client, slug)
            if not page:
                print(f"Page not found: {slug}")
                continue

            pid = page["id"]
            meta = {k: v for k, v in data.items() if k not in ("team_roster", "team_matches")}
            if "team_roster" in data:
                meta["team_roster"] = json.dumps(data["team_roster"], ensure_ascii=False)
            if "team_matches" in data:
                meta["team_matches"] = json.dumps(data.get("team_matches", []), ensure_ascii=False)

            r = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", auth=auth, json={"meta": meta})
            if r.status_code == 200:
                print(f"Updated: {page.get('link', slug)}")
                updated += 1
            else:
                print(f"Failed {slug}: {r.status_code}")

        print(f"Done. Updated {updated} teams.")

if __name__ == "__main__":
    main()
