"""
Quant Data Pipeline
===================
Downloads 3 years of daily OHLCV data for AAPL, MSFT, and TSLA using yfinance,
cleans it, enriches it with technical columns, and prints the last 5 rows.
"""

import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta



TICKERS = ["AAPL", "MSFT", "TSLA"]
END_DATE = datetime.today()
START_DATE = END_DATE - timedelta(days=3 * 365)


def download_and_save(tickers: list[str]) -> dict[str, pd.DataFrame]:
    """Download daily OHLCV data for each ticker and save to CSV."""
    raw: dict[str, pd.DataFrame] = {}
    for ticker in tickers:
        print(f"Downloading {ticker} …")
        df = yf.download(ticker, start=START_DATE, end=END_DATE, auto_adjust=True)
        # Flatten multi-level columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel("Ticker")
        csv_path = f"{ticker}_raw.csv"
        df.to_csv(csv_path)
        print(f"  → saved to {csv_path}")
        raw[ticker] = df
    return raw



def clean(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """
    • Convert the Date column / index to DatetimeIndex
    • Forward-fill missing values
    • Remove duplicate rows
    • Align all DataFrames to the common date range
    """
    cleaned: dict[str, pd.DataFrame] = {}
    for ticker, df in raw.items():
        df = df.copy()

        # Make sure Date is the index
        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"])
            df.set_index("Date", inplace=True)
        df.index = pd.to_datetime(df.index)
        df.index.name = "Date"

        df.ffill(inplace=True)

        df = df[~df.index.duplicated(keep="first")]

        cleaned[ticker] = df

    common_start = max(df.index.min() for df in cleaned.values())
    common_end = min(df.index.max() for df in cleaned.values())
    for ticker in cleaned:
        cleaned[ticker] = cleaned[ticker].loc[common_start:common_end]

    print(f"\nCommon date range: {common_start.date()} → {common_end.date()}")
    return cleaned



def add_features(cleaned: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """
    For each DataFrame add:
      • Daily_Return      – simple daily percentage return
      • Log_Return        – log return  ln(P_t / P_{t-1})
      • MA_20             – 20-day simple moving average of Close
      • MA_50             – 50-day simple moving average of Close
      • Rolling_Vol_30    – 30-day rolling std-dev of Daily_Return
    """
    enriched: dict[str, pd.DataFrame] = {}
    for ticker, df in cleaned.items():
        df = df.copy()
        df["Daily_Return"] = df["Close"].pct_change()
        df["Log_Return"] = np.log(df["Close"] / df["Close"].shift(1))
        df["MA_20"] = df["Close"].rolling(window=20).mean()
        df["MA_50"] = df["Close"].rolling(window=50).mean()
        df["Rolling_Vol_30"] = df["Daily_Return"].rolling(window=30).std()
        enriched[ticker] = df
    return enriched



def main() -> dict[str, pd.DataFrame]:
    raw = download_and_save(TICKERS)
    cleaned = clean(raw)
    enriched = add_features(cleaned)

    for ticker, df in enriched.items():
        print(f"\n{'=' * 60}")
        print(f"  {ticker} — last 5 rows")
        print(f"{'=' * 60}")
        print(df.tail(5).to_string())

    return enriched


if __name__ == "__main__":
    data = main()
