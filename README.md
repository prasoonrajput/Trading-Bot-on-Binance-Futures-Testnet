# 🤖 Binance Futures Testnet Trading Bot

A clean, well-structured Python CLI application for placing orders on the
**Binance Futures Testnet (USDT-M)** — using direct REST calls, proper logging,
and robust input validation.

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          
│   ├── client.py            
│   ├── orders.py            
│   ├── validators.py        
│   └── logging_config.py   
├── cli.py                   
├── logs/
│   └── trading_bot.log      
├── .env.example             
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### 1. Create a Binance Futures Testnet account

1. Visit https://testnet.binancefuture.com
2. Log in with GitHub OAuth.
3. Click **"API Key"** → generate a new key pair.
4. Note the **API Key** and **Secret Key** (the secret is only shown once).

### 2. Clone / unzip the project

```bash
git clone https://github.com/yourname/trading-bot.git
cd trading-bot
```

### 3. Create a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure credentials

```bash
cp .env.example .env
# Edit .env and paste your testnet API key and secret
```

Then export the variables (or use `python-dotenv` auto-loading):

```bash
# Linux / macOS
export BINANCE_TESTNET_API_KEY="your_key_here"
export BINANCE_TESTNET_API_SECRET="your_secret_here"

# Windows PowerShell
$env:BINANCE_TESTNET_API_KEY="your_key_here"
$env:BINANCE_TESTNET_API_SECRET="your_secret_here"
```

> **Tip:** Add these to `.env` and load them automatically:
> ```python
> from dotenv import load_dotenv; load_dotenv()
> ```

---

## 🚀 How to Run

### General syntax

```
python cli.py [--log-level LEVEL] COMMAND [OPTIONS]
```

### Place a MARKET order

```bash
# Buy 0.001 BTC at market price
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Sell 0.01 ETH at market price
python cli.py place-order --symbol ETHUSDT --side SELL --type MARKET --qty 0.01
```

### Place a LIMIT order

```bash
# Sell 0.01 ETH with a limit at 3500 USDT
python cli.py place-order --symbol ETHUSDT --side SELL --type LIMIT --qty 0.01 --price 3500

# Buy 0.001 BTC with GTC limit at 40000
python cli.py place-order -s BTCUSDT -d BUY -t LIMIT -q 0.001 -p 40000 --tif GTC
```

### Place a STOP-MARKET order (bonus)

```bash
# Trigger a BUY when BTC hits 44000
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 44000
```

### Place a STOP-LIMIT order (bonus)

```bash
python cli.py place-order --symbol BTCUSDT --side SELL --type STOP_LIMIT \
  --qty 0.001 --stop-price 39000 --price 38900
```

### Check account balance

```bash
python cli.py account
```

### List open orders

```bash
python cli.py open-orders
python cli.py open-orders --symbol BTCUSDT
```

### Cancel an order

```bash
python cli.py cancel-order --symbol BTCUSDT --order-id 3951268774
```

### Verbose / debug logging

```bash
python cli.py --log-level DEBUG place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001
```

---

## 📤 Example Output

```
📤  ORDER REQUEST SUMMARY
────────────────────────────────────────────────────
  symbol              : BTCUSDT
  side                : BUY
  type                : MARKET
  quantity            : 0.001
────────────────────────────────────────────────────

✅  ORDER PLACED SUCCESSFULLY
────────────────────────────────────────────────────
  Order ID       : 3951265190
  Client Order ID: x-testbot-abc123
  Symbol         : BTCUSDT
  Side           : BUY
  Type           : MARKET
  Status         : FILLED
  Orig Qty       : 0.001
  Executed Qty   : 0.001
  Avg Price      : 42381.50000
  Limit Price    : N/A
────────────────────────────────────────────────────
```

---

## 📝 Logging

- **Log file location:** `logs/trading_bot.log`
- Rotating file handler — max 5 MB, 3 backups kept.
- Signatures are **redacted** in logs for security.
- Console output respects the `--log-level` flag.
- File always captures `DEBUG` and above.

---

## ⚠️ Assumptions

1. The app targets **USDT-M perpetual futures** on the testnet only.
2. **Hedge mode** is not supported — position side defaults to `BOTH`.
3. Quantities are passed as-is; it is the user's responsibility to respect the
   symbol's `stepSize` filter (visible in `/fapi/v1/exchangeInfo`).
4. Credentials are supplied via environment variables (not hard-coded).
5. The testnet base URL `https://testnet.binancefuture.com` is hard-coded as the
   default but can be overridden programmatically via `BinanceFuturesClient(base_url=...)`.

