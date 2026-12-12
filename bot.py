import os
import requests
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
NAIF_KEY = os.getenv("NAIF_KEY")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت إشارات الذهب ❤️\n"
        "سأرسل لك: شراء أو بيع أو انتظار.\n"
        "الإشارات تجريبية وليست مضمونة."
    )

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        url = "https://api.naif.ae/api/v1/candles"
        headers = {"Authorization": f"Bearer {NAIF_KEY}"}
        params = {
            "symbol": "XAUUSD",
            "resolution": "1",
            "countback": "20"
        }

        response = requests.get(
            url, headers=headers, params=params, timeout=15
        )
        response.raise_for_status()
        data = response.json()

        candles = data.get("data", data)
        if isinstance(candles, dict):
            candles = candles.get("candles", [])

        if len(candles) < 10:
            await update.message.reply_text("لا توجد شموع كافية للتحليل.")
            return

        closes = [
            float(c.get("close", c.get("c")))
            for c in candles
        ]

        short_avg = sum(closes[-5:]) / 5
        long_avg = sum(closes[-10:]) / 10

        if short_avg > long_avg:
            result = "شراء محتمل"
        elif short_avg < long_avg:
            result = "بيع محتمل"
        else:
            result = "انتظار"

        await update.message.reply_text(
            f"إشارة الذهب: {result}\n"
            f"متوسط آخر 5 شموع: {short_avg:.2f}\n"
            f"متوسط آخر 10 شموع: {long_avg:.2f}\n"
            "تنبيه: تحليل تجريبي وليس توصية مضمونة.\n"
            "Prices from naif.ae"
        )

    except Exception:
        await update.message.reply_text(
            "تعذر جلب بيانات الذهب الآن. حاول لاحقاً."
        )

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("signal", signal))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
