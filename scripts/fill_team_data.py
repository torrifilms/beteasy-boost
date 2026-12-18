#!/usr/bin/env python3
"""Заполняет мета-данные страниц команд + матчи."""

import os
import json
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def matches(items):
    return items

TEAMS = {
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
        "team_matches": [
            {"date": "15.12", "event": "BLAST Premier", "opponent": "Vitality", "score": "2-1", "result": "W"},
            {"date": "12.12", "event": "ESL Pro League", "opponent": "FaZe", "score": "2-0", "result": "W"},
            {"date": "08.12", "event": "IEM Cologne", "opponent": "G2", "score": "1-2", "result": "L"},
        ],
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
        "team_matches": [
            {"date": "15.12", "event": "BLAST Premier", "opponent": "NaVi", "score": "1-2", "result": "L"},
            {"date": "11.12", "event": "ESL Pro League", "opponent": "MOUZ", "score": "2-1", "result": "W"},
            {"date": "07.12", "event": "IEM Cologne", "opponent": "Spirit", "score": "2-0", "result": "W"},
        ],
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
        "team_matches": [
            {"date": "14.12", "event": "ESL One", "opponent": "Team Spirit", "score": "1-2", "result": "L"},
            {"date": "10.12", "event": "DreamLeague", "opponent": "Tundra", "score": "2-1", "result": "W"},
            {"date": "06.12", "event": "The International", "opponent": "Liquid", "score": "2-0", "result": "W"},
        ],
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
        "team_matches": [
            {"date": "14.12", "event": "ESL One", "opponent": "Team Spirit", "score": "1-2", "result": "L"},
            {"date": "10.12", "event": "DreamLeague", "opponent": "Tundra", "score": "2-1", "result": "W"},
            {"date": "06.12", "event": "The International", "opponent": "Liquid", "score": "2-0", "result": "W"},
        ],
    },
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
        "team_matches": [
            {"date": "14.12", "event": "ESL One", "opponent": "Gaimin Gladiators", "score": "2-1", "result": "W"},
            {"date": "09.12", "event": "DreamLeague", "opponent": "OG", "score": "2-0", "result": "W"},
            {"date": "05.12", "event": "The International", "opponent": "Tundra", "score": "1-2", "result": "L"},
        ],
    },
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
        "team_matches": [
            {"date": "15.12", "event": "Ла Лига", "opponent": "Барселона", "score": "2-1", "result": "W"},
            {"date": "08.12", "event": "Лига чемпионов", "opponent": "Бавария", "score": "1-1", "result": "D"},
            {"date": "01.12", "event": "Ла Лига", "opponent": "Атлетико", "score": "3-0", "result": "W"},
        ],
    },
}

def find_page(client, slug):
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1}, auth=auth)
    if resp.status_code == 200 and resp.json():
        return resp.json()[0]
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
                meta["team_matches"] = json.dumps(data["team_matches"], ensure_ascii=False)
            r = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", auth=auth, json={"meta": meta})
            if r.status_code == 200:
                print(f"Updated: {page.get('link', slug)}")
                updated += 1
            else:
                print(f"Failed {slug}: {r.status_code}")
        print(f"Done. Updated {updated} teams.")

if __name__ == "__main__":
    main()
