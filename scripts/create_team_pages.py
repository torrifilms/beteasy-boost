#!/usr/bin/env python3
"""Create beteasy.ru team pages one by one through the WordPress REST API."""
import json
import os
import sys

import httpx

wp = (os.environ.get("WP_BASE_URL") or os.environ.get("WP_URL") or "https://beteasy.ru").strip().rstrip("/")
if not wp.startswith("http"):
    wp = "https://" + wp

pairs = []
if os.environ.get("WP_USERNAME") and os.environ.get("WP_APP_PASSWORD"):
    pairs.append(("WP_USERNAME + WP_APP_PASSWORD", (os.environ["WP_USERNAME"], os.environ["WP_APP_PASSWORD"])))
if os.environ.get("WP_USER") and os.environ.get("WP_APP_PASS"):
    pairs.append(("WP_USER + WP_APP_PASS", (os.environ["WP_USER"], os.environ["WP_APP_PASS"])))

TEMPLATE = "page-team-pro.php"


def roster_html(rows):
    items = "".join(f"<li><strong>{pos}</strong>: {name}</li>" for pos, name in rows)
    return f"<ul>{items}</ul>"


def matches_html(rows):
    body = "".join(
        f"<tr><td>{d}</td><td>{ev}</td><td>{opp}</td><td>{score}</td><td>{res}</td></tr>"
        for d, ev, opp, score, res in rows
    )
    return (
        "<table><thead><tr><th>Дата</th><th>Турнир</th><th>Матч</th><th>Счёт</th><th>Итог</th></tr></thead>"
        f"<tbody>{body}</tbody></table>"
    )


def faq_html(rows):
    return "".join(f"<h3>{q}</h3><p>{a}</p>" for q, a in rows)


BAYERN_ROSTER = [
    ("Вратарь", "Мануэль Нойер (капитан)"),
    ("Вратарь", "Йонас Урбиг"),
    ("Вратарь", "Свен Ульрайх"),
    ("Защитник", "Дайо Упамекано"),
    ("Защитник", "Йонатан Та"),
    ("Защитник", "Ким Мин-чжэ"),
    ("Защитник", "Альфонсо Дэвис"),
    ("Защитник", "Натаниэль Браун"),
    ("Защитник", "Хироки Ито"),
    ("Защитник", "Йосип Станишич"),
    ("Защитник", "Саша Буэй"),
    ("Полузащитник", "Йозуа Киммих (вице-капитан)"),
    ("Полузащитник", "Александар Павлович"),
    ("Полузащитник", "Жамаль Мусиала"),
    ("Полузащитник", "Конрад Лаймер"),
    ("Полузащитник", "Том Бишоф"),
    ("Полузащитник", "Леннарт Карл"),
    ("Полузащитник", "Исмаэль Саибари"),
    ("Нападающий", "Гарри Кейн"),
    ("Нападающий", "Луис Диас"),
    ("Нападающий", "Майкл Олисе"),
    ("Нападающий", "Серж Гнабри"),
]
BAYERN_MATCHES = [
    ("01.12.2026", "Кубок Германии", "Бавария — Герта", "6:1", "Победа"),
    ("04.12.2026", "Бундеслига", "Бавария — Падерборн", "1:0", "Победа"),
    ("08.12.2026", "Лига чемпионов", "Бавария — Славия Прага", "3:5", "Поражение"),
    ("13.12.2026", "Бундеслига", "Хоффенхайм — Бавария", "3:1", "Поражение"),
]

LIV_ROSTER = [
    ("Вратарь", "Алиссон Беккер"),
    ("Защитник", "Вирджил ван Дейк (капитан)"),
    ("Защитник", "Жереми Жаке"),
    ("Защитник", "Милош Керкез"),
    ("Защитник", "Рональд Араухо"),
    ("Защитник", "Жереми Фримпонг"),
    ("Защитник", "Джо Гомес"),
    ("Защитник", "Константинос Цимикас"),
    ("Полузащитник", "Доминик Собослаи"),
    ("Полузащитник", "Алексис Мак Аллистер"),
    ("Полузащитник", "Флориан Вирц"),
    ("Нападающий", "Александр Исак"),
    ("Нападающий", "Брэдли Барколя"),
    ("Нападающий", "Виктор Муньос"),
]
LIV_MATCHES = [
    ("02.12.2026", "Премьер-лига", "Ливерпуль — Сандерленд", "2:1", "Победа"),
    ("05.12.2026", "Премьер-лига", "Челси — Ливерпуль", "3:0", "Поражение"),
    ("12.12.2026", "Премьер-лига", "Ливерпуль — Лидс", "0:0", "Ничья"),
]

