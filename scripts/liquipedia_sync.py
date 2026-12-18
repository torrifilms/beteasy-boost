#!/usr/bin/env python3
"""Sync team data from Liquipedia (rosters, logos, basic info)"""
import os
import httpx
import json
from bs4 import BeautifulSoup

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

TEAMS = {
    "furia": "https://liquipedia.net/counterstrike/FURIA",
    "spirit": "https://liquipedia.net/counterstrike/Team_Spirit",
    "vitality": "https://liquipedia.net/counterstrike/Team_Vitality",
    "navi": "https://liquipedia.net/counterstrike/Natus_Vincere",
    "mouz": "https://liquipedia.net/counterstrike/MOUZ",
    "falcons": "https://liquipedia.net/counterstrike/Falcons",
    "aurora": "https://liquipedia.net/counterstrike/Aurora",
    "team-spirit": "https://liquipedia.net/dota2/Team_Spirit",
    "team-yandex": "https://liquipedia.net/dota2/Team_Yandex",
    "parivision": "https://liquipedia.net/dota2/PARIVISION",
    "liquid": "https://liquipedia.net/dota2/Team_Liquid",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; BetEasyBot/1.0; +https://beteasy.ru)"
}

def parse_liquipedia(url):
    try:
        r = httpx.get(url, headers=HEADERS, timeout=20, follow_redirects=True)
        if r.status_code != 200:
            return None
        soup = BeautifulSoup(r.text, "html.parser")

        logo = ""
        img = soup.select_one(".infobox-image img, .team-template-image img")
        if img and img.get("src"):
            src = img["src"]
            if src.startswith("//"):
                logo = "https:" + src
            elif src.startswith("/"):
                logo = "https://liquipedia.net" + src
            else:
                logo = src

        roster = []
        for table in soup.select(".roster-card, .wikitable"):
            for row in table.select("tr"):
                cells = row.select("td")
                if len(cells) >= 2:
                    name_tag = cells[0].select_one("a")
                    if name_tag:
                        name = name_tag.get_text(strip=True)
                        role = cells[1].get_text(strip=True) if len(cells) > 1 else ""
                        if name and len(name) > 1 and name not in [p["name"] for p in roster]:
                            roster.append({"name": name, "role": role, "country": "", "photo": ""})
            if roster:
                break

        return {"logo": logo, "roster": roster[:7]}
    except Exception as e:
        print(f"  Parse error: {e}")
        return None

def main():
    client = httpx.Client(auth=auth, timeout=40)

    for slug, url in TEAMS.items():
        print(f"\n=== {slug} ===")
        data = parse_liquipedia(url)
        if not data:
            print("  Failed to parse")
            continue

        print(f"  Logo: {'yes' if data['logo'] else 'no'}, Players: {len(data['roster'])}")

        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print("  Page not found")
            continue

        pid = r.json()[0]["id"]
        meta = {}
        if data["logo"]:
            meta["team_logo_url"] = data["logo"]
        if data["roster"]:
            meta["team_roster"] = json.dumps(data["roster"], ensure_ascii=False)

        if meta:
            resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": meta})
            print(f"  Updated: {resp.status_code}")

if __name__ == "__main__":
    main()
