from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / 'data/cleaned/cleaned_railway.csv')

print('=== METRICS CALCULATION ===\n')

total_rides = len(df)
print(f'Total Rides (N): {total_rides:,}')

# 1. DEMAND
demand = total_rides
print(f'\n1. DEMAND (Ride Count) = N = {demand:,}')

# 2. REVENUE
revenue = df['Price'].sum()
print(f'\n2. REVENUE = Sum Price = {revenue:,.2f}')

# 3. YIELD
yield_per_ride = revenue / demand
print(f'\n3. YIELD = Revenue / Demand = {revenue:,.2f} / {demand:,} = {yield_per_ride:.2f} per ride')

# 4. ON-TIME RATE
on_time = (df['Journey Status'] == 'On Time').sum()
on_time_rate = on_time / total_rides * 100
print(f'\n4. ON-TIME RATE = On Time / N = {on_time:,} / {total_rides:,} = {on_time_rate:.2f}%')

# 5. DELAY RATE
delayed = (df['Journey Status'] == 'Delayed').sum()
delay_rate = delayed / total_rides * 100
print(f'\n5. DELAY RATE = Delayed / N = {delayed:,} / {total_rides:,} = {delay_rate:.2f}%')

# 6. CANCELLATION RATE
cancelled = (df['Journey Status'] == 'Cancelled').sum()
cancellation_rate = cancelled / total_rides * 100
print(f'\n6. CANCELLATION RATE = Cancelled / N = {cancelled:,} / {total_rides:,} = {cancellation_rate:.2f}%')

# Convert Yes/No to 1/0
df['Refund Request'] = df['Refund Request'].map({'Yes': 1, 'No': 0, 'yes': 1, 'no': 0})
df['Refund Request'] = pd.to_numeric(df['Refund Request'], errors='coerce')

# 7. REFUND RATE
refund_requests = int(df['Refund Request'].sum())
refund_rate = refund_requests / total_rides * 100
print(f'\n7. REFUND RATE = Refund Requests / N = {refund_requests:,} / {total_rides:,} = {refund_rate:.2f}%')

# 8. REVENUE AT RISK
revenue_at_risk = df.loc[df['Refund Request'] == 1, 'Price'].sum()
print(f'\n8. REVENUE AT RISK = Sum Price where Refund Request=1 = {revenue_at_risk:,.2f}')

# Breakdown
print('\n=== BREAKDOWN BY JOURNEY STATUS ===')
for status in ['On Time', 'Delayed', 'Cancelled']:
    subset = df[df['Journey Status'] == status]
    n = len(subset)
    rev = subset['Price'].sum()
    refunds = subset['Refund Request'].sum()
    rev_risk = subset.loc[subset['Refund Request'] == 1, 'Price'].sum()
    print(f'{status}: N={n:,}, Revenue={rev:,.2f}, Refunds={refunds:,} ({refunds/n*100:.1f}%), Rev at Risk={rev_risk:,.2f}')

# Missing data
print('\n=== MISSING DATA FLAGS ===')
print(f'Price null: {df["Price"].isna().sum()}')
print(f'Journey Status null: {df["Journey Status"].isna().sum()}')
print(f'Refund Request null: {df["Refund Request"].isna().sum()}')
print(f'Delay Minutes null: {df["Delay Minutes"].isna().sum()}')