ARS_ROSTER = [
    ("Вратарь", "Давид Райя"),
    ("Вратарь", "Кепа Аррисабалага"),
    ("Защитник", "Вильям Салиба"),
    ("Защитник", "Габриэль Магальяйнс"),
    ("Защитник", "Бен Уайт"),
    ("Защитник", "Юрриен Тимбер"),
    ("Защитник", "Риккардо Калафьори"),
    ("Защитник", "Пьеро Инкапье"),
    ("Защитник", "Эзри Конса"),
    ("Защитник", "Майлз Льюис-Скелли"),
    ("Полузащитник", "Мартин Эдегор (капитан)"),
    ("Полузащитник", "Деклан Райс"),
    ("Полузащитник", "Мартин Субименди"),
    ("Полузащитник", "Микель Мерино"),
    ("Полузащитник", "Бруну Гимарайнш"),
    ("Полузащитник", "Эберечи Эзе"),
    ("Нападающий", "Букайо Сака (вице-капитан)"),
    ("Нападающий", "Виктор Дьёкереш"),
    ("Нападающий", "Кай Хаверц"),
    ("Нападающий", "Нони Мадуэке"),
]
ARS_MATCHES = [
    ("02.12.2026", "Премьер-лига", "Брентфорд — Арсенал", "1:1", "Ничья"),
    ("06.12.2026", "Премьер-лига", "Тоттенхэм — Арсенал", "1:1", "Ничья"),
    ("09.12.2026", "Лига чемпионов", "Арсенал — Реал Мадрид", "2:4", "Поражение"),
    ("13.12.2026", "Премьер-лига", "Арсенал — Борнмут", "4:1", "Победа"),
]

CHE_ROSTER = [
    ("Вратарь", "Эмилиано Мартинес"),
    ("Вратарь", "Майк Пендерс"),
    ("Защитник", "Рис Джеймс (капитан)"),
    ("Защитник", "Мало Гюсто"),
    ("Защитник", "Уэсли Фофана"),
    ("Защитник", "Леви Колвилл"),
    ("Защитник", "Максанс Лакруа"),
    ("Защитник", "Жоррель Хато"),
    ("Защитник", "Марко Палестра"),
    ("Полузащитник", "Мойзес Кайседо"),
    ("Полузащитник", "Коул Палмер"),
    ("Полузащитник", "Морган Роджерс"),
    ("Полузащитник", "Валентин Барко"),
    ("Полузащитник", "Джордан Хендерсон"),
]
CHE_MATCHES = [
    ("21.11.2026", "Премьер-лига", "Челси — Лидс", "1:4", "Поражение"),
    ("27.11.2026", "Премьер-лига", "Ноттингем Форест — Челси", "3:2", "Поражение"),
    ("02.12.2026", "Премьер-лига", "Челси — Кристал Пэлас", "2:1", "Победа"),
    ("05.12.2026", "Премьер-лига", "Челси — Ливерпуль", "3:0", "Победа"),
    ("12.12.2026", "Премьер-лига", "Манчестер Сити — Челси", "3:3", "Ничья"),
]

FAL_ROSTER = [
    ("AWPer", "m0NESY (Илья Осипов)"),
    ("IGL", "NiKo (Никола Ковач)"),
    ("Entry", "TeSeS (Рене Мадсен)"),
    ("Запас", "karrigan (выведен из состава 9 декабря 2026)"),
    ("Запас", "kyousuke (выведен из состава 9 декабря 2026)"),
]
FAL_MATCHES = [
    ("14.11.2026", "BLAST Rivals Fall 2026", "FURIA — Falcons", "2:0", "Поражение"),
    ("02.12.2026", "PGL Major Singapore 2026", "Falcons — 100 Thieves", "2:1", "Победа"),
    ("03.12.2026", "PGL Major Singapore 2026", "Falcons — THE ONE", "0:2", "Поражение"),
    ("04.12.2026", "PGL Major Singapore 2026", "Falcons — NIP", "0:2", "Поражение"),
    ("05.12.2026", "PGL Major Singapore 2026", "Aurora — Falcons", "2:1", "Поражение"),
]


