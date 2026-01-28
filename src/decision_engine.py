"""
NovaLink Decision Intelligence Engine
Hybrid AI-supported decision scoring system with full explainability.
"""

from typing import Dict, List, Tuple

# Simple variance calculation (no numpy dependency)
def calculate_variance(values):
    """Calculate variance of a list of values."""
    if not values or len(values) < 2:
        return 0.0
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    return variance

# Category-specific weight configurations (tunable)
CATEGORY_WEIGHTS = {
    'Seafood': {
        'waste_prevention': 0.40,  # High perishability
        'revenue_preservation': 0.25,
        'sustainability': 0.20,
        'operational_feasibility': 0.15
    },
    'Dairy': {
        'waste_prevention': 0.35,
        'revenue_preservation': 0.30,
        'sustainability': 0.20,
        'operational_feasibility': 0.15
    },
    'Meat': {
        'waste_prevention': 0.35,
        'revenue_preservation': 0.30,
        'sustainability': 0.20,
        'operational_feasibility': 0.15
    },
    'Bakery': {
        'waste_prevention': 0.30,
        'revenue_preservation': 0.35,
        'sustainability': 0.20,
        'operational_feasibility': 0.15
    },
    'Ready-to-eat': {
        'waste_prevention': 0.40,
        'revenue_preservation': 0.25,
        'sustainability': 0.20,
        'operational_feasibility': 0.15
    },
    'default': {
        'waste_prevention': 0.30,
        'revenue_preservation': 0.30,
        'sustainability': 0.20,
        'operational_feasibility': 0.20
    }
}

def compute_waste_prevention_score(product, scenario, baseline) -> float:
    """
    Compute waste prevention score (0-100).
    Higher score = more waste avoided.
    """
    waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)
    baseline_waste = baseline.get('expected_waste_kg', 0)
    
    if baseline_waste == 0:
        return 100.0  # No waste risk = perfect score
    
    # Normalize: 0-100 scale
    # If we avoid all waste, score = 100
    # If we avoid none, score = 0
    prevention_pct = (waste_avoided / baseline_waste) * 100
    
    # Boost score for perishable categories
    category = product.get('category', '')
    perishability_boost = 1.0
    if category in ['Seafood', 'Ready-to-eat']:
        perishability_boost = 1.1  # 10% boost
    elif category in ['Dairy', 'Meat']:
        perishability_boost = 1.05  # 5% boost
    
    score = min(100.0, prevention_pct * perishability_boost)
    return max(0.0, score)

def compute_revenue_preservation_score(product, scenario, baseline, action_key=None) -> float:
    """
    Compute revenue preservation score (0-100).
    Higher score = more revenue preserved.
    Penalizes aggressive discounts.
    """
    scenario_revenue = scenario.get('expected_revenue_eur', 0)
    baseline_revenue_loss = baseline.get('expected_revenue_loss_eur', 0)
    baseline_revenue = scenario.get('expected_revenue_eur', 0) + baseline_revenue_loss
    
    # Zero revenue scenarios (donate) get 0
    if scenario_revenue == 0:
        return 0.0
    
    if baseline_revenue == 0:
        return 50.0  # Neutral if no baseline revenue
    
    # Revenue preservation percentage
    preservation_pct = (scenario_revenue / baseline_revenue) * 100
    
    # Penalize deep discounts (20% gets more penalty than 10%)
    discount_penalty = 1.0
    if action_key == 'DISCOUNT_TOMORROW_20':
        discount_penalty = 0.95  # 5% penalty
    elif action_key == 'DISCOUNT_TODAY_10':
        discount_penalty = 0.98  # 2% penalty
    
    # Penalize bundle (reduces per-unit revenue)
    if action_key == 'BUNDLE_2FOR1':
        discount_penalty = 0.85  # 15% penalty
    
    score = preservation_pct * discount_penalty
    return max(0.0, min(100.0, score))

def compute_sustainability_score(product, scenario, baseline) -> float:
    """
    Compute sustainability score (0-100).
    Higher score = more CO₂ saved.
    Bonus for donation.
    """
    co2_saved = scenario.get('co2_saved_kg', 0)
    baseline_co2 = baseline.get('expected_waste_kg', 0)  # Waste kg ≈ CO₂ kg
    
    if baseline_co2 == 0:
        return 100.0
    
    # Normalize CO₂ savings
    co2_savings_pct = (co2_saved / baseline_co2) * 100
    
    # Donation bonus: 20% boost
    donation_bonus = 1.0
    if scenario.get('expected_revenue_eur', 0) == 0 and product.get('donation_eligible', False):
        donation_bonus = 1.2
    
    score = min(100.0, co2_savings_pct * donation_bonus)
    return max(0.0, score)

