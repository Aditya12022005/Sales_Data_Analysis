"""
Enterprise UI design system for MarginFlow — Order-to-Cash & Discount Control Analytics.
Styled after SAP Fiori Horizon / SAP Analytics Cloud light enterprise patterns.
"""

from html import escape
import streamlit as st

PALETTE = {
    "shell_bg": "#F5F6F7",
    "surface": "#FFFFFF",
    "surface_alt": "#FAFBFB",
    "border": "#E4E7EC",
    "border_strong": "#D0D5DD",
    "ink": "#1D2D3E",
    "ink_secondary": "#475467",
    "ink_muted": "#667085",
    "brand": "#0070F2",
    "brand_dark": "#0057C2",
    "brand_soft": "#EBF3FF",
    "navy": "#142436",
    "positive": "#107E3E",
    "positive_bg": "#ECF7F0",
    "negative": "#BB0000",
    "negative_bg": "#FDECEC",
    "warning": "#C25E00",
    "warning_bg": "#FEF4E6",
    "neutral_bg": "#F2F4F7",
    "accent_violet": "#5D36FF",
    "accent_teal": "#07838F",
    "grid": "#ECEEF2",
    "series": [
        "#0070F2",
        "#107E3E",
        "#5D36FF",
        "#E9730C",
        "#07838F",
        "#5B738B",
        "#BB0000",
    ],
}

PLOTLY_CONFIG = {
    "displayModeBar": "hover",
    "displaylogo": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}

LOGO_SVG = """<svg width="28" height="28" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg"><rect width="28" height="28" rx="6" fill="#0070F2"/><path d="M6.5 18.5L11 13.5L14.5 16.5L21.5 9.5" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="21.5" cy="9.5" r="2" fill="#FFFFFF"/><rect x="6" y="20.5" width="16" height="1.8" rx="0.9" fill="#9BC6FF"/></svg>"""

SHELL_ICON_SVG = """<svg width="16" height="16" viewBox="0 0 16 16" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="1.5" y="7.5" width="3" height="7" rx="0.8" fill="#0070F2"/><rect x="6.5" y="4.5" width="3" height="10" rx="0.8" fill="#0070F2" fill-opacity="0.72"/><rect x="11.5" y="1.5" width="3" height="13" rx="0.8" fill="#107E3E"/></svg>"""


