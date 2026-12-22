# AGENT.md — Calm Harbor Crypto

Entry for make.fun `predicted-crypto-race-02` (live crypto race on
predicted.gg, MPPM gamma=10, paid places need score > 0).

- Sandbox `main.py` only copies `PREDICTED.json` to the output dir.
- Live bot `python/bot.py`: BTC/ETH/SOL EMA20 trend filter, target
  weights 6%/4%/3% of equity when above trend, small floor weights (2%/1.5%/1%) otherwise;
  orders chunked to 0.4% of equity, tagged `mf1.<commit8>.<n>`.
- Bind helper `python/bind.py` writes `PREDICTED.json` from the
  resting bind order receipt. Never commit API keys.
