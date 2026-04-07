# backend/api/routes_flows.py

from fastapi import APIRouter, Query, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import FiiDiiDaily
from scrapers.nse_scraper import fetch_fii_dii_data
from scrapers.nifty_price import fetch_nifty_ohlcv, fetch_nifty_current
from models import NiftyOHLCV
import pandas as pd
from datetime import date

router = APIRouter(tags=["Flows"])


@router.get("/flows")
def get_flows(days: int = Query(default=30, ge=1, le=90)):
    """Returns FII/DII flow data for last N trading days."""
    db: Session = SessionLocal()
    try:
        records = (
            db.query(FiiDiiDaily)
            .order_by(FiiDiiDaily.date.desc())
            .limit(days)
            .all()
        )

        if not records:
            # Try fetching live data
            try:
                df = fetch_fii_dii_data(days=days)
                data = df.to_dict(orient="records")
                for d in data:
                    if hasattr(d.get("date"), "isoformat"):
                        d["date"] = d["date"].isoformat()[:10]
                return {"data": data, "source": "live", "count": len(data)}
            except Exception:
                return {"data": [], "source": "empty", "count": 0}

        data = [
            {
                "date": str(r.date),
                "fii_net_value": r.fii_net_value,
                "dii_net_value": r.dii_net_value,
                "fii_buy_value": r.fii_buy_value,
                "fii_sell_value": r.fii_sell_value,
                "dii_buy_value": r.dii_buy_value,
                "dii_sell_value": r.dii_sell_value,
                "net_combined": r.net_combined,
            }
            for r in reversed(records)
        ]
        return {"data": data, "source": "db", "count": len(data)}
    finally:
        db.close()


@router.post("/flows/refresh")
def refresh_flows():
    """Manually triggers NSE data refresh."""
    try:
        df = fetch_fii_dii_data(days=30)
        db: Session = SessionLocal()

        inserted = 0
        for _, row in df.iterrows():
            dt = row["date"].date() if hasattr(row["date"], "date") else row["date"]
            existing = db.query(FiiDiiDaily).filter(
                FiiDiiDaily.date == dt
            ).first()

            if not existing:
                record = FiiDiiDaily(
                    date=dt,
                    fii_net_value=row["fii_net_value"],
                    dii_net_value=row["dii_net_value"],
                    fii_buy_value=row["fii_buy_value"],
                    fii_sell_value=row["fii_sell_value"],
                    dii_buy_value=row["dii_buy_value"],
                    dii_sell_value=row["dii_sell_value"],
                    net_combined=row["net_combined"]
                )
                db.add(record)
                inserted += 1

        db.commit()
        db.close()
        return {"status": "success", "records_processed": len(df), "new_records": inserted}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nifty/current")
def get_nifty_current():
    """Returns current Nifty50 price snapshot."""
    try:
        return fetch_nifty_current()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/nifty/history")
def get_nifty_history(days: int = Query(default=30, ge=1, le=180)):
    """Returns Nifty50 OHLCV history."""
    db: Session = SessionLocal()
    try:
        records = (
            db.query(NiftyOHLCV)
            .order_by(NiftyOHLCV.date.desc())
            .limit(days)
            .all()
        )

        if not records:
            try:
                df = fetch_nifty_ohlcv(days=days)
                data = df.to_dict(orient="records")
                for d in data:
                    if hasattr(d.get("date"), "isoformat"):
                        d["date"] = d["date"].isoformat()[:10]
                return {"data": data, "source": "live", "count": len(data)}
            except Exception:
                return {"data": [], "source": "empty", "count": 0}

        data = [
            {
                "date": str(r.date),
                "open": r.open,
                "high": r.high,
                "low": r.low,
                "close": r.close,
                "volume": r.volume,
            }
            for r in reversed(records)
        ]
        return {"data": data, "source": "db", "count": len(data)}
    finally:
        db.close()
