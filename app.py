"""
IMBA Dynamics — Executive Claims & Fraud Dashboard Demo
Run: streamlit run app.py
"""

from __future__ import annotations

import base64
from collections.abc import Callable
from pathlib import Path
from textwrap import dedent

import streamlit as st

LOGO_PATH = Path(__file__).resolve().parent / "IMBA_logo.png"

from charts.alerts_charts import alerts_by_category_chart, alerts_by_severity_chart
from charts.analytics_charts import (
    accident_heatmap_chart,
    analytics_amount_distribution_chart,
    analytics_scatter_chart,
    analytics_trend_chart,
    fraud_signal_contribution_chart,
    open_claims_age_risk_chart,
    risk_by_segment_chart,
    severity_by_claim_type_chart,
)
from data.mock_data import get_claims_export_data, split_open_closed_claims
from reports.extract import (
    build_management_report,
    claims_to_excel_bytes,
    completion_rate,
    dataframe_for_export_csv,
    dataframe_for_export_excel,
    management_report_to_excel_bytes,
    safe_export_filename,
)
from charts.geo_charts import geo_hotspots_by_type_chart, geo_risk_trend_chart
from charts.geo_map import build_uk_risk_deck
from charts.fraud_charts import (
    fraud_detection_trend_chart,
    fraud_exposure_bar_chart,
    fraud_funnel_chart,
    fraud_heatmap_chart,
    fraud_investigation_aging_chart,
    fraud_scatter_chart,
    fraud_signal_threshold_chart,
)
from charts.plotly_charts import (
    claim_amount_distribution_chart,
    claims_by_region_chart,
    claims_by_type_chart,
    claims_status_bar_chart,
    claims_volume_chart,
    cycle_time_line,
    lob_count_value_chart,
    lob_horizontal_bar,
    open_claims_aging_chart,
    sparkline,
    workflow_donut,
    workflow_outcome_bar_chart,
    workflow_queue_depth_chart,
    workflow_queue_sla_chart,
    workflow_scheme_bar_chart,
    workflow_stage_funnel_chart,
    workflow_throughput_trend_chart,
)
from data.alerts_data import (
    ALERT_CATEGORIES,
    SEVERITY_FILTER_OPTIONS,
    filter_alerts,
    get_alerts_by_category,
    get_alerts_by_severity,
    get_alerts_hub_kpis,
    get_unified_alerts,
)
from data.analytics_data import (
    ANALYTICS_SEGMENTS,
    get_accident_heatmap,
    get_analytics_amount_distribution,
    get_analytics_insights,
    get_analytics_kpis,
    get_analytics_scatter,
    get_analytics_trend,
    get_fraud_signal_contribution,
    get_highest_risk_open_cases,
    get_open_claims_age_risk,
    get_risk_by_segment,
    get_severity_by_claim_type,
)
from data.geo_data import (
    GEO_LAYERS,
    GEO_MAP_TITLES,
    GEO_METHODOLOGY,
    get_geo_city_hotspots,
    get_geo_emerging_signals,
    get_geo_hotspot_detail,
    get_geo_hotspots_by_type,
    get_geo_kpis,
    get_geo_regions,
    get_geo_risk_trend,
    get_geo_top_hotspots,
)
from data.mock_data import (
    get_alerts,
    get_claim_amount_distribution,
    get_claims_attention_items,
    get_claims_by_region,
    get_claims_by_status,
    get_claims_by_type,
    get_claims_kpi_metrics,
    get_claims_volume,
    get_cycle_time_trend,
    get_fraud_active_signals_detail,
    get_fraud_amount_scatter,
    get_fraud_detection_trend,
    get_fraud_exposure_by_type,
    get_fraud_flagged_claims,
    get_fraud_investigation_aging,
    get_fraud_investigation_funnel,
    get_fraud_kpis,
    get_fraud_metrics,
    get_fraud_risk_heatmap,
    get_fraud_signal_radar,
    get_fraud_top_drivers,
    get_kpi_metrics,
    get_lob_claims,
    get_open_claims_aging,
    get_risk_signals,
    get_vehicle_claims_sample,
    get_workflow_by_outcome,
    get_workflow_by_scheme,
    get_workflow_efficiency,
    get_workflow_kpis,
    get_workflow_priority_workbasket,
    get_workflow_queue_depth,
    get_workflow_queue_sla_risk,
    get_workflow_stage_funnel,
    get_workflow_throughput_trend,
)
from styles.dataframe_style import (
    style_analytics_risk_table,
    style_claims_table,
    style_fraud_claims_table,
    style_fraud_drivers_table,
    style_hotspots_table,
)
from styles.theme import inject_chart_row_equalizer_script, inject_css, inject_viewport_fit_script

ALERT_ICONS = {
    "critical": ("!", "alert-critical"),
    "warning": ("&#9888;", "alert-warning"),
    "caution": ("&#9670;", "alert-caution"),
}

PLOTLY_CONFIG = {"displayModeBar": False}

PAGE_SUBTITLES = {
    "Overview": "Vehicle · Claims · Fraud Intelligence",
    "Claims": "Vehicle · Claims · Fraud Intelligence",
    "Workflows": "Vehicle · Claims · Fraud Intelligence",
    "Risk & Fraud": "Vehicle · Claims · Fraud Intelligence",
    "Geographic Intelligence": "Accident and fraud risk hotspots across the UK",
    "Analytics": "Deep-dive analysis of claims cost, accident patterns, fraud signals, and open-case risk",
    "Reports": "Export vehicle claims and open-case management reports",
    "Alerts": "Unified alert feed across claims, fraud, geo, workflows, and analytics",
}


