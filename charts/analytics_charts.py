"""Claims Analytics chart builders."""

from __future__ import annotations

import plotly.graph_objects as go
import pandas as pd

from charts.plotly_charts import CHART_LAYOUT, _axis_style, _horizontal_bar_x_range
from data.mock_data import COLORS

RISK_BANDS = [
    ("low", "Low", 0, 50, COLORS["accent_glow"]),
    ("medium", "Medium", 50, 72, "#7c6df0"),
    ("high", "High", 72, 88, COLORS["warning"]),
    ("critical", "Critical", 88, 101, COLORS["negative"]),
]

SCATTER_RISK_MID = 72.0
SCATTER_AMOUNT_MID = 22000.0

_MARGIN_PLOT = dict(l=16, r=20, t=24, b=24)
_MARGIN_FOOTER = dict(l=16, r=24, t=24, b=96)
_MARGIN_SCATTER = dict(l=20, r=24, t=28, b=108)


def _top_legend(**extra) -> dict:
    base = dict(
        orientation="h",
        yanchor="bottom",
        y=1.0,
        xanchor="right",
        x=1,
        font=dict(size=10, color=COLORS["text"]),
        bgcolor="rgba(0,0,0,0)",
    )
    base.update(extra)
    return base


def _bottom_legend(**extra) -> dict:
    base = dict(
        orientation="h",
        yanchor="top",
        y=-0.08,
        xanchor="center",
        x=0.5,
        font=dict(size=10, color=COLORS["text"]),
        bgcolor="rgba(0,0,0,0)",
    )
    base.update(extra)
    return base


def _bottom_note(
    text: str,
    *,
    x: float = 0,
    xanchor: str = "left",
    y: float = -0.24,
    yanchor: str = "top",
    color: str | None = None,
) -> dict:
    return dict(
        text=text,
        xref="paper",
        yref="paper",
        x=x,
        y=y,
        yanchor=yanchor,
        showarrow=False,
        font=dict(size=10, color=color or COLORS["text_muted"]),
        xanchor=xanchor,
    )


def _top_note(
    text: str,
    *,
    x: float = 0,
    xanchor: str = "left",
    color: str | None = None,
) -> dict:
    return dict(
        text=text,
        xref="paper",
        yref="paper",
        x=x,
        y=1.0,
        yanchor="bottom",
        showarrow=False,
        font=dict(size=10, color=color or COLORS["text_muted"]),
        xanchor=xanchor,
    )


def _analytics_layout(height: int, **extra) -> dict:
    base = {**CHART_LAYOUT, "height": height}
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            base[key] = {**base[key], **value}
        else:
            base[key] = value
    return base


def _risk_band(score: float) -> str:
    for _key, label, low, high, _color in RISK_BANDS:
        if low <= score < high:
            return label
    return "Critical"


def _quadrant_counts(df: pd.DataFrame) -> dict[str, int]:
    high_risk = df["risk_score"] >= SCATTER_RISK_MID
    high_value = df["amount"] >= SCATTER_AMOUNT_MID
    return {
        "Routine": int((~high_risk & ~high_value).sum()),
        "Cost Review": int((~high_risk & high_value).sum()),
        "Fraud Watch": int((high_risk & ~high_value).sum()),
        "Critical Priority": int((high_risk & high_value).sum()),
    }


