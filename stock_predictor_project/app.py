from flask import Flask, render_template, request, redirect, url_for
import json, os
from predictor import get_stock_data, plot_stock, predict_signal

app = Flask(__name__)
HOLDINGS_FILE = "holdings.json"

if not os.path.exists(HOLDINGS_FILE):
    with open(HOLDINGS_FILE, "w") as f:
        json.dump([], f)

def load_holdings():
    try:
        with open(HOLDINGS_FILE) as f:
            return json.load(f)
    except:
        return []

def save_holdings(data):
    with open(HOLDINGS_FILE, "w") as f:
        json.dump(data, f)

@app.route("/", methods=["GET", "POST"])
def index():
    trending = [
        {"ticker": "AAPL", "name": "Apple"},
        {"ticker": "TSLA", "name": "Tesla"},
        {"ticker": "MSFT", "name": "Microsoft"},
        {"ticker": "AMZN", "name": "Amazon"},
        {"ticker": "GOOGL", "name": "Google"}
    ]
    stock_data = warning = img_path = signal = None

    if request.method == "POST":
        ticker = request.form.get("ticker", "").upper()
        budget = float(request.form.get("budget", 0))
        try:
            df = get_stock_data(ticker)
            if df is None:
                warning = "Invalid ticker or no data"
            else:
                img_path = plot_stock(df, ticker)
                signal = predict_signal(df)
                price = df['Close'].iloc[-1]
                qty = int(budget // price) if price > 0 else 0
                stock_data = {
                    "ticker": ticker,
                    "price": round(price, 2),
                    "qty": qty,
                    "total": round(price * qty, 2)
                }
        except Exception as e:
            warning = f"Error: {str(e)}"

    return render_template(
        "index.html",
        stock_data=stock_data,
        img_path=img_path,
        signal=signal,
        warning=warning,
        trending=trending
    )

@app.route("/buy/<ticker>/<price>/<qty>")
def buy_stock(ticker, price, qty):
    try:
        holdings = load_holdings()
        holdings.append({
            "ticker": ticker,
            "price": float(price),
            "qty": int(qty)
        })
        save_holdings(holdings)
        return redirect(url_for("holdings"))
    except Exception as e:
        return f"Error buying stock: {str(e)}", 400

@app.route("/holdings")
def holdings():
    holdings = load_holdings()
    stock_data = []
    sell_warnings = []
    buy_recommendations = []

    for stock in holdings:
        try:
            df = get_stock_data(stock["ticker"])
            if df is None:
                sell_warnings.append(f"No data for {stock['ticker']}")
                continue

            current_price = df['Close'].iloc[-1]
            stock_data.append({
                "ticker": stock["ticker"],
                "purchase_price": stock["price"],
                "qty": stock["qty"],
                "current_price": round(current_price, 2),
                "total_value": round(current_price * stock["qty"], 2)
            })

            # Sell warning if price dropped >5%
            if current_price < 0.95 * stock["price"]:
                sell_warnings.append(
                    f"{stock['ticker']} dropped >5% (Buy: ${stock['price']}, Now: ${current_price})"
                )

            # Buy recommendation if price increased >5% from purchase
            if current_price > 1.05 * stock["price"]:
                buy_recommendations.append(
                    f"{stock['ticker']} gained >5% (Buy: ${stock['price']}, Now: ${current_price})"
                )

        except Exception as e:
            sell_warnings.append(f"Error processing {stock['ticker']}: {str(e)}")

    return render_template(
        "holdings.html",
        stock_data=stock_data,
        sell_warnings=sell_warnings,
        buy_recommendations=buy_recommendations
    )

if __name__ == "__main__":
    app.run(debug=True)