"""Mock data for the Claims Analytics page."""

from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from data.mock_data import COLORS, RNG, _date_range, _weekly_range

ANALYTICS_SEGMENTS = ["Region", "Claim Type", "Vehicle Make", "Product Scheme", "Handler", "Accident Type"]


def get_analytics_kpis() -> list[dict]:
    return [
        {
            "label": "Total Claim Exposure",
            "value": "£18.7M",
            "description": "Total value of open and recently closed claims",
            "accent": COLORS["accent_glow"],
        },
        {
            "label": "Avg Claim Severity",
            "value": "£7,920",
            "description": "Average claim amount across the book",
            "accent": "#7c6df0",
        },
        {
            "label": "High-Risk Open Cases",
            "value": "42",
            "description": "Open claims above the risk threshold",
            "accent": COLORS["negative"],
        },
        {
            "label": "Fraud-Flagged Exposure",
            "value": "£2.4M",
            "description": "Total value attached to fraud-flagged claims",
            "accent": COLORS["warning"],
        },
        {
            "label": "Open Claims >30 Days",
            "value": "742",
            "description": "Aged open cases creating operational risk",
            "accent": "#f97316",
        },
    ]


def get_analytics_scatter() -> pd.DataFrame:
    """Claim amount vs risk score — hero scatterplot."""
    n = 95
    regions = ["London", "South East", "Midlands", "North West", "Scotland", "Wales"]
    claim_types = ["Collision", "Theft", "Glass", "Liability", "Comprehensive"]
    statuses = ["Open", "Under Review", "Awaiting Docs", "Escalated"]
    first_names = ["Alex", "Jordan", "Sam", "Taylor", "Morgan", "Casey", "Jamie", "Riley"]
    last_names = ["Smith", "Jones", "Patel", "Williams", "Brown", "Taylor", "Davies", "Wilson"]

    flagged = RNG.choice([True, False], n, p=[0.22, 0.78])
    risk = np.where(flagged, RNG.integers(72, 98, n), RNG.integers(12, 68, n))
    amount = np.where(
        flagged,
        RNG.integers(18000, 58000, n),
        RNG.integers(600, 28000, n),
    )
    # Ensure a cluster of critical high-risk / high-value open cases
    critical_n = 12
    risk[:critical_n] = RNG.integers(88, 98, critical_n)
    amount[:critical_n] = RNG.integers(32000, 58000, critical_n)
    flagged[:critical_n] = True

    return pd.DataFrame(
        {
            "claim_id": [f"VC-{10400 + i}" for i in range(n)],
            "claimant": [f"{RNG.choice(first_names)} {RNG.choice(last_names)}" for _ in range(n)],
            "risk_score": risk,
            "amount": amount,
            "days_open": RNG.integers(4, 72, n),
            "claim_type": RNG.choice(claim_types, n, p=[0.38, 0.18, 0.1, 0.18, 0.16]),
            "region": RNG.choice(regions, n),
            "status": RNG.choice(statuses, n, p=[0.4, 0.3, 0.18, 0.12]),
            "fraud_flag": flagged,
        }
    )


def get_highest_risk_open_cases() -> pd.DataFrame:
    """Priority open cases for the analytics workbench."""
    regions = ["London", "Birmingham", "Manchester", "Leeds", "Glasgow", "Bristol"]
    claim_types = ["Collision", "Theft", "Liability", "Comprehensive", "Glass"]
    signal_sets = [
        "Velocity, Provider",
        "Duplicate, Identity",
        "Billing, Provider",
        "Geography, Identity",
        "High Amount, Velocity",
        "Provider, Billing",
        "Duplicate, Billing",
        "Identity, Geography",
    ]
    statuses = ["Under Review", "Awaiting Docs", "Open", "Escalated", "Pending SIU"]
    handlers = [
        "Sarah Mitchell",
        "James O'Brien",
        "Priya Sharma",
        "Tom Hughes",
        "Emma Clarke",
        "David Okonkwo",
    ]
    actions = [
        "Escalate to SIU",
        "Request evidence",
        "Senior review",
        "Provider audit",
        "Fast-track settlement",
        "Claimant interview",
        "Hold pending evidence",
    ]
    sla_states = ["At Risk", "Breach", "On Track"]
    first_names = ["Alex", "Jordan", "Sam", "Taylor", "Morgan", "Casey"]
    last_names = ["Smith", "Jones", "Patel", "Williams", "Brown", "Davies"]

    rows = [
        ("VC-10431", 42, "London", "Collision", 48200, 94, "Velocity, Provider", "Under Review", "Escalate to SIU"),
        ("VC-10388", 31, "Birmingham", "Theft", 36900, 91, "Duplicate, Identity", "Awaiting Docs", "Request evidence"),
        ("VC-10219", 65, "Manchester", "Liability", 52400, 88, "Billing, Provider", "Open", "Senior review"),
        ("VC-10402", 28, "London", "Collision", 41500, 87, "High Amount, Velocity", "Escalated", "Escalate to SIU"),
        ("VC-10371", 38, "Leeds", "Theft", 33800, 86, "Geography, Identity", "Under Review", "Provider audit"),
        ("VC-10355", 52, "Glasgow", "Comprehensive", 29800, 85, "Provider, Billing", "Open", "Senior review"),
        ("VC-10312", 44, "Bristol", "Collision", 45600, 84, "Velocity, Provider", "Pending SIU", "Escalate to SIU"),
        ("VC-10298", 36, "Manchester", "Liability", 38200, 83, "Duplicate, Billing", "Awaiting Docs", "Request evidence"),
        ("VC-10274", 58, "Birmingham", "Theft", 44100, 82, "Identity, Geography", "Under Review", "Claimant interview"),
        ("VC-10241", 47, "London", "Collision", 51200, 81, "High Amount, Velocity", "Open", "Senior review"),
    ]
    end = datetime(2024, 5, 25)
    records = []
    for claim_id, age, region, claim_type, amount, risk, signals, status, action in rows:
        records.append(
            {
                "claim_id": claim_id,
                "date_opened": end - timedelta(days=age),
                "age_days": age,
                "claimant": f"{RNG.choice(first_names)} {RNG.choice(last_names)}",
                "region": region,
                "claim_type": claim_type,
                "amount": amount,
                "risk_score": risk,
                "fraud_signals": signals,
                "status": status,
                "handler": RNG.choice(handlers),
                "sla_status": RNG.choice(sla_states, p=[0.45, 0.35, 0.2]),
                "recommended_action": action,
            }
        )
    return pd.DataFrame(records)


