"""
Binance Futures Testnet API client wrapper.

This module is the only place that talks to Binance. Keeping it isolated
from the CLI and order-placement logic means:
  - it's easy to mock/test
  - it's easy to swap the underlying implementation (python-binance vs raw REST)
  - all requests/responses/errors are logged consistently in one place
"""

import logging

from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import RequestException

logger = logging.getLogger("trading_bot.client")

TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Wraps any error raised while talking to the Binance API."""


class BinanceFuturesTestnetClient:
    """
    Thin wrapper around python-binance's Client, pinned to the
    Binance Futures Testnet (USDT-M) endpoint.
    """

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BinanceClientError(
                "API key and secret are required. Set BINANCE_API_KEY and "
                "BINANCE_API_SECRET environment variables (see README)."
            )

        try:
            self.client = Client(api_key, api_secret, testnet=True)
            # Explicitly pin the futures base URL to the testnet, in case the
            # installed python-binance version does not default correctly.
            self.client.FUTURES_URL = TESTNET_BASE_URL + "/fapi"
            logger.debug("Initialized Binance Futures Testnet client (base_url=%s)", TESTNET_BASE_URL)
        except Exception as exc:  # noqa: BLE001 - surfaced to caller as BinanceClientError
            logger.exception("Failed to initialize Binance client")
            raise BinanceClientError(f"Failed to initialize Binance client: {exc}") from exc

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price=None):
        """
        Place a MARKET or LIMIT order on Binance Futures Testnet.

        Returns the raw order response dict from Binance on success.
        Raises BinanceClientError on any API, order, or network failure.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"  # Good-Til-Cancelled, required for LIMIT orders

        logger.info("Placing order request: %s", params)
        logger.debug("Full order request payload: %s", params)

        try:
            response = self.client.futures_create_order(**params)
            logger.info(
                "Order placed successfully | orderId=%s status=%s",
                response.get("orderId"),
                response.get("status"),
            )
            logger.debug("Full order response: %s", response)
            return response

        except BinanceOrderException as exc:
            logger.error("Order rejected by Binance: %s", exc)
            raise BinanceClientError(f"Order rejected: {exc}") from exc

        except BinanceAPIException as exc:
            logger.error("Binance API error: code=%s message=%s", exc.code, exc.message)
            raise BinanceClientError(f"Binance API error [{exc.code}]: {exc.message}") from exc

        except RequestException as exc:
            logger.error("Network error while contacting Binance: %s", exc)
            raise BinanceClientError(f"Network error: {exc}") from exc

        except Exception as exc:  # noqa: BLE001 - last-resort safety net, logged with traceback
            logger.exception("Unexpected error while placing order")
            raise BinanceClientError(f"Unexpected error: {exc}") from exc

    def get_account_balance(self):
        """Fetch USDT-M futures account balance (used by the CLI for a sanity check)."""
        try:
            balances = self.client.futures_account_balance()
            logger.debug("Fetched account balance: %s", balances)
            return balances
        except (BinanceAPIException, RequestException) as exc:
            logger.error("Failed to fetch account balance: %s", exc)
            raise BinanceClientError(f"Failed to fetch account balance: {exc}") from exc
