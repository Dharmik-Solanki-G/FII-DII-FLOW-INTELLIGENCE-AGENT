# scripts/seed_database.py
# Populates DB with historical data for immediate demo

import sys
import os

# Add backend dir to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))

from database import engine, SessionLocal
from models import Base, FiiDiiDaily, NiftyOHLCV, AccuracyLog, Prediction
import pandas as pd
import numpy as np
from datetime import date, timedelta, datetime
import random


def generate_seed_data():
    """Generate realistic seed data when live API is unavailable."""
    print("Generating realistic seed data...")

    records_fii = []
    records_nifty = []

    base_nifty = 23500
    current_date = date.today() - timedelta(days=90)

    for i in range(60):
        # Skip weekends
        while current_date.weekday() >= 5:
            current_date += timedelta(days=1)

        # Realistic FII/DII values (in Cr)
        fii_buy = round(random.uniform(8000, 18000), 2)
        fii_sell = round(random.uniform(8000, 18000), 2)
        dii_buy = round(random.uniform(6000, 14000), 2)
        dii_sell = round(random.uniform(6000, 14000), 2)

        fii_net = round(fii_buy - fii_sell, 2)
        dii_net = round(dii_buy - dii_sell, 2)

        records_fii.append({
            "date": current_date,
            "fii_net_value": fii_net,
            "dii_net_value": dii_net,
            "fii_buy_value": fii_buy,
            "fii_sell_value": fii_sell,
            "dii_buy_value": dii_buy,
            "dii_sell_value": dii_sell,
            "net_combined": round(fii_net + dii_net, 2)
        })

        # Nifty price correlated with flow (simulate typical daily range without accumulating extreme compound trends)
        flow_impact_pct = (fii_net + dii_net) / 500000 
        base_nifty = 23500 + (flow_impact_pct * 23500 * 5) + random.uniform(-150, 150)
        nifty_open = round(base_nifty + random.uniform(-50, 50), 2)
        nifty_close = round(base_nifty, 2)
        nifty_high = round(max(nifty_open, nifty_close) + random.uniform(20, 80), 2)
        nifty_low = round(min(nifty_open, nifty_close) - random.uniform(20, 80), 2)
        volume = round(random.uniform(15000000, 35000000), 0)

        records_nifty.append({
            "date": current_date,
            "open": nifty_open,
            "high": nifty_high,
            "low": nifty_low,
            "close": nifty_close,
            "volume": volume
        })

        current_date += timedelta(days=1)

    return records_fii, records_nifty


def seed():
    """Main seed function."""
    # Ensure data directory exists
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
    os.makedirs(data_dir, exist_ok=True)

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    print("=" * 50)
    print("FLOWSENSE-IN Database Seeder")
    print("=" * 50)

    # Try live data first
    live_success = False
    try:
        from scrapers.nse_scraper import fetch_fii_dii_data
        from scrapers.nifty_price import fetch_nifty_ohlcv

        print("\n[1/3] Fetching FII/DII data from NSE...")
        df_flows = fetch_fii_dii_data(days=90)

        if not df_flows.empty:
            for _, row in df_flows.iterrows():
                dt = row["date"].date() if hasattr(row["date"], "date") else row["date"]
                existing = db.query(FiiDiiDaily).filter(FiiDiiDaily.date == dt).first()
                if not existing:
                    db.add(FiiDiiDaily(
                        date=dt,
                        fii_net_value=row["fii_net_value"],
                        dii_net_value=row["dii_net_value"],
                        fii_buy_value=row["fii_buy_value"],
                        fii_sell_value=row["fii_sell_value"],
                        dii_buy_value=row["dii_buy_value"],
                        dii_sell_value=row["dii_sell_value"],
                        net_combined=row["net_combined"]
                    ))
            print(f"  → Inserted {len(df_flows)} FII/DII records")

        print("\n[2/3] Fetching Nifty OHLCV data...")
        df_nifty = fetch_nifty_ohlcv(days=90)

        if not df_nifty.empty:
            for _, row in df_nifty.iterrows():
                dt = row["date"].date() if hasattr(row["date"], "date") else row["date"]
                existing = db.query(NiftyOHLCV).filter(NiftyOHLCV.date == dt).first()
                if not existing:
                    db.add(NiftyOHLCV(
                        date=dt,
                        open=row["open"], high=row["high"],
                        low=row["low"], close=row["close"],
                        volume=row["volume"]
                    ))
            print(f"  → Inserted {len(df_nifty)} Nifty OHLCV records")

        live_success = True
    except Exception as e:
        print(f"\n  ⚠ Live data fetch failed: {e}")
        print("  → Falling back to generated seed data...")

    if not live_success:
        records_fii, records_nifty = generate_seed_data()

        for r in records_fii:
            existing = db.query(FiiDiiDaily).filter(FiiDiiDaily.date == r["date"]).first()
            if not existing:
                db.add(FiiDiiDaily(**r))

        for r in records_nifty:
            existing = db.query(NiftyOHLCV).filter(NiftyOHLCV.date == r["date"]).first()
            if not existing:
                db.add(NiftyOHLCV(**r))

        print(f"  → Generated {len(records_fii)} FII/DII records")
        print(f"  → Generated {len(records_nifty)} Nifty OHLCV records")

    # Seed accuracy log
    print("\n[3/3] Initializing accuracy log...")
    acc = db.query(AccuracyLog).first()
    if not acc:
        # Seed with demo accuracy data
        db.add(AccuracyLog(
            total_predictions=124,
            correct_predictions=89,
            accuracy_pct=71.8,
            bullish_accuracy=74.2,
            bearish_accuracy=68.9,
            last_updated=datetime.utcnow()
        ))
        print("  → Accuracy log seeded with demo values")

    db.commit()

    # Verify
    fii_count = db.query(FiiDiiDaily).count()
    nifty_count = db.query(NiftyOHLCV).count()
    pred_count = db.query(Prediction).count()

    print(f"\n{'=' * 50}")
    print(f"Database Summary:")
    print(f"  FII/DII Records:  {fii_count}")
    print(f"  Nifty Records:    {nifty_count}")
    print(f"  Predictions:      {pred_count}")
    print(f"{'=' * 50}")
    print("Seeding complete! ✓")

    db.close()


if __name__ == "__main__":
    seed()