def football_content(name, intro, coach, captain, roster, matches, faq):
    return (
        f"<h2>{name}</h2><p>{intro}</p>"
        f"<h2>Тренер и капитан</h2><p>Главный тренер: {coach}. Капитан: {captain}.</p>"
        f"<h2>Состав 2026/27</h2>{roster_html(roster)}"
        f"<h2>Последние результаты</h2>{matches_html(matches)}"
        f"<h2>FAQ</h2>{faq_html(faq)}"
    )


PAGES = [
    {
        "title": "Бавария",
        "slug": "bayern",
        "aliases": ["bayern", "bavariya"],
        "content": football_content(
            "Бавария",
            "«Бавария» из Мюнхена выступает в Бундеслиге и играет домашние матчи на «Альянц Арене». "
            "В сезоне 2026/27 команда выиграла Суперкубок Германии имени Франца Беккенбауэра и участвует в лиге чемпионов.",
            "Венсан Компани",
            "Мануэль Нойер",
            BAYERN_ROSTER,
            BAYERN_MATCHES,
            [
                ("Кто главный тренер «Баварии»?", "Главный тренер «Баварии» в сезоне 2026/27 — Венсан Компани."),
                ("Кто капитан «Баварии»?", "Капитан команды — вратарь Мануэль Нойер, вице-капитан — Йозуа Киммих."),
                ("На каком стадионе играет «Бавария»?", "Домашние матчи команда проводит на «Альянц Арене» в Мюнхене."),
                ("Кто лучший бомбардир «Баварии» в сезоне 2026/27?", "Лучший бомбардир команды во всех турнирах — Майкл Олисе."),
            ],
        ),
        "meta": {
            "team_game": "Футбол",
            "team_country": "Германия",
            "team_founded": "1900",
            "team_coach": "Vincent Kompany",
            "team_roster": [
                {"nick": "Neuer", "name": "Manuel Neuer", "role": "Вратарь", "country": "DE"},
                {"nick": "Urbig", "name": "Jonas Urbig", "role": "Вратарь", "country": "DE"},
                {"nick": "Upamecano", "name": "Dayot Upamecano", "role": "Защитник", "country": "FR"},
                {"nick": "Tah", "name": "Jonathan Tah", "role": "Защитник", "country": "DE"},
                {"nick": "Kim Min-jae", "name": "Kim Min-jae", "role": "Защитник", "country": "KR"},
                {"nick": "Davies", "name": "Alphonso Davies", "role": "Защитник", "country": "CA"},
                {"nick": "Kimmich", "name": "Joshua Kimmich", "role": "Полузащитник", "country": "DE"},
                {"nick": "Pavlović", "name": "Aleksandar Pavlović", "role": "Полузащитник", "country": "DE"},
                {"nick": "Musiala", "name": "Jamal Musiala", "role": "Полузащитник", "country": "DE"},
                {"nick": "Kane", "name": "Harry Kane", "role": "Нападающий", "country": "GB"},
                {"nick": "Díaz", "name": "Luis Díaz", "role": "Нападающий", "country": "CO"},
                {"nick": "Olise", "name": "Michael Olise", "role": "Нападающий", "country": "FR"},
            ],
            "team_matches": [
                {"date": "01.12", "event": "Кубок Германии", "opponent": "Герта", "score": "6-1", "result": "W"},
                {"date": "04.12", "event": "Бундеслига", "opponent": "Падерборн", "score": "1-0", "result": "W"},
                {"date": "08.12", "event": "Лига чемпионов", "opponent": "Славия Прага", "score": "3-5", "result": "L"},
                {"date": "13.12", "event": "Бундеслига", "opponent": "Хоффенхайм", "score": "1-3", "result": "L"},
            ],
        },
    },
    {
        "title": "Ливерпуль",
        "slug": "liverpool",
        "aliases": ["liverpool"],
        "content": football_content(
            "Ливерпуль",
            "«Ливерпуль» выступает в английской Премьер-лиге и играет домашние матчи на стадионе «Энфилд». "
            "Сезон 2026/27 команда проводит под руководством Андони Ираолы.",
            "Андони Ираола",
            "Вирджил ван Дейк",
            LIV_ROSTER,
            LIV_MATCHES,
            [
                ("Кто главный тренер «Ливерпуля»?", "Главный тренер «Ливерпуля» в сезоне 2026/27 — Андони Ираола."),
                ("Кто капитан «Ливерпуля»?", "Капитан команды — Вирджил ван Дейк."),
                ("На каком стадионе играет «Ливерпуль»?", "Домашние матчи команда проводит на «Энфилде»."),
            ],
        ),
        "meta": {
            "team_game": "Футбол",
            "team_country": "Англия",
            "team_founded": "1892",
            "team_coach": "Andoni Iraola",
            "team_roster": [
                {"nick": "Alisson", "name": "Alisson Becker", "role": "Вратарь", "country": "BR"},
                {"nick": "Van Dijk", "name": "Virgil van Dijk", "role": "Защитник", "country": "NL"},
                {"nick": "Kerkez", "name": "Miloš Kerkez", "role": "Защитник", "country": "HU"},
                {"nick": "Szoboszlai", "name": "Dominik Szoboszlai", "role": "Полузащитник", "country": "HU"},
                {"nick": "Mac Allister", "name": "Alexis Mac Allister", "role": "Полузащитник", "country": "AR"},
                {"nick": "Wirtz", "name": "Florian Wirtz", "role": "Полузащитник", "country": "DE"},
                {"nick": "Isak", "name": "Alexander Isak", "role": "Нападающий", "country": "SE"},
                {"nick": "Barcola", "name": "Bradley Barcola", "role": "Нападающий", "country": "FR"},
            ],
            "team_matches": [
                {"date": "02.12", "event": "Премьер-лига", "opponent": "Сандерленд", "score": "2-1", "result": "W"},
                {"date": "05.12", "event": "Премьер-лига", "opponent": "Челси", "score": "0-3", "result": "L"},
                {"date": "12.12", "event": "Премьер-лига", "opponent": "Лидс", "score": "0-0", "result": "D"},
            ],
        },
    },
    {
        "title": "Арсенал",
        "slug": "arsenal",
        "aliases": ["arsenal"],
        "content": football_content(
            "Арсенал",
            "«Арсенал» из Лондона выступает в английской Премьер-лиге и играет домашние матчи на стадионе «Эмирейтс». "
            "Команду тренирует Микель Артета.",
            "Микель Артета",
            "Мартин Эдегор",
            ARS_ROSTER,
            ARS_MATCHES,
            [
                ("Кто главный тренер «Арсенала»?", "Главный тренер «Арсенала» — Микель Артета."),
                ("Кто капитан «Арсенала»?", "Капитан команды — Мартин Эдегор, вице-капитан — Букайо Сака."),
                ("На каком стадионе играет «Арсенал»?", "Домашние матчи команда проводит на стадионе «Эмирейтс» в Лондоне."),
            ],
        ),
        "meta": {
            "team_game": "Футбол",
            "team_country": "Англия",
            "team_founded": "1886",
            "team_coach": "Mikel Arteta",
            "team_roster": [
                {"nick": "Raya", "name": "David Raya", "role": "Вратарь", "country": "ES"},
                {"nick": "Saliba", "name": "William Saliba", "role": "Защитник", "country": "FR"},
                {"nick": "Gabriel", "name": "Gabriel Magalhães", "role": "Защитник", "country": "BR"},
                {"nick": "Timber", "name": "Jurriën Timber", "role": "Защитник", "country": "NL"},
                {"nick": "Ødegaard", "name": "Martin Ødegaard", "role": "Полузащитник", "country": "NO"},
                {"nick": "Rice", "name": "Declan Rice", "role": "Полузащитник", "country": "GB"},
                {"nick": "Saka", "name": "Bukayo Saka", "role": "Нападающий", "country": "GB"},
                {"nick": "Gyökeres", "name": "Viktor Gyökeres", "role": "Нападающий", "country": "SE"},
            ],
            "team_matches": [
                {"date": "02.12", "event": "Премьер-лига", "opponent": "Брентфорд", "score": "1-1", "result": "D"},
                {"date": "06.12", "event": "Премьер-лига", "opponent": "Тоттенхэм", "score": "1-1", "result": "D"},
                {"date": "09.12", "event": "Лига чемпионов", "opponent": "Реал Мадрид", "score": "2-4", "result": "L"},
                {"date": "13.12", "event": "Премьер-лига", "opponent": "Борнмут", "score": "4-1", "result": "W"},
            ],
        },
    },
    {
        "title": "Челси",
        "slug": "chelsea",
        "aliases": ["chelsea"],
        "content": football_content(
            "Челси",
            "«Челси» из Лондона выступает в английской Премьер-лиге и играет домашние матчи на стадионе «Стэмфорд Бридж». "
            "Сезон 2026/27 стал первым для команды под руководством Хаби Алонсо.",
            "Хаби Алонсо",
            "Рис Джеймс",
            CHE_ROSTER,
            CHE_MATCHES,
            [
                ("Кто главный тренер «Челси»?", "Главный тренер «Челси» в сезоне 2026/27 — Хаби Алонсо."),
                ("Кто капитан «Челси»?", "Капитан команды — Рис Джеймс."),
                ("На каком стадионе играет «Челси»?", "Домашние матчи команда проводит на «Стэмфорд Бридж» в Лондоне."),
            ],
        ),
        "meta": {
            "team_game": "Футбол",
            "team_country": "Англия",
            "team_founded": "1905",
            "team_coach": "Xabi Alonso",
            "team_roster": [
                {"nick": "Martínez", "name": "Emiliano Martínez", "role": "Вратарь", "country": "AR"},
                {"nick": "James", "name": "Reece James", "role": "Защитник", "country": "GB"},
                {"nick": "Colwill", "name": "Levi Colwill", "role": "Защитник", "country": "GB"},
                {"nick": "Fofana", "name": "Wesley Fofana", "role": "Защитник", "country": "FR"},
                {"nick": "Caicedo", "name": "Moisés Caicedo", "role": "Полузащитник", "country": "EC"},
                {"nick": "Palmer", "name": "Cole Palmer", "role": "Полузащитник", "country": "GB"},
                {"nick": "Rogers", "name": "Morgan Rogers", "role": "Полузащитник", "country": "GB"},
            ],
            "team_matches": [
                {"date": "21.11", "event": "Премьер-лига", "opponent": "Лидс", "score": "1-4", "result": "L"},
                {"date": "27.11", "event": "Премьер-лига", "opponent": "Ноттингем Форест", "score": "2-3", "result": "L"},
                {"date": "02.12", "event": "Премьер-лига", "opponent": "Кристал Пэлас", "score": "2-1", "result": "W"},
                {"date": "05.12", "event": "Премьер-лига", "opponent": "Ливерпуль", "score": "3-0", "result": "W"},
                {"date": "12.12", "event": "Премьер-лига", "opponent": "Манчестер Сити", "score": "3-3", "result": "D"},
            ],
        },
    },
    {
        "title": "FURIA",
        "slug": "furia",
        "aliases": ["furia", "team-furia"],
        "skip_if_link_contains": ["/team-furia/"],
        "content": "",
        "meta": {},
    },
    {
        "title": "Falcons CS2",
        "slug": "falcons-cs",
        "aliases": ["falcons-cs"],
        "content": (
            "<h2>Falcons (CS2)</h2>"
            "<p>Team Falcons — киберспортивная организация из Саудовской Аравии, основанная в 2017 году. "
            "Её состав по Counter-Strike 2 тренирует zonic.</p>"
            "<h2>Тренер</h2><p>Тренер: zonic.</p>"
            f"<h2>Состав</h2>{roster_html(FAL_ROSTER)}"
            "<p>9 декабря 2026 года karrigan и kyousuke были выведены из активного состава и выставлены на трансфер. "
            "В активном составе остались m0NESY, NiKo и TeSeS.</p>"
            f"<h2>Последние результаты</h2>{matches_html(FAL_MATCHES)}"
            "<h2>FAQ</h2>"
            + faq_html([
                ("Кто тренер Falcons по CS2?", "Тренер состава Falcons по CS2 — zonic."),
                ("Кто играет в активном составе Falcons?", "После изменений 9 декабря 2026 года в активном составе остались m0NESY, NiKo и TeSeS."),
                ("Как Falcons выступили на PGL Major Singapore 2026?", "На третьей стадии мейджора Falcons выиграли у 100 Thieves 2:1, а затем проиграли THE ONE, NIP и Aurora и выбыли из турнира."),
            ])
        ),
        "meta": {
            "team_game": "CS2",
            "team_country": "Саудовская Аравия",
            "team_founded": "2017",
            "team_coach": "zonic",
            "team_roster": [
                {"nick": "m0NESY", "name": "Ilya Osipov", "role": "AWPer", "country": "RU"},
                {"nick": "NiKo", "name": "Nikola Kovač", "role": "IGL", "country": "BA"},
                {"nick": "TeSeS", "name": "René Madsen", "role": "Entry", "country": "DK"},
            ],
            "team_matches": [
                {"date": "14.11", "event": "BLAST Rivals", "opponent": "FURIA", "score": "0-2", "result": "L"},
                {"date": "02.12", "event": "PGL Major", "opponent": "100 Thieves", "score": "2-1", "result": "W"},
                {"date": "03.12", "event": "PGL Major", "opponent": "THE ONE", "score": "0-2", "result": "L"},
                {"date": "04.12", "event": "PGL Major", "opponent": "NIP", "score": "0-2", "result": "L"},
                {"date": "05.12", "event": "PGL Major", "opponent": "Aurora", "score": "1-2", "result": "L"},
            ],
        },
    },
]


