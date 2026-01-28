"""
UI components for displaying AI scoring insights.
"""

import streamlit as st
import plotly.graph_objects as go

def render_score_comparison_chart(action_scores):
    """Render bar chart comparing all action scores."""
    actions = list(action_scores.keys())
    scores = list(action_scores.values())
    
    # Map action keys to readable names
    action_labels = {
        'DISCOUNT_TODAY_10': 'Discount Today 10%',
        'DISCOUNT_TOMORROW_20': 'Discount Tomorrow 20%',
        'BUNDLE_2FOR1': 'Bundle 2-for-1',
        'DONATE_TODAY': 'Donate Today',
        'NO_ACTION': 'No Action'
    }
    
    labels = [action_labels.get(a, a) for a in actions]
    
    # Color by score (higher = green)
    colors = []
    for score in scores:
        if score >= 70:
            colors.append('#4caf50')  # Green
        elif score >= 50:
            colors.append('#ff9800')  # Orange
        else:
            colors.append('#f44336')  # Red
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=labels,
        y=scores,
        marker_color=colors,
        text=[f"{s:.1f}" for s in scores],
        textposition='outside'
    ))
    
    fig.update_layout(
        title="Action Scores Comparison",
        xaxis_title="Action",
        yaxis_title="Decision Score",
        height=300,
        margin=dict(l=0, r=0, t=40, b=0),
        template="plotly_white",
        yaxis=dict(range=[0, 100])
    )
    
    return fig

def render_score_breakdown_radar(score_breakdown):
    """Render radar chart showing 4-dimensional score breakdown."""
    categories = ['Waste Prevention', 'Revenue Preservation', 'Sustainability', 'Operational Feasibility']
    values = [
        score_breakdown.get('waste_prevention', 0),
        score_breakdown.get('revenue_preservation', 0),
        score_breakdown.get('sustainability', 0),
        score_breakdown.get('operational_feasibility', 0)
    ]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=categories,
        fill='toself',
        name='Score Breakdown',
        line_color='#667eea'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title="Score Breakdown by Dimension",
        height=400
    )
    
    return fig

def render_tradeoff_panel(tradeoff_summary, runner_ups, action_scores):
    """Render trade-off explanation panel."""
    st.markdown("### Trade-Off Analysis")
    
    if tradeoff_summary:
        for tradeoff in tradeoff_summary:
            st.info(f"💡 {tradeoff}")
    else:
        st.info("No significant trade-offs identified.")
    
    # Show runner-up scores
    if runner_ups:
        st.markdown("#### Alternative Actions")
        for runner_up in runner_ups:
            score = action_scores.get(runner_up, 0)
            action_label = runner_up.replace('_', ' ').title()
            st.write(f"**{action_label}:** Score {score:.1f}")
