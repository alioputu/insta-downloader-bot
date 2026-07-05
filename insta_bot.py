import os
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), DummyHandler)
    server.serve_forever()

threading.Thread(target=run_dummy_server, daemon=True).start()

# Твой токен уже на месте!
TOKEN = "8890707320:AAFL9KvCzza2seZn7pHIp8VesPsw-KiJFCM"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Пришли мне ссылку на Reels или видео из Instagram, и я скачаю его для тебя. 🎬"
    )

async def download_video(url: str) -> str:
    ydl_opts = {
        'format': 'best',  # Качаем в лучшем качестве (видео + аудио вместе)
        'outtmpl': 'video_%(id)s.%(ext)s',  # Имя файла по ID видео
        'quiet': True,
        'no_warnings': True,
    }
    
    # Качаем в отдельном потоке, чтобы бот не «засыпал» во время загрузки
    loop = asyncio.get_event_loop()
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = await loop.run_in_executor(None, lambda: ydl.extract_info(url, download=True))
        filename = ydl.prepare_filename(info)
        return filename

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    
    # Проверяем ссылку
    if "instagram.com" not in url:
        await update.message.reply_text("Пожалуйста, отправь рабочую ссылку на Instagram. 📥")
        return
        
    status_msg = await update.message.reply_text("Начинаю скачивание... Подожди немного. ⏳")
    
    try:
        # Скачиваем файл на компьютер
        file_path = await download_video(url)
        
        # Отправляем видео файлом в Telegram
        await update.message.reply_video(video=open(file_path, 'rb'))
        
        # Удаляем временный файл с компа
        os.remove(file_path)
        await status_msg.delete()
        
    except Exception as e:
        print(f"Ошибка при скачивании: {e}")
        await status_msg.edit_text("Не удалось скачать видео. Возможно, профиль приватный или ссылка устарела. ❌")

def main():
    application = Application.builder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("Бот-загрузчик успешно запущен...")
    application.run_polling()

if __name__ == '__main__':
    main() 