def all_pages(client, auth):
    out = []
    page = 1
    while True:
        r = client.get(
            f"{wp}/wp-json/wp/v2/pages",
            params={"per_page": 100, "page": page, "status": "publish,draft,pending,private,future", "context": "edit"},
            auth=auth,
        )
        if r.status_code == 400 and page > 1:
            break
        if r.status_code != 200:
            raise RuntimeError(f"list pages failed: HTTP {r.status_code} {r.text[:300]}")
        data = r.json()
        out.extend(data)
        if len(data) < 100:
            break
        page += 1
    return out


def find_existing(pages, spec):
    hits = []
    for p in pages:
        slug = p.get("slug", "")
        link = p.get("link", "")
        if slug in spec["aliases"]:
            hits.append(p)
            continue
        for frag in spec.get("skip_if_link_contains", []):
            if frag in link:
                hits.append(p)
    return hits


def meta_payload(meta):
    out = {}
    for k, v in meta.items():
        out[k] = json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
    return out


def main():
    if not pairs:
        print("RESULT: no WordPress credentials in environment")
        sys.exit(2)
    with httpx.Client(timeout=60, follow_redirects=True) as client:
        auth = None
        for label, cand in pairs:
            r = client.get(f"{wp}/wp-json/wp/v2/users/me", params={"context": "edit"}, auth=cand)
            print(f"AUTH {label}: HTTP {r.status_code}")
            if r.status_code == 200:
                auth = cand
                print(f"AUTH_OK using {label}")
                break
        if auth is None:
            print("RESULT: authentication failed")
            sys.exit(3)

        print(f"BASE {wp}")
        for spec in PAGES:
            pages = all_pages(client, auth)
            existing = find_existing(pages, spec)
            if existing:
                for p in existing:
                    title = p.get("title", {})
                    title = title.get("raw") or title.get("rendered") if isinstance(title, dict) else title
                    print(f"EXISTS {spec['title']}: id={p.get('id')} slug={p.get('slug')} status={p.get('status')} title={title} link={p.get('link')} template={p.get('template')}")
                print(f"SKIP {spec['title']}: already exists")
                continue
            if spec["slug"] == "furia" and not spec["content"]:
                print("SKIP FURIA: no content prepared because page was expected to exist; not created")
                continue

            body = {
                "title": spec["title"],
                "slug": spec["slug"],
                "status": "publish",
                "content": spec["content"],
                "template": TEMPLATE,
                "meta": meta_payload(spec["meta"]),
            }
            r = client.post(f"{wp}/wp-json/wp/v2/pages", json=body, auth=auth)
            print(f"CREATE {spec['title']}: HTTP {r.status_code}")
            if r.status_code not in (200, 201):
                # retry without meta if meta rejected
                if r.status_code == 400 and "meta" in r.text:
                    body.pop("meta", None)
                    r = client.post(f"{wp}/wp-json/wp/v2/pages", json=body, auth=auth)
                    print(f"CREATE retry without meta {spec['title']}: HTTP {r.status_code}")
            if r.status_code not in (200, 201):
                print(f"FAILED {spec['title']}: {r.text[:500]}")
                print("STOP: previous creation failed")
                break
            created = r.json()
            pid = created["id"]
            check = client.get(f"{wp}/wp-json/wp/v2/pages/{pid}", params={"context": "edit"}, auth=auth)
            if check.status_code == 200:
                c = check.json()
                meta = c.get("meta") or {}
                meta_keys = [k for k in ("team_game", "team_coach", "team_roster", "team_matches") if meta.get(k)]
                content = c.get("content", {})
                raw = content.get("raw", "") if isinstance(content, dict) else ""
                print(
                    f"VERIFIED {spec['title']}: id={pid} slug={c.get('slug')} status={c.get('status')} "
                    f"link={c.get('link')} template={c.get('template')} content_len={len(raw)} meta={meta_keys}"
                )
            else:
                print(f"VERIFY {spec['title']}: HTTP {check.status_code}; created link={created.get('link')}")


if __name__ == "__main__":
    main()
