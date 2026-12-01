"""Получение завершённых матчей CS2 и Dota 2 через PandaScore."""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx

MSK = ZoneInfo("Europe/Moscow")
PANDASCORE_KEY = os.environ.get("PANDASCORE_KEY", "")


def _normalize(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def fetch_esports_results(client: httpx.Client, game: str, days: int = 3) -> list[dict]:
    """Возвращает завершённые матчи за последние N дней."""
    if not PANDASCORE_KEY:
        print(f"PANDASCORE_KEY не задан — нет результатов {game}")
        return []

    url = f"https://api.pandascore.co/{game}/matches/past"
    try:
        resp = client.get(
            url,
            params={
                "token": PANDASCORE_KEY,
                "per_page": 50,
                "sort": "-end_at",
            },
            timeout=30,
        )
        if resp.status_code != 200:
            print(f"PandaScore past {game}: HTTP {resp.status_code}")
            return []

        cutoff = datetime.now(MSK) - timedelta(days=days)
        results = []

        for m in resp.json() or []:
            status = (m.get("status") or "").lower()
            if status not in ("finished", "completed"):
                continue

            end_raw = m.get("end_at") or m.get("begin_at")
            if not end_raw:
                continue
            try:
                end_dt = datetime.fromisoformat(end_raw.replace("Z", "+00:00")).astimezone(MSK)
            except Exception:
                continue
            if end_dt < cutoff:
                continue

            opponents = m.get("opponents") or []
            if len(opponents) < 2:
                continue

            t1 = (opponents[0].get("opponent") or {}).get("name") or ""
            t2 = (opponents[1].get("opponent") or {}).get("name") or ""
            if not t1 or not t2:
                continue

            # Счёт по картам / серии
            scores = m.get("results") or []
            if len(scores) >= 2:
                s1 = scores[0].get("score", 0) or 0
                s2 = scores[1].get("score", 0) or 0
            else:
                # fallback: победитель серии
                winner_id = (m.get("winner") or {}).get("id")
                t1_id = (opponents[0].get("opponent") or {}).get("id")
                s1 = 1 if winner_id == t1_id else 0
                s2 = 0 if winner_id == t1_id else 1

            results.append({
                "home": t1,
                "away": t2,
                "home_norm": _normalize(t1),
                "away_norm": _normalize(t2),
                "score": f"{s1}-{s2}",
                "home_score": int(s1),
                "away_score": int(s2),
                "sport": game,
            })

        return results
    except Exception as exc:
        print(f"PandaScore past {game} ошибка: {exc}")
        return []


def find_esports_result(results: list[dict], team1: str, team2: str) -> dict | None:
    n1, n2 = _normalize(team1), _normalize(team2)
    for r in results:
        if (n1 in r["home_norm"] or r["home_norm"] in n1) and (n2 in r["away_norm"] or r["away_norm"] in n2):
            return r
        if (n2 in r["home_norm"] or r["home_norm"] in n2) and (n1 in r["away_norm"] or r["away_norm"] in n1):
            return r
    return None
