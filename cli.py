#!/usr/bin/env python3
"""
CLI entry point for the Simplified Trading Bot (Binance Futures Testnet).

Usage examples:

    # Market order
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01

    # Limit order
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000

API credentials are read from environment variables (see README.md):
    BINANCE_API_KEY
    BINANCE_API_SECRET
"""

import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClientError, BinanceFuturesTestnetClient
from bot.logging_config import setup_logger
from bot.orders import place_order
load_dotenv()

from bot.validators import ValidationError

logger = setup_logger("trading_bot")


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--symbol", required=True, help="Trading pair symbol, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--type",
        dest="order_type",
        required=True,
        choices=["MARKET", "LIMIT", "market", "limit"],
        help="Order type",
    )
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument(
        "--price",
        required=False,
        default=None,
        help="Order price (required for LIMIT orders)",
    )
    return parser


def main():
    parser = build_arg_parser()
    args = parser.parse_args()

    api_key = os.environ.get("BINANCE_API_KEY")
    api_secret = os.environ.get("BINANCE_API_SECRET")

    try:
        client = BinanceFuturesTestnetClient(api_key, api_secret)
    except BinanceClientError as exc:
        logger.error("Startup failed: %s", exc)
        print(f"ERROR: {exc}")
        sys.exit(1)

    try:
        place_order(
            client=client,
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
    except ValidationError as exc:
        logger.error("Validation error: %s", exc)
        print(f"INVALID INPUT: {exc}")
        sys.exit(1)
    except BinanceClientError:
        # Already logged and printed inside place_order / client.
        sys.exit(1)


if __name__ == "__main__":
    main()
