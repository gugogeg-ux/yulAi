import os
import random
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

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

LINKERS = [", ", " опять ", " и ", " снова "]

def build_card() -> str:
    count = random.choices([1, 2], weights=[40, 60])[0]
    parts = random.sample(PHRASES, count)
    if count == 1:
        return parts[0]
    linker = random.choice(LINKERS)
    return f"{parts[0]}{linker}{parts[1]}"

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user and update.effective_user.is_bot:
        return
    if random.random() < 1
    :
        await update.message.reply_text(build_card())

# --- Веб-сервер-заглушка для Render ---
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
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
