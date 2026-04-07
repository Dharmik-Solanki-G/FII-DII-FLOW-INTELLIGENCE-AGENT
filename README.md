# FLOWSENSE-IN — FII/DII Flow Intelligence Platform

> Real-time FII/DII institutional flow intelligence with AI-powered next-day Nifty50 predictions.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Clone/enter project
cd flowsense-in

# Install dependencies
python -m pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your NVIDIA_API_KEY
```

### 2. Seed Database
```bash
python scripts/seed_database.py
```

### 3. Start Services
```bash
# Windows (PowerShell)
powershell scripts/run_all.ps1

# OR start manually:
# Terminal 1 — FastAPI
cd backend && python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 2 — Streamlit
cd frontend && python -m streamlit run app.py --server.port 8501
```

### 4. Access
- **Dashboard**: http://localhost:8501
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🏗 Architecture

```
NSE India (FII/DII data) → Python Scrapers → SQLite DB
Yahoo Finance (Nifty50)  → Python Fetcher  → SQLite DB
                                              ↓
                              NVIDIA NIM API (LLama 405B)
                                              ↓
                              FastAPI REST API (port 8000)
                                              ↓
                              Streamlit Dashboard (port 8501)
```

## 📊 Features

- **3D Flow Visualization**: Three.js r128 interactive bar chart
- **AI Predictions**: BULLISH/BEARISH forecasts with confidence scoring
- **Sector Heatmap**: All 12 Nifty sector indices
- **Nifty Chart**: 30-day price action with FII/DII overlay
- **Accuracy Tracking**: Win rate and prediction history
- **Bloomberg Terminal UI**: Professional dark theme

## 🔑 Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `NVIDIA_API_KEY` | NVIDIA NIM API key | Yes |
| `DATABASE_URL` | Database connection string | No (defaults to SQLite) |
| `FASTAPI_BASE_URL` | Backend URL for frontend | No (defaults to localhost:8000) |

## 📁 Project Structure

```
├── backend/
│   ├── main.py              # FastAPI entry point
│   ├── database.py          # SQLAlchemy config
│   ├── models.py            # ORM models
│   ├── schemas.py           # Pydantic schemas
│   ├── scrapers/            # NSE + yfinance data fetchers
│   ├── intelligence/        # NVIDIA NIM AI layer
│   ├── api/                 # REST API routes
│   └── scheduler/           # APScheduler jobs
├── frontend/
│   ├── app.py               # Streamlit dashboard
│   ├── components/          # UI components
│   └── styles/              # Bloomberg CSS
├── data/                    # SQLite database
├── scripts/                 # Seed, backtest, launcher
└── requirements.txt
```

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/api/v1/flows?days=30` | FII/DII flow data |
| POST | `/api/v1/flows/refresh` | Refresh NSE data |
| GET | `/api/v1/prediction/latest` | Latest prediction |
| POST | `/api/v1/prediction/generate` | Generate new prediction |
| GET | `/api/v1/accuracy` | Accuracy statistics |
| GET | `/api/v1/sectors` | Sector performance |
| GET | `/api/v1/nifty/current` | Current Nifty price |
| GET | `/api/v1/nifty/history` | Nifty OHLCV history |

## 🎨 Design System

- **Background**: `#0a0e14`
- **Accent**: `#FF9900` (Bloomberg Amber)
- **Positive**: `#00C851`
- **Negative**: `#FF3333`
- **FII**: `#4A9EFF`
- **Font**: IBM Plex Mono / IBM Plex Sans

---

*FLOWSENSE-IN v1.0 — Powered by NVIDIA NIM*
