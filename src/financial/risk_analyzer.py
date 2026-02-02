import sqlite3
import pandas as pd
import json
import os

def run_risk_analysis():
    db_path = 'database/market_data.db'
    report_path = 'reports/risk_analysis.json'

    if not os.path.exists(db_path):
        print("❌ Database not found. Run ETL first.")
        return

    conn = sqlite3.connect(db_path)
    
    # Consolidating data to find variance between multiple sources
    df = pd.read_sql("""
        SELECT 
            c.name as commodity,
            AVG(p.price) as avg_price,
            MIN(p.price) as min_price,
            MAX(p.price) as max_price,
            (SELECT (AVG(p2.price * p2.price) - AVG(p2.price) * AVG(p2.price)) 
             FROM price_data p2 WHERE p2.commodity_id = c.commodity_id) as variance
        FROM price_data p
        JOIN commodities c ON p.commodity_id = c.commodity_id
        GROUP BY c.name
    """, conn)
    conn.close()

    risk_reports = []
    for _, row in df.iterrows():
        # Calculate volatility index based on consolidated variance
        std_dev = (row['variance'] ** 0.5) if row['variance'] > 0 else 0
        volatility = (std_dev / row['avg_price']) * 100 if row['avg_price'] > 0 else 0
        
        # --- Mandatory Assignment Thresholds ---
        # Low: Volatility < 10%
        # Medium: Volatility 10-20%
        # High: Volatility > 20%
        if volatility > 20:
            level = "High"
        elif volatility >= 10:
            level = "Medium"
        else:
            level = "Low"

        # Maintaining your specific JSON output format
        risk_reports.append({
            "commodity": row['commodity'],
            "volatility_index": round(volatility, 2),
            "risk_level": level,
            "price_range": {
                "min": round(row['min_price'], 2),
                "max": round(row['max_price'], 2)
            }
        })

    os.makedirs('reports', exist_ok=True)
    with open(report_path, 'w') as f:
        json.dump(risk_reports, f, indent=4)
    print(f"✅ Risk Analysis complete. Output matches Task 2.2 formatting.")

if __name__ == "__main__":
    run_risk_analysis()