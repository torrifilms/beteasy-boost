#!/usr/bin/env python3
"""Считает текущую статистику по всем прогнозам."""

import os
import httpx

wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

def main():
    won = lost = pending = other = 0
    by_sport = {}
    page = 1

    with httpx.Client(timeout=60) as client:
        while True:
            resp = client.get(
                f"{wp_url}/wp-json/wp/v2/prediction",
                params={"per_page": 100, "status": "publish", "page": page},
                auth=auth,
            )
            if resp.status_code != 200:
                break
            posts = resp.json()
            if not posts:
                break

            for post in posts:
                acf = post.get("acf") or {}
                status = (acf.get("prediction_status") or "").lower()
                sport = (acf.get("sport") or "unknown").lower()

                if status == "won":
                    won += 1
                elif status == "lost":
                    lost += 1
                elif status in ("", "pending", "ожидается"):
                    pending += 1
                else:
                    other += 1

                if sport not in by_sport:
                    by_sport[sport] = {"won": 0, "lost": 0}
                if status == "won":
                    by_sport[sport]["won"] += 1
                elif status == "lost":
                    by_sport[sport]["lost"] += 1

            if len(posts) < 100:
                break
            page += 1

    total_settled = won + lost
    winrate = (won / total_settled * 100) if total_settled else 0

    print(f"Всего прогнозов: {won + lost + pending + other}")
    print(f"Выиграно (won): {won}")
    print(f"Проиграно (lost): {lost}")
    print(f"Ожидается: {pending}")
    print(f"Винрейт: {winrate:.1f}%")
    print("\nПо спортам:")
    for sport, stats in sorted(by_sport.items()):
        s_won = stats["won"]
        s_lost = stats["lost"]
        s_total = s_won + s_lost
        s_wr = (s_won / s_total * 100) if s_total else 0
        print(f"  {sport}: {s_won}/{s_total} ({s_wr:.1f}%)")

if __name__ == "__main__":
    main()
