import pandas as pd


def calculate_ma(df: pd.DataFrame, period: int) -> pd.DataFrame:
    """
    Calculate moving average and add it to the DataFrame.

    Example:
        period=7  -> ma_7
        period=21 -> ma_21
    """
    df = df.copy()
    df[f"ma_{period}"] = df["close"].rolling(window=period).mean()
    return df


def calculate_rsi(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """
    Calculate RSI (Relative Strength Index).
    """
    df = df.copy()

    # 1. Price difference between days
    delta = df["close"].diff()

    # 2. Separate gains and losses
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    # 3. Rolling averages
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    # 4. RSI calculation
    rs = avg_gain / avg_loss
    df["rsi"] = 100 - (100 / (1 + rs))

    return df
