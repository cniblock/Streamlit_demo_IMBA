"""Fraud & risk chart builders — unique visual types for the Risk & Fraud page."""

from __future__ import annotations

import plotly.graph_objects as go
import pandas as pd

from charts.plotly_charts import CHART_LAYOUT, _axis_style, _horizontal_bar_x_range
from data.mock_data import COLORS


def _fraud_layout(height: int, **extra) -> dict:
    base = {**CHART_LAYOUT, "height": height}
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            base[key] = {**base[key], **value}
        else:
            base[key] = value
    return base


def _legend_below(height: int) -> dict:
    return _fraud_layout(
        height,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color=COLORS["text"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        margin=dict(l=8, r=8, t=8, b=48),
    )


def fraud_funnel_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    stages = df["stage"].tolist()
    claims = df["claims"].tolist()
    hover_lines = []
    for i, (stage, count) in enumerate(zip(stages, claims)):
        if i == 0:
            hover_lines.append(f"{stage}: {count:,} claims")
        else:
            prev = claims[i - 1]
            pct_prev = (count / prev * 100) if prev else 0
            pct_intake = (count / claims[0] * 100) if claims[0] else 0
            hover_lines.append(
                f"{stage}: {count:,} claims<br>"
                f"{pct_prev:.0f}% from prior stage<br>"
                f"{pct_intake:.0f}% of auto-flagged intake"
            )

    fig = go.Figure(
        go.Funnel(
            y=stages,
            x=claims,
            textinfo="value+percent initial",
            textfont=dict(size=10, color=COLORS["text"]),
            marker=dict(
                color=[
                    "rgba(0, 212, 255, 0.9)",
                    "rgba(0, 170, 255, 0.75)",
                    "rgba(245, 158, 11, 0.8)",
                    "rgba(239, 68, 68, 0.85)",
                    "rgba(124, 109, 240, 0.8)",
                ],
                line=dict(width=1, color=COLORS["card_border"]),
            ),
            customdata=hover_lines,
            hovertemplate="%{customdata}<extra></extra>",
        )
    )
    fig.update_layout(**_fraud_layout(height, margin=dict(l=8, r=8, t=8, b=8)))
    return fig


def fraud_top_drivers_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("exposure", ascending=True).reset_index(drop=True)
    labels = [
        f"{row.flagged_claims} flagged · {row.change}"
        for row in plot_df.itertuples()
    ]
    fig = go.Figure(
        go.Bar(
            y=plot_df["signal"],
            x=plot_df["exposure"],
            orientation="h",
            marker=dict(color=COLORS["accent_glow"], line=dict(width=0)),
            text=labels,
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=10),
            hovertemplate=(
                "%{y}<br>Exposure: £%{x:,.0f}<br>"
                "%{customdata[0]} flagged claims<br>Change: %{customdata[1]}<extra></extra>"
            ),
            customdata=plot_df[["flagged_claims", "change"]].values,
        )
    )
    layout = _fraud_layout(height, margin=dict(l=8, r=24, t=8, b=8))
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["exposure"].max()), padding_ratio=0.55),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def fraud_exposure_bar_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("exposure", ascending=True).reset_index(drop=True)
    labels = [
        f"£{row.exposure / 1000:,.0f}k · {row.flagged_claims} flagged"
        for row in plot_df.itertuples()
    ]
    fig = go.Figure(
        go.Bar(
            y=plot_df["claim_type"],
            x=plot_df["exposure"],
            orientation="h",
            marker=dict(color=COLORS["negative"], line=dict(width=0)),
            text=labels,
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=10),
            hovertemplate=(
                "%{y}<br>Exposure: £%{x:,.0f}<br>Flagged claims: %{customdata}<extra></extra>"
            ),
            customdata=plot_df["flagged_claims"],
        )
    )
    layout = _fraud_layout(height, margin=dict(l=8, r=24, t=8, b=8))
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["exposure"].max()), padding_ratio=0.55),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def fraud_investigation_aging_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    plot_df = df.sort_values("cases", ascending=True).reset_index(drop=True)
    fig = go.Figure(
        go.Bar(
            y=plot_df["bucket"],
            x=plot_df["cases"],
            orientation="h",
            marker=dict(color=plot_df["color"], line=dict(width=0)),
            text=plot_df["cases"],
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            hovertemplate="%{y}: %{x} open investigations<extra></extra>",
        )
    )
    layout = _fraud_layout(height, margin=dict(l=8, r=16, t=8, b=8))
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["cases"].max()), padding_ratio=0.28),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def fraud_heatmap_chart(df: pd.DataFrame, height: int = 280) -> go.Figure:
    regions = df["region"].unique().tolist()
    claim_types = df["claim_type"].unique().tolist()
    matrix = df.pivot(index="region", columns="claim_type", values="risk_score").reindex(
        index=regions, columns=claim_types
    )
    fig = go.Figure(
        go.Heatmap(
            z=matrix.values,
            x=claim_types,
            y=regions,
            colorscale=[
                [0.0, "#0d2137"],
                [0.35, "#0e4d6e"],
                [0.65, "#f59e0b"],
                [1.0, "#ef4444"],
            ],
            showscale=True,
            colorbar=dict(
                title=dict(text="Risk", font=dict(color=COLORS["text"], size=12)),
                tickfont=dict(color=COLORS["text"], size=11),
            ),
            hovertemplate="%{y} · %{x}<br>Risk score: %{z}<extra></extra>",
        )
    )
    fig.update_layout(**_fraud_layout(height))
    fig.update_xaxes(**_axis_style(tickangle=-25))
    fig.update_yaxes(**_axis_style())
    return fig


