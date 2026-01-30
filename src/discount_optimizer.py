"""
Discount optimization: search over candidate discounts and pick best tradeoff.
Makes the system AI-like and explainable (top factors, runner-up, confidence).
"""

def _get_baseline(rec):
    return rec.get("baseline_projection", {}) or {}


def _get_scenario(rec, key):
    return (rec.get("scenarios") or {}).get(key, {})


def estimate_outcome_at_discount(product, rec, discount_pct):
    """
    Estimate sell_through (%), waste_kg, revenue_eur, co2_saved for a given discount %.
    Uses NO_ACTION (0%), DISCOUNT_TODAY_10 (10%), DISCOUNT_TOMORROW_20 (20%) and interpolates/extrapolates.
    """
    baseline = _get_baseline(rec)
    no_action = _get_scenario(rec, "NO_ACTION")
    d10 = _get_scenario(rec, "DISCOUNT_TODAY_10")
    d20 = _get_scenario(rec, "DISCOUNT_TOMORROW_20")
    baseline_waste = float(baseline.get("expected_waste_kg", 0) or 0)
    baseline_revenue_loss = float(baseline.get("expected_revenue_loss_eur", 0) or 0)
    stock = float(product.get("stock_on_hand", 0) or 0)
    price = float(product.get("unit_price_eur", 0) or 0)
    hist_lift = float(product.get("historical_discount_lift_pct", 15) or 15)
    days = int(product.get("days_to_expiry", 0)) if product.get("days_to_expiry") is not None else 0
    risk = float(product.get("waste_risk_score", 50) or 50) / 100.0

    def lerp(x, x0, y0, x1, y1):
        if x1 == x0:
            return float(y0)
        result = y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return float(result.real) if hasattr(result, 'real') else float(result)

    # Anchor points: 0%, 10%, 20% (ensure real floats)
    st0 = float(no_action.get("expected_sell_through_pct", 5.0) or 5.0)
    w0 = float(no_action.get("expected_waste_kg", baseline_waste) or baseline_waste)
    r0 = float(no_action.get("expected_revenue_eur", 0) or 0)
    st10 = float(d10.get("expected_sell_through_pct", 8.0) or 8.0)
    w10 = float(d10.get("expected_waste_kg", baseline_waste * 0.97) or baseline_waste * 0.97)
    r10 = float(d10.get("expected_revenue_eur", 0) or 0)
    st20 = float(d20.get("expected_sell_through_pct", 9.0) or 9.0)
    w20 = float(d20.get("expected_waste_kg", baseline_waste * 0.96) or baseline_waste * 0.96)
    r20 = float(d20.get("expected_revenue_eur", 0) or 0)

    discount_pct = max(0, min(70, int(discount_pct)))
    if discount_pct <= 0:
        sell_through = st0
        waste_kg = w0
        revenue_eur = r0
        co2_saved = 0.0
    elif discount_pct <= 10:
        sell_through = lerp(discount_pct, 0, st0, 10, st10)
        waste_kg = lerp(discount_pct, 0, w0, 10, w10)
        revenue_eur = lerp(discount_pct, 0, r0, 10, r10)
        co2_saved = (baseline_waste - waste_kg) * 0.02  # rough CO2 per kg
    elif discount_pct <= 20:
        sell_through = lerp(discount_pct, 10, st10, 20, st20)
        waste_kg = lerp(discount_pct, 10, w10, 20, w20)
        revenue_eur = lerp(discount_pct, 10, r10, 20, r20)
        co2_saved = (baseline_waste - waste_kg) * 0.02
    else:
        # Extrapolate 20 -> 60: diminishing returns
        t = (discount_pct - 20) / 40.0  # 0 at 20%, 1 at 60%
        t = max(0.0, min(1.0, float(t)))  # Clamp to [0, 1] to avoid complex numbers
        max_st = min(25.0, st20 + hist_lift * 0.3)
        sell_through = st20 + (max_st - st20) * (1.0 - (1.0 - t) ** 0.7)
        sell_through = max(0.0, min(100.0, float(sell_through)))  # Ensure real and bounded
        waste_kg = max(0, w20 - (w20 - baseline_waste * 0.5) * t)
        waste_kg = max(0.0, float(waste_kg))
        revenue_eur = r20 * (1 - (discount_pct - 20) / 100.0) if r20 else price * stock * (sell_through / 100) * (1 - discount_pct / 100)
        revenue_eur = max(0.0, float(revenue_eur))
        co2_saved = (baseline_waste - waste_kg) * 0.02
        co2_saved = max(0.0, float(co2_saved))

    waste_avoided = max(0, baseline_waste - waste_kg)
    # Ensure all values are real floats (not complex)
    sell_through = float(sell_through.real) if hasattr(sell_through, 'real') else float(sell_through)
    waste_kg = float(waste_kg.real) if hasattr(waste_kg, 'real') else float(waste_kg)
    revenue_eur = float(revenue_eur.real) if hasattr(revenue_eur, 'real') else float(revenue_eur)
    co2_saved = float(co2_saved.real) if hasattr(co2_saved, 'real') else float(co2_saved)
    waste_avoided = float(waste_avoided.real) if hasattr(waste_avoided, 'real') else float(waste_avoided)
    return {
        "sell_through_pct": round(sell_through, 1),
        "expected_waste_kg": round(waste_kg, 2),
        "expected_revenue_eur": round(revenue_eur, 2),
        "co2_saved_kg": round(co2_saved, 2),
        "waste_avoided_kg": round(waste_avoided, 2),
    }


