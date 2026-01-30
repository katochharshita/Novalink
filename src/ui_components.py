"""
Reusable UI components for NovaLink prototype.
"""

import streamlit as st
from src.logic import get_action_badge_class, get_confidence_badge_class, calculate_time_sensitivity, is_expired, get_allowed_scenario_keys
from src.charts import create_sales_trend_chart, create_scenario_comparison_chart, create_discount_impact_chart
from src.discount_optimizer import optimize_discount, estimate_outcome_at_discount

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


def nl_kpi_card(label, value, unit=""):
    """Small enterprise KPI card using .nl-kpi."""
    st.markdown(f"""
    <div class="nl-kpi">
        <div class="nl-kpi-label">{label}</div>
        <div class="nl-kpi-value">{value}{unit}</div>
    </div>
    """, unsafe_allow_html=True)


def get_suggested_action_label(action, discount):
    """Return short label for suggested action (pill): -10%, 2-for-1, Donate, Expired."""
    if action == "EXPIRED":
        return "Expired"
    if action == "DISCOUNT" and discount:
        return f"-{int(discount)}%"
    if action == "BUNDLE":
        return "2-for-1"
    if action == "DONATE":
        return "Donate"
    return "No action"


def render_risk_ring(risk_pct):
    """Return HTML for waste risk: % + colored ring/dot."""
    if risk_pct >= 80:
        color = "#ea4335"
    elif risk_pct >= 50:
        color = "#f9ab00"
    else:
        color = "#34a853"
    return f'<span style="display:inline-flex;align-items:center;gap:0.35rem;"><span style="width:10px;height:10px;border-radius:50%;background:{color};"></span><strong>{int(risk_pct)}%</strong></span>'


