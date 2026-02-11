import telebot
import os
import sqlite3

TOKEN = os.getenv("TOKEN")
bot = telebot.TeleBot(TOKEN)

# Database
conn = sqlite3.connect("movies.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS movies (
    code TEXT PRIMARY KEY,
    file_id TEXT
)
""")
conn.commit()

# Kanalga video tashlanganda
@bot.channel_post_handler(content_types=['video'])
def save_movie(message):
    file_id = message.video.file_id

    cursor.execute("SELECT COUNT(*) FROM movies")
    count = cursor.fetchone()[0]
    code = str(count + 100)

    cursor.execute("INSERT INTO movies (code, file_id) VALUES (?, ?)", (code, file_id))
    conn.commit()

    bot.send_message(message.chat.id, f"🎬 Kino kodi: {code}")

# Foydalanuvchi kod yozsa
@bot.message_handler(func=lambda message: True)
def send_movie(message):
    code = message.text.strip()

    cursor.execute("SELECT file_id FROM movies WHERE code=?", (code,))
    result = cursor.fetchone()

    if result:
        bot.send_video(message.chat.id, result[0])
    else:
        bot.send_message(message.chat.id, "❌ Kino topilmadi")

bot.polling()
