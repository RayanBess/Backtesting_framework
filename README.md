````markdown
# Backtesting Framework

This repository provides a framework to **easily iterate and test multiple trading strategies** across various securities and timeframes. It also includes tools for **visual comparison of strategy performance**.

---

## Directory Structure

### `analysers/`
Stores any custom analyzers you create to compute metrics for your strategies. Use this to define strategy-specific performance metrics.

### `config/`
Contains YAML configuration files for backtests.  
- **backtest_config.yaml**: Key parameters like commission, starting capital, asset, and testing time range.  
- **strategy_params.yaml**: Parameters that apply across strategies, e.g., specific levels your strategy should avoid trading.  

### `data/`
Holds raw CSV data pulled from Yahoo Finance, Binance, or other sources. Populated automatically by the `DataLoader` class in `utils/data_loader`. These can be deleted if not in use.

### `indicators/`
Custom indicator classes are stored here, which can be integrated into your strategies.

### `notebooks/`
Central location for experimental notebooks where you can explore data and test ideas.

### `results/` and `results/trade_logs/`
- **results/**: Stores the **key metrics** output by the backtest runner for each strategy, used for comparison.  
- **results/trade_logs/**: Stores detailed trade execution logs, useful for deeper analysis.  
These CSV files are also used to populate the **dashboard** for easy visualization.

### `strategies/`
Contains all strategy classes.  
- Strategies should be stored in separate folders.  
- When adding a new strategy:
  1. Add it to `__init__.py` in the `STRATEGY_MAP`.
  2. Assign a name that will be used in `backtest_config.yaml` to call the strategy.  

```python
# strategies/__init__.py
from strategies.test_strategy import TestStrategy
from strategies.basic_sma_strategy import BasicSMAStrategy

STRATEGY_MAP = {
    "test_strategy": TestStrategy,
    "basic_sma": BasicSMAStrategy,
}
````

### `utils/`

Contains utility classes and functions:

* **Data loading**: Populate raw data from external sources.
* **Performance metrics**: Functions for calculating key statistics.
* **Plotting utilities**: Tools for generating charts.

### `backtest_runner.py`

Holds boilerplate code to run a strategy.

* Do **not** change this unless you want to add new metrics.
* Strategy-specific changes should be done in YAML config files.

### `main.py`

The main entry point for testing a strategy:

1. Loads requested data (or cached data in `data/` if already pulled).
2. Runs the backtest using `backtest_runner.py`.

### `dashboard.py`

Provides an interactive way to visualize strategy results using **Streamlit**.

* Displays metrics tables and trade logs.
* Can be extended over time with new visualizations.

---

## How to Run

1. **Create a strategy class** in `strategies/`.
2. **Add it to `STRATEGY_MAP`** in `strategies/__init__.py`:

```python
from strategies.new_strategy import NewStrategy

STRATEGY_MAP["new_strategy"] = NewStrategy
```

3. **Update `backtest_config.yaml`**:

```yaml
initial_cash: 10000
commission: 0.001
# slippage: 0.001
strategy_name: basic_sma

ticker: AAPL
start_date: "2020-01-03"
end_date: "2024-12-31"
```

4. **Run the backtest**:

```bash
python3 main.py
```

5. **Visualize the dashboard**:

```bash
streamlit run dashboard.py
```

Example dashboard output:
![Dashboard Screenshot](image.png)

```

---

This version is:  
- **Readable**: Clear headings and sections.  
- **Professional**: Corrected grammar and typos.  
- **Actionable**: Step-by-step instructions for adding strategies, running backtests, and viewing the dashboard.  

---

If you want, I can also **add a small “Quick Start” section** at the top showing the **shortest workflow to run a strategy and view metrics**, so new users can get started in <5 minutes.  

Do you want me to add that?
```
