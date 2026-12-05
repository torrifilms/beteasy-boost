#!/usr/bin/env python3
"""Расчёт прогнозов:
- Футбол: API-Football
- Dota 2: OpenDota (api.opendota.com) — бесплатно, без ключа
- CS2: PandaScore (пока) + алиасы
- НХЛ / НБА: ESPN
"""

import os, httpx, re, sys
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

try:
    from results_from_1710 import RESULTS_FROM_1710
except ImportError:
    RESULTS_FROM_1710 = []

MSK = ZoneInfo("Europe/Moscow")
wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

API_FOOTBALL_KEY = os.environ.get("API_FOOTBALL_KEY", "")
PANDASCORE_KEY = os.environ.get("PANDASCORE_KEY", "")

TEAM_ALIASES = {
    "нави": "navi", "натус": "navi", "натусвинчере": "navi",
    "виталити": "vitality", "виталитити": "vitality",
    "гамерлегион": "gamerlegion", "спирит": "spirit",
    "тимспирит": "teamspirit", "фазе": "faze", "ликвид": "liquid",
    "астралис": "astralis", "хероик": "heroic", "клауднайн": "cloud9",
    "моуз": "mouz", "биг": "big", "соу": "saw", "нип": "nip",
    "энви": "envy", "паривижн": "parivision", "форзе": "forze",
    "немига": "nemiga", "легаси": "legacy", "пейн": "pain",
    "1w": "1win", "1wteam": "1win",
}

def normalize(name):
    n = re.sub(r"[^a-z0-9а-яё]", "", (name or "").lower())
    return TEAM_ALIASES.get(n, n)

def parse_datetime(dt_str):
    m = re.search(r"(\d{1,2})\.(\d{1,2})\s*(?:в\s*)?(\d{1,2}):(\d{2})", dt_str or "")
    if not m:
        return None
    try:
        day, month, hour, minute = int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))
        now = datetime.now(MSK)
        return datetime(now.year, month, day, hour, minute, tzinfo=MSK)
    except Exception:
        return None

def is_finished(dt_str):
    match_dt = parse_datetime(dt_str)
    if not match_dt:
        return False
    return match_dt < datetime.now(MSK) - timedelta(hours=2)

def evaluate(bet, home_score, away_score, team1, team2):
    bet_l = (bet or "").lower()
    total = home_score + away_score
    t1 = normalize(team1)
    t2 = normalize(team2)
    bet_n = normalize(bet)

    if "тотал" in bet_l or "больше" in bet_l:
        if "2.5" in bet_l or "25" in bet_n:
            return "won" if total > 2.5 else "lost"
        if "3.5" in bet_l or "35" in bet_n:
            return "won" if total > 3.5 else "lost"
        if "1.5" in bet_l or "15" in bet_n:
            return "won" if total > 1.5 else "lost"
    if "меньше" in bet_l:
        if "2.5" in bet_l or "25" in bet_n:
            return "won" if total < 2.5 else "lost"
        if "3.5" in bet_l or "35" in bet_n:
            return "won" if total < 3.5 else "lost"
    if "победа" in bet_l:
        if t1 and t1 in bet_n:
            return "won" if home_score > away_score else "lost"
        if t2 and t2 in bet_n:
            return "won" if away_score > home_score else "lost"
        if team1.lower() in bet_l:
            return "won" if home_score > away_score else "lost"
        if team2.lower() in bet_l:
            return "won" if away_score > home_score else "lost"
    return None

def find_match(results, team1, team2):
    n1, n2 = normalize(team1), normalize(team2)
    if not n1 or not n2:
        return None, False
    for r in results:
        h, a = normalize(r.get("home", "")), normalize(r.get("away", ""))
        if not h or not a:
            continue
        if (n1 in h or h in n1) and (n2 in a or a in n2):
            return r, False
        if (n2 in h or h in n2) and (n1 in a or a in n1):
            return r, True
    return None, False

