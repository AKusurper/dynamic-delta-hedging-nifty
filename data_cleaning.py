import pandas as pd

# Load raw data
df = pd.read_csv("nifty_vix_daily.csv")

# Drop the first two junk rows
df = df.iloc[2:].copy()

# Rename columns properly
df.columns = ["Date", "NIFTY", "VIX"]

# Convert Date column to datetime
df["Date"] = pd.to_datetime(df["Date"])

# Convert prices to numeric
df["NIFTY"] = pd.to_numeric(df["NIFTY"])
df["VIX"] = pd.to_numeric(df["VIX"])

# Sort by date
df = df.sort_values("Date").reset_index(drop=True)

print(df.head())

K = df.loc[0, "NIFTY"]
print("Strike Price (K):", K)

initial_days = 30
trading_days = 252

df["T"] = [(initial_days - i) / trading_days for i in range(len(df))]

# Remove rows where option would have expired
df = df[df["T"] > 0].reset_index(drop=True)

print(df[["Date", "T"]].head())

r = 0.06  # 6% annual risk-free rate
# Convert VIX to volatility (sigma)
df["sigma"] = df["VIX"] / 100
