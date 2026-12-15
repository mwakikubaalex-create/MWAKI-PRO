import os
import requests
import random
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
PAIRS = ["XAU/USD", "EUR/USD"]
NL = chr(10)

def get_price(pair):
    try:
        if pair == "XAU/USD":
            r = requests.get("https://data-asg.goldprice.org/dbXRates/USD", timeout=10).json()
            return float(r['items'][0]['xauPrice'])
        else:
            r = requests.get("https://open.er-api.com/v6/latest/EUR", timeout=10).json()
            return float(r['rates']['USD'])
    except Exception as e:
        print("Error " + pair + ": " + str(e))
        return 0.0

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = "Karibu MWAKI PRO BOT" + NL + NL + "Tuma /signal kupata ishara 2" + NL + "Tuma /pairs kuona jozi"
    await update.message.reply_text(txt)

async def pairs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = "JOZI 2 TU:" + NL + NL + "XAU/USD - GOLD" + NL + "EUR/USD" + NL
    await update.message.reply_text(txt)

async def signal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "MWAKI PRO - ISHARA 2" + NL + NL
    for pair in PAIRS:
        price = get_price(pair)
        if price == 0.0:
            msg = msg + pair + " : Hakuna data sasa" + NL + NL
            continue
        direction = random.choice(["BUY", "SELL"])
        if direction == "BUY":
            tp = price * 1.002
            sl = price * 0.998
        else:
            tp = price * 0.998
            sl = price * 1.002
        if pair == "XAU/USD":
            msg = msg + pair + " - GOLD" + NL + "Bei: " + str(round(price, 2)) + NL + "Ishara: " + direction + NL + "TP: " + str(round(tp, 2)) + NL + "SL: " + str(round(sl, 2)) + NL + NL
        else:
            msg = msg + pair + NL + "Bei: " + str(round(price, 5)) + NL + "Ishara: " + direction + NL + "TP: " + str(round(tp, 5)) + NL + "SL: " + str(round(sl, 5)) + NL + NL
    msg = msg + "Wewe ndiyo unaamua kuingia trade au la."
    await update.message.reply_text(msg)

def main():
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("pairs", pairs))
    app.add_handler(CommandHandler("signal", signal))
    print("Bot inaanza...")
    app.run_polling()

if __name__ == "__main__":
    main()
