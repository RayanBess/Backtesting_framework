# strategies/__init__.py or in your backtest runner file
from strategies.test_strategy import TestStrategy
from strategies.basic_sma_strategy import BasicSMAStrategy

STRATEGY_MAP = {
    "test_strategy": TestStrategy,
    "basic_sma": BasicSMAStrategy,
}
