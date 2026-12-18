#!/usr/bin/env python3
"""Загружает эмблемы команд и ставит их как featured image."""

import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

LOGOS = {
    "navi": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/NAVI-Logo.svg/512px-NAVI-Logo.svg.png",
    "vitality": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Team_Vitality_logo.svg/512px-Team_Vitality_logo.svg.png",
    "spirit": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/Team_Spirit_logo.svg/512px-Team_Spirit_logo.svg.png",
    "team-spirit": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/Team_Spirit_logo.svg/512px-Team_Spirit_logo.svg.png",
    "mouz": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/MOUZ_logo.svg/512px-MOUZ_logo.svg.png",
    "g2": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/12/G2_Esports_logo.svg/512px-G2_Esports_logo.svg.png",
    "faze": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/FaZe_Clan_logo.svg/512px-FaZe_Clan_logo.svg.png",
    "team-gaimin-gladiators": "https://liquipedia.net/commons/images/thumb/4/4e/Gaimin_Gladiators_logo.png/300px-Gaimin_Gladiators_logo.png",
    "gaimin-gladiators": "https://liquipedia.net/commons/images/thumb/4/4e/Gaimin_Gladiators_logo.png/300px-Gaimin_Gladiators_logo.png",
    "liquid": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4b/Team_Liquid_logo.svg/512px-Team_Liquid_logo.svg.png",
    "parivision": "https://liquipedia.net/commons/images/thumb/8/8e/PARIVISION_logo.png/300px-PARIVISION_logo.png",
    "real-madrid": "https://upload.wikimedia.org/wikipedia/en/thumb/5/56/Real_Madrid_CF.svg/512px-Real_Madrid_CF.svg.png",
    "barcelona": "https://upload.wikimedia.org/wikipedia/en/thumb/4/47/FC_Barcelona_%28crest%29.svg/512px-FC_Barcelona_%28crest%29.svg.png",
    "zenit": "https://upload.wikimedia.org/wikipedia/en/thumb/e/eb/FC_Zenit_Saint_Petersburg_crest.svg/512px-FC_Zenit_Saint_Petersburg_crest.svg.png",
    "furia": "https://liquipedia.net/commons/images/thumb/b/bd/FURIA_Esports_full_lightmode.png/300px-FURIA_Esports_full_lightmode.png",
    "falcons": "https://liquipedia.net/commons/images/thumb/f/f3/Team_Falcons_2022_full_lightmode.png/300px-Team_Falcons_2022_full_lightmode.png",
    "team-yandex": "https://liquipedia.net/commons/images/b/bd/Team_Yandex_full_lightmode.png",
    "psg": "https://upload.wikimedia.org/wikipedia/en/thumb/a/a7/Paris_Saint-Germain_F.C..svg/512px-Paris_Saint-Germain_F.C..svg.png",
}

def find_page(client, slug):
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1}, auth=auth)
    if resp.status_code == 200 and resp.json():
        return resp.json()[0]
    variants = [slug, f"team-{slug}"]
    for v in variants:
        resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": v, "per_page": 1}, auth=auth)
        if resp.status_code == 200 and resp.json():
            return resp.json()[0]
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"search": slug, "per_page": 5}, auth=auth)
    if resp.status_code == 200:
        for p in resp.json():
            if slug in p.get("slug", "") or slug in p.get("link", ""):
                return p
    return None

def upload_logo(client, url, filename):
    try:
        r = client.get(url, timeout=30, follow_redirects=True)
        if r.status_code != 200:
            print(f"Download failed {url}: {r.status_code}")
            return None
        files = {"file": (filename, r.content, "image/png")}
        media = client.post(
            f"{wp}/wp-json/wp/v2/media",
            auth=auth,
            files=files,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
        if media.status_code in (200, 201):
            return media.json().get("id")
        print(f"Upload failed: {media.status_code} {media.text[:100]}")
        return None
    except Exception as e:
        print(f"Error uploading {url}: {e}")
        return None

def main():
    with httpx.Client(timeout=60) as client:
        for slug, logo_url in LOGOS.items():
            page = find_page(client, slug)
            if not page:
                print(f"Page not found: {slug}")
                continue
            pid = page["id"]
            if page.get("featured_media") and page.get("featured_media") > 0:
                print(f"Already has image: {slug}")
                continue
            media_id = upload_logo(client, logo_url, f"{slug}-logo.png")
            if not media_id:
                continue
            upd = client.post(
                f"{wp}/wp-json/wp/v2/pages/{pid}",
                auth=auth,
                json={"featured_media": media_id},
            )
            if upd.status_code == 200:
                print(f"Set logo for {slug} (media {media_id})")
            else:
                print(f"Failed to set featured: {slug} {upd.status_code}")

if __name__ == "__main__":
    main()
