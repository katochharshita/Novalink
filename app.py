"""
NovaLink - Explainable Decision Intelligence Platform for Food Waste Reduction
Prototype application built with Streamlit.
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from collections import defaultdict

from src.theme import apply_theme
from src.data_loader import get_all_recommendations
from src.logic import (
    get_action_badge_class,
    get_confidence_badge_class,
    aggregate_impact,
    is_expired,
)
from src.charts import (
    create_waste_savings_trends_chart,
    create_waste_breakdown_donut_chart,
    create_waste_breakdown_horizontal_chart,
)
from src.ui_components import (
    nl_kpi_card,
    get_suggested_action_label,
    render_risk_ring,
    price_decision_panel,
)
from src.discount_optimizer import get_suggested_action_and_discount

apply_theme()

if "action_log" not in st.session_state:
    st.session_state.action_log = []
if "selected_product_id" not in st.session_state:
    st.session_state.selected_product_id = None

@st.cache_data
def load_data():
    return get_all_recommendations()

products, recommendations = load_data()

# Sidebar: logo + two nav items only
st.sidebar.markdown("## NovaLink")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Impact"],
    label_visibility="collapsed",
)
st.sidebar.markdown("---")

# Exclude Fruits and Produce for action-focused views
available_categories = [
    c for c in sorted(products["category"].unique())
    if c not in ["Fruits", "Produce"]
]

def filter_products(products_df, store=None, category_filter="All Categories", action_filter="All Actions"):
    out = products_df[~products_df["category"].isin(["Fruits", "Produce"])].copy()
    if category_filter and category_filter != "All Categories":
        out = out[out["category"] == category_filter]
    return out

def build_action_list(products_df, recs):
    """Build action list. Uses optimizer for DISCOUNT suggestion; post-expiry: Donate or Expired."""
    action_list = []
    for _, product in products_df.iterrows():
        pid = product["product_id"]
        rec = recs.get(pid, {})
        if not rec:
            continue
        action, discount = get_suggested_action_and_discount(product, rec)
        if action == "NO_ACTION":
            continue
        days = int(product["days_to_expiry"]) if product["days_to_expiry"] is not None else 0
        if is_expired(days) and action not in ("DONATE",):
            action = "EXPIRED"
            discount = None
        risk = product["waste_risk_score"]
        baseline = rec.get("baseline_projection", {})
        revenue_risk = baseline.get("expected_revenue_loss_eur", 0)
        if days <= 0:
            reason = "Expired"
        else:
            reason = f"{days} day{'s' if days != 1 else ''} left"
        action_list.append({
            "product_id": pid,
            "name": product["name"],
            "category": product["category"],
            "days_to_expiry": days,
            "action": action,
            "discount": discount,
            "confidence": rec.get("confidence", "LOW"),
            "reason": reason,
            "risk_score": risk,
            "revenue_risk": revenue_risk,
            "product": product,
        })
    return action_list

# ============================================================================
# PAGE 1: ACTIONS DASHBOARD
# ============================================================================
if page == "Dashboard":
    st.title("Actions Dashboard")
    st.caption("Optimize pricing to reduce waste.")

    # Filter row (3 pills max)
    col_store, col_cat, col_act, col_spacer = st.columns([1, 1, 1, 1])
    with col_store:
        store_filter = st.selectbox("Store", ["Store 2K3"], label_visibility="collapsed", key="store_filter")
    with col_cat:
        category_filter = st.selectbox(
            "Category",
            ["All Categories"] + available_categories,
            label_visibility="collapsed",
            key="dash_cat",
        )
    with col_act:
        action_filter = st.selectbox(
            "Actions",
            ["All Actions", "Discount", "Bundle", "Donate"],
            label_visibility="collapsed",
            key="dash_act",
        )

    filtered_products = filter_products(products, store_filter, category_filter, action_filter)
    action_list = build_action_list(filtered_products, recommendations)
    action_list.sort(key=lambda x: -x["risk_score"])
    action_list = action_list[:20]

    # KPI mini cards
    items_needing = len([a for a in action_list])
    high_risk_count = len([p for _, p in filtered_products.iterrows() if p["waste_risk_score"] >= 80])
    total_waste_no_action = sum(
        recommendations.get(pid, {}).get("baseline_projection", {}).get("expected_waste_kg", 0)
        for pid in filtered_products["product_id"]
    )
    total_potential_avoided = 0
    for _, product in filtered_products.iterrows():
        pid = product["product_id"]
        rec = recommendations.get(pid, {})
        if not rec:
            continue
        baseline = rec.get("baseline_projection", {})
        action = rec.get("recommended_action", "NO_ACTION")
        sk = None
        if action == "DISCOUNT" and rec.get("recommended_discount_pct") == 10:
            sk = "DISCOUNT_TODAY_10"
        elif action == "DISCOUNT" and rec.get("recommended_discount_pct") == 20:
            sk = "DISCOUNT_TOMORROW_20"
        elif action == "BUNDLE":
            sk = "BUNDLE_2FOR1"
        elif action == "DONATE":
            sk = "DONATE_TODAY"
        if sk and sk in rec.get("scenarios", {}):
            sc = rec["scenarios"][sk]
            total_potential_avoided += max(0, baseline.get("expected_waste_kg", 0) - sc.get("expected_waste_kg", 0))

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        nl_kpi_card("Total items", len(filtered_products), "")
    with k2:
        nl_kpi_card("High risk", high_risk_count, "")
    with k3:
        nl_kpi_card("Expected waste (No action)", f"{total_waste_no_action:.1f}", " kg")
    with k4:
        nl_kpi_card("Potential waste avoided", f"{total_potential_avoided:.1f}", " kg")

    st.markdown("---")
    st.markdown("**Action List**")

    # Layout: table (left) + decision drawer (right)
    col_table, col_drawer = st.columns([1.2, 1])

    with col_table:
        if action_list:
            for item in action_list:
                pid = item["product_id"]
                rec = recommendations.get(pid, {})
                risk_pct = item["risk_score"]
                suggested = get_suggested_action_label(item["action"], item["discount"])
                risk_html = render_risk_ring(risk_pct)
                badge_class = get_action_badge_class(item["action"])
                row_col1, row_col2, row_col3, row_col4 = st.columns([2, 1, 1, 0.8])
                with row_col1:
                    st.markdown(
                        f"<div><strong>{item['name']}</strong><br><span style='font-size:0.8rem;color:#5f6368;'>{item['category']}, {item['reason']}</span></div>",
                        unsafe_allow_html=True,
                    )
                with row_col2:
                    st.markdown(risk_html, unsafe_allow_html=True)
                with row_col3:
                    st.markdown(f'<span class="badge {badge_class}">{suggested}</span>', unsafe_allow_html=True)
                with row_col4:
                    if st.button("Adjust Price", key=f"btn_{pid}", use_container_width=True, type="primary"):
                        st.session_state.selected_product_id = pid
                        st.rerun()
                st.markdown("---")
        else:
            st.info("No actions needed for the selected filters.")

    with col_drawer:
        st.markdown("**Decision**")
        if st.session_state.selected_product_id:
            product = products[products["product_id"] == st.session_state.selected_product_id].iloc[0]
            recommendation = recommendations.get(st.session_state.selected_product_id, {})
            if recommendation:
                price_decision_panel(
                    product,
                    recommendation,
                    st.session_state.action_log,
                    st.session_state.selected_product_id,
                )
            else:
                st.warning("No recommendation found.")
        else:
            st.caption("Select a product from the Action List to see the recommendation and Approve / Adjust / Decline.")

# ============================================================================
# PAGE 2: WASTE & SAVINGS REPORT
# ============================================================================
else:
    st.title("Waste & Savings Report")
    date_start = (datetime.now() - timedelta(days=30)).strftime("%b %d")
    date_end = datetime.now().strftime("%b %d, %Y")
    st.caption(f"{date_start} – {date_end}")

    impact = aggregate_impact(products, recommendations, st.session_state.action_log)
    total_baseline_waste = sum(
        recommendations.get(pid, {}).get("baseline_projection", {}).get("expected_waste_kg", 0)
        for pid in products["product_id"]
    )
    waste_reduction_pct = (
        (impact["waste_avoided_kg"] / total_baseline_waste * 100) if total_baseline_waste else 0
    )
    waste_avoided_tonnes = impact["waste_avoided_kg"] / 1000
    waste_reduction_index = min(100, int(50 + waste_reduction_pct * 0.5))

    report_md_top = f"""
