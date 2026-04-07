# frontend/components/prediction_badge.py

import streamlit as st
import streamlit.components.v1 as components
import json


def render_prediction_badge(prediction: dict):
    """
    Renders the center BULLISH/BEARISH prediction badge with animated glow.
    Bloomberg terminal aesthetic.
    """

    direction = prediction.get("prediction", prediction.get("direction", "NEUTRAL"))
    confidence = prediction.get("confidence_score", 0.5)
    confidence_pct = round(confidence * 100, 1)
    confidence_label = prediction.get("confidence_label", "MEDIUM")
    pred_range = prediction.get("predicted_range", {})
    low_range = pred_range.get("low", 0)
    high_range = pred_range.get("high", 0)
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

    fii_class = "data-val-pos" if fii_net >= 0 else "data-val-neg"
    fii_arrow = "▲" if fii_net >= 0 else "▼"
    dii_class = "data-val-pos" if dii_net >= 0 else "data-val-neg"
    dii_arrow = "▲" if dii_net >= 0 else "▼"
    combined = fii_net + dii_net
    combined_class = "data-val-pos" if combined >= 0 else "data-val-neg"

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

  .conf-number {{
    font-size: 24px; font-weight: 700; color: {color};
    text-align: center; margin: 8px 0 2px;
  }}

  .conf-sublabel {{
    font-size: 9px; color: #4A6080; text-align: center;
    letter-spacing: 2px;
  }}

  .confidence-bar-container {{ margin: 12px 0; }}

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

  .data-row {{
    display: flex; justify-content: space-between;
    border-bottom: 1px solid #1e2d40;
    padding: 5px 0; font-size: 11px;
  }}

  .data-key {{ color: #4A6080; }}
  .data-val-pos {{ color: #00C851; font-weight: 600; }}
  .data-val-neg {{ color: #FF3333; font-weight: 600; }}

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
    <span class="{fii_class}">
      {fii_arrow} ₹{abs(fii_net):,.0f} Cr
    </span>
  </div>
  <div class="data-row">
    <span class="data-key">DII NET</span>
    <span class="{dii_class}">
      {dii_arrow} ₹{abs(dii_net):,.0f} Cr
    </span>
  </div>
  <div class="data-row">
    <span class="data-key">COMBINED</span>
    <span class="{combined_class}">
      ₹{combined:+,.0f} Cr
    </span>
  </div>
</div>
"""
    components.html(html, height=520, scrolling=True)
