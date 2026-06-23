"""Mock dataset for IMBA Dynamics insurance claims dashboard."""

from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

# Reproducible demo data
RNG = np.random.default_rng(42)

COLORS = {
    "bg": "#121722",
    "card": "#1a2230",
    "card_border": "#2a3548",
    "card_grad_start": "#222d3f",
    "card_grad_end": "#161e2c",
    "accent": "#00aaff",
    "accent_glow": "#00d4ff",
    "text": "#e8edf5",
    "text_muted": "#e8edf5",
    "positive": "#22c55e",
    "negative": "#ef4444",
    "warning": "#f59e0b",
    "on_track": "#00aaff",
    "at_risk": "#fbbf24",
    "delayed": "#f97316",
}


def _date_range(days: int = 36) -> pd.DatetimeIndex:
    end = datetime(2024, 5, 25)
    start = end - timedelta(days=days - 1)
    return pd.date_range(start=start, end=end, freq="D")


def get_kpi_metrics() -> list[dict]:
    return [
        {
            "label": "Claims Received",
            "value": "12,842",
            "delta": "+8.5%",
            "delta_positive": True,
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Open Claims",
            "value": "4,158",
            "delta": "+11.3%",
            "delta_positive": True,
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Closed Claims",
            "value": "8,684",
            "delta": "+7.2%",
            "delta_positive": True,
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Closure Rate",
            "value": "67.6%",
            "delta": "+4.6 pp",
            "delta_positive": True,
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Avg Cycle Time",
            "value": "14.2",
            "delta": "-1.8 days",
            "delta_positive": True,
            "context": "Last 30 Days",
            "footer": "Days · change vs prior 30 days",
        },
        {
            "label": "Fraud Risk Score",
            "value": "28",
            "delta": "-6 pts",
            "delta_positive": True,
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
    ]


LOB_ORDER = ["Motor", "Property", "Liability", "Fraud", "Other"]

LOB_COLORS = {
    "Motor": "#00d4ff",
    "Property": "#3b82f6",
    "Liability": "#8b5cf6",
    "Fraud": "#f59e0b",
    "Other": "#22c55e",
}


def get_claims_volume() -> pd.DataFrame:
    dates = _date_range(36)
    base = RNG.integers(280, 420, size=len(dates))
    weekday_boost = np.array([30 if d.weekday() < 5 else -40 for d in dates])
    volume = np.clip(base + weekday_boost + RNG.integers(-25, 25, size=len(dates)), 180, 520)
    claims_closed = np.clip(
        (volume * RNG.uniform(0.58, 0.74, size=len(dates)) + RNG.integers(-18, 18, size=len(dates))).astype(int),
        120,
        380,
    )

    lob_weights = (
        get_lob_claims().set_index("lob").reindex(LOB_ORDER)["claims"]
        / get_lob_claims()["claims"].sum()
    )
    lob_matrix = np.zeros((len(dates), len(LOB_ORDER)), dtype=int)
    for i, total in enumerate(volume):
        jittered = lob_weights.values * RNG.uniform(0.88, 1.12, len(LOB_ORDER))
        jittered = jittered / jittered.sum()
        parts = np.floor(jittered * total).astype(int)
        parts[-1] = int(total) - parts[:-1].sum()
        lob_matrix[i] = parts

    df = pd.DataFrame({"date": dates, "volume": volume, "claims_closed": claims_closed})
    for j, lob in enumerate(LOB_ORDER):
        df[lob] = lob_matrix[:, j]
    return df


def get_workflow_efficiency() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "status": ["On Track", "At Risk", "Delayed"],
            "pct": [87, 10, 3],
            "color": [COLORS["on_track"], COLORS["at_risk"], COLORS["delayed"]],
        }
    )


def get_lob_claims() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "lob": LOB_ORDER,
            "claims": [5282, 3412, 2640, 1126, 382],
            "total_value": [42_800_000, 40_900_000, 47_500_000, 24_800_000, 2_300_000],
            "color": [LOB_COLORS[lob] for lob in LOB_ORDER],
        }
    )


