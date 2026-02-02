import json
import pandas as pd

INPUT_JSON = "agmarknet_response.json"
OUTPUT_CSV = "Project/data/raw/agmarknet_data.json"

with open(INPUT_JSON, "r", encoding="utf-8") as f:
    payload = json.load(f)

data = payload.get("data")

# If data is wrapped inside records
if isinstance(data, dict) and "records" in data:
    rows = data["records"]
else:
    rows = data

df = pd.DataFrame(rows)
df.to_json(OUTPUT_CSV, orient="records", indent=2)

print("✅ Extraction complete")
print("Rows:", len(df))
print(df.head())
