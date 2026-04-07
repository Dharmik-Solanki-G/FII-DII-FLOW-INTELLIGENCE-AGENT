# frontend/app.py
# FLOWSENSE-IN — Bloomberg Terminal Dashboard
# Main Streamlit application

import streamlit as st
import requests
import json
import os
import sys
from datetime import datetime

# Page config — must be first Streamlit command
st.set_page_config(
    page_title="FLOWSENSE-IN | FII/DII Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Add parent directory to path for component imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from components.three_flow_chart import render_three_flow_chart
from components.prediction_badge import render_prediction_badge
from components.sector_heatmap import render_sector_heatmap
from components.nifty_chart import render_nifty_chart
from components.accuracy_tracker import render_accuracy_tracker

# ────── CONFIGURATION ──────
FASTAPI_BASE_URL = os.getenv("FASTAPI_BASE_URL", "http://localhost:8000")
API_V1 = f"{FASTAPI_BASE_URL}/api/v1"
REFRESH_INTERVAL = 300  # 5 minutes


# ────── CSS INJECTION ──────
def load_bloomberg_css():
    css_path = os.path.join(os.path.dirname(__file__), "styles", "bloomberg.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            css = f.read()
    else:
        css = ""

    # Always inject critical overrides
    st.markdown(f"""
    <style>
    {css}

    /* Extra overrides for full Bloomberg feel */
    .stApp {{
        background-color: #0a0e14 !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: #0d1117 !important;
        border-right: 1px solid #1e2d40 !important;
    }}

    h1, h2, h3, h4, h5, h6 {{
        font-family: 'IBM Plex Mono', monospace !important;
        color: #FF9900 !important;
    }}

    p, span, div {{
        font-family: 'IBM Plex Mono', monospace !important;
    }}

    .stMarkdown {{
        font-family: 'IBM Plex Mono', monospace !important;
    }}

    /* Hide deploy button and hamburger */
    .stDeployButton {{ display: none !important; }}
    #MainMenu {{ visibility: hidden !important; }}
    footer {{ visibility: hidden !important; }}

    /* Metric styling */
    [data-testid="stMetric"] {{
        background: #0d1117 !important;
        border: 1px solid #1e2d40 !important;
        border-top: 2px solid #CC7700 !important;
        padding: 10px !important;
        border-radius: 0 !important;
    }}

    [data-testid="stMetricLabel"] {{
        color: #4A6080 !important;
        font-size: 10px !important;
        letter-spacing: 2px !important;
    }}

    [data-testid="stMetricValue"] {{
        color: #FF9900 !important;
        font-weight: 700 !important;
    }}

    /* Horizontal rule */
    hr {{
        border-color: #1e2d40 !important;
    }}

    /* Expander */
    .streamlit-expanderHeader {{
        color: #FF9900 !important;
        font-family: 'IBM Plex Mono', monospace !important;
        background: #0d1117 !important;
    }}
    </style>
    <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600;700&family=IBM+Plex+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    """, unsafe_allow_html=True)


# ────── API HELPERS ──────
@st.cache_data(ttl=REFRESH_INTERVAL)
def fetch_api(endpoint: str, params: dict = None):
    """Fetch data from FastAPI backend."""
    try:
        url = f"{API_V1}/{endpoint}"
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return None
    except Exception as e:
        st.error(f"API Error ({endpoint}): {e}")
        return None


def fetch_health():
    """Check API health."""
    try:
        resp = requests.get(f"{FASTAPI_BASE_URL}/health", timeout=5)
        return resp.json()
    except:
        return None


# ────── BLOOMBERG HEADER ──────
def render_header():
    """Renders the Bloomberg-style terminal header."""
    health = fetch_health()
    api_status = "ONLINE" if health else "OFFLINE"
    api_color = "#00C851" if health else "#FF3333"

    # Get Nifty current
    nifty = fetch_api("nifty/current") or {}
    last_price = nifty.get("last_price", 0)
    change_pct = nifty.get("change_pct", 0)
    change_color = "#00C851" if change_pct >= 0 else "#FF3333"
    change_arrow = "▲" if change_pct >= 0 else "▼"

    now = datetime.now().strftime("%H:%M:%S IST")

    st.markdown(f"""
    <div style="
        background: #0f1520;
        border-bottom: 2px solid #FF9900;
        padding: 8px 16px;
        font-family: 'IBM Plex Mono', monospace;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
        margin: -1rem -1rem 12px -1rem;
    ">
        <div style="display: flex; align-items: center; gap: 12px;">
            <span style="color: #FF9900; font-size: 16px; font-weight: 700; letter-spacing: 2px;">
                ◆ FLOWSENSE-IN
            </span>
            <span style="color: #4A6080; font-size: 10px; letter-spacing: 1px;">
                v1.0 | BLOOMBERG TERMINAL — FII/DII INTELLIGENCE
            </span>
        </div>
        <div style="display: flex; align-items: center; gap: 20px;">
            <div>
                <span style="color: #4A6080; font-size: 9px; letter-spacing: 2px;">NIFTY50</span>
                <span style="color: #FF9900; font-size: 14px; font-weight: 700; margin-left: 8px;">
                    {last_price:,.2f}
                </span>
                <span style="color: {change_color}; font-size: 12px; font-weight: 600; margin-left: 6px;">
                    {change_arrow} {change_pct:+.2f}%
                </span>
            </div>
            <div>
                <span style="color: #4A6080; font-size: 9px;">{now}</span>
            </div>
            <div style="display: flex; align-items: center; gap: 4px;">
                <span style="
                    display: inline-block; width: 8px; height: 8px;
                    background: {api_color}; border-radius: 50%;
                    animation: pulse 1.5s ease-in-out infinite;
                "></span>
                <span style="color: {api_color}; font-size: 9px; font-weight: 600; letter-spacing: 1px;">
                    {api_status}
                </span>
            </div>
        </div>
    </div>
    <style>
    @keyframes pulse {{
        0%, 100% {{ opacity: 1; box-shadow: 0 0 4px {api_color}; }}
        50% {{ opacity: 0.4; box-shadow: 0 0 12px {api_color}; }}
    }}
    </style>
    """, unsafe_allow_html=True)


# ────── PANEL HEADER HELPER ──────
def panel_header(title: str, subtitle: str = "", live: bool = True):
    """Renders a Bloomberg-style panel header."""
    live_html = ""
    if live:
        live_html = """<div style="display:flex;align-items:center;gap:4px;">
            <span style="display:inline-block;width:6px;height:6px;background:#00C851;border-radius:50%;animation:pulse 1.5s ease-in-out infinite;"></span>
            <span style="color:#00C851;font-size:8px;font-weight:600;letter-spacing:1px;">LIVE</span>
        </div>"""

    st.markdown(f"""
    <div style="
        display:flex; justify-content:space-between; align-items:center;
        border-bottom: 1px solid #1e2d40;
        padding-bottom: 6px; margin-bottom: 8px;
    ">
        <div>
            <span style="color:#FF9900;font-size:11px;font-weight:700;letter-spacing:3px;font-family:'IBM Plex Mono',monospace;">
                {title}
            </span>
            <br>
            <span style="color:#4A6080;font-size:9px;letter-spacing:1px;font-family:'IBM Plex Mono',monospace;">
                {subtitle}
            </span>
        </div>
        {live_html}
    </div>
    """, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════
# ████████████  MAIN APPLICATION  ████████████
# ════════════════════════════════════════════════════════════

def main():
    load_bloomberg_css()
    render_header()

    # ────── FETCH ALL DATA ──────
    flows_data = fetch_api("flows", {"days": 30})
    prediction_data = fetch_api("prediction/latest")
    accuracy_data = fetch_api("accuracy")
    sectors_data = fetch_api("sectors")
    nifty_history = fetch_api("nifty/history", {"days": 30})

    # Process flow data
    flow_records = []
    if flows_data and flows_data.get("data"):
        flow_records = flows_data["data"]

    # Process prediction
    prediction = prediction_data or {
        "direction": "NEUTRAL",
        "confidence_score": 0.5,
        "confidence_label": "MEDIUM",
        "predicted_range": {"low": 0, "high": 0},
        "primary_signal": "Awaiting data...",
        "features": {},
    }

    # Process accuracy
    accuracy = accuracy_data or {
        "total_predictions": 0,
        "correct_predictions": 0,
        "accuracy_pct": 0,
        "bullish_accuracy": 0,
        "bearish_accuracy": 0,
        "last_10_predictions": []
    }

    # Process sectors
    sectors = []
    if sectors_data and sectors_data.get("sectors"):
        sectors = sectors_data["sectors"]

    # Process nifty history
    nifty_records = []
    if nifty_history and nifty_history.get("data"):
        nifty_records = nifty_history["data"]

    # ════ TOP METRICS BAR ════
    if flow_records:
        latest = flow_records[-1]
        fii_net = latest.get("fii_net_value", 0)
        dii_net = latest.get("dii_net_value", 0)
        net = latest.get("net_combined", fii_net + dii_net)

        m1, m2, m3, m4, m5 = st.columns(5)
        with m1:
            st.metric("FII NET", f"₹{fii_net:,.0f} Cr",
                      delta=f"{'▲' if fii_net >= 0 else '▼'} {abs(fii_net):,.0f}")
        with m2:
            st.metric("DII NET", f"₹{dii_net:,.0f} Cr",
                      delta=f"{'▲' if dii_net >= 0 else '▼'} {abs(dii_net):,.0f}")
        with m3:
            st.metric("NET COMBINED", f"₹{net:,.0f} Cr",
                      delta=f"{'▲' if net >= 0 else '▼'} {abs(net):,.0f}")
        with m4:
            direction = prediction.get("direction", prediction.get("prediction", "NEUTRAL"))
            st.metric("FORECAST", direction,
                      delta=f"{prediction.get('confidence_score', 0) * 100:.0f}% confidence")
        with m5:
            st.metric("WIN RATE", f"{accuracy.get('accuracy_pct', 0):.1f}%",
                      delta=f"{accuracy.get('total_predictions', 0)} predictions")

    st.markdown("<div style='height: 8px'></div>", unsafe_allow_html=True)

    # ════ MAIN 3-COLUMN LAYOUT ════
    left_col, center_col, right_col = st.columns([1.2, 1, 1])

    # ──── LEFT PANEL: 3D FII/DII Flow Chart ────
    with left_col:
        panel_header("FII/DII FLOW ANALYSIS", "3D Visualization — 30 Day History")
        if flow_records:
            render_three_flow_chart(flow_records, height=450)
        else:
            st.info("📊 No flow data available. Start the FastAPI backend and seed the database.")

    # ──── CENTER PANEL: Prediction Badge ────
    with center_col:
        panel_header("MARKET PREDICTION", "Next Trading Day Forecast")
        render_prediction_badge(prediction)

    # ──── RIGHT PANEL: Sector Heatmap ────
    with right_col:
        panel_header("SECTOR ROTATION", "Nifty Sector Index Performance")
        if sectors:
            render_sector_heatmap(sectors, height=400)
        else:
            st.info("📈 No sector data available.")

    st.markdown("<hr style='border-color:#1e2d40;margin:8px 0;'>", unsafe_allow_html=True)

    # ════ BOTTOM SECTION: Nifty Chart (Full Width) ════
    panel_header("NIFTY50 PRICE ACTION", "30-Day History with FII/DII Flow Overlay")
    render_nifty_chart(nifty_records, flow_records, height=320)

    st.markdown("<hr style='border-color:#1e2d40;margin:8px 0;'>", unsafe_allow_html=True)

    # ════ BOTTOM SECTION: Accuracy + Narrative ════
    bottom_left, bottom_right = st.columns([1, 2])

    with bottom_left:
        panel_header("ACCURACY ENGINE", "Historical Prediction Performance", live=False)
        render_accuracy_tracker(accuracy)

    with bottom_right:
        panel_header("MARKET NARRATIVE", "AI-Generated Intelligence Brief")

        narrative = prediction.get("narrative", "")
        if narrative and narrative != "No market narrative available yet.":
            st.markdown(f"""
            <div style="
                font-family: 'IBM Plex Sans', sans-serif;
                color: #D4E1F0;
                font-size: 13px;
                line-height: 1.65;
                padding: 14px;
                background: #0d1117;
                border-left: 3px solid #FF9900;
                border: 1px solid #1e2d40;
            ">
                {narrative}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="
                font-family: 'IBM Plex Sans', sans-serif;
                color: #4A6080;
                font-size: 12px;
                padding: 14px;
                background: #0d1117;
                border-left: 3px solid #1e2d40;
                border: 1px solid #1e2d40;
            ">
                <em>Market narrative will be generated after the first prediction run.
                Trigger via POST /api/v1/prediction/generate or wait for the 3:45 PM IST scheduler.</em>
            </div>
            """, unsafe_allow_html=True)

        # Supporting signals and risk factors
        supporting = prediction.get("supporting_signals", [])
        risks = prediction.get("risk_factors", [])

        if supporting or risks:
            sig_col, risk_col = st.columns(2)
            with sig_col:
                st.markdown("""
                <div style="color:#FF9900;font-size:9px;letter-spacing:3px;margin:10px 0 6px;
                    border-bottom:1px solid #1e2d40;padding-bottom:4px;font-family:'IBM Plex Mono',monospace;">
                    SUPPORTING SIGNALS
                </div>
                """, unsafe_allow_html=True)
                for s in supporting[:3]:
                    st.markdown(f"""
                    <div style="font-size:10px;color:#00C851;padding:3px 0;font-family:'IBM Plex Mono',monospace;">
                        ▸ {s}
                    </div>
                    """, unsafe_allow_html=True)

            with risk_col:
                st.markdown("""
                <div style="color:#FF9900;font-size:9px;letter-spacing:3px;margin:10px 0 6px;
                    border-bottom:1px solid #1e2d40;padding-bottom:4px;font-family:'IBM Plex Mono',monospace;">
                    RISK FACTORS
                </div>
                """, unsafe_allow_html=True)
                for r in risks[:3]:
                    st.markdown(f"""
                    <div style="font-size:10px;color:#FF3333;padding:3px 0;font-family:'IBM Plex Mono',monospace;">
                        ⚠ {r}
                    </div>
                    """, unsafe_allow_html=True)

    # ════ FOOTER ════
    st.markdown(f"""
    <div style="
        text-align: center; margin-top: 20px; padding: 10px;
        border-top: 1px solid #1e2d40;
        color: #4A6080; font-size: 9px;
        font-family: 'IBM Plex Mono', monospace;
        letter-spacing: 1px;
    ">
        FLOWSENSE-IN v1.0 | FII/DII FLOW INTELLIGENCE PLATFORM | POWERED BY NVIDIA NIM
        <br>
        <span style="color:#1e2d40;">
            {datetime.now().strftime("%Y-%m-%d %H:%M IST")} | DATA SOURCE: NSE INDIA
        </span>
    </div>
    """, unsafe_allow_html=True)

    # ════ AUTO-REFRESH ════
    # Add auto-refresh meta tag
    st.markdown(f"""
    <meta http-equiv="refresh" content="{REFRESH_INTERVAL}">
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
