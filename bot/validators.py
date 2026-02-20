

from __future__ import annotations

import logging
from decimal import Decimal, InvalidOperation
from typing import Optional

logger = logging.getLogger("trading_bot.validators")

# Supported constants
VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"}


class ValidationError(ValueError):
    


    def validate_symbol(symbol: str) -> str:
        symbol = symbol.strip().upper()
        if not symbol:
            raise ValidationError("Symbol must not be empty.")
        if not symbol.isalnum():
            raise ValidationError(
                f"Symbol '{symbol}' contains invalid characters. "
                "Use alphanumeric characters only (e.g. BTCUSDT)."
            )
        logger.debug("Symbol validated: %s", symbol)
        return symbol


    def validate_side(side: str) -> str:
        side = side.strip().upper()
        if side not in VALID_SIDES:
            raise ValidationError(
                f"Side '{side}' is invalid. Choose from: {', '.join(sorted(VALID_SIDES))}."
            )
        logger.debug("Side validated: %s", side)
        return side


    def validate_order_type(order_type: str) -> str:
        order_type = order_type.strip().upper()
        if order_type not in VALID_ORDER_TYPES:
            raise ValidationError(
                f"Order type '{order_type}' is invalid. "
                f"Choose from: {', '.join(sorted(VALID_ORDER_TYPES))}."
            )
        logger.debug("Order type validated: %s", order_type)
        return order_type


    def validate_quantity(quantity: str | float) -> Decimal:
        try:
            qty = Decimal(str(quantity))
        except InvalidOperation:
            raise ValidationError(f"Quantity '{quantity}' is not a valid number.")
        if qty <= 0:
            raise ValidationError(f"Quantity must be greater than zero, got {qty}.")
        logger.debug("Quantity validated: %s", qty)
        return qty


    def validate_price(price: Optional[str | float], order_type: str) -> Optional[Decimal]:
        needs_price = order_type in {"LIMIT", "STOP_LIMIT"}

        if price is None or str(price).strip() == "":
            if needs_price:
                raise ValidationError(
                    f"Price is required for {order_type} orders."
                )
            return None

        try:
            p = Decimal(str(price))
        except InvalidOperation:
            raise ValidationError(f"Price '{price}' is not a valid number.")
        if p <= 0:
            raise ValidationError(f"Price must be greater than zero, got {p}.")

        logger.debug("Price validated: %s", p)
        return p


    def validate_stop_price(
        stop_price: Optional[str | float], order_type: str
    ) -> Optional[Decimal]:
        """
        Validate stop price for STOP_MARKET / STOP_LIMIT orders.

        Returns:
            Decimal stop price or None.

        Raises:
            ValidationError: If stop price is required but missing, or is invalid.
        """
        needs_stop = order_type in {"STOP_MARKET", "STOP_LIMIT"}

        if stop_price is None or str(stop_price).strip() == "":
            if needs_stop:
                raise ValidationError(
                    f"Stop price (--stop-price) is required for {order_type} orders."
                )
            return None

        try:
            sp = Decimal(str(stop_price))
        except InvalidOperation:
            raise ValidationError(f"Stop price '{stop_price}' is not a valid number.")
        if sp <= 0:
            raise ValidationError(f"Stop price must be greater than zero, got {sp}.")

        logger.debug("Stop price validated: %s", sp)
        return sp


    def validate_all(
        symbol: str,
        side: str,
        order_type: str,
        quantity: str | float,
        price: Optional[str | float] = None,
        stop_price: Optional[str | float] = None,
    ) -> dict:
        order_type = validate_order_type(order_type)  # validate type first (needed by others)
        return {
            "symbol": validate_symbol(symbol),
            "side": validate_side(side),
            "order_type": order_type,
            "quantity": validate_quantity(quantity),
            "price": validate_price(price, order_type),
            "stop_price": validate_stop_price(stop_price, order_type),
        }