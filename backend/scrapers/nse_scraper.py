# backend/scrapers/nse_scraper.py

import httpx
import pandas as pd
from datetime import datetime, timedelta
import json
import time

NSE_BASE = "https://www.nseindia.com"
NSE_FII_DII_API = "https://www.nseindia.com/api/fiidiiTradeReact"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Referer": "https://www.nseindia.com/reports-indices-fii-dii",
    "Connection": "keep-alive",
    "sec-ch-ua": '"Not_A Brand";v="8", "Chromium";v="120"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
}

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
]


def get_nse_session(ua_index: int = 0) -> httpx.Client:
    """
    Creates a session with NSE cookies.
    MUST visit homepage first to get cookies before hitting API.
    """
    headers = HEADERS.copy()
    headers["User-Agent"] = USER_AGENTS[ua_index % len(USER_AGENTS)]
    client = httpx.Client(headers=headers, follow_redirects=True, timeout=30)
    # Prime the session by visiting homepage
    client.get(NSE_BASE)
    time.sleep(2)
    # Visit the reports page to get proper referer cookies
    client.get("https://www.nseindia.com/reports-indices-fii-dii")
    time.sleep(2)
    return client


def fetch_fii_dii_data(days: int = 30) -> pd.DataFrame:
    """
    Fetches FII/DII flow data for the last N trading days.
    Returns DataFrame with columns:
      date, fii_net_value, dii_net_value, fii_buy_value, fii_sell_value,
      dii_buy_value, dii_sell_value, net_combined
    Values are in INR Crores.
    """
    # Try up to 3 times with different user agents
    last_error = None
    for attempt in range(3):
        try:
            client = get_nse_session(ua_index=attempt)
            response = client.get(NSE_FII_DII_API)
            response.raise_for_status()
            data = response.json()
            client.close()
            break
        except Exception as e:
            last_error = e
            if 'client' in locals():
                client.close()
            time.sleep(2)
    else:
        raise RuntimeError(f"NSE API fetch failed after 3 attempts: {last_error}")

    # NSE returns list of dicts with keys:
    # { "date": "DD-Mon-YYYY", "category": "FII/FPI" or "DII",
    #   "buyValue": "12345.67", "sellValue": "11234.56", "netValue": "1111.11" }

    records = []
    date_groups = {}

    for item in data:
        date_str = item.get("date", "")
        category = item.get("category", "").upper()

        try:
            date = datetime.strptime(date_str, "%d-%b-%Y").date()
        except:
            continue

        if date not in date_groups:
            date_groups[date] = {}

        net_val = float(str(item.get("netValue", "0")).replace(",", ""))
        buy_val = float(str(item.get("buyValue", "0")).replace(",", ""))
        sell_val = float(str(item.get("sellValue", "0")).replace(",", ""))

        if "FII" in category or "FPI" in category:
            date_groups[date]["fii_net"] = net_val
            date_groups[date]["fii_buy"] = buy_val
            date_groups[date]["fii_sell"] = sell_val
        elif "DII" in category:
            date_groups[date]["dii_net"] = net_val
            date_groups[date]["dii_buy"] = buy_val
            date_groups[date]["dii_sell"] = sell_val

    for dt, vals in sorted(date_groups.items(), reverse=True):
        fii_net = vals.get("fii_net", 0)
        dii_net = vals.get("dii_net", 0)
        records.append({
            "date": dt,
            "fii_net_value": fii_net,
            "dii_net_value": dii_net,
            "fii_buy_value": vals.get("fii_buy", 0),
            "fii_sell_value": vals.get("fii_sell", 0),
            "dii_buy_value": vals.get("dii_buy", 0),
            "dii_sell_value": vals.get("dii_sell", 0),
            "net_combined": fii_net + dii_net
        })

    df = pd.DataFrame(records[:days] if len(records) > days else records)
    if df.empty:
        return pd.DataFrame(columns=[
            "date", "fii_net_value", "dii_net_value", "fii_buy_value",
            "fii_sell_value", "dii_buy_value", "dii_sell_value", "net_combined"
        ])
    df["date"] = pd.to_datetime(df["date"])
    return df.sort_values("date").reset_index(drop=True)


def fetch_sector_flows() -> pd.DataFrame:
    """
    Fetches NSE sector index performance data as proxy for sector rotation.
    Uses NSE market data API for index-wise performance.
    """
    SECTOR_INDICES = [
        "NIFTY AUTO", "NIFTY BANK", "NIFTY FMCG", "NIFTY IT",
        "NIFTY MEDIA", "NIFTY METAL", "NIFTY PHARMA", "NIFTY REALTY",
        "NIFTY ENERGY", "NIFTY INFRA", "NIFTY PSU BANK", "NIFTY FINANCIAL SERVICES"
    ]

    try:
        client = get_nse_session()
        resp = client.get("https://www.nseindia.com/api/allIndices")
        resp.raise_for_status()
        all_indices = resp.json().get("data", [])
        client.close()
    except Exception as e:
        print(f"Sector fetch failed: {e}")
        return pd.DataFrame(columns=["sector", "last", "variation", "percentChange", "yearHigh", "yearLow"])

    records = []
    for idx in all_indices:
        index_name = idx.get("index", "")
        if index_name in SECTOR_INDICES:
            records.append({
                "sector": index_name.replace("NIFTY ", "").replace("FINANCIAL SERVICES", "FINSERV"),
                "last": float(idx.get("last", 0)),
                "variation": float(idx.get("variation", 0)),
                "percentChange": float(idx.get("percentChange", 0)),
                "yearHigh": float(idx.get("yearHigh", 0)),
                "yearLow": float(idx.get("yearLow", 0)),
            })

    return pd.DataFrame(records)


if __name__ == "__main__":
    print("Testing NSE scraper...")
    try:
        df = fetch_fii_dii_data(days=10)
        print(f"Got {len(df)} rows:")
        print(df.head())
    except Exception as e:
        print(f"Error: {e}")
