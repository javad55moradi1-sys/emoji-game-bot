# -*- coding: utf-8 -*-
"""ربات تلگرام بازی حدس ایموجی. اجرا: BOT_TOKEN=... python bot.py"""

import json
import os
import random
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import requests

from puzzles import CATEGORIES, GAME_BUTTONS, LEVELS, LEVEL_BY_TITLE

TOKEN = os.environ.get("BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"
SCORES_FILE = "scores.json"

# وضعیت هر کاربر در حافظه
state = {}
scores = {}


def load_scores():
    global scores
    if os.path.exists(SCORES_FILE):
        try:
            with open(SCORES_FILE, "r", encoding="utf-8") as f:
                scores = json.load(f)
        except Exception:
            scores = {}


def save_scores():
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, ensure_ascii=False, indent=2)


def api(method, **params):
    try:
        r = requests.post(f"{API}/{method}", json=params, timeout=40)
        return r.json()
    except Exception as e:
        print("API error:", e)
        return {"ok": False}


# ---------- متن ----------

AR_MAP = str.maketrans({
    "ي": "ی", "ى": "ی", "ك": "ک", "ة": "ه", "أ": "ا", "إ": "ا", "آ": "ا",
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4", "۵": "5", "۶": "6",
    "۷": "7", "۸": "8", "۹": "9",
    "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4", "٥": "5", "٦": "6",
    "٧": "7", "٨": "8", "٩": "9",
})


def normalize(text):
    t = text.translate(AR_MAP).lower().strip()
    t = re.sub(r"[\u064B-\u0652\u0640]", "", t)          # اعراب و کشیده
    t = re.sub(r"[\u200c\u200d\u200e\u200f\s.,!?؟،؛:؛\-_()\[\]«»\"']+", "", t)
    return t


def levenshtein(a, b):
    if a == b:
        return 0
    if abs(len(a) - len(b)) > 2:
        return 3
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def is_correct(guess, answers):
    g = normalize(guess)
    if not g:
        return False
    for ans in answers:
        a = normalize(ans)
        if g == a:
            return True
        if len(a) >= 6 and levenshtein(g, a) <= 1:
            return True
    return False


# ---------- بازی ----------

def user_scores(uid):
    return scores.setdefault(str(uid), {})


def get_queue(uid, cat):
    st = state.setdefault(uid, {})
    queues = st.setdefault("queues", {})
    if cat not in queues or not queues[cat]:
        idx = list(range(len(CATEGORIES[cat]["items"])))
        random.shuffle(idx)
        queues[cat] = idx
    return queues[cat]


def send_puzzle(chat_id, uid, cat, level):
    queue = get_queue(uid, cat)
    idx = queue.pop()
    item = CATEGORIES[cat]["items"][idx]
    state[uid] = {"cat": cat, "level": level, "item": item, "hints": 0, "active": True}
    count = LEVELS[level]["count"]
    emojis = " ".join(item["emojis"][:count])
    api("sendMessage", chat_id=chat_id,
        text=f"{emojis}\n\nاین چیه؟ 🤔\nسطح: {LEVELS[level]['title']}",
        reply_markup=main_keyboard())


def main_keyboard():
    return {
        "keyboard": [["🔎 راهنما", "⏭ رد کن"], ["🎚️ سطح", "📚 دسته‌ها"], ["📊 آمار"]],
        "resize_keyboard": True,
        "is_persistent": True,
    }


def levels_keyboard():
    rows = [[v["title"]] for v in LEVELS.values()]
    rows.append(["📚 دسته‌ها"])
    return {"keyboard": rows, "resize_keyboard": True, "is_persistent": True}


def categories_keyboard():
    rows = []
    for key, cat in CATEGORIES.items():
        rows.append([cat["title"]])
    rows.append(["📊 آمار"])
    return {"keyboard": rows, "resize_keyboard": True, "is_persistent": True}


