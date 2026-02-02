import json
import os

def calculate_opportunity_rankings():
    # Define file paths
    profit_path = 'reports/profit_analysis.json'
    risk_path = 'reports/risk_analysis.json'
    output_path = 'reports/opportunity_rankings.json'

    if not os.path.exists(profit_path) or not os.path.exists(risk_path):
        print("❌ Error: Prerequisite reports missing.")
        return

    with open(profit_path, 'r') as f:
        profits = {item['commodity']: item['metrics'] for item in json.load(f)}
    with open(risk_path, 'r') as f:
        risks = {item['commodity']: item for item in json.load(f)}

    # Assignment Weights
    weights = {
        'profit_margin': 0.30,
        'roi': 0.25,
        'profit_per_day': 0.20,
        'price_stability': 0.15,
        'demand_trend': 0.10
    }

    rankings = []
    for crop in profits:
        if crop in risks:
            p = profits[crop]
            r = risks[crop]
            
            # --- Normalization Logic (0-100 scale) ---
            # ROI: Scaled relative to a 200% benchmark
            roi_score = min((p['roi_percentage'] / 200) * 100, 100)
            
            # Daily Profit: Scaled relative to a ₹1,000/day benchmark
            daily_profit = p['annualized_profit'] / 365
            daily_profit_score = min((daily_profit / 1000) * 100, 100)
            
            # Stability: Inverse of volatility (100 - volatility_index)
            stability_score = max(100 - r['volatility_index'], 0)
            
            # Static Benchmarks for Margin and Trend (to be dynamic in future versions)
            margin_score = 85 
            trend_score = 70

            # --- Weighted Final Score ---
            final_score = (
                (margin_score * weights['profit_margin']) +
                (roi_score * weights['roi']) +
                (daily_profit_score * weights['profit_per_day']) +
                (stability_score * weights['price_stability']) +
                (trend_score * weights['demand_trend'])
            )

            rankings.append({
                "commodity": crop,
                "opportunity_score": round(final_score, 2),
                "risk_level": r['risk_level'],
                "recommendation_rank": 0 # Placeholder for sorting
            })

    # Sort and Assign Ranks
    rankings.sort(key=lambda x: x['opportunity_score'], reverse=True)
    for i, item in enumerate(rankings):
        item['recommendation_rank'] = i + 1

    os.makedirs('reports', exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(rankings, f, indent=4)
    print(f"✅ Weighted Rankings generated: {output_path}")

if __name__ == "__main__":
    calculate_opportunity_rankings()