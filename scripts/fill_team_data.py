#!/usr/bin/env python3
"""Заполняет мета-данные страниц команд + матчи. Расширенный набор для CS2, Dota 2 и футбола."""

import os
import json
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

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
            {"date": "15.12", "event": "PGL Major", "opponent": "FURIA", "score": "1-3", "result": "L"},
            {"date": "12.12", "event": "BLAST", "opponent": "Vitality", "score": "2-1", "result": "W"},
            {"date": "08.12", "event": "ESL Pro League", "opponent": "G2", "score": "2-0", "result": "W"},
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
            {"nick": "ropz", "name": "Robin Kool", "role": "Rifler", "country": "EE"},
        ],
        "team_coach": "XTQZZZ",
        "team_matches": [
            {"date": "15.12", "event": "BLAST", "opponent": "NaVi", "score": "1-2", "result": "L"},
            {"date": "11.12", "event": "ESL Pro League", "opponent": "MOUZ", "score": "2-1", "result": "W"},
            {"date": "07.12", "event": "IEM", "opponent": "Spirit", "score": "2-0", "result": "W"},
        ],
    },
    "spirit": {
        "team_game": "CS2", "team_country": "Россия", "team_founded": "2015",
        "team_prize": "$3.5M", "team_majors": "1", "team_winrate": "65%",
        "team_roster": [
            {"nick": "donk", "name": "Danil Kryshkovets", "role": "Rifler", "country": "RU"},
            {"nick": "sh1ro", "name": "Dmitry Sokolov", "role": "AWPer", "country": "RU"},
            {"nick": "zont1x", "name": "Myroslav Plakhotia", "role": "Rifler", "country": "UA"},
            {"nick": "magixx", "name": "Boris Vorobyev", "role": "IGL", "country": "RU"},
            {"nick": "tN1R", "name": "Andrey Tatarinovich", "role": "Rifler", "country": "RU"},
        ],
        "team_coach": "hally",
        "team_matches": [
            {"date": "14.12", "event": "Major", "opponent": "FURIA", "score": "1-2", "result": "L"},
            {"date": "10.12", "event": "BLAST", "opponent": "MOUZ", "score": "2-1", "result": "W"},
            {"date": "05.12", "event": "ESL", "opponent": "Vitality", "score": "0-2", "result": "L"},
        ],
    },
    "mouz": {
        "team_game": "CS2", "team_country": "Германия", "team_founded": "2002",
        "team_prize": "$2.8M", "team_majors": "0", "team_winrate": "64%",
        "team_roster": [
            {"nick": "siuhy", "name": "Kamil Szkaradek", "role": "IGL", "country": "PL"},
            {"nick": "torzsi", "name": "Ádám Torzsás", "role": "AWPer", "country": "HU"},
            {"nick": "Jimpphat", "name": "Jimi Salo", "role": "Rifler", "country": "FI"},
            {"nick": "xertioN", "name": "Dorian Berman", "role": "Entry", "country": "IL"},
            {"nick": "Brollan", "name": "Ludvig Brolin", "role": "Rifler", "country": "SE"},
        ],
        "team_coach": "sycrone",
        "team_matches": [
            {"date": "13.12", "event": "BLAST", "opponent": "Vitality", "score": "1-2", "result": "L"},
            {"date": "09.12", "event": "ESL", "opponent": "NaVi", "score": "2-0", "result": "W"},
            {"date": "04.12", "event": "IEM", "opponent": "G2", "score": "2-1", "result": "W"},
        ],
    },
    "g2": {
        "team_game": "CS2", "team_country": "Европа", "team_founded": "2015",
        "team_prize": "$2.2M", "team_majors": "0", "team_winrate": "60%",
        "team_roster": [
            {"nick": "m0NESY", "name": "Ilya Osipov", "role": "AWPer", "country": "RU"},
            {"nick": "NiKo", "name": "Nikola Kovač", "role": "Rifler", "country": "BA"},
            {"nick": "huNter-", "name": "Nemanja Kovač", "role": "Rifler", "country": "BA"},
            {"nick": "nexa", "name": "Nemanja Isaković", "role": "IGL", "country": "RS"},
            {"nick": "Snax", "name": "Janusz Pogorzelski", "role": "Rifler", "country": "PL"},
        ],
        "team_coach": "sAw",
        "team_matches": [
            {"date": "14.12", "event": "Major", "opponent": "NaVi", "score": "1-2", "result": "L"},
            {"date": "10.12", "event": "BLAST", "opponent": "Spirit", "score": "2-1", "result": "W"},
            {"date": "06.12", "event": "ESL", "opponent": "FaZe", "score": "2-0", "result": "W"},
        ],
    },
    "faze": {
        "team_game": "CS2", "team_country": "Европа", "team_founded": "2016",
        "team_prize": "$1.9M", "team_majors": "0", "team_winrate": "55%",
        "team_roster": [
            {"nick": "karrigan", "name": "Finn Andersen", "role": "IGL", "country": "DK"},
            {"nick": "frozen", "name": "David Čerňanský", "role": "Rifler", "country": "SK"},
            {"nick": "broky", "name": "Helvijs Saukants", "role": "AWPer", "country": "LV"},
            {"nick": "rain", "name": "Håvard Nygaard", "role": "Rifler", "country": "NO"},
            {"nick": "Twistzz", "name": "Russel Van Dulken", "role": "Rifler", "country": "CA"},
        ],
        "team_coach": "enkay J",
        "team_matches": [
            {"date": "12.12", "event": "ESL", "opponent": "G2", "score": "0-2", "result": "L"},
            {"date": "08.12", "event": "BLAST", "opponent": "NaVi", "score": "1-2", "result": "L"},
            {"date": "03.12", "event": "IEM", "opponent": "Vitality", "score": "2-1", "result": "W"},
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
        "team_prize": "$4.5M", "team_majors": "3", "team_winrate": "66%",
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
            {"date": "05.12", "event": "The International", "opponent": "PARIVISION", "score": "3-2", "result": "W"},
        ],
    },
    "liquid": {
        "team_game": "Dota 2", "team_country": "Европа", "team_founded": "2000",
        "team_prize": "$3.8M", "team_majors": "1", "team_winrate": "63%",
        "team_roster": [
            {"nick": "miCKe", "name": "Michael Vu", "role": "Carry", "country": "SE"},
            {"nick": "Malr1ne", "name": "Malr1ne", "role": "Mid", "country": "EE"},
            {"nick": "Wisper", "name": "Wisper", "role": "Offlane", "country": "EE"},
            {"nick": "Boxi", "name": "Samuel Svahn", "role": "Support", "country": "SE"},
            {"nick": "tOfu", "name": "Erik Engel", "role": "Support", "country": "DE"},
        ],
        "team_coach": "—",
        "team_matches": [
            {"date": "13.12", "event": "DreamLeague", "opponent": "Yandex", "score": "3-2", "result": "W"},
            {"date": "09.12", "event": "ESL", "opponent": "Spirit", "score": "2-1", "result": "W"},
            {"date": "04.12", "event": "BLAST", "opponent": "PARIVISION", "score": "2-0", "result": "W"},
        ],
    },
    "parivision": {
        "team_game": "Dota 2", "team_country": "Россия", "team_founded": "2023",
        "team_prize": "$2.4M", "team_majors": "0", "team_winrate": "61%",
        "team_roster": [
            {"nick": "Satanic", "name": "Satanic", "role": "Carry", "country": "RU"},
            {"nick": "No[o]ne", "name": "Vladimir Minenko", "role": "Mid", "country": "UA"},
            {"nick": "Noticed", "name": "Noticed", "role": "Offlane", "country": "RU"},
            {"nick": "9Class", "name": "9Class", "role": "Support", "country": "RU"},
            {"nick": "Dukalis", "name": "Dukalis", "role": "Support", "country": "RU"},
        ],
        "team_coach": "—",
        "team_matches": [
            {"date": "13.12", "event": "DreamLeague", "opponent": "Liquid", "score": "0-2", "result": "L"},
            {"date": "08.12", "event": "ESL", "opponent": "Spirit", "score": "1-2", "result": "L"},
            {"date": "02.12", "event": "The International", "opponent": "Yandex", "score": "2-1", "result": "W"},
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
    "barcelona": {
        "team_game": "Футбол", "team_country": "Испания", "team_founded": "1899",
        "team_prize": "—", "team_majors": "5", "team_winrate": "—",
        "team_roster": [
            {"nick": "Ter Stegen", "name": "Marc-André ter Stegen", "role": "Вратарь", "country": "DE"},
            {"nick": "Araujo", "name": "Ronald Araujo", "role": "Защитник", "country": "UY"},
            {"nick": "Pedri", "name": "Pedri González", "role": "Полузащитник", "country": "ES"},
            {"nick": "Gavi", "name": "Pablo Gavi", "role": "Полузащитник", "country": "ES"},
            {"nick": "Lewandowski", "name": "Robert Lewandowski", "role": "Нападающий", "country": "PL"},
        ],
        "team_coach": "Hansi Flick",
        "team_matches": [
            {"date": "15.12", "event": "Ла Лига", "opponent": "Реал Мадрид", "score": "1-2", "result": "L"},
            {"date": "08.12", "event": "Лига чемпионов", "opponent": "Дортмунд", "score": "3-1", "result": "W"},
            {"date": "01.12", "event": "Ла Лига", "opponent": "Севилья", "score": "2-0", "result": "W"},
        ],
    },
    "zenit": {
        "team_game": "Футбол", "team_country": "Россия", "team_founded": "1925",
        "team_prize": "—", "team_majors": "9", "team_winrate": "—",
        "team_roster": [
            {"nick": "Kerzhakov", "name": "Mikhail Kerzhakov", "role": "Вратарь", "country": "RU"},
            {"nick": "Santos", "name": "Douglas Santos", "role": "Защитник", "country": "BR"},
            {"nick": "Wendel", "name": "Marcus Wendel", "role": "Полузащитник", "country": "BR"},
            {"nick": "Mostovoi", "name": "Andrey Mostovoi", "role": "Полузащитник", "country": "RU"},
            {"nick": "Cassierra", "name": "Mateo Cassierra", "role": "Нападающий", "country": "CO"},
        ],
        "team_coach": "Sergei Semak",
        "team_matches": [
            {"date": "15.12", "event": "РПЛ", "opponent": "ЦСКА", "score": "2-1", "result": "W"},
            {"date": "08.12", "event": "РПЛ", "opponent": "Спартак", "score": "1-1", "result": "D"},
            {"date": "01.12", "event": "РПЛ", "opponent": "Динамо", "score": "3-0", "result": "W"},
        ],
    },
    "furia": {
        "team_game": "CS2", "team_country": "Бразилия", "team_founded": "2017",
        "team_prize": "$3.2M", "team_majors": "1", "team_winrate": "65%",
        "team_roster": [
            {"nick": "FalleN", "name": "Gabriel Toledo", "role": "IGL", "country": "BR"},
            {"nick": "KSCERATO", "name": "Kaike Cerato", "role": "Rifler", "country": "BR"},
            {"nick": "YEKINDAR", "name": "Mareks Gaļinskis", "role": "Entry", "country": "LV"},
            {"nick": "molodoy", "name": "Danil Golubenko", "role": "AWPer", "country": "KZ"},
            {"nick": "yuurih", "name": "Yuri Santos", "role": "Rifler", "country": "BR"},
        ],
        "team_coach": "sidde",
        "team_matches": [
            {"date": "13.12", "event": "PGL Major", "opponent": "NaVi", "score": "3-1", "result": "W"},
            {"date": "14.11", "event": "BLAST Rivals", "opponent": "Falcons", "score": "2-0", "result": "W"},
            {"date": "21.06", "event": "IEM Cologne", "opponent": "Falcons", "score": "0-3", "result": "L"},
        ],
    },
    "falcons": {
        "team_game": "CS2", "team_country": "Саудовская Аравия", "team_founded": "2017",
        "team_prize": "$2.5M", "team_majors": "1", "team_winrate": "64%",
        "team_roster": [
            {"nick": "m0NESY", "name": "Ilya Osipov", "role": "AWPer", "country": "RU"},
            {"nick": "NiKo", "name": "Nikola Kovač", "role": "Rifler", "country": "BA"},
            {"nick": "TeSeS", "name": "René Madsen", "role": "Rifler", "country": "DK"},
            {"nick": "kyousuke", "name": "Maksim Lukin", "role": "Entry", "country": "RU"},
            {"nick": "karrigan", "name": "Finn Andersen", "role": "IGL", "country": "DK"},
        ],
        "team_coach": "zonic",
        "team_matches": [
            {"date": "21.06", "event": "IEM Cologne", "opponent": "FURIA", "score": "3-0", "result": "W"},
            {"date": "14.11", "event": "BLAST", "opponent": "FURIA", "score": "0-2", "result": "L"},
            {"date": "05.12", "event": "PGL", "opponent": "Aurora", "score": "1-2", "result": "L"},
        ],
    },
    "team-yandex": {
        "team_game": "Dota 2", "team_country": "Россия", "team_founded": "2025",
        "team_prize": "$3.1M", "team_majors": "0", "team_winrate": "66%",
        "team_roster": [
            {"nick": "watson", "name": "Alimzhan Islambekov", "role": "Carry", "country": "KZ"},
            {"nick": "CHIRA_JUNIOR", "name": "Ilya Chirtsov", "role": "Mid", "country": "RU"},
            {"nick": "ATF", "name": "Ammar Al-Assaf", "role": "Offlane", "country": "JO"},
            {"nick": "Saksa", "name": "Martin Sazdov", "role": "Support", "country": "MK"},
            {"nick": "Malady", "name": "Arman Orazbayev", "role": "Support", "country": "KZ"},
        ],
        "team_coach": "Accell",
        "team_matches": [
            {"date": "13.12", "event": "DreamLeague", "opponent": "Liquid", "score": "2-3", "result": "L"},
            {"date": "12.12", "event": "DreamLeague", "opponent": "Liquid", "score": "2-0", "result": "W"},
            {"date": "11.10", "event": "BLAST Slam", "opponent": "Spirit", "score": "3-1", "result": "W"},
        ],
    },
    "psg": {
        "team_game": "Футбол", "team_country": "Франция", "team_founded": "1970",
        "team_prize": "—", "team_majors": "1", "team_winrate": "—",
        "team_roster": [
            {"nick": "Safonov", "name": "Matvey Safonov", "role": "Вратарь", "country": "RU"},
            {"nick": "Hakimi", "name": "Achraf Hakimi", "role": "Защитник", "country": "MA"},
            {"nick": "Marquinhos", "name": "Marquinhos", "role": "Защитник", "country": "BR"},
            {"nick": "Vitinha", "name": "Vitinha", "role": "Полузащитник", "country": "PT"},
            {"nick": "Dembélé", "name": "Ousmane Dembélé", "role": "Нападающий", "country": "FR"},
            {"nick": "Kvaratskhelia", "name": "Khvicha Kvaratskhelia", "role": "Нападающий", "country": "GE"},
        ],
        "team_coach": "Luis Enrique",
        "team_matches": [
            {"date": "16.12", "event": "Intercontinental Cup", "opponent": "Sundowns", "score": "TBD", "result": "—"},
            {"date": "12.12", "event": "Ligue 1", "opponent": "Paris FC", "score": "TBD", "result": "—"},
            {"date": "08.12", "event": "Ligue 1", "opponent": "Monaco", "score": "2-1", "result": "W"},
        ],
    },
}

def create_page(client, slug, title):
    data = {
        "title": title,
        "slug": f"team-{slug}",
        "status": "publish",
        "content": f"<!-- wp:paragraph -->\n<p>Страница команды {title}</p>\n<!-- /wp:paragraph -->",
        "template": "page-team-pro.php"
    }
    r = client.post(f"{wp}/wp-json/wp/v2/pages", auth=auth, json=data)
    if r.status_code in (200, 201):
        print(f"Created page: {slug}")
        return r.json()
    print(f"Failed to create {slug}: {r.status_code} {r.text[:150]}")
    return None

def find_page(client, slug):
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1}, auth=auth)
    if resp.status_code == 200 and resp.json():
        return resp.json()[0]
    # Пробуем варианты слагов
    variants = [slug, f"team-{slug}", f"teams/{slug}"]
    for v in variants:
        resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": v, "per_page": 1}, auth=auth)
        if resp.status_code == 200 and resp.json():
            return resp.json()[0]
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"search": slug, "per_page": 10}, auth=auth)
    if resp.status_code == 200:
        for p in resp.json():
            if slug in p.get("slug", "") or slug.replace("-", "") in p.get("slug", "").replace("-", ""):
                return p
    return None

def main():
    with httpx.Client(timeout=30) as client:
        updated = 0
        for slug, data in TEAMS.items():
            page = find_page(client, slug)
            if not page:
                # Создаём страницу если нет
                title = slug.replace("-", " ").title()
                page = create_page(client, slug, title)
                if not page:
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
                print(f"Failed {slug}: {r.status_code} - {r.text[:200]}")
        print(f"Done. Updated {updated} teams.")

if __name__ == "__main__":
    main()
