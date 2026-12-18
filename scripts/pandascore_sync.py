#!/usr/bin/env python3
"""Sync team data from PandaScore API (rosters + recent matches)"""
import os
import httpx
import json

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

PANDA_TOKEN = os.environ.get("PANDASCORE_TOKEN", "")
PANDA_BASE = "https://api.pandascore.co"

TEAM_MAP = {
    "furia": {"game": "csgo", "search": "FURIA"},
    "spirit": {"game": "csgo", "search": "Spirit"},
    "vitality": {"game": "csgo", "search": "Vitality"},
    "navi": {"game": "csgo", "search": "Natus Vincere"},
    "mouz": {"game": "csgo", "search": "MOUZ"},
    "team-spirit": {"game": "dota2", "search": "Spirit"},
    "team-yandex": {"game": "dota2", "search": "Yandex"},
    "parivision": {"game": "dota2", "search": "PARIVISION"},
    "liquid": {"game": "dota2", "search": "Liquid"},
}

def search_team(client, game, name):
    try:
        r = client.get(
            f"{PANDA_BASE}/{game}/teams",
            params={"search[name]": name, "per_page": 3},
            headers={"Authorization": f"Bearer {PANDA_TOKEN}"},
            timeout=20,
        )
        if r.status_code == 200 and r.json():
            return r.json()[0]
    except Exception as e:
        print(f"  Search error: {e}")
    return None

def get_players(client, team_id, game):
    try:
        r = client.get(
            f"{PANDA_BASE}/{game}/teams/{team_id}/players",
            headers={"Authorization": f"Bearer {PANDA_TOKEN}"},
            timeout=20,
        )
        if r.status_code == 200:
            players = []
            for p in r.json()[:7]:
                players.append({
                    "name": p.get("name") or p.get("first_name", ""),
                    "role": p.get("role", ""),
                    "country": p.get("nationality", ""),
                    "photo": p.get("image_url", ""),
                })
            return players
    except Exception as e:
        print(f"  Players error: {e}")
    return []

def main():
    if not PANDA_TOKEN:
        print("ERROR: Set PANDASCORE_TOKEN secret")
        return

    client = httpx.Client()
    wp_client = httpx.Client(auth=auth, timeout=40)

    for slug, info in TEAM_MAP.items():
        print(f"\n=== {slug} ===")
        team = search_team(client, info["game"], info["search"])
        if not team:
            print("  Not found")
            continue

        tid = team["id"]
        print(f"  Found: {team.get('name')} (id={tid})")

        roster = get_players(client, tid, info["game"])
        print(f"  Players: {len(roster)}")

        r = wp_client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print("  Page not found on site")
            continue

        pid = r.json()[0]["id"]
        meta = {}
        if roster:
            meta["team_roster"] = json.dumps(roster, ensure_ascii=False)

        if meta:
            resp = wp_client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": meta})
            print(f"  Updated: {resp.status_code}")

if __name__ == "__main__":
    main()