def render_chart_panel(title: str, fig, *, key: str | None = None) -> None:
    """Title + chart in one visual card (Streamlit renders them as adjacent blocks)."""
    st.markdown(f'<div class="chart-panel-title">{title}</div>', unsafe_allow_html=True)
    st.plotly_chart(
        fig,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key=key,
    )


def render_analytics_chart_panel(title: str, fig, *, key: str) -> None:
    """Analytics chart card with relaxed spacing."""
    st.markdown(
        f'<div class="chart-panel-title analytics-chart-title">{title}</div>',
        unsafe_allow_html=True,
    )
    st.plotly_chart(
        fig,
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key=key,
    )


def render_analytics_table_panel(title: str, styled_df, *, height: int = 320) -> None:
    st.markdown(
        f'<div class="chart-panel-title analytics-chart-title">{title}</div>',
        unsafe_allow_html=True,
    )
    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
        height=height,
    )


def _analytics_section(title: str, *, first: bool = False) -> None:
    if not first:
        st.markdown('<div class="analytics-section-gap" aria-hidden="true"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="section-title analytics-section-title">{title}</div>',
        unsafe_allow_html=True,
    )


def render_analytics_filtered_chart_panel(
    title: str,
    build_fig: Callable[[str], object],
    *,
    key_prefix: str,
    filter_options: list[str],
    filter_key: str,
    filter_index: int = 0,
) -> None:
    """Analytics title row with inline filter, then chart."""
    title_col, filter_col = st.columns([4.2, 1])
    with title_col:
        st.markdown(
            f'<div class="chart-panel-title analytics-chart-title">{title}</div>',
            unsafe_allow_html=True,
        )
    with filter_col:
        selected = st.selectbox(
            "Filter",
            filter_options,
            index=filter_index,
            label_visibility="collapsed",
            key=filter_key,
        )
    st.plotly_chart(
        build_fig(selected),
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key=f"{key_prefix}_{selected}",
    )


def render_filtered_chart_panel(
    title: str,
    build_fig: Callable[[str], object],
    *,
    key_prefix: str,
    filter_options: list[str],
    filter_key: str,
    filter_index: int = 0,
) -> None:
    """Title row with inline filter dropdown, then chart built from selection."""
    title_col, filter_col = st.columns([4.2, 1])
    with title_col:
        st.markdown(f'<div class="chart-panel-title">{title}</div>', unsafe_allow_html=True)
    with filter_col:
        selected = st.selectbox(
            "Filter",
            filter_options,
            index=filter_index,
            label_visibility="collapsed",
            key=filter_key,
        )
    st.plotly_chart(
        build_fig(selected),
        use_container_width=True,
        config=PLOTLY_CONFIG,
        key=f"{key_prefix}_{selected}",
    )


def render_table_panel(title: str, styled_df, *, height: int = 320) -> None:
    """Title + dataframe in one visual card."""
    st.markdown(f'<div class="chart-panel-title">{title}</div>', unsafe_allow_html=True)
    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
        height=height,
    )


def _alert_item_html(alert: dict) -> str:
    icon, cls = ALERT_ICONS[alert["severity"]]
    return (
        f'<div class="alert-item">'
        f'<div class="alert-icon {cls}">{icon}</div>'
        f'<div><div class="alert-title">{alert["title"]}</div>'
        f'<div class="alert-detail">{alert["detail"]}</div></div>'
        f"</div>"
    )


def _alerts_panel_html(alerts: list[dict], title: str = "Alerts", *, fill_height: bool = False) -> str:
    items = "".join(_alert_item_html(alert) for alert in alerts)
    panel_class = "panel-card panel-card-fill" if fill_height else "panel-card"
    return f'<div class="{panel_class}"><div class="panel-title">{title}</div>{items}</div>'


def _hub_alert_item_html(alert: dict) -> str:
    icon, cls = ALERT_ICONS[alert["severity"]]
    return (
        f'<div class="alert-item alert-item-hub">'
        f'<div class="alert-icon {cls}">{icon}</div>'
        f'<div class="alert-body">'
        f'<div class="alert-head">'
        f'<div class="alert-title">{alert["title"]}</div>'
        f'<span class="alert-category">{alert["category"]}</span>'
        f"</div>"
        f'<div class="alert-detail">{alert["detail"]}</div>'
        f'<div class="alert-meta">{alert["source"]} · {alert["age"]} · {alert["status"]}</div>'
        f"</div></div>"
    )


def _hub_alerts_panel_html(alerts: list[dict], *, title: str = "Alert Feed") -> str:
    if not alerts:
        body = (
            '<p style="color:#94a3b8;font-size:0.88rem;margin:8px 0 0;">'
            "No alerts match the current filters.</p>"
        )
    else:
        body = "".join(_hub_alert_item_html(alert) for alert in alerts)
    return f'<div class="panel-card"><div class="panel-title">{title}</div>{body}</div>'


def _delta_class(delta: str) -> str:
    """Green for + deltas, red for − deltas."""
    return "negative" if delta.strip().startswith("-") else "positive"


def render_kpi_row(kpis: list[dict] | None = None) -> None:
    kpis = kpis or get_kpi_metrics()
    cols = st.columns(6)
    for col, kpi in zip(cols, kpis):
        delta_class = _delta_class(kpi["delta"])
        col.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-inner">
                    <div class="kpi-label">{kpi['label'].upper()}</div>
                    <div class="kpi-scope">({kpi['context']})</div>
                    <div class="kpi-value">{kpi['value']}</div>
                    <div class="kpi-footer">
                        <span class="kpi-delta {delta_class}">{kpi['delta']}</span>
                        <span class="kpi-footer-text">{kpi['footer']}</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)