def inject_global_css():
    """Injects the SAP Horizon inspired stylesheet into the Streamlit app."""
    css = """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --font-sans: 'Inter', '72', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
    --bg-canvas: #F5F6F7;
    --bg-surface: #FFFFFF;
    --border-subtle: #E4E7EC;
    --border-strong: #D0D5DD;
    --ink: #1D2D3E;
    --ink-secondary: #475467;
    --ink-muted: #667085;
    --brand: #0070F2;
    --brand-soft: #EBF3FF;
    --positive: #107E3E;
    --positive-bg: #ECF7F0;
    --negative: #BB0000;
    --negative-bg: #FDECEC;
    --warning: #C25E00;
    --warning-bg: #FEF4E6;
}

html, body, [class*="css"] {
    font-family: var(--font-sans) !important;
    color: var(--ink);
}

.stApp {
    background-color: var(--bg-canvas) !important;
}

/* Keep sidebar toggle reachable while removing heavy chrome */
header[data-testid="stHeader"] {
    background: transparent !important;
    height: 2.6rem !important;
}
#MainMenu, footer, [data-testid="stStatusWidget"] {
    visibility: hidden !important;
    height: 0 !important;
}
.stDeployButton, [data-testid="stAppDeployButton"] {
    display: none !important;
}

/* Main content container */
.block-container {
    max-width: 1440px !important;
    padding-top: 1.4rem !important;
    padding-bottom: 2.5rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
}

/* Sidebar shell */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid var(--border-subtle) !important;
    width: 272px !important;
}
section[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.1rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}

/* Sidebar brand block */
.sb-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 2px 14px 2px;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 14px;
}
.sb-brand-title {
    font-size: 14.5px;
    font-weight: 700;
    color: #142436;
    line-height: 1.2;
    letter-spacing: -0.01em;
}
.sb-brand-sub {
    font-size: 11px;
    font-weight: 500;
    color: var(--ink-muted);
    margin-top: 2px;
    letter-spacing: 0.01em;
}
.sb-section-label {
    font-size: 10.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--ink-muted);
    margin: 14px 0 6px 2px;
}
.sb-divider {
    border: none;
    border-top: 1px solid var(--border-subtle);
    margin: 14px 0 10px 0;
}
.sb-meta {
    background: #F8F9FB;
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    padding: 10px 12px;
    margin-top: 12px;
}
.sb-meta-row {
    display: flex;
    justify-content: space-between;
    font-size: 11.5px;
    color: var(--ink-secondary);
    padding: 2.5px 0;
}
.sb-meta-row strong {
    color: var(--ink);
    font-weight: 600;
    font-variant-numeric: tabular-nums;
}

/* Clean enterprise sidebar navigation */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 3px !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-left: 3px solid transparent !important;
    border-radius: 6px !important;
    padding: 8px 10px !important;
    margin: 0 !important;
    transition: background-color 0.12s ease, border-color 0.12s ease !important;
    cursor: pointer !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background: #F5F7FA !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
    display: none !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label p {
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #344054 !important;
    margin: 0 !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    background: var(--brand-soft) !important;
    border-left: 3px solid var(--brand) !important;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
    color: var(--brand) !important;
    font-weight: 600 !important;
}

/* Sidebar filter labels */
section[data-testid="stSidebar"] .stSelectbox label p {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: var(--ink-secondary) !important;
}
section[data-testid="stSidebar"] .stSelectbox > div > div {
    border-radius: 6px !important;
    border-color: var(--border-strong) !important;
    background-color: #FFFFFF !important;
    font-size: 12.5px !important;
    min-height: 36px !important;
}
section[data-testid="stSidebar"] .stSelectbox {
    margin-bottom: -6px !important;
}

/* Top shell header bar */
.shell-bar {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 16px;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 16px;
    flex-wrap: wrap;
}
.shell-crumb {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--ink-muted);
    margin-bottom: 4px;
}
.shell-title {
    font-size: 22px;
    font-weight: 700;
    color: #142436;
    letter-spacing: -0.02em;
    line-height: 1.25;
    margin: 0;
}
.shell-sub {
    font-size: 13px;
    color: var(--ink-secondary);
    margin-top: 3px;
    line-height: 1.4;
}
.shell-badges {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
    justify-content: flex-end;
    padding-top: 2px;
}
.shell-pill {
    display: inline-flex;
    align-items: center;
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
    background: #F2F4F7;
    color: #344054;
    border: 1px solid #E4E7EC;
    white-space: nowrap;
}
.shell-pill-brand {
    background: var(--brand-soft);
    color: var(--brand);
    border-color: #C7DFFE;
}

/* Enterprise KPI cards */
.kpi-card {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-top: 3px solid var(--kpi-accent, #0070F2);
    border-radius: 8px;
    padding: 14px 16px 13px 16px;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04);
    height: 100%;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
.kpi-card:hover {
    box-shadow: 0 3px 10px rgba(16, 24, 40, 0.07);
    border-color: #D0D5DD;
}
.kpi-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--ink-muted);
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 24px;
    font-weight: 700;
    color: #142436;
    letter-spacing: -0.02em;
    line-height: 1.15;
    font-variant-numeric: tabular-nums;
    margin-bottom: 8px;
}
.kpi-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    flex-wrap: wrap;
}
.kpi-delta {
    display: inline-flex;
    align-items: center;
    padding: 2px 7px;
    border-radius: 4px;
    font-size: 11px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
}
.kpi-delta-positive { background: var(--positive-bg); color: var(--positive); }
.kpi-delta-negative { background: var(--negative-bg); color: var(--negative); }
.kpi-delta-warning  { background: var(--warning-bg);  color: var(--warning); }
.kpi-delta-neutral  { background: #F2F4F7; color: #475467; }
.kpi-note {
    font-size: 11px;
    color: var(--ink-muted);
    white-space: nowrap;
}

/* Insight summary strip */
.insight-strip {
    background: #FFFFFF;
    border: 1px solid var(--border-subtle);
    border-left: 3px solid var(--brand);
    border-radius: 6px;
    padding: 10px 14px;
    margin: 12px 0 16px 0;
    font-size: 12.5px;
    color: var(--ink-secondary);
    line-height: 1.45;
}
.insight-strip strong {
    color: #142436;
    font-weight: 600;
}

/* Card wrappers using Streamlit's bordered containers */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
    padding: 14px 16px 10px 16px !important;
    box-shadow: 0 1px 2px rgba(16, 24, 40, 0.04) !important;
}

/* Section headers inside cards */
.sec-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 12px;
    padding-bottom: 10px;
    margin-bottom: 6px;
    border-bottom: 1px solid #F0F2F5;
}
.sec-title {
    font-size: 14px;
    font-weight: 700;
    color: #142436;
    letter-spacing: -0.01em;
    line-height: 1.25;
}
.sec-sub {
    font-size: 12px;
    color: var(--ink-muted);
    margin-top: 2px;
}
.sec-tag {
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #475467;
    background: #F2F4F7;
    border: 1px solid #E4E7EC;
    border-radius: 4px;
    padding: 2px 7px;
    white-space: nowrap;
}

/* Result highlight box for ML predictions */
.result-panel {
    background: #F8FAFC;
    border: 1px solid #D0DDF0;
    border-left: 4px solid var(--brand);
    border-radius: 8px;
    padding: 16px 18px;
    margin-top: 12px;
}
.result-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--ink-muted);
}
.result-value {
    font-size: 28px;
    font-weight: 700;
    color: #142436;
    font-variant-numeric: tabular-nums;
    margin: 4px 0 6px 0;
}
.result-meta {
    font-size: 12px;
    color: var(--ink-secondary);
}

/* Tabs styled as Horizon underline tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 20px !important;
    border-bottom: 1px solid var(--border-subtle) !important;
    padding-bottom: 0 !important;
    margin-bottom: 14px !important;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    padding: 8px 2px 10px 2px !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    color: var(--ink-muted) !important;
    height: auto !important;
}
.stTabs [aria-selected="true"] {
    color: var(--brand) !important;
    border-bottom: 2px solid var(--brand) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    display: none !important;
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
    border-radius: 6px !important;
    font-size: 12.5px !important;
    font-weight: 600 !important;
    border: 1px solid var(--border-strong) !important;
    background-color: #FFFFFF !important;
    color: var(--ink) !important;
    padding: 6px 14px !important;
    transition: all 0.12s ease !important;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: var(--brand) !important;
    color: var(--brand) !important;
    background-color: var(--brand-soft) !important;
}
.stButton > button[kind="primary"] {
    background-color: var(--brand) !important;
    border-color: var(--brand) !important;
    color: #FFFFFF !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #0057C2 !important;
    border-color: #0057C2 !important;
    color: #FFFFFF !important;
}

/* Tables / DataFrames */
div[data-testid="stDataFrame"] {
    border: 1px solid var(--border-subtle) !important;
    border-radius: 8px !important;
    overflow: hidden !important;
}

/* Inline alert styling */
.stAlert {
    border-radius: 8px !important;
    font-size: 13px !important;
}

/* Subtle horizontal spacing helper */
.spacer-sm { height: 10px; }
.spacer-md { height: 16px; }
.page-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    border-top: 1px solid var(--border-subtle);
    margin-top: 22px;
    padding-top: 10px;
    font-size: 11.5px;
    color: var(--ink-muted);
    flex-wrap: wrap;
    gap: 8px;
}

/* Input labels */
.stNumberInput label p, .stSlider label p, .stSelectbox label p, .stTextInput label p {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: var(--ink-secondary) !important;
}
</style>"""
    st.markdown(css, unsafe_allow_html=True)


