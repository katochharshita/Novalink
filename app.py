"""
NovaLink - Explainable Decision Intelligence Platform for Food Waste Reduction
Prototype application built with Streamlit.
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from src.theme import apply_theme
from src.data_loader import get_all_recommendations
from src.logic import (
    calculate_time_sensitivity,
    get_action_badge_class,
    get_confidence_badge_class,
    calculate_meals_saved,
    aggregate_impact,
    get_category_insight,
    get_velocity_insight
)
from src.charts import (
    create_sales_trend_chart,
    create_driver_contribution_chart,
    create_scenario_comparison_chart,
    create_waste_by_category_chart,
    create_waste_over_time_chart,
    create_revenue_by_category_chart,
    create_revenue_over_time_chart
)
from src.ui_components import (
    render_action_badge,
    render_confidence_badge,
    render_insight_box,
    kpi_tile,
    action_card,
    recommendation_card,
    driver_bar_list,
    baseline_risk_box,
    scenario_simulator
)
from src.ui_scoring import (
    render_score_comparison_chart,
    render_score_breakdown_radar,
    render_tradeoff_panel
)

# Apply theme
apply_theme()

# Initialize session state
if 'action_log' not in st.session_state:
    st.session_state.action_log = []
if 'selected_product_id' not in st.session_state:
    st.session_state.selected_product_id = None
if 'walkthrough_active' not in st.session_state:
    st.session_state.walkthrough_active = False
if 'walkthrough_step' not in st.session_state:
    st.session_state.walkthrough_step = 0
if 'walkthrough_page' not in st.session_state:
    st.session_state.walkthrough_page = "Decision Dashboard"
if 'selected_scenario' not in st.session_state:
    st.session_state.selected_scenario = "NO_ACTION"
if 'show_adjust' not in st.session_state:
    st.session_state.show_adjust = False

# Load data
@st.cache_data
def load_data():
    return get_all_recommendations()

products, recommendations = load_data()

# Sidebar navigation
st.sidebar.title("🌱 NovaLink")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigation",
    ["Decision Dashboard", "Impact"]
)

st.sidebar.markdown("---")
if st.sidebar.button("🎯 Start Guided Walkthrough", use_container_width=True, type="primary"):
    st.session_state.walkthrough_active = True
    st.session_state.walkthrough_step = 1
    st.session_state.walkthrough_page = "Decision Dashboard"
    st.session_state.selected_product_id = None
    st.rerun()

if st.session_state.walkthrough_active:
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Walkthrough")
    st.sidebar.write(f"Step {st.session_state.walkthrough_step} of 7")
    
    col_prev, col_next = st.sidebar.columns(2)
    with col_prev:
        if st.button("◀ Previous", use_container_width=True, disabled=(st.session_state.walkthrough_step == 1), key="walkthrough_prev"):
            st.session_state.walkthrough_step = max(1, st.session_state.walkthrough_step - 1)
            st.rerun()
    with col_next:
        if st.button("Next ▶", use_container_width=True, disabled=(st.session_state.walkthrough_step == 7), key="walkthrough_next"):
            st.session_state.walkthrough_step = min(7, st.session_state.walkthrough_step + 1)
            st.rerun()
    
    if st.sidebar.button("❌ End Walkthrough", use_container_width=True, key="walkthrough_end"):
        st.session_state.walkthrough_active = False
        st.session_state.walkthrough_step = 0
        st.rerun()

# ============================================================================
# SCREEN 1: DECISION DASHBOARD
# ============================================================================
if page == "Decision Dashboard":
    st.title("Decision Dashboard")
    
    # ========================================================================
    # LAYER 1: Today's Risk Snapshot
    # ========================================================================
    st.markdown("### Today's Risk Snapshot")
    
    # Sidebar filters
    st.sidebar.markdown("### Filters")
    # Exclude Fruits and Produce (no best before dates)
    available_categories = [cat for cat in sorted(products['category'].unique()) 
                           if cat not in ['Fruits', 'Produce']]
    category_filter = st.sidebar.multiselect(
        "Category",
        options=available_categories,
        default=[]
    )
    urgency_filter = st.sidebar.slider(
        "Days to expiry (max)",
        min_value=0,
        max_value=14,
        value=14
    )
    
    # Filter products - exclude Fruits and Produce (no best before dates)
    filtered_products = products.copy()
    filtered_products = filtered_products[~filtered_products['category'].isin(['Fruits', 'Produce'])]
    if category_filter:
        filtered_products = filtered_products[filtered_products['category'].isin(category_filter)]
    filtered_products = filtered_products[filtered_products['days_to_expiry'] <= urgency_filter]
    
    # Calculate KPIs for Layer 1
    items_needing_action = len([p for _, p in filtered_products.iterrows() 
                                 if recommendations.get(p['product_id'], {}).get('recommended_action', 'NO_ACTION') != 'NO_ACTION'])
    
    total_waste_no_action = sum(
        recommendations.get(pid, {}).get('baseline_projection', {}).get('expected_waste_kg', 0)
        for pid in filtered_products['product_id']
    )
    
    total_revenue_lost_no_action = sum(
        recommendations.get(pid, {}).get('baseline_projection', {}).get('expected_revenue_loss_eur', 0)
        for pid in filtered_products['product_id']
    )
    
    # Potential waste avoided if all recommendations applied
    total_waste_avoided_potential = 0
    for _, product in filtered_products.iterrows():
        pid = product['product_id']
        rec = recommendations.get(pid, {})
        if rec:
            baseline = rec.get('baseline_projection', {})
            action = rec.get('recommended_action', 'NO_ACTION')
            
            scenario_key = None
            if action == "DISCOUNT" and rec.get('recommended_discount_pct') == 10:
                scenario_key = "DISCOUNT_TODAY_10"
            elif action == "DISCOUNT" and rec.get('recommended_discount_pct') == 20:
                scenario_key = "DISCOUNT_TOMORROW_20"
            elif action == "BUNDLE":
                scenario_key = "BUNDLE_2FOR1"
            elif action == "DONATE":
                scenario_key = "DONATE_TODAY"
            
            if scenario_key and scenario_key in rec.get('scenarios', {}):
                scenario = rec['scenarios'][scenario_key]
                waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)
                total_waste_avoided_potential += max(0, waste_avoided)
    
    # Walkthrough overlay for step 1
    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 1:
        st.markdown("""
        <div class="walkthrough-highlight">
            <h3>🎯 Step 1 of 7: Today's Risk Snapshot</h3>
            <p><strong>These 4 KPI tiles show today's key metrics:</strong></p>
            <ul>
                <li><strong>Items needing action:</strong> Number of products requiring decisions</li>
                <li><strong>Waste if no action:</strong> Expected waste (kg) if nothing is done</li>
                <li><strong>Revenue lost if no action:</strong> Expected revenue loss (€)</li>
                <li><strong>Potential waste avoided today:</strong> What we can save by taking action</li>
            </ul>
            <p>The insight box below shows the top risk driver for today.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # 4 KPI tiles
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_tile("Items needing action", items_needing_action, "")
    with col2:
        kpi_tile("Waste if no action", f"{total_waste_no_action:.1f}", "kg")
    with col3:
        kpi_tile("Revenue lost if no action", f"€{total_revenue_lost_no_action:.2f}", "")
    with col4:
        kpi_tile("Potential waste avoided today", f"{total_waste_avoided_potential:.1f}", "kg")
    
    # Insight callout
    insight = get_velocity_insight(products)
    render_insight_box(f"Top driver today: {insight}")
    
    st.markdown("---")
    
    # ========================================================================
    # LAYER 2 & 3: Action Queue (left) + Decision Panel (right)
    # ========================================================================
    
    # Walkthrough overlay for step 2
    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 2:
        st.markdown("""
        <div class="walkthrough-highlight">
            <h3>🎯 Step 2 of 7: Action Queue</h3>
            <p><strong>The Action Queue shows products that need decisions today.</strong></p>
            <ul>
                <li>Each card shows: product name, days to expiry, recommended action, and confidence level</li>
                <li>Use sorting options to prioritize by waste risk, revenue risk, or urgency</li>
                <li>Click "Review decision" on any product to see detailed recommendations</li>
            </ul>
            <p><strong>Next:</strong> Click "Review decision" on the top product to proceed.</p>
        </div>
        """, unsafe_allow_html=True)
    
    col_queue, col_panel = st.columns([1, 1.2])
    
    with col_queue:
        st.markdown("### Action Queue")
        
        # Sorting options (max 3)
        sort_option = st.radio(
            "Sort by",
            ["Highest waste risk", "Highest revenue risk", "Soonest expiry"],
            horizontal=True,
            label_visibility="collapsed"
        )
        
        # Build action list
        action_list = []
        for _, product in filtered_products.iterrows():
            pid = product['product_id']
            rec = recommendations.get(pid, {})
            if not rec:
                continue
            
            action = rec.get('recommended_action', 'NO_ACTION')
            if action == 'NO_ACTION':
                continue
            
            # Create reason summary from drivers
            days = product['days_to_expiry']
            velocity = product['sales_velocity_change_pct']
            stock = product['stock_on_hand']
            risk = product['waste_risk_score']
            baseline = rec.get('baseline_projection', {})
            revenue_risk = baseline.get('expected_revenue_loss_eur', 0)
            
            reason_parts = []
            if days <= 2:
                reason_parts.append(f"{days} day{'s' if days != 1 else ''} left")
            if velocity < -15:
                reason_parts.append("declining velocity")
            if stock > 25:
                reason_parts.append("high stock")
            if risk > 75:
                reason_parts.append("high risk")
            
            reason = " + ".join(reason_parts) if reason_parts else "Action recommended"
            
            action_list.append({
                'product_id': pid,
                'name': product['name'],
                'category': product['category'],
                'days_to_expiry': days,
                'action': action,
                'discount': rec.get('recommended_discount_pct'),
                'confidence': rec.get('confidence', 'LOW'),
                'reason': reason,
                'risk_score': risk,
                'revenue_risk': revenue_risk,
                'product': product
            })
        
        # Sort
        if sort_option == "Highest waste risk":
            action_list.sort(key=lambda x: -x['risk_score'])
        elif sort_option == "Highest revenue risk":
            action_list.sort(key=lambda x: -x['revenue_risk'])
        else:  # Soonest expiry
            action_list.sort(key=lambda x: x['days_to_expiry'])
        
        # Show top 12
        action_list = action_list[:12]
        
        # Auto-select top product for walkthrough step 2->3
        if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 2 and action_list:
            if not st.session_state.selected_product_id:
                # Don't auto-select, let user click
                pass
        
        if action_list:
            for idx, action_item in enumerate(action_list):
                is_selected = st.session_state.selected_product_id == action_item['product_id']
                
                if action_card(
                    action_item['name'],
                    action_item['category'],
                    action_item['days_to_expiry'],
                    action_item['action'],
                    action_item['discount'],
                    action_item['confidence'],
                    action_item['reason'],
                    action_item['product'],
                    is_selected,
                    f"select_{action_item['product_id']}"
                ):
                    st.session_state.selected_product_id = action_item['product_id']
                    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 2:
                        st.session_state.walkthrough_step = 3
                    st.rerun()
                
                if idx < len(action_list) - 1:
                    st.markdown("---")
        else:
            st.info("No actions needed for the selected filters.")
    
    with col_panel:
        st.markdown("### Decision Panel")
        
        if st.session_state.selected_product_id:
            product = products[products['product_id'] == st.session_state.selected_product_id].iloc[0]
            recommendation = recommendations.get(st.session_state.selected_product_id, {})
            
            if not recommendation:
                st.error("No recommendation found.")
            else:
                # 4 Tabs
                tab1, tab2, tab3, tab4 = st.tabs(["Decide", "Why", "What-if", "History"])
                
                # TAB 1: DECIDE
                with tab1:
                    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 3:
                        st.markdown("""
                        <div class="walkthrough-highlight">
                            <h3>🎯 Step 3 of 7: Review Recommendation</h3>
                            <p><strong>The Decide tab shows:</strong></p>
                            <ul>
                                <li><strong>Recommended action:</strong> What to do (discount, bundle, or donate)</li>
                                <li><strong>Confidence level:</strong> How certain the system is</li>
                                <li><strong>Outcome chips:</strong> Waste avoided, revenue protected, CO₂ saved vs No Action</li>
                                <li><strong>Action buttons:</strong> Approve, Adjust, or Decline</li>
                            </ul>
                            <p><strong>Next:</strong> Click the "Why" tab to see the reasoning behind this recommendation.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    recommendation_card(
                        recommendation,
                        product,
                        st.session_state.action_log,
                        st.session_state.selected_product_id
                    )
                
                # TAB 2: WHY (Explainability)
                with tab2:
                    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 4:
                        st.markdown("""
                        <div class="walkthrough-highlight">
                            <h3>🎯 Step 4 of 7: Understand Why</h3>
                            <p><strong>The Why tab shows transparent reasoning:</strong></p>
                            <ul>
                                <li><strong>One-sentence explanation:</strong> Quick summary of why this action is recommended</li>
                                <li><strong>Score comparison:</strong> See how all 5 actions scored</li>
                                <li><strong>Score breakdown:</strong> 4-dimensional analysis (waste, revenue, sustainability, feasibility)</li>
                                <li><strong>Top drivers:</strong> Key factors influencing the decision</li>
                                <li><strong>Trade-off analysis:</strong> Why alternatives scored lower</li>
                            </ul>
                            <p><strong>Next:</strong> Click the "What-if" tab to compare different scenarios.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("### Why this recommendation")
                    
                    # Show that this is the best action out of 5
                    top_score = recommendation.get('top_score', 0)
                    action_scores = recommendation.get('action_scores', {})
                    
                    if action_scores:
                        st.markdown(f"**This action scored {top_score:.1f} out of 100, ranking highest among {len(action_scores)} evaluated options.**")
                    
                    # One sentence
                    st.write(recommendation.get('why_summary', 'N/A'))
                    
                    # Score comparison chart
                    if action_scores:
                        st.markdown("#### How All Actions Scored")
                        st.plotly_chart(
                            render_score_comparison_chart(action_scores),
                            use_container_width=True,
                            config={'displayModeBar': False}
                        )
                    
                    # Score breakdown (4 dimensions)
                    score_breakdowns = recommendation.get('score_breakdowns', {})
                    top_action_key = None
                    if recommendation.get('recommended_action') == 'DISCOUNT' and recommendation.get('recommended_discount_pct') == 10:
                        top_action_key = 'DISCOUNT_TODAY_10'
                    elif recommendation.get('recommended_action') == 'DISCOUNT' and recommendation.get('recommended_discount_pct') == 20:
                        top_action_key = 'DISCOUNT_TOMORROW_20'
                    elif recommendation.get('recommended_action') == 'BUNDLE':
                        top_action_key = 'BUNDLE_2FOR1'
                    elif recommendation.get('recommended_action') == 'DONATE':
                        top_action_key = 'DONATE_TODAY'
                    else:
                        top_action_key = 'NO_ACTION'
                    
                    if top_action_key and top_action_key in score_breakdowns:
                        st.markdown("#### Score Breakdown (4 Dimensions)")
                        breakdown = score_breakdowns[top_action_key]
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Waste Prevention", f"{breakdown.get('waste_prevention', 0):.1f}")
                        with col2:
                            st.metric("Revenue Preservation", f"{breakdown.get('revenue_preservation', 0):.1f}")
                        with col3:
                            st.metric("Sustainability", f"{breakdown.get('sustainability', 0):.1f}")
                        with col4:
                            st.metric("Operational Feasibility", f"{breakdown.get('operational_feasibility', 0):.1f}")
                        
                        # Radar chart
                        st.plotly_chart(
                            render_score_breakdown_radar(breakdown),
                            use_container_width=True,
                            config={'displayModeBar': False}
                        )
                    
                    # Top 3 drivers
                    drivers = recommendation.get('drivers', [])
                    top_drivers = sorted(drivers, key=lambda x: x.get('weight', 0), reverse=True)[:3]
                    
                    st.markdown("#### Top drivers")
                    driver_bar_list(top_drivers)
                    
                    # Baseline risk box
                    baseline = recommendation.get('baseline_projection', {})
                    baseline_risk_box(baseline)
                    
                    # Trade-off panel
                    tradeoff_summary = recommendation.get('tradeoff_summary', [])
                    runner_ups = recommendation.get('runner_up_actions', [])
                    if tradeoff_summary or runner_ups:
                        render_tradeoff_panel(tradeoff_summary, runner_ups, action_scores)
                    
                    # Detailed reasoning (expander)
                    with st.expander("See detailed reasoning"):
                        st.plotly_chart(
                            create_driver_contribution_chart(drivers),
                            use_container_width=True,
                            config={'displayModeBar': False}
                        )
                        st.markdown("**All drivers:**")
                        for driver in drivers:
                            st.write(f"- {driver['label']}: {driver['value']} (weight: {driver['weight']*100:.1f}%)")
                    
                # TAB 3: WHAT-IF
                with tab3:
                    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 5:
                        st.markdown("""
                        <div class="walkthrough-highlight">
                            <h3>🎯 Step 5 of 7: Compare Scenarios</h3>
                            <p><strong>The What-if tab lets you explore alternatives:</strong></p>
                            <ul>
                                <li><strong>Scenario pills:</strong> Click to compare different actions (discount today, discount tomorrow, bundle, donate, no action)</li>
                                <li><strong>KPI strip:</strong> See sell-through, waste, revenue, and CO₂ for each scenario</li>
                                <li><strong>Comparison chart:</strong> Visual comparison of waste vs revenue across scenarios</li>
                            </ul>
                            <p><strong>Next:</strong> Navigate to "Impact" page in the sidebar to see cumulative results.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    scenario_simulator(recommendation)
                
                # TAB 4: HISTORY
                with tab4:
                    st.markdown("### Decision History")
                    recent_logs = [log for log in st.session_state.action_log 
                                 if log.get('product_id') == st.session_state.selected_product_id]
                    
                    if recent_logs:
                        for log in recent_logs[-10:]:
                            st.write(f"**{log.get('timestamp', '')[:16]}** - {log.get('action', '').upper()}")
                            if log.get('action') == 'approved':
                                st.caption(f"Waste avoided: {log.get('waste_avoided_kg', 0):.1f} kg | Revenue: €{log.get('revenue_eur', 0):.2f}")
                    else:
                        st.info("No history for this product.")
        else:
            st.info("👈 Select a product from the Action Queue to see recommendation details.")
            if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 2:
                st.markdown("""
                <div class="walkthrough-highlight">
                    <p><strong>👆 Click "Review decision" on any product card in the Action Queue to load it here.</strong></p>
                </div>
                """, unsafe_allow_html=True)

# ============================================================================
# SCREEN 2: IMPACT (Executive View)
# ============================================================================
elif page == "Impact":
    st.title("Impact")
    
    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 6:
        st.markdown("""
        <div class="walkthrough-highlight">
            <h3>🎯 Step 6 of 7: View Impact</h3>
            <p><strong>The Impact page shows cumulative results:</strong></p>
            <ul>
                <li><strong>KPI tiles:</strong> Total waste avoided, CO₂ saved, meals saved, revenue protected</li>
                <li><strong>Waste Avoided chart:</strong> Filter by time period and category to see trends</li>
                <li><strong>Revenue Protected chart:</strong> See revenue impact over time or by category</li>
                <li><strong>Export:</strong> Download CSV logs or HTML reports</li>
            </ul>
            <p><strong>Next:</strong> This completes the walkthrough! You now know how to use NovaLink.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Auto-advance walkthrough when on Impact page
    if st.session_state.walkthrough_active and st.session_state.walkthrough_step == 5:
        st.session_state.walkthrough_step = 6
    
    # Insight
    category_insight = get_category_insight(products, recommendations)
    render_insight_box(f"Highest waste-risk category this period: {category_insight}")
    
    # Aggregate impact (all time)
    impact = aggregate_impact(products, recommendations, st.session_state.action_log)
    
    # 4 KPI tiles
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        kpi_tile("Waste avoided", f"{impact['waste_avoided_kg']:.1f}", "kg")
    with col2:
        kpi_tile("CO₂ saved", f"{impact['co2_saved_kg']:.1f}", "kg")
    with col3:
        meals = calculate_meals_saved(impact['waste_avoided_kg'])
        kpi_tile("Meals saved", f"{meals}", "")
    with col4:
        kpi_tile("Revenue protected", f"€{impact['revenue_recovered_eur']:.2f}", "")
    
    # Helper function to filter action log by time period
    def parse_timestamp(ts):
        """Parse timestamp string to datetime, handling various formats."""
        if not ts:
            return datetime(2000, 1, 1)
        try:
            # Try ISO format
            dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
            # Remove timezone info for comparison
            if dt.tzinfo:
                dt = dt.replace(tzinfo=None)
            return dt
        except:
            try:
                # Try simple format
                return datetime.strptime(ts[:19], '%Y-%m-%dT%H:%M:%S')
            except:
                return datetime(2000, 1, 1)
    
    def filter_by_period(action_log, period):
        """Filter action log by time period."""
        from datetime import timedelta
        now = datetime.now()
        filtered = action_log.copy()
        
        if period == "Today":
            cutoff = now - timedelta(days=1)
        elif period == "This week":
            cutoff = now - timedelta(days=7)
        elif period == "This month":
            cutoff = now - timedelta(days=30)
        elif period == "Last 3 months":
            cutoff = now - timedelta(days=90)
        else:  # All time
            return filtered
        
        return [log for log in filtered 
                if parse_timestamp(log.get('timestamp')) >= cutoff]
    
    # Two charts: Waste Avoided and Revenue Protected
    st.markdown("### Impact Analysis")
    
    # Shared filters for both charts
    col_filter1, col_filter2 = st.columns(2)
    
    with col_filter1:
        chart_period = st.selectbox(
            "Time period",
            ["All time", "Today", "This week", "This month", "Last 3 months"],
            index=0,
            key="chart_period"
        )
    
    with col_filter2:
        # Exclude Fruits and Produce (no best before dates)
        available_categories = [cat for cat in sorted(products['category'].unique()) 
                               if cat not in ['Fruits', 'Produce']]
        categories = ["Overall"] + available_categories
        chart_category = st.selectbox(
            "Category",
            categories,
            index=0,
            key="chart_category"
        )
    
    # Filter by time period
    filtered_log = filter_by_period(st.session_state.action_log, chart_period)
    
    # Filter by category if not "Overall"
    if chart_category != "Overall":
        category_filtered_log = []
        for log in filtered_log:
            product_id = log.get('product_id')
            product_rows = products[products['product_id'] == product_id]
            if len(product_rows) > 0:
                product_category = product_rows.iloc[0]['category']
                if product_category == chart_category:
                    category_filtered_log.append(log)
        filtered_log = category_filtered_log
    
    # Chart 1: Waste Avoided
    st.markdown("#### Waste Avoided")
    if chart_category == "Overall":
        # Show category breakdown when Overall is selected
        st.plotly_chart(
            create_waste_by_category_chart(products, recommendations, filtered_log),
            use_container_width=True,
            config={'displayModeBar': False}
        )
    else:
        # Show time series when specific category is selected
        st.plotly_chart(
            create_waste_over_time_chart(filtered_log, category_name=chart_category),
            use_container_width=True,
            config={'displayModeBar': False}
        )
    
    st.markdown("---")
    
    # Chart 2: Revenue Protected
    st.markdown("#### Revenue Protected")
    if chart_category == "Overall":
        # Show category breakdown when Overall is selected
        st.plotly_chart(
            create_revenue_by_category_chart(products, recommendations, filtered_log),
            use_container_width=True,
            config={'displayModeBar': False}
        )
    else:
        # Show time series when specific category is selected
        st.plotly_chart(
            create_revenue_over_time_chart(filtered_log, category_name=chart_category),
            use_container_width=True,
            config={'displayModeBar': False}
        )
    
    # Export buttons
    st.markdown("---")
    st.markdown("### Export")
    
    col_exp1, col_exp2 = st.columns(2)
    
    with col_exp1:
        if st.session_state.action_log:
            log_df = pd.DataFrame(st.session_state.action_log)
            csv = log_df.to_csv(index=False)
            st.download_button(
                label="Download Decisions Log (CSV)",
                data=csv,
                file_name=f"novalink_decisions_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.info("No decisions to export.")
    
    with col_exp2:
        # Generate HTML report
        total_decisions = len(st.session_state.action_log)
        approved = len([log for log in st.session_state.action_log if log.get('action') == 'approved'])
        approval_rate = (approved/total_decisions)*100 if total_decisions > 0 else 0
        
        report_md = f"""
# NovaLink Impact Report
**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary
This report summarizes the operational, financial, and sustainability impact of decision-making activities using the NovaLink platform.

## Key Metrics
- **Waste Avoided:** {impact['waste_avoided_kg']:.2f} kg
- **CO₂ Saved:** {impact['co2_saved_kg']:.2f} kg
- **Meals Saved:** {calculate_meals_saved(impact['waste_avoided_kg'])} (estimate: 0.5 kg per meal)
- **Revenue Protected:** €{impact['revenue_recovered_eur']:.2f}

## Decision Activity
- **Total Decisions:** {total_decisions}
- **Approved Actions:** {approved}
- **Approval Rate:** {approval_rate:.1f}%

## Recommendations
Continue monitoring high-risk products and leveraging explainable recommendations to optimize waste reduction strategies.

---
*This is a prototype report generated from sample dataset.*
        """
        
        html_report = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>NovaLink Weekly Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                h1 {{ color: #667eea; }}
                .metric {{ background: #f0f2f6; padding: 15px; margin: 10px 0; border-radius: 5px; }}
            </style>
        </head>
        <body>
            {report_md.replace('#', '<h1>').replace('##', '<h2>').replace('**', '<strong>').replace('*', '</strong>')}
        </body>
        </html>
        """
        
        st.download_button(
            label="Download Summary Report (HTML)",
            data=html_report,
            file_name=f"novalink_report_{datetime.now().strftime('%Y%m%d')}.html",
            mime="text/html",
            use_container_width=True
        )
