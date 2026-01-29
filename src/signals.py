import pandas as pd

def generate_signals(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    ma7_prev = df["ma_7"].shift(1)
    ma21_prev = df["ma_21"].shift(1)

    cross_up = (ma7_prev <= ma21_prev) & (df["ma_7"] > df["ma_21"])
    cross_down = (ma7_prev >= ma21_prev) & (df["ma_7"] < df["ma_21"])

    buy = cross_up & (df["rsi"] < 40)
    sell = cross_down & (df["rsi"] > 60)

    df["signal"] = "HOLD"
    df.loc[buy, "signal"] = "BUY"
    df.loc[sell, "signal"] = "SELL"

    df["notes"] = ""
    df.loc[buy, "notes"] = "ma7 crossed above ma21 and rsi<40"
    df.loc[sell, "notes"] = "ma7 crossed below ma21 and rsi>60"

    df["llm_explanation"] = ""

    # debug flags
    df["_cross_up"] = cross_up
    df["_cross_down"] = cross_down
    df["_buy_rule"] = buy
    df["_sell_rule"] = sell

    return df