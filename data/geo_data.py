"""UK geographic intelligence mock data for hotspot mapping."""

from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from data.mock_data import COLORS, RNG

GEO_LAYERS = {
    "Combined Risk": "combined_risk",
    "Accidents": "accident_risk",
    "Fraud": "fraud_risk",
    "Exposure": "exposure_score",
    "SLA Pressure": "sla_pressure",
}

GEO_MAP_TITLES = {
    "Combined Risk": "Combined Risk",
    "Accidents": "Accident Risk",
    "Fraud": "Fraud Risk",
    "Exposure": "Exposure at Risk",
    "SLA Pressure": "SLA Pressure",
}

GEO_METHODOLOGY = (
    "Risk score combines claim volume (35%), fraud flag rate (25%), average claim amount (20%), "
    "recent growth (10%), and SLA pressure (10%). Scores above 75 are treated as high risk."
)

SEVERITY_LABELS = {
    "critical": "Critical",
    "warning": "Warning",
    "caution": "Monitor",
}

_REGIONS = [
    {
        "region": "London",
        "lat": 51.5074,
        "lon": -0.1278,
        "claims": 2846,
        "accident_claims": 1724,
        "fraud_flagged": 68,
        "avg_claim_amount": 11240,
        "exposure_at_risk": 410_000,
        "avg_risk_score": 76,
        "change_pct": 14.0,
        "accident_risk": 88,
        "fraud_risk": 91,
        "combined_risk": 89,
        "exposure_score": 92,
        "sla_pressure": 78,
        "above_threshold": True,
    },
    {
        "region": "South East",
        "lat": 51.28,
        "lon": 0.52,
        "claims": 2412,
        "accident_claims": 1588,
        "fraud_flagged": 34,
        "avg_claim_amount": 8640,
        "exposure_at_risk": 318_000,
        "avg_risk_score": 68,
        "change_pct": 11.0,
        "accident_risk": 82,
        "fraud_risk": 58,
        "combined_risk": 74,
        "exposure_score": 76,
        "sla_pressure": 62,
        "above_threshold": True,
    },
    {
        "region": "South West",
        "lat": 50.72,
        "lon": -3.53,
        "claims": 1284,
        "accident_claims": 892,
        "fraud_flagged": 14,
        "avg_claim_amount": 7420,
        "exposure_at_risk": 142_000,
        "avg_risk_score": 54,
        "change_pct": 4.0,
        "accident_risk": 58,
        "fraud_risk": 42,
        "combined_risk": 52,
        "exposure_score": 48,
        "sla_pressure": 38,
        "above_threshold": False,
    },
    {
        "region": "Midlands",
        "lat": 52.48,
        "lon": -1.90,
        "claims": 1988,
        "accident_claims": 1312,
        "fraud_flagged": 38,
        "avg_claim_amount": 7820,
        "exposure_at_risk": 248_000,
        "avg_risk_score": 64,
        "change_pct": 8.0,
        "accident_risk": 72,
        "fraud_risk": 66,
        "combined_risk": 71,
        "exposure_score": 68,
        "sla_pressure": 58,
        "above_threshold": True,
    },
    {
        "region": "North West",
        "lat": 53.48,
        "lon": -2.24,
        "claims": 1642,
        "accident_claims": 1048,
        "fraud_flagged": 44,
        "avg_claim_amount": 9180,
        "exposure_at_risk": 286_000,
        "avg_risk_score": 70,
        "change_pct": 12.0,
        "accident_risk": 68,
        "fraud_risk": 78,
        "combined_risk": 76,
        "exposure_score": 74,
        "sla_pressure": 64,
        "above_threshold": True,
    },
    {
        "region": "North East",
        "lat": 54.98,
        "lon": -1.61,
        "claims": 986,
        "accident_claims": 642,
        "fraud_flagged": 16,
        "avg_claim_amount": 6940,
        "exposure_at_risk": 118_000,
        "avg_risk_score": 52,
        "change_pct": 3.0,
        "accident_risk": 54,
        "fraud_risk": 46,
        "combined_risk": 51,
        "exposure_score": 44,
        "sla_pressure": 36,
        "above_threshold": False,
    },
    {
        "region": "Scotland",
        "lat": 56.49,
        "lon": -4.20,
        "claims": 954,
        "accident_claims": 612,
        "fraud_flagged": 18,
        "avg_claim_amount": 6940,
        "exposure_at_risk": 124_000,
        "avg_risk_score": 48,
        "change_pct": 2.0,
        "accident_risk": 52,
        "fraud_risk": 38,
        "combined_risk": 46,
        "exposure_score": 42,
        "sla_pressure": 32,
        "above_threshold": False,
    },
    {
        "region": "Wales",
        "lat": 52.13,
        "lon": -3.78,
        "claims": 842,
        "accident_claims": 548,
        "fraud_flagged": 12,
        "avg_claim_amount": 6680,
        "exposure_at_risk": 96_000,
        "avg_risk_score": 46,
        "change_pct": 1.0,
        "accident_risk": 48,
        "fraud_risk": 36,
        "combined_risk": 44,
        "exposure_score": 38,
        "sla_pressure": 28,
        "above_threshold": False,
    },
    {
        "region": "Northern Ireland",
        "lat": 54.60,
        "lon": -6.67,
        "claims": 688,
        "accident_claims": 462,
        "fraud_flagged": 10,
        "avg_claim_amount": 6120,
        "exposure_at_risk": 82_000,
        "avg_risk_score": 44,
        "change_pct": 0.0,
        "accident_risk": 46,
        "fraud_risk": 34,
        "combined_risk": 42,
        "exposure_score": 36,
        "sla_pressure": 26,
        "above_threshold": False,
    },
]

