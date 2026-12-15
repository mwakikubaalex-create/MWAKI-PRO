import os
import requests
from flask import Flask
from threading import Thread
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")

PAIRS = [
    ("GOLD", "GC=F"),
    ("EUR/USD", "EURUSD=X"),
    ("GBP/JPY", "GBPJPY=X"),
    ("BTC/USD", "BTC-USD"),
]

# KEEP ALIVE KWA RENDER
app = Flask('')
@app.route('/')
def home():
    return "MWAKI-PRO BOT IS LIVE"
def run():
    app.run(host='0.0.0.0', port=8080)
def keep_alive():
    t = Thread(target=run)
    t.start()

def get_rsi(symbol):
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=1d&interval=5m"
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10).json()
        closes = r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
        closes = [c for c in closes if c is not None][-30:]
        if len(closes) < 15:
            return 50, 0
        gains = sum(max(closes[i]-closes[i-1], 0) for i in range(1, len(closes)))
        losses = sum(max(closes[i-1]-closes[i], 0) for i in range(1, len(closes)))
        if losses == 0:
            return 70, closes[-1]
        rs = gains / losses
        rsi = 100 - (100 / (1 + rs))
        return rsi, closes[-1]
    except:
        return 50, 0

def get_signal(rsi):
    if rsi >= 70:
        return "🔴 SELL"
    if rsi <= 30:
        return "🟢 BUY"
    return "🟡 WAIT"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "🔥 **Karibu MWAKI-PRO**\n"
        "💹 Bot Masoko Yote - M5\n\n"
        "Amri:\n"
        "/signal - Pata Ishara\n"
        "/start - Anza"
    )
    await update.message.reply_text(msg, parse_mode="Markdown")

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "📊 **MWAKI-PRO SIGNALS (M5)**\n\n"
    for name, symbol in PAIRS:
        rsi, price = get_rsi(symbol)
        sig = get_signal(rsi)
        text += f"{name} | {sig} | {price:.2f} | RSI {rsi:.1f}\n"
    text += "\n⚠️ Sio ushauri wa kifedha"
    await update.message.reply_text(text, parse_mode="Markdown")

if __name__ == "__main__":
    keep_alive()
    app_bot = ApplicationBuilder().token(BOT_TOKEN).build()
    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(CommandHandler("signal", signal))
    print("MWAKI-PRO BOT STARTED")
    app_bot.run_polling()