def get_analytics_amount_distribution() -> pd.DataFrame:
    """Claim amount bands split by fraud flag."""
    return pd.DataFrame(
        {
            "band": ["£0–£2.5k", "£2.5k–£5k", "£5k–£10k", "£10k–£25k", "£25k–£50k", "£50k+"],
            "not_flagged": [2140, 1680, 1420, 980, 420, 86],
            "fraud_flagged": [48, 62, 94, 186, 248, 142],
        }
    )


def get_severity_by_claim_type() -> pd.DataFrame:
    """Raw claim amounts for box-plot severity analysis."""
    claim_types = ["Collision", "Theft", "Glass", "Liability", "Comprehensive"]
    medians = [12400, 18600, 2800, 22400, 9800]
    rows = []
    for claim_type, median in zip(claim_types, medians):
        n = 40
        amounts = RNG.lognormal(np.log(median), 0.55, n).astype(int)
        if claim_type == "Theft":
            amounts = np.clip(amounts, 4000, 62000)
        elif claim_type == "Glass":
            amounts = np.clip(amounts, 400, 12000)
        else:
            amounts = np.clip(amounts, 800, 58000)
        for amount in amounts:
            rows.append({"claim_type": claim_type, "amount": int(amount)})
    return pd.DataFrame(rows)


def get_open_claims_age_risk() -> pd.DataFrame:
    """Open claims by age band and risk band — stacked bar."""
    return pd.DataFrame(
        {
            "age_band": ["0–7 days", "8–14 days", "15–30 days", "31–60 days", "60+ days"],
            "low": [420, 380, 310, 148, 62],
            "medium": [186, 164, 142, 98, 44],
            "high": [48, 42, 58, 72, 38],
            "critical": [8, 12, 18, 23, 14],
        }
    )


def get_accident_heatmap() -> pd.DataFrame:
    """Accident claim volume by day of week and time of day."""
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    periods = ["Morning", "Midday", "Afternoon", "Evening", "Night"]
    base = {
        ("Friday", "Evening"): 92,
        ("Monday", "Morning"): 88,
        ("Thursday", "Evening"): 76,
        ("Saturday", "Afternoon"): 68,
        ("Wednesday", "Midday"): 54,
        ("Sunday", "Night"): 28,
    }
    rows = []
    for day in days:
        for period in periods:
            volume = base.get((day, period), int(RNG.integers(32, 58)))
            severity = int(RNG.integers(6800, 14200) + volume * 42)
            fraud_flagged = int(max(4, volume * RNG.uniform(0.08, 0.22)))
            rows.append(
                {
                    "day": day,
                    "period": period,
                    "volume": volume,
                    "avg_severity": severity,
                    "fraud_flagged": fraud_flagged,
                }
            )
    return pd.DataFrame(rows)


def get_fraud_signal_contribution() -> pd.DataFrame:
    """Fraud signal performance — flagged claims, exposure, confirmed rate."""
    return pd.DataFrame(
        {
            "signal": [
                "Provider Anomaly",
                "Velocity Check",
                "Duplicate Claim",
                "Billing Pattern",
                "Identity Mismatch",
                "Geography Mismatch",
                "High Claim Amount",
                "Repeat Claimant",
            ],
            "flagged_claims": [36, 48, 27, 22, 18, 19, 24, 14],
            "exposure": [410_000, 620_000, 290_000, 240_000, 180_000, 180_000, 320_000, 140_000],
            "confirmed_rate": [22.0, 18.0, 16.0, 14.0, 12.0, 11.0, 15.0, 19.0],
        }
    )


