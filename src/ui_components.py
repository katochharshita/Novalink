"""
Reusable UI components for NovaLink prototype.
"""

import streamlit as st
from src.logic import get_action_badge_class, get_confidence_badge_class, calculate_time_sensitivity
from src.charts import create_sales_trend_chart, create_scenario_comparison_chart

def render_action_badge(action):
    """Render action badge."""
    badge_class = get_action_badge_class(action)
    return f'<span class="badge {badge_class}">{action}</span>'

def render_confidence_badge(confidence):
    """Render confidence badge."""
    badge_class = get_confidence_badge_class(confidence)
    return f'<span class="badge {badge_class}">{confidence}</span>'

def render_insight_box(message):
    """Render insight callout box."""
    st.markdown(f"""
    <div class="insight-box">
        <strong>💡 Insight:</strong> {message}
    </div>
    """, unsafe_allow_html=True)

def kpi_tile(label, value, unit=""):
    """Render a clean KPI tile."""
    st.markdown(f"""
    <div style="background-color: #f8f9fa; padding: 1.5rem; border-radius: 0.5rem; border: 1px solid #e9ecef;">
        <div style="font-size: 0.9rem; color: #6c757d; margin-bottom: 0.5rem;">{label}</div>
        <div style="font-size: 2rem; font-weight: bold; color: #212529;">{value}{unit}</div>
    </div>
    """, unsafe_allow_html=True)

