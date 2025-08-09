import yfinance as yf
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta

def get_stock_data(ticker):
    try:
        stock = yf.Ticker(ticker)
        df = stock.history(period="6mo")  # Last 6 months data
        if df.empty or 'Close' not in df.columns:
            return None
        df.reset_index(inplace=True)
        df['Close'] = pd.to_numeric(df['Close'], errors='coerce')
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        return df if not df['Close'].isna().all() else None
    except Exception as e:
        print(f"Error fetching {ticker}: {str(e)}")
        return None

def plot_stock(df, ticker):
    plt.figure(figsize=(10, 5))
    plt.plot(df['Date'], df['Close'], label=ticker, color='blue')
    plt.title(f"{ticker} Price (6 Months)")
    plt.xlabel("Date")
    plt.ylabel("Price ($)")
    plt.legend()
    plt.grid()
    os.makedirs('static', exist_ok=True)
    path = f"static/{ticker}.png"
    plt.savefig(path)
    plt.close()
    return path

def predict_signal(df):
    if len(df) < 2:
        return "HOLD"
    last_close = df['Close'].iloc[-1]
    prev_close = df['Close'].iloc[-2]
    return "BUY" if last_close > prev_close else "SELL" if last_close < prev_close else "HOLD"