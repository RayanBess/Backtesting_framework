# Entry point script for running backtests
# main.py
import os
from utils.data_loader import DataLoader
from backtest_runner import run_backtest
import yaml

CONFIG_PATH = os.path.join("config", "backtest_config.yaml")

with open(CONFIG_PATH, "r") as f:
    config = yaml.safe_load(f)

ticker = config["ticker"]
start_date = config["start_date"]
end_date = config["end_date"]
strategy_name = config["strategy_name"]

# Filepath for cached data
data_filename = f"{ticker}-{start_date}-{end_date}.txt"
datapath = os.path.join("data", data_filename)

# Pull data only if it doesn't exist
if not os.path.exists(datapath):
    dl = DataLoader()
    dl.pull(ticker=ticker, start_date=start_date, end_date=end_date)

# Run backtest
run_backtest(datapath, strategy_name)
