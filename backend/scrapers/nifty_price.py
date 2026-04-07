# backend/scrapers/nifty_price.py

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


def fetch_nifty_ohlcv(days: int = 90) -> pd.DataFrame:
    """
    Fetches Nifty50 OHLCV data from Yahoo Finance.
    Ticker: ^NSEI
    Returns DataFrame: date, open, high, low, close, volume
    """
    end = datetime.now()
    start = end - timedelta(days=days + 30)  # extra buffer for weekends/holidays

    try:
        ticker = yf.Ticker("^NSEI")
        df = ticker.history(start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
    except Exception:
        # Fallback ticker
        ticker = yf.Ticker("NIFTY50.NS")
        df = ticker.history(start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))

    if df.empty:
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])

    df = df.reset_index()
    df.columns = [c.lower() for c in df.columns]
    if "index" in df.columns:
        df = df.rename(columns={"index": "date"})
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)

    # Keep last N trading days
    df = df.tail(days).reset_index(drop=True)

    return df[["date", "open", "high", "low", "close", "volume"]]


def fetch_nifty_current() -> dict:
    """Returns current day Nifty price snapshot."""
    try:
        ticker = yf.Ticker("^NSEI")
        info = ticker.fast_info
        return {
            "last_price": round(info.last_price, 2),
            "day_high": round(info.day_high, 2),
            "day_low": round(info.day_low, 2),
            "prev_close": round(info.previous_close, 2),
            "change_pct": round(((info.last_price - info.previous_close) / info.previous_close) * 100, 2)
        }
    except Exception as e:
        print(f"Nifty current fetch error: {e}")
        return {
            "last_price": 0,
            "day_high": 0,
            "day_low": 0,
            "prev_close": 0,
            "change_pct": 0
        }


if __name__ == "__main__":
    print("Testing Nifty price fetcher...")
    df = fetch_nifty_ohlcv(days=10)
    print(f"Got {len(df)} rows:")
    print(df.head())
    print("\nCurrent:")
    print(fetch_nifty_current())
