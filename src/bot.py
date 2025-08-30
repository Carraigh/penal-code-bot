# src/bot.py

import logging
import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from articles import get_article_title, get_short_content, article_numbers

# Загружаем переменные из .env
load_dotenv()

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Получаем токен из .env
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise ValueError("Токен не найден! Убедитесь, что он указан в .env как BOT_TOKEN")

# Словарь для сопоставления ключевых слов со статьями
KEYWORDS = {
    "кража": "158",
    "мелкое хищение": "158.1",
    "мошенничество": "159",
    "кредит": "159.1",
    "выплаты": "159.2",
    "электронные платежи": "159.3",
    "страхование": "159.5",
    "компьютерная информация": "159.6",
    "присвоение": "160",
    "растрата": "160",
    "грабеж": "161",
    "разбой": "162",
    "вымогательство": "163",
    "хищение предметов особой ценности": "164",
    "причинение имущественного ущерба": "165",
    "угон": "166",
    "уничтожение имущества": "167",
    "повреждение имущества": "167",
    "незаконное предпринимательство": "171",
    "отмывание": "174",
    "взятка": "290",
    "дача взятки": "291",
    "получение взятки": "290",
    "терроризм": "205",
    "наркотики": "228",
    "наркотическое средство": "228",
    "наркотик": "228",
    "документы": "327",
    "подделка документов": "327",
    "госуслуги": "285",
    "должностные полномочия": "285",
    "превышение полномочий": "286",
    "хулиганство": "213",
    "вандальство": "214",
    "самоуправство": "330",
    "вымогательство": "163",
    "несоблюдение пдд": "264",
    "управление в состоянии опьянения": "264.1",
    "дтп": "264",
    "доказательства": "303",
    "фальсификация доказательств": "303",
    "ложный донос": "306",
    "заведомо ложное сообщение": "307",
    "разглашение тайны": "283",
    "шпионаж": "276",
    "госизмена": "275",
    "диверсия": "281",
    "экстремизм": "282",
    "ненависть": "282",
    "бандитизм": "209",
    "преступное сообщество": "210",
    "угроза убийством": "119",
    "побои": "116",
    "истязание": "117",
    "незаконное лишение свободы": "127",
    "похищение человека": "126",
    "торговля людьми": "127.1",
    "насильственные действия сексуального характера": "132",
    "изнасилование": "131",
    "принуждение к действиям сексуального характера": "133",
    "проституция": "241",
    "порнография": "242",
    "детская порнография": "242.1",
    "охота": "258",
    "рубка леса": "260",
    "загрязнение": "250",
    "пожарная безопасность": "219",
    "насилие над животными": "245",
    "насилие над представителем власти": "318",
    "оскорбление власти": "319",
    "нарушение правил дорожного движения": "264",
    "управление транспортным средством": "264"
}

# Вспомогательная функция для поиска ближайшего номера
def find_closest_article_number(text):
    text = ''.join(filter(str.isdigit, text))
    if not text:
        return None
    for num in article_numbers:
        if num.replace('.', '').startswith(text):
            return num
    return None

# Функция для отправки статьи с кнопкой
async def send_article(update: Update, context: ContextTypes.DEFAULT_TYPE, article_number: str):
    title = get_article_title(article_number)
    content = get_short_content(article_number)
    url = f"https://www.zakonrf.info/uk/{article_number}/"

    keyboard = [[InlineKeyboardButton("📘 Читать полный текст", url=url)]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    message = f"<b>{title}</b>\n\n{content}"
    await update.message.reply_text(message, reply_markup=reply_markup, parse_mode='HTML')

# Обработчик команды /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я — бот по Уголовному кодексу РФ.\n"
        "Отправь номер статьи (например, <code>158</code> или <code>228.1</code>)\n"
        "или напиши ключевое слово (например, <code>взятка</code>, <code>мошенничество</code>).",
        parse_mode='HTML'
    )

# Обработчик текстовых сообщений
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text.strip().lower()

    # Попробуем найти по ключевым словам
    for keyword, article in KEYWORDS.items():
        if keyword in user_input:
            await send_article(update, context, article)
            return

    # Попробуем найти по номеру
    article_number = None
    cleaned = ''.join(filter(lambda x: x.isdigit() or x == '.', user_input)).strip('.')
    if cleaned in article_numbers:
        article_number = cleaned
    else:
        article_number = find_closest_article_number(user_input)

    if article_number and article_number in article_numbers:
        await send_article(update, context, article_number)
    else:
        await update.message.reply_text(
            "Статья не найдена. Попробуй ввести номер (например, 158) или слово (например, кража, взятка)."
        )

# Обработчик ошибок
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(msg="Exception while handling an update:", exc_info=context.error)

# Основная функция запуска бота
def main():
    application = Application.builder().token(TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.add_error_handler(error_handler)

    # Запуск polling
    application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
