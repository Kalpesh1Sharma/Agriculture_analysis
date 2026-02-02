import pandas as pd
import numpy as np

class MarketTrendAnalyzer:
    def __init__(self, df):
        """
        Initializes with a DataFrame containing at least 'price' and 'date' columns.
       
        """
        self.df = df.sort_values('date')

    def calculate_metrics(self):
        # 1. Moving Averages: 7-day, 15-day, 30-day
        # min_periods=1 ensures we get a value even if we have less than 30 days of data
        self.df['7day_avg'] = self.df['price'].rolling(window=7, min_periods=1).mean()
        self.df['15day_avg'] = self.df['price'].rolling(window=15, min_periods=1).mean()
        self.df['30day_avg'] = self.df['price'].rolling(window=30, min_periods=1).mean()
        
        current_price = self.df['price'].iloc[-1]
        seven_day_avg = self.df['7day_avg'].iloc[-1]

        # 2. Trend Detection: Upward/Downward/Stable
        # Logic: Compare current price to the 7-day moving average
        if current_price > (seven_day_avg * 1.02):
            trend = "Upward"
        elif current_price < (seven_day_avg * 0.98):
            trend = "Downward"
        else:
            trend = "Stable"

        # 3. Price Volatility: Coefficient of Variation
        # Formula: (Standard Deviation / Mean) * 100
        mean_price = self.df['price'].mean()
        std_dev = self.df['price'].std()
        
        if mean_price > 0 and not pd.isna(std_dev):
            cv = (std_dev / mean_price) * 100
        else:
            cv = 0.0
            
        volatility_label = f"{'Low' if cv < 10 else 'Medium' if cv < 25 else 'High'} ({round(cv, 1)}%)"

        return {
            "current_price": round(float(current_price), 2),
            "7day_avg": round(float(seven_day_avg), 2),
            "trend": trend,
            "volatility": volatility_label
        }