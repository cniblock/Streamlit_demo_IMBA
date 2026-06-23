"""Plotly chart builders styled for IMBA Dynamics dark theme."""

from __future__ import annotations

import plotly.graph_objects as go
import pandas as pd

from data.mock_data import COLORS, LOB_COLORS, LOB_ORDER

CHART_LAYOUT = dict(
    paper_bgcolor=COLORS["card_grad_start"],
    plot_bgcolor=COLORS["card_grad_end"],
    font=dict(family="Inter, sans-serif", color=COLORS["text"], size=13),
    margin=dict(l=8, r=8, t=8, b=8),
    showlegend=False,
    hovermode="x unified",
)

AXIS_STYLE = dict(
    showgrid=True,
    gridcolor="rgba(30, 38, 54, 0.6)",
    zeroline=False,
    tickfont=dict(size=12, color=COLORS["text"]),
    linecolor="rgba(30, 38, 54, 0.8)",
)


def _axis_style(**overrides) -> dict:
    """Merge base axis style with overrides (avoids duplicate keyword errors)."""
    style = {**AXIS_STYLE}
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(style.get(key), dict):
            style[key] = {**style[key], **value}
        else:
            style[key] = value
    return style


def claims_volume_chart(df: pd.DataFrame, height: int = 320) -> go.Figure:
    fig = go.Figure()
    lob_cols = [lob for lob in LOB_ORDER if lob in df.columns]
    for lob in lob_cols:
        fig.add_trace(
            go.Bar(
                x=df["date"],
                y=df[lob],
                name=lob,
                marker=dict(color=LOB_COLORS[lob], line=dict(width=0)),
                hovertemplate=f"%{{x|%b %d}}<br>{lob}: %{{y}}<extra></extra>",
            )
        )
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["claims_closed"],
            name="Claims Closed",
            mode="lines+markers",
            line=dict(color="#ffffff", width=2),
            marker=dict(
                size=5,
                color="#ffffff",
                line=dict(width=2, color=COLORS["accent_glow"]),
            ),
            hovertemplate="%{x|%b %d}<br>Claims Closed: %{y}<extra></extra>",
        )
    )
    layout = {
        **CHART_LAYOUT,
        "height": height,
        "barmode": "stack",
        "showlegend": True,
        "legend": dict(
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
            font=dict(size=11, color=COLORS["text"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        "margin": dict(l=8, r=8, t=8, b=56),
        "bargap": 0.15,
    }
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(tickformat="%b %d"))
    fig.update_yaxes(**_axis_style())
    return fig


def workflow_donut(df: pd.DataFrame, height: int = 300) -> go.Figure:
    fig = go.Figure(
        go.Pie(
            labels=df["status"],
            values=df["pct"],
            hole=0.72,
            marker=dict(colors=df["color"], line=dict(color=COLORS["bg"], width=2)),
            textinfo="none",
            hovertemplate="%{label}: %{value}%<extra></extra>",
            sort=False,
        )
    )
    fig.add_annotation(
        text="<b>87%</b><br><span style='font-size:13px;color:#e8edf5'>On Track</span>",
        x=0.5,
        y=0.5,
        font=dict(size=26, color=COLORS["text"], family="Inter"),
        showarrow=False,
    )
    fig.update_layout(**CHART_LAYOUT, height=height)
    return fig


def lob_horizontal_bar(df: pd.DataFrame, height: int = 280) -> go.Figure:
    plot_df = df.sort_values("claims", ascending=True).reset_index(drop=True)
    colors = (
        plot_df["color"].tolist()
        if "color" in plot_df.columns
        else [LOB_COLORS.get(lob, COLORS["accent"]) for lob in plot_df["lob"]]
    )
    fig = go.Figure(
        go.Bar(
            y=plot_df["lob"],
            x=plot_df["claims"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=plot_df["claims"].apply(lambda v: f"{v:,}"),
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=12),
            hovertemplate="%{y}: %{x:,} claims<extra></extra>",
        )
    )
    fig.update_layout(**CHART_LAYOUT, height=height)
    fig.update_xaxes(**_axis_style(showticklabels=False))
    fig.update_yaxes(**_axis_style(tickfont=dict(size=12, color=COLORS["text"])))
    return fig


def _horizontal_count_bar(
    df: pd.DataFrame,
    *,
    category_col: str,
    value_col: str,
    height: int,
    color_col: str | None = None,
    default_color: str | None = None,
    hover_suffix: str = "",
) -> go.Figure:
    plot_df = df.sort_values(value_col, ascending=True).reset_index(drop=True)
    if color_col and color_col in plot_df.columns:
        colors = plot_df[color_col].tolist()
    elif default_color:
        colors = default_color
    else:
        colors = COLORS["accent"]
    fig = go.Figure(
        go.Bar(
            y=plot_df[category_col],
            x=plot_df[value_col],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=plot_df[value_col].apply(lambda v: f"{v:,}"),
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            hovertemplate=f"%{{y}}: %{{x:,}}{hover_suffix}<extra></extra>",
        )
    )
    fig.update_layout(**CHART_LAYOUT, height=height)
    x_max = float(plot_df[value_col].max())
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(x_max, padding_ratio=0.28),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def open_claims_aging_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    return _horizontal_count_bar(
        df,
        category_col="bucket",
        value_col="claims",
        height=height,
        color_col="color",
        hover_suffix=" open claims",
    )


def claims_status_bar_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    return _horizontal_count_bar(
        df,
        category_col="status",
        value_col="claims",
        height=height,
        color_col="color",
    )


def claim_amount_distribution_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    colors = [
        COLORS["accent"],
        COLORS["accent_glow"],
        "#7c6df0",
        COLORS["warning"],
        COLORS["negative"],
    ]
    fig = go.Figure(
        go.Bar(
            x=df["band"],
            y=df["claims"],
            marker=dict(color=colors[: len(df)], line=dict(width=0)),
            text=df["claims"].apply(lambda v: f"{v:,}"),
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            hovertemplate="%{x}: %{y:,} claims<extra></extra>",
        )
    )
    fig.update_layout(**CHART_LAYOUT, height=height, bargap=0.25)
    fig.update_xaxes(**_axis_style(tickangle=-20))
    fig.update_yaxes(**_axis_style(showticklabels=False))
    return fig


def _horizontal_bar_x_range(max_value: float, *, padding_ratio: float = 0.48) -> list[float]:
    """Leave room for outside bar labels on horizontal charts."""
    return [0, max_value * (1 + padding_ratio)]


def lob_count_value_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("claims", ascending=True).reset_index(drop=True)
    colors = (
        plot_df["color"].tolist()
        if "color" in plot_df.columns
        else [LOB_COLORS.get(lob, COLORS["accent"]) for lob in plot_df["lob"]]
    )
    labels = [
        f"{row.claims:,} · £{row.total_value / 1_000_000:.1f}M"
        for row in plot_df.itertuples()
    ]
    fig = go.Figure(
        go.Bar(
            y=plot_df["lob"],
            x=plot_df["claims"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=labels,
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            hovertemplate=(
                "%{y}<br>%{x:,} claims<br>£%{customdata:,.0f} total exposure<extra></extra>"
            ),
            customdata=plot_df["total_value"],
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=8, r=24, t=8, b=8)}
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["claims"].max()), padding_ratio=0.55),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=12, color=COLORS["text"])))
    return fig


