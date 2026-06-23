"""Unified alerts hub — aggregates alert feeds from across the dashboard."""

from __future__ import annotations

import pandas as pd

from data.analytics_data import get_analytics_insights
from data.geo_data import get_geo_emerging_signals
from data.mock_data import (
    COLORS,
    get_alerts,
    get_claims_attention_items,
    get_fraud_active_signals_detail,
    get_workflow_priority_workbasket,
)

SEVERITY_ORDER = {"critical": 0, "warning": 1, "caution": 2}
ALERT_CATEGORIES = ("Overview", "Claims", "Workflows", "Fraud", "Geographic", "Analytics")
_AGES = (
    "Just now",
    "8m ago",
    "22m ago",
    "1h ago",
    "2h ago",
    "4h ago",
    "Today",
    "Yesterday",
    "2d ago",
    "3d ago",
)


def _map_fraud_severity(severity: str) -> str:
    return {"high": "warning", "medium": "caution"}.get(severity, "caution")


def _normalize_alert(
    *,
    source: str,
    category: str,
    severity: str,
    title: str,
    detail: str,
    age: str,
    status: str = "New",
) -> dict:
    return {
        "source": source,
        "category": category,
        "severity": severity,
        "title": title,
        "detail": detail,
        "age": age,
        "status": status,
    }


def get_unified_alerts() -> list[dict]:
    """All dashboard alerts in one list, sorted critical → caution."""
    alerts: list[dict] = []
    age_idx = 0

    def next_age() -> str:
        nonlocal age_idx
        age = _AGES[age_idx % len(_AGES)]
        age_idx += 1
        return age

    for item in get_alerts():
        alerts.append(
            _normalize_alert(
                source="Overview",
                category="Overview",
                severity=item["severity"],
                title=item["title"],
                detail=item["detail"],
                age=next_age(),
            )
        )

    for item in get_claims_attention_items():
        alerts.append(
            _normalize_alert(
                source="Claims",
                category="Claims",
                severity=item["severity"],
                title=item["title"],
                detail=item["detail"],
                age=next_age(),
            )
        )

    for item in get_workflow_priority_workbasket():
        alerts.append(
            _normalize_alert(
                source="Workflows",
                category="Workflows",
                severity=item["severity"],
                title=item["title"],
                detail=item["detail"],
                age=next_age(),
            )
        )

    for sig in get_fraud_active_signals_detail():
        alerts.append(
            _normalize_alert(
                source="Risk & Fraud",
                category="Fraud",
                severity=_map_fraud_severity(sig["severity"]),
                title=f"{sig['name']} signal elevated",
                detail=f"{sig['flagged']} flagged · {sig['exposure']} · {sig['trend']}",
                age=next_age(),
            )
        )

    for signal in get_geo_emerging_signals():
        alerts.append(
            _normalize_alert(
                source="Geographic Intelligence",
                category="Geographic",
                severity=signal["severity"],
                title=signal["title"],
                detail=signal["detail"],
                age=next_age(),
            )
        )

    for insight in get_analytics_insights():
        alerts.append(
            _normalize_alert(
                source="Analytics",
                category="Analytics",
                severity=insight["severity"],
                title=insight["title"],
                detail=insight["detail"],
                age=next_age(),
            )
        )

    alerts.sort(key=lambda a: (SEVERITY_ORDER.get(a["severity"], 9), a["category"], a["title"]))
    return alerts


SEVERITY_FILTER_OPTIONS = ("All severities", "Critical", "Warning", "Monitor")
_SEVERITY_FILTER = {
    "Critical": "critical",
    "Warning": "warning",
    "Monitor": "caution",
}


def filter_alerts(
    alerts: list[dict],
    *,
    severity: str = "All severities",
    category: str = "All categories",
) -> list[dict]:
    out = alerts
    sev_key = _SEVERITY_FILTER.get(severity)
    if sev_key:
        out = [a for a in out if a["severity"] == sev_key]
    if category != "All categories":
        out = [a for a in out if a["category"] == category]
    return out


def get_alerts_hub_kpis(alerts: list[dict]) -> list[dict]:
    critical = sum(1 for a in alerts if a["severity"] == "critical")
    warning = sum(1 for a in alerts if a["severity"] == "warning")
    caution = sum(1 for a in alerts if a["severity"] == "caution")
    new = sum(1 for a in alerts if a["status"] == "New")
    return [
        {
            "label": "Critical",
            "value": str(critical),
            "description": "Requires immediate action",
            "accent": COLORS["negative"],
        },
        {
            "label": "Warning",
            "value": str(warning),
            "description": "Review within 24 hours",
            "accent": COLORS["warning"],
        },
        {
            "label": "Monitor",
            "value": str(caution),
            "description": "Track and triage when capacity allows",
            "accent": COLORS["at_risk"],
        },
        {
            "label": "Open Alerts",
            "value": str(len(alerts)),
            "description": f"{new} new · aggregated from all modules",
            "accent": COLORS["accent_glow"],
        },
    ]


def get_alerts_by_category(alerts: list[dict]) -> pd.DataFrame:
    if not alerts:
        return pd.DataFrame(columns=["category", "count"])
    counts = pd.Series([a["category"] for a in alerts]).value_counts().reset_index()
    counts.columns = ["category", "count"]
    return counts.sort_values("count", ascending=True)


def get_alerts_by_severity(alerts: list[dict]) -> pd.DataFrame:
    order = ["critical", "warning", "caution"]
    labels = {"critical": "Critical", "warning": "Warning", "caution": "Monitor"}
    colors = {
        "critical": COLORS["negative"],
        "warning": COLORS["warning"],
        "caution": COLORS["at_risk"],
    }
    counts = {sev: 0 for sev in order}
    for alert in alerts:
        counts[alert["severity"]] = counts.get(alert["severity"], 0) + 1
    return pd.DataFrame(
        {
            "severity": [labels[s] for s in order],
            "count": [counts[s] for s in order],
            "color": [colors[s] for s in order],
        }
    )
