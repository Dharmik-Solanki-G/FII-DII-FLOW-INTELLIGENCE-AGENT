# frontend/components/nifty_chart.py

import streamlit as st
import streamlit.components.v1 as components
import json


def render_nifty_chart(nifty_data: list, flow_data: list = None, height: int = 350):
    """
    Renders Nifty50 line chart using Chart.js with FII/DII overlay.
    nifty_data: list of dicts with keys: date, open, high, low, close, volume
    flow_data: optional list of dicts with keys: date, fii_net_value, dii_net_value
    """

    if not nifty_data:
        st.warning("No Nifty data available")
        return

    # Take last 30 days
    nifty_30 = nifty_data[-30:]
    labels = [d.get("date", "")[:10] for d in nifty_30]
    closes = [d.get("close", 0) for d in nifty_30]
    highs = [d.get("high", 0) for d in nifty_30]
    lows = [d.get("low", 0) for d in nifty_30]

    # Match flow data to nifty dates
    fii_values = []
    dii_values = []
    if flow_data:
        flow_dict = {d.get("date", "")[:10]: d for d in flow_data}
        for label in labels:
            fd = flow_dict.get(label, {})
            fii_values.append(fd.get("fii_net_value", 0))
            dii_values.append(fd.get("dii_net_value", 0))
    else:
        fii_values = [0] * len(labels)
        dii_values = [0] * len(labels)

    labels_json = json.dumps(labels)
    closes_json = json.dumps(closes)
    highs_json = json.dumps(highs)
    lows_json = json.dumps(lows)
    fii_json = json.dumps(fii_values)
    dii_json = json.dumps(dii_values)

    html_code = f"""
<!DOCTYPE html>
<html>
<head>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
  body {{ margin: 0; padding: 10px; background: #0a0e14; font-family: 'IBM Plex Mono', monospace; }}
  canvas {{ max-width: 100%; }}
  .chart-header {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 8px; padding: 0 4px;
  }}
  .chart-title {{ color: #FF9900; font-size: 11px; font-weight: 700; letter-spacing: 3px; }}
  .chart-subtitle {{ color: #4A6080; font-size: 9px; }}
</style>
</head>
<body>
<div class="chart-header">
  <span class="chart-title">NIFTY50 — 30D PRICE ACTION</span>
  <span class="chart-subtitle">WITH FII/DII FLOW OVERLAY</span>
</div>
<div style="position: relative; height: 260px; width: 100%;">
  <canvas id="niftyChart"></canvas>
</div>
<script>
const labels = {labels_json};
const closes = {closes_json};
const fiiData = {fii_json};
const diiData = {dii_json};

const ctx = document.getElementById('niftyChart').getContext('2d');

// Gradient for Nifty line
const gradient = ctx.createLinearGradient(0, 0, 0, 280);
gradient.addColorStop(0, 'rgba(255, 153, 0, 0.3)');
gradient.addColorStop(1, 'rgba(255, 153, 0, 0.0)');

new Chart(ctx, {{
  type: 'line',
  data: {{
    labels: labels,
    datasets: [
      {{
        label: 'NIFTY50',
        data: closes,
        borderColor: '#FF9900',
        backgroundColor: gradient,
        borderWidth: 2,
        fill: true,
        tension: 0.3,
        pointRadius: 0,
        pointHoverRadius: 4,
        pointHoverBackgroundColor: '#FF9900',
        yAxisID: 'y',
        order: 1,
      }},
      {{
        label: 'FII NET (Cr)',
        data: fiiData,
        type: 'bar',
        backgroundColor: fiiData.map(v => v >= 0 ? 'rgba(74, 158, 255, 0.5)' : 'rgba(255, 68, 68, 0.5)'),
        borderColor: fiiData.map(v => v >= 0 ? '#4A9EFF' : '#FF4444'),
        borderWidth: 1,
        yAxisID: 'y1',
        order: 2,
        barPercentage: 0.4,
      }},
      {{
        label: 'DII NET (Cr)',
        data: diiData,
        type: 'bar',
        backgroundColor: diiData.map(v => v >= 0 ? 'rgba(0, 200, 81, 0.5)' : 'rgba(255, 136, 0, 0.5)'),
        borderColor: diiData.map(v => v >= 0 ? '#00C851' : '#FF8800'),
        borderWidth: 1,
        yAxisID: 'y1',
        order: 3,
        barPercentage: 0.4,
      }}
    ]
  }},
  options: {{
    responsive: true,
    maintainAspectRatio: false,
    interaction: {{
      mode: 'index',
      intersect: false,
    }},
    plugins: {{
      legend: {{
        display: true,
        position: 'bottom',
        labels: {{
          color: '#7A9BC0',
          font: {{ family: 'IBM Plex Mono', size: 9 }},
          padding: 12,
          usePointStyle: true,
          pointStyleWidth: 10,
        }}
      }},
      tooltip: {{
        backgroundColor: 'rgba(13, 17, 23, 0.95)',
        titleColor: '#FF9900',
        bodyColor: '#D4E1F0',
        borderColor: '#1e2d40',
        borderWidth: 1,
        titleFont: {{ family: 'IBM Plex Mono', size: 10, weight: 'bold' }},
        bodyFont: {{ family: 'IBM Plex Mono', size: 10 }},
        padding: 10,
        displayColors: true,
        callbacks: {{
          label: function(ctx) {{
            if (ctx.datasetIndex === 0) return 'NIFTY: ' + ctx.parsed.y.toLocaleString();
            return ctx.dataset.label + ': ₹' + ctx.parsed.y.toLocaleString() + ' Cr';
          }}
        }}
      }}
    }},
    scales: {{
      x: {{
        ticks: {{
          color: '#4A6080',
          font: {{ family: 'IBM Plex Mono', size: 9 }},
          maxRotation: 45,
          maxTicksLimit: 10,
        }},
        grid: {{ color: 'rgba(30, 45, 64, 0.3)' }}
      }},
      y: {{
        position: 'left',
        ticks: {{
          color: '#FF9900',
          font: {{ family: 'IBM Plex Mono', size: 9 }},
          callback: v => v.toLocaleString(),
        }},
        grid: {{ color: 'rgba(30, 45, 64, 0.3)' }}
      }},
      y1: {{
        position: 'right',
        ticks: {{
          color: '#4A9EFF',
          font: {{ family: 'IBM Plex Mono', size: 9 }},
          callback: v => '₹' + v.toLocaleString(),
        }},
        grid: {{ drawOnChartArea: false }}
      }}
    }}
  }}
}});
</script>
</body>
</html>
"""

    components.html(html_code, height=height, scrolling=False)
