# DATASETS GUIDE

## Overview

This project analyzes UK train ticket transactions from December 2023 to April 2024. The source dataset contains 31,653 ticket transactions across 18 columns. The `data/model_ready/` folder contains the processed datasets that downstream models and forecasts use.

The `model_ready` folder has two subfolders:
- `forecasting/` — 3 feature CSVs built for daily demand and revenue forecasting
- `refund/` — 1 processed CSV built for refund-prediction modeling

These datasets are created by scripts in `src/`: `build_forecasting_features.py`, `build_modeling_datasets.py`, `preprocessor.py`, and `prepare_transactions.py`. Do not modify these CSVs directly; run the pipeline scripts if you need to regenerate them.

## Forecasting folder (3 files)

The forecasting folder contains 3 CSVs that predict daily demand and revenue for UK train journeys. Each file has the same date range (1 Jan – 30 Apr 2024) but different targets and column sets.

### journey_demand_features_v2.csv

- **One row = one journey date**. There are 121 rows, one for each journey date from 2024-01-01 to 2024-04-30.
- **Target**: `ticket_transaction_count` — the number of ticket transactions (rides) on that journey date. This is the daily count of tickets sold for travel on that date.
- **Columns**:

| Column | Type | Meaning (simple words) | Example |
|---|---|---|---|
| journey_date | date | The journey date | 2024-01-01 |
| ticket_transaction_count | int | How many rides on that date | 66 |
| day_of_week | 0–6 | Monday = 0, Sunday = 6 | 0 = Monday |
| day_of_month | 1–31 | Which day of the month | 1 |
| is_weekend | 0 or 1 | 1 if Saturday or Sunday | 0 |
| is_bank_holiday | 0 or 1 | 1 if an England/Wales 2024 bank holiday | 1 = Jan 1 |
| is_suspicious_day | 0 or 1 | 1 if the day is a dataset artifact (abnormally low rides) | 1 = Jan 1 |
| target_lag_1 | int or empty | Rides count from **the prior day** only. Uses strictly past data — no future information is included (this is called "no leakage"). | empty for Jan 1 (no prior day in data) |
| target_lag_7 | int or empty | Rides count from **7 days before**. Also past-only. | empty for first 6 days |
| target_lag_14 | int or empty | Rides count from **14 days before**. Also past-only. | empty for first 13 days |
| target_rolling_mean_prev_7 | float or empty | Average of the prior 7 days' ride counts. Only uses days strictly before the current day. | empty for first 6 days |
| target_rolling_mean_prev_14 | float or empty | Average of the prior 14 days' ride counts. Only uses days strictly before the current day. | empty for first 13 days |

- **Lag/rolling calculation**: These features use only strictly prior data. `target_lag_1` is the ride count from exactly one day before. `target_lag_7` is from 7 days before. `target_rolling_mean_prev_7` averages the 7 prior days' counts. This prevents "data leakage" — using future information that would not be available when making real forecasts. The pipeline computes each lag/rolling value using only days that come before the current row's date.
- **Row count**: 121 rows (dates 2024-01-01 through 2024-04-30)
- **Empty values**: The first 14 rows have empty lag and rolling values because there are not enough prior days to compute them. For example, `target_lag_1` is empty for 2024-01-01 because there is no day before Jan 1 in the dataset. `target_lag_7` is empty for the first 6 days. `target_lag_14` is empty for the first 13 days. `target_rolling_mean_prev_7` is empty for the first 6 days. `target_rolling_mean_prev_14` is empty for the first 13 days. These empty values are kept as empty strings — do not fill them with invented numbers.

### class_demand_features_v2.csv

- **One row = one journey date × ticket class**. There are 242 rows because each date has 2 rows: one for "First Class" and one for "Standard".
- **Target**: `ticket_transaction_count` — rides per class on that date. Same definition as the journey file, but split by class.
- **Extra column**: `Ticket Class` — either "First Class" or "Standard". This separates the two fare types.
- **Same lag/rolling/features** as the journey file, computed identically using only past data.
- **Row count**: 242 rows (121 dates × 2 classes)
- **Empty values**: Same pattern as the journey file — first 14 rows per class have empty lag/rolling values.

**Important**: The journey and class files have the **same target** (rides), but the class file splits them by ticket type. Do not stack them into one table — each is used for its own model.

### journey_revenue_features_v2.csv

- **One row = one journey date**. 121 rows, same dates as the journey demand file.
- **Target**: `daily_revenue` — the sum of the `Price` column for all tickets sold on that journey date. The source data does not state the currency; values are kept in "price units".
- **Columns** (same structure as journey demand, but target is revenue):

| Column | Type | Meaning |
|---|---|---|
| journey_date | date | The journey date |
| daily_revenue | float or empty | Total revenue on that date (sum of ticket prices) |
| day_of_week, day_of_month, is_weekend, is_bank_holiday, is_suspicious_day | same as journey file |
| target_lag_1, target_lag_7, target_lag_14 | lag features, but using daily_revenue instead of ride counts |
| target_rolling_mean_prev_7, target_rolling_mean_prev_14 | rolling means, using prior daily_revenue values |