def claims_by_type_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    return _horizontal_count_bar(
        df,
        category_col="claim_type",
        value_col="claims",
        height=height,
        default_color="rgba(0, 170, 255, 0.55)",
    )


def claims_by_region_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("claims", ascending=True).reset_index(drop=True)
    fig = go.Figure(
        go.Bar(
            y=plot_df["region"],
            x=plot_df["claims"],
            orientation="h",
            marker=dict(color=COLORS["accent_glow"], line=dict(width=0)),
            text=[
                f"{c:,} · avg £{a:,}"
                for c, a in zip(plot_df["claims"], plot_df["avg_amount"])
            ],
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            hovertemplate=(
                "%{y}<br>%{x:,} claims<br>Avg amount: £%{customdata:,}<extra></extra>"
            ),
            customdata=plot_df["avg_amount"],
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=8, r=24, t=8, b=8)}
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["claims"].max()), padding_ratio=0.5),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=12, color=COLORS["text"])))
    return fig


def cycle_time_line(df: pd.DataFrame, height: int = 280) -> go.Figure:
    y_min = float(df["cycle_days"].min())
    y_max = float(df["cycle_days"].max())
    y_pad = max(0.8, (y_max - y_min) * 0.15)

    baseline = y_min - y_pad
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=[baseline] * len(df),
            mode="lines",
            line=dict(width=0, color="rgba(0,0,0,0)"),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["date"],
            y=df["cycle_days"],
            mode="lines+markers",
            line=dict(color=COLORS["accent_glow"], width=2.5, shape="spline"),
            marker=dict(
                size=7,
                color=COLORS["accent_glow"],
                line=dict(width=2, color=COLORS["bg"]),
            ),
            fill="tonexty",
            fillcolor="rgba(0, 212, 255, 0.12)",
            hovertemplate="%{x|%b %d}<br>%{y:.1f} days<extra></extra>",
        )
    )
    last = df.iloc[-1]
    fig.add_annotation(
        x=last["date"],
        y=last["cycle_days"],
        text=f"<b>{last['cycle_days']}</b>",
        showarrow=True,
        arrowhead=2,
        arrowsize=0.8,
        arrowcolor=COLORS["accent_glow"],
        ax=0,
        ay=-35,
        bgcolor=COLORS["accent"],
        bordercolor=COLORS["accent_glow"],
        borderwidth=1,
        font=dict(color="white", size=11),
        opacity=0.95,
    )
    fig.update_layout(**CHART_LAYOUT, height=height)
    fig.update_xaxes(**_axis_style(tickformat="%b %d", nticks=6))
    fig.update_yaxes(
        **_axis_style(
            title=dict(text="Days", font=dict(size=12, color=COLORS["text"])),
            range=[y_min - y_pad, y_max + y_pad],
            dtick=1,
        )
    )
    return fig


