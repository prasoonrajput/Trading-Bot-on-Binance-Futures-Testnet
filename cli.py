


"""
cli.py
------
Command-line interface entry point for the Binance Futures Testnet Trading Bot.

Usage examples
--------------
# Market BUY
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Limit SELL
python cli.py place-order --symbol ETHUSDT --side SELL --type LIMIT --qty 0.01 --price 3500

# Stop-Market BUY
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 65000

# Check account balance
python cli.py account

# List open orders
python cli.py open-orders --symbol BTCUSDT
"""

from __future__ import annotations

import os
import sys

import click

from bot.client import BinanceAPIError, BinanceFuturesClient
from bot.logging_config import setup_logging
from bot.orders import place_order
from bot.validators import ValidationError, validate_all



def _get_client(log_level: str) -> BinanceFuturesClient:
    """Read credentials from env vars and build the API client."""
    logger = setup_logging(log_level)

    api_key = os.environ.get("BINANCE_TESTNET_API_KEY", "").strip()
    api_secret = os.environ.get("BINANCE_TESTNET_API_SECRET", "").strip()

    if not api_key or not api_secret:
        logger.error(
            "API credentials not found. "
            "Set BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET env vars."
        )
        click.echo(
            "❌  Missing API credentials.\n"
            "    Export BINANCE_TESTNET_API_KEY and BINANCE_TESTNET_API_SECRET "
            "before running.",
            err=True,
        )
        sys.exit(1)

    return BinanceFuturesClient(api_key=api_key, api_secret=api_secret)



@click.group()
@click.option(
    "--log-level",
    default="INFO",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False),
    show_default=True,
    help="Set the logging verbosity level.",
)
@click.pass_context
def cli(ctx: click.Context, log_level: str) -> None:
    """
    🤖  Binance Futures Testnet Trading Bot

    Place MARKET, LIMIT, and STOP-MARKET orders on the USDT-M testnet.
    Credentials are read from environment variables:

    \b
        BINANCE_TESTNET_API_KEY
        BINANCE_TESTNET_API_SECRET
    """
    ctx.ensure_object(dict)
    ctx.obj["log_level"] = log_level




@cli.command("place-order")
@click.option("--symbol", "-s", required=True, help="Trading symbol, e.g. BTCUSDT.")
@click.option(
    "--side",
    "-d",
    required=True,
    type=click.Choice(["BUY", "SELL"], case_sensitive=False),
    help="Order side.",
)
@click.option(
    "--type",
    "-t",
    "order_type",
    required=True,
    type=click.Choice(
        ["MARKET", "LIMIT", "STOP_MARKET", "STOP_LIMIT"], case_sensitive=False
    ),
    help="Order type.",
)
@click.option("--qty", "-q", required=True, help="Order quantity.")
@click.option(
    "--price",
    "-p",
    default=None,
    help="Limit price (required for LIMIT / STOP_LIMIT).",
)
@click.option(
    "--stop-price",
    default=None,
    help="Stop trigger price (required for STOP_MARKET / STOP_LIMIT).",
)
@click.option(
    "--tif",
    default="GTC",
    type=click.Choice(["GTC", "IOC", "FOK"], case_sensitive=False),
    show_default=True,
    help="Time-in-force for LIMIT orders.",
)
@click.option(
    "--reduce-only",
    is_flag=True,
    default=False,
    help="If set, the order will only reduce an existing position.",
)
@click.pass_context
def place_order_cmd(
    ctx: click.Context,
    symbol: str,
    side: str,
    order_type: str,
    qty: str,
    price: str | None,
    stop_price: str | None,
    tif: str,
    reduce_only: bool,
) -> None:
    """Place a new order on Binance Futures Testnet."""
    logger = setup_logging(ctx.obj["log_level"])
    client = _get_client(ctx.obj["log_level"])

        
    try:
        validated = validate_all(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty,
            price=price,
            stop_price=stop_price,
        )
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        click.echo(f"❌  Validation error: {exc}", err=True)
        sys.exit(2)

    
    result = place_order(
        client=client,
        symbol=validated["symbol"],
        side=validated["side"],
        order_type=validated["order_type"],
        quantity=validated["quantity"],
        price=validated["price"],
        stop_price=validated["stop_price"],
        time_in_force=tif.upper(),
        reduce_only=reduce_only,
    )

    result.display()

    if not result.success:
        sys.exit(1)




@cli.command("account")
@click.pass_context
def account_cmd(ctx: click.Context) -> None:
    """Show account balances and unrealised PnL."""
    logger = setup_logging(ctx.obj["log_level"])
    client = _get_client(ctx.obj["log_level"])

    try:
        data = client.get_account()
    except (BinanceAPIError, Exception) as exc:
        logger.error("Failed to fetch account info: %s", exc)
        click.echo(f"❌  Error: {exc}", err=True)
        sys.exit(1)

    separator = "─" * 52
    print(f"\n{'💰  ACCOUNT BALANCES':^52}")
    print(separator)
    assets = [a for a in data.get("assets", []) if float(a.get("walletBalance", 0)) > 0]
    if not assets:
        print("  No funded assets found.")
    for asset in assets:
        print(
            f"  {asset['asset']:<10} "
            f"Balance: {float(asset['walletBalance']):.4f}  "
            f"UnPnL: {float(asset.get('unrealizedProfit', 0)):.4f}"
        )
    print(separator + "\n")



@cli.command("open-orders")
@click.option("--symbol", "-s", default=None, help="Filter by symbol (optional).")
@click.pass_context
def open_orders_cmd(ctx: click.Context, symbol: str | None) -> None:
    """List all open orders, optionally filtered by symbol."""
    logger = setup_logging(ctx.obj["log_level"])
    client = _get_client(ctx.obj["log_level"])

    try:
        orders = client.get_open_orders(symbol=symbol.upper() if symbol else None)
    except (BinanceAPIError, Exception) as exc:
        logger.error("Failed to fetch open orders: %s", exc)
        click.echo(f"❌  Error: {exc}", err=True)
        sys.exit(1)

    separator = "─" * 60
    print(f"\n{'📋  OPEN ORDERS':^60}")
    print(separator)
    if not orders:
        print("  No open orders found.")
    for o in orders:
        print(
            f"  ID: {o['orderId']}  {o['symbol']}  {o['side']}  {o['type']}  "
            f"Qty: {o['origQty']}  Price: {o['price']}  Status: {o['status']}"
        )
    print(separator + "\n")




@cli.command("cancel-order")
@click.option("--symbol", "-s", required=True, help="Trading symbol, e.g. BTCUSDT.")
@click.option("--order-id", "-i", required=True, type=int, help="Order ID to cancel.")
@click.pass_context
def cancel_order_cmd(ctx: click.Context, symbol: str, order_id: int) -> None:
    """Cancel an open order by order ID."""
    logger = setup_logging(ctx.obj["log_level"])
    client = _get_client(ctx.obj["log_level"])

    try:
        response = client.cancel_order(symbol=symbol.upper(), order_id=order_id)
        click.echo(f"✅  Order {response.get('orderId')} cancelled. Status: {response.get('status')}")
        logger.info("Order cancelled | id=%s status=%s", response.get("orderId"), response.get("status"))
    except (BinanceAPIError, Exception) as exc:
        logger.error("Failed to cancel order %s: %s", order_id, exc)
        click.echo(f"❌  Error: {exc}", err=True)
        sys.exit(1)




if __name__ == "__main__":
    cli(obj={})