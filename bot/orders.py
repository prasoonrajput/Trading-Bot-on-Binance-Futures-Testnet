from __future__ import annotations

import logging
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Dict, Optional

from bot.client import BinanceFuturesClient

logger = logging.getLogger("trading_bot.orders")

# Default time-in-force for LIMIT orders
DEFAULT_TIME_IN_FORCE = "GTC"


@dataclass
class OrderResult:

    success: bool
    order_id: Optional[int] = None
    client_order_id: Optional[str] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    order_type: Optional[str] = None
    status: Optional[str] = None
    executed_qty: Optional[str] = None
    avg_price: Optional[str] = None
    orig_qty: Optional[str] = None
    price: Optional[str] = None
    raw_response: Dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None

    def display(self) -> None:
        separator = "─" * 52
        if self.success:
            print(f"\n{'✅  ORDER PLACED SUCCESSFULLY':^52}")
            print(separator)
            print(f"  Order ID       : {self.order_id}")
            print(f"  Client Order ID: {self.client_order_id}")
            print(f"  Symbol         : {self.symbol}")
            print(f"  Side           : {self.side}")
            print(f"  Type           : {self.order_type}")
            print(f"  Status         : {self.status}")
            print(f"  Orig Qty       : {self.orig_qty}")
            print(f"  Executed Qty   : {self.executed_qty}")
            print(f"  Avg Price      : {self.avg_price or 'N/A'}")
            print(f"  Limit Price    : {self.price or 'N/A'}")
        else:
            print(f"\n{'❌  ORDER FAILED':^52}")
            print(separator)
            print(f"  Error: {self.error_message}")
        print(separator + "\n")


def _decimal_to_str(value: Optional[Decimal]) -> Optional[str]:
    if value is None:
        return None
    return f"{value:f}"


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: Decimal,
    price: Optional[Decimal] = None,
    stop_price: Optional[Decimal] = None,
    time_in_force: str = DEFAULT_TIME_IN_FORCE,
    reduce_only: bool = False,
) -> OrderResult:
    params: Dict[str, Any] = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": _decimal_to_str(quantity),
    }

    if order_type in {"LIMIT", "STOP_LIMIT"}:
        params["timeInForce"] = time_in_force
        if price is not None:
            params["price"] = _decimal_to_str(price)

    if order_type in {"STOP_MARKET", "STOP_LIMIT"} and stop_price is not None:
        params["stopPrice"] = _decimal_to_str(stop_price)

    if reduce_only:
        params["reduceOnly"] = "true"

    _print_request_summary(params)

    try:
        response = client.place_order(**params)
    except Exception as exc:
        logger.error("Order placement failed: %s", exc)
        return OrderResult(success=False, error_message=str(exc))

    result = OrderResult(
        success=True,
        order_id=response.get("orderId"),
        client_order_id=response.get("clientOrderId"),
        symbol=response.get("symbol"),
        side=response.get("side"),
        order_type=response.get("type"),
        status=response.get("status"),
        executed_qty=response.get("executedQty"),
        avg_price=response.get("avgPrice"),
        orig_qty=response.get("origQty"),
        price=response.get("price"),
        raw_response=response,
    )

    logger.info(
        "Order result | id=%s status=%s executedQty=%s avgPrice=%s",
        result.order_id,
        result.status,
        result.executed_qty,
        result.avg_price,
    )
    return result


def _print_request_summary(params: Dict[str, Any]) -> None:
    
    separator = "─" * 52
    print(f"\n{'📤  ORDER REQUEST SUMMARY':^52}")
    print(separator)
    for key, value in params.items():
        print(f"  {key:<20}: {value}")
    print(separator)