def _legend_layout(height: int) -> dict:
    return {
        **CHART_LAYOUT,
        "height": height,
        "showlegend": True,
        "legend": dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5,
            font=dict(size=12, color=COLORS["text"]),
            bgcolor="rgba(0,0,0,0)",
        ),
        "margin": dict(l=8, r=8, t=8, b=48),
    }


def workflow_throughput_trend_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    fig = go.Figure()
    series = [
        ("Claims Received", df["claims_received"], COLORS["accent_glow"]),
        ("Claims Routed", df["claims_routed"], COLORS["accent"]),
        ("Claims Completed", df["claims_completed"], COLORS["positive"]),
        ("Exceptions", df["claims_dropped"], COLORS["negative"]),
    ]
    for name, values, color in series:
        fig.add_trace(
            go.Scatter(
                x=df["week_end"],
                y=values,
                name=name,
                mode="lines+markers",
                line=dict(color=color, width=2.5),
                marker=dict(size=6, color=color),
                hovertemplate="%{x|%d %b}<br>%{y} claims<extra></extra>",
            )
        )
    fig.update_layout(**_legend_layout(height))
    fig.update_xaxes(**_axis_style(tickformat="%d %b", tickangle=-35))
    fig.update_yaxes(**_axis_style(title=dict(text="Weekly Count", font=dict(size=12, color=COLORS["text"]))))
    return fig


def workflow_stage_funnel_chart(df: pd.DataFrame, height: int = 320) -> go.Figure:
    fig = go.Figure(
        go.Funnel(
            y=df["stage"],
            x=df["claims"],
            textinfo="value+percent initial",
            textfont=dict(size=11, color=COLORS["text"]),
            marker=dict(
                color=[
                    "rgba(0, 212, 255, 0.9)",
                    "rgba(0, 170, 255, 0.75)",
                    "rgba(124, 109, 240, 0.75)",
                    "rgba(245, 158, 11, 0.8)",
                    "rgba(34, 197, 94, 0.75)",
                    "rgba(0, 170, 255, 0.45)",
                ],
                line=dict(width=1, color=COLORS["card_border"]),
            ),
            hovertemplate="%{y}: %{x:,} claims<br>%{percentInitial:.1%} of intake<extra></extra>",
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=8, r=8, t=8, b=8)}
    fig.update_layout(**layout)
    return fig


def workflow_queue_depth_chart(df: pd.DataFrame, height: int = 320) -> go.Figure:
    return _horizontal_count_bar(
        df,
        category_col="stage",
        value_col="queue",
        height=height,
        color_col="color",
        hover_suffix=" in queue",
    )


