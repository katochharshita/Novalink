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
