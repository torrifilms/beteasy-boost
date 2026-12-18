#!/usr/bin/env python3
"""Расчёт прогнозов (все страницы, окно 90 дней):
- Футбол: ESPN Soccer
- Dota 2: OpenDota
- CS2: Cito API
- НХЛ / НБА: ESPN
"""

import os, httpx, re, sys
from datetime import datetime, timedelta, date
from zoneinfo import ZoneInfo

MSK = ZoneInfo("Europe/Moscow")
wp_url = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp_url.startswith("http"):
    wp_url = "https://" + wp_url
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

CITO_KEY = os.environ.get("CITO_API_KEY", "pk_demo_cito_live_a06c129e0a9ce1c39c3035bd187541c4")

TEAM_ALIASES = {
    "нави": "navi", "виталити": "vitality", "спирит": "spirit",
    "тимспирит": "teamspirit", "фазе": "faze", "ликвид": "liquid",
    "моуз": "mouz", "биг": "big", "нип": "nip",
    "ланс": "lens", "гавр": "lehavre", "монако": "monaco", "анже": "angers",
    "наполи": "napoli", "лечче": "lecce", "айнтрахт": "eintracht",
    "вердер": "werder", "вильярреал": "villarreal", "реалсосьедад": "realsociedad",
    "ноттингем": "nottingham", "форест": "forest", "брайтон": "brighton",
    "лилль": "lille", "осер": "auxerre", "манчестерюнайтед": "manchesterunited",
    "ковентри": "coventry", "лидс": "leeds", "ипсвич": "ipswich",
    "астонвилла": "astonvilla", "кристалпэлас": "crystalpalace",
    "борнмут": "bournemouth", "халл": "hull", "фрайбург": "freiburg",
    "хоффенхайм": "hoffenheim", "лейпциг": "leipzig", "майнц": "mainz",
    "аугсбург": "augsburg", "кёльн": "cologne", "байер": "bayer",
    "боруссия": "borussia", "унион": "union", "гамбург": "hamburg",
    "монца": "monza", "комо": "como", "челси": "chelsea",
    "ливерпуль": "liverpool", "алавес": "alaves", "эспаньол": "espanyol",
    "тулуза": "toulouse", "псж": "psg", "болонья": "bologna",
    "рома": "roma", "бавария": "bayern", "падерборн": "paderborn",
    "барселона": "barcelona", "реал": "realmadrid", "зенит": "zenit",
    "спартак": "spartak", "цска": "cska", "локомотив": "lokomotiv",
    "дортмунд": "dortmund", "арсенал": "arsenal", "ювентус": "juventus",
    "интер": "inter", "милан": "milan", "атлетико": "atletico",
    "севилья": "sevilla", "бетис": "betis", "валенсия": "valencia",
    "марсель": "marseille", "ницца": "nice", "парма": "parma",
    "хетафе": "getafe", "удинезе": "udinese", "эльверсберг": "elversberg",
    "штутгарт": "stuttgart", "тоттенхэм": "tottenham", "ренн": "rennes",
    "брест": "brest", "атлетик": "athletic", "шальке": "schalke",
    "труа": "troyes", "лион": "lyon", "лацио": "lazio",
    "аталанта": "atalanta", "ньюкасл": "newcastle", "сандерленд": "sunderland",
    "эвертон": "everton", "фулхэм": "fulham", "осасуна": "osasuna",
    "эльче": "elche", "дженоа": "genoa", "торино": "torino",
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
        if (n1 in h or h in n1 or n1[:5] in h) and (n2 in a or a in n2 or n2[:5] in a):
            return r, False
        if (n2 in h or h in n2 or n2[:5] in h) and (n1 in a or a in n1 or n1[:5] in a):
            return r, True
    return None, False

def fetch_espn_soccer(client: httpx.Client, days: int = 90) -> list:
    leagues = ["eng.1", "esp.1", "ger.1", "ita.1", "uefa.champions", "rus.1", "fra.1"]
    results = []
    today = date.today()
    for league in leagues:
        for i in range(days):
            d = (today - timedelta(days=i)).strftime("%Y%m%d")
            url = f"https://site.api.espn.com/apis/site/v2/sports/soccer/{league}/scoreboard"
            try:
                resp = client.get(url, params={"dates": d}, timeout=20)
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
    print(f"ESPN Soccer: {len(results)} результатов")
    return results

def fetch_cito_cs2(client: httpx.Client) -> list:
    results = []
    try:
        resp = client.get(
            "https://api.citoapi.com/api/v1/cs2/matches/recent",
            params={"limit": 50},
            headers={"x-api-key": CITO_KEY},
            timeout=30,
        )
        if resp.status_code != 200:
            return []
        data = resp.json()
        if not data.get("success"):
            return []
        for m in data.get("data") or []:
            t1 = m.get("team1Name") or ""
            t2 = m.get("team2Name") or ""
            s1 = m.get("team1Score")
            s2 = m.get("team2Score")
            if not t1 or not t2 or s1 is None or s2 is None:
                continue
            results.append({
                "home": t1, "away": t2,
                "score": f"{s1}-{s2}",
                "home_score": int(s1), "away_score": int(s2),
                "source": "cito",
            })
    except Exception:
        pass
    print(f"Cito CS2: {len(results)} результатов")
    return results

def fetch_opendota(client: httpx.Client) -> list:
    results = []
    try:
        resp = client.get("https://api.opendota.com/api/proMatches", timeout=30)
        if resp.status_code != 200:
            return []
        for m in resp.json() or []:
            radiant = m.get("radiant_name") or ""
            dire = m.get("dire_name") or ""
            if not radiant or not dire:
                continue
            radiant_win = bool(m.get("radiant_win"))
            hs, as_ = (1, 0) if radiant_win else (0, 1)
            results.append({
                "home": radiant, "away": dire,
                "score": f"{hs}-{as_}",
                "home_score": hs, "away_score": as_,
                "source": "opendota",
            })
    except Exception:
        pass
    print(f"OpenDota: {len(results)} результатов")
    return results

def fetch_espn_results(client: httpx.Client, sport: str, league: str, days: int = 90) -> list:
    results = []
    today = date.today()
    for i in range(days):
        d = (today - timedelta(days=i)).strftime("%Y%m%d")
        url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard"
        try:
            resp = client.get(url, params={"dates": d}, timeout=20)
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

def fetch_all_predictions(client: httpx.Client):
    """Загружает все опубликованные прогнозы с пагинацией."""
    all_posts = []
    page = 1
    while True:
        try:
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
            all_posts.extend(posts)
            print(f"Загружено страница {page}: {len(posts)} прогнозов")
            if len(posts) < 100:
                break
            page += 1
        except Exception as e:
            print(f"Ошибка загрузки страницы {page}: {e}")
            break
    return all_posts

def main():
    print(f"WP URL: {wp_url}")
    results = []

    with httpx.Client(timeout=120) as client:
        results.extend(fetch_espn_soccer(client, days=90))
        results.extend(fetch_opendota(client))
        results.extend(fetch_cito_cs2(client))
        results.extend(fetch_espn_results(client, "basketball", "nba", days=90))
        results.extend(fetch_espn_results(client, "hockey", "nhl", days=90))

    print(f"Всего результатов для сверки: {len(results)}")

    with httpx.Client(timeout=60) as client:
        posts = fetch_all_predictions(client)
        print(f"Всего прогнозов для проверки: {len(posts)}")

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
