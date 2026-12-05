"""Получение завершённых матчей CS2 и Dota 2."""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx

from .hltv import fetch_hltv_results, find_hltv_result

MSK = ZoneInfo("Europe/Moscow")
PANDASCORE_KEY = os.environ.get("PANDASCORE_KEY", "")


def _normalize(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (name or "").lower())


def fetch_esports_results(client: httpx.Client, game: str, days: int = 4) -> list[dict]:
    """Возвращает завершённые матчи за последние N дней."""
    results: list[dict] = []

    # 1. PandaScore
    if PANDASCORE_KEY:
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
            print(f"PandaScore {game} past: HTTP {resp.status_code}, тело {len(resp.text)} байт")
            if resp.status_code == 200:
                data = resp.json() or []
                print(f"  Получено объектов: {len(data)}")
                cutoff = datetime.now(MSK) - timedelta(days=days)
                for m in data:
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

                    # Счёт
                    scores = m.get("results") or []
                    if len(scores) >= 2:
                        s1 = int(scores[0].get("score") or 0)
                        s2 = int(scores[1].get("score") or 0)
                    else:
                        winner = m.get("winner") or {}
                        winner_id = winner.get("id")
                        t1_id = (opponents[0].get("opponent") or {}).get("id")
                        s1 = 1 if winner_id == t1_id else 0
                        s2 = 0 if winner_id == t1_id else 1

                    results.append({
                        "home": t1,
                        "away": t2,
                        "home_norm": _normalize(t1),
                        "away_norm": _normalize(t2),
                        "score": f"{s1}-{s2}",
                        "home_score": s1,
                        "away_score": s2,
                        "sport": game,
                    })
                print(f"  После фильтра PandaScore {game}: {len(results)} матчей")
            else:
                print(f"  Ответ: {resp.text[:300]}")
        except Exception as exc:
            print(f"PandaScore {game} ошибка: {exc}")

    # 2. HLTV fallback для CS2
    if game in ("csgo", "cs2") and len(results) < 5:
        print("  Пробуем HLTV как резерв...")
        try:
            hltv = fetch_hltv_results(client, days=days)
            print(f"  HLTV вернул: {len(hltv)} матчей")
            for r in hltv:
                results.append({
                    "home": r["home"],
                    "away": r["away"],
                    "home_norm": r["home_norm"],
                    "away_norm": r["away_norm"],
                    "score": r["score"],
                    "home_score": r["home_score"],
                    "away_score": r["away_score"],
                    "sport": "cs2",
                })
        except Exception as exc:
            print(f"  HLTV ошибка: {exc}")

    return results


def find_esports_result(results: list[dict], team1: str, team2: str) -> dict | None:
    n1, n2 = _normalize(team1), _normalize(team2)
    for r in results:
        if (n1 in r["home_norm"] or r["home_norm"] in n1) and (n2 in r["away_norm"] or r["away_norm"] in n2):
            return r
        if (n2 in r["home_norm"] or r["home_norm"] in n2) and (n1 in r["away_norm"] or r["away_norm"] in n1):
            return r
    return None