def analytics_scatter_chart(df: pd.DataFrame, height: int = 900) -> go.Figure:
    """Claim amount vs risk score with risk-band colours, quadrant counts, and legend."""
    counts = _quadrant_counts(df)
    fig = go.Figure()

    for _key, label, low, high, color in RISK_BANDS:
        band_df = df[(df["risk_score"] >= low) & (df["risk_score"] < high)]
        if band_df.empty:
            continue
        hover = [
            (
                f"<b>{row.claim_id}</b><br>"
                f"Claimant: {row.claimant}<br>"
                f"Amount: £{row.amount:,.0f}<br>"
                f"Risk: {row.risk_score} ({_risk_band(row.risk_score)})<br>"
                f"Age: {row.days_open}d<br>"
                f"Type: {row.claim_type}<br>"
                f"Region: {row.region}<br>"
                f"Status: {row.status}"
            )
            for row in band_df.itertuples()
        ]
        fig.add_trace(
            go.Scatter(
                x=band_df["risk_score"],
                y=band_df["amount"],
                name=label,
                mode="markers",
                marker=dict(
                    size=band_df["amount"] / 1800 + 8,
                    color=color,
                    line=dict(width=1, color=COLORS["bg"]),
                    opacity=0.88,
                ),
                customdata=hover,
                hovertemplate="%{customdata}<extra></extra>",
            )
        )

    quadrant_labels = [
        (0.02, 0.98, "Routine", "left", "top"),
        (0.98, 0.98, "Cost Review", "right", "top"),
        (0.02, 0.02, "Fraud Watch", "left", "bottom"),
        (0.98, 0.02, "Critical Priority", "right", "bottom"),
    ]
    annotations = [
        dict(
            text=(
                f"<b>{title}</b>: {counts[title]} claims<br>"
                f"<span style='font-size:9px;color:#94a3b8'>"
                f"{'Low risk / low value' if title == 'Routine' else ''}"
                f"{'High value / low risk' if title == 'Cost Review' else ''}"
                f"{'High risk / low value' if title == 'Fraud Watch' else ''}"
                f"{'High risk / high value' if title == 'Critical Priority' else ''}"
                f"</span>"
            ),
            xref="x domain",
            yref="y domain",
            x=x,
            y=y,
            showarrow=False,
            font=dict(size=10, color=COLORS["text_muted"]),
            xanchor=anchor_x,
            yanchor=anchor_y,
            opacity=0.95,
        )
        for x, y, title, anchor_x, anchor_y in quadrant_labels
    ]

    fig.add_vline(
        x=SCATTER_RISK_MID,
        line_dash="dot",
        line_color="rgba(232, 237, 245, 0.22)",
        line_width=1,
    )
    fig.add_hline(
        y=SCATTER_AMOUNT_MID,
        line_dash="dot",
        line_color="rgba(232, 237, 245, 0.22)",
        line_width=1,
    )
    layout = _analytics_layout(
        height,
        annotations=annotations
        + [
            _bottom_note(
                "Bubble size = claim amount",
                x=0.5,
                xanchor="center",
                y=0.02,
                yanchor="bottom",
                color=COLORS["text_muted"],
            )
        ],
        margin=_MARGIN_SCATTER,
        showlegend=True,
        legend=_bottom_legend(y=-0.07),
    )
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            title=dict(text="Risk Score", font=dict(size=12, color=COLORS["text"])),
            title_standoff=12,
            automargin=True,
        )
    )
    fig.update_yaxes(
        **_axis_style(
            title=dict(text="Claim Amount (£)", font=dict(size=12, color=COLORS["text"])),
            tickprefix="£",
            tickformat=",.0f",
        )
    )
    return fig


def analytics_amount_distribution_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    """Claim amount bands — fraud flagged vs not flagged."""
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Not flagged",
            x=df["band"],
            y=df["not_flagged"],
            marker=dict(color="rgba(0, 170, 255, 0.65)", line=dict(width=0)),
            hovertemplate="%{x}<br>Not flagged: %{y:,}<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            name="Fraud flagged",
            x=df["band"],
            y=df["fraud_flagged"],
            marker=dict(color=COLORS["negative"], line=dict(width=0)),
            hovertemplate="%{x}<br>Fraud flagged: %{y:,}<extra></extra>",
        )
    )
    layout = _analytics_layout(
        height,
        barmode="stack",
        showlegend=True,
        legend=_top_legend(),
        margin=dict(l=16, r=16, t=36, b=60),
    )
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(tickangle=-25))
    fig.update_yaxes(**_axis_style(showticklabels=False))
    return fig


