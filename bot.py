import telebot
from telebot import types
import sqlite3
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

TOKEN = "9018615346:AAHe5kXiFjQxxclkgv-XEcLq1vXfDH_5d1Y"
bot = telebot.TeleBot(TOKEN)

# Render uchun kichik veb-server (port ochiq turishi uchun)
class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot 24/7 ishlayapti!")

def run_web():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), SimpleHandler)
    server.serve_forever()

threading.Thread(target=run_web, daemon=True).start()

# Bazani tayyorlash
with sqlite3.connect("baza.db") as conn:
    conn.execute("""
    CREATE TABLE IF NOT EXISTS vazifalar (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nomi TEXT
    )
    """)

# Pastki tugmalarni yasash funksiyasi
def asosiy_menyu():
    tugmalar = types.ReplyKeyboardMarkup(resize_keyboard=True)
    tugma1 = types.KeyboardButton("📋 Vazifalar ro'yxati")
    tugma2 = types.KeyboardButton("➕ Vazifa qo'shish")
    tugma3 = types.KeyboardButton("🗑️ Vazifani o'chirish")
    tugmalar.add(tugma1)
    tugmalar.add(tugma2, tugma3)
    return tugmalar

# /start buyrug'i
@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        "Salom! Pastdagi tugmalardan birini tanlang:",
        reply_markup=asosiy_menyu()
    )

# 1. Ro'yxat tugmasi bosilganda
@bot.message_handler(func=lambda m: m.text == "📋 Vazifalar ro'yxati")
def royxat(message):
    with sqlite3.connect("baza.db") as conn:
        qatorlar = conn.execute("SELECT * FROM vazifalar").fetchall()
    if not qatorlar:
        bot.send_message(message.chat.id, "Hozircha vazifalar yo'q.", reply_markup=asosiy_menyu())
    else:
        javob = "📋 Sizning vazifalaringiz:\n\n"
        for tartib, qator in enumerate(qatorlar, start=1):
            javob += f"{tartib}. {qator[1]} (ID: {qator[0]})\n"
        bot.send_message(message.chat.id, javob, reply_markup=asosiy_menyu())

# 2. Qo'shish tugmasi bosilganda
@bot.message_handler(func=lambda m: m.text == "➕ Vazifa qo'shish")
def qoshish_sorash(message):
    xabar = bot.send_message(message.chat.id, "✍️ Yangi vazifa matnini yozib yuboring:")
    bot.register_next_step_handler(xabar, qoshish_saqlash)

def qoshish_saqlash(message):
    with sqlite3.connect("baza.db") as conn:
        conn.execute("INSERT INTO vazifalar (nomi) VALUES (?)", (message.text,))
    bot.send_message(message.chat.id, f"✅ Saqlandi: {message.text}", reply_markup=asosiy_menyu())

# 3. O'chirish tugmasi bosilganda
@bot.message_handler(func=lambda m: m.text == "🗑️ Vazifani o'chirish")
def ochir_sorash(message):
    xabar = bot.send_message(message.chat.id, "🔢 O'chirmoqchi bo'lgan vazifaning ID raqamini yozing:")
    bot.register_next_step_handler(xabar, ochir_bajarish)

def ochir_bajarish(message):
    with sqlite3.connect("baza.db") as conn:
        conn.execute("DELETE FROM vazifalar WHERE id = ?", (message.text,))
    bot.send_message(message.chat.id, f"🗑️ ID {message.text} vazifa o'chirildi!", reply_markup=asosiy_menyu())

print("🤖 Tugmali bot Render serverida ishga tushdi!")
bot.infinity_polling()