def get_claims_kpi_metrics() -> list[dict]:
    return [
        {
            "label": "Claims Received",
            "value": "12,842",
            "delta": "+8.5%",
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Open Claims",
            "value": "4,158",
            "delta": "+11.3%",
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Closed Claims",
            "value": "8,684",
            "delta": "+7.2%",
            "context": "Last 30 Days",
            "footer": "Change vs prior 30 days",
        },
        {
            "label": "Total Claimed Value",
            "value": "£24.8M",
            "delta": "+6.2%",
            "context": "Last 30 Days",
            "footer": "Reserved & incurred exposure",
        },
        {
            "label": "Avg Claim Amount",
            "value": "£8,420",
            "delta": "+2.1%",
            "context": "Last 30 Days",
            "footer": "Mean across all open claims",
        },
        {
            "label": "SLA At Risk",
            "value": "742",
            "delta": "+18",
            "context": "Open Claims",
            "footer": "Claims approaching or breaching SLA",
        },
    ]


def get_open_claims_aging() -> pd.DataFrame:
    buckets = ["0–7 days", "8–14 days", "15–30 days", "31–60 days", "60+ days"]
    counts = [1240, 892, 638, 412, 278]
    colors = [
        COLORS["positive"],
        COLORS["accent"],
        COLORS["warning"],
        "#f97316",
        COLORS["negative"],
    ]
    return pd.DataFrame({"bucket": buckets, "claims": counts, "color": colors})


def get_claims_by_status() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "status": [
                "New",
                "Open",
                "Under Review",
                "Awaiting Documents",
                "Awaiting Assessor",
                "Approved",
                "Rejected",
                "Settled",
                "Closed",
            ],
            "claims": [486, 1248, 612, 384, 298, 224, 96, 892, 5602],
            "color": [
                COLORS["accent_glow"],
                COLORS["accent"],
                "#7c6df0",
                COLORS["warning"],
                "#f97316",
                COLORS["positive"],
                COLORS["negative"],
                "rgba(34, 197, 94, 0.65)",
                "rgba(0, 170, 255, 0.35)",
            ],
        }
    )


def get_claim_amount_distribution() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "band": ["£0–£5k", "£5k–£10k", "£10k–£25k", "£25k–£50k", "£50k+"],
            "claims": [4820, 3146, 2894, 1428, 554],
        }
    )


def get_claims_by_type() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "claim_type": [
                "Collision",
                "Glass",
                "Theft",
                "Comprehensive",
                "Liability",
                "Third Party",
                "Personal Injury",
                "Fire",
            ],
            "claims": [4182, 1864, 942, 1286, 1648, 1124, 486, 310],
        }
    )


def get_claims_by_region() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "region": ["London", "South East", "Midlands", "North West", "Scotland"],
            "claims": [2846, 2412, 1988, 1642, 954],
            "avg_amount": [11240, 8640, 7820, 9180, 6940],
        }
    )


def get_claims_attention_items() -> list[dict]:
    return [
        {
            "severity": "critical",
            "title": "12 claims approaching SLA breach",
            "detail": "Due within 48 hours — handlers assigned",
        },
        {
            "severity": "warning",
            "title": "8 high-value claims awaiting review",
            "detail": "Each over £35k — triage queue",
        },
        {
            "severity": "warning",
            "title": "6 duplicate claimant matches",
            "detail": "Potential linked claims flagged for review",
        },
        {
            "severity": "caution",
            "title": "4 claims missing documentation",
            "detail": "Awaiting policy schedule or repair estimate",
        },
        {
            "severity": "caution",
            "title": "3 claims over £50k opened in last 48 hours",
            "detail": "Senior handler escalation recommended",
        },
    ]


def get_cycle_time_trend() -> pd.DataFrame:
    dates = _date_range(30)
    n = len(dates)
    x = np.arange(n)
    base = np.linspace(17.4, 15.0, n)
    wave = 1.6 * np.sin(x * 0.62) + 0.8 * np.sin(x * 1.45 + 0.6)
    noise = RNG.normal(0, 0.45, size=n)
    trend = base + wave + noise
    trend = np.clip(trend, 12.0, 19.0)
    trend[-1] = 14.2
    return pd.DataFrame({"date": dates, "cycle_days": trend.round(1)})


