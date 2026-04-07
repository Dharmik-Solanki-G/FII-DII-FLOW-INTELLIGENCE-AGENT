# backend/scrapers/__init__.py
# Scrapers package

from .nse_scraper import fetch_fii_dii_data
from .nifty_price import fetch_nifty_ohlcv, fetch_nifty_current
from .sector_scraper import fetch_sector_flows

__all__ = [
    "fetch_fii_dii_data",
    "fetch_nifty_ohlcv",
    "fetch_nifty_current",
    "fetch_sector_flows",
]
