"""
Business logic for recommendations and scenario calculations.

Waste & revenue (single source of truth):
- waste_avoided_kg = baseline.expected_waste_kg - scenario.expected_waste_kg (per approved/adjusted log).
- Saved revenue = scenario.expected_revenue_eur (revenue from the action taken).
- aggregate_impact() sums over action_log entries with action in ('approved', 'adjusted') and
  recomputes from recommendations so totals are consistent.

Expiry rule:
- is_expired(days_to_expiry) is True when days_to_expiry <= 0.
- get_allowed_scenario_keys(days) returns only DONATE_TODAY and NO_ACTION when expired;
  otherwise all action scenarios. Post-expiry: no Discount or Bundle in UI.
"""

import pandas as pd
from datetime import datetime, timedelta

def is_expired(days_to_expiry):
    """True if product is at or past expiry (no discount/bundle allowed)."""
    return days_to_expiry is not None and int(days_to_expiry) <= 0


def get_allowed_scenario_keys(days_to_expiry):
    """Return list of scenario keys allowed for this product. Post-expiry: only Donate or No action."""
    if is_expired(days_to_expiry):
        return ["DONATE_TODAY", "NO_ACTION"]
    return ["DISCOUNT_TODAY_10", "DISCOUNT_TOMORROW_20", "BUNDLE_2FOR1", "DONATE_TODAY", "NO_ACTION"]


def calculate_time_sensitivity(days_to_expiry):
    """Calculate time sensitivity level."""
    if days_to_expiry <= 1:
        return "CRITICAL"
    elif days_to_expiry <= 3:
        return "HIGH"
    elif days_to_expiry <= 7:
        return "MEDIUM"
    else:
        return "LOW"

def get_action_badge_class(action):
    """Get CSS class for action badge."""
    if action == "DISCOUNT":
        return "badge-discount"
    elif action == "BUNDLE":
        return "badge-bundle"
    elif action in ("DONATE", "EXPIRED"):
        return "badge-donate"  # Expired: only Donate allowed, same style
    return ""

def get_confidence_badge_class(confidence):
    """Get CSS class for confidence badge."""
    if confidence == "HIGH":
        return "badge-high"
    elif confidence == "MEDIUM":
        return "badge-medium"
    else:
        return "badge-low"

def calculate_meals_saved(waste_kg):
    """Estimate meals saved from waste avoided (assumption: 0.5kg per meal)."""
    return int(waste_kg / 0.5)

def aggregate_impact(products, recommendations, action_log=None):
    """Aggregate impact metrics from action log. Counts both 'approved' and 'adjusted' entries.
    Waste avoided = baseline waste - scenario waste (kg).
    Saved revenue = revenue from the action taken (scenario.expected_revenue_eur).
    CO2 saved = scenario.co2_saved_kg.
    """
    if action_log is None:
        action_log = []
    
    total_waste_avoided = 0
    total_co2_saved = 0
    total_revenue_recovered = 0
    total_meals_saved = 0
    
    # Include both approved and adjusted (user took an action that has impact)
    impact_actions = [log for log in action_log if log.get('action') in ('approved', 'adjusted')]
    
    for log_entry in impact_actions:
        product_id = log_entry.get('product_id')
        scenario_key = log_entry.get('scenario_key')
        if not scenario_key or scenario_key == 'NO_ACTION':
            continue
        waste_kg = log_entry.get('waste_avoided_kg')
        revenue_eur = log_entry.get('revenue_eur')
        co2_kg = log_entry.get('co2_saved_kg')
        
        if product_id in recommendations:
            rec = recommendations[product_id]
            scenario = rec.get('scenarios', {}).get(scenario_key, {})
            baseline = rec.get('baseline_projection', {})
            # Use stored values when custom discount (no scenario in rec)
            if scenario_key == 'DISCOUNT_CUSTOM' or not scenario:
                waste_kg = float(log_entry.get('waste_avoided_kg') or 0)
                revenue_eur = float(log_entry.get('revenue_eur') or 0)
                co2_kg = float(log_entry.get('co2_saved_kg') or 0)
            else:
                waste_kg = max(0, baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0))
                revenue_eur = scenario.get('expected_revenue_eur', 0)
                co2_kg = scenario.get('co2_saved_kg', 0)
        else:
            waste_kg = float(waste_kg or 0)
            revenue_eur = float(revenue_eur or 0)
            co2_kg = float(co2_kg or 0)
        
        total_waste_avoided += float(waste_kg or 0)
        total_co2_saved += float(co2_kg or 0)
        total_revenue_recovered += float(revenue_eur or 0)  # Saved revenue = revenue from action
    
    total_meals_saved = calculate_meals_saved(total_waste_avoided)
    
    return {
        'waste_avoided_kg': total_waste_avoided,
        'co2_saved_kg': total_co2_saved,
        'revenue_recovered_eur': total_revenue_recovered,
        'meals_saved': total_meals_saved
    }

def get_category_insight(products, recommendations):
    """Get top risk category insight."""
    category_risk = {}
    for _, product in products.iterrows():
        category = product['category']
        risk = product['waste_risk_score']
        if category not in category_risk:
            category_risk[category] = []
        category_risk[category].append(risk)
    
    if not category_risk:
        return "No data available"
    
    avg_risk_by_category = {cat: sum(risks) / len(risks) for cat, risks in category_risk.items()}
    top_category = max(avg_risk_by_category.items(), key=lambda x: x[1])
    return f"{top_category[0]}"

def get_velocity_insight(products):
    """Get velocity change insight."""
    declining = products[products['sales_velocity_change_pct'] < 0]
    if len(declining) > 0:
        top_category = declining.groupby('category')['sales_velocity_change_pct'].mean().idxmin()
        return f"declining velocity in {top_category}"
    return "stable sales velocity across categories"