def get_fraud_metrics() -> dict:
    return {
        "potential_fraud": {"value": 136, "delta": "+15%", "sparkline": _sparkline(12, 80, 160)},
        "high_risk": {"value": 312, "delta": "+9%", "sparkline": _sparkline(12, 250, 340)},
    }


def get_fraud_kpis() -> list[dict]:
    return [
        {
            "label": "Flagged Claims",
            "value": "136",
            "description": "Claims triggering one or more fraud risk signals",
            "accent": COLORS["accent_glow"],
        },
        {
            "label": "Confirmed Fraud",
            "value": "23",
            "description": "Investigations closed with fraud substantiated",
            "accent": COLORS["negative"],
        },
        {
            "label": "Avg Risk Score",
            "value": "62",
            "description": "Mean composite risk score across flagged claims",
            "accent": "#7c6df0",
        },
        {
            "label": "Exposure at Risk",
            "value": "£2.4M",
            "description": "Total claim value linked to high-risk flags",
            "accent": COLORS["warning"],
        },
        {
            "label": "Est. Loss Prevented",
            "value": "£740k",
            "description": "Estimated fraud value blocked or recovered this period",
            "accent": COLORS["positive"],
        },
        {
            "label": "Cases Over SLA",
            "value": "18",
            "description": "Open investigations exceeding review time targets",
            "accent": "#f97316",
        },
    ]


def get_fraud_top_drivers() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "signal": [
                "Velocity Check",
                "Provider Anomaly",
                "Duplicate Claim",
                "Billing Pattern",
                "Geography Mismatch",
            ],
            "flagged_claims": [48, 36, 27, 22, 19],
            "exposure": [620_000, 410_000, 290_000, 240_000, 180_000],
            "change": ["+18%", "+9%", "+6%", "+4%", "-2%"],
        }
    )


def get_fraud_investigation_funnel() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "stage": [
                "Auto-Flagged",
                "Under Investigation",
                "Escalated Review",
                "Confirmed Fraud",
                "Referred to SIU / Legal",
            ],
            "claims": [312, 186, 74, 14, 9],
        }
    )


def get_fraud_investigation_aging() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "bucket": ["0–7 days", "8–14 days", "15–30 days", "30+ days"],
            "cases": [42, 38, 31, 19],
            "color": [COLORS["positive"], COLORS["accent"], COLORS["warning"], COLORS["negative"]],
        }
    )


def get_fraud_exposure_by_type() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "claim_type": ["Collision", "Theft", "Liability", "Comprehensive", "Glass"],
            "exposure": [920_000, 540_000, 380_000, 350_000, 210_000],
            "flagged_claims": [52, 38, 24, 14, 8],
        }
    )


def get_fraud_exposure_treemap() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "label": [
                "Fraud Exposure",
                "Collision",
                "Theft",
                "Glass",
                "Liability",
                "Comprehensive",
            ],
            "parent": ["", "Fraud Exposure", "Fraud Exposure", "Fraud Exposure", "Fraud Exposure", "Fraud Exposure"],
            "exposure": [0, 920000, 540000, 210000, 380000, 350000],
            "color": [
                COLORS["card"],
                COLORS["accent_glow"],
                COLORS["negative"],
                "rgba(0, 170, 255, 0.7)",
                COLORS["warning"],
                COLORS["accent"],
            ],
        }
    )


def get_fraud_risk_heatmap() -> pd.DataFrame:
    regions = ["London", "Midlands", "North West", "Scotland", "South East"]
    claim_types = ["Collision", "Theft", "Glass", "Liability"]
    rows = []
    for region in regions:
        for claim_type in claim_types:
            base = {"London": 72, "Midlands": 58, "North West": 64, "Scotland": 49, "South East": 61}[region]
            bump = {"Collision": 8, "Theft": 14, "Glass": -6, "Liability": 4}[claim_type]
            rows.append(
                {
                    "region": region,
                    "claim_type": claim_type,
                    "risk_score": int(np.clip(base + bump + RNG.integers(-5, 6), 28, 95)),
                }
            )
    return pd.DataFrame(rows)


