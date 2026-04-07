# backend/scrapers/sector_scraper.py
# Re-exports sector fetching from nse_scraper for convenience

from .nse_scraper import fetch_sector_flows

__all__ = ["fetch_sector_flows"]
