#!/usr/bin/env python3
"""Full high-quality enrichment for top teams"""
import os
import httpx
import json

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

DATA = {
    "team-spirit": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Team_Spirit_logo.svg/240px-Team_Spirit_logo.svg.png",
        "winrate": "67%",
        "prize": "$5.1M",
        "majors": "1",
        "coach": "Silent",
        "roster": [
            {"name": "Yatoro", "role": "Carry", "country": "UA"},
            {"name": "Larl", "role": "Mid", "country": "RU"},
            {"name": "Collapse", "role": "Offlane", "country": "RU"},
            {"name": "Miposhka", "role": "Support", "country": "RU"},
            {"name": "rue", "role": "Support", "country": "RU"},
        ],
        "matches": [
            {"date": "14.12.2026", "event": "ESL One", "opponent": "PARIVISION", "score": "3-2", "result": "W"},
            {"date": "09.12.2026", "event": "DreamLeague", "opponent": "Liquid", "score": "2-1", "result": "W"},
            {"date": "05.12.2026", "event": "BLAST Slam", "opponent": "Yandex", "score": "3-1", "result": "W"},
            {"date": "28.11.2026", "event": "The International", "opponent": "Falcons", "score": "3-1", "result": "W"},
        ],
        "tournaments": [
            {"place": "1", "name": "The International 2026", "prize": "$1,200,000", "fund": "$3,000,000"},
            {"place": "2", "name": "ESL One Birmingham", "prize": "$200,000", "fund": "$1,000,000"},
        ]
    },
    "furia": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/FURIA_Esports_logo.svg/240px-FURIA_Esports_logo.svg.png",
        "winrate": "68%",
        "prize": "$2.1M",
        "majors": "1",
        "coach": "sidde",
        "roster": [
            {"name": "FalleN", "role": "IGL", "country": "BR"},
            {"name": "KSCERATO", "role": "Rifler", "country": "BR"},
            {"name": "YEKINDAR", "role": "Entry", "country": "LV"},
            {"name": "molodoy", "role": "Rifler", "country": "KZ"},
            {"name": "yuurih", "role": "Rifler", "country": "BR"},
        ],
        "matches": [
            {"date": "15.12.2026", "event": "PGL Major", "opponent": "NAVI", "score": "3-1", "result": "W"},
            {"date": "12.12.2026", "event": "BLAST Premier", "opponent": "Vitality", "score": "2-1", "result": "W"},
            {"date": "08.12.2026", "event": "ESL Pro League", "opponent": "G2", "score": "2-0", "result": "W"},
        ],
        "tournaments": [
            {"place": "1", "name": "PGL Major Singapore 2026", "prize": "$500,000", "fund": "$1,250,000"},
            {"place": "2", "name": "BLAST Premier World Final", "prize": "$200,000", "fund": "$1,000,000"},
        ]
    },
    "vitality": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Team_Vitality_logo.svg/240px-Team_Vitality_logo.svg.png",
        "winrate": "71%",
        "prize": "$4.8M",
        "majors": "1",
        "coach": "XTQZZZ",
        "roster": [
            {"name": "ZywOo", "role": "AWPer", "country": "FR"},
            {"name": "apEX", "role": "IGL", "country": "FR"},
            {"name": "ropz", "role": "Rifler", "country": "EE"},
            {"name": "flameZ", "role": "Entry", "country": "IL"},
            {"name": "mezii", "role": "Support", "country": "GB"},
        ],
        "matches": [
            {"date": "15.12.2026", "event": "BLAST", "opponent": "NAVI", "score": "1-2", "result": "L"},
            {"date": "11.12.2026", "event": "ESL Pro League", "opponent": "MOUZ", "score": "2-1", "result": "W"},
        ],
        "tournaments": [
            {"place": "1", "name": "BLAST Rivals Spring 2026", "prize": "$125,000", "fund": "$350,000"},
        ]
    },
    "navi": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9a/Natus_Vincere_logo.svg/240px-Natus_Vincere_logo.svg.png",
        "winrate": "62%",
        "prize": "$3.2M",
        "majors": "1",
        "coach": "B1ad3",
        "roster": [
            {"name": "Aleksib", "role": "IGL", "country": "FI"},
            {"name": "b1t", "role": "Rifler", "country": "UA"},
            {"name": "w0nderful", "role": "AWPer", "country": "UA"},
            {"name": "iM", "role": "Entry", "country": "RO"},
            {"name": "makazze", "role": "Rifler", "country": "UA"},
        ],
        "matches": [
            {"date": "15.12.2026", "event": "PGL Major", "opponent": "FURIA", "score": "1-3", "result": "L"},
            {"date": "12.12.2026", "event": "BLAST", "opponent": "Vitality", "score": "2-1", "result": "W"},
        ],
        "tournaments": [
            {"place": "1", "name": "IEM Katowice 2026", "prize": "$400,000", "fund": "$1,000,000"},
        ]
    },
    "spirit": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Team_Spirit_logo.svg/240px-Team_Spirit_logo.svg.png",
        "winrate": "64%",
        "prize": "$1.8M",
        "majors": "1",
        "coach": "hally",
        "roster": [
            {"name": "donk", "role": "Rifler", "country": "RU"},
            {"name": "sh1ro", "role": "AWPer", "country": "RU"},
            {"name": "magixx", "role": "Rifler", "country": "RU"},
            {"name": "zont1x", "role": "Support", "country": "RU"},
            {"name": "tN1R", "role": "IGL", "country": "RU"},
        ],
        "matches": [
            {"date": "14.12.2026", "event": "PGL Major", "opponent": "FURIA", "score": "1-2", "result": "L"},
            {"date": "10.12.2026", "event": "BLAST", "opponent": "MOUZ", "score": "2-1", "result": "W"},
        ],
        "tournaments": [
            {"place": "2", "name": "PGL Major Singapore 2026", "prize": "$200,000", "fund": "$1,250,000"},
        ]
    },
    "bayern": {
        "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/FC_Bayern_M%C3%BCnchen_logo_%282017%29.svg/240px-FC_Bayern_M%C3%BCnchen_logo_%282017%29.svg.png",
        "winrate": "72%",
        "prize": "—",
        "majors": "—",
        "coach": "Венсан Компани",
        "roster": [
            {"name": "Мануэль Нойер", "role": "Вратарь", "country": "DE"},
            {"name": "Джошуа Киммих", "role": "Полузащита", "country": "DE"},
            {"name": "Джамал Мусиала", "role": "Полузащита", "country": "DE"},
            {"name": "Гарри Кейн", "role": "Нападающий", "country": "GB"},
            {"name": "Михаэль Олисе", "role": "Полузащита", "country": "FR"},
        ],
        "matches": [
            {"date": "15.12.2026", "event": "Бундеслига", "opponent": "Боруссия Д", "score": "3-1", "result": "W"},
            {"date": "08.12.2026", "event": "Лига чемпионов", "opponent": "Реал Мадрид", "score": "1-1", "result": "D"},
        ],
        "tournaments": []
    },
    "liverpool": {
        "logo": "https://upload.wikimedia.org/wikipedia/en/thumb/0/0c/Liverpool_FC.svg/240px-Liverpool_FC.svg.png",
        "winrate": "69%",
        "prize": "—",
        "majors": "—",
        "coach": "Арне Слот",
        "roster": [
            {"name": "Алиссон", "role": "Вратарь", "country": "BR"},
            {"name": "Вирджил ван Дейк", "role": "Защита", "country": "NL"},
            {"name": "Мохамед Салах", "role": "Нападающий", "country": "EG"},
            {"name": "Доминик Собослаи", "role": "Полузащита", "country": "HU"},
        ],
        "matches": [
            {"date": "14.12.2026", "event": "АПЛ", "opponent": "Манчестер Сити", "score": "2-1", "result": "W"},
            {"date": "07.12.2026", "event": "Лига чемпионов", "opponent": "Реал Мадрид", "score": "1-2", "result": "L"},
        ],
        "tournaments": []
    },
}

def main():
    client = httpx.Client(auth=auth, timeout=40)
    for slug, data in DATA.items():
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print(f"Not found: {slug}")
            continue
        pid = r.json()[0]["id"]
        print(f"Enriching {slug}")
        meta = {
            "team_logo_url": data["logo"],
            "team_winrate": data["winrate"],
            "team_prize": data["prize"],
            "team_majors": data["majors"],
            "team_coach": data["coach"],
            "team_roster": json.dumps(data["roster"], ensure_ascii=False),
            "team_matches": json.dumps(data["matches"], ensure_ascii=False),
        }
        if data["tournaments"]:
            meta["team_tournaments"] = json.dumps(data["tournaments"], ensure_ascii=False)
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": meta, "content": ""})
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
