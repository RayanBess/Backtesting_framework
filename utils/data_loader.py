import os
import yfinance as yf
import pandas as pd

class DataLoader():
    def __init__(self):
        None
    
    def pull(self, ticker, start_date, end_date):
        try:
            df = yf.download(tickers=ticker, start=start_date, end=end_date)
        except Exception as e:
            print(f"Y finance download failed: {e}")
            return None

        df.reset_index(inplace=True)

        # Flatten MultiIndex columns if present
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Drop NaN rows
        df = df.dropna()

        # Add 'Adj Close' as copy of 'Close'
        df['Adj Close'] = df['Close']

        # Reorder columns for Backtrader
        df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Adj Close', 'Volume']]

        # Build path: parent folder + "data"
        parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(parent_dir, "data")
        os.makedirs(data_dir, exist_ok=True)  # ensure folder exists

        # Save cleaned CSV
        filepath = os.path.join(data_dir, f"{ticker}-{start_date}-{end_date}.txt")
        df.to_csv(filepath, index=False, date_format="%Y-%m-%d")

        print(f"Saved file to {filepath}")
        return filepath


if __name__ == "__main__":
    dl = DataLoader()
    dl.pull(ticker="ORCL", start_date="2020-01-01", end_date="2025-08-20")
