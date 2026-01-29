# 📈 BTC Price Tracker + Signal Snapshot

![Demo](demo/demo.gif)

> A production-ready data pipeline that fetches Bitcoin OHLC data, calculates technical indicators (MA + RSI), generates trading signals, and exports clean reports.

---

## 🎯 Problem This Solves

Traders and analysts need:
- **Automated data collection** — no manual copy-pasting from exchanges
- **Consistent signal generation** — same rules applied every time
- **Clean exports** — ready for analysis or feeding into other tools
- **Reliability** — retries, logs, and health checks for unattended runs

---

## 🚀 What It Does

1. **Fetches OHLC data** from Yahoo Finance (BTC-USD, last 90 days)
2. **Calculates indicators**: 7-day MA, 21-day MA, 14-period RSI
3. **Generates signals**:
   - `BUY` = MA7 crosses above MA21 AND RSI < 40 (oversold)
   - `SELL` = MA7 crosses below MA21 AND RSI > 60 (overbought)
   - `HOLD` = everything else
4. **Exports clean CSV** with fixed column contract
5. **Creates chart** with price, MAs, and signal markers
6. **Writes health check** (`last_success.json`) for monitoring

---

## 📁 Project Structure

```
ai-trading-week1-price-tracker/
│
├── src/                    # Core Python modules
│   ├── __init__.py
│   ├── config.py          # Loads .env + CLI args
│   ├── logger.py          # JSON structured logging
│   ├── retry.py           # Retry with exponential backoff
│   ├── health_check.py    # Writes last_success.json
│   ├── fetch_data.py      # Downloads OHLC from yfinance
│   ├── indicators.py      # MA + RSI calculations
│   ├── signals.py         # Signal generation logic
│   ├── plot.py            # Chart creation
│   └── main.py            # Pipeline entry point
│
├── output/                 # Generated artifacts
│   ├── signals.csv        # Final output (fixed columns)
│   ├── ohlc.csv           # Raw OHLC (intermediate)
│   ├── chart.png          # Price chart with signals
│   └── last_success.json  # Health check timestamp
│
├── logs/
│   └── app.log            # JSON-structured logs
│
├── demo/
│   └── demo.gif           # Demo recording
│
├── docs/
│   └── PRICING.md         # Package pricing
│
├── .env.example           # Config template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🔧 How to Run

### 1. Setup

```bash
# Clone and enter directory
git clone https://github.com/YOUR_USERNAME/ai-trading-week1-price-tracker.git
cd ai-trading-week1-price-tracker

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure (Optional)

Copy and edit the environment file:

```bash
cp .env.example .env
```

Edit `.env`:
```env
SYMBOL=BTC-USD    # Crypto/stock symbol
DAYS=90           # Days of historical data
OUTDIR=output     # Output directory
LOGDIR=logs       # Log directory
```

### 3. Run

```bash
# Basic run (uses defaults or .env)
python -m src.main

# With CLI arguments
python -m src.main --symbol ETH-USD --days 60 --outdir custom_output
```

### 4. Check Output

After running:
- `output/signals.csv` — Your signal data
- `output/chart.png` — Visual chart
- `output/last_success.json` — Health check (confirms successful run)
- `logs/app.log` — JSON logs for debugging

---

## 📊 Output Contract (signals.csv)

The CSV always has these columns in this exact order:

| Column | Type | Description |
|--------|------|-------------|
| `date` | datetime | Timestamp |
| `open` | float | Open price |
| `high` | float | High price |
| `low` | float | Low price |
| `close` | float | Close price |
| `volume` | int | Trading volume |
| `ma_7` | float | 7-day moving average |
| `ma_21` | float | 21-day moving average |
| `rsi` | float | 14-period RSI |
| `signal` | string | BUY / SELL / HOLD |
| `notes` | string | Human-readable explanation |
| `llm_explanation` | string | Reserved for Week 3 AI explainer |

---

## 🧠 How the Code Works (Learn This!)

### Data Flow

```
┌─────────────┐    ┌──────────────┐    ┌──────────────┐    ┌────────────┐
│ fetch_data  │───►│  indicators  │───►│   signals    │───►│   output   │
│   (yfinance)│    │  (MA + RSI)  │    │ (BUY/SELL)   │    │  (CSV+PNG) │
└─────────────┘    └──────────────┘    └──────────────┘    └────────────┘
```

### Module Breakdown

#### `config.py` — Configuration Loading
```python
# 1. Loads .env file (if exists)
# 2. Parses CLI arguments (--symbol, --days, etc.)
# 3. Returns a Config dataclass with all settings
```

**Why?** Separates configuration from logic. Easy to change settings without touching code.

---

#### `logger.py` — JSON Structured Logging
```python
# Creates a logger that outputs:
# {"ts": "2026-01-29T15:00:00Z", "level": "INFO", "msg": "starting run"}
```

**Why?** JSON logs are:
- Machine-parseable (grep, jq, log aggregators)
- Include timestamps automatically
- Professional/production-ready

---

#### `retry.py` — Retry with Exponential Backoff
```python
# retry(fn, attempts=3, base_delay=1.0, backoff=2.0)
#
# Attempt 1: try fn() — if fail, wait 1 second
# Attempt 2: try fn() — if fail, wait 2 seconds
# Attempt 3: try fn() — if fail, raise exception
```

