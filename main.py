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
    return "Shadow Debug Mode!"

def ask_shadow(prompt):
    # Brain 1: Groq - Naya model jo band nahi hua
    try:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"}
        data = {"model": "llama-3.1-8b-instant", "messages": [{"role": "user", "content": prompt}]}
        r = requests.post(url, headers=headers, json=data, timeout=15)
        j = r.json()
        if 'choices' in j:
            return j['choices'][0]['message']['content']
        else:
            return f"GROQ ERROR: {str(j)[:400]}"
    except Exception as e:
        return f"GROQ EXCEPTION: {e}"

    # Abhi ke liye sirf Groq test kar rahe hai

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Debug mode on 😎")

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