def fraud_signal_threshold_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("current", ascending=True).reset_index(drop=True)
    above = (plot_df["current"] >= plot_df["threshold"]).sum()
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=plot_df["signal"],
            x=plot_df["threshold"],
            name="Threshold",
            orientation="h",
            marker=dict(color="rgba(239, 68, 68, 0.35)", line=dict(width=0)),
            hovertemplate="%{y} threshold: %{x}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            y=plot_df["signal"],
            x=plot_df["current"],
            name="Current",
            orientation="h",
            marker=dict(
                color=[
                    COLORS["negative"] if c >= t else COLORS["accent"]
                    for c, t in zip(plot_df["current"], plot_df["threshold"])
                ],
                line=dict(width=0),
            ),
            text=[
                "Above" if c >= t else "Below"
                for c, t in zip(plot_df["current"], plot_df["threshold"])
            ],
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=10),
            hovertemplate="%{y}: %{x} current<extra></extra>",
        )
    )
    layout = _legend_below(height)
    layout["barmode"] = "overlay"
    layout["annotations"] = [
        dict(
            text=f"<b>{above}</b> signals above threshold",
            xref="paper",
            yref="paper",
            x=0,
            y=1.06,
            showarrow=False,
            font=dict(size=11, color=COLORS["text"]),
            xanchor="left",
        )
    ]
    fig.update_layout(**layout)
    x_max = float(max(plot_df["current"].max(), plot_df["threshold"].max()))
    fig.update_xaxes(
        **_axis_style(
            range=_horizontal_bar_x_range(x_max, padding_ratio=0.35),
            title=dict(text="Signal Strength", font=dict(size=12, color=COLORS["text"])),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def fraud_scatter_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    colors = [
        COLORS["negative"] if flagged else "rgba(0, 170, 255, 0.55)"
        for flagged in df["flagged"]
    ]
    fig = go.Figure(
        go.Scatter(
            x=df["risk_score"],
            y=df["amount"],
            mode="markers",
            marker=dict(
                size=df["days_open"] / 3 + 6,
                color=colors,
                line=dict(width=1, color=COLORS["bg"]),
                opacity=0.85,
            ),
            text=df["claim_id"],
            hovertemplate="%{text}<br>Risk: %{x}<br>Amount: £%{y:,.0f}<extra></extra>",
        )
    )
    risk_mid = float(df["risk_score"].median())
    amount_mid = float(df["amount"].median())
    quadrants = [
        (0.02, 0.98, "Low Risk / Low Value", "left", "top"),
        (0.98, 0.98, "High Value Review", "right", "top"),
        (0.02, 0.02, "Monitor", "left", "bottom"),
        (0.98, 0.02, "Critical Priority", "right", "bottom"),
    ]
    annotations = [
        dict(
            text=text,
            xref="paper",
            yref="paper",
            x=x,
            y=y,
            showarrow=False,
            font=dict(size=10, color=COLORS["text_muted"]),
            xanchor=anchor_x,
            yanchor=anchor_y,
            opacity=0.85,
        )
        for x, y, text, anchor_x, anchor_y in quadrants
    ]
    fig.add_vline(x=risk_mid, line_dash="dot", line_color="rgba(232, 237, 245, 0.25)", line_width=1)
    fig.add_hline(y=amount_mid, line_dash="dot", line_color="rgba(232, 237, 245, 0.25)", line_width=1)
    fig.update_layout(**_fraud_layout(height, annotations=annotations))
    fig.update_xaxes(**_axis_style(title=dict(text="Risk Score", font=dict(size=12, color=COLORS["text"]))))
    fig.update_yaxes(
        **_axis_style(
            title=dict(text="Claim Amount (£)", font=dict(size=12, color=COLORS["text"])),
            tickprefix="£",
            tickformat=",.0f",
        )
    )
    return fig


def fraud_detection_trend_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["week_end"],
            y=df["cleared"],
            name="Cleared",
            marker=dict(color=COLORS["positive"]),
            hovertemplate="%{x|%d %b}<br>Cleared: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=df["week_end"],
            y=df["suspected"],
            name="Suspected",
            marker=dict(color=COLORS["warning"]),
            hovertemplate="%{x|%d %b}<br>Suspected: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=df["week_end"],
            y=df["confirmed"],
            name="Confirmed Fraud",
            marker=dict(color=COLORS["negative"]),
            hovertemplate="%{x|%d %b}<br>Confirmed: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["week_end"],
            y=df["confirmed_rate"],
            name="Confirmed Rate %",
            mode="lines+markers",
            yaxis="y2",
            line=dict(color=COLORS["accent_glow"], width=2.5),
            marker=dict(size=6, color=COLORS["accent_glow"]),
            hovertemplate="%{x|%d %b}<br>Confirmed rate: %{y:.1f}%<extra></extra>",
        )
    )
    layout = _legend_below(height)
    layout["barmode"] = "stack"
    layout["yaxis2"] = dict(
        title=dict(text="Confirmed Rate (%)", font=dict(size=11, color=COLORS["text"])),
        overlaying="y",
        side="right",
        tickfont=dict(size=11, color=COLORS["text"]),
        gridcolor="rgba(0,0,0,0)",
        range=[0, max(25, float(df["confirmed_rate"].max()) + 5)],
    )
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(tickformat="%d %b", tickangle=-30))
    fig.update_yaxes(**_axis_style(title=dict(text="Weekly Cases", font=dict(size=12, color=COLORS["text"]))))
    return fig
