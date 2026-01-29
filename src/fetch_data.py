from datetime import datetime, timedelta
import pandas as pd
import yfinance as yf

def fetch_ohlc(symbol: str, days: int) -> pd.DataFrame:
    end = datetime.utcnow()
    start = end - timedelta(days=days)

    df = yf.download(
        symbol,
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        interval="1d",
        auto_adjust=False,
        progress=False,
        group_by="column",
    )

    if df is None or df.empty:
        raise ValueError(f"No data returned for symbol={symbol}")

    # yfinance can return MultiIndex columns like (Open, BTC-USD)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)

    # normalize columns
    df = df.rename(columns={
        "Open": "open",
        "High": "high",
        "Low": "low",
        "Close": "close",
        "Adj Close": "adj_close",
        "Volume": "volume",
    })

    df.index = pd.to_datetime(df.index)
    df = df.reset_index().rename(columns={"Date": "date"})

    keep = ["date", "open", "high", "low", "close", "volume"]
    for col in keep:
        if col not in df.columns:
            raise ValueError(f"Missing expected column: {col}")

    return df[keep].copy()