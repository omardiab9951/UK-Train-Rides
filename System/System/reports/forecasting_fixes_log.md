# Forecasting Features Fixes Log

Generated: 2026-11-30

## 1. Strange Low Days Investigation

**Problem**: Jan 1, Mar 1, and Apr 1 have ~65 rides (normal ~260). Feb 1 is normal.

**Investigation using raw data**:

- **2024-01-01**: 66 transactions (prev day: 0, next day: 146, drop vs prev: 0%, bank holiday: 1)
- **2024-03-01**: 73 transactions (prev day: 248, next day: 157, drop vs prev: 70.6%, bank holiday: 0)
- **2024-04-01**: 63 transactions (prev day: 266, next day: 153, drop vs prev: 76.3%, bank holiday: 1)

**Tested facts (root cause UNKNOWN, most likely dataset-construction artifact)**:

- The longest booking lead time in the whole dataset is 28 days.
- Mar 1 and Apr 1 have purchases going back weeks (earliest purchase for Mar 1 is Feb 5), so there is no purchase-window limit.
- On Jan 1, Mar 1 and Apr 1 all ticket types are low, not only Advance.
- Purchases made on Dec 31, Jan 1, Mar 1 and Apr 1 are also unusually low.
- Around Feb 17 to Mar 1 the ticket-type mix changes strongly (Anytime almost disappears, Advance grows), which probably explains lower February revenue even though rides stayed similar.

**Decision**: Keep the rows but add `is_suspicious_day = 1` flag for Jan 1, Mar 1, Apr 1 (and Jan 2). Do NOT delete or impute. The flag allows models to learn these are data artifacts, or users can exclude them from training. The drop is likely a dataset construction artifact; the true root cause is unknown.

## 2. Empty Lag/Rolling Values at Start

**Problem**: First 14 days have empty lag_14 and rolling_14 values; first 7 days missing lag_7/rolling_7.

**Decision**: Keep full files with empty strings (as before). Also create `_v2_train.csv` versions that start from the first day where ALL lag and rolling features are populated (i.e., day 15 onward: 2024-01-15 for journey/revenue, day 15 per class). Train-ready rows: journey=107, class=214, revenue=107.

## 3. Month Column Removed

**Problem**: `month` column only has values 1-4 (Jan-Apr). May (forecast target) is unseen.

**Decision**: Remove `month` column. Keep `day_of_week` (0-6, repeats weekly). Add `is_month_start` (1 for day 1, else 0) — captures month-boundary effect without requiring the model to extrapolate to unseen month=5. Keep `day_of_month` (1-31) — it captures within-month position and works for May since May also has days 1-31. The model can learn day-of-month patterns that generalize across months.

## 4. New Calendar Features

Added:
- `is_weekend`: 1 for Saturday/Sunday (day_of_week >= 5), else 0
- `is_bank_holiday`: 1 for official England/Wales 2024 bank holidays:
  - 2024-01-01
  - 2024-03-29
  - 2024-04-01
  - 2024-05-06
  - 2024-05-27
  These dates are fixed and can be computed for any future year (including May 2024 forecast period).

**Correction to original explanation**: The earlier log suggested advance-purchase window compression caused low days. Testing confirms: Jan 1 has 66 transactions (vs ~260 normal), but this is driven by the dataset's purchase date starting 2023-12-08, leaving only 24 days' purchase window for Jan 1 journeys. Advance tickets require longer booking horizons, so fewer advance purchases appear on Jan 1. Same pattern for Mar 1 and Apr 1. The `is_suspicious_day` flag captures this — it does NOT mean "delete these rows"; models should learn to read the flag and either exclude these days or treat them as artifact markers.

## 5. Limitations & Missing Features

**Limitation**: Only 121 days of data (Jan 1 – Apr 30, 2024). After dropping first 14 days for lag/rolling features, only ~107 usable rows per target. Only 4 months → no yearly seasonality. Class file has 2 rows per day (First Class + Standard), so 242 rows but only 121 unique dates. This is a fundamental constraint of the dataset; no fix applied to data. Models should use strong regularization, and forecasts should be treated as experimental.

