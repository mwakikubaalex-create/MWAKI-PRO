import os, time, threading, requests
from flask import Flask
from datetime import datetime

app = Flask(__name__)
TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send(msg):
    try:
        r = requests.get(f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={msg}&parse_mode=HTML", timeout=15)
        print(f"Telegram: {r.status_code}", flush=True)
    except Exception as e:
        print(f"Send fail: {e}", flush=True)

def get_binance(symbol):
    try:
        r = requests.get(f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=5m&limit=30", timeout=15).json()
        if not isinstance(r, list):
            print(f"Binance {symbol} error: {r}", flush=True)
            return None
        closes = [float(x[4]) for x in r]
        gains = sum(max(closes[i]-closes[i-1], 0) for i in range(1, len(closes)))
        losses = sum(max(closes[i-1]-closes[i], 0) for i in range(1, len(closes)))
        rsi = 70 if losses == 0 else 100 - (100 / (1 + (gains/losses)))
        ema = sum(closes[-20:]) / 20
        return rsi, closes[-1], ema
    except Exception as e:
        print(f"Binance {symbol} fail: {e}", flush=True)
        return None

def check_all():
    now = datetime.now().strftime("%H:%M")
    print(f"Checking... {now}", flush=True)
    datas = {}
    for sym, key in [("EURUSDT","EUR/USD"),("GBPUSDT","GBP/USD"),("AUDUSDT","AUD/USD"),("PAXGUSDT","XAU/USD")]:
        d = get_binance(sym)
        if d: datas[key] = d
    if not datas:
        print("Hakuna data Binance", flush=True)
        return
    for name, (rsi, price, ema) in datas.items():
        pip = 1.0 if "XAU" in name else 0.0001
        tp_d = 3.30 if "XAU" in name else 0.0030
        sl_d = 3.10 if "XAU" in name else 0.0020
        if rsi < 30 and price > ema:
            conf = min(int(70 + (30 - rsi)), 92)
            send(f"🟢 <b>BUY - {name} M5</b>\n\nBei: {price:.4f}\nRSI: {rsi:.1f}\n🎯 TP: {price+tp_d:.4f}\n🛑 SL: {price-sl_d:.4f}\n🔥 Confidence: {conf}%\n🕒 Muda: {now}\n\nMWAKI-PRO")
        elif rsi > 70 and price < ema:
            conf = min(int(70 + (rsi - 70)), 92)
            send(f"🔴 <b>SELL - {name} M5</b>\n\nBei: {price:.4f}\nRSI: {rsi:.1f}\n🎯 TP: {price-tp_d:.4f}\n🛑 SL: {price+sl_d:.4f}\n🔥 Confidence: {conf}%\n🕒 Muda: {now}\n\nMWAKI-PRO")
        else:
            print(f"WAIT {name} RSI {rsi:.1f}", flush=True)
    # EUR/GBP
    if "EUR/USD" in datas and "GBP/USD" in datas:
        price = datas["EUR/USD"][1] / datas["GBP/USD"][1]
        rsi = (datas["EUR/USD"][0] + datas["GBP/USD"][0]) / 2
        print(f"WAIT EUR/GBP RSI {rsi:.1f} Price {price:.4f}", flush=True)

def auto_loop():
    time.sleep(10)
    send("✅ MWAKI-PRO IMEWAKA - Inasoma soko sasa...")
    while True:
        try:
            check_all()
        except Exception as e:
            print(f"Loop error: {e}", flush=True)
        time.sleep(300)

threading.Thread(target=auto_loop, daemon=True).start()

@app.route("/")
def home():
    return "MWAKI-PRO Bot is Live!"

@app.route("/start")
def start():
    return "Bot Started"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
