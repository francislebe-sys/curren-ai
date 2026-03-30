import os
import pandas as pd
import numpy as np
import schedule
import time
from telegram import Bot
from finnhub import Client as FinnhubClient
import ccxt
from datetime import datetime

# -----------------------------
# VARIABLES D'ENVIRONNEMENT
# -----------------------------
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

FINNHUB_KEY = os.environ.get("FINNHUB_KEY")
ALPHA_VANTAGE_KEY = os.environ.get("ALPHA_VANTAGE_KEY")
BINANCE_API_KEY = os.environ.get("BINANCE_API_KEY")
BINANCE_SECRET_KEY = os.environ.get("BINANCE_SECRET_KEY")

DUCASKOPY_EURO_IBAN = os.environ.get("DUCASKOPY_EURO_IBAN")
DUCASKOPY_USD_IBAN = os.environ.get("DUCASKOPY_USD_IBAN")
AFRILAND_IBAN = os.environ.get("AFRILANDFIRST_IBAN")

# -----------------------------
# INITIALISATIONS
# -----------------------------
bot = Bot(token=TELEGRAM_TOKEN)
finnhub_client = FinnhubClient(api_key=FINNHUB_KEY)
binance = ccxt.binance({'apiKey': BINANCE_API_KEY, 'secret': BINANCE_SECRET_KEY})

# -----------------------------
# FONCTION D'ENVOI TELEGRAM
# -----------------------------
def send_telegram(message):
    try:
        bot.send_message(chat_id=TELEGRAM_CHAT_ID, text=message)
        print(f"Message sent: {message}")
    except Exception as e:
        print(f"Failed to send message: {e}")

# -----------------------------
# MASQUAGE IBAN
# -----------------------------
def masked_iban(iban):
    return iban[:6] + "****"

print("Accounts:")
print(f"Euro: {masked_iban(DUCASKOPY_EURO_IBAN)}")
print(f"USD: {masked_iban(DUCASKOPY_USD_IBAN)}")
print(f"Afriland: {masked_iban(AFRILAND_IBAN)}")

# -----------------------------
# SCORING AVANCÉ
# -----------------------------
def score_opportunity(current, low, high, volume, market_type="generic"):
    base_score = (current - low) / (high - low + 1e-6) * 100
    volume_factor = np.log1p(volume)
    score = base_score / volume_factor
    if market_type == "crypto":
        score = base_score / (volume_factor + 1)
    return score

# -----------------------------
# DÉTECTION ET SUGGESTION
# -----------------------------
def check_opportunities():
    opportunities = []

    # --- Actions Finnhub ---
    try:
        symbols = ["AAPL", "TSLA", "GOOGL"]
        for s in symbols:
            quote = finnhub_client.quote(s)
            current = quote['c']
            low = quote['l']
            high = quote['h']
            volume = quote.get('v', 1)
            score = score_opportunity(current, low, high, volume)
            if score < 30:
                recommended_amount = 10000 * (30 - score)/30  # simple example
                priority = "High" if score < 15 else "Medium"
                msg = f"🚨 {priority} Priority Opportunity\n🐋 [Action] {s} at ${current:.2f} | Score: {score:.2f}%\n💰 Recommended Amount: ${recommended_amount:.2f}\n📈 Cross-market potential: Centre ↔ Periphery"
                opportunities.append((score, msg))
    except Exception as e:
        send_telegram(f"⚠️ Finnhub error: {e}")

    # --- Crypto Binance ---
    try:
        markets = ['BTC/USDT', 'ETH/USDT']
        for m in markets:
            ticker = binance.fetch_ticker(m)
            current = ticker['last']
            low = ticker['low']
            high = ticker['high']
            volume = ticker['quoteVolume']
            score = score_opportunity(current, low, high, volume, market_type="crypto")
            if score < 30:
                recommended_amount = 5000 * (30 - score)/30
                priority = "High" if score < 15 else "Medium"
                msg = f"🚨 {priority} Priority Opportunity\n🐋 [Crypto] {m} at ${current:.2f} | Score: {score:.2f}%\n💰 Recommended Amount: ${recommended_amount:.2f}\n📈 Cross-market potential: Centre ↔ Periphery"
                opportunities.append((score, msg))
    except Exception as e:
        send_telegram(f"⚠️ Binance error: {e}")

    # --- Tri et envoi ---
    opportunities.sort(key=lambda x: x[0])
    for _, msg in opportunities:
        send_telegram(msg)

# -----------------------------
# RÉSUMÉ QUOTIDIEN
# -----------------------------
def daily_summary():
    send_telegram("📊 Daily Shark Predator Executive Summary:")
    check_opportunities()

# Schedule summary every day at 09:00
schedule.every().day.at("09:00").do(daily_summary)

# -----------------------------
# LANCEMENT
# -----------------------------
if __name__ == "__main__":
    send_telegram(f"🚀 Shark Predator Executive V29 connected at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    check_opportunities()
    while True:
        schedule.run_pending()
        time.sleep(60)
