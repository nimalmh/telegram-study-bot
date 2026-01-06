import asyncio
from typing import Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

TOKEN = "8056200053:AAHGKejSwtsLGl7a30_0-Q500sH03eZbdfU"

# Per-chat state: {chat_id: {"lang": "fa"/"en", "task": asyncio.Task|None}}
STATE: Dict[int, Dict[str, Any]] = {}

TEXTS = {
    "fa": {
        "welcome": (
            "👋 سلام! من *پومونیمو* هستم 😄\n\n"
            "اینجام که کمک کنم با چرخه‌های مطالعه (۲۰ دقیقه مطالعه + ۵ دقیقه استراحت) منظم جلو بری.\n"
            "اول زبان رو انتخاب کن، بعد هر وقت آماده بودی شروع کن!"
        ),
        "choose_lang": "🌐 زبان رو انتخاب کن:",
        "lang_set_fa": "✅ اوکی! از این به بعد فارسی باهات حرف می‌زنم.",
        "lang_set_en": "✅ Done! I’ll speak English from now on.",
        "menu_title": "📌 چی کار دوست داری انجام بدی؟",
        "cmds": (
            "🧭 *راهنمای دستورات*\n\n"
            "▶️ `/startstudy` شروع چرخه مطالعه\n"
            "⏹ `/stopstudy` توقف چرخه\n"
            "🌐 `/lang fa` یا `/lang en` تغییر زبان\n"
            "📋 `/commands` نمایش همین راهنما\n"
        ),
        "running": "⚠️ الان روشنم 🙂 اگر خواستی قطعش کنم: `/stopstudy`",
        "started": "✅ عالی! از الان با هم شروع می‌کنیم 💪",
        "stopped": "⛔️ متوقف شد. هر وقت خواستی دوباره: `/startstudy`",
        "not_running": "ℹ️ الان خاموشم. برای شروع: `/startstudy`",
        "study": "📚 *۲۰ دقیقه مطالعه شروع شد!* تمرکز 💡",
        "break": "☕️ *۵ دقیقه استراحت!* آب بخور، کشش سبک 😌",
        "resume": "⏰ استراحت تموم شد—بریم دور بعدی! 🔥",
        "btn_commands": "📋 لیست دستورات",
        "btn_start": "▶️ شروع مطالعه",
        "btn_stop": "⏹ توقف",
        "btn_lang": "🌐 تغییر زبان",
    },
    "en": {
        "welcome": (
            "👋 Hi! I’m *Pomonimo* 😄\n\n"
            "I’ll help you study with a simple rhythm: *20 min focus + 5 min break*.\n"
            "Pick a language, then hit start whenever you’re ready!"
        ),
        "choose_lang": "🌐 Choose your language:",
        "lang_set_fa": "✅ اوکی! از این به بعد فارسی باهات حرف می‌زنم.",
        "lang_set_en": "✅ Great! I’ll speak English from now on.",
        "menu_title": "📌 What would you like to do?",
        "cmds": (
            "🧭 *Commands*\n\n"
            "▶️ `/startstudy` start the study cycle\n"
            "⏹ `/stopstudy` stop the cycle\n"
            "🌐 `/lang fa` or `/lang en` change language\n"
            "📋 `/commands` show this guide\n"
        ),
        "running": "⚠️ I’m already running 🙂 To stop me: `/stopstudy`",
        "started": "✅ Awesome! Let’s do this 💪",
        "stopped": "⛔️ Stopped. Start again anytime: `/startstudy`",
        "not_running": "ℹ️ I’m not running. Start with: `/startstudy`",
        "study": "📚 *20 minutes study started!* Focus mode 💡",
        "break": "☕️ *5 minute break!* Stretch a bit 😌",
        "resume": "⏰ Break is over — next round! 🔥",
        "btn_commands": "📋 Commands",
        "btn_start": "▶️ Start study",
        "btn_stop": "⏹ Stop",
        "btn_lang": "🌐 Change language",
    },
}


def get_state(chat_id: int) -> Dict[str, Any]:
    if chat_id not in STATE:
        STATE[chat_id] = {"lang": "fa", "task": None}
    return STATE[chat_id]


def t(chat_id: int, key: str) -> str:
    st = get_state(chat_id)
    return TEXTS[st["lang"]][key]


