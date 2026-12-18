#!/usr/bin/env python3
"""Create/update popular CS2 and Dota 2 team pages (Dec 2026 rankings)"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

TEAMS = [
    {"title": "Бавария", "slug": "bayern", "content": "<h2>Бавария</h2><p>Футбол · Германия</p><p><strong>Тренер:</strong> Венсан Компани<br><strong>Капитан:</strong> Мануэль Нойер</p><h3>Состав 2026/27</h3><ul><li>Вратари: Нойер, Урбиг</li><li>Защита: Упамекано, Та, Ким, Дэвис</li><li>Полузащита: Киммих, Мусиала, Олисе</li><li>Атака: Кейн, Диас</li></ul>"},
    {"title": "Ливерпуль", "slug": "liverpool", "content": "<h2>Ливерпуль</h2><p>Футбол · Англия</p><p><strong>Тренер:</strong> Арне Слот</p><ul><li>Алиссон</li><li>ван Дейк</li><li>Салах</li><li>Собослаи</li></ul>"},
    {"title": "Арсенал", "slug": "arsenal", "content": "<h2>Арсенал</h2><p>Футбол · Англия</p><p><strong>Тренер:</strong> Микель Артета</p><ul><li>Райя</li><li>Сака</li><li>Эдегор</li><li>Райс</li></ul>"},
    {"title": "Челси", "slug": "chelsea", "content": "<h2>Челси</h2><p>Футбол · Англия</p><p><strong>Тренер:</strong> Энцо Мареска</p><ul><li>Палмер</li><li>Энцо Фернандес</li><li>Джексон</li></ul>"},
    {"title": "FURIA", "slug": "furia", "content": "<h2>FURIA</h2><p>CS2 · Бразилия</p><p>Чемпионы PGL Major Singapore 2026. #1 HLTV на конец 2026.</p><h3>Состав</h3><ul><li>FalleN (IGL)</li><li>KSCERATO</li><li>YEKINDAR</li><li>molodoy</li><li>yuurih</li></ul>"},
    {"title": "MOUZ", "slug": "mouz", "content": "<h2>MOUZ</h2><p>CS2 · Европа</p><p>Стабильный топ-2–3 мира.</p><ul><li>torzsi</li><li>xertioN</li><li>siuhy / Spinx</li></ul>"},
    {"title": "Team Spirit", "slug": "spirit", "content": "<h2>Team Spirit</h2><p>CS2 · Россия</p><ul><li>donk</li><li>sh1ro</li><li>magixx</li><li>zont1x</li><li>tN1R</li></ul>"},
    {"title": "Team Vitality", "slug": "vitality", "content": "<h2>Team Vitality</h2><p>CS2 · Франция</p><ul><li>ZywOo</li><li>apEX</li><li>ropz</li><li>flameZ</li><li>mezii</li></ul>"},
    {"title": "Natus Vincere", "slug": "navi", "content": "<h2>Natus Vincere</h2><p>CS2 · Украина</p><p>Финалисты Major Singapore 2026.</p><ul><li>Aleksib</li><li>b1t</li><li>w0nderful</li><li>iM</li><li>makazze</li></ul>"},
    {"title": "Aurora", "slug": "aurora", "content": "<h2>Aurora</h2><p>CS2 · Турция</p><ul><li>XANTARES</li><li>woxic</li><li>Jimpphat</li></ul>"},
    {"title": "BetBoom Team", "slug": "betboom", "content": "<h2>BetBoom Team</h2><p>CS2 · Россия</p><ul><li>Boombl4</li><li>Magnojez</li><li>zorte</li></ul>"},
    {"title": "1win", "slug": "1win", "content": "<h2>1win</h2><p>CS2 · Россия</p><ul><li>Ax1Le</li><li>nafany</li><li>fame</li></ul>"},
    {"title": "The MongolZ", "slug": "mongolz", "content": "<h2>The MongolZ</h2><p>CS2 · Монголия</p><ul><li>bLitz</li><li>Techno</li><li>910</li></ul>"},
    {"title": "Falcons", "slug": "falcons", "content": "<h2>Falcons</h2><p>CS2 · Саудовская Аравия</p><ul><li>m0NESY</li><li>NiKo</li><li>TeSeS</li></ul>"},
    {"title": "Nemiga", "slug": "nemiga", "content": "<h2>Nemiga</h2><p>CS2 · Беларусь</p><ul><li>KaiR0N-</li><li>Xant3r</li><li>robo</li></ul>"},
    {"title": "PARIVISION CS2", "slug": "parivision-cs", "content": "<h2>PARIVISION</h2><p>CS2 · Россия</p><ul><li>Jame</li><li>FL1T</li><li>HObbit</li></ul>"},
    {"title": "Team Yandex", "slug": "team-yandex", "content": "<h2>Team Yandex</h2><p>Dota 2 · Россия</p><p>Лидер рейтинга на конец 2026.</p><ul><li>Saksa</li><li>ATF</li><li>Malady</li><li>CHIRA_JUNIOR</li></ul>"},
    {"title": "Team Spirit Dota", "slug": "team-spirit-dota", "content": "<h2>Team Spirit</h2><p>Dota 2 · Россия</p><p>Чемпионы The International 2026.</p><ul><li>Yatoro</li><li>Larl</li><li>Collapse / Batyuk</li><li>Miposhka</li></ul>"},
    {"title": "PARIVISION Dota", "slug": "parivision-dota", "content": "<h2>PARIVISION</h2><p>Dota 2 · Россия</p><ul><li>Satanic</li><li>No[o]ne</li><li>Noticed</li><li>9Class</li></ul>"},
    {"title": "Team Liquid Dota", "slug": "liquid-dota", "content": "<h2>Team Liquid</h2><p>Dota 2 · Европа</p><ul><li>miCKe</li><li>Boxi</li><li>Malr1ne</li></ul>"},
    {"title": "Team Falcons Dota", "slug": "falcons-dota", "content": "<h2>Team Falcons</h2><p>Dota 2 · Саудовская Аравия</p><ul><li>skiter</li><li>ATF</li><li>Cr1t-</li></ul>"},
    {"title": "1win Team Dota", "slug": "1win-dota", "content": "<h2>1win Team</h2><p>Dota 2 · Россия</p><ul><li>Pure</li><li>Bzm</li><li>33</li></ul>"},
    {"title": "Aurora Dota", "slug": "aurora-dota", "content": "<h2>Aurora</h2><p>Dota 2 · Европа</p><ul><li>skiter</li><li>Mira</li></ul>"},
    {"title": "Tundra Esports", "slug": "tundra", "content": "<h2>Tundra Esports</h2><p>Dota 2 · Европа</p><p>Сильная европейская команда 2026.</p>"},
]

def create_or_update(team):
    client = httpx.Client(auth=auth, timeout=40)
    r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": team["slug"], "per_page": 1})
    if r.status_code == 200 and r.json():
        page_id = r.json()[0]["id"]
        print(f"Updating {team['slug']} (id={page_id})")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{page_id}", json={
            "title": team["title"],
            "content": team["content"],
            "status": "publish"
        })
    else:
        print(f"Creating {team['slug']}")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages", json={
            "title": team["title"],
            "slug": team["slug"],
            "content": team["content"],
            "status": "publish"
        })
    print(f"  → {resp.status_code}")
    if resp.status_code not in (200, 201):
        print(resp.text[:300])
    return resp.status_code in (200, 201)

if __name__ == "__main__":
    print(f"Using WP: {wp}")
    success = 0
    for t in TEAMS:
        if create_or_update(t):
            success += 1
        print("---")
    print(f"Done. Success: {success}/{len(TEAMS)}")
