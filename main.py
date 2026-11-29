from flask import Flask
import threading
flask_app = Flask(__name__)
@flask_app.route('/')
def home():
    return "Shadow Bot is alive!"
def run_web():
    flask_app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))
threading.Thread(target=run_web, daemon=True).start()
import os
import json
import random
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler

load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GROQ_KEY = os.getenv("GROQ_API_KEY")

MEMORY_FILE = "memory.json"
if os.path.exists(MEMORY_FILE):
    with open(MEMORY_FILE, "r") as f:
        memory = json.load(f)
else:
    memory = {}

def save_memory():
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f)

JOKES = [
    "Teacher: Kal homework kyu nahi kiya? Student: Sir, Shadow ne karne nahi diya 😂",
    "Krunal ka WiFi itna slow hai, ki Google bhi bolta hai 'bhai tu hi bata de' 😅",
    "Ek din Shadow ne mirror dekha, mirror toot gaya! Kyunki itna handsome tha 😎",
    "Pappu: Mummy, Shadow mera dost hai. Mummy: Toh padhai kaun karega? Pappu: Shadow hi 😂",
]

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Main Shadow hu 😎 /joke likh ke joke suno!")

async def joke_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(random.choice(JOKES))

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = str(update.message.from_user.id)
        user_msg = update.message.text
        user_msg_lower = user_msg.lower()

        if user_id not in memory:
            memory[user_id] = {"name": None, "history": []}

        if "mera naam kya hai" in user_msg_lower or "mera naam batao" in user_msg_lower or "mera naam kya" in user_msg_lower:
            name = memory[user_id].get("name")
            if name:
                await update.message.reply_text(f"Arre {name}! Tera naam kaise bhool sakta hu yaar! 😁 Tum toh mere best friend ho!")
            else:
                await update.message.reply_text("Arre, tune abhi tak bataya hi nahi! Bata na, tera naam kya hai?")
            return

        if "mera naam" in user_msg_lower and "hai" in user_msg_lower:
            name = user_msg.replace("Mera naam", "").replace("mera naam", "").replace("hai", "").replace("Hai", "").strip()
            name = name.split()[0] if name else ""
            name = name.capitalize()
            memory[user_id]["name"] = name
            save_memory()
            await update.message.reply_text(f"Done {name}! Yaad kar liya, ab kabhi nahi bhoolunga! 😎✨")
            return

        name = memory[user_id].get("name") or "dost"
        system_prompt = f"You are Shadow, a funny Hinglish friend. User's name is {name}. Reply in Hinglish, short and fun. Always remember his name is {name}."

        r = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={"model": "openai/gpt-oss-20b",
                  "messages": [
                      {"role": "system", "content": system_prompt},
                      {"role": "user", "content": user_msg}
                  ]},
            timeout=30
        )
        data = r.json()
        print(data)
        if "choices" not in data:
            await update.message.reply_text(f"Groq says: {data}")
            return
        reply = data["choices"][0]["message"]["content"]
        await update.message.reply_text(reply)
    except Exception as e:
        await update.message.reply_text(f"Shadow error: {e}")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start_cmd))
app.add_handler(CommandHandler("joke", joke_cmd))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
print("Shadow is running with MEMORY + JOKES...")
app.run_polling()
