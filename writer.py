"""Текст прогноза. Исход уже выбран моделью, модель его не меняет."""

from __future__ import annotations

import json
import sys
from typing import Protocol

import httpx

from eb_predictions.matches import PlannedPick
from eb_predictions.names import russian_team_name, russian_names_in_text

DISCLAIMER = (
    "<p><strong>Это мнение модели, не гарантия выигрыша.</strong> "
    "Самый вероятный исход посчитан по открытой линии на момент запуска. "
    "У легального букмекера в России коэффициент может быть другим. 18+.</p>"
)


class TextClient(Protocol):
    def complete(self, prompt: str) -> str: ...


class OpenAIText:
    def __init__(self, api_key: str, base_url: str, model: str, client: httpx.Client) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.client = client

    def complete(self, prompt: str) -> str:
        body: dict = {
            "model": self.model,
            "temperature": 0.5,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Ты профессиональный спортивный аналитик. Пишешь по-русски, конкретно и по делу. "
                        "Не меняешь уже выбранную ставку и коэффициент. Не обещаешь выигрыш. "
                        "Все названия команд пиши только на русском (кроме CS2 и Dota 2, где английский допустим)."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        }
        if "api.x.ai" in self.base_url:
            body["reasoning_effort"] = "low"
        response = self.client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json=body,
            timeout=180,
        )
        response.raise_for_status()
        payload = response.json()
        return str(payload["choices"][0]["message"]["content"])


def fallback_html(pick: PlannedPick) -> str:
    percent = round(pick.probability * 100)
    t1 = russian_team_name(pick.team1)
    t2 = russian_team_name(pick.team2)
    return (
        f"<p>{pick.league}: <strong>{t1}</strong> против <strong>{t2}</strong>, начало {pick.match_datetime} МСК.</p>"
        f"<p>Самый вероятный исход по линии — <strong>{pick.bet_type}</strong> "
        f"за {pick.odds:.2f}. После снятия маржи у этого варианта около {percent}%.</p>"
        f"<p>Шанс первой команды на победу в паре команд — {pick.stake}%. "
        f"Доля банка для такой уверенности — {pick.bank}%.</p>"
        f"{DISCLAIMER}"
    )


def _prompt(picks: list[PlannedPick]) -> str:
    rows = [
        {
            "match_key": pick.match_key,
            "league": pick.league,
            "team1": russian_team_name(pick.team1),
            "team2": russian_team_name(pick.team2),
            "start_msk": pick.match_datetime,
            "bet": pick.bet_type,
            "odds": pick.odds,
            "probability_percent": round(pick.probability * 100),
            "team1_win_percent": pick.stake,
        }
        for pick in picks
    ]
    return (
        "Для каждого матча напиши развёрнутый анализ на 4–6 абзацев в HTML (только теги p, strong, ul, li).\n"
        "Обязательно включи: \u0444орму команд (последние 5 матчей), очные встречи если известны, мотивацию, ключевые игроки/\u043eтсутствия, тактический расклад.\n"
        "Для CS2/Dota 2 — драфт, мета, индивидуальная сила.\n"
        "Ставку, коэффициент и процент не меняй. Названия команд — только на русском (кроме киберспорта).\n"
        "Верни JSON {\"items\":[{\"match_key\":\"...\",\"html\":\"...\"}]}\n"
        + json.dumps(rows, ensure_ascii=False)
    )


def _loads(raw: str) -> object:
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()[1:]
        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines)
    return json.loads(text)


def write_posts(picks: list[PlannedPick], client: TextClient | None) -> dict[str, str]:
    texts = {pick.match_key: fallback_html(pick) for pick in picks}
    if client is None or not picks:
        return texts
    try:
        raw = client.complete(_prompt(picks))
        parsed = _loads(raw)
        items = parsed.get("items") if isinstance(parsed, dict) else None
        if not isinstance(items, list):
            return texts
        for item in items:
            if not isinstance(item, dict):
                continue
            key = str(item.get("match_key") or "")
            html = str(item.get("html") or "").strip()
            if key in texts and html:
                # Принудительно заменяем оставшиеся английские названия
                html = russian_names_in_text(html)
                texts[key] = html + DISCLAIMER
    except (httpx.HTTPError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"Текст модели не получен, оставлен короткий разбор: {exc}", file=sys.stderr)
        return texts
    return texts
