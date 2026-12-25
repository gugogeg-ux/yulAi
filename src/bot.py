import os
import random
import threading
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq

TOKEN = os.getenv("BOT_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_KEY)

PHRASES = [
    "Гондон штопаный",
    "Бабушки из АСУПа",
    "Пойду на дорожку схожу",
    "Подолбились в глаза",
    "Черный воронок",
    "Чехословакий керамический",
    "Сжечь технологов (в аду)",
    "Наташа, надевай давай свои лабутены",
    "Какать пошла",
    "Что им вечно надо",
    "Пелагея Гестаповна",
    "Батька",
    "Ну нахер",
    "На кол",
    "Ну тупые",
    "Танюшка Опасность",
    "Вера звонит",
    "Констанция (отдельный котел в аду)",
    "Лагактика ОММ",
    "Нет-пидора ответ",
    "Тебя ничего не смущает?",
    "Надо батеньке позвонить",
    "Напихать хуёв за шиворот",
    "Сизифоф труд,
    "Печатная машинка",
    "Да блин!",
    "Ну сколько можно!",
    "Ну ТУПАЯ!",
    "Меня это уже бесит",
    "Пошла нахуй",
    "Это писец",
    "Еп твою",
    "Да епить",
    "Сжечь их всех",
    "Леша блин!",
    "Как так то",
    "Дуры тупорылы",
    "Мрак",
    "Все через Сфинктор",
    "Козел вонючий",
    "Я уже не знаю ничего!",
    "Овца",
    "Да ну сколько можно?",
    "Что то про трусы/письк и/жопы",
    "Кто меня сегодня выбесит?",
    "Я нечего грузить не буду!",
    "НАТАША!",
    "Лагактика",
]

KEYWORD_RESPONSES = {
    ("туп", "дур", "глуп"): ["Ну ТУПАЯ!", "Ну тупые", "Дуры тупорылые"],
    ("привет", "хай", "здоров", "ку"): ["Наташа, надевай давай свои лабутены", "Батька", "Ну нахер"],
    ("дела", "как"): ["Да блин!", "Ну сколько можно!", "Мрак"],
    ("бесит", "злит", "раздраж", "достал"): ["Меня это тоже уже бесит", "Кто меня сегодня выбесит?"],
    ("работа", "дедлайн", "срок", "проект"): ["Сжечь технологов (в аду)", "Все через Сфинктор", "Печатная машинка"],
    ("устал", "спать", "сон", "отдых"): ["Какать пошла", "Я нечего грузить не буду!"],
    ("дурак", "идиот", "лох"): ["Козел вонючий", "Овца", "Пошла нахуй"],
    ("плохо", "грустно", "печаль"): ["Это писец", "Я уже не знаю ничего!", "Вера звонит"],
    ("хорошо", "круто", "класс"): ["Лагактика ОММ", "Батька", "Танюшка Опасность"],
    ("наташа", "натаха"): ["НАТАША!", "Наташа, надевай давай свои лабутены"],
}

LINKERS = [", ", " опять ", " и ", " снова ", " ну и ", " плюс "]

HISTORY = defaultdict(lambda: deque(maxlen=8))
LAST_REPLY = {}

def build_card() -> str:
    count = random.choices([1, 2], weights=[40, 60])[0]
    parts = random.sample(PHRASES, count)
    if count == 1:
        return parts[0]
    linker = random.choice(LINKERS)
    return f"{parts[0]}{linker}{parts[1]}"

def keyword_reply(user_text: str) -> str | None:
    text = user_text.lower()
    candidates = []
    for keys, replies in KEYWORD_RESPONSES.items():
        if any(k in text for k in keys):
            candidates.extend(replies)
    if candidates:
        return random.choice(candidates)
    return None

def groq_reply(user_text: str, history) -> str:
    phrase_list = "\n".join(f"- {p}" for p in PHRASES)
    history_text = (
        "\n".join(f"Пользователь: {m[0]}\nБот: {m[1]}" for m in history)
        if history else "История пуста."
    )

    prompt = (
        "Ты саркастичный мемный бот. Отвечай коротко (1–2 фразы), "
        "используя фразы из списка ниже. На их основе можешь придумать новые в этом стиле. "
        "Учитывай контекст предыдущих сообщений. Не повторяй последнюю фразу бота. "
        'Если ни одна фраза не подходит, ответь: "Ну тупые".\n\n'
        f"Список фраз:\n{phrase_list}\n\n"
        f"История диалога:\n{history_text}\n\n"
        f"Сообщение пользователя: {user_text}\n"
        "Ответ:"
    )
    chat = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.95,
        max_tokens=120,
    )
    return chat.choices[0].message.content.strip()

def smart_reply(chat_id: int, user_text: str) -> str:
    try:
        hist = HISTORY[chat_id]
        reply = groq_reply(user_text, hist)
        if not reply or not reply.strip():
            reply = keyword_reply(user_text) or build_card()
        elif reply == LAST_REPLY.get(chat_id):
            reply = build_card()
    except Exception:
        reply = keyword_reply(user_text) or build_card()

    reply = reply.strip()
    if not reply:
        reply = build_card()

    LAST_REPLY[chat_id] = reply
    HISTORY[chat_id].append((user_text, reply))
    return reply

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот запущен! Пиши любое сообщение — отвечу.")

async def refresh_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    HISTORY[update.effective_chat.id].clear()
    LAST_REPLY.pop(update.effective_chat.id, None)
    await update.message.reply_text("История сброшена.")

async def test_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        reply = groq_reply("проверка связи", [])
        if not reply or not reply.strip():
            reply = "(пустой ответ от Groq)"
        await update.message.reply_text(f"✅ Groq работает.\nОтвет: {reply}")
    except Exception as e:
        await update.message.reply_text(f"❌ Groq недоступен.\nОшибка: {e}")

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user and update.effective_user.is_bot:
        return
    chat_id = update.effective_chat.id
    text = update.message.text or ""
    reply = smart_reply(chat_id, text)
    await update.message.reply_text(reply)

# --- Заглушка веб-сервера для Render ---
class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive")
    def log_message(self, format, *args):
        pass

def run_dummy_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), DummyHandler)
    server.serve_forever()

def main():
    threading.Thread(target=run_dummy_server, daemon=True).start()

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("refresh", refresh_cmd))
    app.add_handler(CommandHandler("test", test_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
