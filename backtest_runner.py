import yaml
import os
import csv
from strategies import STRATEGY_MAP
import backtrader as bt
import datetime

CONFIG_PATH = os.path.join("config", "backtest_config.yaml")
RESULTS_DIR = "results"
TRADE_LOG_DIR = os.path.join(RESULTS_DIR, "trade_logs")
METRICS_FILE = os.path.join(RESULTS_DIR, "metrics.csv")

# Ensure directories exist
os.makedirs(TRADE_LOG_DIR, exist_ok=True)

with open(CONFIG_PATH, "r") as f:
    config = yaml.safe_load(f)


def run_backtest(datapath: str, strategy_name: str):
    cerebro = bt.Cerebro()

        # Get the corresponding class
    if strategy_name not in STRATEGY_MAP:
        raise ValueError(f"Strategy '{strategy_name}' not found in STRATEGY_MAP")

    StrategyClass = STRATEGY_MAP[strategy_name]

    cerebro.addstrategy(StrategyClass)

    cerebro.broker.setcommission(commission=config["commission"])
    cerebro.broker.setcash(config["initial_cash"])
    cerebro.broker.set_slippage_perc(config.get("slippage", 0.0))

    data = bt.feeds.YahooFinanceCSVData(
        dataname=datapath,
        fromdate=datetime.datetime.strptime(config["start_date"], "%Y-%m-%d"),
        todate=datetime.datetime.strptime(config["end_date"], "%Y-%m-%d"),
        reverse=False
    )
    cerebro.adddata(data)

    # Add analyzers
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
    cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')

    # Optional: add a trade observer to capture trades
    cerebro.addobserver(bt.observers.Trades)

    print(f"Starting with ${cerebro.broker.getvalue():.2f}")

    results = cerebro.run()
    strat = results[0]

    # Extract metrics
    sharpe = strat.analyzers.sharpe.get_analysis()
    drawdown = strat.analyzers.drawdown.get_analysis()
    returns = strat.analyzers.returns.get_analysis()

    metrics_row = {
        "strategy": strategy_name,
        "starting_cash": config["initial_cash"],
        "ending_cash": cerebro.broker.getvalue(),
        "sharpe_ratio": sharpe.get('sharperatio', None),
        "max_drawdown": drawdown['max']['drawdown'],
        "total_return_percent": returns.get('rnorm100', None)
    }


    # Save metrics to CSV (append if file exists)
    file_exists = os.path.isfile(METRICS_FILE)
    with open(METRICS_FILE, "a", newline='') as f:
        writer = csv.DictWriter(f, fieldnames=metrics_row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(metrics_row)

    print(f"Ending with ${cerebro.broker.getvalue():.2f}")

