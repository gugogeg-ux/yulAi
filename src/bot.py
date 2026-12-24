import os
import random
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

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

# Ключевые слова -> подходящие фразы
KEYWORD_RESPONSES = {
    ("туп", "дур", "глуп"): ["Ну ТУПАЯ!", "Ну тупые", "Дуры тупорылы"],
    ("привет", "хай", "здоров", "ку"): ["Наташа, надевай давай свои лабутены", "Батька", "Ну нахер"],
    ("дела", "как"): ["Да блин!", "Ну сколько можно!", "Мрак"],
    ("бесит", "злит", "раздраж", "достал"): ["Меня это уже бесит", "Кто меня сегодня выбесит?"],
    ("работа", "дедлайн", "срок", "проект"): ["Сжечь технологов (в аду)", "Все через Сфинктор", "Печатная машинка"],
    ("устал", "спать", "сон", "отдых"): ["Какать пошла", "Я нечего грузить не буду!"],
    ("дурак", "идиот", "лох"): ["Козел вонючий", "Овца", "Пошла нахуй"],
    ("плохо", "грустно", "печаль"): ["Это писец", "Я уже не знаю ничего!", "Вера звонит"],
    ("хорошо", "круто", "класс"): ["Лагактика ОММ", "Батька", "Танюшка Опасность"],
    ("наташа", "натаха"): ["НАТАША!", "Наташа, надевай давай свои лабутены"],
}

LINKERS = [", ", " опять ", " и ", " снова ", " ну и ", " плюс "]

def build_card() -> str:
    count = random.choices([1, 2], weights=[40, 60])[0]
    parts = random.sample(PHRASES, count)
    if count == 1:
        return parts[0]
    linker = random.choice(LINKERS)
    return f"{parts[0]}{linker}{parts[1]}"

def smart_reply(user_text: str) -> str:
    text = user_text.lower()
    candidates = []
    for keys, replies in KEYWORD_RESPONSES.items():
        if any(k in text for k in keys):
            candidates.extend(replies)
    if candidates:
        # 70% — ответ по ключевому слову, 30% — случайная карточка
        if random.random() < 0.7:
            return random.choice(candidates)
    return build_card()

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот запущен! Пиши любое сообщение — отвечу.")

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user and update.effective_user.is_bot:
        return
    text = update.message.text or ""
    await update.message.reply_text(smart_reply(text))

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
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
