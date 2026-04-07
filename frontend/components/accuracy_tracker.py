# frontend/components/accuracy_tracker.py

import streamlit as st
import streamlit.components.v1 as components


def render_accuracy_tracker(accuracy_data: dict):
    """
    Renders the accuracy tracker panel.
    accuracy_data: dict with keys:
        total_predictions, correct_predictions, accuracy_pct,
        bullish_accuracy, bearish_accuracy, last_10_predictions
    """

    total = accuracy_data.get("total_predictions", 0)
    correct = accuracy_data.get("correct_predictions", 0)
    accuracy_pct = accuracy_data.get("accuracy_pct", 0)
    bull_acc = accuracy_data.get("bullish_accuracy", 0)
    bear_acc = accuracy_data.get("bearish_accuracy", 0)
    last_10 = accuracy_data.get("last_10_predictions", [])

    # Color based on accuracy
    acc_color = "#00C851" if accuracy_pct >= 65 else ("#FF9900" if accuracy_pct >= 50 else "#FF3333")

    # Build last-10 dots
    dots_html = ""
    for p in last_10[:10]:
        if p.get("correct") is True:
            dots_html += '<span style="color:#00C851;font-size:16px;margin:0 2px;">●</span>'
        elif p.get("correct") is False:
            dots_html += '<span style="color:#FF3333;font-size:16px;margin:0 2px;">●</span>'
        else:
            dots_html += '<span style="color:#4A6080;font-size:16px;margin:0 2px;">○</span>'

    html = f"""
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #0a0e14; font-family: 'IBM Plex Mono', monospace; padding: 12px; }}

  .tracker-container {{
    background: #0d1117;
    border: 1px solid #1e2d40;
    border-top: 2px solid #CC7700;
    padding: 16px;
  }}

  .tracker-title {{
    font-size: 10px; color: #FF9900; letter-spacing: 3px;
    text-transform: uppercase; margin-bottom: 12px;
    border-bottom: 1px solid #1e2d40; padding-bottom: 6px;
  }}

  .main-stat {{
    text-align: center; margin: 12px 0;
  }}

  .main-number {{
    font-size: 48px; font-weight: 700;
    color: {acc_color};
    text-shadow: 0 0 20px {acc_color}44;
  }}

  .main-label {{
    font-size: 9px; color: #4A6080; letter-spacing: 2px;
    margin-top: 4px;
  }}

  .stat-row {{
    display: flex; justify-content: space-between;
    padding: 6px 0; border-bottom: 1px solid #1e2d40;
    font-size: 11px;
  }}

  .stat-key {{ color: #4A6080; }}
  .stat-val {{ color: #D4E1F0; font-weight: 600; }}
  .stat-val-green {{ color: #00C851; font-weight: 600; }}
  .stat-val-amber {{ color: #FF9900; font-weight: 600; }}

  .dots-container {{
    margin-top: 10px; text-align: center;
  }}

  .dots-label {{
    font-size: 8px; color: #4A6080; letter-spacing: 2px;
    margin-bottom: 4px;
  }}

  .progress-bar {{
    background: #1e2d40; height: 4px; border-radius: 2px;
    margin: 8px 0;
  }}

  .progress-fill {{
    background: linear-gradient(90deg, {acc_color}88, {acc_color});
    height: 4px; border-radius: 2px;
    width: {accuracy_pct}%;
    box-shadow: 0 0 6px {acc_color}66;
  }}
</style>

<div class="tracker-container">
  <div class="tracker-title">PREDICTION ACCURACY ENGINE</div>

  <div class="main-stat">
    <div class="main-number">{accuracy_pct:.1f}%</div>
    <div class="main-label">WIN RATE</div>
    <div class="progress-bar"><div class="progress-fill"></div></div>
  </div>

  <div class="stat-row">
    <span class="stat-key">TOTAL PREDICTIONS</span>
    <span class="stat-val-amber">{total}</span>
  </div>
  <div class="stat-row">
    <span class="stat-key">CORRECT</span>
    <span class="stat-val-green">✓ {correct}</span>
  </div>
  <div class="stat-row">
    <span class="stat-key">BULLISH ACCURACY</span>
    <span class="stat-val">{bull_acc:.1f}%</span>
  </div>
  <div class="stat-row">
    <span class="stat-key">BEARISH ACCURACY</span>
    <span class="stat-val">{bear_acc:.1f}%</span>
  </div>

  <div class="dots-container">
    <div class="dots-label">LAST 10 PREDICTIONS</div>
    {dots_html}
  </div>
</div>
"""
    components.html(html, height=350, scrolling=False)
