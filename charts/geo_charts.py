"""UK geographic intelligence trend charts."""

from __future__ import annotations

import plotly.graph_objects as go
import pandas as pd

from charts.plotly_charts import CHART_LAYOUT, _axis_style, _horizontal_bar_x_range, _legend_layout
from data.mock_data import COLORS


def _risk_color(score: float) -> str:
    if score >= 85:
        return "#ef4444"
    if score >= 70:
        return "#f59e0b"
    if score >= 50:
        return "#00d4ff"
    return "#3b82f6"


def geo_risk_trend_chart(df: pd.DataFrame, height: int = 280) -> go.Figure:
    fig = go.Figure()
    series = [
        ("accident_index", "Accident Index", COLORS["accent"]),
        ("fraud_index", "Fraud Index", "#7c6df0"),
        ("combined_index", "Combined Risk", COLORS["accent_glow"]),
    ]
    for col, name, color in series:
        last_val = float(df[col].iloc[-1])
        fig.add_trace(
            go.Scatter(
                x=df["week_end"],
                y=df[col],
                name=name,
                mode="lines+markers",
                line=dict(color=color, width=2.5),
                marker=dict(size=6, color=color),
                hovertemplate="%{x|%d %b}<br>%{y:.1f}<extra></extra>",
            )
        )
        fig.add_annotation(
            x=df["week_end"].iloc[-1],
            y=last_val,
            text=f"<b>{last_val:.0f}</b>",
            showarrow=False,
            xanchor="left",
            xshift=8,
            font=dict(size=11, color=color),
        )
    layout = _legend_layout(height)
    layout["margin"] = dict(l=8, r=48, t=8, b=48)
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(tickformat="%d %b", tickangle=-30))
    fig.update_yaxes(**_axis_style(title=dict(text="Risk Index", font=dict(size=12, color=COLORS["text"]))))
    return fig


def geo_hotspots_by_type_chart(df: pd.DataFrame, height: int = 280) -> go.Figure:
    plot_df = df.sort_values("hotspot_score", ascending=True).reset_index(drop=True)
    colors = [_risk_color(s) for s in plot_df["hotspot_score"]]
    fig = go.Figure(
        go.Bar(
            y=plot_df["claim_type"],
            x=plot_df["hotspot_score"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{s} · {c:,} claims" for s, c in zip(plot_df["hotspot_score"], plot_df["claims"])],
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=10),
            hovertemplate="%{y}<br>Hotspot score: %{x}<br>Claims: %{customdata:,}<extra></extra>",
            customdata=plot_df["claims"],
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=8, r=24, t=8, b=8)}
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["hotspot_score"].max()), padding_ratio=0.55),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig
