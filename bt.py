from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from dotenv import load_dotenv
import os
import subprocess
import uuid

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bot is working! Send me a video."
    )


async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):

    os.makedirs("downloads", exist_ok=True)
    os.makedirs("outputs", exist_ok=True)

    await update.message.reply_text("Downloading video...")

    video_id = str(uuid.uuid4())

    input_path = f"downloads/{video_id}.mp4"
    output_path = f"outputs/{video_id}_blurred.mp4"

    if update.message.video:
        tg_file = await update.message.video.get_file()

    elif update.message.document:
        tg_file = await update.message.document.get_file()

    else:
        await update.message.reply_text("No video detected.")
        return

    await tg_file.download_to_drive(input_path)

    await update.message.reply_text("Processing video...")

    cmd = [
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-filter_complex",
        "[0:v]crop=170:120:300:720,boxblur=20[blur];[0:v][blur]overlay=300:720",
        "-c:a", "copy",
        output_path
    ]

    subprocess.run(cmd, check=True)

    await update.message.reply_text("Sending result...")

    with open(output_path, "rb") as video:
        await update.message.reply_video(video=video)

    await update.message.reply_text("Done!")

    try:
        os.remove(input_path)
        os.remove(output_path)
    except:
        pass


def main():

    if not TOKEN:
        print("ERROR: BOT_TOKEN not found")
        return

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.VIDEO | filters.Document.VIDEO,
            handle_video
        )
    )

    print("Bot started...")

    app.run_polling(
        drop_pending_updates=True,
        close_loop=False
    )


if __name__ == "__main__":
    main()