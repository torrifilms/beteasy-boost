"""Сбор актуальных матчей CS2 и Dota 2 через PandaScore."""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import httpx

from .matches import PlannedPick
from .names import russian_team_name

MSK = ZoneInfo("Europe/Moscow")
PANDASCORE_KEY = os.environ.get("PANDASCORE_KEY", "")


def _fetch_upcoming(client: httpx.Client, game: str, limit: int = 15) -> list[dict]:
    if not PANDASCORE_KEY:
        print(f"PANDASCORE_KEY не задан — пропускаем {game}")
        return []
    url = f"https://api.pandascore.co/{game}/matches/upcoming"
    try:
        resp = client.get(
            url,
            params={"token": PANDASCORE_KEY, "per_page": limit, "sort": "begin_at"},
            timeout=30,
        )
        if resp.status_code != 200:
            print(f"PandaScore {game}: HTTP {resp.status_code}")
            return []
        return resp.json() or []
    except Exception as exc:
        print(f"PandaScore {game} ошибка: {exc}")
        return []


def collect_esports_picks(client: httpx.Client, limit_per_game: int = 6) -> list[PlannedPick]:
    """Возвращает PlannedPick для CS2 и Dota 2 на ближайшие 48 часов."""
    now = datetime.now(MSK)
    cutoff = now + timedelta(hours=48)
    picks: list[PlannedPick] = []

    games = [
        ("csgo", "CS2", "cs2"),
        ("dota2", "Dota 2", "dota2"),
    ]

    for endpoint, league_label, sport_key in games:
        matches = _fetch_upcoming(client, endpoint, limit_per_game * 2)
        count = 0
        for m in matches:
            if count >= limit_per_game:
                break
            begin_raw = m.get("begin_at") or m.get("scheduled_at")
            if not begin_raw:
                continue
            try:
                kickoff = datetime.fromisoformat(begin_raw.replace("Z", "+00:00")).astimezone(MSK)
            except Exception:
                continue
            if kickoff <= now or kickoff > cutoff:
                continue

            opponents = m.get("opponents") or []
            if len(opponents) < 2:
                continue
            t1_en = (opponents[0].get("opponent") or {}).get("name") or ""
            t2_en = (opponents[1].get("opponent") or {}).get("name") or ""
            if not t1_en or not t2_en:
                continue

            team1 = russian_team_name(t1_en)
            team2 = russian_team_name(t2_en)

            # Простая ставка по умолчанию: победа первой команды с разумным кэфом
            bet_type = f"Победа {team1}"
            odds = 1.75
            probability = 0.55
            risk, bank = "Средний", 2

            league = m.get("league", {}).get("name") or league_label
            match_key = f"{sport_key}|{t1_en.casefold()}|{t2_en.casefold()}|{kickoff.date().isoformat()}"

            picks.append(
                PlannedPick(
                    match_key=match_key,
                    sport=sport_key,
                    league=league,
                    team1=team1,
                    team2=team2,
                    home_logo="",
                    away_logo="",
                    kickoff=kickoff,
                    match_datetime=kickoff.strftime("%d.%m в %H:%M"),
                    bet_type=bet_type,
                    odds=odds,
                    stake=50,
                    bank=bank,
                    risk=risk,
                    probability=probability,
                    is_top=False,
                )
            )
            count += 1

    return picks
