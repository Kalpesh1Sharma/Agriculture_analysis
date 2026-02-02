import pandas as pd
import sqlite3
import json
import os

def run_etl():
    db_path = 'database/market_data.db'
    
    # CRITICAL: Delete old DB to fix schema mismatch
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Refreshing database with new schema...")

    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    with open('sql/schema.sql', 'r') as f:
        cursor.executescript(f.read())

    # Seed Metadata
    crops = [('Wheat', 'Cereals'), ('Rice', 'Cereals'), ('Corn', 'Cereals'), ('Tomato', 'Vegetables'), ('Onion', 'Vegetables')]
    cursor.executemany("INSERT OR IGNORE INTO commodities (name, category) VALUES (?, ?)", crops)
    
    srcs = [('Agmarknet', 'agmarknet.gov.in', 0.95), ('USDA', 'quickstats.nass.usda.gov', 0.98)]
    cursor.executemany("INSERT OR IGNORE INTO sources (name, url, reliability_score) VALUES (?, ?, ?)", srcs)
    conn.commit()

    exchange_rate = 91.57 
    normalized_records = []

    # 1. Process Agmarknet
    ag_path = 'Project/data/raw/agmarknet_data.json'
    if os.path.exists(ag_path):
        with open(ag_path, 'r') as f:
            data = json.load(f)
            for r in data:
                name = r.get('commodity') or r.get('cmdt_name')
                price = r.get('price') or r.get('as_on_price')
                if name and price:
                    normalized_records.append((name, 'Agmarknet', float(price), 'INR/quintal', r.get('date', '2026-02-01')))

    # 2. Process USDA
    usda_path = 'Project/data/raw/usda_data.json'
    if os.path.exists(usda_path):
        with open(usda_path, 'r') as f:
            data = json.load(f)
            for r in data:
                # Normalization factor for USDA units
                factor = 0.2722 if 'Wheat' in r['commodity'] else 0.4536
                price_inr_q = (float(r['price']) * exchange_rate) / factor
                normalized_records.append((r['commodity'], 'USDA', price_inr_q, 'INR/quintal', r['date']))

    # 3. Load & Detect Anomalies
    df = pd.DataFrame(normalized_records, columns=['commodity', 'source', 'price', 'unit', 'date'])
    df = df.drop_duplicates()

    # Detect anomalies (Price > 3 Standard Deviations)
    df['is_anomaly'] = df.groupby('commodity')['price'].transform(
        lambda x: (x - x.mean()).abs() > (3 * x.std()) if len(x) > 1 and x.std() > 0 else False
    )
    df = df[df['is_anomaly'] == False]

    # Insert using correct column names
    for _, row in df.iterrows():
        cursor.execute("""
            INSERT INTO price_data (commodity_id, source_id, price, unit, date)
            SELECT c.commodity_id, s.source_id, ?, ?, ?
            FROM commodities c, sources s
            WHERE c.name = ? AND s.name = ?
        """, (row['price'], row['unit'], row['date'], row['commodity'], row['source']))

    # 4. Create Daily Aggregates
    cursor.execute("""
        INSERT OR REPLACE INTO daily_aggregates (commodity_id, date, avg_price, min_price, max_price, std_dev)
        SELECT commodity_id, date, AVG(price), MIN(price), MAX(price), 0.0
        FROM price_data GROUP BY commodity_id, date
    """)
    
    conn.commit()
    print("✅ ETL Success: Database populated correctly.")
    conn.close()

if __name__ == "__main__":
    run_etl()