_CITIES = [
    {"area": "London", "region": "London", "lat": 51.5074, "lon": -0.1278, "claims": 1842, "accident_claims": 1126, "fraud_flags": 42, "exposure": 410_000, "avg_claim_amount": 8920, "combined_risk": 89, "accident_risk": 88, "fraud_risk": 91, "exposure_score": 92, "sla_pressure": 78, "emerging": False, "status": "Critical", "trend": "+14%", "top_claim_type": "Collision", "main_fraud_signal": "Velocity Check", "recommended_action": "Prioritise high-value collision claims for review"},
    {"area": "Manchester", "region": "North West", "lat": 53.48, "lon": -2.24, "claims": 1104, "accident_claims": 612, "fraud_flags": 38, "exposure": 290_000, "avg_claim_amount": 8240, "combined_risk": 82, "accident_risk": 68, "fraud_risk": 84, "exposure_score": 80, "sla_pressure": 70, "emerging": True, "status": "Rising", "trend": "+11%", "top_claim_type": "Theft", "main_fraud_signal": "Provider Anomaly", "recommended_action": "Escalate provider network review in M1 clusters"},
    {"area": "Birmingham", "region": "Midlands", "lat": 52.49, "lon": -1.90, "claims": 986, "accident_claims": 548, "fraud_flags": 34, "exposure": 260_000, "avg_claim_amount": 7680, "combined_risk": 79, "accident_risk": 74, "fraud_risk": 76, "exposure_score": 72, "sla_pressure": 66, "emerging": True, "status": "Rising", "trend": "+8%", "top_claim_type": "Collision", "main_fraud_signal": "Duplicate Claim", "recommended_action": "Review linked claimant matches in B12 postcodes"},
    {"area": "South East", "region": "South East", "lat": 51.06, "lon": 0.42, "claims": 842, "accident_claims": 612, "fraud_flags": 18, "exposure": 228_000, "avg_claim_amount": 7120, "combined_risk": 74, "accident_risk": 78, "fraud_risk": 52, "exposure_score": 66, "sla_pressure": 58, "emerging": True, "status": "New", "trend": "+18%", "top_claim_type": "Glass", "main_fraud_signal": "Billing Pattern", "recommended_action": "Monitor weather-related glass claim spike"},
    {"area": "Glasgow", "region": "Scotland", "lat": 55.86, "lon": -4.25, "claims": 742, "accident_claims": 498, "fraud_flags": 16, "exposure": 180_000, "avg_claim_amount": 6840, "combined_risk": 74, "accident_risk": 58, "fraud_risk": 62, "exposure_score": 68, "sla_pressure": 54, "emerging": False, "status": "Stable", "trend": "+5%", "top_claim_type": "Collision", "main_fraud_signal": "Geography Mismatch", "recommended_action": "Routine monitoring — no escalation"},
    {"area": "Leeds", "region": "North East", "lat": 53.80, "lon": -1.55, "claims": 690, "accident_claims": 462, "fraud_flags": 14, "exposure": 155_000, "avg_claim_amount": 6580, "combined_risk": 71, "accident_risk": 66, "fraud_risk": 58, "exposure_score": 62, "sla_pressure": 48, "emerging": False, "status": "Stable", "trend": "+4%", "top_claim_type": "Comprehensive", "main_fraud_signal": "Identity", "recommended_action": "Continue standard triage queue"},
    {"area": "Liverpool", "region": "North West", "lat": 53.41, "lon": -2.99, "claims": 648, "accident_claims": 388, "fraud_flags": 22, "exposure": 148_000, "avg_claim_amount": 7020, "combined_risk": 69, "accident_risk": 62, "fraud_risk": 72, "exposure_score": 64, "sla_pressure": 56, "emerging": False, "status": "Rising", "trend": "+7%", "top_claim_type": "Theft", "main_fraud_signal": "Provider Anomaly", "recommended_action": "Increase theft claim validation sampling"},
    {"area": "Sheffield", "region": "North East", "lat": 53.38, "lon": -1.47, "claims": 612, "accident_claims": 418, "fraud_flags": 12, "exposure": 138_000, "avg_claim_amount": 6420, "combined_risk": 66, "accident_risk": 64, "fraud_risk": 48, "exposure_score": 58, "sla_pressure": 44, "emerging": False, "status": "Stable", "trend": "+3%", "top_claim_type": "Collision", "main_fraud_signal": "Velocity Check", "recommended_action": "No action required"},
    {"area": "Bristol", "region": "South West", "lat": 51.45, "lon": -2.59, "claims": 582, "accident_claims": 392, "fraud_flags": 10, "exposure": 132_000, "avg_claim_amount": 6280, "combined_risk": 64, "accident_risk": 60, "fraud_risk": 48, "exposure_score": 52, "sla_pressure": 42, "emerging": False, "status": "Stable", "trend": "+2%", "top_claim_type": "Liability", "main_fraud_signal": "Billing Pattern", "recommended_action": "Routine monitoring"},
    {"area": "Edinburgh", "region": "Scotland", "lat": 55.95, "lon": -3.19, "claims": 548, "accident_claims": 362, "fraud_flags": 11, "exposure": 124_000, "avg_claim_amount": 6120, "combined_risk": 62, "accident_risk": 56, "fraud_risk": 46, "exposure_score": 50, "sla_pressure": 40, "emerging": False, "status": "Stable", "trend": "+2%", "top_claim_type": "Glass", "main_fraud_signal": "Geography Mismatch", "recommended_action": "No action required"},
    {"area": "Cardiff", "region": "Wales", "lat": 51.48, "lon": -3.18, "claims": 524, "accident_claims": 348, "fraud_flags": 9, "exposure": 118_000, "avg_claim_amount": 5980, "combined_risk": 58, "accident_risk": 52, "fraud_risk": 44, "exposure_score": 46, "sla_pressure": 38, "emerging": False, "status": "Stable", "trend": "+1%", "top_claim_type": "Collision", "main_fraud_signal": "Identity", "recommended_action": "Routine monitoring"},
    {"area": "Newcastle", "region": "North East", "lat": 54.98, "lon": -1.61, "claims": 498, "accident_claims": 332, "fraud_flags": 8, "exposure": 108_000, "avg_claim_amount": 5840, "combined_risk": 56, "accident_risk": 54, "fraud_risk": 42, "exposure_score": 44, "sla_pressure": 36, "emerging": False, "status": "Stable", "trend": "+1%", "top_claim_type": "Comprehensive", "main_fraud_signal": "Billing Pattern", "recommended_action": "No action required"},
]


