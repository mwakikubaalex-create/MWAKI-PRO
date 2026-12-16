import os, time, threading, requests
from flask import Flask
from datetime import datetime

app = Flask(__name__)
TOKEN = os.getenv("BOT_TOKEN")
CHAT_ID = os.getenv("CHAT_ID")

PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "EUR/GBP": "EURGBP=X",
    "AUD/USD": "AUDUSD=X",
    "XAU/USD": "GC=F",
    "USD/JPY": "USDJPY=X",
}

def send(msg):
    try:
        requests.get(f"https://api.telegram.org/bot{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={msg}&parse_mode=HTML")
    except: pass

def get_data(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=5m&range=1d"
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=15).json()
    closes = r['chart']['result'][0]['indicators']['quote'][0]['close']
    closes = [p for p in closes if p is not None]
    if len(closes) < 20:
        return None
    gains = sum(max(closes[i]-closes[i-1], 0) for i in range(1, len(closes)))
    losses = sum(max(closes[i-1]-closes[i], 0) for i in range(1, len(closes)))
    rsi = 70 if losses == 0 else 100 - (100 / (1 + (gains/losses)))
    ema = sum(closes[-20:]) / 20
    return rsi, closes[-1], ema

def check_all():
    now = datetime.now().strftime("%H:%M")
    for name, symbol in PAIRS.items():
        try:
            data = get_data(symbol)
            if not data: continue
            rsi, price, ema = data
            # Pip size
            pip = 0.01 if "JPY" in name else 0.0001
            if "XAU" in name: pip = 1.0
            tp_dist = 30 * pip if "XAU" not in name else 3.30
            sl_dist = 20 * pip if "XAU" not in name else 3.10

            if rsi < 30 and price > ema:
                conf = min(int(70 + (30 - rsi)), 92)
                send(f"🟢 <b>BUY - {name} M5</b>\n\nBei: {price:.4f}\nRSI: {rsi:.1f}\n🎯 TP: {price+tp_dist:.4f}\n🛑 SL: {price-sl_dist:.4f}\n🔥 Confidence: {conf}%\n🕒 Muda: {now}\n\nMWAKI-PRO")
            elif rsi > 70 and price < ema:
                conf = min(int(70 + (rsi - 70)), 92)
                send(f"🔴 <b>SELL - {name} M5</b>\n\nBei: {price:.4f}\nRSI: {rsi:.1f}\n🎯 TP: {price-tp_dist:.4f}\n🛑 SL: {price+sl_dist:.4f}\n🔥 Confidence: {conf}%\n🕒 Muda: {now}\n\nMWAKI-PRO")
            else:
                print(f"WAIT {name} RSI {rsi:.1f}")
        except Exception as e:
            print(f"Error {name}: {e}")

def auto_loop():
    while True:
        check_all()
        time.sleep(300)

@app.route("/")
def home():
    return "MWAKI-PRO Bot is Live!"

@app.route("/start")
def start():
    threading.Thread(target=auto_loop, daemon=True).start()
    return "Bot Started"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
