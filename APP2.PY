import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Stock Dashboard", layout="wide")

st.title("📊 Stock Performance Dashboard")

# =========================
# SAMPLE DATA (Replace with your CSV/YAML data)
# =========================
np.random.seed(42)

dates = pd.date_range(start="2025-01-01", periods=200)

stocks = ["TCS", "INFY", "RELIANCE", "HDFCBANK", "ITC"]

data = []

for stock in stocks:
    price = 1000
    for date in dates:
        price += np.random.normal(0, 10)
        data.append([date, stock, price])

df = pd.DataFrame(data, columns=["Date", "Stock", "Close"])

# Add sector mapping
sector_map = {
    "TCS": "IT",
    "INFY": "IT",
    "RELIANCE": "Energy",
    "HDFCBANK": "Banking",
    "ITC": "FMCG"
}

df["Sector"] = df["Stock"].map(sector_map)

df["Date"] = pd.to_datetime(df["Date"])

# =========================
# DAILY RETURN
# =========================
df["Daily_Return"] = df.groupby("Stock")["Close"].pct_change()

# =========================
# SIDEBAR MENU
# =========================
menu = st.sidebar.selectbox("Select Analysis", [
    "Volatility",
    "Cumulative Return",
    "Sector Performance",
    "Correlation",
    "Monthly Gainers/Losers"
])

# =========================
# 1. VOLATILITY
# =========================
if menu == "Volatility":
    st.subheader("📊 Top 10 Volatile Stocks")

    volatility = df.groupby("Stock")["Daily_Return"].std()
    volatility = volatility.sort_values(ascending=False)

    st.bar_chart(volatility)

# =========================
# 2. CUMULATIVE RETURN
# =========================
elif menu == "Cumulative Return":
    st.subheader("📈 Cumulative Return (Top 5 Stocks)")

    df["Cumulative_Return"] = df.groupby("Stock")["Daily_Return"].transform(lambda x: (1 + x).cumprod())

    top5 = df.groupby("Stock")["Cumulative_Return"].last().sort_values(ascending=False).head(5)

    fig, ax = plt.subplots()

    for stock in top5.index:
        temp = df[df["Stock"] == stock]
        ax.plot(temp["Date"], temp["Cumulative_Return"], label=stock)

    ax.legend()
    ax.set_title("Cumulative Return Over Time")

    st.pyplot(fig)

# =========================
# 3. SECTOR PERFORMANCE
# =========================
elif menu == "Sector Performance":
    st.subheader("🏭 Sector Performance")

    sector_perf = df.groupby("Sector")["Daily_Return"].mean() * 100
    sector_perf = sector_perf.sort_values(ascending=False)

    st.bar_chart(sector_perf)

# =========================
# 4. CORRELATION
# =========================
elif menu == "Correlation":
    st.subheader("🔗 Stock Correlation Heatmap")

    pivot = df.pivot(index="Date", columns="Stock", values="Close")

    corr = pivot.corr()

    fig, ax = plt.subplots()
    sns.heatmap(corr, annot=True, cmap="coolwarm", ax=ax)

    st.pyplot(fig)

# =========================
# 5. MONTHLY GAINERS / LOSERS
# =========================
elif menu == "Monthly Gainers/Losers":
    st.subheader("📅 Monthly Top Gainers & Losers")

    df["Month"] = df["Date"].dt.to_period("M")

    monthly_return = df.groupby(["Month", "Stock"])["Close"].last().pct_change()

    monthly_df = df.groupby(["Month", "Stock"])["Close"].last().reset_index()

    monthly_df["Monthly_Return"] = monthly_df.groupby("Stock")["Close"].pct_change()

    latest_month = monthly_df["Month"].max()

    latest_data = monthly_df[monthly_df["Month"] == latest_month]

    top_gainers = latest_data.sort_values("Monthly_Return", ascending=False).head(5)
    top_losers = latest_data.sort_values("Monthly_Return").head(5)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Top Gainers")
        st.bar_chart(top_gainers.set_index("Stock")["Monthly_Return"])

    with col2:
        st.subheader("📉 Top Losers")
        st.bar_chart(top_losers.set_index("Stock")["Monthly_Return"])