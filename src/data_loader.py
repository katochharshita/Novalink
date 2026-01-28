"""
Data loading utilities for NovaLink prototype.
"""

import pandas as pd
import json
import os

def load_products():
    """Load products from CSV file."""
    file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'products.csv')
    df = pd.read_csv(file_path)
    # Convert date columns
    df['best_before_date'] = pd.to_datetime(df['best_before_date'])
    return df

def load_recommendations():
    """Load recommendations from JSON file."""
    file_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'recommendations.json')
    with open(file_path, 'r') as f:
        return json.load(f)

def get_product_recommendation(product_id, recommendations):
    """Get recommendation for a specific product."""
    return recommendations.get(product_id, None)

def get_all_recommendations():
    """Load and return both products and recommendations."""
    products = load_products()
    recommendations = load_recommendations()
    return products, recommendations
