# -*- coding: utf-8 -*-
"""معماهای ایموجی. داده‌ها در data_films.py و data_proverbs.py هستند."""

from data_films import FILM_IR, SERIES_IR, FILM_FOREIGN, SERIES_FOREIGN
from data_proverbs import PROVERBS


def _items(rows):
    result = []
    for emojis, answers, hint in rows:
        ans = [a.strip() for a in answers.split("|") if a.strip()]
        result.append({
            "emojis": emojis,
            "answers": ans,
            "hints": [hint] if hint else [],
        })
    return result


CATEGORIES = {
    "film_ir": {"title": "🎬 فیلم ایرانی", "items": _items(FILM_IR)},
    "series_ir": {"title": "📺 سریال ایرانی", "items": _items(SERIES_IR)},
    "film_foreign": {"title": "🌍🎬 فیلم خارجی", "items": _items(FILM_FOREIGN)},
    "series_foreign": {"title": "🌍📺 سریال خارجی", "items": _items(SERIES_FOREIGN)},
    "proverb": {"title": "💬 ضرب‌المثل", "items": _items(PROVERBS)},
}

GAME_BUTTONS = ["🔎 راهنما", "⏭ رد کن", "📚 دسته‌ها", "📊 آمار"]
