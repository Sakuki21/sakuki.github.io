"""
Новогодний Telegram-бот: Inline Mode + Telegram Mini App.
Переменные окружения:
  TG_TOKEN - токен BotFather
  APP_URL - HTTPS URL сайта с ёлкой
  INLINE_APP_URL - необязательная ссылка Main/Named Mini App.
    По умолчанию: https://t.me/<username>?startapp=newyear

Запуск: py bot.py
В BotFather предварительно включи Inline Mode (/setinline).
Запускай только один экземпляр скрипта одновременно.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse

TOKEN = os.environ.get("TG_TOKEN", "9220926365:AAF5tEJV9DprPgGKlWzulq4AkN5blhqRxrA").strip()
APP_URL = os.environ.get("APP_URL", "https://sakuki21.github.io/sakuki.github.io/").strip()
INLINE_APP_URL_OVERRIDE = os.environ.get("INLINE_APP_URL", "https://t.me/hnybrigada_bot/nhy").strip()
BOT_USERNAME = "@hnybrigada_bot"
INLINE_APP_URL = "https://t.me/hnybrigada_bot/nhy"


def api(method, payload=None, timeout=40):
    if not TOKEN:
        return {"ok": False, "description": "Не задан TG_TOKEN"}
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=data, headers=headers
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        try:
            return json.loads(error.read().decode("utf-8"))
        except Exception:
            return {"ok": False, "description": f"HTTP {error.code}: {error}"}
    except urllib.error.URLError as error:
        return {"ok": False, "description": f"Нет связи с Telegram: {error.reason}"}


def send_gift(chat_id):
    # В личном чате с ботом доступна нативная web_app-кнопка.
    result = api("sendMessage", {
        "chat_id": chat_id,
        "text": "С Новым годом 🎄",
        "reply_markup": {"inline_keyboard": [[{
            "text": "открыть ёлку",
            "web_app": {"url": APP_URL}
        }]]}
    })
    if not result.get("ok"):
        print("sendMessage error:", result.get("description"))
    else:
        print("Поздравление отправлено, message_id =", result["result"]["message_id"])


def answer_inline_query(query):
    # В inline-результате используем URL-кнопку на Telegram Mini App deep link.
    article = {
        "type": "article",
        "id": "new_year_tree",
        "title": "С Новым годом 🎄",
        "description": "Отправить поздравление с интерактивной ёлкой",
        "input_message_content": {"message_text": "С Новым годом 🎄"},
        "reply_markup": {"inline_keyboard": [[{
            "text": "открыть ёлку",
            "url": INLINE_APP_URL
        }]]}
    }
    result = api("answerInlineQuery", {
        "inline_query_id": query["id"],
        "results": [article],
        "cache_time": 0,
        "is_personal": True,
        # Кнопка над списком результатов запускает Mini App прямо из Inline Mode.
        "button": {"text": "Открыть ёлку", "web_app": {"url": APP_URL}}
    })
    if not result.get("ok"):
        print("answerInlineQuery error:", result.get("description"))


def handle_message(message):
    text = message.get("text", "").strip()
    chat_id = message.get("chat", {}).get("id")
    if not chat_id or not text:
        return
    command = text.split(maxsplit=1)[0].split("@")[0]
    if command == "/start":
        api("sendMessage", {
            "chat_id": chat_id,
            "text": (
                f"Привет! 🎄\n\nВызови меня в любом чате через "
                f"@{BOT_USERNAME}, чтобы отправить поздравление.\n\n"
                "Команда /gift отправит поздравление с кнопкой открытия ёлки."
            ),
            "reply_markup": {"inline_keyboard": [[{
                "text": "открыть ёлку",
                "web_app": {"url": APP_URL}
            }]]}
        })
    elif command == "/gift":
        send_gift(chat_id)


def main():
    global BOT_USERNAME, INLINE_APP_URL

    if not TOKEN:
        sys.exit("Не задан TG_TOKEN.")
    parsed = urlparse(APP_URL)
    if parsed.scheme != "https" or not parsed.netloc:
        sys.exit("Задай APP_URL как полноценный HTTPS-адрес сайта с ёлкой.")

    me = api("getMe")
    if not me.get("ok"):
        sys.exit("Ошибка авторизации: " + str(me.get("description")))
    BOT_USERNAME = me["result"]["username"]
    INLINE_APP_URL = (
        INLINE_APP_URL_OVERRIDE
        or f"https://t.me/{BOT_USERNAME}?startapp=newyear"
    )

    # Этот бот использует long polling; webhook отключается.
    deleted = api("deleteWebhook", {"drop_pending_updates": False})
    if not deleted.get("ok"):
        sys.exit("Не удалось отключить webhook: " + str(deleted.get("description")))

    print(f"Бот @{BOT_USERNAME} запущен.")
    print(f"Inline-вызов: @{BOT_USERNAME} привет")
    print("Оставь окно открытым. Остановка: Ctrl+C.")

    offset = None
    while True:
        params = {"timeout": 30, "allowed_updates": ["message", "inline_query"]}
        if offset is not None:
            params["offset"] = offset
        updates = api("getUpdates", params, timeout=40)
        if not updates.get("ok"):
            desc = updates.get("description", "неизвестная ошибка")
            print("getUpdates error:", desc)
            if "Conflict" in desc or "terminated by other getUpdates" in desc:
                print("Возможно, запущена другая копия бота. Останови её.")
                time.sleep(5)
            else:
                time.sleep(3)
            continue
        for update in updates.get("result", []):
            offset = update["update_id"] + 1
            if "inline_query" in update:
                answer_inline_query(update["inline_query"])
            elif "message" in update:
                handle_message(update["message"])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nБот остановлен.")
