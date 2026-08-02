"""
English Learning Bot for Telegram
----------------------------------
Features:
- /start   : Welcome message + help
- /help    : List of commands
- /learn   : Sends a random English vocabulary lesson (word, meaning, example)
- /quiz    : Simple multiple-choice English vocabulary quiz
- /translate <text> : Translates any text into English (auto-detects the source language)
- /to <lang_code> <text> : Translates English text INTO another language (e.g. /to fr Hello)
- Any plain message (not a command): the bot auto-detects the language.
    - If it's NOT English, it replies with the English translation.
    - If it IS English, it echoes back a friendly confirmation.

No paid AI API required — uses free libraries:
    - deep-translator (Google Translate backend, no API key needed)
    - langdetect (language detection)

Setup:
    1. pip install -r requirements.txt
    2. Set your bot token as an environment variable TELEGRAM_BOT_TOKEN
       (or paste it directly where marked below).
    3. python bot.py
"""

import os
import random
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from deep_translator import GoogleTranslator
from langdetect import detect, DetectorFactory

DetectorFactory.seed = 0  # make langdetect deterministic

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# -------------------------------------------------------------------
# CONFIG - put your token here or set the TELEGRAM_BOT_TOKEN env var
# -------------------------------------------------------------------
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "PASTE_YOUR_TOKEN_HERE")

# -------------------------------------------------------------------
# Simple built-in vocabulary lessons (word, meaning, example sentence)
# Feel free to add as many entries as you like.
# -------------------------------------------------------------------
VOCAB = [
    {"word": "abundant", "meaning": "existing in large quantities; plentiful",
     "example": "The region has abundant natural resources."},
    {"word": "benevolent", "meaning": "kind and generous",
     "example": "She is known for her benevolent nature."},
    {"word": "candid", "meaning": "honest and direct",
     "example": "He gave a candid answer to the question."},
    {"word": "diligent", "meaning": "showing care and effort in one's work",
     "example": "She is a diligent student who never misses class."},
    {"word": "eloquent", "meaning": "fluent and persuasive in speaking",
     "example": "The speaker gave an eloquent speech."},
    {"word": "genuine", "meaning": "real and authentic",
     "example": "His apology seemed genuine."},
    {"word": "humble", "meaning": "not proud; modest",
     "example": "Despite his success, he remained humble."},
    {"word": "inevitable", "meaning": "certain to happen; unavoidable",
     "example": "Change is inevitable in life."},
    {"word": "meticulous", "meaning": "very careful and precise",
     "example": "She is meticulous about her work."},
    {"word": "resilient", "meaning": "able to recover quickly from difficulties",
     "example": "Children are often remarkably resilient."},
    {"word": "tentative", "meaning": "not certain or fixed; provisional",
     "example": "We made tentative plans to meet on Friday."},
    {"word": "vivid", "meaning": "producing powerful, clear images in the mind",
     "example": "She has a vivid imagination."},
]

QUIZ_BANK = [
    {"question": "What does 'abundant' mean?",
     "options": ["Scarce", "Plentiful", "Angry", "Silent"], "answer": "Plentiful"},
    {"question": "What does 'candid' mean?",
     "options": ["Honest", "Confused", "Loud", "Slow"], "answer": "Honest"},
    {"question": "What does 'resilient' mean?",
     "options": ["Weak", "Able to recover quickly", "Expensive", "Old"],
     "answer": "Able to recover quickly"},
    {"question": "What does 'humble' mean?",
     "options": ["Proud", "Modest", "Rich", "Tall"], "answer": "Modest"},
    {"question": "What does 'eloquent' mean?",
     "options": ["Fluent and persuasive", "Quiet", "Angry", "Careless"],
     "answer": "Fluent and persuasive"},
]

# -------------------------------------------------------------------
# Handlers
# -------------------------------------------------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "🗣 Welcome to *English Learning Bot*!\n\n"
        "I can help you learn English no matter what language you speak.\n\n"
        "Here's what I can do:\n"
        "• Send me any text in *any language* and I'll translate it to English.\n"
        "• /translate <text> — translate text to English\n"
        "• /to <lang_code> <text> — translate English into another language "
        "(e.g. `/to fr Good morning`)\n"
        "• /learn — get a new English vocabulary word\n"
        "• /quiz — take a quick vocabulary quiz\n"
        "• /help — show this message again\n\n"
        "Just start typing in your own language and I'll do the rest! 🌍"
    )
    await update.message.reply_markdown(text)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)


async def learn(update: Update, context: ContextTypes.DEFAULT_TYPE):
    item = random.choice(VOCAB)
    text = (
        f"📘 *Word:* {item['word']}\n"
        f"*Meaning:* {item['meaning']}\n"
        f"*Example:* _{item['example']}_"
    )
    await update.message.reply_markdown(text)


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = random.choice(QUIZ_BANK)
    options = q["options"][:]
    random.shuffle(options)
    keyboard = [
        [InlineKeyboardButton(opt, callback_data=f"quiz|{opt}|{q['answer']}")]
        for opt in options
    ]
    await update.message.reply_text(
        f"❓ {q['question']}", reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    _, chosen, correct = query.data.split("|")
    if chosen == correct:
        await query.edit_message_text(f"✅ Correct! The answer is *{correct}*.", parse_mode="Markdown")
    else:
        await query.edit_message_text(
            f"❌ Not quite. You chose *{chosen}*, the correct answer is *{correct}*.",
            parse_mode="Markdown",
        )


async def translate_to_english(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /translate <text>\nExample: /translate Bonjour le monde")
        return
    text = " ".join(context.args)
    await _translate_and_reply(update, text, target="en")


async def translate_to_lang(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 2:
        await update.message.reply_text(
            "Usage: /to <language_code> <text>\nExample: /to es Good morning"
        )
        return
    lang_code = context.args[0]
    text = " ".join(context.args[1:])
    await _translate_and_reply(update, text, target=lang_code)


async def _translate_and_reply(update: Update, text: str, target: str):
    try:
        translated = GoogleTranslator(source="auto", target=target).translate(text)
        await update.message.reply_text(f"🌐 {translated}")
    except Exception as e:
        logger.error(f"Translation error: {e}")
        await update.message.reply_text(
            "Sorry, I couldn't translate that. Please check the language code and try again."
        )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Auto-detects language of any plain message and translates to English if needed."""
    text = update.message.text
    if not text:
        return
    try:
        lang = detect(text)
    except Exception:
        lang = "unknown"

    if lang == "en":
        await update.message.reply_text(
            "👍 That's already in English! Nicely done.\n"
            "Try /learn for a new word or /quiz to test yourself."
        )
    else:
        try:
            translated = GoogleTranslator(source="auto", target="en").translate(text)
            await update.message.reply_text(
                f"🌐 English translation:\n{translated}\n\n"
                "Type /learn to build your vocabulary!"
            )
        except Exception as e:
            logger.error(f"Translation error: {e}")
            await update.message.reply_text(
                "Sorry, I had trouble translating that. Please try again."
            )


def main():
    if BOT_TOKEN == "PASTE_YOUR_TOKEN_HERE":
        raise SystemExit(
            "Please set your Telegram bot token via the TELEGRAM_BOT_TOKEN "
            "environment variable, or edit BOT_TOKEN in bot.py."
        )

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("learn", learn))
    app.add_handler(CommandHandler("quiz", quiz))
    app.add_handler(CommandHandler("translate", translate_to_english))
    app.add_handler(CommandHandler("to", translate_to_lang))
    app.add_handler(CallbackQueryHandler(quiz_answer, pattern=r"^quiz\|"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