def main_menu(chat_id: int) -> InlineKeyboardMarkup:
    lang = get_state(chat_id)["lang"]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(TEXTS[lang]["btn_start"], callback_data="menu_start")],
        [InlineKeyboardButton(TEXTS[lang]["btn_stop"], callback_data="menu_stop")],
        [InlineKeyboardButton(TEXTS[lang]["btn_commands"], callback_data="menu_cmds")],
        [InlineKeyboardButton(TEXTS[lang]["btn_lang"], callback_data="menu_lang")],
    ])


def lang_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa"),
            InlineKeyboardButton("🇬🇧 English", callback_data="lang_en"),
        ]
    ])


async def study_cycle(context: ContextTypes.DEFAULT_TYPE, chat_id: int):
    while True:
        await context.bot.send_message(chat_id=chat_id, text=t(chat_id, "study"), parse_mode="Markdown")
        await asyncio.sleep(20 * 60)

        await context.bot.send_message(chat_id=chat_id, text=t(chat_id, "break"), parse_mode="Markdown")
        await asyncio.sleep(5 * 60)

        await context.bot.send_message(chat_id=chat_id, text=t(chat_id, "resume"), parse_mode="Markdown")


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    get_state(chat_id)

    await update.message.reply_text(t(chat_id, "welcome"), parse_mode="Markdown")
    await update.message.reply_text(t(chat_id, "choose_lang"), reply_markup=lang_keyboard())
    await update.message.reply_text(t(chat_id, "menu_title"), reply_markup=main_menu(chat_id))


async def commands_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text(t(chat_id, "cmds"), parse_mode="Markdown")


async def lang_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    st = get_state(chat_id)
    if context.args and context.args[0] in ("fa", "en"):
        st["lang"] = context.args[0]
        await update.message.reply_text(t(chat_id, "lang_set_fa") if st["lang"] == "fa" else t(chat_id, "lang_set_en"))
        await update.message.reply_text(t(chat_id, "menu_title"), reply_markup=main_menu(chat_id))
    else:
        await update.message.reply_text(t(chat_id, "choose_lang"), reply_markup=lang_keyboard())


async def startstudy_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    st = get_state(chat_id)

    if st["task"] and not st["task"].done():
        await update.message.reply_text(t(chat_id, "running"))
        return

    st["task"] = asyncio.create_task(study_cycle(context, chat_id))
    await update.message.reply_text(t(chat_id, "started"))


async def stopstudy_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    st = get_state(chat_id)

    if st["task"] and not st["task"].done():
        st["task"].cancel()
        st["task"] = None
        await update.message.reply_text(t(chat_id, "stopped"))
    else:
        await update.message.reply_text(t(chat_id, "not_running"))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    chat_id = query.message.chat_id
    st = get_state(chat_id)

    data = query.data

    if data == "lang_fa":
        st["lang"] = "fa"
        await query.message.reply_text(TEXTS["fa"]["lang_set_fa"])
        await query.message.reply_text(TEXTS["fa"]["menu_title"], reply_markup=main_menu(chat_id))
        return

    if data == "lang_en":
        st["lang"] = "en"
        await query.message.reply_text(TEXTS["en"]["lang_set_en"])
        await query.message.reply_text(TEXTS["en"]["menu_title"], reply_markup=main_menu(chat_id))
        return

    if data == "menu_lang":
        await query.message.reply_text(t(chat_id, "choose_lang"), reply_markup=lang_keyboard())
        return

    if data == "menu_cmds":
        await query.message.reply_text(t(chat_id, "cmds"), parse_mode="Markdown")
        return

    if data == "menu_start":
        # Reuse logic
        if st["task"] and not st["task"].done():
            await query.message.reply_text(t(chat_id, "running"))
            return
        st["task"] = asyncio.create_task(study_cycle(context, chat_id))
        await query.message.reply_text(t(chat_id, "started"))
        return

    if data == "menu_stop":
        if st["task"] and not st["task"].done():
            st["task"].cancel()
            st["task"] = None
            await query.message.reply_text(t(chat_id, "stopped"))
        else:
            await query.message.reply_text(t(chat_id, "not_running"))
        return


def build_app():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("commands", commands_cmd))
    app.add_handler(CommandHandler("lang", lang_cmd))
    app.add_handler(CommandHandler("startstudy", startstudy_cmd))
    app.add_handler(CommandHandler("stopstudy", stopstudy_cmd))

    app.add_handler(CallbackQueryHandler(on_button))
    return app


if __name__ == "__main__":
    build_app().run_polling()