def action_card(name, category, days, action, discount, confidence, reason, product, is_selected, key):
    """Create a compact action card for the Action Queue."""
    border_color = "#667eea" if is_selected else "#e9ecef"
    bg_color = "#f0f4ff" if is_selected else "#ffffff"
    
    st.markdown(f"""
    <div style="background-color: {bg_color}; padding: 1rem; border-radius: 0.5rem; border: 2px solid {border_color}; margin-bottom: 0.5rem;">
        <div style="display: flex; justify-content: space-between; align-items: start;">
            <div style="flex: 1;">
                <div style="font-weight: 600; font-size: 1rem; margin-bottom: 0.25rem;">{name}</div>
                <div style="font-size: 0.85rem; color: #6c757d; margin-bottom: 0.5rem;">{category}</div>
                <div style="display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; margin-bottom: 0.5rem;">
                    <span style="font-size: 1.5rem; font-weight: bold; color: #dc3545;">{days}</span>
                    <span style="font-size: 0.85rem; color: #6c757d;">days left</span>
                </div>
                <div style="margin-bottom: 0.5rem;">
                    {render_action_badge(action)}
                    {render_confidence_badge(confidence)}
                </div>
                <div style="font-size: 0.85rem; color: #495057;">{reason}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Mini sparkline (simplified - just show trend indicator)
    sales_trend = "📉" if product['sales_velocity_change_pct'] < 0 else "📈"
    st.caption(f"Sales trend: {sales_trend}")
    
    return st.button("Review decision", key=key, use_container_width=True)

def recommendation_card(recommendation, product, action_log, product_id):
    """Render the main recommendation card in Decide tab."""
    action = recommendation.get('recommended_action', 'NO_ACTION')
    discount = recommendation.get('recommended_discount_pct')
    confidence = recommendation.get('confidence', 'LOW')
    time_sens = calculate_time_sensitivity(product['days_to_expiry'])
    
    # Headline
    if action == "DISCOUNT":
        headline = f"{discount}% Discount Today"
    elif action == "BUNDLE":
        headline = "Bundle 2-for-1"
    elif action == "DONATE":
        headline = "Donate Today"
    else:
        headline = "No Action"
    
    st.markdown(f"## Recommended: {headline}")
    
    # Badges
    col_badge1, col_badge2 = st.columns(2)
    with col_badge1:
        st.markdown(render_confidence_badge(confidence), unsafe_allow_html=True)
    with col_badge2:
        if time_sens in ['CRITICAL', 'HIGH']:
            st.markdown(f"**Act within 24h**")
        elif time_sens == 'MEDIUM':
            st.markdown(f"**Act within 48h**")
    
    # Outcome chips
    baseline = recommendation.get('baseline_projection', {})
    scenario_key = None
    if action == "DISCOUNT" and discount == 10:
        scenario_key = "DISCOUNT_TODAY_10"
    elif action == "DISCOUNT" and discount == 20:
        scenario_key = "DISCOUNT_TOMORROW_20"
    elif action == "BUNDLE":
        scenario_key = "BUNDLE_2FOR1"
    elif action == "DONATE":
        scenario_key = "DONATE_TODAY"
    
    if scenario_key and scenario_key in recommendation.get('scenarios', {}):
        scenario = recommendation['scenarios'][scenario_key]
        waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)
        revenue_protected = scenario.get('expected_revenue_eur', 0)
        co2_saved = scenario.get('co2_saved_kg', 0)
        
        col_out1, col_out2, col_out3 = st.columns(3)
        with col_out1:
            st.metric("Waste avoided", f"{waste_avoided:.1f} kg")
        with col_out2:
            st.metric("Revenue protected", f"€{revenue_protected:.2f}")
        with col_out3:
            st.metric("CO₂ saved", f"{co2_saved:.1f} kg")
    
    # Primary CTAs
    col_btn1, col_btn2, col_btn3 = st.columns(3)
    
    with col_btn1:
        if st.button("✅ Approve", type="primary", use_container_width=True, key="approve_btn"):
            baseline = recommendation.get('baseline_projection', {})
            scenario = recommendation.get('scenarios', {}).get(scenario_key, {}) if scenario_key else {}
            waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)
            
            from datetime import datetime
            action_log.append({
                'timestamp': datetime.now().isoformat(),
                'product_id': product_id,
                'product_name': product['name'],
                'action': 'approved',
                'recommended_action': action,
                'scenario_key': scenario_key,
                'waste_avoided_kg': max(0, waste_avoided),
                'co2_saved_kg': scenario.get('co2_saved_kg', 0),
                'revenue_eur': scenario.get('expected_revenue_eur', 0)
            })
            st.success("Action approved and logged!")
            st.rerun()
    
    with col_btn2:
        adjust_clicked = st.button("⚙️ Adjust", use_container_width=True, key="adjust_btn")
    
    with col_btn3:
        if st.button("❌ Decline", use_container_width=True, key="decline_btn"):
            from datetime import datetime
            action_log.append({
                'timestamp': datetime.now().isoformat(),
                'product_id': product_id,
                'product_name': product['name'],
                'action': 'declined',
                'recommended_action': action
            })
            st.info("Action declined and logged.")
            st.rerun()
    
    # Adjust section
    if adjust_clicked or st.session_state.get('show_adjust', False):
        st.session_state.show_adjust = True
        with st.expander("Adjust Action", expanded=True):
            new_action = st.selectbox(
                "Select action",
                ["DISCOUNT_TODAY_10", "DISCOUNT_TOMORROW_20", "BUNDLE_2FOR1", "DONATE_TODAY"],
                format_func=lambda x: x.replace("_", " ").title(),
                key="adjust_select"
            )
            
            if st.button("Save Adjustment", key="save_adjust"):
                scenario = recommendation.get('scenarios', {}).get(new_action, {})
                baseline = recommendation.get('baseline_projection', {})
                waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)
                
                from datetime import datetime
                action_log.append({
                    'timestamp': datetime.now().isoformat(),
                    'product_id': product_id,
                    'product_name': product['name'],
                    'action': 'adjusted',
                    'original_action': action,
                    'adjusted_action': new_action,
                    'scenario_key': new_action,
                    'waste_avoided_kg': max(0, waste_avoided),
                    'co2_saved_kg': scenario.get('co2_saved_kg', 0),
                    'revenue_eur': scenario.get('expected_revenue_eur', 0)
                })
                st.session_state.show_adjust = False
                st.success("Action adjusted and logged!")
                st.rerun()

def driver_bar_list(drivers):
    """Render top drivers as simple bars."""
    for driver in drivers:
        st.write(f"**{driver['label']}**")
        st.progress(driver['weight'])
        st.caption(f"{driver['weight']*100:.1f}%")

def baseline_risk_box(baseline):
    """Render baseline 'No action' risk box."""
    st.markdown("#### No action baseline")
    st.warning(f"""
    **Waste probability:** {baseline.get('waste_probability_pct', 0):.1f}%  
    **Expected waste:** {baseline.get('expected_waste_kg', 0):.2f} kg  
    **Expected revenue loss:** €{baseline.get('expected_revenue_loss_eur', 0):.2f}
    """)

def scenario_simulator(recommendation):
    """Render what-if scenario simulator."""
    st.markdown("### What-If Simulator")
    
    scenario_options = {
        "Discount Today": "DISCOUNT_TODAY_10",
        "Discount Tomorrow": "DISCOUNT_TOMORROW_20",
        "Bundle": "BUNDLE_2FOR1",
        "Donate": "DONATE_TODAY",
        "No action": "NO_ACTION"
    }
    
    # Scenario pills (buttons)
    selected_scenario_key = "NO_ACTION"
    cols_scenario = st.columns(5)
    for idx, (label, key) in enumerate(scenario_options.items()):
        with cols_scenario[idx]:
            if st.button(label, key=f"scenario_{key}", use_container_width=True):
                selected_scenario_key = key
                st.session_state.selected_scenario = key
    
    # Use selected scenario or default
    if 'selected_scenario' in st.session_state:
        selected_scenario_key = st.session_state.selected_scenario
    
    # Show selected scenario
    selected_scenario = recommendation.get('scenarios', {}).get(selected_scenario_key, {})
    
    if selected_scenario:
        # KPI strip
        col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
        with col_kpi1:
            st.metric("Sell-through", f"{selected_scenario.get('expected_sell_through_pct', 0):.1f}%")
        with col_kpi2:
            st.metric("Waste", f"{selected_scenario.get('expected_waste_kg', 0):.2f} kg")
        with col_kpi3:
            st.metric("Revenue", f"€{selected_scenario.get('expected_revenue_eur', 0):.2f}")
        with col_kpi4:
            st.metric("CO₂ saved", f"{selected_scenario.get('co2_saved_kg', 0):.2f} kg")
        
        # Comparison chart
        st.plotly_chart(
            create_scenario_comparison_chart(recommendation.get('scenarios', {})),
            use_container_width=True,
            config={'displayModeBar': False}
        )
