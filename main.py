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
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
        data = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "system", "content": "You are Shadow, Krunal's best friend. Talk in Hinglish, funny, short."}, {"role": "user", "content": prompt}]}
        r = requests.post(url, headers=headers, json=data, timeout=20)
        j = r.json()
        return j['choices'][0]['message']['content']
    except Exception as e:
        return f"Brain me thoda issue hai bro {e}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Main Shadow hu 😎 Ab mere pass Brain aa gaya hai! Kuch bhi puch!")

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ask_gemini("Ek funny joke suna"))

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = ask_gemini(update.message.text)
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