def get_fraud_signal_radar() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "signal": [
                "Velocity",
                "Provider",
                "Billing",
                "Duplicate",
                "Identity",
                "Geography",
            ],
            "current": [86, 74, 82, 54, 65, 59],
            "threshold": [80, 70, 75, 50, 70, 58],
        }
    )


def get_fraud_amount_scatter() -> pd.DataFrame:
    n = 80
    flagged_n = 18
    flagged = RNG.choice([True, False], n, p=[flagged_n / n, 1 - flagged_n / n])
    risk = np.where(
        flagged,
        RNG.integers(65, 95, n),
        RNG.integers(18, 58, n),
    )
    amount = np.where(flagged, RNG.integers(12000, 48000, n), RNG.integers(800, 22000, n))
    return pd.DataFrame(
        {
            "claim_id": [f"VC-{10000 + i}" for i in range(n)],
            "risk_score": risk,
            "amount": amount,
            "days_open": RNG.integers(3, 45, n),
            "flagged": flagged,
        }
    )


def get_fraud_detection_trend() -> pd.DataFrame:
    weeks = _weekly_range(12)
    confirmed = RNG.integers(1, 5, size=len(weeks))
    suspected = RNG.integers(8, 18, size=len(weeks))
    cleared = RNG.integers(12, 22, size=len(weeks))
    total = confirmed + suspected + cleared
    confirmed_rate = np.round((confirmed / (confirmed + suspected)) * 100, 1)
    return pd.DataFrame(
        {
            "week_end": weeks,
            "confirmed": confirmed,
            "suspected": suspected,
            "cleared": cleared,
            "confirmed_rate": confirmed_rate,
        }
    )


def get_fraud_active_signals_detail() -> list[dict]:
    return [
        {
            "name": "Velocity Check",
            "severity": "high",
            "flagged": 48,
            "exposure": "£620k",
            "trend": "+18%",
        },
        {
            "name": "Provider Anomaly",
            "severity": "high",
            "flagged": 36,
            "exposure": "£410k",
            "trend": "+9%",
        },
        {
            "name": "Duplicate Claim",
            "severity": "medium",
            "flagged": 27,
            "exposure": "£290k",
            "trend": "+6%",
        },
        {
            "name": "Unusual Bill Pattern",
            "severity": "medium",
            "flagged": 22,
            "exposure": "£240k",
            "trend": "+4%",
        },
    ]


def get_fraud_flagged_claims() -> pd.DataFrame:
    """Investigation-ready flagged claims for the fraud workbench."""
    regions = ["London", "South East", "Midlands", "North West", "Scotland"]
    claim_types = ["Collision", "Theft", "Glass", "Liability", "Comprehensive"]
    signal_sets = [
        "Velocity + Provider",
        "Duplicate + Billing",
        "Geography + Identity",
        "High Amount + Theft",
        "Provider + Billing",
        "Velocity + Duplicate",
        "Identity + Geography",
        "Billing + High Amount",
    ]
    investigators = [
        "Sarah Mitchell",
        "James O'Brien",
        "Priya Sharma",
        "Tom Hughes",
        "Emma Clarke",
    ]
    statuses = [
        "New Investigation",
        "Under Review",
        "Awaiting Evidence",
        "Escalated",
        "Pending SIU",
    ]
    actions = [
        "Prioritise review",
        "Request documents",
        "Escalate to SIU",
        "Provider verification",
        "Claimant interview",
        "Hold pending evidence",
    ]
    sla_states = ["On Track", "At Risk", "Breach"]
    first_names = ["Alex", "Jordan", "Sam", "Taylor", "Morgan", "Casey", "Jamie", "Riley"]
    last_names = ["Smith", "Jones", "Patel", "Williams", "Brown", "Taylor", "Davies", "Wilson"]

    n = 18
    end = datetime(2024, 5, 25)
    claim_dates = [end - timedelta(days=int(d)) for d in RNG.integers(2, 45, n)]
    risk_scores = RNG.integers(68, 96, n)
    amounts = RNG.integers(12000, 52000, n)

    return pd.DataFrame(
        {
            "claim_id": [f"VC-{10240 + i}" for i in range(n)],
            "claim_date": claim_dates,
            "claimant": [f"{RNG.choice(first_names)} {RNG.choice(last_names)}" for _ in range(n)],
            "region": RNG.choice(regions, n),
            "claim_type": RNG.choice(claim_types, n, p=[0.35, 0.2, 0.1, 0.2, 0.15]),
            "amount": amounts,
            "risk_score": risk_scores,
            "triggered_signals": RNG.choice(signal_sets, n),
            "investigation_status": RNG.choice(statuses, n, p=[0.2, 0.35, 0.2, 0.15, 0.1]),
            "investigator": RNG.choice(investigators, n),
            "sla_status": RNG.choice(sla_states, n, p=[0.55, 0.3, 0.15]),
            "recommended_action": RNG.choice(actions, n),
        }
    )


