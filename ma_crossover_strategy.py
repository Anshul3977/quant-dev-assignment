"""
MA Crossover Strategy — AAPL
=============================
20/50-day moving-average crossover back-test.
  • BUY  when 20-day MA crosses ABOVE the 50-day MA
  • SELL when 20-day MA crosses BELOW the 50-day MA

Compares cumulative strategy returns against buy-and-hold.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

from quant_data_pipeline import main as build_data

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.family": "sans-serif",
    "axes.titlesize": 14,
    "axes.labelsize": 12,
})


def run_crossover_strategy(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply the 20/50-day MA crossover strategy.

    Returns a copy of the DataFrame with extra columns:
      Signal          1 = long, 0 = flat
      Position        Signal shifted by 1 day (trade on next open)
      Strategy_Return Daily return when in position
      Cum_Strategy    Cumulative strategy return (growth of $1)
      Cum_BuyHold     Cumulative buy-and-hold return (growth of $1)
    """
    df = df.copy()

    df["Signal"] = np.where(df["MA_20"] > df["MA_50"], 1, 0)

    # Shift by 1 day to avoid look-ahead bias
    df["Position"] = df["Signal"].shift(1).fillna(0).astype(int)
    df["Strategy_Return"] = df["Daily_Return"] * df["Position"]

    df["Cum_Strategy"] = (1 + df["Strategy_Return"]).cumprod()
    df["Cum_BuyHold"] = (1 + df["Daily_Return"]).cumprod()

    return df


def print_results(df: pd.DataFrame) -> None:
    """Print final cumulative values and basic stats."""
    strat_final = df["Cum_Strategy"].iloc[-1]
    bnh_final = df["Cum_BuyHold"].iloc[-1]


    entries = ((df["Position"] == 1) & (df["Position"].shift(1) == 0)).sum()

    print("\n" + "=" * 55)
    print("  AAPL — 20/50-day MA Crossover Back-test Results")
    print("=" * 55)
    print(f"  Period           : {df.index[0].date()}  →  {df.index[-1].date()}")
    print(f"  Number of trades : {entries}")
    print(f"  Strategy final   : ${strat_final:.4f}  ({(strat_final - 1) * 100:+.2f}%)")
    print(f"  Buy & Hold final : ${bnh_final:.4f}  ({(bnh_final - 1) * 100:+.2f}%)")
    print(f"  Excess return    : {(strat_final - bnh_final) * 100:+.2f} pp")
    print("=" * 55)


def plot_cumulative_returns(df: pd.DataFrame) -> None:
    """Plot cumulative strategy returns vs buy-and-hold."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(13, 8),
                                    gridspec_kw={"height_ratios": [3, 1]},
                                    sharex=True)


    ax1.plot(df.index, df["Cum_BuyHold"], label="Buy & Hold",
             linewidth=1.3, color="#1f77b4")
    ax1.plot(df.index, df["Cum_Strategy"], label="MA Crossover Strategy",
             linewidth=1.3, color="#ff7f0e")
    ax1.set_title("AAPL — Cumulative Returns: MA Crossover vs Buy & Hold")
    ax1.set_ylabel("Growth of $1")
    ax1.legend(fontsize=11, loc="upper left")
    ax1.grid(True, alpha=0.3)


    ax2.fill_between(df.index, df["Position"], step="post",
                     alpha=0.35, color="#2ca02c", label="In market")
    ax2.set_ylabel("Position")
    ax2.set_xlabel("Date")
    ax2.set_yticks([0, 1])
    ax2.set_yticklabels(["Out", "In"])
    ax2.legend(fontsize=10, loc="upper left")
    ax2.grid(True, alpha=0.3)

    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig("ma_crossover_strategy.png")
    print("\n✓  Saved ma_crossover_strategy.png\n")
    plt.close(fig)



def main() -> pd.DataFrame:
    data = build_data()
    aapl = data["AAPL"].dropna(subset=["MA_50"])

    result = run_crossover_strategy(aapl)
    print_results(result)
    plot_cumulative_returns(result)
    return result


if __name__ == "__main__":
    result = main()
