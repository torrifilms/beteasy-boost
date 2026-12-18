#!/usr/bin/env python3
"""Add more team pages via WordPress REST API"""
import os
import httpx

wp = os.environ.get("WP_BASE_URL", "https://beteasy.ru").rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp
auth = (os.environ.get("WP_USERNAME", ""), os.environ.get("WP_APP_PASSWORD", ""))

NEW_TEAMS = [
    {
        "title": "Бавария",
        "slug": "bayern",
        "content": """<h2>Бавария</h2>
<p>Футбол · Германия · Основана в 1900</p>
<p><strong>Тренер:</strong> Венсан Компани<br>
<strong>Капитан:</strong> Мануэль Нойер<br>
<strong>Стадион:</strong> Allianz Arena</p>
<h3>Основной состав 2026/27</h3>
<ul>
<li><strong>Вратари:</strong> Мануэль Нойер, Йонас Урбиг, Свен Ульрайх</li>
<li><strong>Защитники:</strong> Дайо Упамекано, Джонатан Та, Ким Мин-чжэ, Хироки Ито, Альфонсо Дэвис, Натаниэль Браун</li>
<li><strong>Полузащитники:</strong> Йозуа Киммих, Александр Павлович, Том Бишоф, Джамал Мусиала, Майкл Олисе</li>
<li><strong>Нападающие:</strong> Гарри Кейн, Луис Диас, Серж Гнабри</li>
</ul>
<h3>FAQ</h3>
<p><strong>Кто тренер Баварии в 2026?</strong><br>Венсан Компани.</p>
<p><strong>Кто капитан?</strong><br>Мануэль Нойер.</p>"""
    },
    {
        "title": "Ливерпуль",
        "slug": "liverpool",
        "content": """<h2>Ливерпуль</h2>
<p>Футбол · Англия · Основан в 1892</p>
<p><strong>Тренер:</strong> Арне Слот<br>
<strong>Стадион:</strong> Anfield</p>
<h3>Ключевой состав 2026/27</h3>
<ul>
<li>Алиссон Бекер (вратарь)</li>
<li>Вирджил ван Дейк (капитан)</li>
<li>Мохамед Салах</li>
<li>Доминик Собослаи</li>
<li>Луис Диас / Коди Гакпо</li>
</ul>"""
    },
    {
        "title": "Арсенал",
        "slug": "arsenal",
        "content": """<h2>Арсенал</h2>
<p>Футбол · Англия · Основан в 1886</p>
<p><strong>Тренер:</strong> Микель Артета<br>
<strong>Стадион:</strong> Emirates Stadium</p>
<h3>Ключевой состав 2026/27</h3>
<ul>
<li>Давид Райя (вратарь)</li>
<li>Букайо Сака</li>
<li>Мартин Эдегор (капитан)</li>
<li>Деклан Райс</li>
<li>Габриэл Жезус / Кай Хаверц</li>
</ul>"""
    },
    {
        "title": "Челси",
        "slug": "chelsea",
        "content": """<h2>Челси</h2>
<p>Футбол · Англия · Основан в 1905</p>
<p><strong>Тренер:</strong> Энцо Мареска<br>
<strong>Стадион:</strong> Stamford Bridge</p>
<h3>Ключевой состав 2026/27</h3>
<ul>
<li>Роберт Санчес / Филип Йоргенсен</li>
<li>Риис Джеймс</li>
<li>Коул Палмер</li>
<li>Энцо Фернандес</li>
<li>Николя Джексон</li>
</ul>"""
    },
]

def create_or_update(team):
    client = httpx.Client(auth=auth, timeout=30)
    r = client.get(f"{wp}/wp-json/wp/v2/pages", params={"slug": team["slug"]})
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
    print(resp.status_code, resp.text[:300] if resp.text else "")
    return resp.status_code in (200, 201)

if __name__ == "__main__":
    for t in NEW_TEAMS:
        create_or_update(t)
        print("---")