def compute_operational_feasibility_score(product, scenario_key) -> float:
    """
    Compute operational feasibility score (0-100).
    Higher score = easier to execute.
    """
    days_to_expiry = product.get('days_to_expiry', 0)
    stock = product.get('stock_on_hand', 0)
    
    score = 100.0
    
    # Time urgency penalty
    if days_to_expiry <= 0:
        score -= 30  # Expired = harder
    elif days_to_expiry <= 1:
        score -= 20  # Very urgent
    elif days_to_expiry <= 2:
        score -= 10  # Urgent
    
    # Stock complexity penalty
    if stock > 40:
        score -= 10  # High stock = more handling
    elif stock > 25:
        score -= 5
    
    # Action-specific feasibility
    if scenario_key == 'DONATE_TODAY':
        if not product.get('donation_eligible', False):
            score -= 50  # Not eligible = not feasible
        else:
            score += 10  # Donation is operationally simple
    
    if scenario_key == 'BUNDLE_2FOR1':
        if not product.get('bundle_eligible', False):
            score -= 50  # Not eligible = not feasible
        else:
            score += 5  # Bundle requires some setup
    
    if scenario_key == 'DISCOUNT_TODAY_10':
        score -= 5  # Immediate action required
    
    if scenario_key == 'DISCOUNT_TOMORROW_20':
        score += 5  # More planning time = easier
    
    return max(0.0, min(100.0, score))

def compute_confidence_score(action_scores: Dict[str, float]) -> Tuple[str, float]:
    """
    Compute confidence level based on score separation.
    HIGH = strong separation, LOW = flat scores.
    """
    if not action_scores:
        return "LOW", 0.0
    
    scores = list(action_scores.values())
    sorted_scores = sorted(scores, reverse=True)
    
    if len(sorted_scores) < 2:
        return "LOW", 0.0
    
    top_score = sorted_scores[0]
    second_score = sorted_scores[1]
    score_separation = top_score - second_score
    
    # Compute variance as confidence metric
    score_variance = calculate_variance(scores)
    
    # High confidence: large separation (>15 points) and low variance
    if score_separation > 15 and score_variance > 100:
        confidence_level = "HIGH"
        confidence_value = min(100.0, score_separation * 2)
    
    # Medium confidence: moderate separation (5-15 points)
    elif score_separation > 5:
        confidence_level = "MEDIUM"
        confidence_value = min(80.0, 50 + score_separation * 2)
    
    # Low confidence: small separation (<5 points) or high variance
    else:
        confidence_level = "LOW"
        confidence_value = max(20.0, score_separation * 4)
    
    return confidence_level, confidence_value

def score_all_actions(product, scenarios, baseline, category) -> Dict:
    """
    Score all possible actions for a product.
    Returns ranked actions with full score breakdowns.
    """
    action_scores = {}
    score_breakdowns = {}
    
    # Get category weights
    weights = CATEGORY_WEIGHTS.get(category, CATEGORY_WEIGHTS['default'])
    
    # Score each action
    days = product.get('days_to_expiry', 0)
    risk = product.get('waste_risk_score', 0)
    
    for action_key, scenario in scenarios.items():
        if action_key == 'NO_ACTION':
            # NO_ACTION scoring: penalize for high risk and urgency
            waste_score = 0.0
            # Revenue score: neutral only if low risk, penalize for high risk
            if risk > 70 or days <= 2:
                revenue_score = 20.0  # Penalized for high-risk no-action
            else:
                revenue_score = 50.0  # Neutral for low-risk
            sustainability_score = 0.0
            # Feasibility: high only if low risk, penalize for urgent situations
            if days <= 1 or risk > 80:
                feasibility_score = 40.0  # Penalized - doing nothing is risky
            else:
                feasibility_score = 100.0  # Easiest (do nothing)
        else:
            waste_score = compute_waste_prevention_score(product, scenario, baseline)
            revenue_score = compute_revenue_preservation_score(product, scenario, baseline, action_key)
            sustainability_score = compute_sustainability_score(product, scenario, baseline)
            feasibility_score = compute_operational_feasibility_score(product, action_key)
        
        # Compute final score
        final_score = (
            weights['waste_prevention'] * waste_score +
            weights['revenue_preservation'] * revenue_score +
            weights['sustainability'] * sustainability_score +
            weights['operational_feasibility'] * feasibility_score
        )
        
        action_scores[action_key] = final_score
        score_breakdowns[action_key] = {
            'waste_prevention': waste_score,
            'revenue_preservation': revenue_score,
            'sustainability': sustainability_score,
            'operational_feasibility': feasibility_score,
            'final_score': final_score
        }
    
    # Rank actions
    ranked_actions = sorted(action_scores.items(), key=lambda x: x[1], reverse=True)
    
    # Get top action and runner-ups
    top_action_key = ranked_actions[0][0]
    runner_ups = [ranked_actions[1][0], ranked_actions[2][0]] if len(ranked_actions) > 2 else []
    
    # Compute confidence
    confidence_level, confidence_value = compute_confidence_score(action_scores)
    
    return {
        'top_action': top_action_key,
        'top_score': action_scores[top_action_key],
        'runner_ups': runner_ups,
        'action_scores': action_scores,
        'score_breakdowns': score_breakdowns,
        'confidence_level': confidence_level,
        'confidence_value': confidence_value,
        'ranked_actions': ranked_actions
    }

