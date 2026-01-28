# NovaLink - Decision Intelligence Platform for Food Waste Reduction

**Prototype Application**

NovaLink is an explainable decision-intelligence platform designed to help supermarkets reduce food waste through data-driven recommendations. This prototype demonstrates a decision-first workflow with full explainability, scenario simulation, and impact reporting capabilities.

## Overview

NovaLink addresses the critical challenge of food waste in retail by providing:

1. **Decision-First Workflow**: Prioritized actions based on waste risk and margin impact
2. **Explainability**: Transparent reasoning behind each recommendation with driver analysis
3. **Scenario Simulation**: Compare outcomes for different actions before committing
4. **Impact Reporting**: Track waste reduction, CO₂ savings, and revenue recovery

## Features

### Store Overview
- Prioritized product recommendations based on waste risk
- KPI dashboard showing products at risk, expected waste, revenue at risk, and CO₂ impact
- Filterable and sortable action table
- Quick navigation to detailed decision views

### Product Decisions
- Explainable recommendations with driver analysis
- Time sensitivity indicators
- Impact summaries (waste avoided, revenue preserved, CO₂ saved)
- Scenario simulator comparing:
  - Discount Today (10%)
  - Discount Tomorrow (20%)
  - Bundle (2-for-1)
  - Donate Today
  - No Action (baseline)
- Decision logging with approve/adjust/decline actions

### Impact & Reporting
- Cumulative impact metrics:
  - Waste avoided (kg)
  - CO₂ saved (kg)
  - Meals saved (estimated)
  - Revenue recovered (€)
- Time-series and category-based visualizations
- Adoption metrics (approval rates, decision counts)

### Reports Export
- Weekly summary report generation
- CSV export of decisions log
- HTML report download for stakeholder sharing

### Product Walkthrough
- Guided introduction to platform features
- Contextual hints when walkthrough mode is enabled

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Setup

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Project Structure

```
App/
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── data/
│   ├── products.csv           # Sample product dataset (30 products)
│   └── recommendations.json   # Recommendations with explainability data
└── src/
    ├── theme.py               # Theme and styling configuration
    ├── data_loader.py        # Data loading utilities
    ├── logic.py              # Business logic and calculations
    ├── charts.py             # Chart generation (Plotly)
    └── ui_components.py       # Reusable UI components
```

## Data Model

### Products CSV
Contains product information including:
- Product identifiers and names
- Category, pricing, and cost data
- Stock levels and expiry information
- Sales velocity metrics
- Waste risk scores
- CO₂ footprint per unit
- Eligibility flags (donation, bundle)

### Recommendations JSON
Per-product recommendations including:
- Recommended action (DISCOUNT, BUNDLE, DONATE, NO_ACTION)
- Confidence level (HIGH, MEDIUM, LOW)
- Explainability drivers with weights
- Baseline "no action" projections
- Scenario outcomes for all action types

## Usage

### Basic Workflow

1. **Start at Store Overview**
   - Review prioritized actions
   - Identify high-risk products
   - Use filters to focus on specific categories or risk levels

2. **Make Decisions**
   - Click "Open decision" on any product
   - Review explainability drivers
   - Use scenario simulator to compare outcomes
   - Approve, adjust, or decline the recommendation

3. **Track Impact**
   - Navigate to Impact & Reporting
   - View cumulative metrics and visualizations
   - Monitor adoption rates

4. **Export Reports**
   - Generate weekly summaries
   - Download CSV logs
   - Export HTML reports for stakeholders

### Walkthrough Mode

Enable "Walkthrough ON" in the sidebar to see contextual hints throughout the application. This helps new users understand key features and workflows.

## Investor Walkthrough Script

### Introduction (2 minutes)
"Welcome to NovaLink, an explainable decision-intelligence platform for food waste reduction. This prototype demonstrates how supermarkets can make data-driven decisions to reduce waste while maintaining profitability."

### Key Value Propositions (3 minutes)

1. **Decision-First Approach**
   - "Unlike traditional analytics tools that show data and expect users to figure out what to do, NovaLink starts with the question: 'What should we do today?'
   - "The platform prioritizes actions based on waste risk and margin impact, making it immediately actionable for store managers."

2. **Explainability as a Differentiator**
   - "Every recommendation includes transparent reasoning: key drivers, their weights, and a comparison against the baseline 'no action' scenario.
   - "This builds trust and helps users understand not just what to do, but why."

3. **What-If Simulation**
   - "Before committing to an action, users can simulate different scenarios: discount today vs. tomorrow, bundle promotions, or donation.
   - "This reduces decision risk and helps optimize outcomes."