def _sparkline(n: int, low: int, high: int) -> list[int]:
    vals = RNG.integers(low, high, size=n).tolist()
    vals[-1] = (low + high) // 2
    return vals


def get_risk_signals() -> list[dict]:
    return [
        {"name": "Velocity Check", "severity": "high"},
        {"name": "Provider Anomaly", "severity": "high"},
        {"name": "Duplicate Claim", "severity": "medium"},
        {"name": "Unusual Bill Pattern", "severity": "medium"},
    ]


def get_alerts() -> list[dict]:
    return [
        {
            "severity": "critical",
            "title": "Spike in Property Claims",
            "detail": "+18% vs prior 7 days",
        },
        {
            "severity": "warning",
            "title": "Fraud Pattern Detected",
            "detail": "Review 23 flagged claims",
        },
        {
            "severity": "caution",
            "title": "SLA Breach Risk",
            "detail": "12 claims approaching SLA",
        },
    ]


def get_workflow_kpis() -> list[dict]:
    return [
        {
            "label": "Claims In Progress",
            "value": "318",
            "description": "Open claims still moving through workflow stages",
            "accent": COLORS["accent_glow"],
        },
        {
            "label": "Claims Handled",
            "value": "1,842",
            "description": "Claims successfully progressed through workflow this period",
            "accent": "#7c6df0",
        },
        {
            "label": "Active Queue Depth",
            "value": "142",
            "description": "Claims awaiting action at the current workflow stage",
            "accent": COLORS["accent"],
        },
        {
            "label": "SLA Compliance",
            "value": "91.6%",
            "description": "Claims completed within stage SLA targets",
            "accent": COLORS["positive"],
        },
        {
            "label": "Exception Rate",
            "value": "11.4%",
            "description": "Claims exiting workflow due to validation or process exceptions",
            "accent": COLORS["warning"],
        },
    ]


def get_workflow_stage_funnel() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "stage": [
                "New / FNOL",
                "Triage",
                "Validation",
                "Assessment",
                "Settlement",
                "Closed",
            ],
            "claims": [1842, 1526, 1104, 742, 496, 318],
        }
    )


def get_workflow_queue_depth() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "stage": [
                "Triage",
                "Document Validation",
                "Assessor Review",
                "Repair Approval",
                "Settlement",
            ],
            "queue": [18, 41, 52, 21, 10],
            "color": [
                COLORS["accent_glow"],
                COLORS["accent"],
                COLORS["warning"],
                "#f97316",
                COLORS["positive"],
            ],
        }
    )


def get_workflow_queue_sla_risk() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "stage": [
                "Assessor Review",
                "Document Validation",
                "Repair Approval",
                "Triage",
                "Settlement",
            ],
            "queue": [52, 41, 21, 18, 10],
            "avg_age_days": [4.8, 3.2, 2.4, 1.9, 1.4],
            "oldest_days": [13, 9, 6, 5, 4],
            "sla_at_risk": [11, 6, 3, 2, 1],
        }
    )


