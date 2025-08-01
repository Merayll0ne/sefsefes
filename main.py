from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

# Словарь для хранения связи между пользователем и группой
user_context = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет! Я — бот-посредник. Используй /msg в группе, чтобы отправить сообщение.")

async def msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.chat.type not in ["group", "supergroup"]:
        return

    if not context.args or len(context.args) < 2:
        await update.message.reply_text("Используй команду так: /msg @username текст")
        return

    target_username = context.args[0]
    message_text = " ".join(context.args[1:])
    sender = update.message.from_user

    if not target_username.startswith("@"):
        await update.message.reply_text("Пожалуйста, укажи username с @")
        return

    try:
        user_context[target_username.lower()] = update.message.chat_id

        await context.bot.send_message(
            chat_id=target_username,
            text=f"📨 Сообщение от {sender.full_name} из группы:\n\n{message_text}"
        )

        await update.message.reply_text(f"✅ Сообщение отправлено {target_username}")
    except Exception as e:
        await update.message.reply_text("❌ Не удалось отправить сообщение. Возможно, пользователь не начал чат с ботом.")

async def private_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.message.from_user
    username = f"@{user.username}".lower()
    text = update.message.text

    if username in user_context:
        group_chat_id = user_context[username]
        await context.bot.send_message(
            chat_id=group_chat_id,
            text=f"💬 Ответ от {user.full_name} (@{user.username}):\n\n{text}"
        )
    else:
        await update.message.reply_text("❗ Я не знаю, куда отправить сообщение. Получи сначала сообщение из группы.")

def main():
    import os
    TOKEN = os.getenv("BOT_TOKEN")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("msg", msg))
    app.add_handler(MessageHandler(filters.TEXT & filters.ChatType.PRIVATE, private_reply))

    print("✅ Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
