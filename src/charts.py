"""
Chart generation utilities using Plotly.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

def create_sales_trend_chart(product):
    """Create sales trend chart for a product."""
    days = ['D-7', 'D-6', 'D-5', 'D-4', 'D-3', 'D-2', 'D-1']
    sales = [
        product['sales_d1'],
        product['sales_d2'],
        product['sales_d3'],
        product['sales_d4'],
        product['sales_d5'],
        product['sales_d6'],
        product['sales_d7']
    ]
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=days,
        y=sales,
        mode='lines+markers',
        name='Sales',
        line=dict(color='#667eea', width=3),
        marker=dict(size=8)
    ))
    
    fig.update_layout(
        title="7-Day Sales Trend",
        xaxis_title="Day",
        yaxis_title="Units Sold",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white"
    )
    
    return fig

def create_driver_contribution_chart(drivers):
    """Create horizontal bar chart for driver contributions."""
    labels = [d['label'] for d in drivers]
    weights = [d['weight'] * 100 for d in drivers]  # Convert to percentage
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=weights,
        y=labels,
        orientation='h',
        marker=dict(color='#667eea'),
        text=[f"{w:.1f}%" for w in weights],
        textposition='outside'
    ))
    
    fig.update_layout(
        title="Recommendation Drivers",
        xaxis_title="Weight (%)",
        yaxis_title="",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white",
        xaxis=dict(range=[0, max(weights) * 1.2])
    )
    
    return fig

def create_scenario_comparison_chart(scenarios):
    """Create comparison chart for scenarios (waste vs revenue)."""
    scenario_names = []
    waste_values = []
    revenue_values = []
    
    scenario_labels = {
        'DISCOUNT_TODAY_10': 'Discount Today 10%',
        'DISCOUNT_TOMORROW_20': 'Discount Tomorrow 20%',
        'BUNDLE_2FOR1': 'Bundle 2-for-1',
        'DONATE_TODAY': 'Donate Today',
        'NO_ACTION': 'No Action'
    }
    
    for key, scenario in scenarios.items():
        scenario_names.append(scenario_labels.get(key, key))
        waste_values.append(scenario.get('expected_waste_kg', 0))
        revenue_values.append(scenario.get('expected_revenue_eur', 0))
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Waste (kg)',
        x=scenario_names,
        y=waste_values,
        marker_color='#f44336',
        yaxis='y',
        offsetgroup=1
    ))
    
    fig.add_trace(go.Bar(
        name='Revenue (€)',
        x=scenario_names,
        y=revenue_values,
        marker_color='#4caf50',
        yaxis='y2',
        offsetgroup=2
    ))
    
    fig.update_layout(
        title="Scenario Comparison: Waste vs Revenue",
        xaxis_title="Scenario",
        yaxis=dict(title="Waste (kg)", side='left'),
        yaxis2=dict(title="Revenue (€)", side='right', overlaying='y'),
        barmode='group',
        height=400,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white",
        legend=dict(x=0.7, y=1)
    )
    
    return fig

def create_waste_by_category_chart(products, recommendations, action_log=None):
    """Create chart showing waste avoided by category."""
    if action_log is None:
        action_log = []
    
    category_waste = {}
    
    for log_entry in action_log:
        if log_entry.get('action') == 'approved':
            product_id = log_entry.get('product_id')
            scenario_key = log_entry.get('scenario_key', 'NO_ACTION')
            
            product = products[products['product_id'] == product_id]
            if len(product) > 0:
                category = product.iloc[0]['category']
                
                if product_id in recommendations:
                    rec = recommendations[product_id]
                    baseline = rec.get('baseline_projection', {})
                    scenario = rec.get('scenarios', {}).get(scenario_key, {})
                    
                    waste_avoided = baseline.get('expected_waste_kg', 0) - scenario.get('expected_waste_kg', 0)
                    
                    if category not in category_waste:
                        category_waste[category] = 0
                    category_waste[category] += max(0, waste_avoided)
    
    if not category_waste:
        # Return empty chart if no data
        fig = go.Figure()
        fig.update_layout(
            title="Waste Avoided by Category",
            xaxis_title="Category",
            yaxis_title="Waste Avoided (kg)",
            height=300,
            template="plotly_white"
        )
        return fig
    
    categories = list(category_waste.keys())
    waste_values = list(category_waste.values())
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=categories,
        y=waste_values,
        marker_color='#4caf50',
        text=[f"{w:.1f} kg" for w in waste_values],
        textposition='outside'
    ))
    
    fig.update_layout(
        title="Waste Avoided by Category",
        xaxis_title="Category",
        yaxis_title="Waste Avoided (kg)",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white"
    )
    
    return fig

def create_revenue_by_category_chart(products, recommendations, action_log=None):
    """Create chart showing revenue protected by category."""
    if action_log is None:
        action_log = []
    
    category_revenue = {}
    
    for log_entry in action_log:
        if log_entry.get('action') == 'approved':
            product_id = log_entry.get('product_id')
            scenario_key = log_entry.get('scenario_key', 'NO_ACTION')
            
            product = products[products['product_id'] == product_id]
            if len(product) > 0:
                category = product.iloc[0]['category']
                
                if product_id in recommendations:
                    rec = recommendations[product_id]
                    baseline = rec.get('baseline_projection', {})
                    scenario = rec.get('scenarios', {}).get(scenario_key, {})
                    
                    revenue_protected = scenario.get('expected_revenue_eur', 0)
                    
                    if category not in category_revenue:
                        category_revenue[category] = 0
                    category_revenue[category] += max(0, revenue_protected)
    
    if not category_revenue:
        # Return empty chart if no data
        fig = go.Figure()
        fig.update_layout(
            title="Revenue Protected by Category",
            xaxis_title="Category",
            yaxis_title="Revenue Protected (€)",
            height=300,
            template="plotly_white"
        )
        return fig
    
    categories = list(category_revenue.keys())
    revenue_values = list(category_revenue.values())
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=categories,
        y=revenue_values,
        marker_color='#2196f3',
        text=[f"€{r:.2f}" for r in revenue_values],
        textposition='outside'
    ))
    
    fig.update_layout(
        title="Revenue Protected by Category",
        xaxis_title="Category",
        yaxis_title="Revenue Protected (€)",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white"
    )
    
    return fig

def create_revenue_over_time_chart(action_log, category_name=None):
    """Create chart showing revenue protected over time."""
    if not action_log:
        title = f"Revenue Protected Over Time - {category_name}" if category_name else "Revenue Protected Over Time"
        fig = go.Figure()
        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Revenue Protected (€)",
            height=300,
            template="plotly_white"
        )
        return fig
    
    # Parse timestamps and group by date
    from datetime import datetime
    from collections import defaultdict
    
    daily_revenue = defaultdict(float)
    
    for log_entry in action_log:
        if log_entry.get('action') == 'approved':
            try:
                timestamp = log_entry.get('timestamp', '')
                if timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    date_str = dt.strftime('%Y-%m-%d')
                    revenue = log_entry.get('revenue_eur', 0)
                    daily_revenue[date_str] += revenue
            except:
                # Fallback if timestamp parsing fails
                revenue = log_entry.get('revenue_eur', 0)
                daily_revenue['Unknown'] += revenue
    
    if not daily_revenue:
        title = f"Revenue Protected Over Time - {category_name}" if category_name else "Revenue Protected Over Time"
        fig = go.Figure()
        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Revenue Protected (€)",
            height=300,
            template="plotly_white"
        )
        return fig
    
    # Sort by date
    sorted_dates = sorted(daily_revenue.keys())
    cumulative_revenue = []
    total = 0
    
    for date in sorted_dates:
        total += daily_revenue[date]
        cumulative_revenue.append(total)
    
    title = f"Cumulative Revenue Protected Over Time - {category_name}" if category_name else "Cumulative Revenue Protected Over Time"
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=sorted_dates,
        y=cumulative_revenue,
        mode='lines+markers',
        name='Cumulative Revenue Protected',
        line=dict(color='#2196f3', width=3),
        marker=dict(size=8),
        fill='tozeroy'
    ))
    
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Revenue Protected (€)",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white",
        xaxis=dict(tickangle=-45)
    )
    
    return fig

def create_waste_over_time_chart(action_log, category_name=None):
    """Create chart showing waste avoided over time."""
    if not action_log:
        title = f"Waste Avoided Over Time - {category_name}" if category_name else "Waste Avoided Over Time"
        fig = go.Figure()
        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Waste Avoided (kg)",
            height=300,
            template="plotly_white"
        )
        return fig
    
    # Parse timestamps and group by date
    from datetime import datetime
    from collections import defaultdict
    
    daily_waste = defaultdict(float)
    
    for log_entry in action_log:
        if log_entry.get('action') == 'approved':
            try:
                timestamp = log_entry.get('timestamp', '')
                if timestamp:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    date_str = dt.strftime('%Y-%m-%d')
                    waste = log_entry.get('waste_avoided_kg', 0)
                    daily_waste[date_str] += waste
            except:
                # Fallback if timestamp parsing fails
                waste = log_entry.get('waste_avoided_kg', 0)
                daily_waste['Unknown'] += waste
    
    if not daily_waste:
        title = f"Waste Avoided Over Time - {category_name}" if category_name else "Waste Avoided Over Time"
        fig = go.Figure()
        fig.update_layout(
            title=title,
            xaxis_title="Date",
            yaxis_title="Waste Avoided (kg)",
            height=300,
            template="plotly_white"
        )
        return fig
    
    # Sort by date
    sorted_dates = sorted(daily_waste.keys())
    cumulative_waste = []
    total = 0
    
    for date in sorted_dates:
        total += daily_waste[date]
        cumulative_waste.append(total)
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=sorted_dates,
        y=cumulative_waste,
        mode='lines+markers',
        name='Cumulative Waste Avoided',
        line=dict(color='#4caf50', width=3),
        marker=dict(size=8),
        fill='tozeroy'
    ))
    
    title = f"Cumulative Waste Avoided Over Time - {category_name}" if category_name else "Cumulative Waste Avoided Over Time"
    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Waste Avoided (kg)",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white",
        xaxis=dict(tickangle=-45)
    )
    
    return fig


def get_waste_savings_timeseries(products, recommendations, action_log, days=30):
    """Build 30-day time series for Waste & Savings Trends (derived from action_log + sample)."""
    from datetime import datetime, timedelta
    from collections import defaultdict
    
    today = datetime.now().date()
    start = today - timedelta(days=days)
    daily_waste_avoided = defaultdict(float)
    daily_revenue_saved = defaultdict(float)
    daily_waste_amount = defaultdict(float)
    
    for log_entry in action_log or []:
        if log_entry.get('action') != 'approved':
            continue
        try:
            ts = log_entry.get('timestamp', '')
            if ts:
                dt = datetime.fromisoformat(ts.replace('Z', '+00:00'))
                d = dt.date()
                if start <= d <= today:
                    daily_waste_avoided[d.isoformat()] += log_entry.get('waste_avoided_kg', 0)
                    daily_revenue_saved[d.isoformat()] += log_entry.get('revenue_eur', 0)
        except Exception:
            pass
    
    # Baseline waste from recommendations (for days with no decisions)
    total_baseline_waste = sum(
        recommendations.get(pid, {}).get('baseline_projection', {}).get('expected_waste_kg', 0)
        for pid in products['product_id']
    )
    total_potential_saved = 0
    for pid in products['product_id']:
        rec = recommendations.get(pid, {})
        if not rec:
            continue
        baseline = rec.get('baseline_projection', {})
        action = rec.get('recommended_action', 'NO_ACTION')
        scenario_key = None
        if action == 'DISCOUNT' and rec.get('recommended_discount_pct') == 10:
            scenario_key = 'DISCOUNT_TODAY_10'
        elif action == 'DISCOUNT' and rec.get('recommended_discount_pct') == 20:
            scenario_key = 'DISCOUNT_TOMORROW_20'
        elif action == 'BUNDLE':
            scenario_key = 'BUNDLE_2FOR1'
        elif action == 'DONATE':
            scenario_key = 'DONATE_TODAY'
        if scenario_key and scenario_key in rec.get('scenarios', {}):
            s = rec['scenarios'][scenario_key]
            total_potential_saved += max(0, baseline.get('expected_waste_kg', 0) - s.get('expected_waste_kg', 0))
    
    dates = [(start + timedelta(days=i)).isoformat() for i in range(days + 1)]
    per_day_baseline = total_baseline_waste / (days + 1) if days else 0
    per_day_saved = total_potential_saved / (days + 1) if days else 0
    
    waste_avoided = []
    revenue_saved = []
    waste_amount = []
    cum_rev = 0
    for d in dates:
        waste_avoided.append(daily_waste_avoided.get(d, per_day_saved * 0.3))
        rev = daily_revenue_saved.get(d, 0)
        if rev == 0 and per_day_saved > 0:
            rev = (total_potential_saved * 0.02) / (days + 1)
        cum_rev += rev
        revenue_saved.append(cum_rev)
        waste_amount.append(max(0, per_day_baseline - daily_waste_avoided.get(d, 0)))
    
    return {
        'dates': dates,
        'waste_avoided': waste_avoided,
        'revenue_saved': revenue_saved,
        'waste_amount': waste_amount,
    }


def create_waste_savings_trends_chart(products, recommendations, action_log=None, days=30):
    """Combined chart: bars Waste Avoided, line Revenue Saved, line Waste Amount. Clean styling, hover tooltips."""
    data = get_waste_savings_timeseries(products, recommendations, action_log or [], days=days)
    dates = data['dates']
    waste_avoided = data['waste_avoided']
    revenue_saved = data['revenue_saved']
    waste_amount = data['waste_amount']
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=dates,
        y=waste_avoided,
        name='Waste Avoided',
        marker_color='#f9ab00',
        opacity=0.9,
        hovertemplate='%{x}<br>Waste avoided: %{y:.2f} kg<extra></extra>'
    ))
    fig.add_trace(go.Scatter(
        x=dates,
        y=revenue_saved,
        name='Revenue Saved',
        mode='lines+markers',
        line=dict(color='#34a853', width=2.5),
        marker=dict(size=6),
        yaxis='y2',
        hovertemplate='%{x}<br>Revenue saved: €%{y:,.0f}<extra></extra>'
    ))
    fig.add_trace(go.Scatter(
        x=dates,
        y=waste_amount,
        name='Waste Amount',
        mode='lines',
        line=dict(color='#ea4335', width=1.5, dash='dot'),
        yaxis='y',
        hovertemplate='%{x}<br>Waste amount: %{y:.2f} kg<extra></extra>'
    ))
    
    fig.update_layout(
        title='Waste & Savings Trends',
        template='plotly_white',
        height=380,
        margin=dict(l=50, r=50, t=50, b=50),
        legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1),
        xaxis=dict(title='', tickangle=-45),
        yaxis=dict(title='kg', side='left'),
        yaxis2=dict(title='€', side='right', overlaying='y', showgrid=False),
        hovermode='x unified'
    )
    return fig


def create_waste_breakdown_donut_chart(category_values_eur, title='Waste Breakdown'):
    """Donut chart by category with total in center. category_values_eur: { 'Dairy': 10275, 'Meat': 6645 }."""
    if not category_values_eur:
        fig = go.Figure()
        fig.update_layout(title=title, height=320, template='plotly_white')
        return fig
    
    labels = list(category_values_eur.keys())
    values = list(category_values_eur.values())
    total = sum(values)
    colors = ['#34a853', '#1a73e8', '#f9ab00', '#ea4335', '#9334e6'][:len(labels)]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.6,
        marker=dict(colors=colors),
        textinfo='label+percent',
        hovertemplate='%{label}<br>€%{value:,.0f} (%{percent})<extra></extra>'
    )])
    fig.update_layout(
        title=title,
        height=320,
        margin=dict(l=20, r=20, t=40, b=20),
        template='plotly_white',
        showlegend=True,
        legend=dict(orientation='h', yanchor='top', y=-0.05),
        annotations=[dict(text=f'€{total:,.0f}', x=0.5, y=0.5, font_size=16, showarrow=False)]
    )
    return fig


def create_waste_breakdown_horizontal_chart(category_values_eur, title='Waste Breakdown'):
    """Horizontal bar chart by category (€ saved or kg avoided)."""
    if not category_values_eur:
        fig = go.Figure()
        fig.update_layout(title=title, height=280, template='plotly_white')
        return fig
    
    categories = list(category_values_eur.keys())
    values = list(category_values_eur.values())
    total = sum(values)
    pcts = [100 * v / total for v in values] if total else [0] * len(values)
    colors = ['#1a73e8', '#34a853', '#f9ab00'][:len(categories)]
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=categories,
        x=values,
        orientation='h',
        marker_color=colors,
        text=[f'€{v:,.0f} ({p:.0f}%)' for v, p in zip(values, pcts)],
        textposition='outside',
        hovertemplate='%{y}<br>€%{x:,.0f}<extra></extra>'
    ))
    fig.update_layout(
        title=title,
        height=280,
        margin=dict(l=80, r=80, t=40, b=40),
        template='plotly_white',
        xaxis=dict(title='€'),
        yaxis=dict(autorange='reversed')
    )
    return fig


def create_discount_impact_chart(discount_pcts, sell_through_pcts, waste_avoided_kg):
    """Single chart: Discount % vs Sell-through (%) and Waste avoided (kg). Clean, live-updating."""
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=discount_pcts,
        y=sell_through_pcts,
        mode='lines+markers',
        name='Predicted sell-through (%)',
        line=dict(color='#1a73e8', width=2.5),
        marker=dict(size=8),
        yaxis='y',
        hovertemplate='Discount %{x}<br>Sell-through %{y:.1f}%<extra></extra>'
    ))
    fig.add_trace(go.Scatter(
        x=discount_pcts,
        y=waste_avoided_kg,
        mode='lines+markers',
        name='Waste avoided (kg)',
        line=dict(color='#34a853', width=2),
        marker=dict(size=6),
        yaxis='y2',
        hovertemplate='Discount %{x}<br>Waste avoided %{y:.2f} kg<extra></extra>'
    ))
    fig.update_layout(
        title='Discount % vs Sell-through & Waste avoided',
        template='plotly_white',
        height=280,
        margin=dict(l=50, r=50, t=40, b=40),
        legend=dict(orientation='h', yanchor='bottom', y=1.02),
        xaxis=dict(title='Discount (%)'),
        yaxis=dict(title='Sell-through (%)', side='left'),
        yaxis2=dict(title='Waste avoided (kg)', side='right', overlaying='y', showgrid=False),
        hovermode='x unified'
    )
    return fig
