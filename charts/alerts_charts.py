"""Alerts hub chart builders."""

from __future__ import annotations

import plotly.graph_objects as go
import pandas as pd

from charts.plotly_charts import CHART_LAYOUT, _axis_style, _horizontal_bar_x_range
from data.mock_data import COLORS


def alerts_by_category_chart(df: pd.DataFrame, height: int = 280) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=df["count"],
            y=df["category"],
            orientation="h",
            marker=dict(color=COLORS["accent_glow"], line=dict(width=0)),
            hovertemplate="%{y}<br>%{x} alerts<extra></extra>",
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=8, r=16, t=8, b=8)}
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(title="Alerts"))
    fig.update_yaxes(**_axis_style(showgrid=False))
    if not df.empty:
        fig.update_xaxes(range=_horizontal_bar_x_range(df["count"].max()))
    return fig


def alerts_by_severity_chart(df: pd.DataFrame, height: int = 280) -> go.Figure:
    fig = go.Figure(
        go.Bar(
            x=df["severity"],
            y=df["count"],
            marker=dict(color=df["color"], line=dict(width=0)),
            hovertemplate="%{x}<br>%{y} alerts<extra></extra>",
        )
    )
    layout = {**CHART_LAYOUT, "height": height}
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(showgrid=False))
    fig.update_yaxes(**_axis_style(title="Alerts"))
    return fig