def severity_by_claim_type_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    """Box plot — claim severity distribution by claim type."""
    claim_types = ["Collision", "Theft", "Glass", "Liability", "Comprehensive"]
    colors = [COLORS["accent_glow"], COLORS["negative"], "#7c6df0", COLORS["warning"], COLORS["accent"]]
    fig = go.Figure()
    for i, claim_type in enumerate(claim_types):
        subset = df[df["claim_type"] == claim_type]["amount"]
        if subset.empty:
            continue
        fig.add_trace(
            go.Box(
                y=subset,
                name=claim_type,
                marker=dict(color=colors[i % len(colors)], size=4),
                line=dict(color=colors[i % len(colors)]),
                fillcolor="rgba(0, 170, 255, 0.12)" if i == 0 else "rgba(239, 68, 68, 0.08)",
                boxmean="sd",
                hovertemplate=f"{claim_type}<br>£%{{y:,.0f}}<extra></extra>",
            )
        )

    theft_max = int(df.loc[df["claim_type"] == "Theft", "amount"].max()) if "Theft" in df["claim_type"].values else 0
    liability = df.loc[df["claim_type"] == "Liability", "amount"]
    liability_spread = int(liability.quantile(0.75) - liability.quantile(0.25)) if not liability.empty else 0

    annotations = [
        _bottom_note(f"Theft highest outlier: <b>£{theft_max:,}</b>", y=-0.08, color=COLORS["text"]),
        _bottom_note(
            f"Liability widest spread: <b>£{liability_spread:,}</b> IQR",
            x=1,
            xanchor="right",
            y=-0.08,
        ),
    ]
    fig.update_layout(
        **_analytics_layout(
            height,
            margin=dict(l=16, r=20, t=28, b=56),
            showlegend=False,
            annotations=annotations,
        )
    )
    fig.update_yaxes(
        **_axis_style(
            title=dict(text="Claim Amount (£)", font=dict(size=12, color=COLORS["text"])),
            tickprefix="£",
            tickformat=",.0f",
        )
    )
    fig.update_xaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def open_claims_age_risk_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    """Stacked bar — open claims by age and risk band."""
    risk_bands = [
        ("low", "Low", "rgba(34, 197, 94, 0.75)"),
        ("medium", "Medium", "rgba(0, 170, 255, 0.7)"),
        ("high", "High", COLORS["warning"]),
        ("critical", "Critical", COLORS["negative"]),
    ]
    aged = df[df["age_band"].isin(["31–60 days", "60+ days"])]
    action_required = int(aged["critical"].sum() + aged["high"].sum())

    fig = go.Figure()
    for col, label, color in risk_bands:
        fig.add_trace(
            go.Bar(
                name=label,
                x=df["age_band"],
                y=df[col],
                marker=dict(color=color, line=dict(width=0)),
                hovertemplate=f"{label}<br>%{{x}}: %{{y:,}}<extra></extra>",
            )
        )

    fig.add_vrect(
        x0="31–60 days",
        x1="60+ days",
        fillcolor="rgba(239, 68, 68, 0.06)",
        line_width=0,
        layer="below",
    )

    layout = _analytics_layout(
        height,
        barmode="stack",
        showlegend=True,
        legend=_top_legend(),
        margin=dict(l=16, r=16, t=40, b=72),
        annotations=[
            _bottom_note(
                (
                    f"<span style='color:#ef4444;font-weight:700'>Action required:</span> "
                    f"<b>{action_required}</b> critical/high-risk claims older than 30 days"
                ),
                y=-0.12,
                color=COLORS["text"],
            )
        ],
    )
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style())
    fig.update_yaxes(**_axis_style(showticklabels=False))
    return fig


def accident_heatmap_chart(
    df: pd.DataFrame,
    *,
    metric: str = "Claim volume",
    height: int = 260,
) -> go.Figure:
    """Accident heatmap — day of week vs time of day."""
    metric_col = {
        "Claim volume": "volume",
        "Avg severity": "avg_severity",
        "Fraud-flagged accidents": "fraud_flagged",
    }.get(metric, "volume")

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    periods = ["Morning", "Midday", "Afternoon", "Evening", "Night"]
    pivot = df.pivot(index="day", columns="period", values=metric_col).reindex(days)[periods]
    text = pivot.values.astype(int).astype(str)
    hover_label = metric.lower()

    fig = go.Figure(
        go.Heatmap(
            z=pivot.values,
            x=periods,
            y=days,
            colorscale=[
                [0, "rgba(26, 34, 48, 0.9)"],
                [0.25, "rgba(0, 100, 180, 0.7)"],
                [0.5, "rgba(0, 170, 255, 0.8)"],
                [0.75, "rgba(245, 158, 11, 0.85)"],
                [1, "rgba(239, 68, 68, 0.95)"],
            ],
            text=text,
            texttemplate="%{text}",
            textfont=dict(size=11, color=COLORS["text"]),
            hovertemplate=f"%{{y}} · %{{x}}<br>{hover_label}: %{{z}}<extra></extra>",
            showscale=False,
        )
    )
    fig.update_layout(
        **_analytics_layout(
            height,
            margin=dict(l=16, r=16, t=24, b=72),
            annotations=[
                _bottom_note(
                    "Peak windows: <b>Monday morning</b> and <b>Friday evening</b>",
                    y=-0.18,
                    color=COLORS["text"],
                )
            ],
        )
    )
    fig.update_xaxes(**_axis_style(side="top"))
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def fraud_signal_contribution_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    """Horizontal bar — fraud signal exposure with flagged count and confirmed rate."""
    plot_df = df.sort_values("exposure", ascending=True).reset_index(drop=True)
    labels = [
        f"{row.flagged_claims} flagged · {row.confirmed_rate:.0f}% confirmed · £{row.exposure / 1000:,.0f}k"
        for row in plot_df.itertuples()
    ]
    fig = go.Figure(
        go.Bar(
            y=plot_df["signal"],
            x=plot_df["exposure"],
            orientation="h",
            marker=dict(
                color=[
                    COLORS["negative"] if rate >= 18 else COLORS["warning"] if rate >= 14 else COLORS["accent"]
                    for rate in plot_df["confirmed_rate"]
                ],
                line=dict(width=0),
            ),
            text=labels,
            textposition="outside",
            textfont=dict(color=COLORS["text"], size=9),
            hovertemplate=(
                "%{y}<br>Exposure: £%{x:,.0f}<br>"
                "%{customdata[0]} flagged · %{customdata[1]:.0f}% confirmed<extra></extra>"
            ),
            customdata=plot_df[["flagged_claims", "confirmed_rate"]].values,
        )
    )
    layout = _analytics_layout(height, margin=dict(l=16, r=52, t=24, b=20))
    fig.update_layout(**layout)
    fig.update_xaxes(
        **_axis_style(
            showticklabels=False,
            range=_horizontal_bar_x_range(float(plot_df["exposure"].max()), padding_ratio=0.78),
        )
    )
    fig.update_yaxes(**_axis_style(tickfont=dict(size=11, color=COLORS["text"])))
    return fig