def get_risk_by_segment(segment: str = "Region") -> pd.DataFrame:
    """Segment risk bubble chart data."""
    datasets = {
        "Region": [
            ("London", 2846, 74, 2_840_000, 18.2),
            ("South East", 2412, 62, 1_920_000, 12.4),
            ("Midlands", 1988, 68, 1_540_000, 16.8),
            ("North West", 1642, 71, 1_380_000, 19.6),
            ("Scotland", 954, 58, 680_000, 9.2),
            ("Wales", 682, 55, 420_000, 8.4),
        ],
        "Claim Type": [
            ("Collision", 4182, 64, 4_820_000, 11.2),
            ("Theft", 942, 78, 1_640_000, 24.6),
            ("Glass", 1864, 38, 420_000, 4.2),
            ("Liability", 1648, 66, 2_180_000, 14.8),
            ("Comprehensive", 1286, 52, 1_120_000, 9.6),
        ],
        "Vehicle Make": [
            ("Ford", 1842, 58, 1_240_000, 10.4),
            ("Vauxhall", 1624, 56, 1_080_000, 9.8),
            ("BMW", 486, 62, 980_000, 12.2),
            ("Tesla", 124, 54, 840_000, 8.6),
            ("Mercedes", 312, 68, 920_000, 15.4),
            ("Volkswagen", 548, 60, 640_000, 11.0),
        ],
        "Product Scheme": [
            ("Motor Fleet", 1240, 66, 2_140_000, 14.2),
            ("Commercial Vehicle", 860, 72, 1_820_000, 18.6),
            ("Private Motor", 3842, 58, 3_420_000, 10.8),
            ("Lease & Hire", 428, 64, 780_000, 13.4),
        ],
        "Handler": [
            ("Sarah Mitchell", 428, 71, 1_120_000, 16.2),
            ("James O'Brien", 386, 68, 980_000, 14.8),
            ("Priya Sharma", 362, 74, 1_040_000, 18.4),
            ("Tom Hughes", 318, 62, 820_000, 12.6),
            ("Emma Clarke", 294, 66, 760_000, 15.0),
        ],
        "Accident Type": [
            ("Rear-end", 1240, 58, 1_420_000, 8.4),
            ("Parking impact", 860, 48, 620_000, 5.2),
            ("Theft-related", 420, 82, 980_000, 26.8),
            ("Weather-related", 380, 54, 540_000, 9.6),
            ("Third-party liability", 640, 70, 1_180_000, 16.4),
            ("Glass damage", 1864, 36, 420_000, 3.8),
        ],
    }
    rows = datasets.get(segment, datasets["Region"])
    return pd.DataFrame(
        rows,
        columns=["segment", "volume", "avg_risk", "exposure", "fraud_rate"],
    )


def get_analytics_trend() -> pd.DataFrame:
    """Decomposed trend — volume, severity, fraud risk, open-case risk indexes."""
    dates = _date_range(24)
    volume_idx = 100 + RNG.integers(-4, 6, len(dates)).cumsum() * 0.3
    severity_idx = 100 + np.arange(len(dates)) * 0.55 + RNG.normal(0, 1.2, len(dates))
    fraud_idx = 100 + np.arange(len(dates)) * 0.72 + RNG.normal(0, 1.8, len(dates))
    open_risk_idx = 100 + np.arange(len(dates)) * 0.48 + RNG.normal(0, 1.4, len(dates))
    return pd.DataFrame(
        {
            "date": dates,
            "volume_index": np.round(volume_idx, 1),
            "severity_index": np.round(severity_idx, 1),
            "fraud_risk_index": np.round(fraud_idx, 1),
            "open_case_risk_index": np.round(open_risk_idx, 1),
        }
    )


def get_analytics_insights() -> list[dict]:
    return [
        {
            "severity": "critical",
            "title": "High-risk open cases up 18%",
            "detail": "vs prior 30 days — 42 cases now above threshold",
        },
        {
            "severity": "warning",
            "title": "Theft claims in Birmingham highest fraud rate",
            "detail": "24.6% flag rate · £1.6M exposure",
        },
        {
            "severity": "warning",
            "title": "Collision claims drive 42% of total exposure",
            "detail": "£4.8M across 4,182 claims",
        },
        {
            "severity": "caution",
            "title": "23 critical-risk claims older than 30 days",
            "detail": "Aged cases in 31–60 day band need senior review",
        },
        {
            "severity": "caution",
            "title": "Provider anomaly highest confirmed fraud yield",
            "detail": "22% confirmed rate · £410k exposure",
        },
    ]
