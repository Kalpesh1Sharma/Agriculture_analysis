import yaml
import json
import os

def calculate_costs():
    config_path = 'config/production_costs.yaml'
    report_path = 'reports/production_costs_summary.json'

    if not os.path.exists(config_path):
        print(f"❌ Config not found at {config_path}")
        return

    with open(config_path, 'r') as f:
        costs_config = yaml.safe_load(f)

    summary = []
    for crop, details in costs_config.items():
        # Summing individual cost components
        total_investment = sum(details['costs'].values())
        summary.append({
            "commodity": crop.capitalize(),
            "investment_breakdown": details['costs'],
            "total_investment_per_ha": round(total_investment, 2),
            "cycle_days": details['cycle_days']
        })

    os.makedirs('reports', exist_ok=True)
    with open(report_path, 'w') as f:
        json.dump(summary, f, indent=4)
    print(f"✅ Production costs summary generated at: {report_path}")

if __name__ == "__main__":
    calculate_costs()