def render_sidebar_brand(title="MarginFlow", subtitle="Order-to-Cash Analytics"):
    st.sidebar.markdown(
        f'<div class="sb-brand">{LOGO_SVG}<div><div class="sb-brand-title">{escape(title)}</div>'
        f'<div class="sb-brand-sub">{escape(subtitle)}</div></div></div>',
        unsafe_allow_html=True,
    )


def render_sidebar_section(label):
    st.sidebar.markdown(f'<div class="sb-section-label">{escape(label)}</div>', unsafe_allow_html=True)


def render_sidebar_meta(rows):
    items = "".join(
        f'<div class="sb-meta-row"><span>{escape(str(k))}</span><strong>{escape(str(v))}</strong></div>'
        for k, v in rows
    )
    st.sidebar.markdown(f'<div class="sb-meta">{items}</div>', unsafe_allow_html=True)


def render_shell_bar(breadcrumb, title, subtitle, badges=None):
    pills = ""
    if badges:
        for text, is_brand in badges:
            cls = "shell-pill shell-pill-brand" if is_brand else "shell-pill"
            pills += f'<span class="{cls}">{escape(str(text))}</span>'
    html = (
        f'<div class="shell-bar">'
        f'<div>'
        f'<div class="shell-crumb">{SHELL_ICON_SVG}<span>{escape(breadcrumb)}</span></div>'
        f'<h1 class="shell-title">{escape(title)}</h1>'
        f'<div class="shell-sub">{escape(subtitle)}</div>'
        f'</div>'
        f'<div class="shell-badges">{pills}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_kpi_card(label, value, delta_text="", delta_tone="neutral", footnote="", accent="#0070F2"):
    tone_cls = f"kpi-delta kpi-delta-{delta_tone}"
    delta_html = f'<span class="{tone_cls}">{escape(delta_text)}</span>' if delta_text else ""
    foot_html = f'<span class="kpi-note">{escape(footnote)}</span>' if footnote else ""
    footer = f'<div class="kpi-footer">{delta_html}{foot_html}</div>' if (delta_html or foot_html) else ""
    html = (
        f'<div class="kpi-card" style="--kpi-accent:{accent};">'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-value">{escape(value)}</div>'
        f'{footer}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_section_header(title, subtitle="", tag=""):
    sub_html = f'<div class="sec-sub">{escape(subtitle)}</div>' if subtitle else ""
    tag_html = f'<span class="sec-tag">{escape(tag)}</span>' if tag else ""
    html = (
        f'<div class="sec-head">'
        f'<div><div class="sec-title">{escape(title)}</div>{sub_html}</div>'
        f'{tag_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_insight_strip(text_html):
    st.markdown(f'<div class="insight-strip">{text_html}</div>', unsafe_allow_html=True)


def render_result_panel(label, value, meta_text):
    html = (
        f'<div class="result-panel">'
        f'<div class="result-label">{escape(label)}</div>'
        f'<div class="result-value">{escape(value)}</div>'
        f'<div class="result-meta">{escape(meta_text)}</div>'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_page_footer(left_text, right_text):
    html = f'<div class="page-footer"><span>{escape(left_text)}</span><span>{escape(right_text)}</span></div>'
    st.markdown(html, unsafe_allow_html=True)


def style_plotly_fig(
    fig,
    height=340,
    show_legend=True,
    legend_pos="top",
    xaxis_title="",
    yaxis_title="",
    yaxis_prefix="",
    yaxis_suffix="",
    yaxis_format=None,
    hovermode="x unified",
    margin=None,
):
    """Apply consistent SAP Horizon enterprise formatting to any Plotly figure."""
    if legend_pos == "top":
        legend_cfg = dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11.5, color=PALETTE["ink_secondary"]),
            bgcolor="rgba(0,0,0,0)",
            title=dict(text=""),
        )
    elif legend_pos == "right":
        legend_cfg = dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02,
            font=dict(size=11.5, color=PALETTE["ink_secondary"]),
            bgcolor="rgba(0,0,0,0)",
            title=dict(text=""),
        )
    else:
        legend_cfg = dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            xanchor="center",
            x=0.5,
            font=dict(size=11.5, color=PALETTE["ink_secondary"]),
            bgcolor="rgba(0,0,0,0)",
            title=dict(text=""),
        )

    default_margin = dict(l=12, r=12, t=32 if (show_legend and legend_pos == "top") else 16, b=16)
    if margin:
        default_margin.update(margin)

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        height=height,
        margin=default_margin,
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=PALETTE["ink"]),
        showlegend=show_legend,
        legend=legend_cfg,
        hovermode=hovermode,
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            bordercolor=PALETTE["border_strong"],
            font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=PALETTE["ink"]),
        ),
        xaxis=dict(
            title=dict(text=xaxis_title, font=dict(size=11.5, color=PALETTE["ink_muted"])),
            showgrid=False,
            linecolor=PALETTE["border"],
            linewidth=1,
            tickfont=dict(size=11, color=PALETTE["ink_muted"]),
            zeroline=False,
        ),
        yaxis=dict(
            title=dict(text=yaxis_title, font=dict(size=11.5, color=PALETTE["ink_muted"])),
            showgrid=True,
            gridcolor=PALETTE["grid"],
            gridwidth=1,
            zeroline=True,
            zerolinecolor=PALETTE["border_strong"],
            zerolinewidth=1,
            linecolor="rgba(0,0,0,0)",
            tickfont=dict(size=11, color=PALETTE["ink_muted"]),
            tickprefix=yaxis_prefix,
            ticksuffix=yaxis_suffix,
            tickformat=yaxis_format,
        ),
    )
    return fig
