"""Dark-theme styling for Streamlit data tables."""

from __future__ import annotations

import pandas as pd

from data.mock_data import COLORS

_CELL_STYLE = {
    "background-color": COLORS["card"],
    "color": COLORS["text"],
}

_DISPLAY_COLUMNS = {
    "claim_id": "Claim ID",
    "claim_date": "Date",
    "claimant": "Claimant",
    "region": "Region",
    "claim_type": "Type",
    "amount": "Amount (£)",
    "age_days": "Age",
    "status": "Status",
    "assigned_handler": "Handler",
    "sla_status": "SLA",
    "fraud_flag": "Fraud",
}

_FRAUD_DISPLAY_COLUMNS = {
    "claim_id": "Claim ID",
    "claim_date": "Date",
    "claimant": "Claimant",
    "region": "Region",
    "claim_type": "Type",
    "amount": "Amount (£)",
    "risk_score": "Risk Score",
    "triggered_signals": "Signals",
    "investigation_status": "Status",
    "investigator": "Investigator",
    "sla_status": "SLA",
    "recommended_action": "Action",
}

_DRIVER_DISPLAY_COLUMNS = {
    "signal": "Signal",
    "flagged_claims": "Flagged Claims",
    "exposure": "Exposure (£)",
    "change": "Change",
}


def _apply_sla_style(styled, column: str = "SLA"):
    if column in styled.data.columns:
        return styled.map(
            lambda v: (
                f"color: {COLORS['negative']}; font-weight: 600"
                if v == "Breach"
                else (
                    f"color: {COLORS['warning']}; font-weight: 600"
                    if v == "At Risk"
                    else f"color: {COLORS['positive']}"
                )
            ),
            subset=[column],
        )
    return styled


def style_fraud_drivers_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    display = df.rename(columns=_DRIVER_DISPLAY_COLUMNS)
    styled = display.style.set_properties(**_CELL_STYLE).format(
        {
            "Flagged Claims": "{:,}",
            "Exposure (£)": "£{:,.0f}",
        }
    )
    if "Change" in display.columns:
        styled = styled.map(
            lambda v: (
                f"color: {COLORS['positive']}; font-weight: 600"
                if str(v).startswith("+")
                else f"color: {COLORS['negative']}; font-weight: 600"
            ),
            subset=["Change"],
        )
    return styled


def style_fraud_claims_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    display = df.copy()
    if "claim_date" in display.columns:
        display["claim_date"] = pd.to_datetime(display["claim_date"]).dt.strftime("%d %b %Y")

    rename = {k: v for k, v in _FRAUD_DISPLAY_COLUMNS.items() if k in display.columns}
    display = display.rename(columns=rename)
    column_order = [v for k, v in _FRAUD_DISPLAY_COLUMNS.items() if k in df.columns]
    display = display[[c for c in column_order if c in display.columns]]

    formats = {}
    if "Amount (£)" in display.columns:
        formats["Amount (£)"] = "£{:,.0f}"
    if "Risk Score" in display.columns:
        formats["Risk Score"] = "{:.0f}"

    styled = display.style.set_properties(**_CELL_STYLE).format(formats)
    return _apply_sla_style(styled)


def style_claims_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    display = df.copy()
    if "claim_date" in display.columns:
        display["claim_date"] = pd.to_datetime(display["claim_date"]).dt.strftime("%d %b %Y")

    rename = {k: v for k, v in _DISPLAY_COLUMNS.items() if k in display.columns}
    display = display.rename(columns=rename)

    column_order = [v for k, v in _DISPLAY_COLUMNS.items() if k in df.columns]
    display = display[[c for c in column_order if c in display.columns]]

    formats = {}
    if "Amount (£)" in display.columns:
        formats["Amount (£)"] = "£{:,.0f}"
    if "Age" in display.columns:
        formats["Age"] = "{:,.0f}d"

    styled = display.style.set_properties(**_CELL_STYLE).format(formats)

    if "Fraud" in display.columns:
        styled = styled.map(
            lambda v: f"color: {COLORS['negative']}; font-weight: 600"
            if v is True
            else f"color: {COLORS['text_muted']}",
            subset=["Fraud"],
        )

    if "SLA" in display.columns:
        styled = _apply_sla_style(styled)

    return styled