- **Row count**: 121 rows
- **Revenue total**: 741,921 price units (verified against source data)
- **Empty values**: Same first-14-rows pattern for lag and rolling features.

## Refund folder

### refund/processed_railway.csv

- **One row = one transaction** with engineered features. The original raw `railway.csv` had 15 columns per transaction; this file has 49 columns after preprocessing and one-hot encoding.
- **Target**: `label__Refund Request` — whether the ticket holder requested a refund (1 = yes, 0 = no). This is a binary classification target: predict if a given transaction will result in a refund request.
- **Preprocessing that was applied**:
  - One-hot encoding for categorical fields: Purchase Type, Payment Method, Railcard type, Ticket Type, Reason for Delay, Journey Status
  - Label encoding for Departure Station, Arrival Destination
  - Remaining numeric/ordinal features: Departure Day of Week, Is Night Departure, Month, Hour, Lead Hours, Flag Advance LT12h, Delay Minutes, Flag Extreme Delay, Flag Delayed Zero Min, Duration Minutes, Revenue Per Ride, Tickets On Ride, Revenue Per Ride Log, Tickets On Ride Log, Flag London To London
  - The original `Ticket Class` column was **dropped** at load time to preserve the refund model input.
- **Row count**: Same as source (31,653 rows from the original dataset, now with 49 columns)
- **This dataset belongs to the refund model**, which is a separate task from the forecasting work. Do not use it for demand/revenue forecasting.

## How to use these files for modeling (important)

- **Each forecasting file has a different target**, so each file is used for its own model. Do not stack or mix the three files (journey demand, class demand, revenue) into one training table. They have the same dates but different targets and should not be combined.
- **Drop the first 14 rows** (empty lag/rolling values) before training any model on the forecasting files. These rows have empty lag and rolling mean values because there are not enough prior days to compute them. Do not fill them with invented numbers.
- **Split by time**: Use older days for training and the most recent days for testing. The data covers Jan 1 – Apr 30, 2024, so a natural split would be Jan–Feb for training and Mar–Apr for testing. Never shuffle the days — time series data must be evaluated in chronological order.
- **Build a simple baseline first**: For example, use the same value as 7 days ago as the forecast. Every model must beat this baseline before considering it useful.
- **Only 4 months of data**, so no yearly seasonality can be learned. Any patterns observed are within the Jan–Apr range and may not generalize to other months.

## Known issues and limitations (be honest, use the facts in reports/forecasting_fixes_log.md)

- **The 6 flagged days** (is_suspicious_day = 1): Jan 1, Jan 2, Mar 1, Mar 2, Apr 1, Apr 2. These days have abnormally low ride counts. The cause is **UNKNOWN**, most likely a dataset-construction artifact (compressed advance-purchase windows because the dataset starts 8 Dec 2023).
- **is_bank_holiday overlaps with is_suspicious_day** on Jan 1 and Apr 1. Only Mar 29 is a clean bank-holiday example in the data (May 6 and May 27 have no matching examples in the Jan–Apr 2024 data).
- **Days after a flagged day** have distorted lag and rolling values. The 7 and 14 days following any suspicious day include the artificially low count, so lag_7, lag_14, and rolling features are distorted for at least 14 days after Jan 1, Mar 1, or Apr 1.
- **Around Feb 17 to Mar 1** the ticket-type mix changes strongly (Anytime tickets almost disappear, Advance tickets grow), which probably explains lower February revenue even though ride counts stayed similar.
- **Transactions are not verified passengers**; the currency is not stated. Values are in "price units."
- **Month column and is_month_start were removed on purpose**: The `month` column was removed because it only had values 1–4 (Jan–Apr), and May (the forecast target) was unseen, so including it would force the model to extrapolate to an unseen month. `is_month_start` was removed because 3 of 4 first-of-month days are dataset artifacts (Jan 1, Mar 1, Apr 1 have low counts), so the feature would not generalize.

## Future work note

- The May 2024 calendar file (`may_2024_calendar.csv`) was archived in `System/archive/` and can be recreated when we forecast May 2024. It is deliberately not called from the main pipeline.

## Quick glossary

| Term | Definition (simple words) |
|---|---|
| **target** | The column the model tries to predict. In journey_demand it's ride counts; in journey_revenue it's total price; in refund it's refund request flag. |
| **feature** | A column used as input to the model (e.g., day_of_week, is_weekend, lag features). |
| **lag** | A feature that copies the target value from a prior day. `target_lag_1` = value from 1 day before. Only uses past data (no leakage). |
| **rolling mean** | The average of the target values over a prior window. `target_rolling_mean_prev_7` = average of the prior 7 days' target values. Only uses past days. |
| **leakage** | Using future information in a feature that would not be available at prediction time. The pipeline avoids this by computing all lags/rolling features using only strictly prior data. |
| **flag** | A binary marker (0 or 1) that warns the model about known data artifacts. `is_suspicious_day = 1` means this day has abnormally low counts and the model should treat it carefully. |
| **baseline** | A simple starting model. For example: "forecast the same value as 7 days ago." Every model must beat this baseline. |
| **train/test split** | Splitting data by time: older days for training, newer days for testing. Never shuffle time series data. |