def workflow_queue_sla_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("queue", ascending=True).reset_index(drop=True)
    colors = [
        COLORS["negative"] if risk >= 8 else COLORS["warning"] if risk >= 4 else COLORS["accent"]
        for risk in plot_df["sla_at_risk"]
    ]
    labels = [
        f"{row.queue} · {row.avg_age_days:.1f}d avg · {row.sla_at_risk} SLA risk"
        for row in plot_df.itertuples()
    ]
    fig = go.Figure(
        go.Bar(
            y=plot_df["stage"],
            x=plot_df["queue"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=labels,
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=10),
            hovertemplate=(
                "%{y}<br>Queue: %{x}<br>Avg age: %{customdata[0]:.1f} days"
                "<br>Oldest: %{customdata[1]} days<br>SLA at risk: %{customdata[2]}<extra></extra>"
            ),
            customdata=plot_df[["avg_age_days", "oldest_days", "sla_at_risk"]].values,
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=8, r=24, t=8, b=8)}
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["queue"].max()), padding_ratio=0.72),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def workflow_cumulative_trend_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    fig = go.Figure()
    series = [
        ("Claims Received", df["claims_received"], COLORS["accent_glow"]),
        ("Claims Routed", df["claims_routed"], COLORS["accent"]),
        ("Claims Dropped Out", df["claims_dropped"], COLORS["negative"]),
    ]
    for name, values, color in series:
        fig.add_trace(
            go.Scatter(
                x=df["week_end"],
                y=values,
                name=name,
                mode="lines+markers",
                line=dict(color=color, width=2.5),
                marker=dict(size=6, color=color),
                hovertemplate="%{x|%d %b}<br>%{y}<extra></extra>",
            )
        )
    fig.update_layout(**_legend_layout(height))
    fig.update_xaxes(**_axis_style(tickformat="%d %b", tickangle=-35))
    fig.update_yaxes(**_axis_style())
    return fig


def workflow_weekly_stacked_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["week_end"],
            y=df["retained"],
            name="Retained",
            marker=dict(color=COLORS["accent"]),
            hovertemplate="%{x|%d %b}<br>Retained: %{y}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            x=df["week_end"],
            y=df["dropped_out"],
            name="Dropped Out",
            marker=dict(color=COLORS["negative"]),
            hovertemplate="%{x|%d %b}<br>Dropped Out: %{y}<extra></extra>",
        )
    )
    fig.update_layout(**_legend_layout(height), barmode="stack")
    fig.update_xaxes(**_axis_style(tickformat="%d %b", tickangle=-35))
    fig.update_yaxes(**_axis_style(title=dict(text="Count", font=dict(size=12, color=COLORS["text"]))))
    return fig


def workflow_scheme_bar_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("claims", ascending=True).reset_index(drop=True)
    colors = [
        COLORS["accent_glow"] if i == len(plot_df) - 1 else "rgba(0, 170, 255, 0.45)"
        for i in range(len(plot_df))
    ]
    fig = go.Figure(
        go.Bar(
            y=plot_df["scheme"],
            x=plot_df["claims"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=plot_df["claims"],
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            hovertemplate="%{y}: %{x} claims<extra></extra>",
        )
    )
    layout = {**CHART_LAYOUT, "height": height}
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["claims"].max()), padding_ratio=0.22),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def workflow_outcome_bar_chart(df: pd.DataFrame, height: int = 300) -> go.Figure:
    plot_df = df.sort_values("count", ascending=True).reset_index(drop=True)
    colors = [
        COLORS["accent"] if cat == "Resolved" else COLORS["negative"]
        for cat in plot_df["category"]
    ]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=plot_df["outcome"],
            x=plot_df["count"],
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=plot_df["count"],
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=11),
            showlegend=False,
            hovertemplate="%{y}: %{x} claims<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(x=[None], y=[None], name="Resolved", marker=dict(color=COLORS["accent"]))
    )
    fig.add_trace(
        go.Bar(x=[None], y=[None], name="Exception", marker=dict(color=COLORS["negative"]))
    )
    layout = {**_legend_layout(height), "margin": dict(l=8, r=24, t=8, b=48)}
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["count"].max()), padding_ratio=0.22),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def sparkline(values: list[int], height: int = 48) -> go.Figure:
    fig = go.Figure(
        go.Scatter(
            y=values,
            mode="lines",
            line=dict(color=COLORS["accent_glow"], width=2),
            fill="tozeroy",
            fillcolor="rgba(0, 212, 255, 0.12)",
            hoverinfo="skip",
        )
    )
    layout = {**CHART_LAYOUT, "height": height, "margin": dict(l=0, r=0, t=0, b=0)}
    fig.update_layout(
        **layout,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
    )
    return fig
