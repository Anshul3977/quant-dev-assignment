# 📈 Quant Stock Analysis & MA Crossover Strategy

A Python-based quantitative analysis toolkit that downloads historical stock data, computes technical indicators, and backtests a moving-average crossover strategy.

**Tickers covered:** AAPL · MSFT · TSLA &nbsp;|&nbsp; **Data window:** 3 years of daily OHLCV

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Setup](#setup)
- [Usage](#usage)
- [Data Cleaning & Missing Values](#data-cleaning--missing-values)
- [Technical Indicators](#technical-indicators)
- [MA Crossover Strategy](#ma-crossover-strategy)
- [Key Assumptions](#key-assumptions)
- [Sample Output](#sample-output)

---

## Features

| Module | What it does |
|--------|-------------|
| `quant_data_pipeline.py` | Downloads OHLCV data via **yfinance**, cleans it, adds technical columns |
| `quant_analysis.py` | Prints summary statistics, correlation matrix, and generates 3 plots |
| `ma_crossover_strategy.py` | Backtests a 20/50-day MA crossover strategy on AAPL and compares it to buy-and-hold |

---

## Project Structure

```
Quant/
├── quant_data_pipeline.py      # Download, clean & enrich data
├── quant_analysis.py           # Summary stats & visualisations
├── ma_crossover_strategy.py    # MA crossover backtest
├── AAPL_raw.csv                # Generated raw data
├── MSFT_raw.csv
├── TSLA_raw.csv
├── closing_price_history.png   # Generated plots
├── aapl_moving_averages.png
├── correlation_heatmap.png
├── ma_crossover_strategy.png
└── README.md
```

---

## Setup

### Prerequisites

- Python 3.10+

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/Anshul3977/quant-dev-assignment.git
cd quant-dev-assignment

# 2. Create a virtual environment (recommended)
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install yfinance pandas numpy matplotlib seaborn
```

### Running

```bash
# Step 1 — Download, clean & enrich data (also saves CSVs)
python quant_data_pipeline.py

# Step 2 — Summary statistics & plots
python quant_analysis.py

# Step 3 — MA crossover backtest
python ma_crossover_strategy.py
```

> **Note:** `quant_analysis.py` and `ma_crossover_strategy.py` both import from `quant_data_pipeline.py`, so they will automatically download fresh data if the CSVs don't exist yet.

---

## Data Cleaning & Missing Values

All cleaning is handled in `quant_data_pipeline.clean()`:

| Step | Detail |
|------|--------|
| **DateTime index** | The `Date` column is converted to a `DatetimeIndex` and set as the DataFrame index. |
| **Forward-fill** | Missing values (e.g. from holidays observed by one exchange but not another, or occasional data gaps) are filled using **forward-fill** (`ffill`). This propagates the last known value forward, which is the standard approach in financial time-series because the most recent price is the best estimate until a new observation arrives. |
| **Duplicate removal** | Duplicate index entries are removed, keeping the first occurrence. |
| **Common date alignment** | All three DataFrames are trimmed to the **intersection** of their date ranges so that cross-stock comparisons are always on matching dates. |

---

## Technical Indicators

Each enriched DataFrame contains the following added columns:

| Column | Formula |
|--------|---------|
| `Daily_Return` | `(P_t − P_{t−1}) / P_{t−1}` — simple percentage return |
| `Log_Return` | `ln(P_t / P_{t−1})` — continuously compounded return |
| `MA_20` | 20-day simple moving average of Close |
| `MA_50` | 50-day simple moving average of Close |
| `Rolling_Vol_30` | 30-day rolling standard deviation of `Daily_Return` |

---

## MA Crossover Strategy

### How it works

The **20/50-day moving-average crossover** is a classic trend-following strategy:

1. **Buy signal** — When the short-term MA (20-day) crosses **above** the long-term MA (50-day), it signals upward momentum → go **long**.
2. **Sell signal** — When the 20-day MA crosses **below** the 50-day MA, it signals weakening momentum → go **flat** (exit the position).

### Implementation details

- **Signal generation:** A binary signal column is set to `1` (long) when `MA_20 > MA_50`, and `0` (flat) otherwise.
- **Look-ahead bias prevention:** The position is shifted by one day — a signal generated at today's close is acted upon at the **next** trading day's open.
- **Strategy return:** On days the strategy is in market, its return equals the market's daily return; on days it is flat, the return is zero.
- **Comparison:** Cumulative returns are computed for both the strategy and a simple buy-and-hold benchmark.

### Output

- Printed summary: period, number of trades, final strategy value, final buy-and-hold value, and excess return.
- A two-panel PNG chart: cumulative returns on top, position indicator (in/out) on the bottom.

---

## Key Assumptions

| # | Assumption | Rationale |
|---|-----------|-----------|
| 1 | **No transaction costs or slippage** | Trades are assumed to execute at the closing price with zero commission. Real-world costs would reduce strategy returns. |
| 2 | **Fully invested or fully flat** | The strategy invests 100% of capital when in-market and holds 0% when out. No partial positions or leverage. |
| 3 | **No short-selling** | The strategy only goes long or stays flat — it never profits from downward moves. |
| 4 | **Forward-fill for missing data** | The last observed price is the best available estimate. This avoids introducing artificial returns from interpolation. |
| 5 | **Adjusted close prices** | `yfinance` `auto_adjust=True` is used, so prices are already adjusted for splits and dividends. |
| 6 | **Daily granularity** | All signals and returns use end-of-day data. Intraday price movements are ignored. |
| 7 | **No survivorship bias** | Only three well-known, actively traded tickers are used; results may not generalise to smaller or delisted stocks. |

---

## Sample Output

### Summary Statistics

```
  Ticker     Mean Daily Ret    Std Daily Ret  Ann. Volatility
  AAPL             0.000861         0.016187           0.2570
  MSFT             0.000749         0.014897           0.2365
  TSLA             0.001652         0.036763           0.5836
```

### Correlation Matrix

```
       AAPL   MSFT   TSLA
AAPL 1.0000 0.4361 0.4216
MSFT 0.4361 1.0000 0.3555
TSLA 0.4216 0.3555 1.0000
```

### Charts

#### 1. Normalised Closing Price History

![Closing Price History](closing_price_history.png)

#### 2. AAPL — Close Price vs Moving Averages

![AAPL Moving Averages](aapl_moving_averages.png)

#### 3. Daily Returns Correlation Heatmap

![Correlation Heatmap](correlation_heatmap.png)

#### 4. MA Crossover Strategy — Cumulative Returns vs Buy & Hold

![MA Crossover Strategy](ma_crossover_strategy.png)

---

## License

This project is provided for **educational and research purposes only**. It is not financial advice.
