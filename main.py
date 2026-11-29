import os
import requests
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GROQ_KEY = os.getenv("GROQ_API_KEY")

app = Flask(__name__)

@app.route('/')
def home():
    return "Shadow is alive!"

def ask_gemini(prompt):
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
        data = {"contents": [{"parts": [{"text": f"You are Shadow, Krunal's best friend. Talk in Hinglish (Hindi + English mix), funny, short, like a real friend. User says: {prompt}"}]}]}
        r = requests.post(url, json=data, timeout=20)
        return r.json()['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        return f"Brain me thoda issue hai bro 😅 {e}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Main Shadow hu 😎 Ab mere paas Brain aa gaya hai! Kuch bhi puch!")

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ask_gemini("ek funny joke suna"))

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    reply = ask_gemini(text)
    await update.message.reply_text(reply)

def run_bot():
    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(CommandHandler("joke", joke))
    bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    bot.run_polling()

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    run_bot()
