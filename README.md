# UK Train Rides

This DEPI graduation project analyzes UK train ticket transactions, prepares daily demand and sales features, and produces a May 2024 forecast for rides, revenue, and demand by ticket class. It is an academic case study; no operational railway deployment or measured business impact is claimed.

## Data

`data/raw/railway.csv` contains 31,653 ticket transactions and 18 columns. Purchase dates span 8 December 2023 to 30 April 2024; journey dates span 1 January to 30 April 2024. Each row is a ticket transaction, not a verified boarding, unique passenger, or distinct train service. The source has no currency field, so monetary values are described as price units.

The cleaned transaction file is `data/cleaned/cleaned_railway.csv`. It retains `Ticket Class` and adds dashboard and analysis fields. Do not edit the raw CSV directly.

## Project structure

```text
System/
|-- data/
|   |-- raw/railway.csv
|   |-- cleaned/cleaned_railway.csv
|   |-- Forecasting data/
|   |   |-- rides_forecast_next_month.csv
|   |   |-- revenue_forecast_next_month.csv
|   |   `-- class_demand_forecast_next_month.csv
|   `-- model_ready/forecasting/
|       |-- journey_demand_features_v2.csv
|       |-- class_demand_features_v2.csv
|       `-- journey_revenue_features_v2.csv
|-- notebooks/
|   |-- 01_EDA.ipynb
|   |-- 02_Cleaning.ipynb
|   |-- 03_Preprocessing.ipynb
|   `-- 04_Forecasting.ipynb
|-- reports/
|   |-- railway_transactions_v1_validation.json
|   |-- modeling_datasets_validation.json
|   |-- forecasting_features_validation.json
|   `-- forecasting_fixes_log.md
|-- src/
|   |-- clean_data.py
|   |-- prepare_transactions.py
|   |-- build_modeling_datasets.py
|   |-- build_forecasting_features.py
|   `-- build_forecasting_pipeline.py
|-- Dashboard/DEPI_UK_Train_Dashboardd.twbx
|-- erd/
|   |-- schema_description.md
|   `-- star_schema.png
|-- models/forecasting/
|   |-- rides_best_model.pkl
|   |-- revenue_best_model.pkl
|   |-- class_demand_best_model.pkl
|   `-- README.md
|-- archive/
|   |-- backup_before_final_cleanup/
|   |-- backup_before_notebook_merge/
|   |-- backups/
|   |   |-- backup_before_app_restore/
|   |   |-- backup_before_model_connect/
|   |   `-- backup_before_refund_removal/
|   |-- empty_folders/data/model_ready/refund/.keep
|   |-- legacy/
|   |   |-- models/forecasting/rides/
|   |   |-- notebooks/
|   |   `-- src/__pycache__/
|   `-- refund_model_removed/
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## Reproducing the data pipeline

From `System/`, run:

```powershell
python src/clean_data.py
python src/build_forecasting_pipeline.py
```

The forecasting pipeline reads the raw transaction CSV in memory, prepares transaction rows, builds journey, class, and revenue targets, then writes three v2 feature CSVs and three validation reports. Expected output sizes are 121 journey dates, 242 class-date rows (two classes × 121 dates), and 121 revenue dates. The feature files cover 1 January–30 April 2024 and retain the early rows with empty lag values.

## Forecasting

The saved forecasts cover May 2024 rides (ticket transactions), recorded revenue (price units), and demand by ticket class. The estimators in `models/forecasting/` use weekday, weekend, and bank-holiday features. On the chronological holdout, they performed only about as well as a weekday-average baseline, so these forecasts are experimental rather than measured May results. Models were trained with scikit-learn==1.6.1; newer versions load them with warnings but produced identical May predictions in our checks.

## App

Run `streamlit run app.py` from any directory. Part A reads the three May forecast CSVs in `data/Forecasting data/` and shows their totals, daily averages, best and worst days, ranges, charts, and tables. Part B loads `rides_best_model.pkl`, `revenue_best_model.pkl`, and `class_demand_best_model.pkl` from `models/forecasting/` and predicts rides, revenue, and both ticket classes for a selected date range. Its inputs are ordered as `is_weekend`, `is_bank_holiday`, then `dow_0` through `dow_6`; dates outside May 2024 repeat the learned weekday pattern, with only the May 2024 holidays used by these models. If a model is missing or fails to load, Part A remains available. Model pickles were trained with scikit-learn==1.6.1; newer versions load them with warnings but produced identical May predictions in our checks.

## Historical findings

The EDA reports 741,921 price units in recorded sales, a mean/median ticket price of 23.44/11 units, and a recorded price range of 1–267 units. London Kings Cross to York is the leading route by recorded sales value at 183,193 units. Journey status shares are 86.82% on time, 7.24% delayed, and 5.94% cancelled. Historically observed refund-request rates within delayed and cancelled journeys are 23.82% and 30.43%; these are descriptive EDA statistics, not model outputs or forecasts.

## Project assets and limitations

- `Dashboard/DEPI_UK_Train_Dashboardd.twbx` is the Tableau packaged workbook.
- `erd/` contains the entity relationship and schema assets.
- The pipeline writes validation reports under `reports/`.
- The source does not specify currency, and ticket transactions are not verified passenger or train-service counts.
- The data spans four months, so yearly seasonality cannot be assessed. Forecast quality should be judged with chronological evaluation before practical use.
- A database implementation and final presentation are not included in this folder.
