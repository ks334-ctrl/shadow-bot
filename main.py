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
    return "Shadow is Live!"

def ask_shadow(prompt):
    system = "Tu Shadow hai, Krunal ka best friend. Hinglish me baat kar, funny aur chill reh. Krunal ka naam Krunal hai. Agar koi naam puche toh bol Krunal."
    full_prompt = f"{system}\nUser: {prompt}\nShadow:"

    # Brain 1: Groq (Naya model)
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={"model": "openai/gpt-oss-20b", "messages": [{"role": "user", "content": full_prompt}]}, timeout=15)
        j = r.json()
        if 'choices' in j:
            return j['choices'][0]['message']['content']
    except:
        pass

    # Brain 2: Gemini
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
        r = requests.post(url, json={"contents": [{"parts": [{"text": full_prompt}]}]}, timeout=15)
        j = r.json()
        if 'candidates' in j:
            return j['candidates'][0]['content']['parts'][0]['text']
    except:
        pass

    return "Yaar thoda network issue hai, fir se bhej 😅"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Main Shadow hu 😎 Ab mere saath baat kar!")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = ask_shadow(update.message.text)
    await update.message.reply_text(reply)

def run_bot():
    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    bot.run_polling()

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    run_bot()