4. **Impact Measurement**
   - "The platform tracks three dimensions of impact: operational (waste avoided), financial (revenue recovered), and sustainability (CO₂ saved).
   - "This enables comprehensive reporting for both operational reviews and sustainability initiatives."

### Demonstration Flow (5 minutes)

1. **Store Overview**
   - "Here we see 30 products from our sample dataset, prioritized by waste risk.
   - "Notice the KPI cards showing expected waste, revenue at risk, and CO₂ impact under the baseline 'no action' scenario.
   - "The table shows recommended actions with confidence levels."

2. **Product Decision Deep Dive**
   - "Let's examine a high-risk product - Organic Whole Milk expiring in 1 day.
   - "The recommendation is to donate, with high confidence. Why?
   - "The explainability panel shows: days to expiry (25% weight), stock level, velocity decline, risk score, and historical discount lift.
   - "The baseline shows what happens with no action: 28.8 kg waste, €56.16 revenue loss.
   - "Now let's use the scenario simulator to compare options..."

3. **Scenario Comparison**
   - "Discount today: reduces waste to 5.2 kg, preserves €100.58 revenue, saves 23.6 kg CO₂.
   - "Donate today: minimizes waste to 1.8 kg, saves 27.0 kg CO₂, but eliminates revenue.
   - "No action: 28.8 kg waste, significant revenue loss.
   - "The visual comparison makes the trade-offs clear."

4. **Impact Reporting**
   - "After making several decisions, we can see cumulative impact.
   - "Waste avoided, CO₂ saved, meals saved, revenue recovered.
   - "The charts show trends over time and breakdown by category.
   - "Adoption metrics show how often recommendations are approved vs. declined."

5. **Export Capabilities**
   - "Generate a weekly summary report.
   - "Export decision logs as CSV for further analysis.
   - "Download HTML reports for stakeholder presentations."

### Technical Highlights (2 minutes)

- "Built with Streamlit for rapid prototyping and deployment.
- "Uses Plotly for interactive visualizations.
- "Modular architecture: data loading, business logic, UI components, and charts are separated.
- "Session state management enables decision logging and impact tracking.
- "No external APIs or databases required - uses local sample data for the prototype."

### Market Opportunity (1 minute)

- "Food waste costs supermarkets billions annually.
- "Regulatory pressure and sustainability goals are increasing.
- "Existing solutions are either too complex (enterprise analytics) or too simple (basic alerts).
- "NovaLink fills the gap: actionable, explainable, and measurable."

### Next Steps (1 minute)

- "This prototype demonstrates core functionality with sample data.
- "Production version would integrate with POS systems, inventory management, and donation networks.
- "Machine learning models would enhance recommendation accuracy.
- "Multi-store dashboards and mobile apps would extend reach."

### Q&A Preparation

**Q: How does this differ from existing waste management solutions?**
A: "Most solutions are reactive (alerts) or analytical (dashboards). NovaLink is prescriptive and explainable - it tells you what to do and why, with scenario comparison before you commit."

**Q: What's the ROI?**
A: "Based on our sample data, a typical store could avoid 200-500 kg of waste per week, recover €500-1500 in revenue, and save 400-1000 kg CO₂. With 100 stores, that's 10-25 tons of waste avoided weekly."

**Q: How accurate are the recommendations?**
A: "The prototype uses rule-based logic with realistic multipliers. Production would use ML models trained on historical data, with confidence scores calibrated to actual outcomes."

**Q: Integration requirements?**
A: "Minimal: POS data for sales velocity, inventory system for stock levels, and expiry dates. No complex ERP integration needed initially."

## Technical Notes

- This is a **prototype** using **sample data** to illustrate platform capabilities
- All calculations use simplified models for demonstration purposes
- Production implementation would require:
  - Real-time data integration
  - Machine learning models for recommendations
  - User authentication and multi-tenant support
  - Advanced analytics and forecasting
  - Mobile applications

## Branding Guidelines

This prototype follows strict branding guidelines:
- Uses "Prototype", "Preview", "Sample data", "Sandbox dataset" terminology
- Avoids "demo", "dummy", "mock", "fake" language
- Positioned as pilot-ready rather than conceptual

## License

This prototype is provided for demonstration and evaluation purposes.

## Contact

For questions or inquiries about NovaLink, please contact the development team.

---

**Note:** This prototype uses sample data to demonstrate the platform's capabilities. Production deployment would require integration with live retail systems and enhanced machine learning models.
