import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from pathlib import Path


def create_chart(df: pd.DataFrame, save_path: str) -> None:
    """
    Create price chart with MAs and signal markers.

    - Blue line: Close price
    - Orange line: MA7
    - Green line: MA21
    - Green triangle up: BUY signal
    - Red triangle down: SELL signal
    """
    fig, ax = plt.subplots(figsize=(12, 6))

    # Convert date column to datetime if needed
    dates = pd.to_datetime(df["date"])

    # Plot price and MAs
    ax.plot(dates, df["close"], label="Close", color="#2196F3", linewidth=1.5)
    ax.plot(dates, df["ma_7"], label="MA7", color="#FF9800", linewidth=1, alpha=0.8)
    ax.plot(dates, df["ma_21"], label="MA21", color="#4CAF50", linewidth=1, alpha=0.8)

    # Mark BUY signals
    buy_mask = df["signal"] == "BUY"
    if buy_mask.any():
        ax.scatter(
            dates[buy_mask],
            df.loc[buy_mask, "close"],
            marker="^",
            s=100,
            color="#00C853",
            label="BUY",
            zorder=5,
            edgecolors="black",
            linewidths=0.5
        )

    # Mark SELL signals
    sell_mask = df["signal"] == "SELL"
    if sell_mask.any():
        ax.scatter(
            dates[sell_mask],
            df.loc[sell_mask, "close"],
            marker="v",
            s=100,
            color="#FF1744",
            label="SELL",
            zorder=5,
            edgecolors="black",
            linewidths=0.5
        )

    # Formatting
    ax.set_title("BTC-USD Price with MA Crossover Signals", fontsize=14, fontweight="bold")
    ax.set_xlabel("Date")
    ax.set_ylabel("Price (USD)")
    ax.legend(loc="upper left")
    ax.grid(True, alpha=0.3)

    # Format x-axis dates
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(interval=2))
    plt.xticks(rotation=45)

    plt.tight_layout()

    # Save
    Path(save_path).parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(save_path, dpi=150, bbox_inches="tight")
    plt.close()