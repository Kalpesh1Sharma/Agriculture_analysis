import sqlite3
import pandas as pd
import json
import os
import sys

# Ensure local imports work correctly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from trend_analyzer import MarketTrendAnalyzer
from forecasters import PriceForecaster

def generate_report():
    db_path = 'database/market_data.db'
    if not os.path.exists(db_path):
        print("❌ Database not found. Run ETL first.")
        return

    conn = sqlite3.connect(db_path)
    # Join price data with commodity names
    query = """
        SELECT c.name as commodity, p.price, p.date 
        FROM price_data p
        JOIN commodities c ON p.commodity_id = c.commodity_id
    """
    all_data = pd.read_sql(query, conn)
    conn.close()

    final_output = []
    for commodity in all_data['commodity'].unique():
        comm_df = all_data[all_data['commodity'] == commodity].sort_values('date')
        
        analyzer = MarketTrendAnalyzer(comm_df)
        stats = analyzer.calculate_metrics()
        
        forecaster = PriceForecaster(comm_df['price'].tolist())
        predictions = forecaster.run_forecasts()
        
        # Format matching Task 1.3 Deliverable
        final_output.append({
            "commodity": commodity,
            "current_price": stats['current_price'],
            "7day_avg": stats['7day_avg'],
            "trend": stats['trend'],
            "volatility": stats['volatility'],
            "forecast_7day": predictions['forecast_7day'],
            "model_accuracy": predictions['accuracy']
        })

    os.makedirs('reports', exist_ok=True)
    with open('reports/analysis_output.json', 'w') as f:
        json.dump(final_output, f, indent=4)
    print(f"✅ Success! Report generated for {len(final_output)} commodities.")

if __name__ == "__main__":
    generate_report()