def risk_by_segment_chart(df: pd.DataFrame, height: int = 260) -> go.Figure:
    """Bubble chart — volume vs average risk by segment."""
    max_exposure = float(df["exposure"].max())
    sizes = (df["exposure"] / max_exposure * 36 + 12).tolist()
    colors = [
        COLORS["negative"] if rate >= 18 else COLORS["warning"] if rate >= 12 else COLORS["accent_glow"]
        for rate in df["fraud_rate"]
    ]
    hover = [
        (
            f"<b>{row.segment}</b><br>"
            f"Volume: {row.volume:,}<br>"
            f"Avg risk: {row.avg_risk}<br>"
            f"Exposure: £{row.exposure:,.0f}<br>"
            f"Fraud rate: {row.fraud_rate:.1f}%"
        )
        for row in df.itertuples()
    ]
    fig = go.Figure(
        go.Scatter(
            x=df["volume"],
            y=df["avg_risk"],
            mode="markers+text",
            text=df["segment"],
            textposition="top center",
            textfont=dict(size=9, color=COLORS["text_muted"]),
            marker=dict(
                size=sizes,
                color=colors,
                line=dict(width=1, color=COLORS["bg"]),
                opacity=0.82,
            ),
            customdata=hover,
            hovertemplate="%{customdata}<extra></extra>",
        )
    )
    fig.update_layout(
        **_analytics_layout(
            height,
            margin=dict(l=16, r=20, t=24, b=72),
            annotations=[
                _bottom_note("Bubble size = exposure · Colour = fraud flag rate", y=-0.18)
            ],
        )
    )
    fig.update_xaxes(
        **_axis_style(title=dict(text="Claim Volume", font=dict(size=12, color=COLORS["text"])))
    )
    fig.update_yaxes(
        **_axis_style(title=dict(text="Average Risk Score", font=dict(size=12, color=COLORS["text"])))
    )
    return fig


def analytics_trend_chart(df: pd.DataFrame, height: int = 280) -> go.Figure:
    """Decomposed trend — volume, severity, fraud risk, open-case risk indexes."""
    fig = go.Figure()
    series = [
        ("volume_index", "Volume Index", COLORS["accent_glow"], "solid"),
        ("severity_index", "Severity Index", COLORS["warning"], "solid"),
        ("fraud_risk_index", "Fraud Risk Index", COLORS["negative"], "dash"),
        ("open_case_risk_index", "Open-Case Risk Index", "#7c6df0", "dot"),
    ]
    annotations = []
    for i, (col, name, color, dash) in enumerate(series):
        last_val = float(df[col].iloc[-1])
        fig.add_trace(
            go.Scatter(
                x=df["date"],
                y=df[col],
                name=name,
                mode="lines",
                line=dict(color=color, width=2, dash=dash),
                hovertemplate=f"{name}: %{{y:.1f}}<extra></extra>",
            )
        )
        annotations.append(
            dict(
                text=f"<b>{last_val:.0f}</b>",
                x=df["date"].iloc[-1],
                y=last_val,
                showarrow=False,
                xanchor="left",
                xshift=8,
                yshift=i * -14,
                font=dict(size=10, color=color),
            )
        )

    layout = _analytics_layout(
        height,
        showlegend=True,
        legend=_top_legend(),
        margin=dict(l=16, r=64, t=36, b=28),
        annotations=annotations,
    )
    fig.update_layout(**layout)
    fig.update_xaxes(**_axis_style(tickformat="%d %b", nticks=6))
    fig.update_yaxes(
        **_axis_style(
            title=dict(text="Index (baseline = 100)", font=dict(size=12, color=COLORS["text"])),
            range=[94, 122],
        )
    )
    return fig
