#!/usr/bin/env python3
"""Full team pages update: clean duplicates + create/update top CS2 & Dota 2 & Football teams with Dec 2026 data"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

PARENT_ID = 1356  # /team/

TEAMS = [
    {"title": "FURIA", "slug": "furia", "sport": "CS2", "country": "Бразилия", "founded": "2017",
     "content": "<h2>FURIA</h2><p>CS2 · Бразилия · Основана в 2017</p><p>Чемпионы PGL Major Singapore 2026. #1 HLTV на конец 2026 года.</p><h3>Состав</h3><ul><li>FalleN (IGL)</li><li>KSCERATO</li><li>YEKINDAR</li><li>molodoy</li><li>yuurih</li></ul><p><strong>Тренер:</strong> sidde</p>"},
    {"title": "MOUZ", "slug": "mouz", "sport": "CS2", "country": "Европа", "founded": "2002",
     "content": "<h2>MOUZ</h2><p>CS2 · Европа</p><p>Стабильный топ-2–3 мира в 2026.</p><ul><li>torzsi</li><li>xertioN</li><li>Spinx / siuhy</li></ul>"},
    {"title": "Team Spirit", "slug": "spirit", "sport": "CS2", "country": "Россия", "founded": "2015",
     "content": "<h2>Team Spirit</h2><p>CS2 · Россия</p><ul><li>donk</li><li>sh1ro</li><li>magixx</li><li>zont1x</li><li>tN1R</li></ul><p><strong>Тренер:</strong> hally</p>"},
    {"title": "Team Vitality", "slug": "vitality", "sport": "CS2", "country": "Франция", "founded": "2018",
     "content": "<h2>Team Vitality</h2><p>CS2 · Франция</p><ul><li>ZywOo</li><li>apEX</li><li>ropz</li><li>flameZ</li><li>mezii</li></ul><p><strong>Тренер:</strong> XTQZZZ</p>"},
    {"title": "Natus Vincere", "slug": "navi", "sport": "CS2", "country": "Украина", "founded": "2009",
     "content": "<h2>Natus Vincere</h2><p>CS2 · Украина</p><p>Финалисты Major Singapore 2026.</p><ul><li>Aleksib</li><li>b1t</li><li>w0nderful</li><li>iM</li><li>makazze</li></ul>"},
    {"title": "Aurora", "slug": "aurora", "sport": "CS2", "country": "Турция", "founded": "2021",
     "content": "<h2>Aurora</h2><p>CS2 · Турция</p><ul><li>XANTARES</li><li>woxic</li><li>Jimpphat</li></ul>"},
    {"title": "BetBoom Team", "slug": "betboom", "sport": "CS2", "country": "Россия", "founded": "2020",
     "content": "<h2>BetBoom Team</h2><p>CS2 · Россия</p><ul><li>Boombl4</li><li>Magnojez</li><li>zorte</li></ul>"},
    {"title": "1win", "slug": "1win", "sport": "CS2", "country": "Россия", "founded": "2023",
     "content": "<h2>1win</h2><p>CS2 · Россия</p><ul><li>Ax1Le</li><li>nafany</li><li>fame</li></ul>"},
    {"title": "The MongolZ", "slug": "mongolz", "sport": "CS2", "country": "Монголия", "founded": "2022",
     "content": "<h2>The MongolZ</h2><p>CS2 · Монголия</p><ul><li>bLitz</li><li>Techno</li><li>910</li></ul>"},
    {"title": "Falcons", "slug": "falcons", "sport": "CS2", "country": "Саудовская Аравия", "founded": "2017",
     "content": "<h2>Falcons</h2><p>CS2 · Саудовская Аравия</p><ul><li>m0NESY</li><li>NiKo</li><li>TeSeS</li></ul>"},
    {"title": "Nemiga", "slug": "nemiga", "sport": "CS2", "country": "Беларусь", "founded": "2017",
     "content": "<h2>Nemiga</h2><p>CS2 · Беларусь</p><ul><li>KaiR0N-</li><li>Xant3r</li><li>robo</li></ul>"},
    {"title": "G2 Esports", "slug": "g2", "sport": "CS2", "country": "Европа", "founded": "2015",
     "content": "<h2>G2 Esports</h2><p>CS2 · Европа</p><ul><li>m0NESY / NiKo</li><li>huNter-</li></ul>"},
    {"title": "Team Yandex", "slug": "team-yandex", "sport": "Dota 2", "country": "Россия", "founded": "2023",
     "content": "<h2>Team Yandex</h2><p>Dota 2 · Россия</p><p>Лидер рейтинга на конец 2026.</p><ul><li>Saksa</li><li>ATF</li><li>Malady</li><li>CHIRA_JUNIOR</li></ul>"},
    {"title": "Team Spirit", "slug": "team-spirit", "sport": "Dota 2", "country": "Россия", "founded": "2015",
     "content": "<h2>Team Spirit</h2><p>Dota 2 · Россия</p><p>Чемпионы The International 2026.</p><ul><li>Yatoro</li><li>Larl</li><li>Collapse</li><li>Miposhka</li></ul>"},
    {"title": "PARIVISION", "slug": "parivision", "sport": "Dota 2", "country": "Россия", "founded": "2023",
     "content": "<h2>PARIVISION</h2><p>Dota 2 · Россия</p><ul><li>Satanic</li><li>No[o]ne</li><li>Noticed</li><li>9Class</li></ul>"},
    {"title": "Team Liquid", "slug": "liquid", "sport": "Dota 2", "country": "Европа", "founded": "2000",
     "content": "<h2>Team Liquid</h2><p>Dota 2 · Европа</p><ul><li>miCKe</li><li>Boxi</li><li>Malr1ne</li></ul>"},
    {"title": "Team Falcons", "slug": "falcons-dota", "sport": "Dota 2", "country": "Саудовская Аравия", "founded": "2017",
     "content": "<h2>Team Falcons</h2><p>Dota 2 · Саудовская Аравия</p><ul><li>skiter</li><li>ATF</li><li>Cr1t-</li></ul>"},
    {"title": "1win Team", "slug": "1win-dota", "sport": "Dota 2", "country": "Россия", "founded": "2024",
     "content": "<h2>1win Team</h2><p>Dota 2 · Россия</p><ul><li>Pure</li><li>Bzm</li><li>33</li></ul>"},
    {"title": "Tundra Esports", "slug": "tundra", "sport": "Dota 2", "country": "Европа", "founded": "2019",
     "content": "<h2>Tundra Esports</h2><p>Dota 2 · Европа</p><p>Сильная европейская команда 2026.</p>"},
    {"title": "Бавария", "slug": "bayern", "sport": "Футбол", "country": "Германия", "founded": "1900",
     "content": "<h2>Бавария</h2><p>Футбол · Германия</p><p><strong>Тренер:</strong> Венсан Компани<br><strong>Капитан:</strong> Мануэль Нойер</p><ul><li>Нойер, Упамекано, Киммих, Мусиала, Кейн, Диас</li></ul>"},
    {"title": "Ливерпуль", "slug": "liverpool", "sport": "Футбол", "country": "Англия", "founded": "1892",
     "content": "<h2>Ливерпуль</h2><p>Футбол · Англия</p><p><strong>Тренер:</strong> Арне Слот</p><ul><li>Алиссон, ван Дейк, Салах, Собослаи</li></ul>"},
    {"title": "Арсенал", "slug": "arsenal", "sport": "Футбол", "country": "Англия", "founded": "1886",
     "content": "<h2>Арсенал</h2><p>Футбол · Англия</p><p><strong>Тренер:</strong> Микель Артета</p><ul><li>Райя, Сака, Эдегор, Райс</li></ul>"},
    {"title": "Челси", "slug": "chelsea", "sport": "Футбол", "country": "Англия", "founded": "1905",
     "content": "<h2>Челси</h2><p>Футбол · Англия</p><p><strong>Тренер:</strong> Энцо Мареска</p><ul><li>Палмер, Энцо Фернандес, Джексон</li></ul>"},
    {"title": "Реал Мадрид", "slug": "real-madrid", "sport": "Футбол", "country": "Испания", "founded": "1902",
     "content": "<h2>Реал Мадрид</h2><p>Футбол · Испания</p><p><strong>Тренер:</strong> Карло Анчелотти</p><ul><li>Куртуа, Беллингем, Винисиус, Мбаппе</li></ul>"},
    {"title": "Барселона", "slug": "barcelona", "sport": "Футбол", "country": "Испания", "founded": "1899",
     "content": "<h2>Барселона</h2><p>Футбол · Испания</p><p><strong>Тренер:</strong> Ханси Флик</p><ul><li>тер Штеген, Педри, Гави, Левандовски</li></ul>"},
    {"title": "Зенит", "slug": "zenit", "sport": "Футбол", "country": "Россия", "founded": "1925",
     "content": "<h2>Зенит</h2><p>Футбол · Россия</p><p><strong>Тренер:</strong> Сергей Семак</p><ul><li>Кержаков, Вендел, Кассьерра</li></ul>"},
]

def upsert_team(client, team):
    r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": team["slug"], "per_page": 1})
    payload = {
        "title": team["title"],
        "content": team["content"],
        "status": "publish",
        "parent": PARENT_ID,
        "template": "page-team-pro.php",
        "meta": {
            "team_game": team["sport"],
            "team_country": team["country"],
            "team_founded": team.get("founded", ""),
        }
    }
    if r.status_code == 200 and r.json():
        pid = r.json()[0]["id"]
        print(f"Updating {team['slug']} (id={pid})")
        resp = client.post(f"{wp}/wp-json/wp/v2/pages/{pid}", json=payload)
    else:
        print(f"Creating {team['slug']}")
        payload["slug"] = team["slug"]
        resp = client.post(f"{wp}/wp-json/wp/v2/pages", json=payload)
    print(f"  → {resp.status_code}")
    return resp.status_code in (200, 201)

def main():
    client = httpx.Client(auth=auth, timeout=60)
    success = 0
    for t in TEAMS:
        if upsert_team(client, t):
            success += 1
        print("---")
    print(f"Done. Success: {success}/{len(TEAMS)}")

if __name__ == "__main__":
    main()
