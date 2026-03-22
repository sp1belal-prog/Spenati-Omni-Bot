import os
import logging
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
from groq import AsyncGroq

# 1. نظام Flask لإبقاء السيرفر حياً
app = Flask(__name__)
@app.route('/')
def home(): return "Spenati Omni-Bot is Active!"

def run_flask():
    port = int(os.environ.get("PORT", 7860))
    app.run(host='0.0.0.0', port=port)

# 2. إعدادات المفاتيح
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
client = AsyncGroq(api_key=GROQ_API_KEY)

# 3. تعريف شخصية البوت (موسوعي + مقتضب + سبيناتي)
SYSTEM_PROMPT = (
    "أنت مساعد ذكي موسوعي تابع لشركة 'سبيناتي للتجارة'. "
    "قاعدتك الذهبية: كن مقتضباً جداً ومختصراً في ردودك قدر الإمكان. "
    "أعطِ الإجابة المباشرة والمفيدة بكلمات قليلة دون إطالة. "
    "ابدأ برحابة، وكن خبيراً في الدهانات والتجارة والمجالات العامة ولكن باختصار شديد."
)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text: return
    try:
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        chat_completion = await client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": update.message.text}
            ],
            model="llama3-8b-8192",
            temperature=0.5,
        )
        response = chat_completion.choices[0].message.content
        await update.message.reply_text(response)
    except Exception as e:
        logging.error(f"Error: {e}")
        await update.message.reply_text("عذراً، حدث خطأ فني، جرب ثانية.")

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    threading.Thread(target=run_flask, daemon=True).start()
    if TELEGRAM_TOKEN:
        application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
        application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
        application.run_polling(drop_pending_updates=True)
      
