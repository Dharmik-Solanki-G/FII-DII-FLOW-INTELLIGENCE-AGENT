# FII/DII FLOW INTELLIGENCE AGENT
## Ultra-Detailed Product Requirements Document
### Autonomous Agentic Build Reference — v1.0

---

> **AGENT DIRECTIVE**: This document is written for an AI agent with full filesystem, terminal, browser, and multi-LLM access. Every section contains explicit instructions, file paths, code patterns, API contracts, and decision trees. Follow sequentially. Do not skip sections. Where choices exist, the preferred option is marked `[PREFERRED]`. Complete each phase fully before moving to the next.

---

## TABLE OF CONTENTS

1. [Project Identity](#1-project-identity)
2. [Tech Stack & Dependencies](#2-tech-stack--dependencies)
3. [System Architecture](#3-system-architecture)
4. [Directory Structure](#4-directory-structure)
5. [Phase 1: Data Layer — NSE Scraper](#5-phase-1-data-layer--nse-scraper)
6. [Phase 2: Intelligence Layer — NVIDIA NIM API](#6-phase-2-intelligence-layer--nvidia-nim-api)
7. [Phase 3: API Layer — FastAPI Backend](#7-phase-3-api-layer--fastapi-backend)
8. [Phase 4: Frontend — Bloomberg Terminal UI](#8-phase-4-frontend--bloomberg-terminal-ui)
9. [Phase 5: Integration & Data Flow](#9-phase-5-integration--data-flow)
10. [Phase 6: Prediction Engine](#10-phase-6-prediction-engine)
11. [Phase 7: Scheduler & Automation](#11-phase-7-scheduler--automation)
12. [Phase 8: Testing & Validation](#12-phase-8-testing--validation)
13. [Phase 9: Deployment](#13-phase-9-deployment)
14. [UI/UX Specification](#14-uiux-specification)
15. [API Contracts](#15-api-contracts)
16. [Environment Variables](#16-environment-variables)
17. [Error Handling Matrix](#17-error-handling-matrix)
18. [Data Schemas](#18-data-schemas)

---

## 1. PROJECT IDENTITY

```
Product Name  : FII/DII FLOW INTELLIGENCE
Codename      : FLOWSENSE-IN
Version       : 1.0.0
Category      : Financial Intelligence / Predictive Analytics
Target Market : Indian Trading Firms, PMS Managers, Brokerages (Zerodha, Groww, Angel)
Price Range   : $5,000 – $12,000 per deployment
Build Time    : 2–3 days (agentic build)
UI Theme      : Bloomberg Terminal — Dark (#0a0e14 bg), Amber (#FF9900) accent, IBM Plex Mono
```

### Core Value Proposition
Real-time FII (Foreign Institutional Investor) and DII (Domestic Institutional Investor) flow intelligence from NSE India's public data, processed through NVIDIA NIM LLM for pattern recognition, delivering next-day Nifty50 directional predictions with confidence scoring. Designed to close Indian brokerage and PMS clients at $5K–$12K.

---

## 2. TECH STACK & DEPENDENCIES

### Backend
```
Language          : Python 3.11+
Web Framework     : FastAPI 0.111+
Data Scraping     : httpx, BeautifulSoup4, pandas, nselib (or nsepython)
LLM               : NVIDIA NIM API (llama-3.1-405b-instruct via OpenAI-compatible SDK)
Scheduler         : APScheduler 3.10+
Database          : SQLite (dev) / PostgreSQL (prod) via SQLAlchemy 2.0
Cache             : Redis (optional, in-memory dict fallback)
Stock Data        : yfinance (Nifty50 OHLCV)
Environment       : python-dotenv
CORS              : fastapi.middleware.cors
```

### Frontend
```
Framework         : Streamlit 1.35+ [PREFERRED over plain HTML for speed]
3D Visualization  : Three.js r128 (via streamlit-components-lib or st.components.v1.html)
Charts            : Chart.js 4.x (via st.components.v1.html)
Heatmap           : D3.js v7 or Plotly (sector heatmap)
Fonts             : IBM Plex Mono (Google Fonts CDN), IBM Plex Sans
Icons             : Lucide or custom SVG
Styling           : Custom CSS injected via st.markdown unsafe_allow_html=True
```

### Infrastructure
```
Hosting           : Render.com (free tier for demo, paid for client)
Process Manager   : uvicorn with --workers 2
Port (API)        : 8000
Port (Streamlit)  : 8501
```

### pip install command (generate requirements.txt from this):
```bash
pip install fastapi uvicorn httpx beautifulsoup4 pandas numpy yfinance \
  sqlalchemy apscheduler python-dotenv openai streamlit plotly \
  requests lxml nsepython scipy scikit-learn
```

---

## 3. SYSTEM ARCHITECTURE

```
┌─────────────────────────────────────────────────────────────┐
│                     DATA SOURCES                            │
│  NSE India (fii-dii-data)  │  Yahoo Finance (^NSEI OHLCV)  │
└────────────┬───────────────┴────────────────┬───────────────┘
             │ httpx + BeautifulSoup4          │ yfinance
             ▼                                 ▼
┌─────────────────────────────────────────────────────────────┐
│                  PYTHON DATA LAYER                          │
│  scrapers/nse_scraper.py  │  scrapers/nifty_price.py        │
│  Runs every 15 min (market hours) + EOD full sync           │
└────────────┬────────────────────────────────────────────────┘
             │ raw DataFrames
             ▼
┌─────────────────────────────────────────────────────────────┐
│                  SQLITE DATABASE                            │
│  tables: fii_dii_daily, nifty_ohlcv, predictions,          │
│          sector_flows, accuracy_log                         │
└────────────┬────────────────────────────────────────────────┘
             │ SQLAlchemy ORM
             ▼
┌─────────────────────────────────────────────────────────────┐
│               NVIDIA NIM INTELLIGENCE LAYER                 │
│  intelligence/flow_analyzer.py                              │
│  Model: meta/llama-3.1-405b-instruct                        │
│  Tasks: Pattern analysis, direction prediction,             │
│         sector rotation detection, narrative generation     │
└────────────┬────────────────────────────────────────────────┘
             │ structured JSON predictions
             ▼
┌─────────────────────────────────────────────────────────────┐
│                   FASTAPI BACKEND                           │
│  api/main.py                                                │
│  Routes: /flows, /prediction, /accuracy, /sectors,         │
│          /nifty, /narrative, /health                        │
└────────────┬────────────────────────────────────────────────┘
             │ REST JSON
             ▼
┌─────────────────────────────────────────────────────────────┐
│              STREAMLIT BLOOMBERG TERMINAL UI                │
│  app.py                                                     │
│  Panels: 3D Flow Bars │ Prediction Badge │ Sector Heatmap  │
│          Nifty Chart  │ Accuracy Tracker │ News Narrative  │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. DIRECTORY STRUCTURE

```
flowsense-in/
├── .env                          # All secrets (NVIDIA API key, DB URL)
├── .env.example                  # Template (commit this, not .env)
├── requirements.txt
├── README.md
│
├── backend/
│   ├── main.py                   # FastAPI app entry point
│   ├── database.py               # SQLAlchemy engine, session, Base
│   ├── models.py                 # ORM models (FiiDii, Prediction, etc.)
│   ├── schemas.py                # Pydantic response schemas
│   │
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── nse_scraper.py        # NSE FII/DII daily data scraper
│   │   ├── nifty_price.py        # yfinance Nifty50 OHLCV fetcher
│   │   └── sector_scraper.py     # NSE sector/index flow scraper
│   │
│   ├── intelligence/
│   │   ├── __init__.py
│   │   ├── nvidia_client.py      # NVIDIA NIM API wrapper
│   │   ├── flow_analyzer.py      # Core prediction logic
│   │   ├── pattern_detector.py   # Historical pattern matching
│   │   └── prompts.py            # All LLM prompt templates
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes_flows.py       # FII/DII flow endpoints
│   │   ├── routes_prediction.py  # Prediction endpoints
│   │   ├── routes_accuracy.py    # Historical accuracy endpoints
│   │   └── routes_sectors.py     # Sector heatmap endpoints
│   │
│   └── scheduler/
│       ├── __init__.py
│       └── jobs.py               # APScheduler job definitions
│
├── frontend/
│   ├── app.py                    # Streamlit main app
│   ├── components/
│   │   ├── three_flow_chart.py   # Three.js 3D bar chart component
│   │   ├── prediction_badge.py   # BULLISH/BEARISH center panel
│   │   ├── sector_heatmap.py     # Plotly sector heatmap
│   │   ├── nifty_chart.py        # Chart.js Nifty overlay
│   │   └── accuracy_tracker.py  # Historical accuracy panel
│   └── styles/
│       └── bloomberg.css         # Bloomberg terminal CSS
│
├── data/
│   ├── flowsense.db              # SQLite database
│   └── seeds/
│       └── sample_fii_dii.csv    # Seed data for testing
│
└── scripts/
    ├── seed_database.py          # Populate DB with historical data
    ├── backtest.py               # Backtest prediction accuracy
    └── run_all.sh                # Start FastAPI + Streamlit together
```

---

## 5. PHASE 1: DATA LAYER — NSE SCRAPER

### 5.1 NSE FII/DII Scraper (`backend/scrapers/nse_scraper.py`)

**Data Source URL**: `https://www.nseindia.com/api/fiidiiTradeReact`

**IMPORTANT FOR AGENT**: NSE requires browser-like headers and a cookie session. Use the following pattern:

```python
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

def get_nse_session() -> httpx.Client:
    """
    Creates a session with NSE cookies.
    MUST visit homepage first to get cookies before hitting API.
    """
    client = httpx.Client(headers=HEADERS, follow_redirects=True, timeout=30)
    # Prime the session by visiting homepage
    client.get(NSE_BASE)
    time.sleep(1)
    # Visit the reports page to get proper referer cookies
    client.get("https://www.nseindia.com/reports-indices-fii-dii")
    time.sleep(1)
    return client


def fetch_fii_dii_data(days: int = 30) -> pd.DataFrame:
    """
    Fetches FII/DII flow data for the last N trading days.
    Returns DataFrame with columns:
      date, fii_net_value, dii_net_value, fii_buy_value, fii_sell_value,
      dii_buy_value, dii_sell_value, net_combined
    Values are in INR Crores.
    """
    client = get_nse_session()
    
    try:
        response = client.get(NSE_FII_DII_API)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        raise RuntimeError(f"NSE API fetch failed: {e}")
    finally:
        client.close()
    
    # NSE returns list of dicts with keys:
    # date, buyValue, sellValue for FII and DII separately
    # Structure: data is a list where each item has:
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
    
    for date, vals in sorted(date_groups.items(), reverse=True):
        fii_net = vals.get("fii_net", 0)
        dii_net = vals.get("dii_net", 0)
        records.append({
            "date": date,
            "fii_net_value": fii_net,
            "dii_net_value": dii_net,
            "fii_buy_value": vals.get("fii_buy", 0),
            "fii_sell_value": vals.get("fii_sell", 0),
            "dii_buy_value": vals.get("dii_buy", 0),
            "dii_sell_value": vals.get("dii_sell", 0),
            "net_combined": fii_net + dii_net
        })
    
    df = pd.DataFrame(records[:days] if len(records) > days else records)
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
        "NIFTY ENERGY", "NIFTY INFRA", "NIFTY PSU BANK", "NIFTY FINSERV"
    ]
    
    client = get_nse_session()
    records = []
    
    try:
        resp = client.get("https://www.nseindia.com/api/allIndices")
        resp.raise_for_status()
        all_indices = resp.json().get("data", [])
        
        for idx in all_indices:
            if idx.get("index", "") in SECTOR_INDICES:
                records.append({
                    "sector": idx.get("index", "").replace("NIFTY ", ""),
                    "last": float(idx.get("last", 0)),
                    "variation": float(idx.get("variation", 0)),
                    "percentChange": float(idx.get("percentChange", 0)),
                    "yearHigh": float(idx.get("yearHigh", 0)),
                    "yearLow": float(idx.get("yearLow", 0)),
                })
    except Exception as e:
        # Return mock data structure on failure for graceful degradation
        print(f"Sector fetch failed: {e}")
        return pd.DataFrame(columns=["sector","last","variation","percentChange","yearHigh","yearLow"])
    finally:
        client.close()
    
    return pd.DataFrame(records)
```

### 5.2 Nifty Price Fetcher (`backend/scrapers/nifty_price.py`)

```python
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
    
    ticker = yf.Ticker("^NSEI")
    df = ticker.history(start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
    
    df = df.reset_index()
    df.columns = [c.lower() for c in df.columns]
    df = df.rename(columns={"index": "date"})
    df["date"] = pd.to_datetime(df["date"]).dt.tz_localize(None)
    
    # Keep last N trading days
    df = df.tail(days).reset_index(drop=True)
    
    return df[["date", "open", "high", "low", "close", "volume"]]


def fetch_nifty_current() -> dict:
    """Returns current day Nifty price snapshot."""
    ticker = yf.Ticker("^NSEI")
    info = ticker.fast_info
    return {
        "last_price": round(info.last_price, 2),
        "day_high": round(info.day_high, 2),
        "day_low": round(info.day_low, 2),
        "prev_close": round(info.previous_close, 2),
        "change_pct": round(((info.last_price - info.previous_close) / info.previous_close) * 100, 2)
    }
```

---

## 6. PHASE 2: INTELLIGENCE LAYER — NVIDIA NIM API

### 6.1 NVIDIA Client (`backend/intelligence/nvidia_client.py`)

```python
# backend/intelligence/nvidia_client.py
# NVIDIA NIM API is accessed via OpenAI-compatible SDK
# Base URL: https://integrate.api.nvidia.com/v1

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

# Primary model — best reasoning for financial analysis
PRIMARY_MODEL = "meta/llama-3.1-405b-instruct"
# Fallback model (faster, cheaper)
FALLBACK_MODEL = "meta/llama-3.1-70b-instruct"


def get_nvidia_client() -> OpenAI:
    """Returns OpenAI client pointed at NVIDIA NIM endpoint."""
    return OpenAI(
        api_key=NVIDIA_API_KEY,
        base_url=NVIDIA_BASE_URL
    )


def nvidia_complete(
    system_prompt: str,
    user_prompt: str,
    model: str = PRIMARY_MODEL,
    temperature: float = 0.1,
    max_tokens: int = 2048,
    response_format: str = "text"  # "text" or "json"
) -> str:
    """
    Core completion wrapper for NVIDIA NIM API.
    Uses OpenAI-compatible interface.
    """
    client = get_nvidia_client()
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    kwargs = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False
    }
    
    if response_format == "json":
        kwargs["response_format"] = {"type": "json_object"}
    
    try:
        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    except Exception as e:
        if model == PRIMARY_MODEL:
            # Auto-fallback to smaller model
            print(f"Primary model failed ({e}), falling back to {FALLBACK_MODEL}")
            kwargs["model"] = FALLBACK_MODEL
            response = client.chat.completions.create(**kwargs)
            return response.choices[0].message.content
        raise
```

### 6.2 Prompt Templates (`backend/intelligence/prompts.py`)

```python
# backend/intelligence/prompts.py

SYSTEM_FLOW_ANALYST = """You are FLOWSENSE, an elite Indian equity market intelligence system specializing in FII/DII (Foreign/Domestic Institutional Investor) flow analysis for Nifty50.

You have deep expertise in:
- NSE India market microstructure
- Institutional flow patterns and their predictive power
- Indian macroeconomic context (RBI policy, USD/INR, FII sentiment cycles)
- Nifty50 technical levels and institutional accumulation/distribution zones
- Sector rotation patterns driven by FII vs DII divergence

Your outputs are used by PMS managers, prop trading desks, and hedge funds. 
Accuracy and precision are paramount. Never speculate without data backing.

Always respond in valid JSON unless explicitly asked for text narrative.
"""

PREDICTION_PROMPT_TEMPLATE = """
Analyze the following FII/DII flow data for the Indian equity market and predict the next trading day's Nifty50 direction.

=== FLOW DATA (Last {n_days} Trading Days, Values in INR Crores) ===
{flow_data_json}

=== NIFTY50 RECENT PRICE ACTION ===
{nifty_data_json}

=== CURRENT MARKET CONTEXT ===
- Today's Date: {today}
- FII Net (Today): ₹{fii_today} Cr
- DII Net (Today): ₹{dii_today} Cr
- Net Combined: ₹{net_today} Cr
- Nifty Close (Today): {nifty_close}
- 5-Day FII Average: ₹{fii_5d_avg} Cr
- 20-Day FII Average: ₹{fii_20d_avg} Cr
- Consecutive FII Buying Days: {fii_buy_streak}
- Consecutive FII Selling Days: {fii_sell_streak}

=== TASK ===
Analyze institutional flow patterns, momentum, reversal signals, and price action to predict tomorrow's Nifty direction.

Respond ONLY with this JSON structure:
{{
  "prediction": "BULLISH" | "BEARISH" | "NEUTRAL",
  "confidence_score": <float 0.0-1.0>,
  "confidence_label": "HIGH" | "MEDIUM" | "LOW",
  "predicted_range": {{
    "low": <nifty_level>,
    "high": <nifty_level>
  }},
  "primary_signal": "<one sentence key signal>",
  "supporting_signals": ["<signal1>", "<signal2>", "<signal3>"],
  "risk_factors": ["<risk1>", "<risk2>"],
  "fii_interpretation": "<2-3 sentences on FII behavior>",
  "dii_interpretation": "<2-3 sentences on DII behavior>",
  "flow_divergence": "ALIGNED" | "DIVERGING" | "OPPOSING",
  "institutional_bias": "FII_DOMINANT" | "DII_DOMINANT" | "BALANCED",
  "sector_rotation_signal": "<which sectors likely to see activity>",
  "model_reasoning": "<3-4 sentences of analytical reasoning>"
}}
"""

NARRATIVE_PROMPT_TEMPLATE = """
Based on today's FII/DII flow data and prediction, generate a professional market intelligence narrative for Indian equity traders.

=== PREDICTION DATA ===
{prediction_json}

=== FLOW SUMMARY ===
FII Net: ₹{fii_net} Cr | DII Net: ₹{dii_net} Cr | Net: ₹{net_combined} Cr

Write a 150-200 word Bloomberg-style market intelligence note. 
- Tone: Professional, data-driven, precise
- Include specific INR Crore values
- Reference Nifty levels
- End with actionable insight for institutional traders
- Do NOT use bullet points — flowing prose only
- Start with the date and a strong opening line

Return as plain text (not JSON).
"""

PATTERN_ANALYSIS_PROMPT = """
You are analyzing historical FII/DII flow patterns in Indian equity markets.

=== HISTORICAL PATTERNS PROVIDED ===
{historical_patterns_json}

=== CURRENT SIGNAL ===
{current_signal_json}

Find the top 3 most similar historical patterns and their outcomes.
Return JSON:
{{
  "similar_patterns": [
    {{
      "date_range": "<start to end>",
      "similarity_score": <0.0-1.0>,
      "pattern_description": "<what happened>",
      "nifty_outcome_next_day": <pct change>,
      "nifty_outcome_5_day": <pct change>,
      "key_similarity": "<why this matches current>"
    }}
  ],
  "historical_win_rate": <float>,
  "base_case": "BULLISH" | "BEARISH" | "NEUTRAL"
}}
"""
```

### 6.3 Flow Analyzer (`backend/intelligence/flow_analyzer.py`)

```python
# backend/intelligence/flow_analyzer.py

import pandas as pd
import numpy as np
import json
from datetime import datetime
from .nvidia_client import nvidia_complete
from .prompts import (
    SYSTEM_FLOW_ANALYST,
    PREDICTION_PROMPT_TEMPLATE,
    NARRATIVE_PROMPT_TEMPLATE,
    PATTERN_ANALYSIS_PROMPT
)


def compute_flow_features(df_flows: pd.DataFrame) -> dict:
    """Computes derived features from raw flow data."""
    df = df_flows.copy().sort_values("date")
    
    fii = df["fii_net_value"].values
    dii = df["dii_net_value"].values
    
    # Streak calculation
    fii_today = fii[-1] if len(fii) > 0 else 0
    buy_streak = 0
    sell_streak = 0
    
    for val in reversed(fii):
        if val > 0:
            if sell_streak == 0:
                buy_streak += 1
            else:
                break
        elif val < 0:
            if buy_streak == 0:
                sell_streak += 1
            else:
                break
    
    return {
        "fii_today": round(fii[-1], 2) if len(fii) > 0 else 0,
        "dii_today": round(dii[-1], 2) if len(dii) > 0 else 0,
        "net_today": round(fii[-1] + dii[-1], 2) if len(fii) > 0 else 0,
        "fii_5d_avg": round(float(np.mean(fii[-5:])), 2) if len(fii) >= 5 else 0,
        "fii_20d_avg": round(float(np.mean(fii[-20:])), 2) if len(fii) >= 20 else 0,
        "fii_buy_streak": buy_streak,
        "fii_sell_streak": sell_streak,
        "fii_momentum_5d": round(float(np.sum(fii[-5:])), 2) if len(fii) >= 5 else 0,
        "dii_momentum_5d": round(float(np.sum(dii[-5:])), 2) if len(dii) >= 5 else 0,
        "flow_divergence_score": round(float(np.corrcoef(fii[-10:], dii[-10:])[0, 1]), 3) if len(fii) >= 10 else 0,
    }


def generate_prediction(
    df_flows: pd.DataFrame,
    df_nifty: pd.DataFrame,
) -> dict:
    """
    Main prediction function. Calls NVIDIA NIM to generate next-day prediction.
    Returns structured prediction dict.
    """
    features = compute_flow_features(df_flows)
    
    # Prepare data for LLM
    flow_records = df_flows.tail(30).to_dict(orient="records")
    nifty_records = df_nifty.tail(20).to_dict(orient="records")
    
    # Convert dates to strings for JSON serialization
    for r in flow_records:
        if hasattr(r.get("date"), "isoformat"):
            r["date"] = r["date"].isoformat()[:10]
    for r in nifty_records:
        if hasattr(r.get("date"), "isoformat"):
            r["date"] = r["date"].isoformat()[:10]
    
    nifty_close = df_nifty["close"].iloc[-1] if len(df_nifty) > 0 else 0
    
    prompt = PREDICTION_PROMPT_TEMPLATE.format(
        n_days=len(df_flows),
        flow_data_json=json.dumps(flow_records, indent=2, default=str),
        nifty_data_json=json.dumps(nifty_records[-10:], indent=2, default=str),
        today=datetime.now().strftime("%Y-%m-%d (%A)"),
        fii_today=features["fii_today"],
        dii_today=features["dii_today"],
        net_today=features["net_today"],
        nifty_close=nifty_close,
        fii_5d_avg=features["fii_5d_avg"],
        fii_20d_avg=features["fii_20d_avg"],
        fii_buy_streak=features["fii_buy_streak"],
        fii_sell_streak=features["fii_sell_streak"],
    )
    
    raw_response = nvidia_complete(
        system_prompt=SYSTEM_FLOW_ANALYST,
        user_prompt=prompt,
        temperature=0.05,
        max_tokens=1500,
        response_format="json"
    )
    
    try:
        prediction = json.loads(raw_response)
        prediction["generated_at"] = datetime.now().isoformat()
        prediction["features"] = features
        return prediction
    except json.JSONDecodeError as e:
        raise ValueError(f"NVIDIA returned invalid JSON: {e}\nRaw: {raw_response[:500]}")


def generate_narrative(prediction: dict, fii_net: float, dii_net: float) -> str:
    """Generates Bloomberg-style market narrative."""
    prompt = NARRATIVE_PROMPT_TEMPLATE.format(
        prediction_json=json.dumps(prediction, indent=2, default=str),
        fii_net=round(fii_net, 2),
        dii_net=round(dii_net, 2),
        net_combined=round(fii_net + dii_net, 2)
    )
    
    return nvidia_complete(
        system_prompt=SYSTEM_FLOW_ANALYST,
        user_prompt=prompt,
        temperature=0.3,
        max_tokens=400,
        response_format="text"
    )
```

---

## 7. PHASE 3: API LAYER — FASTAPI BACKEND

### 7.1 Database Models (`backend/models.py`)

```python
# backend/models.py
from sqlalchemy import Column, Integer, Float, String, DateTime, Date, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class FiiDiiDaily(Base):
    __tablename__ = "fii_dii_daily"
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, unique=True, nullable=False, index=True)
    fii_net_value = Column(Float, nullable=False)
    dii_net_value = Column(Float, nullable=False)
    fii_buy_value = Column(Float)
    fii_sell_value = Column(Float)
    dii_buy_value = Column(Float)
    dii_sell_value = Column(Float)
    net_combined = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class NiftyOHLCV(Base):
    __tablename__ = "nifty_ohlcv"
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, unique=True, nullable=False, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, autoincrement=True)
    prediction_date = Column(Date, nullable=False, index=True)  # date prediction is FOR
    generated_at = Column(DateTime, default=datetime.utcnow)
    direction = Column(String(10))  # BULLISH / BEARISH / NEUTRAL
    confidence_score = Column(Float)
    confidence_label = Column(String(10))
    predicted_range_low = Column(Float)
    predicted_range_high = Column(Float)
    primary_signal = Column(Text)
    model_reasoning = Column(Text)
    full_json = Column(Text)  # Full prediction JSON blob
    # Accuracy tracking (filled next day)
    actual_direction = Column(String(10), nullable=True)
    actual_close = Column(Float, nullable=True)
    was_correct = Column(Boolean, nullable=True)


class SectorFlow(Base):
    __tablename__ = "sector_flows"
    id = Column(Integer, primary_key=True, autoincrement=True)
    date = Column(Date, nullable=False, index=True)
    sector = Column(String(50))
    percent_change = Column(Float)
    absolute_change = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)


class AccuracyLog(Base):
    __tablename__ = "accuracy_log"
    id = Column(Integer, primary_key=True, autoincrement=True)
    total_predictions = Column(Integer, default=0)
    correct_predictions = Column(Integer, default=0)
    accuracy_pct = Column(Float, default=0.0)
    bullish_accuracy = Column(Float, default=0.0)
    bearish_accuracy = Column(Float, default=0.0)
    last_updated = Column(DateTime, default=datetime.utcnow)
```

### 7.2 FastAPI Main (`backend/main.py`)

```python
# backend/main.py

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from database import engine, SessionLocal
from models import Base
from api.routes_flows import router as flows_router
from api.routes_prediction import router as prediction_router
from api.routes_accuracy import router as accuracy_router
from api.routes_sectors import router as sectors_router
from scheduler.jobs import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables and start scheduler
    Base.metadata.create_all(bind=engine)
    start_scheduler()
    yield
    # Shutdown cleanup if needed


app = FastAPI(
    title="FLOWSENSE-IN API",
    description="FII/DII Flow Intelligence for Indian Equity Markets",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(flows_router, prefix="/api/v1")
app.include_router(prediction_router, prefix="/api/v1")
app.include_router(accuracy_router, prefix="/api/v1")
app.include_router(sectors_router, prefix="/api/v1")


@app.get("/health")
def health_check():
    return {"status": "operational", "service": "FLOWSENSE-IN"}


@app.get("/")
def root():
    return {
        "product": "FLOWSENSE-IN",
        "version": "1.0.0",
        "endpoints": ["/api/v1/flows", "/api/v1/prediction", "/api/v1/accuracy", "/api/v1/sectors"]
    }
```

### 7.3 Flow Routes (`backend/api/routes_flows.py`)

```python
# backend/api/routes_flows.py

from fastapi import APIRouter, Query, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import FiiDiiDaily
from scrapers.nse_scraper import fetch_fii_dii_data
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
            # Fetch live and return
            df = fetch_fii_dii_data(days=days)
            return {"data": df.to_dict(orient="records"), "source": "live"}
        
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
        
        for _, row in df.iterrows():
            existing = db.query(FiiDiiDaily).filter(
                FiiDiiDaily.date == row["date"].date()
            ).first()
            
            if not existing:
                record = FiiDiiDaily(
                    date=row["date"].date(),
                    fii_net_value=row["fii_net_value"],
                    dii_net_value=row["dii_net_value"],
                    fii_buy_value=row["fii_buy_value"],
                    fii_sell_value=row["fii_sell_value"],
                    dii_buy_value=row["dii_buy_value"],
                    dii_sell_value=row["dii_sell_value"],
                    net_combined=row["net_combined"]
                )
                db.add(record)
        
        db.commit()
        db.close()
        return {"status": "success", "records_processed": len(df)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

---

## 8. PHASE 4: FRONTEND — BLOOMBERG TERMINAL UI

### 8.1 Bloomberg CSS Theme

The UI **must** match these exact Bloomberg Terminal specifications:

```css
/* Bloomberg Terminal Exact Color Palette */
:root {
    --bg-primary: #0a0e14;        /* Near-black background */
    --bg-secondary: #0f1520;      /* Panel background */
    --bg-tertiary: #141c28;       /* Card background */
    --bg-panel: #0d1117;          /* Dark panel */
    --border-color: #1e2d40;      /* Panel borders */
    --border-bright: #2a3f5f;     /* Active borders */
    
    --amber: #FF9900;             /* Bloomberg amber — PRIMARY ACCENT */
    --amber-bright: #FFB233;      /* Highlighted amber */
    --amber-dim: #CC7700;         /* Dimmed amber */
    
    --green-flow: #00C851;        /* Positive/bullish/DII buy */
    --green-dim: #007A32;         /* Dimmed green */
    --red-flow: #FF3333;          /* Negative/bearish/FII sell */
    --red-dim: #AA1111;           /* Dimmed red */
    --blue-fii: #4A9EFF;          /* FII bars */
    --blue-dim: #1A4A8A;          /* Dimmed FII */
    --white-net: #E8EDF2;         /* Net flow (white) */
    
    --text-primary: #D4E1F0;      /* Main text */
    --text-secondary: #7A9BC0;    /* Secondary text */
    --text-muted: #4A6080;        /* Muted/label text */
    --text-amber: #FF9900;        /* Amber text */
    
    --font-mono: 'IBM Plex Mono', 'Courier New', monospace;
    --font-sans: 'IBM Plex Sans', 'Arial', sans-serif;
}

/* Header bar mimics Bloomberg terminal header */
.bloomberg-header {
    background: var(--bg-secondary);
    border-bottom: 2px solid var(--amber);
    padding: 8px 16px;
    font-family: var(--font-mono);
    display: flex;
    justify-content: space-between;
    align-items: center;
}

/* Panel boxes */
.terminal-panel {
    background: var(--bg-tertiary);
    border: 1px solid var(--border-color);
    border-top: 2px solid var(--amber-dim);
    padding: 12px;
    font-family: var(--font-mono);
}

/* All numbers in monospace amber */
.terminal-number {
    font-family: var(--font-mono);
    color: var(--amber);
    font-weight: 700;
}

/* Ticker-style data row */
.data-row {
    display: flex;
    justify-content: space-between;
    border-bottom: 1px solid var(--border-color);
    padding: 4px 0;
    font-family: var(--font-mono);
    font-size: 12px;
}
```

### 8.2 Main Streamlit App (`frontend/app.py`)

**Agent**: Implement the full Streamlit app with these exact panels in a 3-column layout:

**Layout Structure**:
```
┌──────────────────────────────────────────────────────────────────┐
│  FLOWSENSE-IN v1.0  │  NIFTY: 24,XXX.XX  ▲/▼ X.XX%  │  LIVE ● │
│  Bloomberg Terminal — FII/DII Intelligence                       │
├─────────────────┬──────────────────────┬─────────────────────────┤
│   LEFT PANEL    │    CENTER PANEL      │    RIGHT PANEL          │
│                 │                      │                         │
│  3D FII/DII     │  ██ BULLISH ██       │  SECTOR HEATMAP         │
│  Flow Bars      │  Confidence: 78%     │  (Plotly/D3 heatmap)   │
│  (Three.js)     │                      │                         │
│  30-day history │  Tomorrow's Range:   │  AUTO  ▓▓▓▓▓ +2.1%    │
│                 │  24,200 - 24,550     │  BANK  ▓▓▓   +0.8%    │
│  FII = Blue     │                      │  IT    ░░░░  -1.2%    │
│  DII = Green    │  Primary Signal:     │  METAL ▓▓▓▓▓▓+3.4%   │
│  NET = White    │  "FII net positive   │  ...                   │
│                 │  ₹3,420 Cr..."       │                         │
├─────────────────┴──────────────────────┴─────────────────────────┤
│                    BOTTOM FULL WIDTH                             │
│  Nifty50 Line Chart (Chart.js) + FII/DII overlay                │
│  Last 30 days                                                    │
├──────────────────────────────────────────────────────────────────┤
│  ACCURACY TRACKER     │  MARKET NARRATIVE (AI-generated text)   │
│  Total: 124 | ✓ 89    │  "Mumbai, March 31 — Foreign             │
│  Win Rate: 71.8%      │  institutional investors turned net...   │
│  Bull: 74% | Bear:69% │  ..."                                   │
└──────────────────────────────────────────────────────────────────┘
```

### 8.3 Three.js 3D Flow Chart (`frontend/components/three_flow_chart.py`)

**Agent**: Create this as `st.components.v1.html()` with embedded Three.js r128:

```python
# frontend/components/three_flow_chart.py

import streamlit as st
import streamlit.components.v1 as components
import json


def render_three_flow_chart(flow_data: list, height: int = 450):
    """
    Renders 3D bar chart using Three.js r128.
    flow_data: list of dicts with keys: date, fii_net_value, dii_net_value, net_combined
    FII bars = Blue (#4A9EFF)
    DII bars = Green (#00C851)  
    NET bars = White (#E8EDF2)
    """
    
    data_json = json.dumps(flow_data[-30:])  # Last 30 days max
    
    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{ margin: 0; background: #0a0e14; overflow: hidden; }}
  canvas {{ display: block; }}
  #info {{
    position: absolute; top: 10px; left: 10px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px; color: #FF9900;
    background: rgba(10,14,20,0.8);
    padding: 8px 12px;
    border: 1px solid #1e2d40;
    border-top: 2px solid #FF9900;
  }}
  #legend {{
    position: absolute; bottom: 10px; left: 10px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px; color: #7A9BC0;
    display: flex; gap: 16px;
  }}
  .leg-item {{ display: flex; align-items: center; gap: 4px; }}
  .leg-dot {{ width: 10px; height: 10px; border-radius: 2px; }}
</style>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
</head>
<body>
<div id="info">FII/DII FLOW ANALYSIS — 30D<br><span style="font-size:9px;color:#4A6080">DRAG TO ROTATE • SCROLL TO ZOOM</span></div>
<div id="legend">
  <div class="leg-item"><div class="leg-dot" style="background:#4A9EFF"></div>FII NET</div>
  <div class="leg-item"><div class="leg-dot" style="background:#00C851"></div>DII NET</div>
  <div class="leg-item"><div class="leg-dot" style="background:#E8EDF2"></div>COMBINED</div>
</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const DATA = {data_json};

// Scene setup
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a0e14);
scene.fog = new THREE.FogExp2(0x0a0e14, 0.015);

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 1000);
camera.position.set(25, 20, 35);
camera.lookAt(15, 0, 0);

const renderer = new THREE.WebGLRenderer({{ antialias: true }});
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(window.devicePixelRatio);
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

// Lighting
const ambientLight = new THREE.AmbientLight(0x1a2a40, 3);
scene.add(ambientLight);
const dirLight = new THREE.DirectionalLight(0xFF9900, 0.8);
dirLight.position.set(10, 20, 10);
dirLight.castShadow = true;
scene.add(dirLight);
const blueLight = new THREE.PointLight(0x4A9EFF, 1, 30);
blueLight.position.set(0, 10, 0);
scene.add(blueLight);

// Grid floor
const gridHelper = new THREE.GridHelper(60, 30, 0x1e2d40, 0x141c28);
scene.add(gridHelper);

// Ground plane (reflective)
const groundGeo = new THREE.PlaneGeometry(60, 60);
const groundMat = new THREE.MeshLambertMaterial({{
    color: 0x0a0e14, transparent: true, opacity: 0.5
}});
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

// Normalize data for bar heights
const maxAbs = Math.max(
    ...DATA.map(d => Math.abs(d.fii_net_value || 0)),
    ...DATA.map(d => Math.abs(d.dii_net_value || 0)),
    ...DATA.map(d => Math.abs(d.net_combined || 0)),
    1
);
const scale = 12 / maxAbs;

// Materials
const fiiMatPos = new THREE.MeshPhongMaterial({{ color: 0x4A9EFF, emissive: 0x1A2A4A, shininess: 80 }});
const fiiMatNeg = new THREE.MeshPhongMaterial({{ color: 0xFF4444, emissive: 0x4A0000, shininess: 80 }});
const diiMatPos = new THREE.MeshPhongMaterial({{ color: 0x00C851, emissive: 0x003A18, shininess: 80 }});
const diiMatNeg = new THREE.MeshPhongMaterial({{ color: 0xFF8800, emissive: 0x3A2000, shininess: 80 }});
const netMatPos = new THREE.MeshPhongMaterial({{ color: 0xE8EDF2, emissive: 0x303840, shininess: 60, transparent: true, opacity: 0.85 }});
const netMatNeg = new THREE.MeshPhongMaterial({{ color: 0xAAAAAA, emissive: 0x222222, shininess: 60, transparent: true, opacity: 0.85 }});

const barWidth = 0.4;
const barGap = 1.5;

DATA.forEach((d, i) => {{
    const x = i * barGap;
    
    const bars = [
        {{ val: d.fii_net_value || 0, offset: -0.5, matPos: fiiMatPos, matNeg: fiiMatNeg }},
        {{ val: d.dii_net_value || 0, offset: 0, matPos: diiMatPos, matNeg: diiMatNeg }},
        {{ val: d.net_combined || 0, offset: 0.5, matPos: netMatPos, matNeg: netMatNeg }},
    ];
    
    bars.forEach(b => {{
        const h = Math.max(Math.abs(b.val) * scale, 0.05);
        const geo = new THREE.BoxGeometry(barWidth, h, barWidth);
        const mat = b.val >= 0 ? b.matPos : b.matNeg;
        const mesh = new THREE.Mesh(geo, mat);
        mesh.position.set(x + b.offset, (b.val >= 0 ? h / 2 : -h / 2), 0);
        mesh.castShadow = true;
        mesh.userData = {{ date: d.date, value: b.val }};
        scene.add(mesh);
        
        // Glow effect for top of bar (thin box)
        const glowGeo = new THREE.BoxGeometry(barWidth + 0.05, 0.05, barWidth + 0.05);
        const glowMat = new THREE.MeshBasicMaterial({{ color: mat.color, transparent: true, opacity: 0.6 }});
        const glow = new THREE.Mesh(glowGeo, glowMat);
        glow.position.set(x + b.offset, b.val >= 0 ? h : -h, 0);
        scene.add(glow);
    }});
    
    // Date label (every 5th)
    if (i % 5 === 0) {{
        const canvas = document.createElement('canvas');
        canvas.width = 128; canvas.height = 32;
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = 'transparent';
        ctx.font = '11px IBM Plex Mono';
        ctx.fillStyle = '#4A6080';
        const dateStr = (d.date || '').slice(5); // MM-DD
        ctx.fillText(dateStr, 4, 22);
        const texture = new THREE.CanvasTexture(canvas);
        const labelGeo = new THREE.PlaneGeometry(2, 0.5);
        const labelMat = new THREE.MeshBasicMaterial({{ map: texture, transparent: true, side: THREE.DoubleSide }});
        const label = new THREE.Mesh(labelGeo, labelMat);
        label.position.set(x, -1.2, 0);
        label.rotation.x = -Math.PI / 6;
        scene.add(label);
    }}
}});

// Zero line
const zeroGeo = new THREE.BoxGeometry(DATA.length * barGap, 0.02, 0.5);
const zeroMat = new THREE.MeshBasicMaterial({{ color: 0xFF9900, transparent: true, opacity: 0.4 }});
const zeroLine = new THREE.Mesh(zeroGeo, zeroMat);
zeroLine.position.set((DATA.length * barGap) / 2 - barGap / 2, 0, 0);
scene.add(zeroLine);

// Orbit Controls (manual implementation for r128 without OrbitControls import)
let isDragging = false;
let prevMouse = {{ x: 0, y: 0 }};
let theta = 0.5, phi = 0.4, radius = 50;

renderer.domElement.addEventListener('mousedown', e => {{ isDragging = true; prevMouse = {{x: e.clientX, y: e.clientY}}; }});
renderer.domElement.addEventListener('mouseup', () => {{ isDragging = false; }});
renderer.domElement.addEventListener('mousemove', e => {{
    if (!isDragging) return;
    const dx = e.clientX - prevMouse.x;
    const dy = e.clientY - prevMouse.y;
    theta -= dx * 0.01;
    phi = Math.max(0.1, Math.min(1.4, phi - dy * 0.01));
    prevMouse = {{x: e.clientX, y: e.clientY}};
    const cx = DATA.length * barGap / 2;
    camera.position.x = cx + radius * Math.sin(theta) * Math.cos(phi);
    camera.position.y = radius * Math.sin(phi);
    camera.position.z = radius * Math.cos(theta) * Math.cos(phi);
    camera.lookAt(cx, 2, 0);
}});
renderer.domElement.addEventListener('wheel', e => {{
    radius = Math.max(20, Math.min(80, radius + e.deltaY * 0.05));
    const cx = DATA.length * barGap / 2;
    camera.position.x = cx + radius * Math.sin(theta) * Math.cos(phi);
    camera.position.y = radius * Math.sin(phi);
    camera.position.z = radius * Math.cos(theta) * Math.cos(phi);
    camera.lookAt(cx, 2, 0);
}});

// Animate
function animate() {{
    requestAnimationFrame(animate);
    renderer.render(scene, camera);
}}
animate();

window.addEventListener('resize', () => {{
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
}});
</script>
</body>
</html>
"""
    
    components.html(html_code, height=height, scrolling=False)
```

### 8.4 Prediction Badge (`frontend/components/prediction_badge.py`)

```python
# frontend/components/prediction_badge.py

import streamlit as st
import streamlit.components.v1 as components
import json


def render_prediction_badge(prediction: dict):
    """
    Renders the center BULLISH/BEARISH prediction badge with animated glow.
    Bloomberg terminal aesthetic.
    """
    
    direction = prediction.get("prediction", "NEUTRAL")
    confidence = prediction.get("confidence_score", 0.5)
    confidence_pct = round(confidence * 100, 1)
    confidence_label = prediction.get("confidence_label", "MEDIUM")
    low_range = prediction.get("predicted_range", {}).get("low", 0)
    high_range = prediction.get("predicted_range", {}).get("high", 0)
    primary_signal = prediction.get("primary_signal", "—")
    features = prediction.get("features", {})
    
    color_map = {
        "BULLISH": ("#00C851", "#003A18", "▲"),
        "BEARISH": ("#FF3333", "#4A0000", "▼"),
        "NEUTRAL": ("#FF9900", "#3A2000", "◆"),
    }
    
    color, glow_color, arrow = color_map.get(direction, color_map["NEUTRAL"])
    fii_net = features.get("fii_today", 0)
    dii_net = features.get("dii_today", 0)
    
    html = f"""
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&family=IBM+Plex+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #0a0e14; font-family: 'IBM Plex Mono', monospace; padding: 16px; }}
  
  .badge-container {{
    background: #0d1117;
    border: 1px solid #1e2d40;
    border-top: 3px solid {color};
    padding: 20px 16px;
  }}
  
  .badge-label {{
    font-size: 10px; color: #4A6080; letter-spacing: 3px;
    text-transform: uppercase; margin-bottom: 8px; text-align: center;
  }}
  
  .direction-badge {{
    text-align: center;
    padding: 16px;
    border: 2px solid {color};
    background: linear-gradient(135deg, #0a0e14, {glow_color}33);
    position: relative;
    margin: 8px 0;
    animation: pulseBorder 2s ease-in-out infinite;
  }}
  
  @keyframes pulseBorder {{
    0%, 100% {{ box-shadow: 0 0 8px {color}44; }}
    50% {{ box-shadow: 0 0 20px {color}88, 0 0 40px {color}22; }}
  }}
  
  .direction-text {{
    font-size: 32px; font-weight: 700;
    color: {color}; letter-spacing: 6px;
    text-shadow: 0 0 20px {color}99;
  }}
  
  .direction-arrow {{
    font-size: 20px; color: {color}; margin-right: 8px;
  }}
  
  .confidence-bar-container {{
    margin: 12px 0;
  }}
  
  .conf-label {{
    font-size: 9px; color: #4A6080; margin-bottom: 4px;
    display: flex; justify-content: space-between;
  }}
  
  .conf-bar-bg {{
    background: #1e2d40; height: 6px; border-radius: 3px;
  }}
  
  .conf-bar-fill {{
    background: linear-gradient(90deg, {color}88, {color});
    height: 6px; border-radius: 3px;
    width: {confidence_pct}%;
    transition: width 1s ease;
    box-shadow: 0 0 8px {color}66;
  }}
  
  .conf-number {{
    font-size: 24px; font-weight: 700; color: {color};
    text-align: center; margin: 4px 0;
  }}
  
  .conf-sublabel {{
    font-size: 9px; color: #4A6080; text-align: center;
    letter-spacing: 2px;
  }}
  
  .data-row {{
    display: flex; justify-content: space-between;
    border-bottom: 1px solid #1e2d40;
    padding: 5px 0; font-size: 11px;
  }}
  
  .data-key {{ color: #4A6080; }}
  .data-val-pos {{ color: #00C851; font-weight: 600; }}
  .data-val-neg {{ color: #FF3333; font-weight: 600; }}
  .data-val-neu {{ color: #FF9900; font-weight: 600; }}
  
  .signal-box {{
    background: #141c28; border-left: 3px solid {color};
    padding: 8px 10px; margin: 10px 0; font-size: 10px;
    color: #D4E1F0; line-height: 1.5;
  }}
  
  .range-display {{
    display: flex; justify-content: space-between; align-items: center;
    background: #141c28; padding: 8px; margin: 8px 0;
    border: 1px solid #1e2d40;
  }}
  
  .range-label {{ font-size: 9px; color: #4A6080; letter-spacing: 2px; }}
  .range-value {{ font-size: 14px; font-weight: 700; color: #FF9900; }}
  
  .section-header {{
    font-size: 9px; color: #4A6080; letter-spacing: 3px;
    text-transform: uppercase; border-bottom: 1px solid #1e2d40;
    padding-bottom: 4px; margin: 10px 0 6px;
  }}
</style>

<div class="badge-container">
  <div class="badge-label">TOMORROW'S FORECAST</div>
  
  <div class="direction-badge">
    <div class="direction-text">
      <span class="direction-arrow">{arrow}</span>{direction}
    </div>
  </div>
  
  <div class="conf-number">{confidence_pct}%</div>
  <div class="conf-sublabel">CONFIDENCE — {confidence_label}</div>
  
  <div class="confidence-bar-container">
    <div class="conf-label">
      <span>CERTAINTY SCORE</span>
      <span style="color: {color}">{confidence_pct}%</span>
    </div>
    <div class="conf-bar-bg">
      <div class="conf-bar-fill"></div>
    </div>
  </div>
  
  <div class="section-header">PREDICTED RANGE</div>
  <div class="range-display">
    <div>
      <div class="range-label">SUPPORT</div>
      <div class="range-value">{low_range:,.0f}</div>
    </div>
    <div style="color: #1e2d40; font-size: 20px;">↔</div>
    <div>
      <div class="range-label" style="text-align:right">RESISTANCE</div>
      <div class="range-value">{high_range:,.0f}</div>
    </div>
  </div>
  
  <div class="section-header">KEY SIGNAL</div>
  <div class="signal-box">{primary_signal}</div>
  
  <div class="section-header">TODAY'S FLOW</div>
  <div class="data-row">
    <span class="data-key">FII NET</span>
    <span class="{'data-val-pos' if fii_net >= 0 else 'data-val-neg'}">
      {'▲' if fii_net >= 0 else '▼'} ₹{abs(fii_net):,.0f} Cr
    </span>
  </div>
  <div class="data-row">
    <span class="data-key">DII NET</span>
    <span class="{'data-val-pos' if dii_net >= 0 else 'data-val-neg'}">
      {'▲' if dii_net >= 0 else '▼'} ₹{abs(dii_net):,.0f} Cr
    </span>
  </div>
  <div class="data-row">
    <span class="data-key">COMBINED</span>
    <span class="{'data-val-pos' if (fii_net+dii_net) >= 0 else 'data-val-neg'}">
      ₹{(fii_net+dii_net):+,.0f} Cr
    </span>
  </div>
</div>
"""
    components.html(html, height=520, scrolling=True)
```

---

## 9. PHASE 5: INTEGRATION & DATA FLOW

### 9.1 Database Layer (`backend/database.py`)

```python
# backend/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/flowsense.db")

# SQLite: check_same_thread = False for FastAPI
connect_args = {"check_same_thread": False} if "sqlite" in DATABASE_URL else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

### 9.2 Scheduler (`backend/scheduler/jobs.py`)

```python
# backend/scheduler/jobs.py

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

IST = pytz.timezone("Asia/Kolkata")


def refresh_fii_dii_job():
    """Runs every 15 min during market hours to refresh NSE data."""
    from scrapers.nse_scraper import fetch_fii_dii_data
    from models import FiiDiiDaily
    from database import SessionLocal
    
    try:
        df = fetch_fii_dii_data(days=5)  # Only last 5 days for efficiency
        db = SessionLocal()
        for _, row in df.iterrows():
            existing = db.query(FiiDiiDaily).filter(
                FiiDiiDaily.date == row["date"].date()
            ).first()
            if not existing:
                db.add(FiiDiiDaily(
                    date=row["date"].date(),
                    fii_net_value=row["fii_net_value"],
                    dii_net_value=row["dii_net_value"],
                    fii_buy_value=row["fii_buy_value"],
                    fii_sell_value=row["fii_sell_value"],
                    dii_buy_value=row["dii_buy_value"],
                    dii_sell_value=row["dii_sell_value"],
                    net_combined=row["net_combined"]
                ))
        db.commit()
        db.close()
        print("[SCHEDULER] FII/DII data refreshed")
    except Exception as e:
        print(f"[SCHEDULER ERROR] {e}")


def eod_prediction_job():
    """
    Runs at 3:45 PM IST (after NSE close) to generate next-day prediction.
    """
    from scrapers.nse_scraper import fetch_fii_dii_data
    from scrapers.nifty_price import fetch_nifty_ohlcv
    from intelligence.flow_analyzer import generate_prediction, generate_narrative
    from models import Prediction
    from database import SessionLocal
    import json
    from datetime import date, timedelta
    
    try:
        df_flows = fetch_fii_dii_data(days=30)
        df_nifty = fetch_nifty_ohlcv(days=30)
        
        prediction = generate_prediction(df_flows, df_nifty)
        narrative = generate_narrative(
            prediction,
            fii_net=df_flows["fii_net_value"].iloc[-1],
            dii_net=df_flows["dii_net_value"].iloc[-1]
        )
        prediction["narrative"] = narrative
        
        tomorrow = date.today() + timedelta(days=1)
        
        db = SessionLocal()
        # Remove old prediction for tomorrow if exists
        db.query(Prediction).filter(Prediction.prediction_date == tomorrow).delete()
        
        pred_record = Prediction(
            prediction_date=tomorrow,
            direction=prediction.get("prediction"),
            confidence_score=prediction.get("confidence_score"),
            confidence_label=prediction.get("confidence_label"),
            predicted_range_low=prediction.get("predicted_range", {}).get("low"),
            predicted_range_high=prediction.get("predicted_range", {}).get("high"),
            primary_signal=prediction.get("primary_signal"),
            model_reasoning=prediction.get("model_reasoning"),
            full_json=json.dumps(prediction)
        )
        db.add(pred_record)
        db.commit()
        db.close()
        print(f"[SCHEDULER] EOD prediction generated: {prediction.get('prediction')} @ {prediction.get('confidence_score')}")
    except Exception as e:
        print(f"[SCHEDULER EOD ERROR] {e}")


def accuracy_update_job():
    """
    Runs at 9:30 AM IST to mark yesterday's prediction as correct/incorrect.
    """
    from models import Prediction, NiftyOHLCV, AccuracyLog
    from database import SessionLocal
    from datetime import date, timedelta
    
    try:
        db = SessionLocal()
        today = date.today()
        
        # Find prediction for today (made yesterday)
        pred = db.query(Prediction).filter(
            Prediction.prediction_date == today,
            Prediction.actual_direction.is_(None)
        ).first()
        
        if not pred:
            db.close()
            return
        
        # Get today's actual close vs yesterday's close
        today_nifty = db.query(NiftyOHLCV).filter(NiftyOHLCV.date == today).first()
        yesterday_nifty = db.query(NiftyOHLCV).filter(
            NiftyOHLCV.date == today - timedelta(days=1)
        ).first()
        
        if not today_nifty or not yesterday_nifty:
            db.close()
            return
        
        pct_change = (today_nifty.close - yesterday_nifty.close) / yesterday_nifty.close * 100
        actual = "BULLISH" if pct_change > 0.1 else ("BEARISH" if pct_change < -0.1 else "NEUTRAL")
        
        pred.actual_direction = actual
        pred.actual_close = today_nifty.close
        pred.was_correct = (pred.direction == actual)
        
        # Update accuracy log
        total = db.query(Prediction).filter(Prediction.was_correct.isnot(None)).count()
        correct = db.query(Prediction).filter(Prediction.was_correct == True).count()
        
        acc_log = db.query(AccuracyLog).first()
        if not acc_log:
            acc_log = AccuracyLog()
            db.add(acc_log)
        
        acc_log.total_predictions = total
        acc_log.correct_predictions = correct
        acc_log.accuracy_pct = round(correct / total * 100, 2) if total > 0 else 0
        
        db.commit()
        db.close()
        print(f"[SCHEDULER] Accuracy updated: {correct}/{total} = {acc_log.accuracy_pct}%")
    except Exception as e:
        print(f"[SCHEDULER ACCURACY ERROR] {e}")


def start_scheduler():
    scheduler = BackgroundScheduler(timezone=IST)
    
    # Every 15 min on weekdays during market hours (9:00 AM - 4:00 PM IST)
    scheduler.add_job(
        refresh_fii_dii_job,
        CronTrigger(day_of_week="mon-fri", hour="9-15", minute="0,15,30,45", timezone=IST)
    )
    
    # EOD prediction at 3:45 PM IST on weekdays
    scheduler.add_job(
        eod_prediction_job,
        CronTrigger(day_of_week="mon-fri", hour=15, minute=45, timezone=IST)
    )
    
    # Accuracy update at 9:30 AM IST on weekdays
    scheduler.add_job(
        accuracy_update_job,
        CronTrigger(day_of_week="mon-fri", hour=9, minute=30, timezone=IST)
    )
    
    scheduler.start()
    print("[SCHEDULER] Started — IST timezone")
    return scheduler
```

---

## 10. PHASE 6: PREDICTION ENGINE

### 10.1 Pattern Detector (`backend/intelligence/pattern_detector.py`)

```python
# backend/intelligence/pattern_detector.py

import pandas as pd
import numpy as np
from scipy.spatial.distance import cosine


def normalize_series(series: np.ndarray) -> np.ndarray:
    """Normalizes a series to [-1, 1] range."""
    rng = series.max() - series.min()
    if rng == 0:
        return np.zeros_like(series)
    return (series - series.min()) / rng * 2 - 1


def find_similar_patterns(
    df_flows: pd.DataFrame,
    lookback: int = 5,
    n_results: int = 3
) -> list:
    """
    Finds historical periods most similar to recent flow pattern.
    Uses cosine similarity on normalized FII/DII vectors.
    Returns top N matches with outcomes.
    """
    df = df_flows.copy().sort_values("date").reset_index(drop=True)
    
    if len(df) < lookback + 10:
        return []
    
    # Current pattern (last N days)
    current_fii = df["fii_net_value"].values[-lookback:]
    current_dii = df["dii_net_value"].values[-lookback:]
    current_vec = np.concatenate([
        normalize_series(current_fii),
        normalize_series(current_dii)
    ])
    
    matches = []
    
    # Slide window through history
    for i in range(lookback, len(df) - 2):
        hist_fii = df["fii_net_value"].values[i-lookback:i]
        hist_dii = df["dii_net_value"].values[i-lookback:i]
        hist_vec = np.concatenate([
            normalize_series(hist_fii),
            normalize_series(hist_dii)
        ])
        
        # Cosine similarity
        try:
            sim = 1 - cosine(current_vec, hist_vec)
        except:
            continue
        
        # Skip if too close to current (last 5 days)
        if i >= len(df) - lookback - 2:
            continue
        
        # Next day outcome (if available)
        next_close = df["fii_net_value"].iloc[i] if i < len(df) else None
        
        matches.append({
            "index": i,
            "date": str(df["date"].iloc[i])[:10],
            "similarity": round(sim, 4),
            "fii_mean": round(float(np.mean(hist_fii)), 2),
            "dii_mean": round(float(np.mean(hist_dii)), 2),
        })
    
    # Sort by similarity
    matches.sort(key=lambda x: x["similarity"], reverse=True)
    return matches[:n_results]
```

---

## 11. PHASE 7: SCHEDULER & AUTOMATION

See Section 9.2 for full scheduler implementation. 

**Additional**: Add a manual trigger endpoint in the API:

```python
# In routes_prediction.py — add this endpoint:
@router.post("/prediction/generate")
async def trigger_prediction():
    """Manual trigger for EOD prediction generation."""
    from scheduler.jobs import eod_prediction_job
    import asyncio
    loop = asyncio.get_event_loop()
    loop.run_in_executor(None, eod_prediction_job)
    return {"status": "prediction_generation_triggered"}
```

---

## 12. PHASE 8: TESTING & VALIDATION

### 12.1 Test Checklist (Agent must verify each):

```
[ ] NSE scraper returns valid DataFrame with expected columns
[ ] Date parsing works for NSE date format "DD-Mon-YYYY"
[ ] NVIDIA NIM API responds with valid JSON prediction
[ ] FastAPI /health returns 200
[ ] FastAPI /api/v1/flows returns data
[ ] FastAPI /api/v1/prediction returns current prediction
[ ] Streamlit app loads without errors
[ ] Three.js 3D chart renders in browser
[ ] Prediction badge updates with live data
[ ] Sector heatmap renders correctly
[ ] Nifty Chart.js chart renders
[ ] APScheduler starts without errors
[ ] DB writes work (FiiDii, Prediction, SectorFlow)
[ ] Accuracy calculation logic is correct
```

### 12.2 Seed Script (`scripts/seed_database.py`)

```python
# scripts/seed_database.py
# Populates DB with historical data for immediate demo

import sys
sys.path.insert(0, "../backend")

from database import engine, SessionLocal
from models import Base, FiiDiiDaily, NiftyOHLCV
from scrapers.nse_scraper import fetch_fii_dii_data
from scrapers.nifty_price import fetch_nifty_ohlcv

def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    print("Seeding FII/DII data...")
    df_flows = fetch_fii_dii_data(days=90)
    
    for _, row in df_flows.iterrows():
        existing = db.query(FiiDiiDaily).filter(
            FiiDiiDaily.date == row["date"].date()
        ).first()
        if not existing:
            db.add(FiiDiiDaily(
                date=row["date"].date(),
                fii_net_value=row["fii_net_value"],
                dii_net_value=row["dii_net_value"],
                fii_buy_value=row["fii_buy_value"],
                fii_sell_value=row["fii_sell_value"],
                dii_buy_value=row["dii_buy_value"],
                dii_sell_value=row["dii_sell_value"],
                net_combined=row["net_combined"]
            ))
    
    print("Seeding Nifty OHLCV data...")
    df_nifty = fetch_nifty_ohlcv(days=90)
    for _, row in df_nifty.iterrows():
        existing = db.query(NiftyOHLCV).filter(
            NiftyOHLCV.date == row["date"].date()
        ).first()
        if not existing:
            db.add(NiftyOHLCV(
                date=row["date"].date(),
                open=row["open"], high=row["high"],
                low=row["low"], close=row["close"],
                volume=row["volume"]
            ))
    
    db.commit()
    db.close()
    print("Seeding complete!")

if __name__ == "__main__":
    seed()
```

---

## 13. PHASE 9: DEPLOYMENT

### 13.1 `run_all.sh`

```bash
#!/bin/bash
# run_all.sh — Start both FastAPI and Streamlit

echo "Starting FLOWSENSE-IN..."

# Start FastAPI in background
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
FASTAPI_PID=$!
echo "FastAPI started (PID: $FASTAPI_PID)"

# Wait for FastAPI to be ready
sleep 3

# Start Streamlit
cd ../frontend
streamlit run app.py --server.port 8501 --server.address 0.0.0.0 &
STREAMLIT_PID=$!
echo "Streamlit started (PID: $STREAMLIT_PID)"

echo ""
echo "FLOWSENSE-IN running:"
echo "  API:       http://localhost:8000"
echo "  Dashboard: http://localhost:8501"
echo "  API Docs:  http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

wait
```

### 13.2 Render.com Deployment (`render.yaml`)

```yaml
services:
  - type: web
    name: flowsense-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: NVIDIA_API_KEY
        sync: false
      - key: DATABASE_URL
        value: sqlite:///./data/flowsense.db

  - type: web
    name: flowsense-dashboard
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: cd frontend && streamlit run app.py --server.port $PORT --server.address 0.0.0.0
    envVars:
      - key: FASTAPI_BASE_URL
        value: https://flowsense-api.onrender.com
```

---

## 14. UI/UX SPECIFICATION

### 14.1 Typography Rules
- ALL data values: `IBM Plex Mono` bold
- Labels/headers: `IBM Plex Mono` regular, uppercase, letter-spacing: 3px
- Narrative text: `IBM Plex Sans` regular
- ALL positive numbers: `#00C851` (green)
- ALL negative numbers: `#FF3333` (red)
- ALL neutral/labels: `#4A6080` (muted blue-grey)
- ALL primary values: `#FF9900` (Bloomberg amber)

### 14.2 Panel Headers
Every panel must have:
```
┌─────────────────────────────────────────┐
│ PANEL_NAME                    ●  LIVE   │  ← amber header bar
│ Sub-description in smaller text         │
├─────────────────────────────────────────┤
```

### 14.3 Live Indicator
Pulsing green dot `●` when data < 15 min old, amber when 15-60 min, red when > 60 min.

### 14.4 Streamlit Page Config
```python
st.set_page_config(
    page_title="FLOWSENSE-IN | FII/DII Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)
```

### 14.5 Refresh Interval
Auto-refresh every 5 minutes using `streamlit-autorefresh` or `st.rerun()` with `time.sleep()`.

---

## 15. API CONTRACTS

### GET `/api/v1/flows?days=30`
```json
{
  "data": [
    {
      "date": "2024-03-28",
      "fii_net_value": 2345.67,
      "dii_net_value": -1234.56,
      "fii_buy_value": 15678.90,
      "fii_sell_value": 13333.23,
      "dii_buy_value": 8900.12,
      "dii_sell_value": 10134.68,
      "net_combined": 1111.11
    }
  ],
  "source": "db",
  "count": 30
}
```

### GET `/api/v1/prediction/latest`
```json
{
  "prediction_date": "2024-03-29",
  "direction": "BULLISH",
  "confidence_score": 0.78,
  "confidence_label": "HIGH",
  "predicted_range": {"low": 24200, "high": 24550},
  "primary_signal": "FII net positive ₹3,420 Cr for 4th consecutive session",
  "supporting_signals": ["DII buying ₹1,200 Cr absorbing supply", "5-day FII average turns positive"],
  "risk_factors": ["Fed FOMC minutes due tomorrow", "Rupee at 83.20 resistance"],
  "model_reasoning": "...",
  "narrative": "Mumbai, March 28 — Foreign institutional investors...",
  "generated_at": "2024-03-28T15:45:00"
}
```

### GET `/api/v1/accuracy`
```json
{
  "total_predictions": 124,
  "correct_predictions": 89,
  "accuracy_pct": 71.8,
  "bullish_accuracy": 74.2,
  "bearish_accuracy": 68.9,
  "last_10_predictions": [...]
}
```

### GET `/api/v1/sectors`
```json
{
  "date": "2024-03-28",
  "sectors": [
    {"sector": "AUTO", "percent_change": 2.1, "absolute_change": 450.5},
    {"sector": "BANK", "percent_change": 0.8, "absolute_change": 200.1}
  ]
}
```

---

## 16. ENVIRONMENT VARIABLES

```bash
# .env — NEVER COMMIT THIS FILE

# NVIDIA NIM API (REQUIRED)
NVIDIA_API_KEY=nvapi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Database (default: SQLite)
DATABASE_URL=sqlite:///./data/flowsense.db
# For production PostgreSQL:
# DATABASE_URL=postgresql://user:password@host:5432/flowsense

# FastAPI backend URL (for Streamlit to call)
FASTAPI_BASE_URL=http://localhost:8000

# Optional: Redis cache
REDIS_URL=redis://localhost:6379/0

# App config
ENVIRONMENT=development  # development | production
LOG_LEVEL=INFO
```

```bash
# .env.example — COMMIT THIS FILE

NVIDIA_API_KEY=your_nvapi_key_here
DATABASE_URL=sqlite:///./data/flowsense.db
FASTAPI_BASE_URL=http://localhost:8000
ENVIRONMENT=development
```

---

## 17. ERROR HANDLING MATRIX

| Error | Component | Handler | Fallback |
|-------|-----------|---------|----------|
| NSE returns 403/blocked | nse_scraper.py | Retry with new session + 5s delay | Return cached DB data |
| NSE API returns empty | nse_scraper.py | Log warning | Return last 5 DB records |
| NVIDIA API timeout | nvidia_client.py | Retry with fallback model | Return cached prediction with stale flag |
| NVIDIA JSON parse error | flow_analyzer.py | Log raw response + raise ValueError | Return "NEUTRAL" with low confidence |
| yfinance returns empty | nifty_price.py | Log warning | Use last DB OHLCV |
| DB connection failed | database.py | Raise 500 with clear message | — |
| Streamlit API call fails | frontend/app.py | Show error panel with retry button | Show last cached state |
| Scheduler job crashes | jobs.py | Log error, continue scheduler | — |

---

## 18. DATA SCHEMAS

### NSE FII/DII Raw Response Schema
```
Expected from: https://www.nseindia.com/api/fiidiiTradeReact
Format: JSON array
Item structure: {
  "date": "28-Mar-2024",
  "category": "FII/FPI" | "DII",
  "buyValue": "15,678.90",
  "sellValue": "13,333.23",
  "netValue": "2,345.67"
}
```

### Nifty50 Yahoo Finance Ticker
```
Ticker: ^NSEI
Interval: 1d (daily)
Fields: Open, High, Low, Close, Volume
```

### NVIDIA NIM Models Available
```
Primary:  meta/llama-3.1-405b-instruct
Fallback: meta/llama-3.1-70b-instruct
Fast:     meta/llama-3.1-8b-instruct
Base URL: https://integrate.api.nvidia.com/v1
SDK:      openai (OpenAI-compatible)
Auth:     Bearer {NVIDIA_API_KEY}
```

---

## APPENDIX: QUICK START SEQUENCE

```bash
# 1. Clone/create project
mkdir flowsense-in && cd flowsense-in

# 2. Setup Python env
python -m venv venv && source venv/bin/activate  # or venv\Scripts\activate on Windows

# 3. Install dependencies
pip install fastapi uvicorn httpx beautifulsoup4 pandas numpy yfinance \
  sqlalchemy apscheduler python-dotenv openai streamlit plotly requests lxml

# 4. Create .env from template
cp .env.example .env
# Edit .env with your NVIDIA_API_KEY

# 5. Create data directory
mkdir -p data

# 6. Seed database with historical data
python scripts/seed_database.py

# 7. Start everything
bash scripts/run_all.sh

# Access:
# Dashboard: http://localhost:8501
# API:       http://localhost:8000
# API Docs:  http://localhost:8000/docs
```

---

*FLOWSENSE-IN PRD v1.0 — Built for ORVINUS AI Automation*  
*Client Pricing: $5,000–$12,000 | Build Time: 2–3 days*
