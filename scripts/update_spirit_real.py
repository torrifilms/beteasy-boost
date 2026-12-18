#!/usr/bin/env python3
import os, httpx, json
wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"): wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME",""), os.environ.get("WP_APP_PASSWORD",""))

MATCHES = [
    {"date": "12.12.2026", "event": "DreamLeague S30", "opponent": "1win Team", "score": "1-2", "result": "L"},
    {"date": "11.12.2026", "event": "DreamLeague S30", "opponent": "LGD Gaming", "score": "2-1", "result": "W"},
    {"date": "09.12.2026", "event": "DreamLeague S30", "opponent": "NAVI", "score": "0-2", "result": "L"},
    {"date": "07.12.2026", "event": "DreamLeague S30", "opponent": "OG", "score": "2-0", "result": "W"},
    {"date": "18.11.2026", "event": "1win Essence III", "opponent": "PARIVISION", "score": "1-3", "result": "L"},
    {"date": "01.11.2026", "event": "PARI Universe", "opponent": "Yandex", "score": "3-0", "result": "W"},
]

TOURNAMENTS = [
    {"place": "1", "name": "The International 2026", "prize": "$1,660,200", "fund": "$3,000,000"},
    {"place": "1", "name": "PARI Universe", "prize": "$125,000", "fund": "$400,000"},
    {"place": "2", "name": "1win Essence III", "prize": "$50,000", "fund": "$250,000"},
    {"place": "5-6", "name": "DreamLeague Season 30", "prize": "$32,500", "fund": "$1,000,000"},
]

client = httpx.Client(auth=auth, timeout=40)
r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": "team-spirit", "per_page": 1})
if r.status_code == 200 and r.json():
    pid = r.json()[0]["id"]
    meta = {
        "team_logo_url": "https://liquipedia.net/commons/images/a/a6/Team_Spirit_2021_lightmode.png",
        "team_matches": json.dumps(MATCHES, ensure_ascii=False),
        "team_tournaments": json.dumps(TOURNAMENTS, ensure_ascii=False),
    }
    resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": meta})
    print("Updated:", resp.status_code)
else:
    print("Page not found", r.status_code)