def fetch_opendota(client: httpx.Client) -> list:
    """OpenDota: последние про-матчи Dota 2. Бесплатно, без ключа."""
    results = []
    try:
        resp = client.get("https://api.opendota.com/api/proMatches", timeout=30)
        if resp.status_code != 200:
            print(f"OpenDota: HTTP {resp.status_code}")
            return []
        matches = resp.json() or []
        for m in matches:
            radiant = m.get("radiant_name") or ""
            dire = m.get("dire_name") or ""
            if not radiant or not dire:
                continue
            radiant_win = bool(m.get("radiant_win"))
            # Счёт серии не всегда есть, ставим 1-0 / 0-1
            if radiant_win:
                hs, as_ = 1, 0
            else:
                hs, as_ = 0, 1
            results.append({
                "home": radiant,
                "away": dire,
                "score": f"{hs}-{as_}",
                "home_score": hs,
                "away_score": as_,
                "source": "opendota",
            })
    except Exception as e:
        print(f"OpenDota ошибка: {e}")
    print(f"OpenDota: {len(results)} результатов")
    return results

def fetch_api_football(client: httpx.Client, days: int = 7) -> list:
    if not API_FOOTBALL_KEY:
        print("API_FOOTBALL_KEY не задан")
        return []
    results = []
    headers = {"x-apisports-key": API_FOOTBALL_KEY}
    today = date.today()
    for i in range(min(days, 3)):
        d = (today - timedelta(days=i)).isoformat()
        try:
            resp = client.get(
                "https://v3.football.api-sports.io/fixtures",
                params={"date": d, "status": "FT"},
                headers=headers,
                timeout=30,
            )
            if resp.status_code != 200:
                continue
            data = resp.json()
            if data.get("errors"):
                continue
            for item in data.get("response", []):
                teams = item.get("teams", {})
                goals = item.get("goals", {})
                home = teams.get("home", {}).get("name", "")
                away = teams.get("away", {}).get("name", "")
                hs, as_ = goals.get("home"), goals.get("away")
                if home and away and hs is not None and as_ is not None:
                    results.append({
                        "home": home, "away": away,
                        "score": f"{hs}-{as_}",
                        "home_score": int(hs), "away_score": int(as_),
                        "source": "api-football",
                    })
        except Exception:
            pass
    print(f"API-Football: {len(results)} результатов")
    return results

def fetch_pandascore(client: httpx.Client, game: str, pages: int = 2) -> list:
    if not PANDASCORE_KEY:
        return []
    results = []
    endpoint = f"https://api.pandascore.co/{game}/matches/past"
    for page in range(1, pages + 1):
        try:
            resp = client.get(
                endpoint,
                params={"token": PANDASCORE_KEY, "per_page": 100, "page": page, "sort": "-begin_at"},
                timeout=30,
            )
            if resp.status_code != 200:
                break
            matches = resp.json() or []
            if not matches:
                break
            for m in matches:
                opponents = m.get("opponents") or []
                if len(opponents) < 2:
                    continue
                home = (opponents[0].get("opponent") or {}).get("name") or ""
                away = (opponents[1].get("opponent") or {}).get("name") or ""
                if not home or not away:
                    continue
                results_data = m.get("results") or []
                if len(results_data) >= 2:
                    hs = int(results_data[0].get("score") or 0)
                    as_ = int(results_data[1].get("score") or 0)
                else:
                    winner = m.get("winner") or {}
                    winner_id = winner.get("id")
                    t1_id = (opponents[0].get("opponent") or {}).get("id")
                    hs = 1 if winner_id == t1_id else 0
                    as_ = 0 if winner_id == t1_id else 1
                results.append({
                    "home": home, "away": away,
                    "score": f"{hs}-{as_}",
                    "home_score": hs, "away_score": as_,
                    "source": f"pandascore-{game}",
                })
        except Exception:
            break
    print(f"PandaScore {game}: {len(results)} результатов")
    return results

