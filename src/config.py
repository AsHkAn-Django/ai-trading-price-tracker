import argparse
import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Config:
    symbol: str = "BTC-USD"
    days: int = 90
    outdir: str = "output"
    logdir: str = "logs"


def load_config() -> Config:
    load_dotenv()

    parser = argparse.ArgumentParser(description="BTC Price Tracker + Signal Snapshot")
    parser.add_argument("--symbol", default=os.getenv("SYMBOL", "BTC-USD"), help="Trading symbol (default: BTC-USD)")
    parser.add_argument("--days", type=int, default=int(os.getenv("DAYS", "90")), help="Days of history (default: 90)")
    parser.add_argument("--outdir", default=os.getenv("OUTDIR", "output"), help="Output directory (default: output)")
    parser.add_argument("--logdir", default=os.getenv("LOGDIR", "logs"), help="Log directory (default: logs)")

    args = parser.parse_args()

    return Config(
        symbol=args.symbol,
        days=args.days,
        outdir=args.outdir,
        logdir=args.logdir
    )