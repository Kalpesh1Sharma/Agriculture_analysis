# Agricultural Market Analysis & Strategic Planning (2026)
## Project Overview
This system provides an end-to-end data pipeline for agricultural decision-making. It ingests raw market data, performs advanced price forecasting, and executes financial stress-testing to recommend optimal land allocation for a 100-hectare plot.
### Data Sources Used
-  **Agmarknet:** Primary source for domestic spot prices in India.
- **USDA (QuickStats):** Global agricultural benchmarks and international yield data.

- **Investing.com:** Real-time commodity futures for trend validation.
### Installation & Setup
- **Clone the Repository:**
```Bash
git clone https://github.com/your-username/agri-market-analysis.git

cd Project
```
- **Install Dependencies:**
```Bash
pip install -r requirements.txt
```
- **Initialize Database:**
The system uses SQLite. Ensure the database/ directory exists.
### How to Run the Pipeline 
The pipeline must be executed in the following order to ensure data integrity:
- **ETL & Database:** Run python src/etl/etl_pipeline.py to normalize data and populate the SQLite database.
- **Price Analytics:** Run python src/analytics/run_analysis.py to generate 7/15/30-day moving averages and 7-day price forecasts.
- **Financial Analysis:** Run the following scripts to generate profitability and risk reports:
```
python src/financial/profit_calculator.py
python src/financial/risk_analyzer.py
python src/financial/opportunity_scorer.py
```
- **Strategic Planning:** Run ``` python src/financial/scenario_planner.py ``` to generate the final land allocation.

## Key Findings: 100-Hectare Allocation
Based on the Weighted Opportunity Scoring (Profit Margin: 30%, ROI: 25%, Stability: 15%), the following allocation is recommended:
| Rank | Commodity | Allocation   | Justification |
|------|-----------|--------------|---------------|
| 1    | Wheat     | 50 Hectares  | High "Margin of Safety" and stable ROI (~223%). |
| 2    | Rice      | 30 Hectares  | Strong secondary yield and consistent demand trends. |
| 3    | Tomato    | 20 Hectares  | High-risk / High-reward hedge with optimistic profit potential. |


### Financial Stress Testing
- **Pessimistic Scenario:** Modeling a 20% price drop to ensure break-even resilience.
- **Volatility Guard:** Commodities with volatility > 20% were limited in the portfolio to mitigate risk.