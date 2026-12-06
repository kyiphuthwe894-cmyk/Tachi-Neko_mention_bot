import os
import json
import logging
from html import escape
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

DATA_FILE = "members.json"

def load_members():
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_members():
    with open(DATA_FILE, "w") as f:
        json.dump(members, f)

members = load_members()

async def remember_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat = update.effective_chat

    if not user or user.is_bot or not chat or chat.type == "private":
        return

    group_id = str(chat.id)
    user_id = str(user.id)

    if group_id not in members:
        members[group_id] = {}

    members[group_id][user_id] = user.first_name
    save_members()

async def all_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    group_id = str(chat.id)

    group_members = members.get(group_id, {})

    if not group_members:
        await update.message.reply_text(
            "No members recorded yet. Send a message first!"
        )
        return

    mentions = []
    for user_id, name in group_members.items():
        safe_name = escape(name)
        mentions.append(
            f'<a href="tg://user?id={user_id}">{safe_name}</a>'
        )

    await update.message.reply_text(
        "📢 Attention everyone!\n" + " ".join(mentions),
        parse_mode="HTML"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🐱 Tachi-Neko Mention Bot is ready!\nUse /all to mention members."
    )

def main():
    token = os.environ["BOT_TOKEN"]
    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("all", all_members))
    app.add_handler(
        MessageHandler(filters.ALL & ~filters.COMMAND, remember_member)
    )

    app.run_polling()

if __name__ == "__main__":
    main()