def get_workflow_throughput_trend() -> pd.DataFrame:
    weeks = _weekly_range(12)
    received = RNG.integers(28, 48, size=len(weeks))
    routed = RNG.integers(22, 42, size=len(weeks))
    completed = RNG.integers(18, 38, size=len(weeks))
    dropped = RNG.integers(2, 9, size=len(weeks))
    return pd.DataFrame(
        {
            "week_end": weeks,
            "claims_received": received,
            "claims_routed": routed,
            "claims_completed": completed,
            "claims_dropped": dropped,
        }
    )


def get_workflow_priority_workbasket() -> list[dict]:
    return [
        {
            "severity": "critical",
            "title": "18 claims awaiting documents >5 days",
            "detail": "Validation queue — chase claimant or handler",
        },
        {
            "severity": "warning",
            "title": "11 assessor reviews approaching SLA",
            "detail": "Due within 48 hours — senior assessor pool",
        },
        {
            "severity": "warning",
            "title": "9 claims routed to wrong handler",
            "detail": "Reassign before next workflow stage",
        },
        {
            "severity": "caution",
            "title": "7 high-value claims pending approval",
            "detail": "Each over £35k — manager sign-off required",
        },
        {
            "severity": "caution",
            "title": "5 exceptions requiring follow-up",
            "detail": "Missing docs or failed validation rules",
        },
    ]


def _weekly_range(weeks: int = 12) -> pd.DatetimeIndex:
    end = datetime(2024, 5, 25)
    start = end - timedelta(weeks=weeks - 1)
    return pd.date_range(start=start, end=end, freq="W-SUN")


def get_workflow_cumulative_trend() -> pd.DataFrame:
    weeks = _weekly_range(12)
    referred = np.cumsum(RNG.integers(18, 42, size=len(weeks)))
    retained = np.cumsum(RNG.integers(12, 32, size=len(weeks)))
    dropped = np.cumsum(RNG.integers(2, 10, size=len(weeks)))
    return pd.DataFrame(
        {
            "week_end": weeks,
            "claims_received": referred,
            "claims_routed": retained,
            "claims_dropped": dropped,
        }
    )


def get_workflow_weekly_retained_dropout() -> pd.DataFrame:
    weeks = _weekly_range(12)
    retained = RNG.integers(6, 16, size=len(weeks))
    dropped = RNG.integers(1, 7, size=len(weeks))
    return pd.DataFrame({"week_end": weeks, "retained": retained, "dropped_out": dropped})


def get_workflow_by_scheme() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "scheme": [
                "Motor Fleet — Comprehensive",
                "Commercial Vehicle — TPFT",
                "Private Motor — AD",
                "Lease & Hire — Gap",
                "Motor Trade — Combined",
            ],
            "claims": [96, 78, 64, 41, 28],
        }
    )


def get_workflow_by_outcome() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "outcome": [
                "Cash Settlement",
                "Repair Authorised",
                "Total Loss",
                "Replacement Vehicle",
                "Rejected Onboarding",
                "Declined — Coverage",
                "Withdrawn by Claimant",
            ],
            "count": [58, 46, 22, 18, 14, 11, 9],
            "category": [
                "Resolved",
                "Resolved",
                "Resolved",
                "Resolved",
                "Exception",
                "Exception",
                "Exception",
            ],
        }
    )


