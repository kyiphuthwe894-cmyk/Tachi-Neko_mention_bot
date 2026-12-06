import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

logging.basicConfig(level=logging.INFO)

members = set()

async def register(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    members.add(user.id)
    await update.message.reply_text(
        f"✅ {user.first_name} registered!"
    )

async def all_members(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in members:
        members.add(update.effective_user.id)

    if not members:
        await update.message.reply_text("No members registered yet.")
        return

    mentions = []
    for user_id in members:
        mentions.append(f'<a href="tg://user?id={user_id}">Member</a>')

    await update.message.reply_text(
        "📢 Everyone!\n" + " ".join(mentions),
        parse_mode="HTML"
    )

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🐱 Tachi-Neko Mention Bot is ready!\n"
        "Use /register to register and /all to mention everyone."
    )

def main():
    token = os.environ["BOT_TOKEN"]
    app = ApplicationBuilder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("register", register))
    app.add_handler(CommandHandler("all", all_members))

    app.run_polling()

if __name__ == "__main__":
    main()