CANDIDATE_DISCOUNTS = [0, 10, 20, 30, 40, 50, 60]


def optimize_discount(product, rec):
    """
    Search over [0, 10, 20, 30, 40, 50, 60] and pick discount with best weighted score.
    score = 0.55 * waste_avoided_norm + 0.35 * revenue_protected_norm + 0.10 * feasibility_norm
    Returns: optimal_pct, confidence (HIGH/MED/LOW), why_bullets, runner_up_pct, runner_up_reason, alternative_action.
    """
    baseline = _get_baseline(rec)
    baseline_waste = baseline.get("expected_waste_kg", 1)
    baseline_revenue_loss = baseline.get("expected_revenue_loss_eur", 1)
    days = int(product.get("days_to_expiry", 7)) if product.get("days_to_expiry") is not None else 7
    risk = float(product.get("waste_risk_score", 50) or 50)
    bundle_eligible = product.get("bundle_eligible") in (True, "True", "true", 1)
    donation_eligible = product.get("donation_eligible") in (True, "True", "true", 1)
    is_exp = days <= 0

    if is_exp:
        return {
            "optimal_pct": None,
            "recommended_action": "DONATE",
            "confidence": "HIGH",
            "why_bullets": ["Product is past expiry; only donate or no action is valid."],
            "runner_up_pct": None,
            "runner_up_reason": None,
            "alternative_action": None,
        }

    scores = []
    for d in CANDIDATE_DISCOUNTS:
        out = estimate_outcome_at_discount(product, rec, d)
        waste_avoided = out["waste_avoided_kg"]
        revenue = out["expected_revenue_eur"]
        waste_norm = min(1.0, waste_avoided / baseline_waste) if baseline_waste else 0
        revenue_norm = min(1.0, revenue / baseline_revenue_loss) if baseline_revenue_loss else 0
        feasibility = 1.0 - (d / 70) * 0.3  # slightly penalize very high discount
        score = 0.55 * waste_norm + 0.35 * revenue_norm + 0.10 * feasibility
        scores.append((d, score, waste_avoided, revenue))

    if not scores:
        return {
            "optimal_pct": 20,
            "recommended_action": "DISCOUNT",
            "confidence": "LOW",
            "why_bullets": ["Insufficient data for optimization."],
            "runner_up_pct": 10,
            "runner_up_reason": "Second-best score.",
            "alternative_action": None,
        }

    scores.sort(key=lambda x: -x[1])
    best_d, best_score, best_wa, best_rev = scores[0]
    runner_d = best_d
    runner_score = best_score
    if len(scores) > 1:
        runner_d, runner_score, _, _ = scores[1]
    gap = best_score - runner_score
    if gap > 0.15:
        confidence = "HIGH"
    elif gap > 0.07:
        confidence = "MEDIUM"
    else:
        confidence = "LOW"

    why_bullets = []
    if risk >= 80:
        why_bullets.append(f"High risk ({int(risk)}%) + urgency → discount improves sell-through.")
    if days <= 2:
        why_bullets.append(f"Only {days} day(s) left — earlier action prevents waste.")
    if best_d >= 40:
        why_bullets.append(f"Deep discount ({best_d}%) needed to move stock; consider bundle to protect margin.")
    else:
        why_bullets.append(f"Moderate discount ({best_d}%) balances waste reduction and revenue.")
    if not why_bullets:
        why_bullets.append(f"Best tradeoff at {best_d}%: waste avoided vs revenue protected.")

    runner_up_reason = None
    if runner_d != best_d:
        runner_up_reason = f"{runner_d}% scored slightly lower (gap {gap:.2f})."

    alternative_action = None
    if best_d > 50 and bundle_eligible:
        alternative_action = "Consider bundle 2-for-1 to protect margin."
    elif days <= 1 and donation_eligible:
        alternative_action = "Consider donate to maximize CO₂ savings."
    elif bundle_eligible and 40 <= risk < 70:
        alternative_action = "Bundle can move volume without a deep price cut."

    return {
        "optimal_pct": best_d,
        "recommended_action": "DISCOUNT",
        "confidence": confidence,
        "why_bullets": why_bullets[:3],
        "runner_up_pct": runner_d,
        "runner_up_reason": runner_up_reason,
        "alternative_action": alternative_action,
        "best_score": best_score,
        "runner_score": runner_score,
    }


def get_suggested_action_and_discount(product, rec):
    """
    Return (action, discount_pct) for display. Use optimizer for DISCOUNT suggestion;
    for expired -> Donate/Expired; rec can suggest BUNDLE/DONATE and we show that when appropriate.
    """
    days = int(product.get("days_to_expiry", 7)) if product.get("days_to_expiry") is not None else 7
    if days <= 0:
        action = rec.get("recommended_action", "DONATE")
        return (action if action in ("DONATE",) else "EXPIRED", None)
    # When rec explicitly recommends BUNDLE or DONATE, show that; else use optimizer discount
    rec_action = rec.get("recommended_action", "NO_ACTION")
    if rec_action == "BUNDLE":
        return ("BUNDLE", None)
    if rec_action == "DONATE":
        return ("DONATE", None)
    opt = optimize_discount(product, rec)
    if opt.get("recommended_action") == "DISCOUNT" and opt.get("optimal_pct") is not None:
        return ("DISCOUNT", opt["optimal_pct"])
    return (rec_action, rec.get("recommended_discount_pct"))
