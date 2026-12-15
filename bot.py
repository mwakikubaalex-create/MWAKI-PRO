import os
import requests
import random
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

PAIRS = ["XAU/USD", "EUR/USD", "GBP/USD", "USD/JPY", "BTC/USD"]

def get_price(pair):
    try:
        if pair == "XAU/USD":
            r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", timeout=10).json()
            # goldprice inatoa bei kwa ounce 1
            return float(r['items'][0]['xauPrice'])
        elif pair == "BTC/USD":
            r = requests.get("https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT", timeout=10).json()
            return float(r['price'])
        else:
            base = pair.split("/")[0]
            quote = pair.split("/")[1]
            if quote == "USD":
                r = requests.get(f"https://open.er-api.com/v6/latest/{base}", timeout=10).json()
                return float(r['rates']['USD'])
            else: # USD/JPY
                r = requests.get(f"https://open.er-api.com/v6/latest/USD", timeout=10).json()
                return float(r['rates']['JPY'])
    except Exception as e:
        print(f"Error {pair}: {e}")
        return 0.0

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 Karibu MWAKI PRO BOT 🔥\n\n"
        "Tuma /signal kupata ishara\n"
        "Tuma /pairs kuona jozi"
    )

async def pairs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "📊 JOZI ZINAZOPATIKANA:\n\n"
    for p in PAIRS:
        text += f"• {p}\n"
    await update.message.reply_text(text)

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "🔥 MWAKI PRO - ISHARA ZOTE 🔥\n\n"
    for pair in PAIRS:
        price = get_price(pair)
        if price == 0.0:
            msg += f"{pair} : Soko limefungwa / Hakuna data sasa\n\n"
            continue

        direction = random.choice(["BUY ⬆️", "SELL ⬇️"])
        if direction.startswith("BUY"):
            tp = price * 1.002
            sl = price * 0.998
        else:
            tp = price * 0.998
            sl = price * 1.002

        if pair == "USD/JPY":
            msg += f"📌 {pair}\nBei: {price:.2f}\nIshara: {direction}\nTP: {tp:.2f}\nSL: {sl:.2f}\n\n"
        elif pair == "XAU/USD" or pair == "BTC/USD":
            msg += f"📌 {pair}\nBei: {price:.2f}\nIshara: {direction}\nTP: {tp:.2f}\nSL: {sl:.2f}\n\n"
        else:
            msg += f"📌 {pair}\nBei: {price:.5f}\nIshara:
