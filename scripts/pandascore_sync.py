#!/usr/bin/env python3
"""Enhanced PandaScore sync: roster, matches, logo, basic stats"""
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
    "falcons": {"game": "csgo", "search": "Falcons"},
    "aurora": {"game": "csgo", "search": "Aurora"},
}

def api_get(client, path, params=None):
    try:
        r = client.get(
            f"{PANDA_BASE}{path}",
            params=params or {},
            headers={"Authorization": f"Bearer {PANDA_TOKEN}"},
            timeout=25,
        )
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        print(f"  API error: {e}")
    return None

def search_team(client, game, name):
    data = api_get(client, f"/{game}/teams", {"search[name]": name, "per_page": 3})
    return data[0] if data else None

def get_players(client, team_id, game):
    data = api_get(client, f"/{game}/teams/{team_id}/players")
    if not data:
        return []
    players = []
    for p in data[:7]:
        players.append({
            "name": p.get("name") or "",
            "role": p.get("role") or "",
            "country": p.get("nationality") or "",
            "photo": p.get("image_url") or "",
        })
    return players

def get_recent_matches(client, team_id, game):
    data = api_get(client, f"/{game}/matches", {
        "filter[opponent_id]": team_id,
        "per_page": 6,
        "sort": "-begin_at",
    })
    matches = []
    if not data:
        return matches
    for m in data:
        try:
            date = m.get("begin_at", "")[:10]
            event = m.get("tournament", {}).get("name", "") or m.get("league", {}).get("name", "")
            opponents = m.get("opponents", [])
            opp_name = "—"
            for o in opponents:
                if o.get("opponent", {}).get("id") != team_id:
                    opp_name = o.get("opponent", {}).get("name", "—")
                    break
            results = m.get("results", [])
            score = "—"
            result = "—"
            if results and len(results) >= 2:
                s1 = results[0].get("score", 0)
                s2 = results[1].get("score", 0)
                score = f"{s1}-{s2}"
                winner_id = m.get("winner_id")
                if winner_id == team_id:
                    result = "W"
                elif winner_id:
                    result = "L"
            matches.append({
                "date": date,
                "event": event[:40],
                "opponent": opp_name,
                "score": score,
                "result": result,
            })
        except Exception:
            continue
    return matches

def main():
    if not PANDA_TOKEN:
        print("ERROR: PANDASCORE_TOKEN not set")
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
        matches = get_recent_matches(client, tid, info["game"])
        logo = team.get("image_url") or ""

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
        if logo:
            meta["team_logo_url"] = logo

        if meta:
            resp = wp_client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": meta})
            print(f"  Updated: {resp.status_code}")

if __name__ == "__main__":
    main()
