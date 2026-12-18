#!/usr/bin/env python3
"""Enrich team pages with stats, coach, more matches (Dec 2026 style)"""
import os
import httpx
import json

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

DATA = {
    "furia": {
        "team_winrate": "68%",
        "team_prize": "$2.1M",
        "team_majors": "1",
        "team_coach": "sidde",
        "team_matches": [
            {"date": "15.12", "event": "PGL Major Singapore", "opponent": "NAVI", "score": "3-1", "result": "W"},
            {"date": "12.12", "event": "BLAST Premier", "opponent": "Vitality", "score": "2-1", "result": "W"},
            {"date": "08.12", "event": "ESL Pro League", "opponent": "G2", "score": "2-0", "result": "W"},
            {"date": "04.12", "event": "BLAST Rivals", "opponent": "MOUZ", "score": "2-1", "result": "W"},
        ]
    },
    "spirit": {
        "team_winrate": "64%",
        "team_prize": "$1.8M",
        "team_majors": "1",
        "team_coach": "hally",
        "team_matches": [
            {"date": "14.12", "event": "PGL Major", "opponent": "FURIA", "score": "1-2", "result": "L"},
            {"date": "10.12", "event": "BLAST", "opponent": "MOUZ", "score": "2-1", "result": "W"},
            {"date": "06.12", "event": "ESL", "opponent": "Vitality", "score": "2-1", "result": "W"},
        ]
    },
    "vitality": {
        "team_winrate": "71%",
        "team_prize": "$4.8M",
        "team_majors": "1",
        "team_coach": "XTQZZZ",
        "team_matches": [
            {"date": "15.12", "event": "BLAST", "opponent": "NAVI", "score": "1-2", "result": "L"},
            {"date": "11.12", "event": "ESL Pro League", "opponent": "MOUZ", "score": "2-1", "result": "W"},
            {"date": "07.12", "event": "PGL Major", "opponent": "G2", "score": "2-0", "result": "W"},
        ]
    },
    "navi": {
        "team_winrate": "62%",
        "team_prize": "$3.2M",
        "team_majors": "1",
        "team_coach": "B1ad3",
        "team_matches": [
            {"date": "15.12", "event": "PGL Major", "opponent": "FURIA", "score": "1-3", "result": "L"},
            {"date": "12.12", "event": "BLAST", "opponent": "Vitality", "score": "2-1", "result": "W"},
        ]
    },
    "team-spirit": {
        "team_winrate": "67%",
        "team_prize": "$5.1M",
        "team_majors": "1",
        "team_coach": "Silent",
        "team_matches": [
            {"date": "14.12", "event": "ESL One", "opponent": "PARIVISION", "score": "3-2", "result": "W"},
            {"date": "09.12", "event": "DreamLeague", "opponent": "Liquid", "score": "2-1", "result": "W"},
            {"date": "05.12", "event": "BLAST Slam", "opponent": "Yandex", "score": "3-1", "result": "W"},
        ]
    },
    "team-yandex": {
        "team_winrate": "63%",
        "team_prize": "$1.4M",
        "team_majors": "0",
        "team_coach": "—",
        "team_matches": [
            {"date": "13.12", "event": "DreamLeague", "opponent": "Liquid", "score": "2-3", "result": "L"},
            {"date": "08.12", "event": "BLAST Slam", "opponent": "Spirit", "score": "3-1", "result": "W"},
        ]
    },
    "bayern": {
        "team_winrate": "72%",
        "team_prize": "—",
        "team_majors": "—",
        "team_coach": "Венсан Компани",
        "team_matches": [
            {"date": "15.12", "event": "Бундеслига", "opponent": "Боруссия Д", "score": "3-1", "result": "W"},
            {"date": "08.12", "event": "Лига чемпионов", "opponent": "Реал Мадрид", "score": "1-1", "result": "D"},
            {"date": "01.12", "event": "Бундеслига", "opponent": "Лейпциг", "score": "2-0", "result": "W"},
        ]
    },
    "liverpool": {
        "team_winrate": "69%",
        "team_prize": "—",
        "team_majors": "—",
        "team_coach": "Арне Слот",
        "team_matches": [
            {"date": "14.12", "event": "АПЛ", "opponent": "Манчестер Сити", "score": "2-1", "result": "W"},
            {"date": "07.12", "event": "Лига чемпионов", "opponent": "Реал Мадрид", "score": "1-2", "result": "L"},
        ]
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
        payload = {
            "meta": {
                "team_winrate": data["team_winrate"],
                "team_prize": data["team_prize"],
                "team_majors": data["team_majors"],
                "team_coach": data["team_coach"],
                "team_matches": json.dumps(data["team_matches"], ensure_ascii=False),
            }
        }
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json=payload)
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
