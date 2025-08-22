import streamlit as st
import pandas as pd
import plotly.express as px
import glob
import os

# -----------------------------
# Load metrics
# -----------------------------
metrics_file = "results/metrics.csv"
if os.path.exists(metrics_file):
    metrics = pd.read_csv(metrics_file)
    metrics["total_return_percent"] = metrics['total_return_percent'].apply(lambda x: str(round(x * 100, 3)) + "%")
    st.title("Backtest Metrics Summary")
    st.dataframe(metrics)
else:
    st.warning("No metrics.csv found!")

# -----------------------------
# Select strategy to visualize trade logs
# -----------------------------
trade_logs_dir = "results/trade_logs"
trade_files = glob.glob(os.path.join(trade_logs_dir, "*.csv"))

strategy_name = st.selectbox("Select strategy", [os.path.basename(f) for f in trade_files])

if strategy_name:
    trade_file = os.path.join(trade_logs_dir, strategy_name)
    trades = pd.read_csv(trade_file)

    st.subheader(f"Trade Log: {strategy_name}")
    st.dataframe(trades)

    # Plot equity curve approximation (cumulative PnL)
    if "pnl" in trades.columns:
        trades["pnl"] = trades["pnl"].fillna(0)
        trades["cumulative_pnl"] = trades["pnl"].cumsum()
        fig = px.line(trades, x="datetime", y="cumulative_pnl", title="Cumulative PnL")
        st.plotly_chart(fig)
