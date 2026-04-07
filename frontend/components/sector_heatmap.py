# frontend/components/sector_heatmap.py

import streamlit as st
import plotly.graph_objects as go


def render_sector_heatmap(sectors: list, height: int = 400):
    """
    Renders a Plotly heatmap for sector performance.
    sectors: list of dicts with keys: sector, percent_change, absolute_change
    Green-to-Red colorscale matching Bloomberg aesthetic.
    """

    if not sectors:
        st.warning("No sector data available")
        return

    # Sort by percent_change descending
    sectors_sorted = sorted(sectors, key=lambda x: x.get("percent_change", 0), reverse=True)

    sector_names = [s.get("sector", "") for s in sectors_sorted]
    pct_changes = [s.get("percent_change", 0) for s in sectors_sorted]
    abs_changes = [s.get("absolute_change", 0) for s in sectors_sorted]

    # Create a treemap-style heatmap
    # Using a single-row heatmap for each sector
    colors = []
    for pct in pct_changes:
        if pct > 0:
            colors.append(f"rgba(0, 200, 81, {min(abs(pct) / 3, 1) * 0.8 + 0.2})")
        elif pct < 0:
            colors.append(f"rgba(255, 51, 51, {min(abs(pct) / 3, 1) * 0.8 + 0.2})")
        else:
            colors.append("rgba(255, 153, 0, 0.3)")

    fig = go.Figure()

    fig.add_trace(go.Bar(
        y=sector_names,
        x=[abs(p) for p in pct_changes],
        orientation='h',
        marker=dict(
            color=pct_changes,
            colorscale=[
                [0, '#FF3333'],
                [0.35, '#AA1111'],
                [0.5, '#1e2d40'],
                [0.65, '#007A32'],
                [1, '#00C851']
            ],
            cmin=-max(abs(min(pct_changes, default=0)), abs(max(pct_changes, default=0)), 1),
            cmax=max(abs(min(pct_changes, default=0)), abs(max(pct_changes, default=0)), 1),
            line=dict(color='#1e2d40', width=1),
        ),
        text=[f"{'▲' if p >= 0 else '▼'} {p:+.1f}%" for p in pct_changes],
        textposition='inside',
        textfont=dict(
            family='IBM Plex Mono',
            size=11,
            color='#D4E1F0'
        ),
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Change: %{customdata[0]:+.2f}%<br>"
            "Value: ₹%{customdata[1]:,.1f}<br>"
            "<extra></extra>"
        ),
        customdata=list(zip(pct_changes, abs_changes)),
    ))

    fig.update_layout(
        paper_bgcolor='#0a0e14',
        plot_bgcolor='#0d1117',
        font=dict(
            family='IBM Plex Mono',
            color='#7A9BC0',
            size=10
        ),
        margin=dict(l=80, r=20, t=10, b=10),
        height=height,
        xaxis=dict(
            showgrid=False,
            showticklabels=False,
            zeroline=False,
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(
                family='IBM Plex Mono',
                color='#FF9900',
                size=10
            ),
            autorange='reversed'
        ),
        bargap=0.15,
        showlegend=False,
    )

    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
