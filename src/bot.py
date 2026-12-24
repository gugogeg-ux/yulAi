import random
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Список всех фраз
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
    "Лагактика"
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Бот запущен! Напиши /phrase чтобы получить случайную фразу.")

async def phrase(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(PHRASES))

async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Если хочешь, чтобы бот отвечал случайной фразой на любое сообщение:
    await update.message.reply_text(random.choice(PHRASES))

if __name__ == "__main__":
    app = ApplicationBuilder().token("ТВОЙ_ТОКЕН_БОТА").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("phrase", phrase))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    app.run_polling()