def fetch_espn_results(client: httpx.Client, sport: str, league: str, days: int = 7) -> list:
    results = []
    today = date.today()
    for i in range(days):
        d = (today - timedelta(days=i)).strftime("%Y%m%d")
        url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard"
        try:
            resp = client.get(url, params={"dates": d}, timeout=30)
            if resp.status_code != 200:
                continue
            data = resp.json()
            for event in data.get("events", []):
                status = event.get("status", {}).get("type", {}).get("state", "")
                if status != "post":
                    continue
                competitions = event.get("competitions") or []
                if not competitions:
                    continue
                comp = competitions[0]
                competitors = comp.get("competitors") or []
                if len(competitors) < 2:
                    continue
                home = away = None
                hs = as_ = None
                for c in competitors:
                    team = c.get("team", {}).get("displayName") or c.get("team", {}).get("name") or ""
                    score = c.get("score")
                    if c.get("homeAway") == "home":
                        home = team
                        hs = int(score) if score is not None else None
                    else:
                        away = team
                        as_ = int(score) if score is not None else None
                if home and away and hs is not None and as_ is not None:
                    results.append({
                        "home": home, "away": away,
                        "score": f"{hs}-{as_}",
                        "home_score": hs, "away_score": as_,
                        "source": f"espn-{league}",
                    })
        except Exception:
            pass
    print(f"ESPN {league}: {len(results)} результатов")
    return results

def main():
    print(f"WP URL: {wp_url}")
    results = []

    with httpx.Client(timeout=60) as client:
        results.extend(fetch_api_football(client, days=3))
        results.extend(fetch_opendota(client))
        results.extend(fetch_pandascore(client, "csgo", pages=2))
        results.extend(fetch_espn_results(client, "basketball", "nba", days=7))
        results.extend(fetch_espn_results(client, "hockey", "nhl", days=7))

    print(f"Всего результатов для сверки: {len(results)}")

    with httpx.Client(timeout=60) as client:
        try:
            resp = client.get(
                f"{wp_url}/wp-json/wp/v2/prediction",
                params={"per_page": 100, "status": "publish"},
                auth=auth,
            )
            posts = resp.json()
        except Exception as e:
            print(f"Ошибка подключения к WP: {e}")
            return

        settled = 0
        skipped = 0
        not_found = 0
        for post in posts:
            acf = post.get("acf") or {}
            status = (acf.get("prediction_status") or "").lower()
            if status in ("won", "lost"):
                skipped += 1
                continue

            dt = acf.get("match_datetime") or ""
            if not is_finished(dt):
                continue

            team1 = acf.get("pr_team1") or ""
            team2 = acf.get("pr_team2") or ""
            bet = acf.get("bet_type") or ""
            sport = (acf.get("sport") or "").lower()

            match, swapped = find_match(results, team1, team2)
            if not match:
                not_found += 1
                if "cs2" in sport or "dota" in sport:
                    print(f"Не найден: {team1} — {team2} ({sport})")
                continue

            if swapped:
                h_score, a_score = match["away_score"], match["home_score"]
            else:
                h_score, a_score = match["home_score"], match["away_score"]

            result = evaluate(bet, h_score, a_score, team1, team2)
            if not result:
                continue

            try:
                update = client.post(
                    f"{wp_url}/wp-json/wp/v2/prediction/{post['id']}",
                    auth=auth,
                    json={"acf": {"prediction_status": result, "final_score": match["score"]}},
                )
                if update.status_code == 200:
                    settled += 1
                    title = post.get("title", {}).get("rendered", "")[:50]
                    print(f"Рассчитан: {title} → {result} ({match['score']})")
            except Exception as e:
                print(f"Ошибка обновления: {e}")

        print(f"\nИтого рассчитано: {settled} | Уже было: {skipped} | Не найдено: {not_found}")

if __name__ == "__main__":
    main()