def render_overview() -> None:
    render_kpi_row()

    col_vol, col_wf, col_risk = st.columns([2.2, 1.1, 1])

    with col_vol:
        render_chart_panel(
            "Claims Volume",
            claims_volume_chart(get_claims_volume(), height=320),
            key="overview_claims_volume",
        )

    with col_wf:
        render_chart_panel(
            "Workflow Efficiency",
            workflow_donut(get_workflow_efficiency(), height=320),
            key="overview_workflow",
        )

    with col_risk:
        fraud = get_fraud_metrics()
        signals = get_risk_signals()
        signals_html = ""
        for sig in signals:
            sev = "severity-high" if sig["severity"] == "high" else "severity-medium"
            signals_html += (
                f'<div class="risk-signal">'
                f'<span>{sig["name"]}</span>'
                f'<span class="severity-dot {sev}"></span>'
                f"</div>"
            )
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-title">Risk &amp; Fraud</div>
                <div class="fraud-metric">
                    <div class="fraud-metric-label">Potential Fraud</div>
                    <span class="fraud-metric-value">{fraud['potential_fraud']['value']}</span>
                    <span class="fraud-metric-delta"> {fraud['potential_fraud']['delta']}</span>
                </div>
                <div class="fraud-metric">
                    <div class="fraud-metric-label">High Risk Claims</div>
                    <span class="fraud-metric-value">{fraud['high_risk']['value']}</span>
                    <span class="fraud-metric-delta"> {fraud['high_risk']['delta']}</span>
                </div>
                <div style="margin-top:14px; font-size:0.9rem; color:#e8edf5; font-weight:600;">Risk Signals</div>
                {signals_html}
            </div>
            """,
            unsafe_allow_html=True,
        )
        sp1, sp2 = st.columns(2)
        sp1.plotly_chart(
            sparkline(fraud["potential_fraud"]["sparkline"], height=36),
            use_container_width=True,
            config={"displayModeBar": False},
            key="overview_sparkline_fraud",
        )
        sp2.plotly_chart(
            sparkline(fraud["high_risk"]["sparkline"], height=36),
            use_container_width=True,
            config={"displayModeBar": False},
            key="overview_sparkline_risk",
        )

    col_lob, col_cycle, col_alerts = st.columns([2.2, 1.1, 1])

    with col_lob:
        render_chart_panel(
            "Claims by Line of Business",
            lob_horizontal_bar(get_lob_claims(), height=320),
            key="overview_lob",
        )

    with col_cycle:
        render_chart_panel(
            "Cycle Time Trend (Days)",
            cycle_time_line(get_cycle_time_trend(), height=320),
            key="overview_cycle",
        )

    with col_alerts:
        st.markdown(_alerts_panel_html(get_alerts(), fill_height=True), unsafe_allow_html=True)

    st.markdown(inject_viewport_fit_script(), unsafe_allow_html=True)
    st.markdown(inject_chart_row_equalizer_script(), unsafe_allow_html=True)


def render_claims() -> None:
    render_kpi_row(get_claims_kpi_metrics())

    st.markdown('<div class="section-title">Claims Operations</div>', unsafe_allow_html=True)
    chart_h = 260
    ops_r1_l, ops_r1_r = st.columns(2)
    with ops_r1_l:
        render_chart_panel(
            "Open Claims Aging",
            open_claims_aging_chart(get_open_claims_aging(), height=chart_h),
            key="claims_aging",
        )
    with ops_r1_r:
        render_chart_panel(
            "Claims by Status",
            claims_status_bar_chart(get_claims_by_status(), height=chart_h),
            key="claims_status",
        )

    ops_r2_l, ops_r2_r = st.columns(2)
    with ops_r2_l:
        render_chart_panel(
            "Claim Amount Distribution",
            claim_amount_distribution_chart(get_claim_amount_distribution(), height=chart_h),
            key="claims_amount_dist",
        )
    with ops_r2_r:
        st.markdown(
            _alerts_panel_html(get_claims_attention_items(), title="Claims Requiring Attention"),
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title">Trends &amp; Geography</div>', unsafe_allow_html=True)
    trend_l, trend_r = st.columns([1.5, 1])
    with trend_l:
        render_chart_panel(
            "Claims Volume by Day",
            claims_volume_chart(get_claims_volume(), height=300),
            key="claims_volume",
        )
    with trend_r:
        render_chart_panel(
            "Claims by Region",
            claims_by_region_chart(get_claims_by_region(), height=300),
            key="claims_region",
        )

    st.markdown('<div class="section-title">Segmentation</div>', unsafe_allow_html=True)
    seg_l, seg_r = st.columns(2)
    with seg_l:
        render_chart_panel(
            "Claims by Line of Business — Count &amp; Value",
            lob_count_value_chart(get_lob_claims(), height=300),
            key="claims_lob_value",
        )
    with seg_r:
        render_chart_panel(
            "Claims by Claim Type",
            claims_by_type_chart(get_claims_by_type(), height=300),
            key="claims_type",
        )

    render_table_panel(
        "Claims Register (200 records)",
        style_claims_table(get_vehicle_claims_sample()),
        height=380,
    )


def render_workflow_kpi_row() -> None:
    cols = st.columns(5)
    for col, kpi in zip(cols, get_workflow_kpis()):
        col.markdown(
            f"""
            <div class="workflow-kpi-card" style="--wf-accent: {kpi['accent']};">
                <div class="workflow-kpi-label">{kpi['label']}</div>
                <div class="workflow-kpi-value">{kpi['value']}</div>
                <div class="workflow-kpi-desc">{kpi['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)


def render_workflows() -> None:
    render_workflow_kpi_row()

    chart_h = 320
    st.markdown('<div class="section-title">Workflow Diagnostics</div>', unsafe_allow_html=True)
    diag_l, diag_r = st.columns(2)
    with diag_l:
        render_chart_panel(
            "Workflow Stage Funnel",
            workflow_stage_funnel_chart(get_workflow_stage_funnel(), height=chart_h),
            key="wf_stage_funnel",
        )
    with diag_r:
        render_chart_panel(
            "Queue Depth by Workflow Stage",
            workflow_queue_depth_chart(get_workflow_queue_depth(), height=chart_h),
            key="wf_queue_depth",
        )

    st.markdown('<div class="section-title">Throughput &amp; Queue Risk</div>', unsafe_allow_html=True)
    thru_l, thru_r = st.columns(2)
    with thru_l:
        render_chart_panel(
            "Workflow Throughput by Week",
            workflow_throughput_trend_chart(get_workflow_throughput_trend(), height=chart_h),
            key="wf_throughput",
        )
    with thru_r:
        render_chart_panel(
            "Queue Aging &amp; SLA Risk by Stage",
            workflow_queue_sla_chart(get_workflow_queue_sla_risk(), height=chart_h),
            key="wf_queue_sla",
        )

    st.markdown('<div class="section-title">Volume &amp; Outcomes</div>', unsafe_allow_html=True)
    vol_l, vol_r = st.columns(2)
    with vol_l:
        render_chart_panel(
            "Workflow Volume by Product Scheme",
            workflow_scheme_bar_chart(get_workflow_by_scheme(), height=chart_h),
            key="wf_scheme_bar",
        )
    with vol_r:
        render_chart_panel(
            "Claims by Outcome Type",
            workflow_outcome_bar_chart(get_workflow_by_outcome(), height=chart_h),
            key="wf_outcome_bar",
        )

    st.markdown(
        _alerts_panel_html(get_workflow_priority_workbasket(), title="Priority Workbasket"),
        unsafe_allow_html=True,
    )


def _fraud_signals_panel_html(signals: list[dict]) -> str:
    rows = ""
    for sig in signals:
        sev = "severity-high" if sig["severity"] == "high" else "severity-medium"
        rows += (
            f'<div class="risk-signal">'
            f'<div><span>{sig["name"]}</span>'
            f'<div class="alert-detail">{sig["flagged"]} flagged · {sig["exposure"]} · {sig["trend"]}</div></div>'
            f'<span class="severity-dot {sev}"></span>'
            f"</div>"
        )
    return f'<div class="panel-card"><div class="panel-title">Active Risk Signals</div>{rows}</div>'


def render_fraud_kpi_row() -> None:
    cols = st.columns(6)
    for col, kpi in zip(cols, get_fraud_kpis()):
        col.markdown(
            f"""
            <div class="workflow-kpi-card" style="--wf-accent: {kpi['accent']};">
                <div class="workflow-kpi-label">{kpi['label']}</div>
                <div class="workflow-kpi-value">{kpi['value']}</div>
                <div class="workflow-kpi-desc">{kpi['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)


def render_fraud() -> None:
    render_fraud_kpi_row()

    chart_h = 300
    st.markdown('<div class="section-title">Investigation Command</div>', unsafe_allow_html=True)
    cmd_l, cmd_r = st.columns(2)
    with cmd_l:
        render_chart_panel(
            "Investigation Pipeline",
            fraud_funnel_chart(get_fraud_investigation_funnel(), height=chart_h),
            key="fraud_funnel",
        )
    with cmd_r:
        render_table_panel(
            "Top Fraud Drivers",
            style_fraud_drivers_table(get_fraud_top_drivers()),
            height=chart_h,
        )

    ops_l, ops_r = st.columns(2)
    with ops_l:
        render_chart_panel(
            "Investigation Aging",
            fraud_investigation_aging_chart(get_fraud_investigation_aging(), height=260),
            key="fraud_investigation_aging",
        )
    with ops_r:
        render_chart_panel(
            "Signal Strength vs Threshold",
            fraud_signal_threshold_chart(get_fraud_signal_radar(), height=260),
            key="fraud_signal_threshold",
        )

    st.markdown('<div class="section-title">Exposure &amp; Geography</div>', unsafe_allow_html=True)
    exp_l, exp_r = st.columns(2)
    with exp_l:
        render_chart_panel(
            "Fraud Exposure by Claim Type",
            fraud_exposure_bar_chart(get_fraud_exposure_by_type(), height=chart_h),
            key="fraud_exposure_bar",
        )
    with exp_r:
        render_chart_panel(
            "Regional Risk Heatmap",
            fraud_heatmap_chart(get_fraud_risk_heatmap(), height=chart_h),
            key="fraud_heatmap",
        )

    st.markdown('<div class="section-title">Risk Prioritisation</div>', unsafe_allow_html=True)
    risk_l, risk_r = st.columns(2)
    with risk_l:
        render_chart_panel(
            "Claim Amount vs Risk Score",
            fraud_scatter_chart(get_fraud_amount_scatter(), height=chart_h),
            key="fraud_scatter",
        )
    with risk_r:
        render_chart_panel(
            "Weekly Detection Outcomes &amp; Confirmed Rate",
            fraud_detection_trend_chart(get_fraud_detection_trend(), height=chart_h),
            key="fraud_detection_trend",
        )

    flagged_df = get_fraud_flagged_claims()
    render_table_panel(
        f"Flagged Vehicle Claims — Investigation Workbench ({len(flagged_df)})",
        style_fraud_claims_table(flagged_df),
        height=380,
    )

    st.markdown(_fraud_signals_panel_html(get_fraud_active_signals_detail()), unsafe_allow_html=True)


def _compact_html(html: str) -> str:
    """Collapse multiline HTML so markdown does not treat indented lines as code blocks."""
    return "".join(line.strip() for line in dedent(html).splitlines() if line.strip())


def _render_html(html: str) -> None:
    """Render raw HTML without markdown treating indented blocks as code."""
    st.markdown(_compact_html(html), unsafe_allow_html=True)


def _geo_map_legend_html() -> str:
    return dedent(
        """
        <div class="geo-map-legend">
            <div class="geo-map-legend-title">Map Legend</div>
            <div class="geo-legend-items">
                <span><i class="geo-swatch geo-swatch-cyan"></i>Cyan = accident-led</span>
                <span><i class="geo-swatch geo-swatch-amber"></i>Amber = elevated risk</span>
                <span><i class="geo-swatch geo-swatch-red"></i>Red = fraud / critical</span>
                <span><i class="geo-swatch geo-swatch-purple"></i>Purple = emerging</span>
                <span><i class="geo-bubble geo-bubble-sm"></i>&lt;250</span>
                <span><i class="geo-bubble geo-bubble-md"></i>250–750</span>
                <span><i class="geo-bubble geo-bubble-lg"></i>750+ claims</span>
                <span class="geo-legend-note">Bubble size = volume · Halo = region risk layer</span>
            </div>
        </div>
        """
    ).strip()


def _geo_hotspot_detail_html(detail: dict) -> str:
    emerging = (
        '<span class="geo-status-badge geo-status-new">Emerging</span>'
        if detail.get("emerging")
        else ""
    )
    status_class = {
        "Critical": "geo-status-critical",
        "Rising": "geo-status-rising",
        "New": "geo-status-new",
        "Stable": "geo-status-stable",
    }.get(detail["status"], "geo-status-stable")
    return dedent(
        f"""
        <div class="geo-hotspot-detail">
            <div class="geo-hotspot-detail-header">
                <span class="geo-hotspot-detail-title">Selected Hotspot: {detail['area']}</span>
                <span class="geo-status-badge {status_class}">{detail['status']}</span>
                {emerging}
            </div>
            <div class="geo-hotspot-grid">
                <div><span class="geo-detail-label">Risk score</span><span class="geo-detail-value">{detail['risk_score']}</span></div>
                <div><span class="geo-detail-label">Claims</span><span class="geo-detail-value">{detail['claims']:,}</span></div>
                <div><span class="geo-detail-label">Fraud flags</span><span class="geo-detail-value">{detail['fraud_flags']}</span></div>
                <div><span class="geo-detail-label">Accident claims</span><span class="geo-detail-value">{detail['accident_claims']:,}</span></div>
                <div><span class="geo-detail-label">Exposure</span><span class="geo-detail-value">£{detail['exposure'] / 1000:,.0f}k</span></div>
                <div><span class="geo-detail-label">Avg claim amount</span><span class="geo-detail-value">£{detail['avg_claim_amount']:,}</span></div>
                <div><span class="geo-detail-label">Top claim type</span><span class="geo-detail-value">{detail['top_claim_type']}</span></div>
                <div><span class="geo-detail-label">Main fraud signal</span><span class="geo-detail-value">{detail['main_fraud_signal']}</span></div>
                <div><span class="geo-detail-label">Trend</span><span class="geo-detail-value">{detail['trend']}</span></div>
            </div>
            <div class="geo-risk-composition">
                <div class="geo-detail-label">Risk Composition</div>
                <div class="geo-composition-bar">
                    <div class="geo-composition-accident" style="width:{detail['accident_pct']}%;"></div>
                    <div class="geo-composition-fraud" style="width:{detail['fraud_pct']}%;"></div>
                </div>
                <div class="geo-composition-labels">
                    <span>Accident risk: {detail['accident_pct']}%</span>
                    <span>Fraud risk: {detail['fraud_pct']}%</span>
                </div>
            </div>
            <div class="geo-recommended-action">
                <span class="geo-detail-label">Recommended action</span>
                <span>{detail['recommended_action']}</span>
            </div>
        </div>
        """
    ).strip()


def _geo_emerging_panel_html(signals: list[dict], title: str = "Emerging Risk Signals") -> str:
    items = ""
    for signal in signals:
        icon, cls = ALERT_ICONS[signal["severity"]]
        label = signal.get("severity_label", signal["severity"].title())
        label_cls = {
            "Critical": "geo-severity-critical",
            "Warning": "geo-severity-warning",
            "Monitor": "geo-severity-monitor",
        }.get(label, "geo-severity-monitor")
        items += (
            f'<div class="alert-item">'
            f'<div class="alert-icon {cls}">{icon}</div>'
            f'<div><div class="alert-title">'
            f'<span class="geo-severity-tag {label_cls}">{label}</span> — {signal["title"]}'
            f"</div>"
            f'<div class="alert-detail">{signal["detail"]}</div></div>'
            f"</div>"
        )
    return f'<div class="panel-card"><div class="panel-title">{title}</div>{items}</div>'


def render_geo_kpi_row() -> None:
    cols = st.columns(5)
    for col, kpi in zip(cols, get_geo_kpis()):
        col.markdown(
            f"""
            <div class="workflow-kpi-card" style="--wf-accent: {kpi['accent']};">
                <div class="workflow-kpi-label">{kpi['label']}</div>
                <div class="workflow-kpi-value">{kpi['value']}</div>
                <div class="workflow-kpi-desc">{kpi['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)


def render_geo() -> None:
    render_geo_kpi_row()

    f1, _ = st.columns([1.2, 3])
    with f1:
        risk_layer = st.selectbox(
            "Risk layer",
            list(GEO_LAYERS.keys()),
            index=0,
            label_visibility="collapsed",
        )

    layer_col = GEO_LAYERS[risk_layer]
    map_title = GEO_MAP_TITLES.get(risk_layer, risk_layer)
    regions = get_geo_regions()
    cities = get_geo_city_hotspots()
    hotspots = get_geo_top_hotspots(limit=10)
    table_h = 300
    hotspot_detail_h = 430
    selectbox_h = 44
    map_legend_h = 76
    section_gap = 12
    map_h = table_h + selectbox_h + hotspot_detail_h + section_gap * 2 - map_legend_h

    map_col, table_col = st.columns([2.3, 1])
    with map_col:
        title_col, info_col = st.columns([5, 1])
        with title_col:
            st.markdown(
                f'<div class="chart-panel-title">UK Risk Hotspot Map — {map_title}</div>',
                unsafe_allow_html=True,
            )
        with info_col:
            with st.popover("ℹ️ Methodology"):
                st.markdown(GEO_METHODOLOGY)
        _render_html(_geo_map_legend_html())
        deck = build_uk_risk_deck(regions, cities, layer_col=layer_col, height=map_h)
        st.pydeck_chart(deck, use_container_width=True, height=map_h, key=f"geo_uk_map_{layer_col}")
    with table_col:
        render_table_panel("Top Risk Hotspots", style_hotspots_table(hotspots), height=table_h)
        hotspot_names = hotspots["area"].tolist()
        selected_area = st.selectbox(
            "Inspect hotspot",
            hotspot_names,
            index=0,
            label_visibility="collapsed",
        )
        detail = get_geo_hotspot_detail(selected_area)
        if detail:
            _render_html(_geo_hotspot_detail_html(detail))

    st.markdown('<div class="section-title">Trends &amp; Emerging Risk</div>', unsafe_allow_html=True)
    bot_l, bot_m, bot_r = st.columns(3)
    with bot_l:
        render_chart_panel(
            "Hotspot Risk Trend",
            geo_risk_trend_chart(get_geo_risk_trend(), height=280),
            key="geo_risk_trend",
        )
    with bot_m:
        render_chart_panel(
            "Hotspot Risk by Claim Type",
            geo_hotspots_by_type_chart(get_geo_hotspots_by_type(), height=280),
            key="geo_by_type",
        )
    with bot_r:
        st.markdown(_geo_emerging_panel_html(get_geo_emerging_signals()), unsafe_allow_html=True)


def render_analytics_kpi_row() -> None:
    cols = st.columns(5)
    for col, kpi in zip(cols, get_analytics_kpis()):
        col.markdown(
            f"""
            <div class="workflow-kpi-card" style="--wf-accent: {kpi['accent']};">
                <div class="workflow-kpi-label">{kpi['label']}</div>
                <div class="workflow-kpi-value">{kpi['value']}</div>
                <div class="workflow-kpi-desc">{kpi['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)


def _analytics_insights_panel_html(insights: list[dict], title: str = "Key Analytical Insights") -> str:
    items = ""
    for insight in insights:
        icon, cls = ALERT_ICONS[insight["severity"]]
        items += (
            f'<div class="alert-item">'
            f'<div class="alert-icon {cls}">{icon}</div>'
            f'<div><div class="alert-title">{insight["title"]}</div>'
            f'<div class="alert-detail">{insight["detail"]}</div></div>'
            f"</div>"
        )
    return f'<div class="panel-card"><div class="panel-title">{title}</div>{items}</div>'


def render_analytics() -> None:
    render_analytics_kpi_row()

    f1, f2, f3, f4, f5 = st.columns(5)
    with f1:
        st.selectbox(
            "Date range",
            ["Last 30 Days", "Last 7 Days", "Last 90 Days", "YTD"],
            index=0,
            label_visibility="collapsed",
            key="analytics_filter_date",
        )
    with f2:
        st.selectbox(
            "Claim type",
            ["All Types", "Collision", "Theft", "Glass", "Liability", "Comprehensive"],
            label_visibility="collapsed",
            key="analytics_filter_claim_type",
        )
    with f3:
        st.selectbox(
            "Region",
            ["All Regions", "London", "South East", "Midlands", "North West", "Scotland", "Wales"],
            label_visibility="collapsed",
            key="analytics_filter_region",
        )
    with f4:
        st.selectbox(
            "Risk band",
            ["All Risk Bands", "Low", "Medium", "High", "Critical"],
            label_visibility="collapsed",
            key="analytics_filter_risk_band",
        )
    with f5:
        st.selectbox(
            "Status",
            ["All Statuses", "Open", "Under Review", "Awaiting Docs", "Escalated"],
            label_visibility="collapsed",
            key="analytics_filter_status",
        )

    st.markdown('<div class="analytics-panel-gap" aria-hidden="true"></div>', unsafe_allow_html=True)

    scatter_h = 900
    table_h = 300
    row_h = 340
    trend_h = 340

    _analytics_section("Risk Prioritisation", first=True)
    render_analytics_chart_panel(
        "Claim Amount vs Risk Score",
        analytics_scatter_chart(get_analytics_scatter(), height=scatter_h),
        key="analytics_scatter",
    )
    st.markdown('<div class="analytics-panel-gap" aria-hidden="true"></div>', unsafe_allow_html=True)
    risk_df = get_highest_risk_open_cases()
    render_analytics_table_panel(
        f"Highest-Risk Open Cases ({len(risk_df)})",
        style_analytics_risk_table(risk_df),
        height=table_h,
    )

    _analytics_section("Cost &amp; Severity Analysis")
    cost_l, cost_m, cost_r = st.columns(3, gap="large")
    with cost_l:
        render_analytics_chart_panel(
            "Claim Amount Distribution",
            analytics_amount_distribution_chart(get_analytics_amount_distribution(), height=row_h),
            key="analytics_amount_dist",
        )
    with cost_m:
        render_analytics_chart_panel(
            "Claim Severity Distribution by Type",
            severity_by_claim_type_chart(get_severity_by_claim_type(), height=row_h),
            key="analytics_severity_box",
        )
    with cost_r:
        render_analytics_chart_panel(
            "Open Claims by Age &amp; Risk Band",
            open_claims_age_risk_chart(get_open_claims_age_risk(), height=row_h),
            key="analytics_age_risk",
        )

    _analytics_section("Accident &amp; Fraud Drivers")
    driver_l, driver_m, driver_r = st.columns(3, gap="large")
    with driver_l:
        render_analytics_filtered_chart_panel(
            "Accident Pattern — Day &amp; Time",
            lambda metric: accident_heatmap_chart(get_accident_heatmap(), metric=metric, height=row_h),
            key_prefix="analytics_accident_heatmap",
            filter_options=["Claim volume", "Avg severity", "Fraud-flagged accidents"],
            filter_key="analytics_accident_metric",
        )
    with driver_m:
        render_analytics_chart_panel(
            "Fraud Signal Contribution",
            fraud_signal_contribution_chart(get_fraud_signal_contribution(), height=row_h),
            key="analytics_fraud_signals",
        )
    with driver_r:
        render_analytics_filtered_chart_panel(
            "Risk by Segment",
            lambda segment: risk_by_segment_chart(get_risk_by_segment(segment), height=row_h),
            key_prefix="analytics_segment",
            filter_options=ANALYTICS_SEGMENTS,
            filter_key="analytics_filter_segment",
        )

    _analytics_section("Trends &amp; Insights")
    trend_l, trend_r = st.columns([2.1, 1], gap="large")
    with trend_l:
        render_analytics_chart_panel(
            "Claims Analytics Trend",
            analytics_trend_chart(get_analytics_trend(), height=trend_h),
            key="analytics_trend",
        )
    with trend_r:
        st.markdown(_analytics_insights_panel_html(get_analytics_insights()), unsafe_allow_html=True)


def render_alerts_kpi_row(alerts: list[dict]) -> None:
    cols = st.columns(4)
    for col, kpi in zip(cols, get_alerts_hub_kpis(alerts)):
        col.markdown(
            f"""
            <div class="workflow-kpi-card" style="--wf-accent: {kpi['accent']};">
                <div class="workflow-kpi-label">{kpi['label']}</div>
                <div class="workflow-kpi-value">{kpi['value']}</div>
                <div class="workflow-kpi-desc">{kpi['description']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)


def render_alerts() -> None:
    """Unified alerts hub — aggregates feeds from every dashboard module."""
    all_alerts = get_unified_alerts()
    render_alerts_kpi_row(all_alerts)

    filter_l, filter_r, _ = st.columns([1, 1, 2])
    with filter_l:
        severity = st.selectbox(
            "Severity",
            SEVERITY_FILTER_OPTIONS,
            key="alerts_severity_filter",
        )
    with filter_r:
        category = st.selectbox(
            "Category",
            ("All categories",) + ALERT_CATEGORIES,
            key="alerts_category_filter",
        )

    filtered = filter_alerts(all_alerts, severity=severity, category=category)
    st.caption(
        f"Showing **{len(filtered)}** of **{len(all_alerts)}** alerts · "
        "sourced from Overview, Claims, Workflows, Fraud, Geo, and Analytics"
    )

    feed_col, chart_col = st.columns([2.1, 1], gap="large")
    with feed_col:
        st.markdown(
            _hub_alerts_panel_html(filtered, title="Alert Feed"),
            unsafe_allow_html=True,
        )
    with chart_col:
        render_chart_panel(
            "Alerts by Category",
            alerts_by_category_chart(get_alerts_by_category(filtered)),
            key="alerts_by_category",
        )
        render_chart_panel(
            "Alerts by Severity",
            alerts_by_severity_chart(get_alerts_by_severity(filtered)),
            key="alerts_by_severity",
        )


def _reports_stat_card(label: str, value: str, *, subtitle: str = "") -> str:
    sub = f'<div class="workflow-kpi-desc">{subtitle}</div>' if subtitle else ""
    return (
        f'<div class="workflow-kpi-card" style="--wf-accent: #00aaff;">'
        f'<div class="workflow-kpi-label">{label}</div>'
        f'<div class="workflow-kpi-value">{value}</div>'
        f"{sub}</div>"
    )


def render_reports() -> None:
    """Export dashboard mock claims and generate a prioritised open-claims report."""
    st.markdown('<div class="section-title">Extract Data</div>', unsafe_allow_html=True)

    try:
        data = get_claims_export_data()
        if data.empty:
            st.warning("No claims records available for export.")
            return

        export_df = dataframe_for_export_csv(data)
        claims_excel_df = dataframe_for_export_excel(data)
        mgmt_report_df = build_management_report(data, format_gbp_values=False)
        claims_excel = claims_to_excel_bytes(claims_excel_df)
        mgmt_excel = management_report_to_excel_bytes(mgmt_report_df)
        xlsx_mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

        st.caption(
            f"**{len(export_df):,}** claims · **{len(export_df.columns)}** columns · "
            "Source: vehicle claims sample used across Overview, Claims, and Analytics"
        )

        file_size_mb = len(claims_excel) / (1024 * 1024)
        if file_size_mb > 10:
            st.warning(f"Export is about {file_size_mb:.1f} MB. Download may take a moment.")

        dl_full, dl_mgmt = st.columns(2)
        with dl_full:
            st.download_button(
                label="Download claims export",
                data=claims_excel,
                file_name=safe_export_filename("IMBA_claims_export", "xlsx"),
                mime=xlsx_mime,
                key="reports_download_claims_xlsx",
                type="primary",
                use_container_width=True,
            )
        with dl_mgmt:
            st.download_button(
                label="Generate management report",
                data=mgmt_excel,
                file_name=safe_export_filename("IMBA_open_claims_report", "xlsx"),
                mime=xlsx_mime,
                key="reports_download_mgmt_report",
                type="primary",
                use_container_width=True,
            )

        st.caption(
            f"Management report: **{len(mgmt_report_df):,}** open claims · sorted by risk score and amount. "
            "Excel export includes blue headers, zebra stripes, and auto-fit columns."
        )

        render_table_panel("Claims Export Preview", export_df, height=520)

        st.markdown('<div class="section-title">Dataset Statistics</div>', unsafe_allow_html=True)
        open_claims, closed_claims = split_open_closed_claims(data)
        overall_rate, filled_cells, total_cells = completion_rate(data)
        open_rate, _, _ = completion_rate(open_claims)
        closed_rate, _, _ = completion_rate(closed_claims)
        memory_mb = data.memory_usage(deep=True).sum() / (1024 * 1024)
        high_risk = int((data["Risk Score"] >= 75).sum()) if "Risk Score" in data.columns else 0
        fraud_flagged = int((data["Fraud Flag"] == "Yes").sum()) if "Fraud Flag" in data.columns else 0

        s1, s2, s3, s4 = st.columns(4)
        with s1:
            st.markdown(
                _reports_stat_card("Total Claims", f"{len(data):,}", subtitle="Vehicle claims sample"),
                unsafe_allow_html=True,
            )
        with s2:
            st.markdown(
                _reports_stat_card("Open Claims", f"{len(open_claims):,}", subtitle=f"{open_rate:.1f}% field completion"),
                unsafe_allow_html=True,
            )
        with s3:
            st.markdown(
                _reports_stat_card("High Risk (75+)", f"{high_risk:,}", subtitle=f"{fraud_flagged:,} fraud-flagged"),
                unsafe_allow_html=True,
            )
        with s4:
            st.markdown(
                _reports_stat_card("Completion", f"{overall_rate:.1f}%", subtitle=f"{memory_mb:.2f} MB · {filled_cells:,}/{total_cells:,} cells"),
                unsafe_allow_html=True,
            )

        st.markdown('<div class="kpi-row-gap" aria-hidden="true"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Open vs Closed</div>', unsafe_allow_html=True)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(
                _reports_stat_card("Open", f"{len(open_claims):,}", subtitle="Excludes settled / closed"),
                unsafe_allow_html=True,
            )
        with c2:
            st.markdown(
                _reports_stat_card("Closed / Settled", f"{len(closed_claims):,}", subtitle=f"{closed_rate:.1f}% field completion"),
                unsafe_allow_html=True,
            )
        with c3:
            st.markdown(
                _reports_stat_card("Report Rows", f"{len(mgmt_report_df):,}", subtitle="Open claims in management report"),
                unsafe_allow_html=True,
            )

    except Exception as exc:
        st.error(f"An error occurred while loading the export table: {exc}")
        st.info("Please try again or contact support if the issue persists.")


def _sidebar_brand_html() -> str:
    b64 = base64.b64encode(LOGO_PATH.read_bytes()).decode("ascii")
    return (
        f'<div class="sidebar-brand">'
        f'<img src="data:image/png;base64,{b64}" alt="IMBA Dynamics" class="sidebar-logo-img" />'
        f"</div>"
    )


# ── App entry ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IMBA Dynamics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(inject_css(), unsafe_allow_html=True)

with st.sidebar:
    st.markdown(_sidebar_brand_html(), unsafe_allow_html=True)

    nav_icons = {
        "Overview": "◉",
        "Claims": "◎",
        "Workflows": "↻",
        "Risk & Fraud": "⚠",
        "Geographic Intelligence": "⌖",
        "Analytics": "▦",
        "Reports": "☰",
        "Alerts": "🔔",
    }
    page = st.radio(
        "Navigation",
        list(nav_icons.keys()),
        index=0,
        format_func=lambda x: f"  {nav_icons[x]}  {x}",
    )

    st.markdown(
        """
        <div class="refresh-badge">
            <span class="pulse-dot"></span>
            Data refreshed <b>2 min ago</b>
        </div>
        """,
        unsafe_allow_html=True,
    )

hdr_left, hdr_right = st.columns([3, 2])
with hdr_left:
    st.markdown(
        f"""
        <div class="dash-header">
            <div>
                <div class="brand-title">{page}</div>
                <div class="brand-sub">{PAGE_SUBTITLES.get(page, PAGE_SUBTITLES['Overview'])}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with hdr_right:
    c1, c2, c3, c4 = st.columns([2, 0.4, 0.4, 0.5])
    with c1:
        st.selectbox(
            "Date range",
            ["Last 30 Days", "Last 7 Days", "Last 90 Days", "YTD"],
            label_visibility="collapsed",
            key="header_date_range",
        )
    with c2:
        st.markdown('<div class="header-pill" style="text-align:center">🔍</div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="header-pill" style="text-align:center">🔔</div>', unsafe_allow_html=True)
    with c4:
        st.markdown('<div class="avatar" style="margin:auto">CN</div>', unsafe_allow_html=True)

if page == "Overview":
    render_overview()
elif page == "Claims":
    render_claims()
elif page == "Workflows":
    render_workflows()
elif page == "Risk & Fraud":
    render_fraud()
elif page == "Geographic Intelligence":
    render_geo()
elif page == "Analytics":
    render_analytics()
elif page == "Reports":
    render_reports()
elif page == "Alerts":
    render_alerts()
else:
    st.markdown(
        '<div class="panel-card"><div class="panel-title">Coming Soon</div>'
        f"<p style='color:#e8edf5'>The <b>{page}</b> module is a placeholder in this demo. "
        "Switch to <b>Overview</b>, <b>Claims</b>, <b>Workflows</b>, <b>Risk & Fraud</b>, "
        "<b>Geographic Intelligence</b>, <b>Analytics</b>, <b>Reports</b>, or <b>Alerts</b> "
        "to explore live views.</p></div>",
        unsafe_allow_html=True,
    )
