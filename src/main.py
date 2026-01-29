from pathlib import Path

from src.config import load_config
from src.logger import setup_logger
from src.retry import retry
from src.health_check import write_last_success
from src.fetch_data import fetch_ohlc
from src.indicators import calculate_ma, calculate_rsi
from src.signals import generate_signals
from src.plot import create_chart


def main():
    cfg = load_config()
    logger = setup_logger(cfg.logdir)
    Path(cfg.outdir).mkdir(parents=True, exist_ok=True)

    logger.info(f"starting run symbol={cfg.symbol} days={cfg.days}")

    def _do_fetch():
        return fetch_ohlc(cfg.symbol, cfg.days)

    df = retry(
        _do_fetch,
        attempts=3,
        base_delay=1.0,
        backoff=2.0,
        on_retry=lambda attempt, err, delay: logger.info(
            f"retrying attempt={attempt} error={type(err).__name__} delay={delay}"
        ),
    )

    # Save intermediate OHLC for debugging
    ohlc_path = Path(cfg.outdir) / "ohlc.csv"
    df.to_csv(ohlc_path, index=False, lineterminator='\n')
    logger.info(f"saved raw ohlc rows={len(df)} path={str(ohlc_path)}")

    # Indicators
    df = calculate_ma(df, 7)
    df = calculate_ma(df, 21)
    df = calculate_rsi(df, 14)

    # Save OHLC with indicators (for debugging)
    ohlc_indicators_path = Path(cfg.outdir) / "ohlc_with_indicators.csv"
    df.to_csv(ohlc_indicators_path, index=False, lineterminator='\n')
    logger.info(f"saved ohlc+indicators path={str(ohlc_indicators_path)}")

    # Signals
    df = generate_signals(df)

    logger.info(
        f"debug cross_up={int(df['_cross_up'].sum())} "
        f"cross_down={int(df['_cross_down'].sum())} "
        f"buy={int(df['_buy_rule'].sum())} sell={int(df['_sell_rule'].sum())}"
    )

    chart_path = Path(cfg.outdir) / "chart.png"
    create_chart(df, chart_path)
    logger.info(f"saved chart path={str(chart_path)}")

    # Output contract: fixed columns + order
    out_cols = [
        "date", "open", "high", "low", "close", "volume",
        "ma_7", "ma_21", "rsi",
        "signal", "notes", "llm_explanation"
    ]
    df_out = df[out_cols].copy()

    out_path = Path(cfg.outdir) / "signals.csv"
    df_out.to_csv(out_path, index=False, lineterminator='\n')
    logger.info(f"saved signals rows={len(df_out)} path={str(out_path)}")

    # quick summary (teaching: observability)
    buy_count = (df_out["signal"] == "BUY").sum()
    sell_count = (df_out["signal"] == "SELL").sum()
    logger.info(f"signals summary buy={buy_count} sell={sell_count} hold={len(df_out)-buy_count-sell_count}")

    write_last_success(cfg.outdir, meta={"symbol": cfg.symbol, "days": cfg.days})
    logger.info("finished ok")


if __name__ == "__main__":
    main()