_HOTSPOT_DISPLAY_COLUMNS = {
    "rank": "Rank",
    "area": "Area",
    "combined_risk": "Risk",
    "claims": "Claims",
    "accident_risk": "Accident",
    "fraud_flags": "Fraud Flags",
    "exposure": "Exposure (£)",
    "trend": "Trend",
    "status": "Status",
}


_ANALYTICS_RISK_COLUMNS = {
    "claim_id": "Claim ID",
    "age_days": "Age",
    "claimant": "Claimant",
    "region": "Region",
    "claim_type": "Type",
    "amount": "Amount (£)",
    "risk_score": "Risk",
    "fraud_signals": "Signals",
    "sla_status": "SLA",
    "recommended_action": "Action",
}


def style_analytics_risk_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    display = df.copy()
    if "date_opened" in display.columns:
        display["date_opened"] = pd.to_datetime(display["date_opened"]).dt.strftime("%d %b %Y")

    rename = {k: v for k, v in _ANALYTICS_RISK_COLUMNS.items() if k in display.columns}
    display = display.rename(columns=rename)
    column_order = [v for k, v in _ANALYTICS_RISK_COLUMNS.items() if k in df.columns]
    display = display[[c for c in column_order if c in display.columns]]

    formats = {}
    if "Amount (£)" in display.columns:
        formats["Amount (£)"] = "£{:,.0f}"
    if "Risk" in display.columns:
        formats["Risk"] = "{:.0f}"
    if "Age" in display.columns:
        formats["Age"] = "{:,.0f}d"

    styled = display.style.set_properties(**_CELL_STYLE).format(formats)

    if "Risk" in display.columns:
        styled = styled.map(
            lambda v: (
                f"color: {COLORS['negative']}; font-weight: 600"
                if float(v) >= 88
                else (
                    f"color: {COLORS['warning']}; font-weight: 600"
                    if float(v) >= 80
                    else f"color: {COLORS['accent_glow']}"
                )
            ),
            subset=["Risk"],
        )

    if "SLA" in display.columns:
        styled = _apply_sla_style(styled)

    return styled


def style_hotspots_table(df: pd.DataFrame) -> pd.io.formats.style.Styler:
    display = df.rename(columns=_HOTSPOT_DISPLAY_COLUMNS)
    styled = display.style.set_properties(**_CELL_STYLE).format(
        {
            "Claims": "{:,}",
            "Exposure (£)": "£{:,.0f}",
            "Risk": "{:.0f}",
            "Accident": "{:.0f}",
            "Fraud Flags": "{:.0f}",
        }
    )
    if "Trend" in display.columns:
        styled = styled.map(
            lambda v: (
                f"color: {COLORS['positive']}; font-weight: 600"
                if str(v).startswith("+")
                else f"color: {COLORS['negative']}; font-weight: 600"
            ),
            subset=["Trend"],
        )
    if "Risk" in display.columns:
        styled = styled.map(
            lambda v: (
                f"color: {COLORS['negative']}; font-weight: 600"
                if float(v) >= 80
                else (
                    f"color: {COLORS['warning']}; font-weight: 600"
                    if float(v) >= 65
                    else f"color: {COLORS['accent_glow']}"
                )
            ),
            subset=["Risk"],
        )
    if "Status" in display.columns:
        status_colors = {
            "Critical": COLORS["negative"],
            "Rising": COLORS["warning"],
            "New": COLORS["accent_glow"],
            "Stable": COLORS["text_muted"],
        }
        styled = styled.map(
            lambda v: f"color: {status_colors.get(v, COLORS['text'])}; font-weight: 600",
            subset=["Status"],
        )
    return styled
