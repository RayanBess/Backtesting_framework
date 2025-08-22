import backtrader as bt
import os
import csv
import torch
from models.lstm_model import LSTMModel
import numpy as np
from sklearn.preprocessing import StandardScaler
import joblib


class LSTMStrategy(bt.Strategy):

    params = (
        ("trade_log_dir", "results/trade_logs"),  # Directory for trade logs
    )

    def __init__(self):
        # Define a clear name for the strategy
        self.strategy_name = "lstm_strategy"

        # Reference to the "close" line
        self.dataclose = self.datas[0].close

        # Track pending orders
        self.order = None


        # Model
        self.model = LSTMModel(input_size=1)
        self.model.load_state_dict(torch.load("models/lstm_model_weights.pth"))
        self.model.eval()

        # Scaler model
        self.scaler = joblib.load("notebooks/scaler/scaler.pkl")

        # Ensure the trade log directory exists
        os.makedirs(self.p.trade_log_dir, exist_ok=True)
    

        # Define full path for the CSV using strategy name
        self.trade_log_file = os.path.join(
            self.p.trade_log_dir, f"{self.strategy_name}.csv"
        )

        # Create CSV and write header if it doesn't exist
        if not os.path.isfile(self.trade_log_file):
            with open(self.trade_log_file, "w", newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["datetime", "action", "price", "cost", "comm", "pnl"])

    def log(self, txt, dt=None, price=None, cost=None, comm=None, pnl=None):
        """Logging function for this strategy"""
        dt = dt or self.datas[0].datetime.date(0)
        # Write to CSV
        with open(self.trade_log_file, "a", newline='') as f:
            writer = csv.writer(f)
            writer.writerow([dt, txt, price, cost, comm, pnl])
        # Also print to console
        print(f"{dt}, {txt}")


    def notify_order(self, order):
        if order.status in [order.Submitted, order.Accepted]:
            return  # Nothing to do

        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(
                    'BUY EXECUTED',
                    price=order.executed.price,
                    cost=order.executed.value,
                    comm=order.executed.comm
                )
                self.buyprice = order.executed.price
                self.buycomm = order.executed.comm
            else:  # Sell
                self.log(
                    'SELL EXECUTED',
                    price=order.executed.price,
                    cost=order.executed.value,
                    comm=order.executed.comm
                )
            self.bar_executed = len(self)

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')

        self.order = None

    def notify_trade(self, trade):
        if trade.isclosed:
            self.log(
                'OPERATION PROFIT',
                pnl=trade.pnl,
                cost=trade.pnlcomm
            )

    def next(self):
        # Log the closing price
        self.log('Close', price=self.dataclose[0])

        # Skip if an order is pending
        if self.order:
            return
        
        if len(self) < 4:
            return
        
        # Ensure we have at least 4 bars to compute lags
        if len(self) >= 4:
            # Last 4 closing prices
            last_lags = np.array([
                self.dataclose[-4],  # t-4
                self.dataclose[-3],  # t-3
                self.dataclose[-2],  # t-2
                self.dataclose[-1]   # t-1
            ])

            last_lags_flat = last_lags.reshape(-1, 1)  # shape (4,1)
            last_lags_scaled = self.scaler.transform(last_lags_flat)  # shape (4,1)


            # Reshape to (1, seq_len=4, input_size=1)
            input_tensor = torch.tensor(last_lags_scaled.reshape(1, 4, 1), dtype=torch.float32)

            # Make prediction
            with torch.no_grad():
                prediction_scaled = self.model(input_tensor)

            prediction_original = self.scaler.inverse_transform(np.array([[prediction_scaled.item()]]))[0, 0]
            print("Predicted next value:", prediction_original)

        last_value = self.dataclose[-1]

        # Not in the market: check buy conditions
        if not self.position:
            if prediction_original > last_value:  # use LSTM signal
                self.log('BUY CREATE', price=self.dataclose[0])
                self.order = self.buy()
        else:
            # Already in the market: check sell conditions
            if prediction_original < last_value or len(self) >= (self.bar_executed + 5):
                self.log('SELL CREATE', price=self.dataclose[0])
                self.order = self.sell()


