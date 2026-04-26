import requests
import time

FILE_PATH = "/storage/emulated/0/Android/data/net.basov.iws.fdroid/files/html/data.txt"

def get_price():
    url = "https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT"
    return float(requests.get(url).json()["price"])

prices = []

while True:
    try:
        price = get_price()
        prices.append(price)

        if len(prices) > 10:
            prices.pop(0)
            avg = sum(prices) / len(prices)

            if price > avg:
                signal = "BUY 📈"
            else:
                signal = "SELL 📉"

            text = f"""
            <h2>Harga BTC: {price}</h2>
            <h3>Rata-rata: {avg}</h3>
            <h1>{signal}</h1>
            """

            with open(FILE_PATH, "w") as f:
                f.write(text)

            print(f"Harga: {price} | Avg: {avg} | {signal}")

        time.sleep(5)

    except Exception as e:
        print("Error:", e)
        time.sleep(5)