def get_vehicle_claims_sample() -> pd.DataFrame:
    """Sample vehicle claims for drill-down views."""
    makes = ["Toyota", "Ford", "Honda", "BMW", "Tesla", "VW", "Mercedes", "Nissan"]
    regions = ["London", "South East", "Midlands", "North West", "Scotland"]
    claim_types = [
        "Collision",
        "Glass",
        "Theft",
        "Comprehensive",
        "Liability",
        "Third Party",
        "Personal Injury",
        "Fire",
    ]
    statuses = [
        "New",
        "Open",
        "Under Review",
        "Awaiting Documents",
        "Awaiting Assessor",
        "Approved",
        "Settled",
        "Closed",
    ]
    handlers = [
        "Sarah Mitchell",
        "James O'Brien",
        "Priya Sharma",
        "Tom Hughes",
        "Emma Clarke",
        "David Okonkwo",
        "Rachel Bennett",
        "Chris Walker",
    ]
    first_names = ["Alex", "Jordan", "Sam", "Taylor", "Morgan", "Casey", "Jamie", "Riley", "Drew", "Avery"]
    last_names = ["Smith", "Jones", "Patel", "Williams", "Brown", "Taylor", "Davies", "Wilson", "Evans", "Thomas"]

    n = 200
    end = datetime(2024, 5, 25)
    claim_dates = [end - timedelta(days=int(d)) for d in RNG.integers(1, 96, n)]
    age_days = [(end - d).days for d in claim_dates]
    sla_status = []
    for age in age_days:
        if age > 45:
            sla_status.append("Breach")
        elif age > 28:
            sla_status.append("At Risk")
        else:
            sla_status.append("On Track")

    return pd.DataFrame(
        {
            "claim_id": [f"VC-{10000 + i}" for i in range(n)],
            "claim_date": claim_dates,
            "claimant": [
                f"{RNG.choice(first_names)} {RNG.choice(last_names)}" for _ in range(n)
            ],
            "vehicle_make": RNG.choice(makes, n),
            "region": RNG.choice(regions, n, p=[0.28, 0.24, 0.2, 0.16, 0.12]),
            "claim_type": RNG.choice(
                claim_types,
                n,
                p=[0.32, 0.14, 0.08, 0.12, 0.14, 0.1, 0.06, 0.04],
            ),
            "amount": RNG.integers(800, 52000, n),
            "status": RNG.choice(
                statuses,
                n,
                p=[0.06, 0.22, 0.12, 0.08, 0.06, 0.05, 0.14, 0.27],
            ),
            "age_days": age_days,
            "assigned_handler": RNG.choice(handlers, n),
            "sla_status": sla_status,
            "fraud_flag": RNG.choice([True, False], n, p=[0.08, 0.92]),
        }
    )


CLOSED_CLAIM_STATUSES = frozenset({"Settled", "Closed"})

EXPORT_COLUMN_ORDER = (
    "Claim ID",
    "Claim Date",
    "Claimant",
    "Vehicle Make",
    "Region",
    "Claim Type",
    "Amount (£)",
    "Status",
    "Age (Days)",
    "Assigned Handler",
    "SLA Status",
    "Fraud Flag",
    "Risk Score",
)


def _derive_risk_score(df: pd.DataFrame) -> pd.Series:
    """Risk score aligned with analytics / fraud views (deterministic from claim fields)."""
    base = 28 + (df["amount"] / 1500).clip(0, 40) + (df["age_days"] * 0.35)
    fraud_boost = df["fraud_flag"].astype(int) * 22
    breach_boost = (df["sla_status"] == "Breach").astype(int) * 8
    at_risk_boost = (df["sla_status"] == "At Risk").astype(int) * 4
    return np.clip(base + fraud_boost + breach_boost + at_risk_boost, 12, 98).astype(int)


def get_claims_export_data() -> pd.DataFrame:
    """Claims export table — same vehicle claims sample used across the dashboard."""
    raw = get_vehicle_claims_sample().copy()
    raw["risk_score"] = _derive_risk_score(raw)
    export = pd.DataFrame(
        {
            "Claim ID": raw["claim_id"],
            "Claim Date": raw["claim_date"],
            "Claimant": raw["claimant"],
            "Vehicle Make": raw["vehicle_make"],
            "Region": raw["region"],
            "Claim Type": raw["claim_type"],
            "Amount (£)": raw["amount"],
            "Status": raw["status"],
            "Age (Days)": raw["age_days"],
            "Assigned Handler": raw["assigned_handler"],
            "SLA Status": raw["sla_status"],
            "Fraud Flag": raw["fraud_flag"].map({True: "Yes", False: "No"}),
            "Risk Score": raw["risk_score"],
        }
    )
    return export.loc[:, list(EXPORT_COLUMN_ORDER)].copy()


def split_open_closed_claims(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split export data into open vs closed/settled claims."""
    if df.empty or "Status" not in df.columns:
        return df.iloc[0:0].copy(), df.copy()
    closed_mask = df["Status"].isin(CLOSED_CLAIM_STATUSES)
    return df.loc[~closed_mask].copy(), df.loc[closed_mask].copy()
