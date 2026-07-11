"""
Order placement orchestration.

Coordinates validation and the API client, and formats a clean summary
for CLI output. This is the layer that ties everything together without
containing HTTP or argparse details itself.
"""

import logging

from bot.client import BinanceClientError, BinanceFuturesTestnetClient
from bot.validators import ValidationError, validate_order_params

logger = logging.getLogger("trading_bot.orders")


def print_order_request_summary(params: dict) -> None:
    print("\n--- Order Request Summary ---")
    print(f"  Symbol:     {params['symbol']}")
    print(f"  Side:       {params['side']}")
    print(f"  Type:       {params['order_type']}")
    print(f"  Quantity:   {params['quantity']}")
    if params["order_type"] == "LIMIT":
        print(f"  Price:      {params['price']}")
    print("------------------------------\n")


def print_order_response(response: dict) -> None:
    print("--- Order Response ---")
    print(f"  Order ID:     {response.get('orderId')}")
    print(f"  Status:       {response.get('status')}")
    print(f"  Executed Qty: {response.get('executedQty')}")
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        print(f"  Avg Price:    {avg_price}")
    print("-----------------------\n")


def place_order(
    client: BinanceFuturesTestnetClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity,
    price=None,
) -> dict:
    """
    Validate inputs, place the order via the client, and print a clean
    summary. Returns the raw Binance response dict on success.

    Raises ValidationError for bad input, or BinanceClientError for
    API/network failures. The CLI layer is responsible for catching these
    and reporting a friendly message.
    """
    params = validate_order_params(symbol, side, order_type, quantity, price)
    print_order_request_summary(params)

    try:
        response = client.place_order(
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
        print_order_response(response)
        print(f"SUCCESS: {params['order_type']} {params['side']} order placed for {params['symbol']}.\n")
        return response

    except BinanceClientError as exc:
        print(f"FAILED: Could not place order. Reason: {exc}\n")
        raise