def get_geo_kpis() -> list[dict]:
    regions = get_geo_regions()
    return [
        {
            "label": "Mapped UK Claims",
            "value": f"{regions['claims'].sum():,}",
            "description": "Claims with geographic data included in this analysis",
            "accent": COLORS["accent_glow"],
        },
        {
            "label": "Accident Hotspots",
            "value": "18",
            "description": "Postcode clusters with elevated accident volume",
            "accent": COLORS["accent"],
        },
        {
            "label": "Fraud Hotspots",
            "value": "7",
            "description": "Areas with abnormal fraud signal density",
            "accent": "#7c6df0",
        },
        {
            "label": "Exposure at Risk",
            "value": "£2.4M",
            "description": "Reserved value in high-risk geographic areas",
            "accent": COLORS["warning"],
        },
        {
            "label": "Regions Above Threshold",
            "value": str(int(regions["above_threshold"].sum())),
            "description": "Regions exceeding combined risk threshold",
            "accent": COLORS["negative"],
        },
    ]


def get_geo_regions() -> pd.DataFrame:
    return pd.DataFrame(_REGIONS)


def get_geo_city_hotspots() -> pd.DataFrame:
    return pd.DataFrame(_CITIES)


def get_geo_top_hotspots(limit: int = 10) -> pd.DataFrame:
    cities = (
        get_geo_city_hotspots()
        .sort_values("combined_risk", ascending=False)
        .head(limit)
        .reset_index(drop=True)
    )
    cities["rank"] = range(1, len(cities) + 1)
    return cities[
        [
            "rank",
            "area",
            "combined_risk",
            "claims",
            "accident_risk",
            "fraud_flags",
            "exposure",
            "trend",
            "status",
        ]
    ]


