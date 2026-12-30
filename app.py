import os
import pickle
import sys
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

# Ensure src path is accessible
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from src.analytics import (
    calculate_cohort_retention,
    calculate_discount_impact,
    calculate_pareto_analysis,
    calculate_rfm,
    calculate_state_performance,
    simulate_discount_approval_rule,
)
from src.data_loader import load_superstore_data
from src.forecasting import (
    decompose_time_series,
    forecast_future_sales,
    get_monthly_sales_series,
)
from src.ui import (
    PALETTE,
    PLOTLY_CONFIG,
    inject_global_css,
    render_insight_strip,
    render_kpi_card,
    render_page_footer,
    render_result_panel,
    render_section_header,
    render_shell_bar,
    render_sidebar_brand,
    render_sidebar_meta,
    render_sidebar_section,
    style_plotly_fig,
)

# ---------------------------------------------------------
# Page Configuration & Design System
# ---------------------------------------------------------
st.set_page_config(
    page_title="MarginFlow | Order-to-Cash & Discount Control Analytics",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_global_css()


# ---------------------------------------------------------
# Data Loading & Helpers
# ---------------------------------------------------------
@st.cache_data
def get_data():
    return load_superstore_data("Superstore.xls")


@st.cache_resource
def get_model():
    model_path = "model_pipeline.pkl"
    if os.path.exists(model_path):
        with open(model_path, "rb") as f:
            return pickle.load(f)
    return None


def fmt_currency(val, compact=False):
    if pd.isna(val):
        return "$0"
    abs_val = abs(val)
    sign = "-" if val < 0 else ""
    if compact:
        if abs_val >= 1_000_000:
            return f"{sign}${abs_val / 1_000_000:.2f}M"
        if abs_val >= 1_000:
            return f"{sign}${abs_val / 1_000:.1f}K"
    return f"{sign}${abs_val:,.0f}"


def fmt_currency_exact(val):
    if pd.isna(val):
        return "$0.00"
    sign = "-" if val < 0 else ""
    return f"{sign}${abs(val):,.2f}"


def compute_yoy_deltas(raw_df, selected_year, selected_region, selected_segment, selected_category):
    """Compare the active year (or latest year when 'All' is selected) against the prior year."""
    scoped = raw_df.copy()
    if selected_region != "All":
        scoped = scoped[scoped["Region"] == selected_region]
    if selected_segment != "All":
        scoped = scoped[scoped["Segment"] == selected_segment]
    if selected_category != "All":
        scoped = scoped[scoped["Category"] == selected_category]

    years_avail = sorted(scoped["Year"].unique().tolist())
    if not years_avail:
        return None

    target_yr = max(years_avail) if selected_year == "All" else int(selected_year)
    prior_yr = target_yr - 1
    if prior_yr not in years_avail:
        return {"label": f"FY{target_yr} base period", "has_prior": False}

    cur = scoped[scoped["Year"] == target_yr]
    prv = scoped[scoped["Year"] == prior_yr]

    def pct(c, p):
        if p == 0:
            return None
        return ((c - p) / abs(p)) * 100.0

    cur_sales = cur["Sales"].sum()
    prv_sales = prv["Sales"].sum()
    cur_profit = cur["Profit"].sum()
    prv_profit = prv["Profit"].sum()
    cur_margin = (cur_profit / cur_sales * 100.0) if cur_sales > 0 else 0.0
    prv_margin = (prv_profit / prv_sales * 100.0) if prv_sales > 0 else 0.0
    cur_orders = cur["Order ID"].nunique()
    prv_orders = prv["Order ID"].nunique()
    cur_ship = cur["Shipping Days"].mean()
    prv_ship = prv["Shipping Days"].mean()

    return {
        "has_prior": True,
        "target_yr": target_yr,
        "prior_yr": prior_yr,
        "sales_pct": pct(cur_sales, prv_sales),
        "profit_pct": pct(cur_profit, prv_profit),
        "margin_pp": cur_margin - prv_margin,
        "orders_pct": pct(cur_orders, prv_orders),
        "ship_days_diff": cur_ship - prv_ship if (pd.notna(cur_ship) and pd.notna(prv_ship)) else None,
    }


def delta_badge(val, suffix="%", invert=False, ref_label=""):
    if val is None or pd.isna(val):
        return ("No prior data", "neutral")
    if abs(val) < 0.05:
        return (f"0.0{suffix} {ref_label}".strip(), "neutral")
    arrow = "+" if val > 0 else ""
    is_good = val < 0 if invert else val > 0
    tone = "positive" if is_good else "negative"
    return (f"{arrow}{val:.1f}{suffix} {ref_label}".strip(), tone)


def clean_feature_name(name):
    for prefix in ("Category_", "Sub-Category_", "Region_", "Ship Mode_", "Segment_"):
        if name.startswith(prefix):
            return f"{prefix[:-1]}: {name[len(prefix):]}"
    return name


raw_df = get_data()
model_payload = get_model()

# ---------------------------------------------------------
# Sidebar Shell & Global Filters
# ---------------------------------------------------------
render_sidebar_brand("MarginFlow", "Order-to-Cash Analytics")

NAV_PAGES = [
    "Executive Overview",
    "Margin & Discount Audit",
    "Customer Intelligence",
    "Demand Planning",
    "Revenue Simulator",
]

render_sidebar_section("Workspace")
page = st.sidebar.radio("Navigation", NAV_PAGES, label_visibility="collapsed")

st.sidebar.markdown('<hr class="sb-divider">', unsafe_allow_html=True)
render_sidebar_section("Global Filters")

if "f_year" not in st.session_state:
    st.session_state["f_year"] = "All"
if "f_region" not in st.session_state:
    st.session_state["f_region"] = "All"
if "f_segment" not in st.session_state:
    st.session_state["f_segment"] = "All"
if "f_category" not in st.session_state:
    st.session_state["f_category"] = "All"

years = ["All"] + sorted(raw_df["Year"].unique().tolist())
regions = ["All"] + sorted(raw_df["Region"].unique().tolist())
segments = ["All"] + sorted(raw_df["Segment"].unique().tolist())
categories = ["All"] + sorted(raw_df["Category"].unique().tolist())

selected_year = st.sidebar.selectbox("Fiscal Year", years, key="f_year")
selected_region = st.sidebar.selectbox("Sales Region", regions, key="f_region")
selected_segment = st.sidebar.selectbox("Customer Segment", segments, key="f_segment")
selected_category = st.sidebar.selectbox("Product Category", categories, key="f_category")

def reset_filters():
    for k in ("f_year", "f_region", "f_segment", "f_category"):
        st.session_state[k] = "All"


filters_active = any(v != "All" for v in (selected_year, selected_region, selected_segment, selected_category))
if filters_active:
    st.sidebar.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)
    st.sidebar.button("Reset All Filters", on_click=reset_filters, width="stretch")

# Apply global filters
df = raw_df.copy()
if selected_year != "All":
    df = df[df["Year"] == selected_year]
if selected_region != "All":
    df = df[df["Region"] == selected_region]
if selected_segment != "All":
    df = df[df["Segment"] == selected_segment]
if selected_category != "All":
    df = df[df["Category"] == selected_category]

# Active filter pills for header shell bar
scope_badges = [
    (f"FY{selected_year}" if selected_year != "All" else "FY2014–FY2017", True),
    (f"{selected_region} Region" if selected_region != "All" else "All Regions", selected_region != "All"),
    (selected_segment if selected_segment != "All" else "All Segments", selected_segment != "All"),
    (selected_category if selected_category != "All" else "All Categories", selected_category != "All"),
]

