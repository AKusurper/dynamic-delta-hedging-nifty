import yfinance as yf
import pandas as pd
from bs_functions import bs_call_price, bs_call_delta

# ===============================
# STEP 1: DOWNLOAD DATA
# ===============================

nifty = yf.download("^NSEI", start="2024-01-01")
vix = yf.download("^INDIAVIX", start="2024-01-01")

# 🔥 SAFELY EXTRACT CLOSE PRICES (WORKS FOR MULTIINDEX)
nifty_close = nifty.xs("Close", axis=1, level=0)
vix_close = vix.xs("Close", axis=1, level=0)

# Rename columns
nifty_close.columns = ["NIFTY"]
vix_close.columns = ["VIX"]

# Merge on date
df = nifty_close.merge(vix_close, left_index=True, right_index=True, how="inner")
df.reset_index(inplace=True)

print("Data loaded correctly:")
print(df.head())
print(df.tail())

# ===============================
# STEP 2: DEFINE OPTION PARAMETERS
# ===============================

K = float(df.loc[0, "NIFTY"])   # ATM strike
r = 0.06

initial_days = 30
trading_days = 252

df["T"] = [(initial_days - i) / trading_days for i in range(len(df))]
df = df[df["T"] > 0].reset_index(drop=True)

# ===============================
# STEP 3: VOLATILITY
# ===============================

df["sigma"] = df["VIX"] / 100

# ===============================
# STEP 4: OPTION PRICE & DELTA
# ===============================

df["Call_Price"] = df.apply(
    lambda row: bs_call_price(
        float(row["NIFTY"]),
        K,
        float(row["T"]),
        r,
        float(row["sigma"])
    ),
    axis=1
)

df["Delta"] = df.apply(
    lambda row: bs_call_delta(
        float(row["NIFTY"]),
        K,
        float(row["T"]),
        r,
        float(row["sigma"])
    ),
    axis=1
)

print("\nStep 4 Output:")
print(df[["Date", "NIFTY", "VIX", "T", "sigma", "Call_Price", "Delta"]].head())

df.to_csv("step4_output.csv", index=False)
print("\n✅ Step 4 completed successfully")

# ===============================
# STEP 4.4.3: OPTION PRICING
# ===============================

df["Call_Price"] = df.apply(
    lambda row: bs_call_price(
        float(row["NIFTY"]),   # Spot price S_t
        K,                     # Strike price
        float(row["T"]),       # Time to maturity
        r,                     # Risk-free rate
        float(row["sigma"])    # Volatility
    ),
    axis=1
)
print("\nSanity check – Option Prices:")
print(df[["Date", "NIFTY", "Call_Price"]].head())


# ===============================
# STEP 5: DELTA-HEDGED PORTFOLIO
# ===============================

# Value of holding the option without hedging
df["Unhedged_Value"] = df["Call_Price"]
# Daily Profit and Loss
df["Unhedged_PnL"] = df["Unhedged_Value"].diff()
# ===============================
# STEP 5 (FIXED): SELF-FINANCING HEDGED PnL
# ===============================

# Price changes
df["dS"] = df["NIFTY"].diff()
df["dC"] = df["Call_Price"].diff()

# Use PREVIOUS day's delta for hedging
df["Lag_Delta"] = df["Delta"].shift(1)

# Correct hedged PnL
df["Hedged_PnL"] = df["dC"] - df["Lag_Delta"] * df["dS"]

# Unhedged PnL (unchanged)
df["Unhedged_PnL"] = df["dC"]

# Drop NaNs
df = df.dropna().reset_index(drop=True)


df = df.dropna().reset_index(drop=True)

print("\nStep 5 – PnL Sanity Check:")
print(df[[
    "Date",
    "NIFTY",
    "Delta",
    "Unhedged_PnL",
    "Hedged_PnL"
]].head())

unhedged_std = df["Unhedged_PnL"].std()
hedged_std = df["Hedged_PnL"].std()

print("\nRisk Comparison:")
print("Unhedged PnL Std Dev:", unhedged_std)
print("Hedged PnL Std Dev:", hedged_std)
df.to_csv("step5_hedging_output.csv", index=False)
print("\n✅ Step 5 completed successfully")
