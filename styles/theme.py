"""Custom CSS theme for IMBA Dynamics dashboard."""

from data.mock_data import COLORS


def inject_css() -> str:
    c = COLORS
    return f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {{
        --bg: {c['bg']};
        --card: {c['card']};
        --card-border: {c['card_border']};
        --card-grad-start: {c['card_grad_start']};
        --card-grad-end: {c['card_grad_end']};
        --accent: {c['accent']};
        --accent-glow: {c['accent_glow']};
        --text: {c['text']};
        --text-muted: {c['text_muted']};
        --positive: {c['positive']};
        --negative: {c['negative']};
        --warning: {c['warning']};
        --dash-col-gap: 14px;
        --dash-row-gap: 18px;
        --kpi-row-gap: 16px;
        --page-header-gap: 28px;
    }}

    /* Hide Streamlit chrome */
    #MainMenu, footer, header {{ visibility: hidden; }}
    .stApp {{
        background: radial-gradient(ellipse at 20% 0%, #1a2840 0%, var(--bg) 45%, #0d121c 100%);
        font-family: 'Inter', sans-serif;
        font-size: 15px;
        color: var(--text);
    }}
    section[data-testid="stMain"] {{
        font-size: 15px;
        color: var(--text);
    }}
    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 0.25rem !important;
        max-width: 100% !important;
    }}
    section.main > div {{
        padding-bottom: 0 !important;
    }}
    [data-testid="stAppViewContainer"] {{
        min-height: 100vh;
    }}
    [data-testid="stVerticalBlock"] {{
        gap: var(--dash-row-gap) !important;
    }}
    [data-testid="stVerticalBlock"]:has(> .element-container .chart-panel-title):has(> .element-container [data-testid="stPlotlyChart"]),
    [data-testid="stVerticalBlock"]:has(> .element-container .chart-panel-title):has(> .element-container [data-testid="stDataFrame"]),
    [data-testid="stVerticalBlock"]:has(> .element-container [data-testid="stHorizontalBlock"] .chart-panel-title):has(> .element-container [data-testid="stPlotlyChart"]) {{
        gap: 0 !important;
    }}
    [data-testid="stHorizontalBlock"] {{
        gap: var(--dash-col-gap) !important;
        align-items: stretch !important;
    }}
    section.main [data-testid="stHorizontalBlock"] .element-container,
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"] .element-container {{
        margin-bottom: 0 !important;
        padding-bottom: 0 !important;
    }}
    .kpi-row-gap {{
        display: block;
        height: var(--kpi-row-gap);
        min-height: var(--kpi-row-gap);
        margin: 0;
        padding: 0;
    }}
    [data-testid="stPlotlyChart"] {{
        margin-bottom: 0 !important;
        margin-top: 0 !important;
        padding-top: 0 !important;
        overflow: visible !important;
    }}
    [data-testid="stPlotlyChart"] > div {{
        margin-bottom: 0 !important;
        margin-top: 0 !important;
        padding-top: 0 !important;
        overflow: visible !important;
    }}
    [data-testid="stPlotlyChart"] .js-plotly-plot,
    [data-testid="stPlotlyChart"] .plot-container {{
        overflow: visible !important;
    }}
    section.main .element-container:has(.chart-panel-title) + .element-container:has([data-testid="stDataFrame"]) [data-testid="stDataFrame"],
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) + .element-container:has([data-testid="stDataFrame"]) [data-testid="stDataFrame"] {{
        margin-top: 0 !important;
        padding-top: 0 !important;
    }}
    iframe[title="streamlit_plotly_events.streamlit_plotly_events"] {{
        margin-bottom: 0 !important;
    }}

    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #151b28 0%, #111722 100%);
        border-right: 1px solid var(--card-border);
        width: 290px !important;
        min-width: 290px !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {{
        padding-top: 0 !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stVerticalBlock"]:first-of-type {{
        gap: 0 !important;
    }}
    section[data-testid="stSidebar"] .stRadio > label {{
        display: none;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] {{
        gap: 4px;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        background: transparent;
        border-radius: 8px;
        padding: 10px 14px;
        color: #ffffff !important;
        font-weight: 500;
        border: 1px solid transparent;
        transition: all 0.2s ease;
        width: 100%;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label span,
    section[data-testid="stSidebar"] div[role="radiogroup"] label div {{
        color: #ffffff !important;
        font-weight: 500;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background: rgba(0, 170, 255, 0.1);
        color: #ffffff !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover span,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover div {{
        color: #ffffff !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
        background: rgba(0, 170, 255, 0.18) !important;
        border-color: rgba(0, 170, 255, 0.45) !important;
        color: var(--accent-glow) !important;
        font-weight: 600;
        box-shadow: 0 0 20px rgba(0, 170, 255, 0.2);
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] span,
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] div,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) span,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) div {{
        color: var(--accent-glow) !important;
        font-weight: 600;
    }}
    /* Hide default radio circles — nav uses full-row highlight instead */
    section[data-testid="stSidebar"] div[role="radiogroup"] label input[type="radio"] {{
        display: none;
    }}

    /* KPI cards */
    [data-testid="stColumn"] [data-testid="stMarkdownContainer"]:has(.kpi-card),
    [data-testid="column"] [data-testid="stMarkdownContainer"]:has(.kpi-card) {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    [data-testid="stColumn"] [data-testid="stMarkdownContainer"]:has(.kpi-card) p,
    [data-testid="column"] [data-testid="stMarkdownContainer"]:has(.kpi-card) p {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    .kpi-card {{
        background: linear-gradient(160deg, var(--card-grad-start) 0%, var(--card-grad-end) 100%);
        border: 1px solid var(--card-border);
        border-radius: 14px;
        padding: 18px 16px 16px;
        box-shadow: 0 6px 28px rgba(0, 0, 0, 0.35),
                    inset 0 1px 0 rgba(255, 255, 255, 0.06);
        transition: box-shadow 0.3s ease, border-color 0.3s ease;
        min-height: 168px;
        height: 100%;
        position: relative;
        overflow: hidden;
        margin: 0 !important;
        display: flex;
        align-items: center;
        justify-content: center;
        text-align: center;
    }}
    .kpi-card::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--accent-glow) 0%, var(--accent) 55%, #4db8ff 100%);
        box-shadow: 0 0 16px rgba(0, 212, 255, 0.45);
    }}
    .kpi-card:hover {{
        border-color: rgba(0, 170, 255, 0.28);
        box-shadow: 0 8px 36px rgba(0, 0, 0, 0.45),
                    0 0 28px rgba(0, 170, 255, 0.14),
                    inset 0 1px 0 rgba(255, 255, 255, 0.06);
    }}
    .kpi-inner {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 4px;
        width: 100%;
    }}
    .kpi-label {{
        color: var(--text);
        font-size: 0.9rem;
        font-weight: 600;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        line-height: 1.25;
        margin: 0;
    }}
    .kpi-scope {{
        color: var(--text);
        font-size: 0.82rem;
        font-weight: 500;
        letter-spacing: 0.02em;
        margin: 0 0 10px 0;
        line-height: 1.3;
    }}
    .kpi-value {{
        color: var(--text);
        font-size: 2.5rem;
        font-weight: 700;
        line-height: 1.05;
        letter-spacing: -0.02em;
        margin: 0 0 10px 0;
    }}
    .kpi-footer {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: center;
        gap: 6px;
        margin-top: 2px;
    }}
    .kpi-delta {{
        font-size: 0.88rem;
        font-weight: 600;
    }}
    .kpi-delta.positive {{ color: var(--positive); }}
    .kpi-delta.negative {{ color: var(--negative); }}
    .kpi-footer-text {{
        color: var(--text);
        font-size: 0.82rem;
        font-weight: 500;
        line-height: 1.35;
    }}
    .kpi-sub {{
        color: var(--text-muted);
        font-size: 0.7rem;
        margin-top: 2px;
    }}

    /* Workflow KPI cards — accent top border */
    .workflow-kpi-card {{
        background: linear-gradient(145deg, var(--card-grad-start) 0%, var(--card-grad-end) 100%);
        border: 1px solid var(--card-border);
        border-radius: 12px;
        padding: 16px 18px 14px;
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.35),
                    inset 0 1px 0 rgba(255, 255, 255, 0.05);
        height: 100%;
        text-align: center;
        position: relative;
        overflow: hidden;
        transition: box-shadow 0.3s ease, border-color 0.3s ease;
    }}
    .workflow-kpi-card:hover {{
        border-color: rgba(0, 170, 255, 0.25);
        box-shadow: 0 4px 32px rgba(0, 0, 0, 0.5),
                    0 0 24px rgba(0, 170, 255, 0.12),
                    inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }}
    .workflow-kpi-card::before {{
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: var(--wf-accent, var(--accent-glow));
        box-shadow: 0 0 12px var(--wf-accent, var(--accent-glow));
    }}
    .workflow-kpi-label {{
        color: var(--text);
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 10px;
    }}
    .workflow-kpi-value {{
        color: var(--text);
        font-size: 2.15rem;
        font-weight: 700;
        line-height: 1;
        margin-bottom: 8px;
    }}
    .workflow-kpi-desc {{
        color: var(--text);
        font-size: 0.82rem;
        line-height: 1.35;
    }}
    .section-title {{
        color: var(--text);
        font-size: 1.1rem;
        font-weight: 700;
        margin: 6px 0 10px 2px;
        letter-spacing: 0.01em;
    }}

    /* Panel cards */
    .panel-card {{
        background: linear-gradient(145deg, var(--card-grad-start), var(--card-grad-end));
        border: 1px solid var(--card-border);
        border-radius: 14px;
        padding: 16px 16px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35),
                    inset 0 1px 0 rgba(255, 255, 255, 0.03);
        height: 100%;
        min-height: 100%;
        display: flex;
        flex-direction: column;
        margin: 0 !important;
    }}
    .panel-card-fill {{
        min-height: var(--chart-row-height, 300px);
    }}
    .panel-title {{
        color: var(--text);
        font-size: 1.05rem;
        font-weight: 600;
        margin: 0 0 14px 0;
        line-height: 1.45;
        letter-spacing: 0.01em;
    }}
    .chart-panel-title {{
        color: var(--text);
        font-size: 1.05rem;
        font-weight: 600;
        margin: 0;
        padding: 0;
        line-height: 1.45;
        letter-spacing: 0.01em;
    }}
    section.main .element-container:has(.chart-panel-title),
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) {{
        background: linear-gradient(145deg, var(--card-grad-start), var(--card-grad-end)) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 14px 14px 0 0 !important;
        border-bottom: none !important;
        padding: 14px 16px 8px 16px !important;
        margin-bottom: 0 !important;
        box-shadow: none !important;
        overflow: visible !important;
    }}
    section.main [data-testid="stHorizontalBlock"]:has(.chart-panel-title),
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.chart-panel-title) {{
        background: linear-gradient(145deg, var(--card-grad-start), var(--card-grad-end)) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 14px 14px 0 0 !important;
        border-bottom: none !important;
        padding: 14px 16px 8px 16px !important;
        margin-bottom: 0 !important;
        align-items: center !important;
    }}
    section.main [data-testid="stHorizontalBlock"]:has(.chart-panel-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.chart-panel-title) + .element-container:has([data-testid="stPlotlyChart"]) {{
        background: linear-gradient(145deg, var(--card-grad-start), var(--card-grad-end)) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 0 0 14px 14px !important;
        border-top: none !important;
        padding: 0 8px 14px 8px !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3),
                    inset 0 1px 0 rgba(255, 255, 255, 0.04) !important;
        overflow: visible !important;
    }}
    section.main .element-container:has(.chart-panel-title) [data-testid="stMarkdownContainer"],
    section.main .element-container:has(.chart-panel-title) [data-testid="stMarkdownContainer"] p,
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) [data-testid="stMarkdownContainer"],
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) [data-testid="stMarkdownContainer"] p {{
        margin: 0 !important;
        padding: 0 !important;
        overflow: visible !important;
        line-height: 1.45 !important;
    }}
    section.main .element-container:has(.panel-card) [data-testid="stMarkdownContainer"] p,
    section[data-testid="stMain"] .element-container:has(.panel-card) [data-testid="stMarkdownContainer"] p {{
        margin-top: 0 !important;
        overflow: visible !important;
    }}
    section.main .element-container:has(.panel-card),
    section[data-testid="stMain"] .element-container:has(.panel-card) {{
        overflow: visible !important;
    }}
    section.main .element-container:has(.chart-panel-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section.main .element-container:has(.chart-panel-title) + .element-container:has([data-testid="stDataFrame"]),
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) + .element-container:has([data-testid="stDataFrame"]) {{
        background: linear-gradient(145deg, var(--card-grad-start), var(--card-grad-end)) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 0 0 14px 14px !important;
        border-top: none !important;
        padding: 0 8px 14px 8px !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3),
                    inset 0 1px 0 rgba(255, 255, 255, 0.04) !important;
        flex: 1 1 auto !important;
        overflow: visible !important;
    }}
    section.main .element-container:has([data-testid="stHorizontalBlock"] .chart-panel-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section[data-testid="stMain"] .element-container:has([data-testid="stHorizontalBlock"] .chart-panel-title) + .element-container:has([data-testid="stPlotlyChart"]) {{
        background: linear-gradient(145deg, var(--card-grad-start), var(--card-grad-end)) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 0 0 14px 14px !important;
        border-top: none !important;
        padding: 0 8px 14px 8px !important;
        margin-top: 0 !important;
        margin-bottom: 0 !important;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3),
                    inset 0 1px 0 rgba(255, 255, 255, 0.04) !important;
        overflow: visible !important;
    }}
    section.main .element-container:has(.chart-panel-title) + .element-container [data-testid="stPlotlyChart"],
    section.main .element-container:has(.chart-panel-title) + .element-container [data-testid="stPlotlyChart"] > div,
    section.main .element-container:has(.chart-panel-title) + .element-container [data-testid="stPlotlyChart"] .js-plotly-plot,
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) + .element-container [data-testid="stPlotlyChart"],
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) + .element-container [data-testid="stPlotlyChart"] > div,
    section[data-testid="stMain"] .element-container:has(.chart-panel-title) + .element-container [data-testid="stPlotlyChart"] .js-plotly-plot {{
        background: transparent !important;
        background-color: transparent !important;
    }}
    section.main [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {{
        display: flex !important;
        flex-direction: column !important;
        align-self: stretch !important;
    }}
    section.main [data-testid="stHorizontalBlock"] [data-testid="stColumn"] > div,
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] > div {{
        flex: 1 1 auto !important;
        display: flex !important;
        flex-direction: column !important;
        gap: 0 !important;
    }}
    section.main [data-testid="stHorizontalBlock"] [data-testid="stColumn"] [data-testid="stHorizontalBlock"],
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"] [data-testid="stColumn"] [data-testid="stHorizontalBlock"] {{
        gap: 8px !important;
        margin-top: 8px !important;
    }}

    /* Header */
    section.main [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"]:first-of-type,
    section[data-testid="stMain"] [data-testid="stVerticalBlock"] > [data-testid="stHorizontalBlock"]:first-of-type {{
        align-items: flex-start !important;
    }}
    [data-testid="stMarkdownContainer"]:has(.dash-header) {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    [data-testid="stMarkdownContainer"]:has(.dash-header) p {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    .dash-header {{
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: 0;
        padding: 8px 0 var(--page-header-gap) 0;
    }}
    .brand-title {{
        font-size: 1.35rem;
        font-weight: 700;
        color: var(--text);
        letter-spacing: -0.02em;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }}
    .brand-sub {{
        font-size: 0.9rem;
        color: var(--text);
        margin: 0;
        line-height: 1.35;
    }}
    .header-actions {{
        display: flex;
        align-items: center;
        gap: 12px;
    }}
    .header-pill {{
        background: var(--card);
        border: 1px solid var(--card-border);
        border-radius: 8px;
        padding: 6px 14px;
        color: var(--text);
        font-size: 0.88rem;
    }}
    .avatar {{
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background: linear-gradient(135deg, var(--accent), #0066aa);
        box-shadow: 0 0 16px rgba(0, 170, 255, 0.4);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-weight: 600;
        font-size: 0.85rem;
    }}

    /* Sidebar brand */
    section[data-testid="stSidebar"] .element-container:has(.sidebar-brand),
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.sidebar-brand) {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]:has(.sidebar-brand) p {{
        margin: 0 !important;
        padding: 0 !important;
    }}
    .sidebar-brand {{
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 0 4px 22px 4px;
        border-bottom: 1px solid var(--card-border);
        margin-bottom: 16px;
        text-align: center;
        box-sizing: border-box;
    }}
    .sidebar-logo-img {{
        display: block;
        width: 100%;
        max-width: 100%;
        height: auto;
        margin: 0 auto;
        object-fit: contain;
    }}
    .refresh-badge {{
        margin-top: 28px;
        padding: 10px 12px;
        background: rgba(34, 197, 94, 0.08);
        border: 1px solid rgba(34, 197, 94, 0.2);
        border-radius: 8px;
        font-size: 0.82rem;
        color: var(--text);
    }}
    .pulse-dot {{
        display: inline-block;
        width: 8px;
        height: 8px;
        background: var(--positive);
        border-radius: 50%;
        margin-right: 6px;
        box-shadow: 0 0 8px var(--positive);
        animation: pulse 2s infinite;
    }}
    @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.4; }}
    }}

    /* Fraud mini metrics */
    .fraud-metric {{
        background: rgba(0, 170, 255, 0.04);
        border: 1px solid rgba(0, 170, 255, 0.1);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 10px;
    }}
    .fraud-metric-label {{
        color: var(--text);
        font-size: 0.85rem;
        margin-bottom: 4px;
    }}
    .fraud-metric-value {{
        color: var(--text);
        font-size: 1.45rem;
        font-weight: 700;
    }}
    .fraud-metric-delta {{
        color: var(--accent-glow);
        font-size: 0.85rem;
        font-weight: 600;
    }}

    /* Risk signals */
    .risk-signal {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px solid rgba(30, 38, 54, 0.6);
        font-size: 0.9rem;
        color: var(--text);
    }}
    .risk-signal:last-child {{ border-bottom: none; }}
    .severity-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
    }}
    .severity-high {{
        background: var(--negative);
        box-shadow: 0 0 8px rgba(239, 68, 68, 0.6);
    }}
    .severity-medium {{
        background: var(--warning);
        box-shadow: 0 0 8px rgba(245, 158, 11, 0.5);
    }}

    /* Alerts */
    .alert-item {{
        display: flex;
        gap: 10px;
        padding: 10px 0;
        border-bottom: 1px solid rgba(30, 38, 54, 0.5);
        align-items: flex-start;
    }}
    .alert-item:last-child {{ border-bottom: none; }}
    .alert-icon {{
        width: 28px;
        height: 28px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.85rem;
        flex-shrink: 0;
    }}
    .alert-critical {{
        background: rgba(239, 68, 68, 0.15);
        color: var(--negative);
        box-shadow: 0 0 12px rgba(239, 68, 68, 0.2);
    }}
    .alert-warning {{
        background: rgba(245, 158, 11, 0.15);
        color: var(--warning);
    }}
    .alert-caution {{
        background: rgba(251, 191, 36, 0.12);
        color: #fbbf24;
    }}
    .alert-title {{
        color: var(--text);
        font-size: 0.92rem;
        font-weight: 600;
    }}
    .alert-detail {{
        color: var(--text);
        font-size: 0.84rem;
        margin-top: 2px;
    }}
    .alert-item-hub .alert-body {{
        flex: 1;
        min-width: 0;
    }}
    .alert-head {{
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 10px;
    }}
    .alert-category {{
        flex-shrink: 0;
        font-size: 0.68rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        color: var(--accent-glow);
        background: rgba(0, 212, 255, 0.1);
        border: 1px solid rgba(0, 212, 255, 0.22);
        border-radius: 999px;
        padding: 2px 8px;
        margin-top: 1px;
    }}
    .alert-meta {{
        color: var(--muted);
        font-size: 0.76rem;
        margin-top: 6px;
    }}

    /* Plotly chart container glow */
    .chart-glow {{
        border-radius: 12px;
        overflow: hidden;
    }}

    /* PyDeck map panel */
    .geo-map-caption {{
        color: var(--text);
        font-size: 0.8rem;
        margin: 6px 2px 0;
        opacity: 0.85;
    }}
    div[data-testid="stDeckGlJsonChart"] {{
        border: 1px solid var(--card-border) !important;
        border-radius: 12px !important;
        overflow: hidden;
    }}
    .geo-map-legend {{
        background: linear-gradient(135deg, rgba(34, 45, 63, 0.95), rgba(22, 30, 44, 0.95));
        border: 1px solid var(--card-border);
        border-radius: 10px;
        padding: 10px 14px;
        margin: 0 0 10px 0;
    }}
    .geo-map-legend-title {{
        color: var(--text);
        font-size: 0.82rem;
        font-weight: 700;
        margin-bottom: 8px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }}
    .geo-legend-items {{
        display: flex;
        flex-wrap: wrap;
        gap: 10px 16px;
        color: var(--text);
        font-size: 0.78rem;
    }}
    .geo-legend-items span {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        white-space: nowrap;
    }}
    .geo-legend-note {{
        opacity: 0.8;
        font-style: italic;
    }}
    .geo-swatch {{
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        flex-shrink: 0;
    }}
    .geo-swatch-cyan {{ background: #00d4ff; box-shadow: 0 0 8px rgba(0, 212, 255, 0.5); }}
    .geo-swatch-amber {{ background: #f59e0b; }}
    .geo-swatch-red {{ background: #ef4444; }}
    .geo-swatch-purple {{ background: #7c6df0; }}
    .geo-bubble {{
        display: inline-block;
        border-radius: 50%;
        background: rgba(0, 212, 255, 0.45);
        border: 1px solid rgba(232, 237, 245, 0.5);
        flex-shrink: 0;
    }}
    .geo-bubble-sm {{ width: 8px; height: 8px; }}
    .geo-bubble-md {{ width: 12px; height: 12px; }}
    .geo-bubble-lg {{ width: 16px; height: 16px; }}
    .geo-hotspot-detail {{
        background: linear-gradient(135deg, var(--card-grad-start), var(--card-grad-end));
        border: 1px solid var(--card-border);
        border-radius: 12px;
        padding: 14px 16px;
        margin-top: 10px;
    }}
    .geo-hotspot-detail-header {{
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px;
        margin-bottom: 12px;
    }}
    .geo-hotspot-detail-title {{
        color: var(--text);
        font-size: 0.95rem;
        font-weight: 700;
    }}
    .geo-hotspot-grid {{
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 8px 12px;
        margin-bottom: 12px;
    }}
    .geo-detail-label {{
        display: block;
        color: var(--text);
        opacity: 0.75;
        font-size: 0.72rem;
        margin-bottom: 2px;
    }}
    .geo-detail-value {{
        color: var(--text);
        font-size: 0.88rem;
        font-weight: 600;
    }}
    .geo-risk-composition {{
        margin-bottom: 12px;
    }}
    .geo-composition-bar {{
        display: flex;
        height: 8px;
        border-radius: 999px;
        overflow: hidden;
        background: rgba(30, 38, 54, 0.8);
        margin: 6px 0;
    }}
    .geo-composition-accident {{
        background: #00d4ff;
    }}
    .geo-composition-fraud {{
        background: #ef4444;
    }}
    .geo-composition-labels {{
        display: flex;
        justify-content: space-between;
        color: var(--text);
        font-size: 0.76rem;
        opacity: 0.9;
    }}
    .geo-recommended-action {{
        color: var(--text);
        font-size: 0.82rem;
        line-height: 1.45;
        padding-top: 8px;
        border-top: 1px solid rgba(42, 53, 72, 0.8);
    }}
    .geo-status-badge {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
        text-transform: uppercase;
    }}
    .geo-status-critical {{ background: rgba(239, 68, 68, 0.2); color: #ef4444; }}
    .geo-status-rising {{ background: rgba(245, 158, 11, 0.2); color: #f59e0b; }}
    .geo-status-new {{ background: rgba(0, 212, 255, 0.18); color: #00d4ff; }}
    .geo-status-stable {{ background: rgba(148, 163, 184, 0.15); color: #e8edf5; }}
    .geo-severity-tag {{
        font-weight: 700;
        margin-right: 4px;
    }}
    .geo-severity-critical {{ color: #ef4444; }}
    .geo-severity-warning {{ color: #f59e0b; }}
    .geo-severity-monitor {{ color: #fbbf24; }}

    /* Data tables — match dashboard dark theme */
    [data-testid="stDataFrame"],
    [data-testid="stDataFrameResizable"],
    [data-testid="stDataFrameGlideDataEditor"] {{
        background: var(--card) !important;
        border: 1px solid var(--card-border) !important;
        border-radius: 10px !important;
        overflow: hidden;
    }}
    [data-testid="stDataFrame"] > div,
    [data-testid="stDataFrameResizable"] > div {{
        background: var(--card) !important;
    }}
    [data-testid="stDataFrame"] canvas,
    [data-testid="stDataFrameResizable"] canvas {{
        color-scheme: dark;
    }}

    /* st.html panels — keep dark theme, no white iframe flash */
    div[data-testid="stHtml"] {{
        background: transparent !important;
    }}
    div[data-testid="stHtml"] iframe {{
        background: transparent !important;
        color-scheme: dark;
    }}

    /* Selectbox styling */
    div[data-baseweb="select"] > div {{
        background: var(--card) !important;
        border-color: var(--card-border) !important;
        border-radius: 8px !important;
        min-height: 36px !important;
    }}
    [data-testid="stSelectbox"] {{
        margin-bottom: 0 !important;
    }}

    /* Analytics page spacing */
    .analytics-section-gap {{
        height: 28px;
        min-height: 28px;
    }}
    .analytics-section-title {{
        margin: 0 0 20px 4px !important;
    }}
    .analytics-panel-gap {{
        height: 24px;
        min-height: 24px;
    }}
    section.main [data-testid="stHorizontalBlock"]:has(.analytics-chart-title),
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.analytics-chart-title) {{
        gap: 22px !important;
        margin-bottom: 6px !important;
    }}
    section.main .element-container:has(.analytics-chart-title),
    section[data-testid="stMain"] .element-container:has(.analytics-chart-title) {{
        padding: 18px 20px 12px 20px !important;
    }}
    section.main .element-container:has(.analytics-chart-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section.main .element-container:has(.analytics-chart-title) + .element-container:has([data-testid="stDataFrame"]),
    section[data-testid="stMain"] .element-container:has(.analytics-chart-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section[data-testid="stMain"] .element-container:has(.analytics-chart-title) + .element-container:has([data-testid="stDataFrame"]) {{
        padding: 8px 18px 18px 18px !important;
        margin-bottom: 10px !important;
        overflow: visible !important;
    }}
    section.main .element-container:has([data-testid="stHorizontalBlock"] .analytics-chart-title) + .element-container:has([data-testid="stPlotlyChart"]),
    section[data-testid="stMain"] .element-container:has([data-testid="stHorizontalBlock"] .analytics-chart-title) + .element-container:has([data-testid="stPlotlyChart"]) {{
        padding: 8px 18px 18px 18px !important;
        margin-bottom: 10px !important;
        overflow: visible !important;
    }}
    section.main .element-container:has(.analytics-chart-title) + .element-container [data-testid="stPlotlyChart"],
    section.main .element-container:has(.analytics-chart-title) + .element-container [data-testid="stPlotlyChart"] > div,
    section.main .element-container:has(.analytics-chart-title) + .element-container [data-testid="stPlotlyChart"] .js-plotly-plot,
    section[data-testid="stMain"] .element-container:has(.analytics-chart-title) + .element-container [data-testid="stPlotlyChart"],
    section[data-testid="stMain"] .element-container:has(.analytics-chart-title) + .element-container [data-testid="stPlotlyChart"] > div,
    section[data-testid="stMain"] .element-container:has(.analytics-chart-title) + .element-container [data-testid="stPlotlyChart"] .js-plotly-plot {{
        overflow: visible !important;
    }}
    section.main [data-testid="stHorizontalBlock"]:has(.analytics-chart-title),
    section[data-testid="stMain"] [data-testid="stHorizontalBlock"]:has(.analytics-chart-title) {{
        padding: 18px 20px 12px 20px !important;
    }}
    </style>
    """


def inject_chart_row_equalizer_script() -> str:
    """Match column heights within each side-by-side row (avoids title clipping)."""
    return """
    <script>
    (function () {
        function equalizeChartRows() {
            const main = document.querySelector("section.main")
                || document.querySelector('section[data-testid="stMain"]');
            if (!main) return;

            main.querySelectorAll('[data-testid="stHorizontalBlock"]').forEach((row) => {
                const columns = Array.from(row.querySelectorAll(':scope > [data-testid="stColumn"]'));
                if (columns.length < 2) return;

                columns.forEach((col) => {
                    col.style.minHeight = "";
                    col.querySelectorAll(".element-container").forEach((el) => {
                        el.style.minHeight = "";
                    });
                });

                const maxH = Math.max(...columns.map((col) => col.getBoundingClientRect().height));
                if (!maxH) return;
                columns.forEach((col) => { col.style.minHeight = maxH + "px"; });
            });
        }

        const run = () => setTimeout(equalizeChartRows, 500);
        run();
        window.addEventListener("resize", () => setTimeout(equalizeChartRows, 150));
    })();
    </script>
    """


def inject_viewport_fit_script() -> str:
    """Resize overview charts to fill the viewport without bottom gap."""
    return """
    <script>
    (function () {
        const RESERVED = 200;
        const SPARKLINE_INDICES = new Set([2, 3]);

        function fitOverviewCharts() {
            const main = document.querySelector("section.main");
            if (!main) return;

            const charts = Array.from(main.querySelectorAll('[data-testid="stPlotlyChart"]'));
            if (charts.length < 4) return;

            const vh = window.innerHeight;
            const rowHeight = Math.max(260, Math.floor((vh - RESERVED) / 2.1));

            document.documentElement.style.setProperty("--chart-row-height", rowHeight + "px");

            charts.forEach((wrapper, index) => {
                const plot = wrapper.querySelector(".js-plotly-plot");
                if (!plot) return;
                const target = SPARKLINE_INDICES.has(index) ? 48 : rowHeight;
                if (window.Plotly && plot.data) {
                    window.Plotly.relayout(plot, { height: target });
                } else {
                    plot.style.height = target + "px";
                }
            });

            main.querySelectorAll(".panel-card-fill").forEach((panel) => {
                panel.style.minHeight = rowHeight + 44 + "px";
            });
        }

        const run = () => setTimeout(fitOverviewCharts, 350);
        run();
        window.addEventListener("resize", () => setTimeout(fitOverviewCharts, 150));
    })();
    </script>
    """