def decision_drawer(recommendation, product, action_log, product_id):
    """Compact right-side Decision Drawer: headline, confidence/urgency, 1 sentence, top 3 drivers, scenario pills, KPI chips, Approve/Adjust/Decline.
    Post-expiry: only Donate or No action (no Discount/Bundle).
    """
    days = int(product.get('days_to_expiry', 0)) if product.get('days_to_expiry') is not None else 0
    expired = is_expired(days)
    action = recommendation.get('recommended_action', 'NO_ACTION')
    # When expired, recommendation may still say DISCOUNT/BUNDLE from data; we only allow Donate
    if expired and action in ("DISCOUNT", "BUNDLE"):
        action = "DONATE"
    discount = recommendation.get('recommended_discount_pct')
    confidence = recommendation.get('confidence', 'LOW')
    time_sens = calculate_time_sensitivity(max(0, days))
    
    if expired:
        headline = "Expired — Donate or no action"
    elif action == "DISCOUNT":
        headline = f"{discount}% Discount Today"
    elif action == "BUNDLE":
        headline = "Bundle 2-for-1"
    elif action == "DONATE":
        headline = "Donate Today"
    else:
        headline = "No Action"
    
    st.markdown(f"### {headline}")
    st.markdown(render_confidence_badge(confidence), unsafe_allow_html=True)
    if expired:
        st.caption("Product is past expiry. Only Donate or No action available.")
    elif time_sens in ['CRITICAL', 'HIGH']:
        st.caption("Act within 24h")
    elif time_sens == 'MEDIUM':
        st.caption("Act within 48h")
    
    st.markdown("**Why**")
    st.caption(recommendation.get('why_summary', 'N/A'))
    
    drivers = recommendation.get('drivers', [])
    top_drivers = sorted(drivers, key=lambda x: x.get('weight', 0), reverse=True)[:3]
    if top_drivers:
        st.markdown("**Top drivers**")
        for d in top_drivers:
            pct = d.get('weight', 0) * 100
            st.progress(min(1.0, d.get('weight', 0)))
            st.caption(f"{d['label']} — {pct:.0f}%")
    
    # Scenario key for recommended action (used when Approve is clicked)
    scenario_key = None
    if action == "DISCOUNT" and discount == 10:
        scenario_key = "DISCOUNT_TODAY_10"
    elif action == "DISCOUNT" and discount == 20:
        scenario_key = "DISCOUNT_TOMORROW_20"
    elif action == "BUNDLE":
        scenario_key = "BUNDLE_2FOR1"
    elif action == "DONATE" or expired:
        scenario_key = "DONATE_TODAY"
    
    baseline = recommendation.get('baseline_projection', {})
    scenario = recommendation.get('scenarios', {}).get(scenario_key, {}) if scenario_key else {}
    waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0) if scenario else 0
    revenue_protected = scenario.get('expected_revenue_eur', 0) if scenario else 0
    co2_saved = scenario.get('co2_saved_kg', 0) if scenario else 0
    
    st.markdown("**Scenario**")
    all_options = [
        ("Discount today", "DISCOUNT_TODAY_10"),
        ("Tomorrow", "DISCOUNT_TOMORROW_20"),
        ("Bundle", "BUNDLE_2FOR1"),
        ("Donate", "DONATE_TODAY"),
        ("No action", "NO_ACTION"),
    ]
    allowed_keys = get_allowed_scenario_keys(days)
    scenario_options = [(label, k) for label, k in all_options if k in allowed_keys]
    if not scenario_options:
        scenario_options = [("Donate", "DONATE_TODAY"), ("No action", "NO_ACTION")]
    labels = [l for l, _ in scenario_options]
    sel = st.radio("", labels, horizontal=True, label_visibility="collapsed", key=f"drawer_scenario_{product_id}")
    key_sel = next((k for l, k in scenario_options if l == sel), scenario_key or "NO_ACTION")
    sc = recommendation.get('scenarios', {}).get(key_sel, {})
    if sc:
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Waste avoided", f"{max(0, baseline.get('expected_waste_kg',0) - sc.get('expected_waste_kg',0)):.1f} kg")
        with c2:
            st.metric("Revenue", f"€{sc.get('expected_revenue_eur',0):.2f}")
        with c3:
            st.metric("CO₂ saved", f"{sc.get('co2_saved_kg',0):.1f} kg")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Approve", type="primary", use_container_width=True, key=f"drawer_approve_{product_id}"):
            action_log.append({
                'timestamp': __import__('datetime').datetime.now().isoformat(),
                'product_id': product_id,
                'product_name': product['name'],
                'action': 'approved',
                'recommended_action': action,
                'scenario_key': scenario_key,
                'waste_avoided_kg': max(0, waste_avoided),
                'co2_saved_kg': co2_saved,
                'revenue_eur': revenue_protected
            })
            st.success("Approved")
            st.rerun()
    with col2:
        if st.button("Adjust", use_container_width=True, key=f"drawer_adjust_{product_id}"):
            st.session_state.show_adjust = True
            st.rerun()
    with col3:
        if st.button("Decline", use_container_width=True, key=f"drawer_decline_{product_id}"):
            action_log.append({
                'timestamp': __import__('datetime').datetime.now().isoformat(),
                'product_id': product_id,
                'product_name': product['name'],
                'action': 'declined',
                'recommended_action': action
            })
            st.info("Declined")
            st.rerun()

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


