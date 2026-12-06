#!/usr/bin/env python3
"""Проставляет sport=football прогнозам по командам/лигам и готовит к расчёту."""

import os
import sys
import httpx
import re

WP_URL = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
WP_USER = os.environ.get("WP_USERNAME")
WP_PASS = os.environ.get("WP_APP_PASSWORD")

if not (WP_USER and WP_PASS):
    print("Нужны WP_USERNAME и WP_APP_PASSWORD")
    sys.exit(1)

FOOTBALL_KEYWORDS = [
    "барселона", "реал", "мадрид", "бавария", "дортмунд", "манчестер",
    "ливерпуль", "челси", "арсенал", "ювентус", "интер", "милан",
    "псж", "зенит", "спартак", "цска", "локомотив", "динамо",
    "апл", "лига чемпионов", "рпл", "ла лига", "бундеслига",
    "серия а", "премьер", "европа", "чемпионат",
]

def is_football(team1, team2, league, title):
    text = f"{team1} {team2} {league} {title}".lower()
    return any(kw in text for kw in FOOTBALL_KEYWORDS)

def main():
    client = httpx.Client(timeout=30, auth=(WP_USER, WP_PASS))
    page = 1
    updated = 0
    checked = 0

    while True:
        resp = client.get(
            f"{WP_URL}/wp-json/wp/v2/prediction",
            params={"per_page": 50, "page": page, "status": "publish"},
        )
        if resp.status_code != 200:
            print(f"Ошибка страницы {page}: {resp.status_code}")
            break
        posts = resp.json()
        if not posts:
            break

        for post in posts:
            checked += 1
            acf = post.get("acf") or {}
            current_sport = (acf.get("sport") or "").strip().lower()
            if current_sport in ("football", "футбол"):
                continue

            team1 = acf.get("pr_team1") or ""
            team2 = acf.get("pr_team2") or ""
            league = acf.get("league") or ""
            title = post.get("title", {}).get("rendered", "")

            if is_football(team1, team2, league, title):
                r = client.post(
                    f"{WP_URL}/wp-json/wp/v2/prediction/{post['id']}",
                    json={"acf": {"sport": "football"}},
                )
                if r.status_code == 200:
                    updated += 1
                    print(f"ID {post['id']}: {team1} — {team2} → football")

        page += 1
        if len(posts) < 50:
            break

    print(f"\nГотово. Проверено: {checked}, проставлено football: {updated}")
    print("Теперь запусти расчёт через Actions → Settle live")

if __name__ == "__main__":
    main()
