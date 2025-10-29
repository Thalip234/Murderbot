import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

logging.basicConfig(level=logging.INFO)

# Read your token from an environment variable on Render
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    raise RuntimeError("BOT_TOKEN is not set. Add it as an env var on Render.")

# Simple demo catalog. Later you can replace file_id=None with real Telegram file_ids.
CATALOG = [
    {"id": "s1e1", "title": "Episode 1 — Pilot",   "caption": "S1E1 — The beginning.", "file_id": None},
    {"id": "s1e2", "title": "Episode 2 — Trouble", "caption": "S1E2 — Getting spicy.",  "file_id": None},
]

def build_menu():
    kb = [[InlineKeyboardButton(i["title"], callback_data=f"play:{i['id']}")] for i in CATALOG]
    kb.append([InlineKeyboardButton("About", callback_data="about")])
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Choose an episode:", reply_markup=build_menu())

async def about_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await q.edit_message_text("This is my series bot. Use /start to browse again.")

async def play_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    ep_id = q.data.split(":", 1)[1]
    item = next((x for x in CATALOG if x["id"] == ep_id), None)
    if not item:
        await q.edit_message_text("Episode not found.")
        return

    # For first deploy on Render we just send text. Later, replace with send_video using cached file_id.
    await context.bot.send_message(
        chat_id=q.message.chat_id,
        text=f"{item['title']}\n\n{item['caption']}\n\n(Media not yet uploaded. Use /howto to attach real files.)"
    )

    kb = [[InlineKeyboardButton("Back", callback_data="back"), InlineKeyboardButton("Share", switch_inline_query=item["title"])]]
    await context.bot.send_message(chat_id=q.message.chat_id, text="Options:", reply_markup=InlineKeyboardMarkup(kb))

async def back_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    await q.message.reply_text("Choose an episode:", reply_markup=build_menu())

async def howto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "To attach real media:\n"
        "1) Run Murderbot.py locally once with code that sends a video from disk.\n"
        "2) After sending, read msg.video.file_id from the response and save it.\n"
        "3) Put that file_id into CATALOG for the episode.\n"
        "4) Commit and redeploy to Render. From then on it streams from Telegram cache."
    )
    await update.message.reply_text(text)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("howto", howto))
    app.add_handler(CallbackQueryHandler(play_callback, pattern=r"^play:"))
    app.add_handler(CallbackQueryHandler(about_cb, pattern="^about$"))
    app.add_handler(CallbackQueryHandler(back_callback, pattern="^back$"))
    logging.info("Bot starting polling...")
    app.run_polling()

if __name__ == "__main__":
    main()
