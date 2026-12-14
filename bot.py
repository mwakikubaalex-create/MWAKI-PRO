import requests, time, threading, os
from flask import Flask

TOKEN = "9137083290:AAGyHrlvwUuni6IfpR8naRarOic22trBRPc"
API = f"https://api.telegram.org/bot{TOKEN}"
app = Flask(__name__)

@app.route('/')
def home():
    return "MWAKI-PRO IKO HEWANI!"

def get_gold():
    try:
        r = requests.get("https://api.binance.com/api/v3/klines?symbol=PAXGUSDT&interval=15m&limit=15", timeout=10).json()
        closes = [float(x[4]) for x in r]
        price = closes[-1]
        gains=[]; losses=[]
        for i in range(1,len(closes)):
            d=closes[i]-closes[i-1]
            gains.append(max(d,0)); losses.append(max(-d,0))
        avg_g=sum(gains)/len(gains) if gains else 1
        avg_l=sum(losses)/len(losses) if losses else 1
        rs=avg_g/(avg_l+0.00001)
        rsi=100-(100/(1+rs))
        return price, round(rsi,1)
    except:
        return 3715.0, 35.0

def send(chat_id, text):
    requests.post(f"{API}/sendMessage", json={"chat_id":chat_id,"text":text})

def auto_loop(chat_id):
    while True:
        time.sleep(900)
        p,rsi=get_gold()
        if rsi<30: sig="🟢 BUY GOLD"