def handle_update(update):
    msg = update.get("message")
    if not msg or "text" not in msg:
        return
    chat_id = msg["chat"]["id"]
    uid = msg["from"]["id"]
    text = msg["text"].strip()

    if text.startswith("/start") or text.startswith("/help"):
        state.pop(uid, None)
        cat_lines = "\n".join(c["title"] for c in CATEGORIES.values())
        api("sendMessage", chat_id=chat_id,
            text="سلام! 👋\nیه دسته انتخاب کن و ایموجی‌ها رو حدس بزن.\n\n" + cat_lines,
            reply_markup=categories_keyboard())
        return

    if text.startswith("/stats") or text == "📊 آمار":
        sc = user_scores(uid)
        if not sc:
            api("sendMessage", chat_id=chat_id, text="هنوز امتیازی نداری. شروع کن! 🎮")
            return
        lines = ["📊 امتیازهای تو:"]
        for key, val in sc.items():
            if key in CATEGORIES:
                lines.append(f"{CATEGORIES[key]['title']}: {val}")
        api("sendMessage", chat_id=chat_id, text="\n".join(lines))
        return

    if text in ("📚 دسته‌ها", "🎮 دسته‌ها") or text == "دسته‌ها":
        state.pop(uid, None)
        api("sendMessage", chat_id=chat_id, text="یه دسته انتخاب کن:", reply_markup=categories_keyboard())
        return

    # انتخاب دسته
    for key, cat in CATEGORIES.items():
        if text == cat["title"]:
            state[uid] = {"cat": key}
            api("sendMessage", chat_id=chat_id,
                text=f"{cat['title']}\nسطح بازی را انتخاب کن:",
                reply_markup=levels_keyboard())
            return

    # انتخاب سطح
    if text in LEVEL_BY_TITLE:
        level = LEVEL_BY_TITLE[text]
        cur = state.get(uid) or {}
        cat = cur.get("cat")
        if not cat:
            api("sendMessage", chat_id=chat_id, text="اول یه دسته انتخاب کن 🎮",
                reply_markup=categories_keyboard())
            return
        send_puzzle(chat_id, uid, cat, level)
        return

    if text == "🎚️ سطح":
        st = state.get(uid) or {}
        if not st.get("cat"):
            api("sendMessage", chat_id=chat_id, text="اول یه دسته انتخاب کن 🎮",
                reply_markup=categories_keyboard())
            return
        api("sendMessage", chat_id=chat_id, text="سطح جدید را انتخاب کن:",
            reply_markup=levels_keyboard())
        return

    st = state.get(uid)
    if not st or not st.get("active"):
        api("sendMessage", chat_id=chat_id, text="اول یه دسته انتخاب کن 🎮", reply_markup=categories_keyboard())
        return

    item = st["item"]

    if text == "🔎 راهنما":
        hints = item.get("hints", [])
        if st["hints"] >= len(hints):
            api("sendMessage", chat_id=chat_id, text="راهنمای بیشتری ندارم 😅")
            return
        hint = hints[st["hints"]]
        st["hints"] += 1
        api("sendMessage", chat_id=chat_id, text=f"💡 راهنما {st['hints']}: {hint}")
        return

    if text == "⏭ رد کن":
        st["active"] = False
        api("sendMessage", chat_id=chat_id, text=f"جوابش این بود: {item['answers'][0]}\n\nبعدی 👇")
        send_puzzle(chat_id, uid, st["cat"], st["level"])
        return

    # حدس
    if is_correct(text, item["answers"]):
        st["active"] = False
        sc = user_scores(uid)
        points = max(1, 3 - st["hints"])
        sc[st["cat"]] = sc.get(st["cat"], 0) + points
        save_scores()
        api("sendMessage", chat_id=chat_id, text=f"آفرین! درست است ✅ (+{points} امتیاز)\n\nبعدی 👇")
        send_puzzle(chat_id, uid, st["cat"], st["level"])
    else:
        api("sendMessage", chat_id=chat_id, text="نه، این یکی نیست. دوباره امتحان کن یا راهنما بگیر 🙂")


class HealthHandler(BaseHTTPRequestHandler):
    """پاسخ ساده به درخواست HTTP تا Render سرویس را بیدار نگه دارد."""

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"Bot is running")

    do_HEAD = do_GET

    def log_message(self, *args):
        pass


def run_server():
    port = int(os.environ.get("PORT", "10000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HealthHandler)
    print("Web server on port", port, flush=True)
    server.serve_forever()


def run():
    load_scores()
    offset = None
    print("Bot is running...")
    while True:
        try:
            params = {"timeout": 30}
            if offset is not None:
                params["offset"] = offset
            r = requests.post(f"{API}/getUpdates", json=params, timeout=40).json()
            for upd in r.get("result", []):
                offset = upd["update_id"] + 1
                try:
                    handle_update(upd)
                except Exception as e:
                    print("Update error:", e)
        except Exception as e:
            print("Loop error:", e)
            time.sleep(3)


if __name__ == "__main__":
    if not TOKEN:
        raise SystemExit("BOT_TOKEN را تنظیم کن.")
    threading.Thread(target=run, daemon=True).start()
    run_server()
