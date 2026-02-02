import pandas as pd
import sqlite3
import yaml
import json
import os

def run_consolidated_profit_analysis():
    # Adjusted paths to match your Project directory structure
    db_path = 'database/market_data.db'
    config_path = 'config/production_costs.yaml'
    report_path = 'reports/profit_analysis.json'

    # Check if files exist to avoid silent failures
    if not os.path.exists(db_path):
        print(f"❌ Database not found at {db_path}. Run ETL first.")
        return
    if not os.path.exists(config_path):
        print(f"❌ Config not found at {config_path}.")
        return

    conn = sqlite3.connect(db_path)
    
    # Aggregating across sources to remove duplicates
    prices_df = pd.read_sql("""
        SELECT c.name, AVG(d.avg_price) as avg_price 
        FROM daily_aggregates d
        JOIN commodities c ON d.commodity_id = c.commodity_id
        GROUP BY c.name
    """, conn)
    conn.close()

    with open(config_path, 'r') as f:
        costs_config = yaml.safe_load(f)

    final_results = []
    for _, row in prices_df.iterrows():
        crop_name = row['name'].lower()
        if crop_name in costs_config:
            cfg = costs_config[crop_name]
            
            # Assignment formulas
            total_cost = sum(cfg['costs'].values()) #
            revenue = row['avg_price'] * cfg['yield_per_hectare']
            profit = revenue - total_cost
            roi = (profit / total_cost) * 100 if total_cost > 0 else 0
            
            final_results.append({
                "commodity": crop_name.capitalize(),
                "metrics": {
                    "avg_market_price": round(row['avg_price'], 2),
                    "roi_percentage": round(roi, 2),
                    "annualized_profit": round(profit * (365 / cfg['cycle_days']), 2)
                }
            })

    # Ensure the directory exists before saving
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    
    with open(report_path, 'w') as f:
        json.dump(final_results, f, indent=4)
    
    print(f"✅ Consolidated report generated at: {report_path}")

if __name__ == "__main__":
    run_consolidated_profit_analysis()