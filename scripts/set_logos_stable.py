#!/usr/bin/env python3
"""Set working logo URLs (Wikimedia)"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

LOGOS = {
    "furia": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/FURIA_Esports_logo.svg/240px-FURIA_Esports_logo.svg.png",
    "spirit": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Team_Spirit_logo.svg/240px-Team_Spirit_logo.svg.png",
    "vitality": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Team_Vitality_logo.svg/240px-Team_Vitality_logo.svg.png",
    "navi": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9a/Natus_Vincere_logo.svg/240px-Natus_Vincere_logo.svg.png",
    "mouz": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/MOUZ_logo.svg/240px-MOUZ_logo.svg.png",
    "falcons": "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6a/Falcons_Esports_logo.svg/240px-Falcons_Esports_logo.svg.png",
    "aurora": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Aurora_Gaming_logo.svg/240px-Aurora_Gaming_logo.svg.png",
    "team-spirit": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/Team_Spirit_logo.svg/240px-Team_Spirit_logo.svg.png",
    "team-yandex": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9a/Yandex_logo.svg/240px-Yandex_logo.svg.png",
    "parivision": "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5a/PARIVISION_logo.svg/240px-PARIVISION_logo.svg.png",
    "liquid": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Team_Liquid_logo.svg/240px-Team_Liquid_logo.svg.png",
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
