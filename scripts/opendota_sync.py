#!/usr/bin/env python3
"""Sync Dota 2 teams from OpenDota API (fixed dates + better roster)"""
import os
import httpx
import json
from datetime import datetime

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

TEAMS = {
    "team-spirit": "Spirit",
    "team-yandex": "Yandex",
    "parivision": "PARIVISION",
    "liquid": "Liquid",
}

def search_team(client, name):
    r = client.get("https://api.opendota.com/api/teams", timeout=20)
    if r.status_code != 200:
        return None
    for t in r.json():
        if name.lower() in t.get("name", "").lower():
            return t
    return None

def get_players(client, team_id):
    r = client.get(f"https://api.opendota.com/api/teams/{team_id}/players", timeout=20)
    if r.status_code != 200:
        return []
    players = []
    for p in r.json()[:7]:
        if p.get("is_current_team_member"):
            name = p.get("name") or str(p.get("account_id", ""))
            if name and name != "None":
                players.append({
                    "name": name,
                    "role": "",
                    "country": "",
                    "photo": "",
                })
    return players

def get_matches(client, team_id):
    r = client.get(f"https://api.opendota.com/api/teams/{team_id}/matches", timeout=20)
    if r.status_code != 200:
        return []
    matches = []
    for m in r.json()[:5]:
        ts = m.get("start_time", 0)
        try:
            date = datetime.fromtimestamp(int(ts)).strftime("%d.%m.%Y")
        except:
            date = "—"
        matches.append({
            "date": date,
            "event": "",
            "opponent": m.get("opposing_team_name", "—"),
            "score": f"{m.get('radiant_score', 0)}-{m.get('dire_score', 0)}",
            "result": "W" if (m.get("radiant_win") and m.get("radiant")) else "L",
        })
    return matches

def main():
    client = httpx.Client()
    wp_client = httpx.Client(auth=auth, timeout=40)

    for slug, name in TEAMS.items():
        print(f"\n=== {slug} ===")
        team = search_team(client, name)
        if not team:
            print("  Not found")
            continue
        tid = team["team_id"]
        print(f"  Found: {team.get('name')} (id={tid})")

        roster = get_players(client, tid)
        matches = get_matches(client, tid)
        print(f"  Players: {len(roster)}, Matches: {len(matches)}")

        r = wp_client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print("  Page not found")
            continue

        pid = r.json()[0]["id"]
        meta = {}
        if roster:
            meta["team_roster"] = json.dumps(roster, ensure_ascii=False)
        if matches:
            meta["team_matches"] = json.dumps(matches, ensure_ascii=False)
        wins = team.get("wins", 0)
        losses = team.get("losses", 0)
        if wins + losses > 0:
            wr = round(wins / (wins + losses) * 100)
            meta["team_winrate"] = f"{wr}%"

        if meta:
            resp = wp_client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": meta})
            print(f"  Updated: {resp.status_code}")

if __name__ == "__main__":
    main()