def price_decision_panel(product, recommendation, action_log, product_id):
    """
    Minimal right-side Price Decision panel: headline, slider (when DISCOUNT), live outcomes,
    one chart, why bullets, alternative action, Apply / Mark as handled / Switch.
    """
    import streamlit as st
    days = int(product.get('days_to_expiry', 0)) if product.get('days_to_expiry') is not None else 0
    expired = is_expired(days)
    opt = optimize_discount(product, recommendation) if not expired else {}
    action = opt.get('recommended_action') or recommendation.get('recommended_action', 'NO_ACTION')
    if expired:
        action = 'DONATE' if recommendation.get('recommended_action') == 'DONATE' else 'EXPIRED'
    suggested_pct = opt.get('optimal_pct') or recommendation.get('recommended_discount_pct') or 20
    confidence = opt.get('confidence') or recommendation.get('confidence', 'LOW')
    time_sens = calculate_time_sensitivity(max(0, days))

    # Headline
    if action == 'DISCOUNT':
        headline = f"Suggested: -{suggested_pct}% today"
    elif action == 'BUNDLE':
        headline = "Suggested: 2-for-1 bundle"
    elif action in ('DONATE', 'EXPIRED'):
        headline = "Suggested: Donate"
    else:
        headline = "No action"
    st.markdown(f"### {headline}")
    st.markdown(render_confidence_badge(confidence), unsafe_allow_html=True)
    if not expired:
        if time_sens in ('CRITICAL', 'HIGH'):
            st.caption("Act within 24h")
        elif time_sens == 'MEDIUM':
            st.caption("Act within 48h")

    # Discount slider (only when action is DISCOUNT and not expired)
    discount_pct = suggested_pct
    if action == 'DISCOUNT' and not expired:
        discount_pct = st.slider("Discount %", 0, 70, min(suggested_pct, 70), 5, key=f"discount_slider_{product_id}")
        outcome = estimate_outcome_at_discount(product, recommendation, discount_pct)
    elif action in ('BUNDLE', 'DONATE', 'EXPIRED'):
        sk = 'BUNDLE_2FOR1' if action == 'BUNDLE' else 'DONATE_TODAY'
        scenario = recommendation.get('scenarios', {}).get(sk, {})
        baseline = recommendation.get('baseline_projection', {})
        outcome = {
            'sell_through_pct': scenario.get('expected_sell_through_pct', 0),
            'waste_avoided_kg': max(0, baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)),
            'expected_revenue_eur': scenario.get('expected_revenue_eur', 0),
            'co2_saved_kg': scenario.get('co2_saved_kg', 0),
        }
    else:
        outcome = estimate_outcome_at_discount(product, recommendation, discount_pct)

    # 4 outcome cards
    st.markdown("**Outcomes**")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Predicted sell-through", f"{outcome.get('sell_through_pct', 0):.1f}%")
    with c2:
        st.metric("Waste avoided", f"{outcome.get('waste_avoided_kg', 0):.2f} kg")
    with c3:
        st.metric("Revenue protected", f"€{outcome.get('expected_revenue_eur', 0):.2f}")
    with c4:
        st.metric("CO₂ saved", f"{outcome.get('co2_saved_kg', 0):.2f} kg")

    # One chart (only when DISCOUNT)
    if action == 'DISCOUNT' and not expired:
        discount_axis = list(range(0, 71, 5))
        sell_throughs = []
        waste_avoided_list = []
        for d in discount_axis:
            o = estimate_outcome_at_discount(product, recommendation, d)
            sell_throughs.append(o['sell_through_pct'])
            waste_avoided_list.append(o['waste_avoided_kg'])
        st.plotly_chart(
            create_discount_impact_chart(discount_axis, sell_throughs, waste_avoided_list),
            use_container_width=True,
            config={'displayModeBar': False}
        )

    # Why this (2–3 bullets)
    why_bullets = opt.get('why_bullets') or [recommendation.get('why_summary', 'N/A')]
    st.markdown("**Why this**")
    for b in (why_bullets[:3] if isinstance(why_bullets, list) else [why_bullets]):
        st.markdown(f"- {b}")

    # Alternative action
    alt = opt.get('alternative_action')
    if alt:
        st.markdown("**Alternative**")
        st.caption(alt)

    # CTAs
    st.markdown("**Actions**")
    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("Apply", type="primary", key=f"price_apply_{product_id}", use_container_width=True):
            if action == 'DISCOUNT' and not expired:
                # Log custom discount
                o = estimate_outcome_at_discount(product, recommendation, discount_pct)
                action_log.append({
                    'timestamp': __import__('datetime').datetime.now().isoformat(),
                    'product_id': product_id,
                    'product_name': product['name'],
                    'action': 'approved',
                    'scenario_key': 'DISCOUNT_CUSTOM',
                    'discount_pct': discount_pct,
                    'waste_avoided_kg': o['waste_avoided_kg'],
                    'revenue_eur': o['expected_revenue_eur'],
                    'co2_saved_kg': o['co2_saved_kg'],
                })
            else:
                sk = 'BUNDLE_2FOR1' if action == 'BUNDLE' else 'DONATE_TODAY'
                sc = recommendation.get('scenarios', {}).get(sk, {})
                bl = recommendation.get('baseline_projection', {})
                action_log.append({
                    'timestamp': __import__('datetime').datetime.now().isoformat(),
                    'product_id': product_id,
                    'product_name': product['name'],
                    'action': 'approved',
                    'scenario_key': sk,
                    'waste_avoided_kg': max(0, bl.get('expected_waste_kg', 0) - sc.get('expected_waste_kg', 0)),
                    'revenue_eur': sc.get('expected_revenue_eur', 0),
                    'co2_saved_kg': sc.get('co2_saved_kg', 0),
                })
            st.success("Applied")
            st.rerun()
    with col_b:
        if st.button("Mark as handled", key=f"price_handled_{product_id}", use_container_width=True):
            action_log.append({
                'timestamp': __import__('datetime').datetime.now().isoformat(),
                'product_id': product_id,
                'product_name': product['name'],
                'action': 'handled',
            })
            st.info("Marked as handled")
            st.rerun()

    bundle_eligible = product.get('bundle_eligible') in (True, 'True', 'true', 1)
    donation_eligible = product.get('donation_eligible') in (True, 'True', 'true', 1)
    if (action == 'DISCOUNT' or action == 'BUNDLE') and (bundle_eligible or donation_eligible):
        opt_cols = st.columns(2)
        if bundle_eligible and action != 'BUNDLE':
            with opt_cols[0]:
                if st.button("Switch to Bundle", key=f"switch_bundle_{product_id}", use_container_width=True):
                    sc = recommendation.get('scenarios', {}).get('BUNDLE_2FOR1', {})
                    bl = recommendation.get('baseline_projection', {})
                    action_log.append({
                        'timestamp': __import__('datetime').datetime.now().isoformat(),
                        'product_id': product_id,
                        'product_name': product['name'],
                        'action': 'approved',
                        'scenario_key': 'BUNDLE_2FOR1',
                        'waste_avoided_kg': max(0, bl.get('expected_waste_kg', 0) - sc.get('expected_waste_kg', 0)),
                        'revenue_eur': sc.get('expected_revenue_eur', 0),
                        'co2_saved_kg': sc.get('co2_saved_kg', 0),
                    })
                    st.success("Switched to Bundle")
                    st.rerun()
        if donation_eligible and action != 'DONATE' and not expired:
            with opt_cols[1]:
                if st.button("Switch to Donate", key=f"switch_donate_{product_id}", use_container_width=True):
                    sc = recommendation.get('scenarios', {}).get('DONATE_TODAY', {})
                    bl = recommendation.get('baseline_projection', {})
                    action_log.append({
                        'timestamp': __import__('datetime').datetime.now().isoformat(),
                        'product_id': product_id,
                        'product_name': product['name'],
                        'action': 'approved',
                        'scenario_key': 'DONATE_TODAY',
                        'waste_avoided_kg': max(0, bl.get('expected_waste_kg', 0) - sc.get('expected_waste_kg', 0)),
                        'revenue_eur': 0,
                        'co2_saved_kg': sc.get('co2_saved_kg', 0),
                    })
                    st.success("Switched to Donate")
                    st.rerun()