render_sidebar_meta(
    [
        ("Active Lines", f"{len(df):,}"),
        ("Unique Orders", f"{df['Order ID'].nunique():,}"),
        ("Accounts", f"{df['Customer ID'].nunique():,}"),
        ("Data Span", f"{raw_df['Year'].min()}–{raw_df['Year'].max()}"),
    ]
)

if df.empty:
    render_shell_bar(
        "MarginFlow / Order-to-Cash",
        page,
        "No sales records match the current filter selection.",
        scope_badges,
    )
    st.warning("No transactions match the selected filters. Click 'Reset All Filters' in the sidebar to restore data.")
    st.stop()

yoy = compute_yoy_deltas(raw_df, selected_year, selected_region, selected_segment, selected_category)

# =========================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =========================================================
if page == "Executive Overview":
    render_shell_bar(
        "MarginFlow / Order-to-Cash",
        "Executive Sales Overview",
        "Revenue, margin, fulfillment lead time, and regional mix across commercial sales orders.",
        scope_badges,
    )

    total_sales = df["Sales"].sum()
    total_profit = df["Profit"].sum()
    profit_margin = (total_profit / total_sales * 100.0) if total_sales > 0 else 0.0
    total_orders = df["Order ID"].nunique()
    avg_ship_days = df["Shipping Days"].mean()

    if yoy and yoy["has_prior"]:
        ref = f"vs FY{yoy['prior_yr']}"
        s_txt, s_tone = delta_badge(yoy["sales_pct"], "%", ref_label=ref)
        p_txt, p_tone = delta_badge(yoy["profit_pct"], "%", ref_label=ref)
        m_txt, m_tone = delta_badge(yoy["margin_pp"], " pp", ref_label=ref)
        o_txt, o_tone = delta_badge(yoy["orders_pct"], "%", ref_label=ref)
        d_txt, d_tone = delta_badge(yoy["ship_days_diff"], " d", invert=True, ref_label=ref)
        yr_note = f"FY{yoy['target_yr']} YoY"
    else:
        s_txt = p_txt = m_txt = o_txt = d_txt = (yoy["label"] if yoy else "Selected period")
        s_tone = p_tone = m_tone = o_tone = d_tone = "neutral"
        yr_note = "Active scope"

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        render_kpi_card("Net Revenue", fmt_currency(total_sales, compact=True), s_txt, s_tone, yr_note, PALETTE["brand"])
    with c2:
        render_kpi_card("Gross Profit", fmt_currency(total_profit, compact=True), p_txt, p_tone, yr_note, PALETTE["positive"] if total_profit >= 0 else PALETTE["negative"])
    with c3:
        render_kpi_card("Profit Margin", f"{profit_margin:.1f}%", m_txt, m_tone, "Profit / Sales", PALETTE["accent_teal"])
    with c4:
        render_kpi_card("Sales Orders", f"{total_orders:,}", o_txt, o_tone, f"{len(df):,} line items", PALETTE["accent_violet"])
    with c5:
        render_kpi_card("Avg. Fulfillment", f"{avg_ship_days:.1f} days", d_txt, d_tone, "Order to ship", "#E9730C")

    # Dynamic executive summary strip
    top_region = df.groupby("Region")["Sales"].sum().idxmax()
    top_region_share = df.groupby("Region")["Sales"].sum().max() / total_sales * 100.0
    top_cat = df.groupby("Category")["Sales"].sum().idxmax()
    top_cat_share = df.groupby("Category")["Sales"].sum().max() / total_sales * 100.0
    loss_lines = int((df["Profit"] < 0).sum())
    loss_pct = (loss_lines / len(df) * 100.0) if len(df) > 0 else 0.0

    render_insight_strip(
        f"<strong>Executive Summary:</strong> <strong>{top_region}</strong> leads revenue contribution at "
        f"<strong>{top_region_share:.1f}%</strong>, while <strong>{top_cat}</strong> accounts for "
        f"<strong>{top_cat_share:.1f}%</strong> of net sales. "
        f"<strong>{loss_lines:,}</strong> order lines (<strong>{loss_pct:.1f}%</strong>) are currently unprofitable "
        f"— open <strong>Margin &amp; Discount Audit</strong> to isolate leakage drivers."
    )

    # Row 1: Monthly Trend & Category Mix
    col_left, col_right = st.columns([1.85, 1.0], gap="medium")

    with col_left:
        with st.container(border=True):
            render_section_header(
                "Monthly Revenue & Profit Trend",
                "Invoiced sales revenue vs. net profit by posting month",
                "TIME SERIES",
            )
            monthly = df.groupby("Year_Month").agg({"Sales": "sum", "Profit": "sum"}).reset_index()
            fig_trend = go.Figure()
            fig_trend.add_trace(
                go.Bar(
                    x=monthly["Year_Month"],
                    y=monthly["Profit"],
                    name="Gross Profit",
                    marker_color=PALETTE["positive"],
                    marker_line_width=0,
                    opacity=0.8,
                    hovertemplate="Profit: $%{y:,.0f}<extra></extra>",
                )
            )
            fig_trend.add_trace(
                go.Scatter(
                    x=monthly["Year_Month"],
                    y=monthly["Sales"],
                    name="Net Revenue",
                    mode="lines+markers",
                    line=dict(color=PALETTE["brand"], width=2.5),
                    marker=dict(size=4.5, color=PALETTE["brand"]),
                    hovertemplate="Revenue: $%{y:,.0f}<extra></extra>",
                )
            )
            style_plotly_fig(fig_trend, height=340, yaxis_prefix="$", yaxis_format=",.0f", hovermode="x unified")
            fig_trend.update_xaxes(tickangle=-30, nticks=12)
            st.plotly_chart(fig_trend, width="stretch", theme=None, config=PLOTLY_CONFIG)

    with col_right:
        with st.container(border=True):
            render_section_header(
                "Revenue Mix by Category",
                "Share of total sales across product lines",
                "PORTFOLIO",
            )
            cat_sales = df.groupby("Category")["Sales"].sum().sort_values(ascending=False).reset_index()
            fig_cat = go.Figure(
                data=[
                    go.Pie(
                        labels=cat_sales["Category"],
                        values=cat_sales["Sales"],
                        hole=0.62,
                        sort=False,
                        marker=dict(
                            colors=[PALETTE["brand"], PALETTE["accent_teal"], PALETTE["accent_violet"]],
                            line=dict(color="#FFFFFF", width=2),
                        ),
                        textposition="outside",
                        texttemplate="%{percent}",
                        textfont=dict(size=11.5, color=PALETTE["ink"]),
                        hovertemplate="<b>%{label}</b><br>Sales: $%{value:,.0f}<br>Share: %{percent}<extra></extra>",
                    )
                ]
            )
            fig_cat.update_layout(
                template="plotly_white",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="#FFFFFF",
                height=340,
                margin=dict(l=10, r=10, t=24, b=46),
                font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=PALETTE["ink"]),
                legend=dict(orientation="h", yanchor="top", y=-0.04, xanchor="center", x=0.5, font=dict(size=11.5)),
                annotations=[
                    dict(
                        text=f"<b>{fmt_currency(total_sales, compact=True)}</b><br><span style='font-size:11px;color:#667085'>Total Sales</span>",
                        x=0.5,
                        y=0.5,
                        font=dict(size=15, color=PALETTE["ink"]),
                        showarrow=False,
                    )
                ],
            )
            st.plotly_chart(fig_cat, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Row 2: US State Performance Map
    state_df = calculate_state_performance(df)
    with st.container(border=True):
        map_head, map_toggle = st.columns([2.2, 1.0])
        with map_head:
            render_section_header(
                "US Territory Performance Map",
                "State-level profitability and revenue across active sales territories",
                "GEOGRAPHY",
            )
        with map_toggle:
            map_metric = st.radio(
                "Map Metric",
                ["Profit ($)", "Revenue ($)"],
                horizontal=True,
                label_visibility="collapsed",
                key="us_map_metric",
            )

        map_col, side_col = st.columns([2.15, 1.0], gap="medium")
        with map_col:
            is_profit = map_metric == "Profit ($)"
            z_vals = state_df["Profit"] if is_profit else state_df["Sales"]
            if is_profit:
                max_abs = max(float(z_vals.abs().max()), 1.0)
                color_kwargs = dict(
                    colorscale=[[0.0, "#BB0000"], [0.38, "#F4A6A6"], [0.5, "#F4F6F8"], [0.62, "#9FD5B3"], [1.0, "#107E3E"]],
                    zmin=-max_abs,
                    zmax=max_abs,
                    zmid=0,
                )
            else:
                color_kwargs = dict(
                    colorscale=[[0.0, "#EBF3FF"], [0.45, "#60A5FA"], [1.0, "#0047A3"]],
                )

            fig_map = go.Figure(
                go.Choropleth(
                    locations=state_df["State Code"],
                    z=z_vals,
                    locationmode="USA-states",
                    customdata=np.column_stack(
                        [
                            state_df["State"],
                            state_df["Sales"],
                            state_df["Profit"],
                            state_df["Profit Margin %"],
                            state_df["Orders"],
                            state_df["Avg Discount %"],
                        ]
                    ),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b><br>"
                        "Revenue: $%{customdata[1]:,.0f}<br>"
                        "Profit: $%{customdata[2]:,.0f}<br>"
                        "Margin: %{customdata[3]:.1f}%<br>"
                        "Orders: %{customdata[4]:,}<br>"
                        "Avg Discount: %{customdata[5]:.1f}%<extra></extra>"
                    ),
                    marker_line_color="#FFFFFF",
                    marker_line_width=1.0,
                    colorbar=dict(
                        title="Profit" if is_profit else "Revenue",
                        tickprefix="$",
                        thickness=11,
                        len=0.72,
                        x=0.98,
                    ),
                    **color_kwargs,
                )
            )
            fig_map.update_layout(
                template="plotly_white",
                paper_bgcolor="rgba(0,0,0,0)",
                geo=dict(
                    scope="usa",
                    bgcolor="rgba(0,0,0,0)",
                    lakecolor="#F5F6F7",
                    landcolor="#F2F4F7",
                    showlakes=True,
                ),
                height=345,
                margin=dict(l=0, r=0, t=6, b=0),
                font=dict(family="Inter, Segoe UI, sans-serif", size=11, color=PALETTE["ink"]),
            )
            st.plotly_chart(fig_map, width="stretch", theme=None, config=PLOTLY_CONFIG)

        with side_col:
            sort_col = "Profit" if is_profit else "Sales"
            top_states = state_df.sort_values(sort_col, ascending=False).head(3)[["State", "Sales", "Profit", "Profit Margin %"]]
            loss_states = state_df.sort_values("Profit", ascending=True).head(3)[["State", "Sales", "Profit", "Avg Discount %"]]
            st.markdown('<div class="sb-section-label" style="margin-top:4px;">Top 3 States</div>', unsafe_allow_html=True)
            st.dataframe(
                top_states,
                hide_index=True,
                width="stretch",
                column_config={
                    "Sales": st.column_config.NumberColumn("Revenue", format="$%,.0f"),
                    "Profit": st.column_config.NumberColumn("Profit", format="$%,.0f"),
                    "Profit Margin %": st.column_config.NumberColumn("Margin", format="%.1f%%"),
                },
            )
            st.markdown('<div class="sb-section-label" style="margin-top:10px;">Lowest Profit States</div>', unsafe_allow_html=True)
            st.dataframe(
                loss_states,
                hide_index=True,
                width="stretch",
                column_config={
                    "Sales": st.column_config.NumberColumn("Revenue", format="$%,.0f"),
                    "Profit": st.column_config.NumberColumn("Profit", format="$%,.0f"),
                    "Avg Discount %": st.column_config.NumberColumn("Avg Disc.", format="%.1f%%"),
                },
            )

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Row 3: Region & Segment Performance
    col1, col2 = st.columns(2, gap="medium")

    with col1:
        with st.container(border=True):
            render_section_header(
                "Regional Revenue & Profitability",
                "Revenue vs. profit contribution across sales territories",
                "TERRITORY",
            )
            reg_perf = (
                df.groupby("Region")
                .agg({"Sales": "sum", "Profit": "sum"})
                .sort_values("Sales", ascending=False)
                .reset_index()
            )
            fig_reg = go.Figure()
            fig_reg.add_trace(
                go.Bar(
                    x=reg_perf["Region"],
                    y=reg_perf["Sales"],
                    name="Net Revenue",
                    marker_color=PALETTE["brand"],
                    hovertemplate="Revenue: $%{y:,.0f}<extra></extra>",
                )
            )
            fig_reg.add_trace(
                go.Bar(
                    x=reg_perf["Region"],
                    y=reg_perf["Profit"],
                    name="Gross Profit",
                    marker_color=PALETTE["positive"],
                    hovertemplate="Profit: $%{y:,.0f}<extra></extra>",
                )
            )
            style_plotly_fig(fig_reg, height=310, yaxis_prefix="$", yaxis_format=",.0f", hovermode="x unified")
            fig_reg.update_layout(barmode="group", bargap=0.28, bargroupgap=0.1)
            st.plotly_chart(fig_reg, width="stretch", theme=None, config=PLOTLY_CONFIG)

    with col2:
        with st.container(border=True):
            render_section_header(
                "Customer Segment Breakdown",
                "Sales revenue and profit margin by commercial channel",
                "SEGMENT",
            )
            seg_perf = (
                df.groupby("Segment")
                .agg({"Sales": "sum", "Profit": "sum"})
                .sort_values("Sales", ascending=True)
                .reset_index()
            )
            seg_perf["Margin %"] = np.where(seg_perf["Sales"] > 0, seg_perf["Profit"] / seg_perf["Sales"] * 100.0, 0.0)
            fig_seg = go.Figure(
                go.Bar(
                    x=seg_perf["Sales"],
                    y=seg_perf["Segment"],
                    orientation="h",
                    marker_color=[PALETTE["accent_teal"], PALETTE["brand"], PALETTE["navy"]][: len(seg_perf)],
                    text=[f"  {fmt_currency(s, True)}  ({m:.1f}% margin)" for s, m in zip(seg_perf["Sales"], seg_perf["Margin %"])],
                    textposition="outside",
                    textfont=dict(size=11.5, color=PALETTE["ink_secondary"]),
                    cliponaxis=False,
                    customdata=np.column_stack([seg_perf["Profit"], seg_perf["Margin %"]]),
                    hovertemplate="<b>%{y}</b><br>Revenue: $%{x:,.0f}<br>Profit: $%{customdata[0]:,.0f}<br>Margin: %{customdata[1]:.1f}%<extra></extra>",
                )
            )
            style_plotly_fig(fig_seg, height=310, show_legend=False, hovermode="closest", margin=dict(l=12, r=130, t=18, b=16))
            fig_seg.update_xaxes(showgrid=True, gridcolor=PALETTE["grid"], tickprefix="$", tickformat=",.0f", linecolor=PALETTE["border"])
            fig_seg.update_yaxes(showgrid=False)
            st.plotly_chart(fig_seg, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)
    _, dl_col = st.columns([4, 1])
    with dl_col:
        st.download_button(
            "Export Filtered CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="marginflow_filtered_orders.csv",
            mime="text/csv",
            width="stretch",
        )

    render_page_footer("MarginFlow | Source: Superstore Sales Orders (Order-to-Cash Extract)", "Values reflect active global filters")


