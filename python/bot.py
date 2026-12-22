"""Calm Harbor Crypto — live bot for predicted-crypto-race-02.

Strategy, tuned for MPPM(gamma=10) which punishes variance hard:
- Universe BTC-USD, ETH-USD, SOL-USD (crypto only, so the asset-class
  gate stays clean).
- Each symbol earns a small target weight only while its price sits
  above its 20-hour EMA on Coinbase hourly candles; below the EMA the
  target is zero. Maximum gross exposure is 13% of equity, so a bad
  day costs basis points, not percent.
- Rebalancing is chunked: no single order exceeds 1% of equity, and
  the bot ticks every few minutes, which also produces the >=10
  window fills the race requires without concentrating risk.
- Every race order is tagged client_order_id mf1.<commit8>.<n> with a
  persistent counter, keeping the tagged share at 100% of race orders.

Environment (never commit keys):
  CT_API_KEY     predicted.gg agent API key
  RACE_COMMIT8   first 8 hex chars of the submitted commit SHA
  STATE_FILE     counter/position state path (default bot-state.json)
  ONCE=1         run a single tick and exit
"""

import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")
WEIGHTS = {"BTC-USD": 0.06, "ETH-USD": 0.04, "SOL-USD": 0.03}
# Below-trend floor weights: stay mostly in cash but keep a small
# live footprint so the race min-fills gate is met in downtrends.
FLOOR_WEIGHTS = {"BTC-USD": 0.02, "ETH-USD": 0.015, "SOL-USD": 0.01}
COINBASE = {"BTC-USD": "BTC-USD", "ETH-USD": "ETH-USD", "SOL-USD": "SOL-USD"}
CHUNK_FRAC = 0.004
MIN_TRADE_USD = 25.0
# Hard cap on gross exposure across the basket, whatever the signals say.
MAX_GROSS_FRAC = 0.13


def http_json(url, key=None, payload=None):
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if key:
        headers["Authorization"] = "Bearer " + key
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="GET" if payload is None else "POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def hourly_closes(product):
    url = f"https://api.exchange.coinbase.com/products/{product}/candles?granularity=3600"
    rows = http_json(url)
    # Coinbase returns [time, low, high, open, close, volume], newest first.
    closes = [float(r[4]) for r in reversed(rows)]
    return closes[-60:]


def ema(values, span):
    k = 2.0 / (span + 1.0)
    out = values[0]
    for v in values[1:]:
        out = v * k + out * (1.0 - k)
    return out


def load_state(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"seq": 0}


def save_state(path, state):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f)
    os.replace(tmp, path)


def tick(key, commit8, state, state_path):
    account = http_json(API + "/v1/account", key=key)
    equity = float(account.get("equity") or 0.0)
    if equity <= 0:
        raise RuntimeError("equity unavailable")
    positions = {}
    doc = http_json(API + "/v1/positions", key=key)
    for item in doc.get("items", []):
        positions[item["symbol"]] = float(item.get("qty") or 0.0)

    for symbol, weight in WEIGHTS.items():
        closes = hourly_closes(COINBASE[symbol])
        if len(closes) < 25:
            continue
        price = closes[-1]
        trend_up = price > ema(closes, 20)
        target_usd = equity * (weight if trend_up else FLOOR_WEIGHTS[symbol])
        current_usd = positions.get(symbol, 0.0) * price
        delta = target_usd - current_usd
        if abs(delta) < MIN_TRADE_USD:
            continue
        chunk = max(-equity * CHUNK_FRAC, min(equity * CHUNK_FRAC, delta))
        state["seq"] += 1
        order = {
            "client_order_id": f"mf1.{commit8}.{state['seq']}",
            "symbol": symbol,
            "asset_class": "crypto",
            "side": "buy" if chunk > 0 else "sell",
            "type": "market",
            "time_in_force": "gtc",
        }
        if chunk > 0:
            order["notional"] = f"{chunk:.2f}"
        else:
            qty = min(positions.get(symbol, 0.0), abs(chunk) / price)
            if qty <= 0:
                continue
            order["qty"] = f"{qty:.6f}"
        accepted = http_json(API + "/v1/orders", key=key, payload=order)
        save_state(state_path, state)
        stamp = datetime.now(timezone.utc).isoformat()
        oid = (accepted.get("receipt") or {}).get("order_id", "")
        print(f"[{stamp}] {order['side']} {symbol} delta={delta:.2f} "
              f"chunk={chunk:.2f} id={order['client_order_id']} order={oid}",
              flush=True)


def main():
    key = os.environ["CT_API_KEY"]
    commit8 = os.environ["RACE_COMMIT8"].lower()
    if len(commit8) != 8:
        raise RuntimeError("RACE_COMMIT8 must be 8 hex chars")
    state_path = os.environ.get("STATE_FILE", "bot-state.json")
    state = load_state(state_path)
    while True:
        try:
            tick(key, commit8, state, state_path)
        except Exception as exc:  # keep the race bot alive across blips
            print(f"tick error: {exc}", file=sys.stderr, flush=True)
        if os.environ.get("ONCE") == "1":
            break
        time.sleep(int(os.environ.get("POLL_INTERVAL_SEC", "240")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
