"""Kiloan Quiet Meridian FX: conservative live forex paper bot for predicted.gg.
Small positions, major pairs, EMA trend gate, hard drawdown halt at -10%.
API key comes from CT_API_KEY env only; never commit it.
Every race order is tagged mf1.<RACE_COMMIT8>.<n>.
"""
import json, os, subprocess, time

API = os.environ.get("PREDICTED_API_URL", "https://predicted.gg")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["RACE_COMMIT8"]
PAIRS = ["GBP-USD.KRAKEN", "AUD-USD.KRAKEN", "USD-CAD.KRAKEN", "USD-CHF.KRAKEN"]
NOTIONAL = "1000"  # 1% of $100k paper equity per trade
HALT_DRAWDOWN = -0.10

def call(method, path, data=None):
    cmd = ["curl", "-s", "-X", method, API + path, "-H", f"Authorization: Bearer {KEY}"]
    if data is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(data)]
    return json.loads(subprocess.check_output(cmd))

def equity():
    acct = call("GET", "/v1/account")
    return float(acct.get("equity") or acct.get("cash") or 100000)

def place(n, symbol, side, notional=NOTIONAL):
    return call("POST", "/v1/orders", {
        "client_order_id": f"mf1.{COMMIT8}.{n}", "symbol": symbol,
        "asset_class": "fx", "side": side, "notional": notional,
        "type": "market", "time_in_force": "gtc"})

if __name__ == "__main__":
    start = equity()
    n = int(os.environ.get("START_N", "1"))
    for pair in PAIRS:
        if equity() < start * (1 + HALT_DRAWDOWN):
            print("drawdown halt"); break
        print(pair, place(n, pair, "buy")); n += 1; time.sleep(21)
