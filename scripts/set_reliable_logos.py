#!/usr/bin/env python3
"""Set reliable logo URLs"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

LOGOS = {
    "team-spirit": "https://liquipedia.net/commons/images/a/a6/Team_Spirit_2021_lightmode.png",
    "spirit": "https://liquipedia.net/commons/images/a/a6/Team_Spirit_2021_lightmode.png",
    "furia": "https://liquipedia.net/commons/images/thumb/d/d2/FURIA_allmode.png/600px-FURIA_allmode.png",
    "vitality": "https://liquipedia.net/commons/images/thumb/8/8a/Team_Vitality_allmode.png/600px-Team_Vitality_allmode.png",
    "navi": "https://liquipedia.net/commons/images/thumb/9/9a/Natus_Vincere_allmode.png/600px-Natus_Vincere_allmode.png",
    "mouz": "https://liquipedia.net/commons/images/thumb/1/1a/MOUZ_allmode.png/600px-MOUZ_allmode.png",
    "falcons": "https://liquipedia.net/commons/images/thumb/6/6a/Falcons_allmode.png/600px-Falcons_allmode.png",
    "aurora": "https://liquipedia.net/commons/images/thumb/5/5e/Aurora_allmode.png/600px-Aurora_allmode.png",
    "team-yandex": "https://liquipedia.net/commons/images/thumb/9/9a/Team_Yandex_allmode.png/600px-Team_Yandex_allmode.png",
    "parivision": "https://liquipedia.net/commons/images/thumb/5/5a/PARIVISION_allmode.png/600px-PARIVISION_allmode.png",
    "liquid": "https://liquipedia.net/commons/images/thumb/2/2e/Team_Liquid_allmode.png/600px-Team_Liquid_allmode.png",
    "bayern": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1b/FC_Bayern_M%C3%BCnchen_logo_%282017%29.svg/240px-FC_Bayern_M%C3%BCnchen_logo_%282017%29.svg.png",
    "liverpool": "https://upload.wikimedia.org/wikipedia/en/thumb/0/0c/Liverpool_FC.svg/240px-Liverpool_FC.svg.png",
    "arsenal": "https://upload.wikimedia.org/wikipedia/en/thumb/5/53/Arsenal_FC.svg/240px-Arsenal_FC.svg.png",
    "chelsea": "https://upload.wikimedia.org/wikipedia/en/thumb/c/cc/Chelsea_FC.svg/240px-Chelsea_FC.svg.png",
    "real-madrid": "https://upload.wikimedia.org/wikipedia/en/thumb/5/56/Real_Madrid_CF.svg/240px-Real_Madrid_CF.svg.png",
    "barcelona": "https://upload.wikimedia.org/wikipedia/en/thumb/4/47/FC_Barcelona_%28crest%29.svg/240px-FC_Barcelona_%28crest%29.svg.png",
    "zenit": "https://upload.wikimedia.org/wikipedia/en/thumb/8/8a/FC_Zenit_Saint_Petersburg_logo.svg/240px-FC_Zenit_Saint_Petersburg_logo.svg.png",
    "spartak": "https://upload.wikimedia.org/wikipedia/en/thumb/4/4a/FC_Spartak_Moscow_logo.svg/240px-FC_Spartak_Moscow_logo.svg.png",
    "psg": "https://upload.wikimedia.org/wikipedia/en/thumb/a/a7/Paris_Saint-Germain_F.C..svg/240px-Paris_Saint-Germain_F.C..svg.png",
}

def main():
    client = httpx.Client(auth=auth, timeout=40)
    for slug, url in LOGOS.items():
        r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1})
        if r.status_code != 200 or not r.json():
            print(f"Not found: {slug}")
            continue
        pid = r.json()[0]["id"]
        print(f"Setting logo for {slug}")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json={"meta": {"team_logo_url": url}})
        print(f"  → {resp.status_code}")

if __name__ == "__main__":
    main()