**Why?** Network requests fail randomly. Retrying with increasing delays is industry standard.

---

#### `health_check.py` — Success Marker
```python
# Writes: {"ok": true, "timestamp_utc": "...", "symbol": "BTC-USD", "days": 90}
```

**Why?** External monitoring can check `last_success.json`:
- If file missing → script never ran
- If timestamp old → script crashed/hung
- Easy "dead man switch" for alerts

---

#### `fetch_data.py` — OHLC Download
```python
# 1. Calculate date range (today - N days)
# 2. Call yfinance API
# 3. Handle MultiIndex columns (yfinance quirk)
# 4. Normalize column names (Open → open)
# 5. Validate required columns exist
```

**Why?** Clean data = clean analysis. Garbage in, garbage out.

---

#### `indicators.py` — Technical Indicators

**Moving Average (MA):**
```python
df["ma_7"] = df["close"].rolling(window=7).mean()
```
Rolling window = look at last N days, calculate average. MA smooths out noise.

**RSI (Relative Strength Index):**
```python
# 1. Calculate daily price changes (diff)
# 2. Separate gains (positive) and losses (negative)
# 3. Average gains and losses over 14 periods
# 4. RS = avg_gain / avg_loss
# 5. RSI = 100 - (100 / (1 + RS))
```

RSI ranges 0-100:
- < 30 = oversold (might go up)
- > 70 = overbought (might go down)

---

#### `signals.py` — Signal Generation

```python
# Crossover detection:
cross_up = (ma7_prev <= ma21_prev) & (ma7_now > ma21_now)
# Yesterday MA7 was below MA21, today MA7 is above → crossed UP

# Signal rules:
BUY  = cross_up AND rsi < 40   # Bullish crossover + oversold
SELL = cross_down AND rsi > 60 # Bearish crossover + overbought
HOLD = everything else
```

**Why RSI filter?** Without it, you'd get signals during sideways markets. RSI confirms momentum.

---

#### `plot.py` — Chart Generation

```python
# 1. Create figure with matplotlib
# 2. Plot close price as main line
# 3. Plot MA7 and MA21 as overlay lines
# 4. Add scatter markers for BUY signals (green)
# 5. Add scatter markers for SELL signals (red)
# 6. Add legend, title, axis labels
# 7. Save as PNG
```

**Why charts?** Visual proof sells. Clients trust what they can see.

---

#### `main.py` — Orchestrator

```python
def main():
    # 1. Load config
    cfg = load_config()

    # 2. Setup logging
    logger = setup_logger(cfg.logdir)

    # 3. Fetch data WITH retry
    df = retry(fetch_ohlc, attempts=3)

    # 4. Calculate indicators
    df = calculate_ma(df, 7)
    df = calculate_ma(df, 21)
    df = calculate_rsi(df, 14)

    # 5. Generate signals
    df = generate_signals(df)

    # 6. Create chart
    create_chart(df, "output/chart.png")

    # 7. Export CSV
    df.to_csv("output/signals.csv")

    # 8. Write health check
    write_last_success(cfg.outdir)
```

---

## 🛡️ Reliability Features

| Feature | What It Does |
|---------|--------------|
| **JSON Logging** | Structured logs for debugging + monitoring |
| **Retry + Backoff** | 3 attempts with 1s → 2s → 4s delays |
| **Health Check** | `last_success.json` proves the script ran |
| **Validation** | Missing columns → clean error message |
| **Output Contract** | CSV columns never change (downstream tools won't break) |

---

## 🔍 Troubleshooting

### Where are my files?

| File | Location |
|------|----------|
| Signals data | `output/signals.csv` |
| Chart image | `output/chart.png` |
| Health check | `output/last_success.json` |
| Logs | `logs/app.log` |

### Common Issues

**"No data returned for symbol"**
- Check symbol is valid (e.g., `BTC-USD`, `ETH-USD`, `AAPL`)
- Check internet connection
- yfinance occasionally has outages — retry later

**"Missing expected column"**
- yfinance changed their API response
- Update yfinance: `pip install --upgrade yfinance`

**No signals generated (all HOLD)**
- This is normal! The strategy is conservative
- Signals only fire when crossover AND RSI align on same day
- Try more days (`--days 180`) or adjust RSI thresholds in `signals.py`

---


## ⏰ VPS Scheduling (Cron)

Run automatically every 6 hours:
```bash
# Edit crontab
crontab -e

# Add this line (runs at 00:00, 06:00, 12:00, 18:00)
0 */6 * * * cd /path/to/ai-trading-week1-price-tracker && /path/to/venv/bin/python -m src.main >> /var/log/btc-tracker.log 2>&1
```

Check last run:
```bash
cat output/last_success.json
```

## 💰 Pricing

| Package | Price | Includes |
|---------|-------|----------|
| **Starter** | $100–150 | Script + CSV export + 3 days support |
| **Growth** | $200–250 | + Custom symbols + email alerts |
| **Premium** | $300+ | + Deployment + 1 week support |

---

## 📬 Contact

**Ashkan** — Python Backend Developer
- Upwork:
- GitHub:

---

## 📝 License

MIT License — Use freely, attribution appreciated.