# NovaLink Waste & Savings Report
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Period:** {date_start} – {date_end}

## Summary
- **Saved Revenue:** €{impact['revenue_recovered_eur']:,.2f}
- **Waste Reduction:** {waste_reduction_pct:.1f}%
- **Waste Avoided:** {impact['waste_avoided_kg']:.1f} kg
- **CO₂ Saved:** {impact['co2_saved_kg']:.1f} kg

---
*Report generated from NovaLink prototype (sample dataset).*
    """
    html_report_top = f"""<!DOCTYPE html><html><head><title>NovaLink Report</title></head><body>{report_md_top.replace(chr(10), '<br>')}</body></html>"""
    header_r1, header_r2 = st.columns([1, 1])
    with header_r2:
        st.download_button(
            "Download Report",
            data=html_report_top,
            file_name=f"novalink_report_{datetime.now().strftime('%Y%m%d')}.html",
            mime="text/html",
            use_container_width=False,
            key="dl_report_btn",
        )

    # 5 KPI cards
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        nl_kpi_card("Saved Revenue", f"€{impact['revenue_recovered_eur']:,.0f}", "")
    with c2:
        nl_kpi_card("Waste Reduction", f"{waste_reduction_pct:.0f}", "%")
    with c3:
        nl_kpi_card("Waste Avoided", f"{waste_avoided_tonnes:.1f}", " tons")
    with c4:
        nl_kpi_card("Waste Reduction Index", str(waste_reduction_index), "")
    with c5:
        st.markdown(
            """
            <div class="nl-kpi" style="text-align: center;">
                <div class="nl-kpi-label">Profit Forecast</div>
                <div class="nl-kpi-value" style="color: #34a853;">+€1,250</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Category € for donut and horizontal bar (from action_log or derived)
    category_eur = defaultdict(float)
    for log_entry in st.session_state.action_log:
        if log_entry.get("action") != "approved":
            continue
        pid = log_entry.get("product_id")
        rev = log_entry.get("revenue_eur", 0)
        if pid is not None:
            prods = products[products["product_id"] == pid]
            if len(prods) > 0:
                cat = prods.iloc[0]["category"]
                category_eur[cat] += rev
    if not category_eur:
        for _, p in products.iterrows():
            category_eur[p["category"]] += (
                recommendations.get(p["product_id"], {}).get("baseline_projection", {}).get("expected_revenue_loss_eur", 0) * 0.1
            )
    category_eur = dict(category_eur)

    tab_overview, tab_store = st.tabs(["Overview", "Store 2K3"])

    with tab_overview:
        chart_col_left, chart_col_right = st.columns([1.2, 1])

        with chart_col_left:
            st.markdown("**Waste & Savings Trends**")
            st.plotly_chart(
                create_waste_savings_trends_chart(products, recommendations, st.session_state.action_log),
                use_container_width=True,
                config={"displayModeBar": False},
            )

        with chart_col_right:
            st.plotly_chart(
                create_waste_breakdown_donut_chart(category_eur, "Waste Breakdown"),
                use_container_width=True,
                config={"displayModeBar": False},
            )

        st.markdown("---")

        # Top Products Saved + Waste Breakdown horizontal
        bot_left, bot_mid = st.columns([1, 1])

        with bot_left:
            st.markdown("**Top Products Saved**")
            top_saved = {}
            for log_entry in st.session_state.action_log:
                if log_entry.get("action") == "approved":
                    pid = log_entry.get("product_id")
                    wa = log_entry.get("waste_avoided_kg", 0)
                    name = log_entry.get("product_name", "—")
                    if pid not in top_saved:
                        top_saved[pid] = {"name": name, "kg": 0}
                    top_saved[pid]["kg"] += wa
            sorted_top = sorted(top_saved.items(), key=lambda x: -x[1]["kg"])[:5]
            if sorted_top:
                for pid, d in sorted_top:
                    st.markdown(f"- **{d['name']}** — {d['kg']:.0f} kg")
            else:
                st.caption("No products saved yet. Approve actions on the Dashboard to see impact.")

        with bot_mid:
            st.markdown("**Waste Breakdown (by category)**")
            st.plotly_chart(
                create_waste_breakdown_horizontal_chart(category_eur, "Waste Breakdown"),
                use_container_width=True,
                config={"displayModeBar": False},
            )

    with tab_store:
        st.caption("Store 2K3 view — same metrics filtered by store.")
        st.plotly_chart(
            create_waste_savings_trends_chart(products, recommendations, st.session_state.action_log),
            use_container_width=True,
            config={"displayModeBar": False},
        )
        st.plotly_chart(
            create_waste_breakdown_donut_chart(category_eur, "Waste Breakdown (Store 2K3)"),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    # Export section
    st.markdown("---")
    st.markdown("**Export**")
    exp1, exp2 = st.columns(2)
    with exp1:
        if st.session_state.action_log:
            log_df = pd.DataFrame(st.session_state.action_log)
            csv = log_df.to_csv(index=False)
            st.download_button(
                "Download Decisions (CSV)",
                data=csv,
                file_name=f"novalink_decisions_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True,
                key="dl_csv",
            )
        else:
            st.info("No decisions to export yet.")
            st.caption("Expected impact preview: approve recommended actions on the Dashboard to see waste avoided and revenue protected.")
    with exp2:
        report_md = f"""
# NovaLink Waste & Savings Report
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Summary
- **Saved Revenue:** €{impact['revenue_recovered_eur']:,.2f}
- **Waste Reduction:** {waste_reduction_pct:.1f}%
- **Waste Avoided:** {impact['waste_avoided_kg']:.1f} kg
- **CO₂ Saved:** {impact['co2_saved_kg']:.1f} kg

---
*Report generated from NovaLink prototype (sample dataset).*
        """
        html_report = f"""<!DOCTYPE html><html><head><title>NovaLink Report</title></head><body>{report_md.replace(chr(10), '<br>')}</body></html>"""
        st.download_button(
            "Download Summary Report (HTML)",
            data=html_report,
            file_name=f"novalink_report_{datetime.now().strftime('%Y%m%d')}.html",
            mime="text/html",
            use_container_width=True,
            key="dl_html",
        )
