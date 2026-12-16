import os, time, threading, requests
from flask import Flask
from datetime import datetime

app = Flask(__name__)
TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

def send(msg):
    try:
        requests.get(f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={msg}&parse_mode=HTML")
    except: pass

def get_binance(symbol):
    r = requests.get(f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=5m&limit=30", timeout=15).json()
    closes = [float(x[4]) for x in r]
    gains = sum(max(closes[i]-closes[i-1], 0) for i in range(1, len(closes)))
    losses = sum(max(closes[i-1]-closes[i], 0) for i in range(1, len(closes)))
    rsi = 70 if losses == 0 else 100 - (100 / (1 + (gains/losses)))
    ema = sum(closes[-20:]) / 20
    return rsi, closes[-1], ema

def check_all():
    now = datetime.now().strftime("%H:%M")
    try:
        eurusd = get_binance("EURUSDT")
        gbpusd = get_binance("GBPUSDT")
        audusd = get_binance("AUDUSDT")
        xau = get_binance("PAXGUSDT")
        # EUR/GBP = EUR/USD / GBP/USD
        eurgbp_price = eurusd[1] / gbpusd[1]
        eurgbp_rsi = (eurusd[0] + gbpusd[0]) / 2
        pairs = [
            ("EUR/USD", eurusd, 0.0001, 30, 20),
            ("GBP/USD", gbpusd, 0.0001, 30, 20),
            ("AUD/USD", audusd, 0.0001, 30, 20),
            ("XAU/USD", xau, 1.0, 3.30, 3.10),
            ("EUR/GBP", (eurgbp_rsi, eurgbp_price, eurgbp_price), 0.0001, 30, 20),
        ]
        for name, (rsi, price, ema), pip, tp_d, sl_d in pairs:
            tp_dist = tp_d * pip if "XAU" not in name else tp_d
            sl_dist = sl_d * pip if "XAU" not in name else sl_d
            if rsi < 30 and price > ema:
                conf = min(int(70 + (30 - rsi)), 92)
                send(f"🟢 <b>BUY - {name} M5</b>\n\nBei: {price:.4f}\nRSI: {rsi:.1f}\n🎯 TP: {price+tp_dist:.4f}\n🛑 SL: {price-sl_dist:.4f}\n🔥 Confidence: {conf}%\n🕒 Muda: {now}\n\nMWAKI-PRO")
            elif rsi > 70 and price < ema:
                conf = min(int(70 + (rsi - 70)), 92)
                send(f"🔴 <b>SELL - {name} M5</b>\n\nBei: {price:.4f}\nRSI: {rsi:.1f}\n🎯 TP: {price-tp_dist:.4f}\n🛑 SL: {price+sl_dist:.4f}\n🔥 Confidence: {conf}%\n🕒 Muda: {now}\n\nMWAKI-PRO")
            else:
                print(f"WAIT {name} RSI {rsi:.1f}", flush=True)
    except Exception as e:
        print(f"Error: {e}", flush=True)

def auto_loop():
    while True:
        check_all()
        time.sleep(300)

# Anza yenyewe, huna haja ya kubonyeza /start tena
threading.Thread(target=auto_loop, daemon=True).start()

@app.route("/")
def home():
    return "MWAKI-PRO Bot is Live!"

@app.route("/start")
def start():
    return "Bot Started"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
