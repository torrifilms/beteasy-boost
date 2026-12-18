#!/usr/bin/env python3
"""Add recent match stats to team pages"""
import os
import httpx
import json

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

MATCHES = {
    "furia": [
        {"date": "15.12", "event": "PGL Major", "opponent": "NAVI", "score": "3-1", "result": "W"},
        {"date": "12.12", "event": "BLAST", "opponent": "Vitality", "score": "2-1", "result": "W"},
        {"date": "08.12", "event": "ESL", "opponent": "G2", "score": "2-0", "result": "W"},
    ],
    "spirit": [
        {"date": "14.12", "event": "Major", "opponent": "FURIA", "score": "1-2", "result": "L"},
        {"date": "10.12", "event": "BLAST", "opponent": "MOUZ", "score": "2-1", "result": "W"},
    ],
    "navi": [
        {"date": "15.12", "event": "PGL Major", "opponent": "FURIA", "score": "1-3", "result": "L"},
        {"date": "12.12", "event": "BLAST", "opponent": "Vitality", "score": "2-1", "result": "W"},
    ],
    "vitality": [
        {"date": "15.12", "event": "BLAST", "opponent": "NAVI", "score": "1-2", "result": "L"},
        {"date": "11.12", "event": "ESL", "opponent": "MOUZ", "score": "2-1", "result": "W"},
    ],
    "team-spirit": [
        {"date": "14.12", "event": "ESL One", "opponent": "PARIVISION", "score": "3-2", "result": "W"},
        {"date": "09.12", "event": "DreamLeague", "opponent": "Liquid", "score": "2-1", "result": "W"},
    ],
    "team-yandex": [
        {"date": "13.12", "event": "DreamLeague", "opponent": "Liquid", "score": "2-3", "result": "L"},
        {"date": "08.12", "event": "BLAST Slam", "opponent": "Spirit", "score": "3-1", "result": "W"},
    ],
    "bayern": [
        {"date": "15.12", "event": "Бундеслига", "opponent": "Боруссия Д", "score": "3-1", "result": "W"},
        {"date": "08.12", "event": "ЛЧ", "opponent": "Реал", "score": "1-1", "result": "D"},
    ],
    "liverpool": [
        {"date": "14.12", "event": "АПЛ", "opponent": "Манчестер Сити", "score": "2-1", "result": "W"},
        {"date": "07.12", "event": "ЛЧ", "opponent": "Реал", "score": "1-2", "result": "L"},
    ],
}

def main():
    client = httpx.Client(auth=auth, timeout=40)
    for slug, matches in MATCHES.items():
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print(f"Not found: {slug}")
            continue
        pid = r.json()[0]["id"]
        print(f"Updating matches for {slug} (id={pid})")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={
            "meta": {"team_matches": json.dumps(matches, ensure_ascii=False)}
        })
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
