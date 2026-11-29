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
    return "Shadow is alive! 3 Brains Active!"

def ask_groq(prompt):
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
    data = {"model": "llama-3.3-70b-versatile", "messages": [{"role": "system", "content": "You are Shadow, Krunal's best friend. Talk in Hinglish, funny, short."}, {"role": "user", "content": prompt}]}
    r = requests.post(url, headers=headers, json=data, timeout=15)
    j = r.json()
    return j['choices'][0]['message']['content']

def ask_gemini(prompt, model):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_KEY}"
    data = {"contents": [{"parts": [{"text": f"You are Shadow, Krunal's best friend. Talk in Hinglish, funny, short. User says: {prompt}"}]}]}
    r = requests.post(url, json=data, timeout=15)
    j = r.json()
    return j['candidates'][0]['content']['parts'][0]['text']

def ask_shadow(prompt):
    # Brain 1: Groq
    try:
        print("Trying Groq...")
        return ask_groq(prompt)
    except Exception as e:
        print("Groq failed:", e)
    # Brain 2: Gemini 1.5
    try:
        print("Trying Gemini 1.5...")
        return ask_gemini(prompt, "gemini-1.5-flash")
    except Exception as e:
        print("Gemini 1.5 failed:", e)
    # Brain 3: Gemini 2.0
    try:
        print("Trying Gemini 2.0...")
        return ask_gemini(prompt, "gemini-2.0-flash")
    except Exception as e:
        print("All brains failed:", e)
        return f"Yaar 3no brain down hai abhi 😅 {e}"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Main Shadow hu 😎 Ab mere paas 3 Brains hai - Groq + Gemini 1.5 + Gemini 2.0! Kuch bhi puch!")

async def joke(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(ask_shadow("Ek funny joke suna"))

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = ask_shadow(update.message.text)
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
