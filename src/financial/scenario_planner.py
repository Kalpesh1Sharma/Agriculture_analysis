import json
import os
import yaml
import pandas as pd
import sqlite3

def run_advanced_scenario_planning():
    # 1. Setup paths and data dependencies
    db_path = 'database/market_data.db'
    config_path = 'config/production_costs.yaml'
    rankings_path = 'reports/opportunity_rankings.json'
    
    # Verification: Ensure the opportunity ranks from Task 2.2 exist
    if not os.path.exists(rankings_path):
        print("❌ Error: opportunity_rankings.json not found. Please run opportunity_scorer.py first.")
        return

    with open(config_path, 'r') as f:
        costs_config = yaml.safe_load(f)

    with open(rankings_path, 'r') as f:
        # Create a lookup for the 87.9 type scores
        final_ranks = json.load(f)
        score_lookup = {item['commodity'].lower(): item['opportunity_score'] for item in final_ranks}

    # 2. Extract market data for sensitivity modeling
    conn = sqlite3.connect(db_path)
    prices_df = pd.read_sql("""
        SELECT c.name, AVG(p.price) as market_price 
        FROM price_data p 
        JOIN commodities c ON p.commodity_id = c.commodity_id 
        GROUP BY c.name
    """, conn)
    conn.close()

    scenario_reports = []
    
    for _, row in prices_df.iterrows():
        name = row['name'].lower()
        if name in costs_config:
            cfg = costs_config[name]
            total_cost = sum(cfg['costs'].values())
            yield_ha = cfg['yield_per_hectare']
            mkt_price = row['market_price']

            # --- Task 2.3: Break-Even Analysis Formulas ---
            # breakeven_price = total_cost / yield
            be_price = total_cost / yield_ha
            # breakeven_yield = total_cost / market_price
            be_yield = total_cost / mkt_price
            # margin_of_safety = (market_price - be_price) / market_price * 100
            safety_margin = ((mkt_price - be_price) / mkt_price) * 100

            # --- Task 2.3: Sensitivity Scenarios (±20%) ---
            sensitivity = {
                'pessimistic': round(mkt_price * 0.80, 2), # -20% variance
                'realistic': round(mkt_price, 2),
                'optimistic': round(mkt_price * 1.20, 2)   # +20% variance
            }

            # Calculate profit for each scenario state
            profits = {k: round((v * yield_ha) - total_cost, 2) for k, v in sensitivity.items()}

            scenario_reports.append({
                "commodity": name.capitalize(),
                "weighted_score": score_lookup.get(name, 0),
                "break_even": {
                    "price": round(be_price, 2),
                    "yield": round(be_yield, 2),
                    "margin_of_safety_pct": round(safety_margin, 2)
                },
                "sensitivity_profits": profits
            })

    # --- 3. Strategic Portfolio Allocation (100 Hectares) ---
    # We sort based on the weighted Opportunity Score to ensure risk-averse allocation
    scenario_reports.sort(key=lambda x: x['weighted_score'], reverse=True)
    
    # 50/30/20 Diversification Rule
    recommendation = {
        "total_hectares": 100,
        "allocation": [
            {
                "crop": scenario_reports[0]['commodity'], 
                "hectares": 50, 
                "strategy": "Primary Anchor (Lowest Risk / Highest Score)"
            },
            {
                "crop": scenario_reports[1]['commodity'], 
                "hectares": 30, 
                "strategy": "Stability Support"
            },
            {
                "crop": scenario_reports[2]['commodity'], 
                "hectares": 20, 
                "strategy": "High-Yield Hedge"
            }
        ]
    }

    # 4. Save Final Deliverables
    os.makedirs('reports', exist_ok=True)
    with open('reports/scenario_analysis.json', 'w') as f:
        json.dump(scenario_reports, f, indent=4)
    with open('reports/portfolio_recommendation.json', 'w') as f:
        json.dump(recommendation, f, indent=4)
    
    print("✅ Success! Land allocation now follows weighted risk/return rankings.")

if __name__ == "__main__":
    run_advanced_scenario_planning()