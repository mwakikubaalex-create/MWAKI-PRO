import os, time, threading, requests
from flask import Flask

app = Flask(__name__)
TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")
BASE = f"https://api.telegram.org/bot{TOKEN}"

# MASOKO YOTE - SIO GOLD PEKEE
PAIRS = [
    ("GOLD", "PAXGUSDT"),
    ("EUR/USD", "EURUSDT"),
    ("GBP/USD", "GBPUSDT"),
    ("BTC/USD", "BTCUSDT"),
    ("ETH/USD", "ETHUSDT"),
    ("SOL/USD", "SOLUSDT"),
]

def send(chat_id, msg):
    try:
        requests.get(f"{BASE}/sendMessage", params={"chat_id": chat_id, "text": msg})
    except: pass

def get_rsi(symbol):
    try:
        r = requests.get(f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=5m&limit=15").json()
        closes = [float(x[4]) for x in r]
        gains = sum(max(closes[i]-closes[i-1], 0) for i in range(1, len(closes)))
        losses = sum(max(closes[i-1]-closes[i], 0) for i in range(1, len(closes)))
        if losses == 0:
            return 70, closes[-1]
        rs = gains / losses
        rsi = 100 - (100 / (1 + rs))
        return rsi, closes[-1]
    except:
        return 50, 0

def check_all():
    out = "📊 ISHARA ZOTE - M5 - $2\n\n"
    for name, symbol in PAIRS:
        rsi, price = get_rsi(symbol)
        if rsi < 30:
            out += f"🟢 BUY {name} | {price:.2f} | RSI {rsi:.1f}\n"
        elif rsi > 70:
            out += f"🔴 SELL {name} | {price:.2f} | RSI {rsi:.1f}\n"
        else:
            out += f"🟡 WAIT {name} | {price:.2f} | RSI {rsi:.1f}\n"
    out += "\nIngia Quotex - Muda 5 min - $2"
    return out

def telegram_loop():
    offset = 0
    while True:
        try:
            r = requests.get(f"{BASE}/getUpdates", params={"offset": offset, "timeout": 30}).json()
            for u in r.get("result", []):
                offset = u["update_id"] + 1
                msg = u.get("message", {})
                text = msg.get("text", "")
                cid = msg.get("chat", {}).get("id")
                if text == "/start":
                    send(cid, "👋 Karibu MWAKI-PRO\nBot Masoko Yote - M5\nGOLD, EUR/USD, GBP/USD, BTC, ETH, SOL\nAndika /signal kupata ishara zote")
                elif text == "/signal":
                    send(cid, check_all())
        except: pass
        time.sleep(2)

def auto_loop():
    while True:
        try:
            if CHAT_ID:
                send(CHAT_ID, check_all())
        except: pass
        time.sleep(300)

@app.route("/")
def home():
    return "MWAKI-PRO Bot is Live!"

@app.route("/start")
def start():
    threading.Thread(target=auto_loop, daemon=True).start()
    threading.Thread(target=telegram_loop, daemon=True).start()
    return "Bot Started"

if __name__ == "__main__":
    threading.Thread(target=telegram_loop, daemon=True).start()
    threading.Thread(target=auto_loop, daemon=True).start()
    app.run(host="0.0.0.0", port=10000)
