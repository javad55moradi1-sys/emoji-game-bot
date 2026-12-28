# -*- coding: utf-8 -*-
"""معماهای ایموجی. داده‌ها در data_films.py و data_proverbs.py هستند."""

from data_films import FILM_IR, SERIES_IR, FILM_FOREIGN, SERIES_FOREIGN
from data_proverbs import PROVERBS
from data_emoji6_films import EMOJI6_FILMS
from data_emoji6_proverbs import EMOJI6_PROVERBS

EMOJI6 = {**EMOJI6_FILMS, **EMOJI6_PROVERBS}

_FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"


def _fa_num(n):
    return "".join(_FA_DIGITS[int(d)] for d in str(n))


INTROS = {
    "film_ir": "این معما به یک فیلم ایرانی اشاره دارد.",
    "series_ir": "این معما به یک سریال ایرانی اشاره دارد.",
    "film_foreign": "این معما به یک فیلم خارجی اشاره دارد.",
    "series_foreign": "این معما به یک سریال خارجی اشاره دارد.",
    "proverb": "این معما یک ضرب‌المثل یا کنایه فارسی است.",
}


def _letter_hint(answer):
    """راهنمای مرحله دوم: تعداد کلمه‌ها و حرف‌های جواب."""
    words = answer.split()
    if len(words) > 1:
        first = words[0]
        last = words[-1]
        return (f"جواب این معما {_fa_num(len(words))} کلمه دارد؛ کلمه اولش «{first}» است "
                f"و کلمه آخرش با حرف «{last[0]}» شروع می‌شود.")
    w = answer
    start = w[:2] if len(w) >= 3 else w[:1]
    end = w[-1]
    return (f"جواب این معما یک کلمه دارد؛ با «{start}» شروع می‌شود "
            f"و به «{end}» تمام می‌شود.")


def _items(rows, key):
    result = []
    for emojis, answers, hint in rows:
        ans = [a.strip() for a in answers.split("|") if a.strip()]
        six = EMOJI6.get(ans[0])
        tokens = six.split() if six else emojis.split()
        hints = []
        if hint:
            h1 = f"{INTROS[key]} {hint.strip()}"
            if not h1.endswith((".", "!", "!", "؟", "?")):
                h1 += "."
            hints.append(h1)
        hints.append(_letter_hint(ans[0]))
        result.append({
            "emojis": tokens,
            "answers": ans,
            "hints": hints,
        })
    return result


CATEGORIES = {
    "film_ir": {"title": "🎬 فیلم ایرانی", "items": _items(FILM_IR, "film_ir")},
    "series_ir": {"title": "📺 سریال ایرانی", "items": _items(SERIES_IR, "series_ir")},
    "film_foreign": {"title": "🌍🎬 فیلم خارجی", "items": _items(FILM_FOREIGN, "film_foreign")},
    "series_foreign": {"title": "🌍📺 سریال خارجی", "items": _items(SERIES_FOREIGN, "series_foreign")},
    "proverb": {"title": "💬 ضرب‌المثل", "items": _items(PROVERBS, "proverb")},
}

# سطح‌ها: راحت ۶ ایموجی، متوسط ۴ ایموجی، سخت ۲ ایموجی
LEVELS = {
    "easy": {"title": "🟢 راحت (۶ ایموجی)", "short": "راحت", "count": 6},
    "medium": {"title": "🟡 متوسط (۴ ایموجی)", "short": "متوسط", "count": 4},
    "hard": {"title": "🔴 سخت (۲ ایموجی)", "short": "سخت", "count": 2},
}

LEVEL_BY_TITLE = {v["title"]: k for k, v in LEVELS.items()}

GAME_BUTTONS = ["🔎 راهنما", "⏭ رد کن", "🎚️ سطح", "📚 دسته‌ها", "📊 آمار"]
