# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small Python CLI application that places **MARKET** and **LIMIT** orders
(both **BUY** and **SELL**) on the Binance Futures Testnet, with input
validation, structured logging, and clean error handling.

## Project Structure

```
trading_bot/
  bot/
    __init__.py
    client.py           # Binance API client wrapper (all HTTP calls happen here)
    orders.py            # Order placement orchestration + CLI-friendly output
    validators.py         # Input validation (symbol, side, type, qty, price)
    logging_config.py     # Logging setup (console + rotating file handler)
  cli.py                  # CLI entry point (argparse)
  logs/
    trading_bot.log       # Generated at runtime — request/response/error logs
  requirements.txt
  README.md
```

## 1. Setup

### 1.1 Create a Binance Futures Testnet account

1. Go to https://testnet.binancefuture.com
2. Log in with a GitHub account (this is how the testnet handles auth).
3. Once logged in, you're given a test USDT-M futures wallet with fake funds.

### 1.2 Generate API credentials

1. On the testnet site, go to the **API Key** section.
2. Generate a new API Key/Secret pair.
3. Keep these safe — they are only valid for the testnet, not for real Binance.

### 1.3 Install dependencies

```bash
python3 -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 1.4 Set your API credentials as environment variables

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

On Windows (PowerShell):

```powershell
$env:BINANCE_API_KEY="your_testnet_api_key"
$env:BINANCE_API_SECRET="your_testnet_api_secret"
```

> Credentials are read from environment variables rather than hardcoded or
> passed via CLI flags, so they never end up in shell history or log files.

## 2. How to Run

### Market order (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Market order (SELL)

```bash
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit order (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000
```

### Limit order (SELL)

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 70000
```

Each run prints:
- an order request summary
- the order response (orderId, status, executedQty, avgPrice if available)
- a clear success/failure message

All requests, responses, and errors are additionally logged to
`logs/trading_bot.log` with timestamps.

## 3. Error Handling

The app handles and reports (without crashing with a raw traceback):

- **Invalid input** — e.g. missing price for a LIMIT order, non-numeric
  quantity, invalid symbol format, invalid side/type — caught by
  `bot/validators.py` before any API call is made.
- **Binance API errors** — e.g. insufficient balance, invalid symbol,
  precision errors — caught and re-raised as `BinanceClientError` with the
  Binance error code and message.
- **Network failures** — e.g. timeouts, DNS errors — caught separately and
  reported as network errors rather than crashing.

## 4. Assumptions

- Only **MARKET** and **LIMIT** order types are required/implemented as
  core features (as per the task's must-have requirements). No bonus order
  type (Stop-Limit/OCO/TWAP/Grid) is included in this submission.
- API credentials are supplied via environment variables, not CLI arguments
  or a config file, to avoid accidentally leaking them into shell history
  or version control.
- `timeInForce=GTC` (Good-Til-Cancelled) is used for all LIMIT orders since
  the task did not specify a different time-in-force policy.
- The bot assumes the Binance Futures Testnet account already has some test
  USDT balance; if the order fails due to insufficient margin, the app will
  surface that as a Binance API error rather than attempt to auto-fund the
  account.
- Quantity/price precision (lot size, tick size) is not auto-adjusted to
  each symbol's exchange filters — the user is expected to supply values
  that satisfy Binance's filters for the chosen symbol (e.g. correct
  decimal precision for BTCUSDT). Binance will reject the order with a
  clear error message if this is violated, which the bot surfaces as-is.

## 5. Log Files

Sample log files from a successful MARKET order and a successful LIMIT
order are included in `logs/` as part of this submission
(`trading_bot.log`). New runs append to the same rotating log file.