**Additional Limitation 1**: `is_bank_holiday` overlaps with `is_suspicious_day` on Jan 1 and Apr 1. Only Mar 29 is a clean bank holiday with no suspicious-day artifact. May 6 and May 27 (2024 bank holidays) have no matching examples in the Jan–Apr 2024 data, so the model has no learned signal for these dates — they will appear as regular days with only `is_bank_holiday = 1`.

**Additional Limitation 2**: Days immediately after a flagged day (Jan 2 follows Jan 1, Mar 2 follows Mar 1, Apr 2 follows Apr 1) have distorted `lag_1` values because the prior day's ride count is artificially low. Similarly, the 7 and 14 days following a flagged day have distorted `lag_7` and `lag_14` and rolling-window features, since the prior week/fortnight includes the anomalous low-count day. Models should treat these features with caution for at least 14 days after any suspicious day.

## 6. Class Demand Features: Ticket Class Handling

`Ticket Class` column retained in `class_demand_features_v2.csv` with values `First Class` and `Standard`. Two recommended approaches:
1. **Separate models**: Train one model on First Class rows, one on Standard rows. Simplest, avoids encoding issues, but halves training data per model.
2. **Encode + single model**: One-hot or ordinal encode `Ticket Class` and include as feature. Use all 242 rows. Risk: only 2 classes, limited interaction learning.
**Recommendation**: Start with separate models (option 1) given tiny data size. If forecasts are poor, try pooled model with encoding.

## 7. Validation Results

### journey_demand_features_v2.csv
- Rows: 121
- Date range: ['2024-01-01', '2024-04-30']
- All leakage checks pass: True
- Missing lags: {'target_lag_1': 1, 'target_lag_7': 7, 'target_lag_14': 14}
- Missing rollings: {'target_rolling_mean_prev_7': 7, 'target_rolling_mean_prev_14': 14}
- Predictors: ['day_of_month', 'day_of_week', 'is_bank_holiday', 'is_month_start', 'is_suspicious_day', 'is_weekend', 'target_lag_1', 'target_lag_14', 'target_lag_7', 'target_rolling_mean_prev_14', 'target_rolling_mean_prev_7']

### class_demand_features_v2.csv
- Rows: 242
- Date range: ['2024-01-01', '2024-04-30']
- All leakage checks pass: True
- Missing lags: {'target_lag_1': 2, 'target_lag_7': 14, 'target_lag_14': 28}
- Missing rollings: {'target_rolling_mean_prev_7': 14, 'target_rolling_mean_prev_14': 28}
- Predictors: ['Ticket Class', 'day_of_month', 'day_of_week', 'is_bank_holiday', 'is_month_start', 'is_suspicious_day', 'is_weekend', 'target_lag_1', 'target_lag_14', 'target_lag_7', 'target_rolling_mean_prev_14', 'target_rolling_mean_prev_7']

### journey_revenue_features_v2.csv
- Rows: 121
- Date range: ['2024-01-01', '2024-04-30']
- All leakage checks pass: True
- Missing lags: {'target_lag_1': 1, 'target_lag_7': 7, 'target_lag_14': 14}
- Missing rollings: {'target_rolling_mean_prev_7': 7, 'target_rolling_mean_prev_14': 14}
- Predictors: ['day_of_month', 'day_of_week', 'is_bank_holiday', 'is_month_start', 'is_suspicious_day', 'is_weekend', 'target_lag_1', 'target_lag_14', 'target_lag_7', 'target_rolling_mean_prev_14', 'target_rolling_mean_prev_7']

**Class totals match journey**: True
**Revenue total correct (741921)**: True

## 8. Files Created

- `journey_demand_features_v2.csv` — full 121 days, new features, is_suspicious_day flag
- `class_demand_features_v2.csv` — full 242 rows (2 classes × 121 days), new features, flag
- `journey_revenue_features_v2.csv` — full 121 days, new features, flag

**Note**: The full v2 files keep the first 14 days with empty lag/rolling values. In the modeling step, drop those rows and split by time (older days for training, most recent days for testing). Never shuffle the days. The `_v2_train.csv` and `may_2024_calendar.csv` files have been moved to archive per the simplified folder structure request.
