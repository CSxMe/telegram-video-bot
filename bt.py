import os
import logging
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters, CommandHandler
import yt_dlp

# Replace with your token from @BotFather
BOT_TOKEN = '8666298238:AAF8XRFVQzrMSBGVJZEB7iafhyH2YHqvyCw'

# Set up basic logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Greets the user and explains the bot's function."""
    await update.message.reply_text("Send me a TikTok link and I'll send you the video without a watermark!")

async def download_tiktok(url):
    """Downloads the TikTok video without a watermark using yt-dlp."""
    ydl_opts = {
        'format': 'bestvideo+bestaudio/best',
        'outtmpl': 'downloads/%(id)s.%(ext)s',  # Saves files in a 'downloads' folder
        'quiet': True,
        'no_warnings': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        file_path = ydl.prepare_filename(info)
        return file_path

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Processes incoming messages for TikTok links."""
    text = update.message.text
    if "tiktok.com" in text:
        msg = await update.message.reply_text("⏳ Processing your video...")
        try:
            # Download the video
            file_path = await download_tiktok(text)
            
            # Send the video back to the user
            with open(file_path, 'rb') as video:
                await update.message.reply_video(video=video, caption="Here is your video!")
            
            # Clean up: remove the file from your server after sending
            os.remove(file_path)
            await msg.delete()
            
        except Exception as e:
            logging.error(f"Error: {e}")
            await update.message.reply_text("Sorry, I couldn't process that video. Make sure the link is correct.")
    else:
        await update.message.reply_text("Please send a valid TikTok link.")

if __name__ == '__main__':
    # Ensure the downloads directory exists
    if not os.path.exists('downloads'):
        os.makedirs('downloads')

    application = ApplicationBuilder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    print("Bot is starting...")
    application.run_polling()