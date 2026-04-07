# backend/api/routes_sectors.py

from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import SectorFlow
from scrapers.nse_scraper import fetch_sector_flows
from datetime import date

router = APIRouter(tags=["Sectors"])


@router.get("/sectors")
def get_sectors():
    """Returns current sector index performance data."""
    db: Session = SessionLocal()
    try:
        # Check DB for today's data first
        records = (
            db.query(SectorFlow)
            .filter(SectorFlow.date == date.today())
            .all()
        )

        if records:
            sectors = [
                {
                    "sector": r.sector,
                    "percent_change": r.percent_change,
                    "absolute_change": r.absolute_change,
                }
                for r in records
            ]
            return {"date": str(date.today()), "sectors": sectors, "source": "db"}

        # Fetch live
        try:
            df = fetch_sector_flows()
            if not df.empty:
                sectors = []
                for _, row in df.iterrows():
                    sectors.append({
                        "sector": row.get("sector", ""),
                        "percent_change": row.get("percentChange", 0),
                        "absolute_change": row.get("variation", 0),
                        "last": row.get("last", 0),
                    })

                    # Save to DB
                    db.add(SectorFlow(
                        date=date.today(),
                        sector=row.get("sector", ""),
                        percent_change=row.get("percentChange", 0),
                        absolute_change=row.get("variation", 0),
                    ))

                db.commit()
                return {"date": str(date.today()), "sectors": sectors, "source": "live"}
        except Exception as e:
            print(f"Live sector fetch failed: {e}")

        # Return mock data for demo
        mock_sectors = [
            {"sector": "AUTO", "percent_change": 1.2, "absolute_change": 285.5},
            {"sector": "BANK", "percent_change": 0.8, "absolute_change": 410.3},
            {"sector": "FMCG", "percent_change": -0.3, "absolute_change": -165.2},
            {"sector": "IT", "percent_change": -1.5, "absolute_change": -520.1},
            {"sector": "MEDIA", "percent_change": 0.2, "absolute_change": 4.5},
            {"sector": "METAL", "percent_change": 2.8, "absolute_change": 245.8},
            {"sector": "PHARMA", "percent_change": 0.5, "absolute_change": 85.3},
            {"sector": "REALTY", "percent_change": 1.8, "absolute_change": 15.2},
            {"sector": "ENERGY", "percent_change": -0.7, "absolute_change": -210.4},
            {"sector": "INFRA", "percent_change": 1.1, "absolute_change": 82.6},
            {"sector": "PSU BANK", "percent_change": 2.1, "absolute_change": 145.7},
            {"sector": "FINSERV", "percent_change": 0.4, "absolute_change": 95.2},
        ]
        return {"date": str(date.today()), "sectors": mock_sectors, "source": "mock"}
    finally:
        db.close()
