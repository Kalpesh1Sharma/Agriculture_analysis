import pandas as pd
from pathlib import Path

# -------------------------------------------------
# Resolve project root correctly
# Project/
# ├── wheat_investing.csv
# ├── corn_investing.csv
# ├── rice_investing.csv
# └── src/scrapers/investing_scraper.py
# -------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILES = {
    "Wheat": PROJECT_ROOT / "wheat_investing.csv",
    "Corn": PROJECT_ROOT / "corn_investing.csv",
    "Rice": PROJECT_ROOT / "rice_investing.csv",
}

OUTPUT_FILE = PROJECT_ROOT / "Project/data/raw/investing_all_commodities.csv"


def clean_investing_csv(file_path, commodity):
    df = pd.read_csv(file_path)

    # Normalize column names
    df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]

    # Keep standard Investing.com columns
    df = df[
        [
            "date",
            "price",
            "open",
            "high",
            "low",
            "vol.",
            "change_%"
        ]
    ]

    # Add metadata
    df["commodity"] = commodity
    df["source"] = "Investing.com"

    # Clean numeric columns
    for col in ["price", "open", "high", "low"]:
        df[col] = (
            df[col]
            .astype(str)
            .str.replace(",", "")
            .astype(float)
        )

    return df


def main():
    all_data = []

    for commodity, file_path in FILES.items():
        if not file_path.exists():
            print(f"❌ Missing file: {file_path}")
            continue

        print(f"📂 Processing {commodity}...")
        df = clean_investing_csv(file_path, commodity)
        all_data.append(df)

    if not all_data:
        print("❌ No CSV files were processed")
        return

    final_df = pd.concat(all_data, ignore_index=True)
    final_df.to_csv(OUTPUT_FILE, index=False)

    print("\n✅ Investing.com data combined successfully")
    print(f"📊 Total rows: {len(final_df)}")
    print(f"💾 Saved to: {OUTPUT_FILE}")
    print("\nPreview:")
    print(final_df.head())


if __name__ == "__main__":
    main()
