#!/usr/bin/env python3
"""Загружает эмблемы команд и ставит их как featured image."""

import os
import httpx
import base64

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

# Прямые ссылки на PNG/логотипы (публичные или free-to-use)
LOGOS = {
    "navi": "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/NAVI-Logo.svg/512px-NAVI-Logo.svg.png",
    "vitality": "https://upload.wikimedia.org/wikipedia/commons/thumb/7/7e/Team_Vitality_logo.svg/512px-Team_Vitality_logo.svg.png",
    "faze": "https://assets.stickpng.com/images/62017f8cf2f75f000484e731.png",
    "spirit": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/Team_Spirit_logo.svg/512px-Team_Spirit_logo.svg.png",
    "team-spirit": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/Team_Spirit_logo.svg/512px-Team_Spirit_logo.svg.png",
    "gaimin-gladiators": "https://liquipedia.net/commons/images/thumb/4/4e/Gaimin_Gladiators_logo.png/300px-Gaimin_Gladiators_logo.png",
    "team-gaimin-gladiators": "https://liquipedia.net/commons/images/thumb/4/4e/Gaimin_Gladiators_logo.png/300px-Gaimin_Gladiators_logo.png",
    "real-madrid": "https://upload.wikimedia.org/wikipedia/en/thumb/5/56/Real_Madrid_CF.svg/512px-Real_Madrid_CF.svg.png",
    "barcelona": "https://upload.wikimedia.org/wikipedia/en/thumb/4/47/FC_Barcelona_%28crest%29.svg/512px-FC_Barcelona_%28crest%29.svg.png",
    "zenit": "https://upload.wikimedia.org/wikipedia/en/thumb/e/eb/FC_Zenit_Saint_Petersburg_crest.svg/512px-FC_Zenit_Saint_Petersburg_crest.svg.png",
}

def find_page(client, slug):
    resp = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": slug, "per_page": 1}, auth=auth)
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
        r = client.get(url, timeout=30)
        if r.status_code != 200:
            print(f"Download failed {url}: {r.status_code}")
            return None
        # Upload to WP media
        files = {"file": (filename, r.content, "image/png")}
        media = client.post(
            f"{wp}/wp-json/wp/v2/media",
            auth=auth,
            files=files,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
        if media.status_code in (200, 201):
            return media.json().get("id")
        print(f"Upload failed: {media.status_code}")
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
            # Skip if already has featured image
            if page.get("featured_media"):
                print(f"Already has image: {slug}")
                continue
            media_id = upload_logo(client, logo_url, f"{slug}-logo.png")
            if not media_id:
                continue
            # Set as featured image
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
