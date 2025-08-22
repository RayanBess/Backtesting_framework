import backtrader as bt
import os
import csv


class BasicSMAStrategy(bt.Strategy):
    params = (
        ("trade_log_dir", "results/trade_logs"),
        ("short_window", 5),
        ("long_window", 20),
    )

    def __init__(self):
        # Strategy name
        self.strategy_name = "basic_sma"

        # Reference to close line
        self.dataclose = self.datas[0].close

        # Track pending orders
        self.order = None

        # Ensure trade log directory exists
        os.makedirs(self.p.trade_log_dir, exist_ok=True)

        # Define CSV file path
        self.trade_log_file = os.path.join(
            self.p.trade_log_dir, f"{self.strategy_name}.csv"
        )

        # Create CSV and write header if missing
        if not os.path.isfile(self.trade_log_file):
            with open(self.trade_log_file, "w", newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["datetime", "action", "price", "cost", "comm", "pnl"])

        # Moving averages
        self.sma_short = bt.indicators.SimpleMovingAverage(self.dataclose, period=self.p.short_window)
        self.sma_long = bt.indicators.SimpleMovingAverage(self.dataclose, period=self.p.long_window)

    def log(self, txt, dt=None, price=None, cost=None, comm=None, pnl=None):
        dt = dt or self.datas[0].datetime.date(0)
        with open(self.trade_log_file, "a", newline='') as f:
            writer = csv.writer(f)
            writer.writerow([dt, txt, price, cost, comm, pnl])
        print(f"{dt}, {txt}")

    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log('BUY EXECUTED', price=order.executed.price,
                         cost=order.executed.value, comm=order.executed.comm)
                self.buyprice = order.executed.price
                self.buycomm = order.executed.comm
            else:
                self.log('SELL EXECUTED', price=order.executed.price,
                         cost=order.executed.value, comm=order.executed.comm)
            self.bar_executed = len(self)
        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')
        self.order = None

    def notify_trade(self, trade):
        if trade.isclosed:
            self.log('OPERATION PROFIT', pnl=trade.pnl, cost=trade.pnlcomm)

    def next(self):
        # Log closing price
        self.log('Close', price=self.dataclose[0])

        if self.order:
            return

        # SMA crossover buy
        if not self.position and self.sma_short[0] > self.sma_long[0] and self.sma_short[-1] <= self.sma_long[-1]:
            self.log('BUY CREATE', price=self.dataclose[0])
            self.order = self.buy()

        # SMA crossover sell
        elif self.position and self.sma_short[0] < self.sma_long[0] and self.sma_short[-1] >= self.sma_long[-1]:
            self.log('SELL CREATE', price=self.dataclose[0])
            self.order = self.sell()
