#!/usr/bin/env python3
"""
Generate AI-supported recommendations using scoring-based decision engine.
This replaces the rule-based system with intelligent scoring.
"""

import json
import csv
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
from decision_engine import score_all_actions, generate_explanation, map_action_key_to_recommendation

# Load products
products_data = []
with open('data/products.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        products_data.append(row)

recommendations = {}

for p in products_data:
    pid = p['product_id']
    days = int(p['days_to_expiry'])
    stock = int(p['stock_on_hand'])
    velocity_change = float(p['sales_velocity_change_pct'])
    risk = float(p['waste_risk_score'])
    price = float(p['unit_price_eur'])
    cost = float(p['unit_cost_eur'])
    co2 = float(p['co2_per_unit_kg'])
    donation_eligible = p['donation_eligible'] == 'True'
    bundle_eligible = p['bundle_eligible'] == 'True'
    hist_lift = float(p['historical_discount_lift_pct'])
    category = p['category']
    
    # Convert product to dict format
    product_dict = {
        'product_id': pid,
        'name': p['name'],
        'category': category,
        'days_to_expiry': days,
        'stock_on_hand': stock,
        'sales_velocity_change_pct': velocity_change,
        'waste_risk_score': risk,
        'unit_price_eur': price,
        'unit_cost_eur': cost,
        'co2_per_unit_kg': co2,
        'donation_eligible': donation_eligible,
        'bundle_eligible': bundle_eligible,
        'historical_discount_lift_pct': hist_lift
    }
    
    # Calculate baseline (NO_ACTION)
    avg_sales = sum([int(p[f'sales_d{i}']) for i in range(1, 8)]) / 7
    # For expired products (days=0), assume very low sell-through
    if days == 0:
        projected_sell_through = 0.05  # 5% chance of selling expired product
    elif days > 0 and stock > 0:
        projected_sell_through = min(1.0, (avg_sales * days) / stock)
    else:
        projected_sell_through = 0
    waste_kg = stock * (1 - projected_sell_through) * co2
    revenue_loss = stock * (1 - projected_sell_through) * price
    
    baseline = {
        'expected_waste_kg': round(waste_kg, 2),
        'expected_revenue_loss_eur': round(revenue_loss, 2),
        'waste_probability_pct': round(risk, 1)
    }
    
    # Generate all scenarios (same as before)
    scenarios = {}
    
    # DISCOUNT_TODAY_10
    lift1 = 1 + (hist_lift / 100) * 0.7
    st1 = min(0.95, projected_sell_through * lift1 * 1.4)
    w1 = stock * (1 - st1) * co2
    r1 = stock * st1 * price * 0.9
    m1 = stock * st1 * (price * 0.9 - cost)
    co2_1 = baseline['expected_waste_kg'] - w1
    
    scenarios['DISCOUNT_TODAY_10'] = {
        'expected_sell_through_pct': round(st1 * 100, 1),
        'expected_waste_kg': round(w1, 2),
        'expected_revenue_eur': round(r1, 2),
        'expected_margin_eur': round(m1, 2),
        'co2_saved_kg': round(max(0, co2_1), 2),
        'notes': 'Immediate 10% discount accelerates sales before expiry.'
    }
    
    # DISCOUNT_TOMORROW_20
    lift2 = 1 + (hist_lift / 100) * 0.9
    st2 = min(0.92, projected_sell_through * lift2 * 1.3)
    w2 = stock * (1 - st2) * co2
    r2 = stock * st2 * price * 0.8
    m2 = stock * st2 * (price * 0.8 - cost)
    co2_2 = baseline['expected_waste_kg'] - w2
    
    scenarios['DISCOUNT_TOMORROW_20'] = {
        'expected_sell_through_pct': round(st2 * 100, 1),
        'expected_waste_kg': round(w2, 2),
        'expected_revenue_eur': round(r2, 2),
        'expected_margin_eur': round(m2, 2),
        'co2_saved_kg': round(max(0, co2_2), 2),
        'notes': '20% discount starting tomorrow allows planning but slightly higher waste risk.'
    }
    
    # BUNDLE_2FOR1
    if bundle_eligible:
        bundle_lift = 1.6
        st3 = min(0.90, projected_sell_through * bundle_lift)
        w3 = stock * (1 - st3) * co2
        r3 = (stock * st3 / 2) * price
        m3 = (stock * st3 / 2) * price - (stock * st3) * cost
    else:
        st3 = projected_sell_through * 0.85
        w3 = stock * (1 - st3) * co2
        r3 = stock * st3 * price * 0.5
        m3 = r3 - (stock * st3) * cost
    co2_3 = baseline['expected_waste_kg'] - w3
    
    scenarios['BUNDLE_2FOR1'] = {
        'expected_sell_through_pct': round(st3 * 100, 1),
        'expected_waste_kg': round(w3, 2),
        'expected_revenue_eur': round(r3, 2),
        'expected_margin_eur': round(m3, 2),
        'co2_saved_kg': round(max(0, co2_3), 2),
        'notes': '2-for-1 bundle increases volume but reduces per-unit revenue.'
    }
    
    # DONATE_TODAY
    if donation_eligible:
        st4 = 0.96
        w4 = stock * 0.04 * co2
        r4 = 0
        m4 = -stock * cost
        co2_4 = baseline['expected_waste_kg'] - w4
    else:
        st4 = projected_sell_through * 0.5
        w4 = baseline['expected_waste_kg'] * 0.8
        r4 = 0
        m4 = -stock * cost
        co2_4 = baseline['expected_waste_kg'] - w4
    
    scenarios['DONATE_TODAY'] = {
        'expected_sell_through_pct': round(st4 * 100, 1),
        'expected_waste_kg': round(w4, 2),
        'expected_revenue_eur': round(r4, 2),
        'expected_margin_eur': round(m4, 2),
        'co2_saved_kg': round(max(0, co2_4), 2),
        'notes': 'Donation maximizes social impact and CO₂ savings but eliminates revenue.'
    }
    
    # NO_ACTION
    scenarios['NO_ACTION'] = {
        'expected_sell_through_pct': round(projected_sell_through * 100, 1),
        'expected_waste_kg': round(baseline['expected_waste_kg'], 2),
        'expected_revenue_eur': round(stock * projected_sell_through * price, 2),
        'expected_margin_eur': round(stock * projected_sell_through * (price - cost), 2),
        'co2_saved_kg': 0.0,
        'notes': 'No intervention - baseline projection based on current trends.'
    }
    
    # NEW: Score all actions using decision engine
    scoring_result = score_all_actions(product_dict, scenarios, baseline, category)
    
    # Map top action to recommendation format
    recommended_action, recommended_discount = map_action_key_to_recommendation(scoring_result['top_action'])
    
    # Generate explanation
    explanation_result = generate_explanation(product_dict, scoring_result, scenarios, baseline)
    
    # Build recommendation with AI scoring data
    recommendations[pid] = {
        'recommended_action': recommended_action,
        'recommended_discount_pct': recommended_discount,
        'confidence': scoring_result['confidence_level'],
        'confidence_value': round(scoring_result['confidence_value'], 1),
        'why_summary': explanation_result['why_summary'],
        'drivers': explanation_result['drivers'],
        'baseline_projection': baseline,
        'scenarios': scenarios,
        # NEW: AI scoring data
        'action_scores': {k: round(v, 2) for k, v in scoring_result['action_scores'].items()},
        'score_breakdowns': {
            k: {sk: round(sv, 2) for sk, sv in v.items()}
            for k, v in scoring_result['score_breakdowns'].items()
        },
        'runner_up_actions': scoring_result['runner_ups'],
        'tradeoff_summary': explanation_result['tradeoff_summary'],
        'top_score': round(scoring_result['top_score'], 2)
    }

# Save recommendations
with open('data/recommendations.json', 'w') as f:
    json.dump(recommendations, f, indent=2)

print(f"Generated {len(recommendations)} AI-supported recommendations")
print("Recommendations now include:")
print("- Multi-dimensional scoring")
print("- Ranked alternatives")
print("- Trade-off explanations")
print("- Computed confidence levels")
