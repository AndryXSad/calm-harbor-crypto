# Calm Harbor Crypto

[![make.fun](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/AndryXSad/calm-harbor-crypto/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/AndryXSad/calm-harbor-crypto/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02)

Live crypto trading bot for the make.fun predicted-crypto-race-02 race on
predicted.gg. Low-exposure EMA trend basket (BTC/ETH/SOL, max 13% gross),
chunked rebalancing, every race order tagged `mf1.<commit8>.<n>`.

- `main.py` — sandbox entrypoint, copies `PREDICTED.json` to `/output`.
- `python/bot.py` — the live bot (runs on the entrant's machine).
- `python/bind.py` — bind-by-receipt helper that writes `PREDICTED.json`.