# =========================================================
# PAGE 2: MARGIN & DISCOUNT AUDIT
# =========================================================
elif page == "Margin & Discount Audit":
    render_shell_bar(
        "MarginFlow / Profitability Controls",
        "Margin & Discount Audit",
        "Pareto 80/20 revenue concentration, discount tier margin erosion, and sub-category profitability.",
        scope_badges,
    )

    pareto_df = calculate_pareto_analysis(df, entity_col="Sub-Category")
    disc_impact = calculate_discount_impact(df)

    # Dynamic audit KPIs
    top_80_count = int((pareto_df["Cumulative Sales %"] <= 80).sum()) + 1
    top_80_count = min(top_80_count, len(pareto_df))
    zero_disc_row = disc_impact[disc_impact["Discount Bucket"] == "0%"]
    zero_disc_margin = zero_disc_row["Profit Margin %"].iloc[0] if not zero_disc_row.empty else np.nan
    high_disc_df = df[df["Discount"] > 0.20]
    high_disc_margin = (high_disc_df["Profit"].sum() / high_disc_df["Sales"].sum() * 100.0) if (not high_disc_df.empty and high_disc_df["Sales"].sum() > 0) else np.nan
    loss_count = int((df["Profit"] < 0).sum())
    loss_value = df.loc[df["Profit"] < 0, "Profit"].sum()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Pareto 80% Drivers", f"{top_80_count} of {len(pareto_df)}", "Sub-Categories", "neutral", "Drive ~80% of sales", PALETTE["brand"])
    with c2:
        render_kpi_card("Zero-Discount Margin", f"{zero_disc_margin:.1f}%" if pd.notna(zero_disc_margin) else "N/A", "Baseline avg", "positive", "Full-price orders", PALETTE["positive"])
    with c3:
        tone = "negative" if (pd.notna(high_disc_margin) and high_disc_margin < 0) else "warning"
        render_kpi_card(">20% Discount Margin", f"{high_disc_margin:.1f}%" if pd.notna(high_disc_margin) else "N/A", f"{len(high_disc_df):,} lines", tone, "Weighted margin", PALETTE["negative"])
    with c4:
        render_kpi_card("Negative-Profit Lines", f"{loss_count:,}", fmt_currency(loss_value, True), "negative", "Total loss exposure", "#E9730C")

    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

    # Pareto 80/20 Chart
    with st.container(border=True):
        render_section_header(
            "Pareto Analysis (80/20 Rule) — Sub-Category Revenue",
            "Ranked net revenue bars paired with cumulative revenue share",
            "PARETO 80/20",
        )
        fig_pareto = make_subplots(specs=[[{"secondary_y": True}]])
        bar_colors = [PALETTE["brand"] if pct <= 82 else "#B9C9DC" for pct in pareto_df["Cumulative Sales %"]]
        fig_pareto.add_trace(
            go.Bar(
                x=pareto_df["Sub-Category"],
                y=pareto_df["Sales"],
                name="Revenue ($)",
                marker_color=bar_colors,
                hovertemplate="<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig_pareto.add_trace(
            go.Scatter(
                x=pareto_df["Sub-Category"],
                y=pareto_df["Cumulative Sales %"],
                name="Cumulative %",
                mode="lines+markers",
                line=dict(color=PALETTE["negative"], width=2.2),
                marker=dict(size=5, color=PALETTE["negative"]),
                hovertemplate="Cumulative: %{y:.1f}%<extra></extra>",
            ),
            secondary_y=True,
        )
        fig_pareto.add_hline(
            y=80,
            secondary_y=True,
            line_dash="dash",
            line_color="#E9730C",
            line_width=1.5,
            annotation_text="80% Threshold",
            annotation_position="top left",
            annotation_font=dict(size=11, color="#C25E00"),
        )
        style_plotly_fig(fig_pareto, height=370, hovermode="x unified")
        fig_pareto.update_xaxes(tickangle=-25)
        fig_pareto.update_yaxes(title_text="Revenue ($)", tickprefix="$", tickformat=",.0f", secondary_y=False, gridcolor=PALETTE["grid"])
        fig_pareto.update_yaxes(title_text="Cumulative %", ticksuffix="%", range=[0, 108], showgrid=False, secondary_y=True, tickfont=dict(size=11, color=PALETTE["ink_muted"]))
        st.plotly_chart(fig_pareto, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Discount Impact Row
    col_d1, col_d2 = st.columns(2, gap="medium")

    with col_d1:
        with st.container(border=True):
            render_section_header(
                "Discount Tier vs. Avg. Profit Margin",
                "Semantic color indicates healthy, marginal, or eroding discount tiers",
                "MARGIN LEAKAGE",
            )
            bucket_colors = [
                PALETTE["positive"] if (pd.notna(v) and v >= 10)
                else ("#E9730C" if (pd.notna(v) and v >= 0) else PALETTE["negative"])
                for v in disc_impact["Profit Margin %"]
            ]
            fig_disc = go.Figure(
                go.Bar(
                    x=disc_impact["Discount Bucket"].astype(str),
                    y=disc_impact["Profit Margin %"],
                    marker_color=bucket_colors,
                    text=[f"{v:.1f}%" if pd.notna(v) else "" for v in disc_impact["Profit Margin %"]],
                    textposition="outside",
                    textfont=dict(size=11, color=PALETTE["ink_secondary"]),
                    customdata=np.column_stack([disc_impact["Transaction Count"], disc_impact["Profit"]]),
                    hovertemplate="<b>Discount %{x}</b><br>Avg Margin: %{y:.1f}%<br>Orders: %{customdata[0]:,}<br>Net Profit: $%{customdata[1]:,.0f}<extra></extra>",
                )
            )
            style_plotly_fig(fig_disc, height=340, show_legend=False, yaxis_suffix="%", xaxis_title="Discount Bucket", hovermode="closest")
            st.plotly_chart(fig_disc, width="stretch", theme=None, config=PLOTLY_CONFIG)

    with col_d2:
        with st.container(border=True):
            render_section_header(
                "Discount Rate vs. Net Profit Spread",
                "Distribution of order-line profit across discount levels by category",
                "DISPERSION",
            )
            fig_box = px.box(
                df,
                x="Discount",
                y="Profit",
                color="Category",
                points=False,
                color_discrete_sequence=[PALETTE["brand"], PALETTE["accent_teal"], PALETTE["accent_violet"]],
            )
            style_plotly_fig(fig_box, height=340, yaxis_prefix="$", yaxis_format=",.0f", xaxis_title="Discount Rate", hovermode="closest")
            fig_box.update_xaxes(tickformat=".0%")
            st.plotly_chart(fig_box, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Discount Approval Rule Simulator (SAP B1 Approval Procedure concept)
    with st.container(border=True):
        render_section_header(
            "Discount Approval Rule Simulator",
            "Model an SAP Business One approval procedure: flag orders above a discount cap and estimate profit protected",
            "APPROVAL CONTROL",
        )
        ctrl_col, info_col = st.columns([1.2, 1.8], gap="medium")
        with ctrl_col:
            cap_pct = st.slider(
                "Manager Approval Threshold (Max Allowed Discount %)",
                min_value=0,
                max_value=50,
                value=20,
                step=5,
                format="%d%%",
                key="approval_cap_pct",
            )
        sim = simulate_discount_approval_rule(df, max_discount=cap_pct / 100.0)
        with info_col:
            flagged_share = (sim["flagged_lines"] / sim["total_lines"] * 100.0) if sim["total_lines"] > 0 else 0.0
            render_insight_strip(
                f"<strong>Rule:</strong> Require manager approval whenever line discount exceeds <strong>{cap_pct}%</strong>. "
                f"Flags <strong>{sim['flagged_lines']:,}</strong> lines (<strong>{flagged_share:.1f}%</strong>) across "
                f"<strong>{sim['flagged_orders']:,}</strong> orders — currently losing "
                f"<strong>{fmt_currency(sim['flagged_current_profit'])}</strong> in net profit."
            )

        a1, a2, a3, a4 = st.columns(4)
        with a1:
            render_kpi_card(
                "Flagged Orders",
                f"{sim['flagged_orders']:,}",
                f"{sim['flagged_lines']:,} lines",
                "warning" if sim["flagged_orders"] > 0 else "positive",
                f"Discount > {cap_pct}%",
                "#E9730C",
            )
        with a2:
            render_kpi_card(
                "Flagged Lines Profit",
                fmt_currency(sim["flagged_current_profit"], True),
                "Current actual",
                "negative" if sim["flagged_current_profit"] < 0 else "positive",
                "Before approval cap",
                PALETTE["negative"] if sim["flagged_current_profit"] < 0 else PALETTE["positive"],
            )
        with a3:
            render_kpi_card(
                "Est. Profit Protected",
                f"+{fmt_currency(sim['profit_protected'], True)}" if sim["profit_protected"] > 0 else fmt_currency(sim["profit_protected"], True),
                "If capped at " + f"{cap_pct}%",
                "positive" if sim["profit_protected"] > 0 else "neutral",
                "Assumes same volume",
                PALETTE["positive"],
            )
        with a4:
            render_kpi_card(
                "Projected Total Profit",
                fmt_currency(sim["projected_profit"], True),
                f"vs {fmt_currency(sim['current_profit'], True)}",
                "positive" if sim["projected_profit"] > sim["current_profit"] else "neutral",
                "Post-policy total",
                PALETTE["brand"],
            )

        st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)
        sim_left, sim_right = st.columns([1.0, 1.65], gap="medium")
        with sim_left:
            fig_cap = go.Figure(
                go.Bar(
                    x=["Current Actual", f"With {cap_pct}% Cap"],
                    y=[sim["current_profit"], sim["projected_profit"]],
                    marker_color=[PALETTE["navy"], PALETTE["positive"]],
                    width=0.48,
                    text=[fmt_currency(sim["current_profit"], True), fmt_currency(sim["projected_profit"], True)],
                    textposition="outside",
                    textfont=dict(size=12, color=PALETTE["ink"]),
                    hovertemplate="%{x}: $%{y:,.0f}<extra></extra>",
                )
            )
            style_plotly_fig(fig_cap, height=295, show_legend=False, yaxis_prefix="$", yaxis_format=",.0f", hovermode="closest")
            st.plotly_chart(fig_cap, width="stretch", theme=None, config=PLOTLY_CONFIG)

        with sim_right:
            st.markdown('<div class="sb-section-label" style="margin-top:0;">Top 10 Loss-Making Products Flagged</div>', unsafe_allow_html=True)
            loss_skus = sim["loss_skus"]
            if loss_skus.empty:
                st.info(f"No order lines exceed the {cap_pct}% discount threshold in the active filter scope.")
            else:
                st.dataframe(
                    loss_skus[["Product Name", "Sub-Category", "Orders", "Avg Discount %", "Sales", "Profit"]].head(10),
                    hide_index=True,
                    width="stretch",
                    height=245,
                    column_config={
                        "Product Name": st.column_config.TextColumn("Product (SKU)", width="large"),
                        "Orders": st.column_config.NumberColumn("Orders", format="%d"),
                        "Avg Discount %": st.column_config.NumberColumn("Avg Disc.", format="%.0f%%"),
                        "Sales": st.column_config.NumberColumn("Revenue", format="$%,.0f"),
                        "Profit": st.column_config.NumberColumn("Profit", format="$%,.0f"),
                    },
                )
                _, sku_dl = st.columns([2.2, 1.0])
                with sku_dl:
                    st.download_button(
                        "Export Flagged SKUs CSV",
                        data=loss_skus.to_csv(index=False).encode("utf-8"),
                        file_name=f"flagged_skus_over_{cap_pct}pct_discount.csv",
                        mime="text/csv",
                        width="stretch",
                    )

        st.caption(
            "Assumption: constant unit cost and order volume (Gross = Sales / (1 - Discount); "
            "Capped Sales = Gross × (1 - min(Discount, Cap)); Profit Protected = Capped Sales - Actual Sales)."
        )

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Top & Bottom Performers Tables
    sub_profit = (
        df.groupby(["Sub-Category", "Category"])
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    sub_profit["Margin %"] = np.where(sub_profit["Sales"] > 0, sub_profit["Profit"] / sub_profit["Sales"] * 100.0, 0.0)
    sub_profit = sub_profit.sort_values("Profit", ascending=False)

    col_t1, col_t2 = st.columns(2, gap="medium")
    with col_t1:
        with st.container(border=True):
            render_section_header("Top 5 Profitable Sub-Categories", "Highest net profit generators", "LEADERS")
            st.dataframe(
                sub_profit.head(5),
                hide_index=True,
                width="stretch",
                column_config={
                    "Sales": st.column_config.NumberColumn("Revenue", format="$%,.0f"),
                    "Profit": st.column_config.NumberColumn("Profit", format="$%,.0f"),
                    "Margin %": st.column_config.NumberColumn("Margin", format="%.1f%%"),
                },
            )
    with col_t2:
        with st.container(border=True):
            render_section_header("Bottom 5 Sub-Categories by Profit", "Priority candidates for pricing review", "WATCHLIST")
            st.dataframe(
                sub_profit.tail(5).sort_values("Profit", ascending=True),
                hide_index=True,
                width="stretch",
                column_config={
                    "Sales": st.column_config.NumberColumn("Revenue", format="$%,.0f"),
                    "Profit": st.column_config.NumberColumn("Profit", format="$%,.0f"),
                    "Margin %": st.column_config.NumberColumn("Margin", format="%.1f%%"),
                },
            )

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)
    _, dl_col = st.columns([4, 1])
    with dl_col:
        st.download_button(
            "Export Discount Audit CSV",
            data=disc_impact.to_csv(index=False).encode("utf-8"),
            file_name="discount_margin_audit.csv",
            mime="text/csv",
            width="stretch",
        )

    render_page_footer("Methodology: Pareto cumulative sales share & binned discount margin analysis", "Values reflect active global filters")


# =========================================================
# PAGE 3: CUSTOMER INTELLIGENCE
# =========================================================
elif page == "Customer Intelligence":
    render_shell_bar(
        "MarginFlow / Account Management",
        "Customer Intelligence",
        "RFM behavioral segmentation, monthly cohort retention heatmap, and searchable account explorer.",
        scope_badges,
    )

    if df["Customer ID"].nunique() < 5:
        st.warning("At least 5 unique customers are needed in the active filter slice to compute RFM quantile segments.")
        st.stop()

    rfm_df = calculate_rfm(df)
    total_accounts = len(rfm_df)
    champions = int((rfm_df["Customer Segment"] == "Champions").sum())
    at_risk_lost = int(rfm_df["Customer Segment"].isin(["At Risk", "Lost Customers"]).sum())
    avg_ltv = rfm_df["Monetary"].mean()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Active Accounts", f"{total_accounts:,}", "Unique buyers", "neutral", "In active filter", PALETTE["brand"])
    with c2:
        render_kpi_card("Champions", f"{champions:,}", f"{champions / total_accounts * 100:.1f}% share", "positive", "R>=4, F>=4", PALETTE["positive"])
    with c3:
        render_kpi_card("At Risk / Lost", f"{at_risk_lost:,}", f"{at_risk_lost / total_accounts * 100:.1f}% share", "warning", "Retention priority", "#E9730C")
    with c4:
        render_kpi_card("Avg. Account Value", fmt_currency(avg_ltv), f"Median {fmt_currency(rfm_df['Monetary'].median())}", "neutral", "Monetary spend", PALETTE["accent_violet"])

    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

    seg_color_map = {
        "Champions": "#107E3E",
        "Loyal Customers": "#0070F2",
        "Promising / Potential": "#07838F",
        "Recent Customers": "#5D36FF",
        "Needs Attention": "#E9730C",
        "At Risk": "#D9480F",
        "Lost Customers": "#BB0000",
    }

    col_rfm1, col_rfm2 = st.columns([1.0, 1.65], gap="medium")

    with col_rfm1:
        with st.container(border=True):
            render_section_header(
                "Account Segment Distribution",
                "Customer count by RFM lifecycle tier",
                "RFM TIERS",
            )
            seg_counts = rfm_df["Customer Segment"].value_counts().sort_values(ascending=True).reset_index()
            seg_counts.columns = ["Segment", "Count"]
            seg_counts["Share %"] = seg_counts["Count"] / total_accounts * 100.0
            fig_rfm_bar = go.Figure(
                go.Bar(
                    x=seg_counts["Count"],
                    y=seg_counts["Segment"],
                    orientation="h",
                    marker_color=[seg_color_map.get(s, PALETTE["brand"]) for s in seg_counts["Segment"]],
                    text=[f" {c} ({p:.0f}%)" for c, p in zip(seg_counts["Count"], seg_counts["Share %"])],
                    textposition="outside",
                    textfont=dict(size=11, color=PALETTE["ink_secondary"]),
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Accounts: %{x:,}<extra></extra>",
                )
            )
            style_plotly_fig(fig_rfm_bar, height=360, show_legend=False, hovermode="closest", margin=dict(l=10, r=70, t=14, b=16))
            fig_rfm_bar.update_xaxes(showgrid=True, gridcolor=PALETTE["grid"], linecolor=PALETTE["border"])
            fig_rfm_bar.update_yaxes(showgrid=False)
            st.plotly_chart(fig_rfm_bar, width="stretch", theme=None, config=PLOTLY_CONFIG)

    with col_rfm2:
        with st.container(border=True):
            render_section_header(
                "RFM Matrix — Recency vs. Order Frequency",
                "Bubble area reflects cumulative account revenue (Monetary)",
                "PORTFOLIO MAP",
            )
            fig_scatter = px.scatter(
                rfm_df,
                x="Recency",
                y="Frequency",
                size="Monetary",
                color="Customer Segment",
                hover_name="Customer Name",
                hover_data={"Monetary": ":$,.0f", "RFM_Score": True, "Customer Segment": True},
                color_discrete_map=seg_color_map,
                size_max=34,
                opacity=0.82,
            )
            style_plotly_fig(
                fig_scatter,
                height=360,
                xaxis_title="Recency (days since last order — lower is better)",
                yaxis_title="Order Frequency",
                hovermode="closest",
                legend_pos="top",
            )
            st.plotly_chart(fig_scatter, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Cohort Retention Matrix
    with st.container(border=True):
        render_section_header(
            "Monthly Cohort Retention Rate (%)",
            "Share of customers returning in each month subsequent to their first purchase",
            "RETENTION",
        )
        retention_matrix = calculate_cohort_retention(df)
        retention_matrix.index = retention_matrix.index.astype(str)
        blue_scale = [[0.0, "#F5F8FC"], [0.15, "#DBEAFE"], [0.45, "#60A5FA"], [0.75, "#0070F2"], [1.0, "#0047A3"]]
        fig_cohort = px.imshow(
            retention_matrix,
            labels=dict(x="Months Since First Order", y="Acquisition Cohort", color="Retention %"),
            x=[f"M{col}" for col in retention_matrix.columns],
            y=retention_matrix.index,
            color_continuous_scale=blue_scale,
            aspect="auto",
            zmin=0,
            zmax=100,
        )
        fig_cohort.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFFFF",
            height=430,
            margin=dict(l=12, r=12, t=16, b=16),
            font=dict(family="Inter, Segoe UI, sans-serif", size=11, color=PALETTE["ink"]),
            coloraxis_colorbar=dict(title="Ret. %", ticksuffix="%", len=0.8, thickness=12),
        )
        fig_cohort.update_xaxes(side="bottom", tickfont=dict(size=10, color=PALETTE["ink_muted"]))
        fig_cohort.update_yaxes(tickfont=dict(size=10, color=PALETTE["ink_muted"]))
        st.plotly_chart(fig_cohort, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Customer Explorer
    with st.container(border=True):
        render_section_header(
            "Account Explorer",
            "Filter by lifecycle segment or search by customer name",
            "MASTER DATA",
        )
        f1, f2, f3 = st.columns([1.3, 1.8, 0.9])
        with f1:
            selected_seg_table = st.selectbox("Segment Filter", ["All"] + sorted(rfm_df["Customer Segment"].unique().tolist()))
        with f2:
            search_query = st.text_input("Search Customer Name", placeholder="Type customer name...")
        with f3:
            st.markdown('<div style="height:26px;"></div>', unsafe_allow_html=True)
            export_placeholder = st.empty()

        display_rfm = rfm_df.copy()
        if selected_seg_table != "All":
            display_rfm = display_rfm[display_rfm["Customer Segment"] == selected_seg_table]
        if search_query.strip():
            display_rfm = display_rfm[display_rfm["Customer Name"].str.contains(search_query.strip(), case=False, na=False)]

        display_rfm = display_rfm[
            ["Customer ID", "Customer Name", "Market Segment", "Recency", "Frequency", "Monetary", "RFM_Score", "Customer Segment"]
        ].sort_values(by="Monetary", ascending=False)

        export_placeholder.download_button(
            "Export CSV",
            data=display_rfm.to_csv(index=False).encode("utf-8"),
            file_name="rfm_customer_segments.csv",
            mime="text/csv",
            width="stretch",
        )

        st.dataframe(
            display_rfm,
            hide_index=True,
            width="stretch",
            height=340,
            column_config={
                "Recency": st.column_config.NumberColumn("Recency (days)", format="%d"),
                "Frequency": st.column_config.NumberColumn("Orders", format="%d"),
                "Monetary": st.column_config.NumberColumn("Total Spend", format="$%,.2f"),
                "RFM_Score": st.column_config.TextColumn("RFM"),
            },
        )

    render_page_footer("Methodology: Quantile-scored Recency, Frequency & Monetary (1–5) segmentation", f"{len(display_rfm):,} accounts shown")


# =========================================================
# PAGE 4: DEMAND PLANNING & FORECASTING
# =========================================================
elif page == "Demand Planning":
    render_shell_bar(
        "MarginFlow / Integrated Business Planning",
        "Demand Planning & Sales Forecast",
        "12-month Holt-Winters Exponential Smoothing projection with seasonal decomposition diagnostics.",
        scope_badges,
    )

    monthly_ts = get_monthly_sales_series(df)

    if len(monthly_ts) < 12:
        st.warning("At least 12 monthly periods are required for seasonal decomposition and forecasting. Widen or reset global filters.")
        st.stop()

    forecast_df = forecast_future_sales(monthly_ts, forecast_months=12)
    decomp_df = decompose_time_series(monthly_ts)

    hist_avg = monthly_ts["Sales"].mean()
    fc_total = forecast_df["Forecast Sales"].sum()
    fc_avg = forecast_df["Forecast Sales"].mean()
    fc_vs_hist = ((fc_avg - hist_avg) / hist_avg * 100.0) if hist_avg > 0 else None
    peak_idx = forecast_df["Forecast Sales"].idxmax()
    peak_month = forecast_df.loc[peak_idx, "Date"].strftime("%b %Y")
    peak_val = forecast_df.loc[peak_idx, "Forecast Sales"]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Historical Monthly Avg", fmt_currency(hist_avg, True), f"{len(monthly_ts)} months", "neutral", "Actual invoiced", PALETTE["navy"])
    with c2:
        render_kpi_card("12-Mo Forecast Total", fmt_currency(fc_total, True), "Projected", "positive", "Holt-Winters", PALETTE["brand"])
    with c3:
        ftxt, ftone = delta_badge(fc_vs_hist, "%", ref_label="vs hist. avg")
        render_kpi_card("Projected Monthly Avg", fmt_currency(fc_avg, True), ftxt, ftone, "Forward run-rate", PALETTE["accent_violet"])
    with c4:
        render_kpi_card("Peak Forecast Month", peak_month, fmt_currency(peak_val, True), "neutral", "Seasonal high", PALETTE["accent_teal"])

    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

    # Forecast Hero Chart
    with st.container(border=True):
        render_section_header(
            "12-Month Forward Sales Projection",
            "Historical actuals, additive Holt-Winters forecast, and ±15% planning band",
            "HOLT-WINTERS",
        )
        fig_fc = go.Figure()
        fig_fc.add_trace(
            go.Scatter(
                x=list(forecast_df["Date"]) + list(forecast_df["Date"])[::-1],
                y=list(forecast_df["Upper Bound"]) + list(forecast_df["Lower Bound"])[::-1],
                fill="toself",
                fillcolor="rgba(0, 112, 242, 0.10)",
                line=dict(color="rgba(0,0,0,0)"),
                hoverinfo="skip",
                name="±15% Planning Band",
            )
        )
        fig_fc.add_trace(
            go.Scatter(
                x=monthly_ts["Date"],
                y=monthly_ts["Sales"],
                name="Historical Actuals",
                mode="lines+markers",
                line=dict(color=PALETTE["navy"], width=2.4),
                marker=dict(size=4, color=PALETTE["navy"]),
                hovertemplate="Actual: $%{y:,.0f}<extra></extra>",
            )
        )
        fig_fc.add_trace(
            go.Scatter(
                x=forecast_df["Date"],
                y=forecast_df["Forecast Sales"],
                name="Forecast",
                mode="lines+markers",
                line=dict(color=PALETTE["brand"], width=2.6, dash="dash"),
                marker=dict(size=5, color=PALETTE["brand"]),
                hovertemplate="Forecast: $%{y:,.0f}<extra></extra>",
            )
        )
        # Visual cutoff divider at last historical month
        last_hist_date = monthly_ts["Date"].iloc[-1]
        fig_fc.add_vline(x=last_hist_date, line_dash="dot", line_color=PALETTE["border_strong"], line_width=1.5)
        style_plotly_fig(fig_fc, height=390, yaxis_prefix="$", yaxis_format=",.0f", hovermode="x unified")
        st.plotly_chart(fig_fc, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    # Time-Series Decomposition (fixes mode='markers' placement bug!)
    with st.container(border=True):
        render_section_header(
            "Time-Series Decomposition Diagnostics",
            "Additive split into Observed, Trend, Seasonal, and Residual components",
            "DECOMPOSITION",
        )
        fig_decomp = make_subplots(
            rows=4,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=0.07,
            subplot_titles=["Observed Sales", "Trend Component", "Seasonal Component", "Residual Noise"],
        )
        fig_decomp.add_trace(
            go.Scatter(x=decomp_df["Date"], y=decomp_df["Observed"], mode="lines", line=dict(color=PALETTE["brand"], width=2), hovertemplate="$%{y:,.0f}<extra></extra>"),
            row=1, col=1,
        )
        fig_decomp.add_trace(
            go.Scatter(x=decomp_df["Date"], y=decomp_df["Trend"], mode="lines", line=dict(color="#E9730C", width=2.2), hovertemplate="$%{y:,.0f}<extra></extra>"),
            row=2, col=1,
        )
        fig_decomp.add_trace(
            go.Scatter(x=decomp_df["Date"], y=decomp_df["Seasonal"], mode="lines", line=dict(color=PALETTE["positive"], width=2), hovertemplate="$%{y:,.0f}<extra></extra>"),
            row=3, col=1,
        )
        fig_decomp.add_trace(
            go.Scatter(x=decomp_df["Date"], y=decomp_df["Residual"], mode="markers", marker=dict(color=PALETTE["negative"], size=5.5, opacity=0.85), hovertemplate="$%{y:,.0f}<extra></extra>"),
            row=4, col=1,
        )
        fig_decomp.add_hline(y=0, row=4, col=1, line_dash="dot", line_color=PALETTE["border_strong"], line_width=1)
        fig_decomp.update_layout(
            template="plotly_white",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFFFF",
            height=540,
            showlegend=False,
            margin=dict(l=12, r=12, t=28, b=16),
            font=dict(family="Inter, Segoe UI, sans-serif", size=11, color=PALETTE["ink"]),
            hovermode="x unified",
        )
        for ann in fig_decomp["layout"]["annotations"]:
            ann["font"] = dict(size=11.5, color=PALETTE["ink_secondary"])
            ann["xanchor"] = "left"
            ann["x"] = 0.0
        fig_decomp.update_yaxes(gridcolor=PALETTE["grid"], tickprefix="$", tickformat=",.0f", tickfont=dict(size=10, color=PALETTE["ink_muted"]))
        fig_decomp.update_xaxes(showgrid=False, linecolor=PALETTE["border"], tickfont=dict(size=10.5, color=PALETTE["ink_muted"]))
        st.plotly_chart(fig_decomp, width="stretch", theme=None, config=PLOTLY_CONFIG)

    st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)

    with st.container(border=True):
        render_section_header("12-Month Forecast Schedule", "Monthly projected revenue with planning range", "IBP EXPORT")
        fc_tbl = forecast_df.copy()
        fc_tbl["Month"] = fc_tbl["Date"].dt.strftime("%Y-%m")
        fc_tbl = fc_tbl[["Month", "Forecast Sales", "Lower Bound", "Upper Bound"]]
        st.dataframe(
            fc_tbl,
            hide_index=True,
            width="stretch",
            column_config={
                "Forecast Sales": st.column_config.NumberColumn("Forecast Revenue", format="$%,.0f"),
                "Lower Bound": st.column_config.NumberColumn("Lower (-15%)", format="$%,.0f"),
                "Upper Bound": st.column_config.NumberColumn("Upper (+15%)", format="$%,.0f"),
            },
        )
        _, dl_col = st.columns([4, 1])
        with dl_col:
            st.download_button(
                "Export Forecast CSV",
                data=fc_tbl.to_csv(index=False).encode("utf-8"),
                file_name="sales_forecast_12m.csv",
                mime="text/csv",
                width="stretch",
            )

    render_page_footer("Model: Statsmodels Additive Holt-Winters Exponential Smoothing", "Planning band represents ±15% around point forecast")


# =========================================================
# PAGE 5: REVENUE SIMULATOR (ML PIPELINE)
# =========================================================
elif page == "Revenue Simulator":
    render_shell_bar(
        "MarginFlow / Interactive Demo",
        "Revenue Simulator (Learning Demo)",
        "Interactive Scikit-Learn pipeline demo for order scenarios and discount sensitivity.",
        scope_badges,
    )

    render_insight_strip(
        "<strong>Method Note (Data Leakage Disclosure):</strong> This tab is a <strong>learning demo</strong>, not a production ML benchmark. "
        "In this dataset, <code>Unit Price = Sales / Quantity</code>, so the model inputs already contain the target relationship. "
        "For real decision-making, use the <strong>Margin &amp; Discount Audit</strong> and <strong>Demand Planning</strong> views."
    )

    if model_payload is None:
        st.error("Trained model pipeline (`model_pipeline.pkl`) not found. Run `python src/ml_pipeline.py` first.")
        st.stop()

    pipeline = model_payload["pipeline"]
    importance_df = model_payload["feature_importance"].copy()

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card("Pipeline Status", "Demo Only", "Target leakage", "warning", "Unit Price derived", "#E9730C")
    with c2:
        render_kpi_card("Model Architecture", "Random Forest", "100 trees", "neutral", "Scikit-Learn pipeline", PALETTE["navy"])
    with c3:
        render_kpi_card("Input Features", "8 fields", "3 num + 5 cat", "neutral", "Order attributes", PALETTE["brand"])
    with c4:
        render_kpi_card("Training Rows", f"{len(raw_df):,}", "80/20 split", "neutral", "Superstore extract", PALETTE["accent_violet"])

    st.markdown('<div class="spacer-md"></div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["Order Revenue Estimator", "Discount Policy Simulator", "Feature Attribution"])

    with tab1:
        with st.container(border=True):
            render_section_header(
                "Single-Order Revenue Estimator",
                "Configure pricing conditions and product attributes to predict order revenue",
                "CPQ PREVIEW",
            )
            col_p1, col_p2, col_p3 = st.columns([1.0, 1.0, 1.0], gap="medium")
            with col_p1:
                input_cat = st.selectbox("Category", sorted(raw_df["Category"].unique().tolist()))
                input_subcat = st.selectbox(
                    "Sub-Category",
                    sorted(raw_df[raw_df["Category"] == input_cat]["Sub-Category"].unique().tolist()),
                )
                input_region = st.selectbox("Region", sorted(raw_df["Region"].unique().tolist()))
            with col_p2:
                input_qty = st.number_input("Quantity", min_value=1, max_value=50, value=3)
                input_unit_price = st.number_input("Unit Price ($)", min_value=1.0, max_value=5000.0, value=75.0, step=5.0)
                input_disc = st.slider("Discount Level", 0.0, 0.8, 0.1, 0.05, format="%.2f")
            with col_p3:
                input_ship = st.selectbox("Ship Mode", sorted(raw_df["Ship Mode"].unique().tolist()))
                input_seg = st.selectbox("Customer Segment", sorted(raw_df["Segment"].unique().tolist()))
                st.markdown('<div style="height:24px;"></div>', unsafe_allow_html=True)
                predict_clicked = st.button("Run Revenue Prediction", type="primary", width="stretch")

            gross_list = input_qty * input_unit_price
            single_df = pd.DataFrame(
                [
                    {
                        "Quantity": input_qty,
                        "Discount": input_disc,
                        "Unit Price": input_unit_price,
                        "Category": input_cat,
                        "Sub-Category": input_subcat,
                        "Region": input_region,
                        "Ship Mode": input_ship,
                        "Segment": input_seg,
                    }
                ]
            )
            predicted_sales = float(pipeline.predict(single_df)[0])
            variance = predicted_sales - gross_list
            meta_msg = (
                f"Reference gross value (Qty × Unit Price): {fmt_currency_exact(gross_list)}  |  "
                f"Delta vs. model estimate: {variance:+,.2f}  |  "
                f"Applied discount: {input_disc * 100:.0f}%"
            )
            label_msg = "Estimated Order Revenue" if predict_clicked else "Live Estimate Preview"
            render_result_panel(label_msg, fmt_currency_exact(predicted_sales), meta_msg)

    with tab2:
        with st.container(border=True):
            render_section_header(
                "Executive Discount Policy Simulator",
                "Evaluate net revenue impact of shifting discount levels across all active transactions",
                "WHAT-IF",
            )
            discount_adjustment = st.slider(
                "Global Discount Policy Shift (percentage points)",
                min_value=-0.20,
                max_value=0.20,
                value=0.00,
                step=0.05,
                format="%+.2f",
            )

            sim_df = df[["Quantity", "Discount", "Unit Price", "Category", "Sub-Category", "Region", "Ship Mode", "Segment"]].copy()
            sim_df["Discount"] = np.clip(sim_df["Discount"] + discount_adjustment, 0.0, 0.8)

            baseline_sales = df["Sales"].sum()
            simulated_sales = float(pipeline.predict(sim_df).sum())
            sales_diff = simulated_sales - baseline_sales
            diff_pct = (sales_diff / baseline_sales * 100.0) if baseline_sales > 0 else None

            s1, s2, s3 = st.columns(3)
            with s1:
                render_kpi_card("Baseline Revenue", fmt_currency(baseline_sales, True), "Actual scope", "neutral", "Current pricing", PALETTE["navy"])
            with s2:
                render_kpi_card("Simulated Revenue", fmt_currency(simulated_sales, True), f"{discount_adjustment * 100:+.0f} pp shift", "neutral", "Model forecast", PALETTE["brand"])
            with s3:
                d_txt, d_tone = delta_badge(diff_pct, "%", ref_label="vs baseline")
                render_kpi_card("Net Revenue Delta", fmt_currency(sales_diff, True), d_txt, d_tone, "Estimated variance", PALETTE["positive"] if sales_diff >= 0 else PALETTE["negative"])

            st.markdown('<div class="spacer-sm"></div>', unsafe_allow_html=True)
            fig_sim = go.Figure(
                go.Bar(
                    x=["Baseline Revenue", "Simulated Revenue"],
                    y=[baseline_sales, simulated_sales],
                    marker_color=[PALETTE["navy"], PALETTE["brand"]],
                    width=0.45,
                    text=[fmt_currency(baseline_sales, True), fmt_currency(simulated_sales, True)],
                    textposition="outside",
                    textfont=dict(size=12, color=PALETTE["ink"]),
                    hovertemplate="%{x}: $%{y:,.0f}<extra></extra>",
                )
            )
            style_plotly_fig(fig_sim, height=280, show_legend=False, yaxis_prefix="$", yaxis_format=",.0f", hovermode="closest")
            st.plotly_chart(fig_sim, width="stretch", theme=None, config=PLOTLY_CONFIG)

    with tab3:
        with st.container(border=True):
            render_section_header(
                "Top 12 Feature Importances",
                "Relative contribution of order attributes to Random Forest sales predictions",
                "EXPLAINABILITY",
            )
            top_imp = importance_df.head(12).copy()
            top_imp["Display Feature"] = top_imp["Feature"].apply(clean_feature_name)
            top_imp = top_imp.sort_values("Importance", ascending=True)
            fig_imp = go.Figure(
                go.Bar(
                    x=top_imp["Importance"] * 100.0,
                    y=top_imp["Display Feature"],
                    orientation="h",
                    marker=dict(
                        color=top_imp["Importance"],
                        colorscale=[[0, "#93C5FD"], [1, "#0057C2"]],
                    ),
                    text=[f" {v * 100:.1f}%" for v in top_imp["Importance"]],
                    textposition="outside",
                    textfont=dict(size=11, color=PALETTE["ink_secondary"]),
                    cliponaxis=False,
                    hovertemplate="<b>%{y}</b><br>Importance: %{x:.2f}%<extra></extra>",
                )
            )
            style_plotly_fig(fig_imp, height=390, show_legend=False, xaxis_title="Feature Importance (%)", hovermode="closest", margin=dict(l=12, r=60, t=14, b=28))
            fig_imp.update_xaxes(showgrid=True, gridcolor=PALETTE["grid"], ticksuffix="%", linecolor=PALETTE["border"])
            fig_imp.update_yaxes(showgrid=False)
            st.plotly_chart(fig_imp, width="stretch", theme=None, config=PLOTLY_CONFIG)

    render_page_footer("Pipeline: StandardScaler + OneHotEncoder + RandomForestRegressor", "Loaded from model_pipeline.pkl")