def generate_explanation(product, scoring_result, scenarios, baseline) -> Dict:
    """
    Generate explainable insights from scoring results.
    """
    top_action = scoring_result['top_action']
    top_breakdown = scoring_result['score_breakdowns'][top_action]
    runner_ups = scoring_result['runner_ups']
    
    # One-line explanation
    days = product.get('days_to_expiry', 0)
    category = product.get('category', '')
    
    if top_action == 'DONATE_TODAY':
        explanation = f"This action maximizes waste reduction and CO₂ savings while providing social impact. Recommended due to {days} day(s) remaining and high waste risk."
    elif top_action == 'DISCOUNT_TODAY_10':
        explanation = f"This action optimizes waste reduction while preserving revenue. Immediate discount accelerates sell-through before expiry."
    elif top_action == 'DISCOUNT_TOMORROW_20':
        explanation = f"This action balances waste reduction with operational planning. Deeper discount starting tomorrow addresses high risk with execution flexibility."
    elif top_action == 'BUNDLE_2FOR1':
        explanation = f"This action increases volume while maintaining customer value perception. Bundle promotion addresses moderate risk without deep discounting."
    else:
        explanation = f"Current conditions suggest monitoring rather than intervention. Low risk and stable position indicate no immediate action needed."
    
    # Trade-off explanation
    tradeoffs = []
    for runner_up in runner_ups[:2]:
        runner_score = scoring_result['action_scores'][runner_up]
        score_diff = scoring_result['top_score'] - runner_score
        
        if runner_up == 'DONATE_TODAY':
            tradeoffs.append(f"Donation scored {score_diff:.1f} points lower but would maximize sustainability and social impact at the cost of all revenue.")
        elif runner_up == 'DISCOUNT_TODAY_10':
            tradeoffs.append(f"10% discount today scored {score_diff:.1f} points lower but would provide faster execution with slightly less waste reduction.")
        elif runner_up == 'DISCOUNT_TOMORROW_20':
            tradeoffs.append(f"20% discount tomorrow scored {score_diff:.1f} points lower, offering more planning time but higher waste risk.")
        elif runner_up == 'BUNDLE_2FOR1':
            tradeoffs.append(f"Bundle promotion scored {score_diff:.1f} points lower, increasing volume but reducing per-unit revenue.")
    
    # Driver extraction (from score contributions)
    drivers = []
    
    # Days to expiry driver
    days_weight = 0.30 if days <= 2 else (0.20 if days <= 5 else 0.10)
    drivers.append({
        'label': 'Days to Expiry',
        'value': days,
        'weight': days_weight,
        'contribution': top_breakdown['waste_prevention'] * days_weight * 0.3
    })
    
    # Stock level driver
    stock = product.get('stock_on_hand', 0)
    stock_weight = 0.25 if stock > 25 else 0.15
    drivers.append({
        'label': 'Stock Level',
        'value': stock,
        'weight': stock_weight,
        'contribution': top_breakdown['waste_prevention'] * stock_weight * 0.3
    })
    
    # Sales velocity driver
    velocity = product.get('sales_velocity_change_pct', 0)
    velocity_weight = 0.25 if velocity < -15 else 0.10
    drivers.append({
        'label': 'Sales Velocity Change',
        'value': velocity,
        'weight': velocity_weight,
        'contribution': top_breakdown['revenue_preservation'] * velocity_weight * 0.3
    })
    
    # Waste risk driver
    risk = product.get('waste_risk_score', 0)
    risk_weight = 0.30 if risk > 75 else 0.20
    drivers.append({
        'label': 'Waste Risk Score',
        'value': risk,
        'weight': risk_weight,
        'contribution': top_breakdown['waste_prevention'] * risk_weight * 0.3
    })
    
    # Historical discount lift driver
    hist_lift = product.get('historical_discount_lift_pct', 0)
    drivers.append({
        'label': 'Historical Discount Lift',
        'value': hist_lift,
        'weight': 0.10,
        'contribution': top_breakdown['revenue_preservation'] * 0.1 * 0.3
    })
    
    # Normalize driver weights
    total_weight = sum(d['weight'] for d in drivers)
    for driver in drivers:
        driver['weight'] = driver['weight'] / total_weight
    
    return {
        'why_summary': explanation,
        'drivers': drivers,
        'tradeoff_summary': tradeoffs,
        'score_breakdown': top_breakdown
    }

def map_action_key_to_recommendation(action_key: str) -> Tuple[str, int]:
    """
    Map internal action key to recommendation format.
    """
    if action_key == 'DISCOUNT_TODAY_10':
        return 'DISCOUNT', 10
    elif action_key == 'DISCOUNT_TOMORROW_20':
        return 'DISCOUNT', 20
    elif action_key == 'BUNDLE_2FOR1':
        return 'BUNDLE', None
    elif action_key == 'DONATE_TODAY':
        return 'DONATE', None
    else:
        return 'NO_ACTION', None
