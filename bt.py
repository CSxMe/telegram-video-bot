from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv
import os

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Bot is working! Send me a video.")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Downloading video...")

    os.makedirs("downloads", exist_ok=True)

    if update.message.video:
        tg_file = await update.message.video.get_file()
        file_path = "downloads/input_video.mp4"

    elif update.message.document:
        tg_file = await update.message.document.get_file()
        file_name = update.message.document.file_name or "input_video.mp4"
        file_path = f"downloads/{file_name}"

    else:
        await update.message.reply_text("No video detected.")
        return

    await tg_file.download_to_drive(file_path)

    await update.message.reply_text(f"Video downloaded successfully:\n{file_path}")

def main():
    if not TOKEN:
        print("ERROR: BOT_TOKEN not found in .env file")
        return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.VIDEO, handle_video))

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()