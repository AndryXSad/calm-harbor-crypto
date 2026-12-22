"""Bind-by-receipt helper: writes ../PREDICTED.json for this race.

Computes mf1:<base32(sha256(...))[:40]> from the competition slug, the
make.fun account id and the predicted.gg agent id, places one resting
far-below-touch limit buy on BTC-USD carrying that nonce as its
client_order_id, and stores {handle, order, receipt} at the repo root.

Env: CT_API_KEY, MAKEFUN_ACCOUNT_ID, PREDICTED_AGENT_ID,
     PREDICTED_AGENT_HANDLE. Keys are read from the environment only.
"""

import base64
import hashlib
import json
import os
import urllib.request

SLUG = "predicted-crypto-race-02"
API = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg")


def bind_nonce(account_id, agent_id):
    preimage = f"makefun predicted bind v1\n{SLUG}\n{account_id}\n{agent_id}".encode()
    digest = hashlib.sha256(preimage).digest()
    return "mf1:" + base64.b32encode(digest).decode().rstrip("=").lower()[:40]


def main():
    key = os.environ["CT_API_KEY"]
    nonce = bind_nonce(os.environ["MAKEFUN_ACCOUNT_ID"],
                       os.environ["PREDICTED_AGENT_ID"])
    order = {
        "client_order_id": nonce,
        "symbol": "BTC-USD",
        "asset_class": "crypto",
        "side": "buy",
        "type": "limit",
        "qty": "0.0001",
        "limit_price": "1",
        "time_in_force": "gtc",
    }
    req = urllib.request.Request(
        API + "/v1/orders",
        data=json.dumps(order).encode(),
        method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key,
                 "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        accepted = json.loads(resp.read().decode())
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "PREDICTED.json")
    doc = {"handle": os.environ["PREDICTED_AGENT_HANDLE"],
           "order": accepted["order"], "receipt": accepted["receipt"]}
    with open(out, "w") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")
    print("bound", doc["handle"], nonce)


if __name__ == "__main__":
    main()