def get_geo_hotspot_detail(area: str) -> dict | None:
    cities = get_geo_city_hotspots()
    match = cities.loc[cities["area"] == area]
    if match.empty:
        return None
    row = match.iloc[0]
    accident_pct = int(row["accident_risk"] / (row["accident_risk"] + row["fraud_risk"]) * 100)
    fraud_pct = 100 - accident_pct
    return {
        "area": row["area"],
        "region": row["region"],
        "risk_score": int(row["combined_risk"]),
        "claims": int(row["claims"]),
        "fraud_flags": int(row["fraud_flags"]),
        "accident_claims": int(row["accident_claims"]),
        "exposure": int(row["exposure"]),
        "avg_claim_amount": int(row["avg_claim_amount"]),
        "top_claim_type": row["top_claim_type"],
        "main_fraud_signal": row["main_fraud_signal"],
        "trend": row["trend"],
        "status": row["status"],
        "accident_pct": accident_pct,
        "fraud_pct": fraud_pct,
        "recommended_action": row["recommended_action"],
        "emerging": bool(row["emerging"]),
    }


def get_geo_risk_trend() -> pd.DataFrame:
    end = datetime(2024, 5, 25)
    weeks = pd.date_range(end=end, periods=12, freq="W-SUN")
    accident = np.clip(58 + np.cumsum(RNG.integers(-2, 4, 12)), 48, 88)
    fraud = np.clip(42 + np.cumsum(RNG.integers(-1, 5, 12)), 36, 82)
    combined = np.round((accident * 0.55 + fraud * 0.45), 1)
    return pd.DataFrame(
        {
            "week_end": weeks,
            "accident_index": accident,
            "fraud_index": fraud,
            "combined_index": combined,
        }
    )


def get_geo_hotspots_by_type() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "claim_type": ["Collision", "Theft", "Glass", "Liability", "Comprehensive"],
            "hotspot_score": [84, 78, 62, 58, 52],
            "claims": [4182, 942, 1864, 1648, 1286],
        }
    )


def get_geo_emerging_signals() -> list[dict]:
    return [
        {
            "severity": "critical",
            "severity_label": SEVERITY_LABELS["critical"],
            "title": "Velocity spike in London",
            "detail": "Fraud signal density +22% vs prior 30 days",
        },
        {
            "severity": "warning",
            "severity_label": SEVERITY_LABELS["warning"],
            "title": "Theft claims rising in North West",
            "detail": "Manchester theft claims +22% — emerging hotspot",
        },
        {
            "severity": "warning",
            "severity_label": SEVERITY_LABELS["warning"],
            "title": "Provider anomaly in Birmingham",
            "detail": "Repair network flags +15% in M1/B12 clusters",
        },
        {
            "severity": "caution",
            "severity_label": SEVERITY_LABELS["caution"],
            "title": "High-value collision cluster in South East",
            "detail": "6 claims over £40k in SW/SE postcode bands",
        },
        {
            "severity": "caution",
            "severity_label": SEVERITY_LABELS["caution"],
            "title": "South East glass claims +18%",
            "detail": "Weather-related volume spike under review",
        },
    ]


def get_geo_risk_comparison() -> pd.DataFrame:
    regions = get_geo_regions()[["region", "accident_risk", "fraud_risk", "combined_risk"]].copy()
    regions["accident_level"] = regions["accident_risk"].apply(_risk_label)
    regions["fraud_level"] = regions["fraud_risk"].apply(_risk_label)
    regions["combined_level"] = regions["combined_risk"].apply(_risk_label)
    return regions.sort_values("combined_risk", ascending=False)


def _risk_label(score: int) -> str:
    if score >= 85:
        return "Critical"
    if score >= 70:
        return "High"
    if score >= 50:
        return "Medium"
    return "Low"
