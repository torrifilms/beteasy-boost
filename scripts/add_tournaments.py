#!/usr/bin/env python3
"""Add tournament history to team pages"""
import os
import httpx
import json

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

TOURNAMENTS = {
    "furia": [
        {"place": "1", "name": "PGL Major Singapore 2026", "prize": "$500,000", "fund": "$1,250,000"},
        {"place": "2", "name": "BLAST Premier World Final 2026", "prize": "$200,000", "fund": "$1,000,000"},
        {"place": "3-4", "name": "ESL Pro League S22", "prize": "$80,000", "fund": "$850,000"},
    ],
    "vitality": [
        {"place": "1", "name": "BLAST Rivals Spring 2026", "prize": "$125,000", "fund": "$350,000"},
        {"place": "5-8", "name": "PGL Major Singapore 2026", "prize": "$45,000", "fund": "$1,250,000"},
        {"place": "2", "name": "IEM Cologne 2026", "prize": "$100,000", "fund": "$1,000,000"},
    ],
    "spirit": [
        {"place": "2", "name": "PGL Major Singapore 2026", "prize": "$200,000", "fund": "$1,250,000"},
        {"place": "1", "name": "BLAST Rivals Fall 2026", "prize": "$125,000", "fund": "$350,000"},
    ],
    "navi": [
        {"place": "3-4", "name": "PGL Major Singapore 2026", "prize": "$80,000", "fund": "$1,250,000"},
        {"place": "1", "name": "IEM Katowice 2026", "prize": "$400,000", "fund": "$1,000,000"},
    ],
    "team-spirit": [
        {"place": "1", "name": "The International 2026", "prize": "$1,200,000", "fund": "$3,000,000"},
        {"place": "2", "name": "ESL One Birmingham 2026", "prize": "$200,000", "fund": "$1,000,000"},
    ],
    "team-yandex": [
        {"place": "3", "name": "DreamLeague S25", "prize": "$150,000", "fund": "$1,000,000"},
        {"place": "1", "name": "BLAST Slam 2026", "prize": "$200,000", "fund": "$500,000"},
    ],
}

def main():
    client = httpx.Client(auth=auth, timeout=40)
    for slug, tours in TOURNAMENTS.items():
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print(f"Not found: {slug}")
            continue
        pid = r.json()[0]["id"]
        print(f"Adding tournaments for {slug}")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={
            "meta": {"team_tournaments": json.dumps(tours, ensure_ascii=False)}
        })
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
