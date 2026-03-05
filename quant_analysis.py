"""
Quant Analysis — Statistics & Plots
====================================
Imports the enriched data from quant_data_pipeline, prints summary statistics
and a correlation matrix, then generates plots.
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np

from quant_data_pipeline import main as build_data


plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.family": "sans-serif",
    "axes.titlesize": 14,
    "axes.labelsize": 12,
})
sns.set_style("whitegrid")

TRADING_DAYS = 252  # annualisation factor



def print_summary_stats(data: dict[str, pd.DataFrame]) -> None:
    """Print mean daily return, std of returns, and annualized volatility."""
    print("\n" + "=" * 62)
    print(f"  {'Ticker':<8} {'Mean Daily Ret':>16} {'Std Daily Ret':>16} {'Ann. Volatility':>16}")
    print("=" * 62)
    for ticker, df in data.items():
        ret = df["Daily_Return"].dropna()
        mean_ret = ret.mean()
        std_ret = ret.std()
        ann_vol = std_ret * np.sqrt(TRADING_DAYS)
        print(f"  {ticker:<8} {mean_ret:>16.6f} {std_ret:>16.6f} {ann_vol:>16.4f}")
    print("=" * 62)



def build_correlation_matrix(data: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Compute and print the correlation matrix of daily returns."""
    returns = pd.DataFrame(
        {t: df["Daily_Return"] for t, df in data.items()}
    ).dropna()

    corr = returns.corr()
    print("\nDaily Returns — Correlation Matrix")
    print(corr.to_string(float_format="{:.4f}".format))
    return corr



def plot_closing_prices(data: dict[str, pd.DataFrame]) -> None:
    """Closing-price history for all 3 stocks (normalised to 100)."""
    fig, ax = plt.subplots(figsize=(12, 5))
    for ticker, df in data.items():
        normalised = df["Close"] / df["Close"].iloc[0] * 100
        ax.plot(df.index, normalised, linewidth=1.4, label=ticker)

    ax.set_title("Normalised Closing Price History (base = 100)")
    ax.set_xlabel("Date")
    ax.set_ylabel("Normalised Price")
    ax.legend(fontsize=11)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig("closing_price_history.png")
    print("\n✓  Saved closing_price_history.png")
    plt.close(fig)


def plot_aapl_ma(data: dict[str, pd.DataFrame]) -> None:
    """AAPL close price with 20-day & 50-day moving averages."""
    df = data["AAPL"]
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(df.index, df["Close"], linewidth=1.2, label="Close", color="#1f77b4")
    ax.plot(df.index, df["MA_20"], linewidth=1.0, label="20-day MA",
            linestyle="--", color="#ff7f0e")
    ax.plot(df.index, df["MA_50"], linewidth=1.0, label="50-day MA",
            linestyle="--", color="#2ca02c")

    ax.set_title("AAPL — Close Price vs Moving Averages")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend(fontsize=11)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig("aapl_moving_averages.png")
    print("✓  Saved aapl_moving_averages.png")
    plt.close(fig)


def plot_correlation_heatmap(corr: pd.DataFrame) -> None:
    """Heatmap of the daily-returns correlation matrix."""
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(
        corr,
        annot=True,
        fmt=".3f",
        cmap="coolwarm",
        vmin=-1,
        vmax=1,
        linewidths=0.8,
        square=True,
        cbar_kws={"label": "Pearson r"},
        ax=ax,
    )
    ax.set_title("Daily Returns — Correlation Matrix")
    ax.set_xlabel("Stock")
    ax.set_ylabel("Stock")
    fig.tight_layout()
    fig.savefig("correlation_heatmap.png")
    print("✓  Saved correlation_heatmap.png")
    plt.close(fig)



def main() -> None:
    data = build_data()

    print_summary_stats(data)
    corr = build_correlation_matrix(data)

    plot_closing_prices(data)
    plot_aapl_ma(data)
    plot_correlation_heatmap(corr)

    print("\nDone — all plots saved as PNG files.\n")


if __name__ == "__main__":
    main()
