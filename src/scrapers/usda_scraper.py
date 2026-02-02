import requests
import json
import os
import time

class USDAScraper:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "https://quickstats.nass.usda.gov/api/api_GET/"
        self.commodity_map = {
            "Wheat": "WHEAT",
            "Rice": "RICE",
            "Corn": "CORN",
            "Tomato": "TOMATOES",
            "Onion": "ONIONS"
        }

    def fetch_price(self, assignment_name, usda_name):
        # Using minimal parameters to ensure results, then filtering locally
        params = {
            "key": self.api_key,
            "commodity_desc": usda_name,
            "statisticcat_desc": "PRICE RECEIVED",
            "year__GE": "2024",
            "format": "JSON"
        }
        
        try:
            print(f"Querying USDA for {assignment_name}...")
            response = requests.get(self.base_url, params=params, timeout=15)
            time.sleep(2) # Mandatory 2-5 sec delay
            
            if response.status_code == 200:
                data = response.json()
                if 'data' in data and len(data['data']) > 0:
                    # Sort by year and month to get the most recent price
                    records = sorted(data['data'], key=lambda x: (x.get('year', 0), x.get('begin_month', 0)), reverse=True)
                    latest = records[0]
                    
                    return {
                        "commodity": assignment_name,
                        "price": float(latest['Value'].replace(',', '')),
                        "unit": latest.get('unit_desc', 'USD/UNIT'),
                        "date": f"{latest.get('year')}-{latest.get('begin_month', '01'):>02}-01",
                        "source": "USDA NASS"
                    }
            return None
        except Exception as e:
            print(f"Error fetching {assignment_name}: {e}")
            return None

    def run(self):
        results = []
        for assign_name, usda_name in self.commodity_map.items():
            data = self.fetch_price(assign_name, usda_name)
            if data:
                results.append(data)
        
        os.makedirs('Project/data/raw', exist_ok=True)
        with open('Project/data/raw/usda_data.json', 'w') as f:
            json.dump(results, f, indent=4)
        print(f"Successfully saved {len(results)} USDA records.")

if __name__ == "__main__":
    # Ensure you replace this with your actual key
    scraper = USDAScraper("3xxxxxx- APi Key - xxxxxxx")
    scraper.run()