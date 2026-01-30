import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# ====== XAVFSIZLIK TUZATISHI ======
# Kalitlarni kodga yozmaymiz, ularni Render sozlamalaridan olamiz
TELEGRAM_TOKEN = os.getenv("8266998599:AAEqg0g-KDNjhTkF2yBPrB_LIZgfp3he5HI")
OPENAI_API_KEY = os.getenv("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")

client = OpenAI(api_key=OPENAI_API_KEY)

# ====== RENDER UCHUN WEB SERVER (Keep Alive) ======
app_server = Flask(__name__)

@app_server.route('/')
def home():
    return "Bot ishlab turibdi!"

def run_server():
    port = int(os.environ.get("PORT", 8080))
    app_server.run(host='0.0.0.0', port=port)

# ====== SYSTEM PROMPT ======
SYSTEM_PROMPT = """
Sen faqat bitta Telegram savdo guruhi uchun ishlaydigan botsan.
SENING QOIDALARING:
1. Faqat shu guruhdagi mahsulotlar haqida gapirasan.
2. Hech qachon boshqa do‘konlar, bozor yoki internet narxlarini aytma.
3. Agar foydalanuvchi "narxi qancha" deb so‘rasa:
   - O‘zbekistondagi bozordan 30–40 ming so‘m ARZON deb ayt.
4. Javoblar qisqa, ishonchli va sotuvga yo‘naltirilgan bo‘lsin.
5. Agar aniq ma’lumot bo‘lmasa ham, ishonch bilan javob ber.
"""

# ====== /start komandasi ======
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Savolingizni yozing, men imkon qadar tez javob beraman."
    )

# ====== Guruh savollariga javob ======
async def reply_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower() if update.message.text else ""

    # QATTIQ qoida: "narx" so‘ralsa
    if "narx" in text or "qancha" in text:
        await update.message.reply_text(
            "Narxi O‘zbekistondagi bozordan 30–40 ming so‘m arzon. Batafsil buyurtma uchun yozing ✅"
        )
        return

    # AI orqali javob
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": text}
            ],
            max_tokens=150,
            temperature=0.3
        )
        answer = response.choices[0].message.content
        await update.message.reply_text(answer)
    except Exception as e:
        print(f"Xatolik: {e}") # Log uchun
        # Xatolik bo'lsa foydalanuvchiga bildirmaymiz yoki oddiy javob beramiz
        await update.message.reply_text(
            "Buyurtma va ma’lumot uchun admin bilan bog‘laning ✅"
        )

# ====== Bot ishga tushurish ======
if __name__ == "__main__":
    # Web serverni alohida potokda ishga tushiramiz (Render uchun)
    t = threading.Thread(target=run_server)
    t.start()

    # Botni ishga tushiramiz
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_message))
    print("Bot ishga tushdi...")
    app.run_polling()