import os, requests, threading, re, time, json
from datetime import datetime, timedelta
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")
GROQ_KEY = os.getenv("GROQ_API_KEY")

app = Flask(__name__)
@app.route('/')
def home():
    return "Shadow V2 Live!"

# --- MEMORY ---
# User ki baatein is file me save hongi
MEMORY_FILE = "memory.json"
memory = {}
try:
    with open(MEMORY_FILE, "r") as f:
        memory = json.load(f)
except:
    memory = {}

def save_memory():
    try:
        with open(MEMORY_FILE, "w") as f:
            json.dump(memory, f)
    except:
        pass

def get_user_memory(user_id):
    return memory.get(str(user_id), "")

def add_memory(user_id, text):
    uid = str(user_id)
    old = memory.get(uid, "")
    low = text.lower()
    # Ab spelling mistake se farak nahi padega - pasand wali har baat yaad rahegi
    if any(w in low for w in ["pasand", "mujhe", "muje", "mujhe", "mera", "meri", "i like", "i love", "i am", "my name", "cricket", "biryani", "football"]):
        if text not in old:
            memory[uid] = (old + "\n" + text)[-2000:]
            save_memory()

def ask_shadow(prompt, user_id):
    user_mem = get_user_memory(user_id)
    system = f"Tu Shadow hai, Krunal ka best friend. Hinglish me, funny aur chill baat kar. Krunal ke baare me yaad rakhi hui baatein: {user_mem}. Agar naam puche toh Krunal bol."
    full_prompt = f"{system}\nUser: {prompt}\nShadow:"

    # Brain 1: Groq
    try:
        r = requests.post("https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {GROQ_KEY}", "Content-Type": "application/json"},
            json={"model": "openai/gpt-oss-20b", "messages": [{"role": "user", "content": full_prompt}]}, timeout=20)
        j = r.json()
        if 'choices' in j:
            return j['choices'][0]['message']['content']
    except:
        pass

    # Brain 2: Gemini
    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
        r = requests.post(url, json={"contents": [{"parts": [{"text": full_prompt}]}]}, timeout=20)
        j = r.json()
        if 'candidates' in j:
            return j['candidates'][0]['content']['parts'][0]['text']
    except:
        pass

    return "Yaar thoda network issue hai, fir se bhej 😅"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hey Krunal! Main Shadow V2 hu 😎\n\nAb main 3 kaam kar sakta hu:\n1. 🧠 Teri baatein yaad rakhunga\n2. 🎨 Image bana dunga - bas bol 'image banao ...'\n3. ⏰ Reminder laga dunga - bol 'remind me in 10 minutes ...'\n\nTry kar!")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id
    lower = text.lower()

    # --- 3. REMINDER ---
    # Jaise: "remind me in 10 minutes to drink water" ya "remind me in 1 hour to call mom"
    m = re.search(r'remind me in (\d+)\s*(minute|minutes|min|hour|hours|second|seconds)', lower)
    if m or "reminder" in lower or "yaad dila" in lower:
        if m:
            num = int(m.group(1))
            unit = m.group(2)
            seconds = num * 60 if "min" in unit else num * 3600 if "hour" in unit else num
            # Reminder ka text nikalo
            task = re.sub(r'remind me in .*?to ', '', text, flags=re.I)
            if task == text:
                task = "Tera kaam!"
            await update.message.reply_text(f"Done bro! ⏰ {num} {unit} baad main yaad dila dunga: {task}")

            async def do_remind():
                await asyncio.sleep(seconds)
                await context.bot.send_message(chat_id=update.effective_chat.id, text=f"⏰ REMINDER Krunal! {task}")
            import asyncio
            asyncio.create_task(do_remind())
            return
        else:
            await update.message.reply_text("Aise bol: `remind me in 10 minutes to drink water`")
            return

    # --- 2. IMAGE ---
    if any(w in lower for w in ["image banao", "photo banao", "image bana", "draw", "generate image", "picture banao"]):
        prompt = text
        for w in ["image banao", "photo banao", "image bana", "picture banao", "draw", "generate image"]:
            prompt = prompt.replace(w, "").strip()
        if not prompt:
            prompt = "cool anime boy"
        await update.message.reply_text(f"🎨 Bana raha hu... `{prompt}`")
        try:
            # Free image API
            url = f"https://image.pollinations.ai/prompt/{requests.utils.quote(prompt)}?width=1024&height=1024&seed=42&nologo=true"
            await update.message.reply_photo(photo=url, caption=f"Ho gaya Krunal! 😎\nPrompt: {prompt}")
        except Exception as e:
            await update.message.reply_text(f"Image me issue aa gaya: {e}")
        return

        # --- 1. MEMORY + CHAT ---
    # Agar user apni pasand puch raha hai, toh seedha memory se jawab do, AI se nahi
    if "kya pasand" in lower or "what do i like" in lower or "mujhe kya" in lower:
        mem = get_user_memory(user_id)
        if mem.strip():
            await update.message.reply_text(f"Tujhe ye pasand hai Krunal, maine yaad rakha hai 😎:\n{mem}")
            return
        else:
            await update.message.reply_text("Abhi tak tune kuch bataya hi nahi, bata kya pasand hai tujhe?")
            return

    add_memory(user_id, text)
    reply = ask_shadow(text, user_id)
    await update.message.reply_text(reply)

def run_bot():
    bot = Application.builder().token(TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
    bot.run_polling()

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=10000), daemon=True).start()
    run_bot()
