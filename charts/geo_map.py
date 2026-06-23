"""UK geographic intelligence map using PyDeck / Deck.gl."""

from __future__ import annotations

import pydeck as pdk
import pandas as pd

from data.mock_data import COLORS

MAP_STYLE = "dark"
HEATMAP_COLOR_RANGE = [
    [26, 34, 48, 0],
    [59, 130, 246, 90],
    [0, 212, 255, 160],
    [245, 158, 11, 210],
    [239, 68, 68, 255],
]


def _risk_hex(score: float) -> str:
    if score >= 85:
        return "#ef4444"
    if score >= 70:
        return "#f59e0b"
    if score >= 50:
        return "#00d4ff"
    return "#3b82f6"


def _hex_to_rgba(hex_color: str, alpha: int = 200) -> list[int]:
    value = hex_color.lstrip("#")
    return [int(value[i : i + 2], 16) for i in (0, 2, 4)] + [alpha]


def _prepare_regions(regions: pd.DataFrame, layer_col: str) -> pd.DataFrame:
    df = regions.copy()
    max_claims = max(int(df["claims"].max()), 1)
    scores = df[layer_col].astype(float)

    df["layer_score"] = scores
    df["radius"] = (18_000 + (df["claims"] / max_claims) * 38_000).astype(int)
    df["color"] = [_hex_to_rgba(_risk_hex(s), 72) for s in scores]
    df["line_color"] = [_hex_to_rgba(_risk_hex(s), 140) for s in scores]
    df["name"] = df["region"]
    df["exposure_k"] = (df["exposure_at_risk"] / 1000).round(0).astype(int)
    df["change_label"] = df["change_pct"].apply(lambda v: f"+{v:.0f}%")
    df["layer_type"] = "Region"
    df["status_label"] = ""
    df["fraud_flagged"] = df["fraud_flagged"]
    return df


def _hotspot_hex(row, layer_col: str) -> str:
    if bool(row.emerging):
        return "#7c6df0"
    if layer_col == "accident_risk" or float(row.accident_risk) >= float(row.fraud_risk) + 8:
        return "#00d4ff"
    if layer_col == "fraud_risk" or float(row.fraud_risk) >= float(row.accident_risk) + 8:
        return "#ef4444"
    if float(row.combined_risk) >= 85:
        return "#ef4444"
    if float(row.combined_risk) >= 70:
        return "#f59e0b"
    return "#3b82f6"


def _prepare_cities(cities: pd.DataFrame, layer_col: str) -> pd.DataFrame:
    df = cities.copy()
    max_claims = max(int(df["claims"].max()), 1)
    layer_scores = df[layer_col].astype(float)

    df["layer_score"] = layer_scores
    df["radius"] = (7_500 + (df["claims"] / max_claims) * 16_500).astype(int)
    df["color"] = [_hex_to_rgba(_hotspot_hex(row, layer_col), 215) for row in df.itertuples()]
    df["line_color"] = [
        _hex_to_rgba("#00d4ff" if row.emerging else "#e8edf5", 255 if row.emerging else 200)
        for row in df.itertuples()
    ]
    df["name"] = df["area"]
    df["exposure_k"] = (df["exposure"] / 1000).round(0).astype(int)
    df["change_label"] = df["trend"]
    df["fraud_flagged"] = df["fraud_flags"]
    df["heatmap_weight"] = (layer_scores / 100).clip(0.15, 1.0)
    df["elevation"] = (df["exposure"] / 800).astype(int)
    df["layer_type"] = "City Hotspot"
    df["status_label"] = df["status"]
    return df


def _region_layer(data: pd.DataFrame) -> pdk.Layer:
    return pdk.Layer(
        "ScatterplotLayer",
        data=data,
        id="regions",
        get_position=["lon", "lat"],
        get_radius="radius",
        get_fill_color="color",
        get_line_color="line_color",
        line_width_min_pixels=1,
        pickable=True,
        opacity=0.42,
        stroked=True,
        filled=True,
    )


def _city_layer(data: pd.DataFrame) -> pdk.Layer:
    return pdk.Layer(
        "ScatterplotLayer",
        data=data,
        id="city-hotspots",
        get_position=["lon", "lat"],
        get_radius="radius",
        get_fill_color="color",
        get_line_color="line_color",
        line_width_min_pixels=2,
        pickable=True,
        opacity=0.88,
        stroked=True,
        filled=True,
    )


def _heatmap_layer(data: pd.DataFrame) -> pdk.Layer:
    return pdk.Layer(
        "HeatmapLayer",
        data=data,
        id="density-heatmap",
        get_position=["lon", "lat"],
        get_weight="heatmap_weight",
        radius_pixels=90,
        intensity=1.2,
        threshold=0.08,
        color_range=HEATMAP_COLOR_RANGE,
        pickable=False,
    )


def _exposure_column_layer(data: pd.DataFrame) -> pdk.Layer:
    return pdk.Layer(
        "ColumnLayer",
        data=data.sort_values("exposure", ascending=False).head(8),
        id="exposure-columns",
        get_position=["lon", "lat"],
        get_elevation="elevation",
        elevation_scale=45,
        radius=12_000,
        get_fill_color="color",
        pickable=True,
        opacity=0.82,
        extruded=True,
        coverage=0.92,
    )


def build_uk_risk_deck(
    regions: pd.DataFrame,
    cities: pd.DataFrame,
    *,
    layer_col: str,
    height: int = 540,
) -> pdk.Deck:
    """Build a layered PyDeck map for UK risk hotspots."""
    region_data = _prepare_regions(regions, layer_col)
    city_data = _prepare_cities(cities, layer_col)

    layers: list[pdk.Layer] = [_region_layer(region_data)]

    if layer_col in {"accident_risk", "fraud_risk", "combined_risk"}:
        layers.append(_heatmap_layer(city_data))

    if layer_col == "exposure_score":
        layers.append(_exposure_column_layer(city_data))

    layers.append(_city_layer(city_data))

    pitch = 42 if layer_col in {"exposure_score", "sla_pressure"} else 28

    tooltip = {
        "html": """
        <div style="font-family:Inter,sans-serif;padding:2px 0;">
          <b style="color:#00d4ff;font-size:13px;">{name}</b>
          <span style="color:#94a3b8;"> · {layer_type}</span><br/><br/>
          <b>Claims:</b> {claims}<br/>
          <b>Accident claims:</b> {accident_claims}<br/>
          <b>Fraud-flagged:</b> {fraud_flagged}<br/>
          <b>Exposure at risk:</b> £{exposure_k}k<br/>
          <b>Risk score:</b> {layer_score}<br/>
          <b>Status:</b> {status_label}<br/>
          <b>Trend:</b> {change_label}
        </div>
        """,
        "style": {
            "backgroundColor": "#1a2230",
            "color": "#e8edf5",
            "border": "1px solid #2a3548",
            "borderRadius": "8px",
            "padding": "10px",
        },
    }

    return pdk.Deck(
        layers=layers,
        initial_view_state=pdk.ViewState(
            latitude=53.5,
            longitude=-3.8,
            zoom=5.35,
            pitch=pitch,
            bearing=-8,
        ),
        map_style=MAP_STYLE,
        tooltip=tooltip,
        height=height,
    )
