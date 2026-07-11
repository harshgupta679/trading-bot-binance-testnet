# About `trading_bot.log`

The `trading_bot.log` file in this folder contains **sample log entries**
(one MARKET order, one LIMIT order) generated to show the exact logging
format the app produces.

**Important:** Before submitting, you must generate REAL log entries by
actually running the bot against your own Binance Futures Testnet account
(see the main README.md → "How to Run"). Delete or rename this sample file
and let the app create a fresh one from real runs:

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

This will overwrite `trading_bot.log` with genuine request/response entries
from your testnet account, which is what the assignment asks you to submit.
