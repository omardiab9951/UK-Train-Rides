# UK Train Rides

## 1. Project overview and goals

This DEPI graduation project analyzes UK train ticket transactions to understand ticket purchasing, recorded sales value, routes, and journey reliability. It also prepares daily demand and sales targets with leakage-safe calendar, lag, and rolling features. This is an academic case study; no operational railway deployment or measured business impact is claimed.

## 2. Dataset description

`data/raw/railway.csv` contains 31,653 ticket transactions and 18 columns. The purchase dates span 8 December 2023 to 30 April 2024, and journey dates span 1 January to 30 April 2024. Each row represents a ticket transaction, not a verified boarding, unique passenger, or distinct train service. The source does not specify currency; values are reported as price units.

The cleaned dashboard dataset retains the 15 transaction-level columns and adds `Journey Date`, `Journey Month`, `Day of Week`, `Departure Hour`, `Is Weekend`, `Route`, `Ride`, `Revenue`, `Booking Lead Hours`, `Delay Minutes`, and `Revenue at Risk`. It also includes `Booking Lead Time` as an alias of `Booking Lead Hours`.

## 3. Project structure

```text
System/
|-- data/
|   |-- raw/railway.csv
|   |-- cleaned/cleaned_railway.csv
|   `-- model_ready/
|       |-- refund/processed_railway.csv
|       `-- forecasting/
|           |-- journey_demand_features_v2.csv
|           |-- class_demand_features_v2.csv
|           `-- journey_revenue_features_v2.csv
|-- reports/
|   |-- railway_transactions_v1_validation.json
|   |-- modeling_datasets_validation.json
|   `-- forecasting_features_validation.json
|-- src/
|   |-- clean_data.py
|   |-- preprocessor.py
|   |-- prepare_transactions.py
|   |-- build_modeling_datasets.py
|   |-- build_forecasting_pipeline.py
|   |-- train.py
|-- notebooks/ (five project notebooks)
|-- models/ (model and preprocessing artifacts)
|-- Dashboard/ (Tableau workbook)
|-- erd/ (ERD assets)
|-- docs/ (audit report)
|-- _trash/
|   |-- data_before_cleanup/ (pre-migration data snapshot)
|   |-- data/ (superseded data folders and dashboard CSV)
|   `-- src/cleanmodel.py (superseded cleaner)
|-- app.py
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## 4. Setup and installation

Use Python 3.13 or another version supported by the listed packages. Create and activate a virtual environment from `System/`, then install dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. How to reproduce

Run commands from `System/` in this order:

```powershell
python src/clean_data.py
python src/preprocessor.py
python src/build_forecasting_pipeline.py
python src/train.py
```

The `build_forecasting_pipeline.py` script generates 3 v2 feature CSVs in `data/model_ready/forecasting/`:
- `journey_demand_features_v2.csv`: 121 rows (Jan 1 – Apr 30, 2024)
- `class_demand_features_v2.csv`: 242 rows (2 classes × 121 dates)
- `journey_revenue_features_v2.csv`: 121 rows (Jan 1 – Apr 30, 2024)

These full v2 files keep the first 14 days with empty lag/rolling values. In the modeling step, drop those rows and split by time (older days for training, most recent days for testing). Never shuffle the days.

1. `cleandashboard.py` reads the raw transactions and creates `data/cleaned/cleaned_railway.csv`, retaining `Ticket Class`.
2. `preprocessor.py` reads the cleaned file, drops `Ticket Class` at load time to preserve the refund model input, and writes `data/model_ready/refund/processed_railway.csv` plus the preprocessor artifact.
3. `build_forecasting_pipeline.py` runs `prepare_transactions.py`, `build_modeling_datasets.py`, and `build_forecasting_features.py` in memory. It writes only the three feature CSVs to `data/model_ready/forecasting/` and all three validation JSON files to `reports/`:
   - `journey_demand_features.csv`: daily ticket transaction counts by journey date.
   - `class_demand_features.csv`: daily ticket transaction counts by journey date and ticket class.
   - `journey_revenue_features.csv`: daily `Price` totals by journey date, aligned to the rides calendar.
4. `train.py` reads the processed refund data and writes the CatBoost model artifact. Training is not part of data-pipeline verification.

Save/export the Tableau workbook as `.twbx` to bundle its data source when sharing it.

## 6. Key findings and KPIs

The completed EDA reports 741,921 price units in recorded ticket sales, a mean/median ticket price of 23.44/11 units, and a recorded price range of 1–267 units. London Kings Cross to York is the leading route by recorded sales value at 183,193 units. Journey status shares are 86.82% on time, 7.24% delayed, and 5.94% cancelled. Refund-request rates within delayed and cancelled journeys are 23.82% and 30.43%, respectively. These are historical descriptive results, not forecasts.

## 7. Team roles

| Team member | Role |
|---|---|
| George Ayman | Data and preprocessing |
| Lamis Amer | Data and EDA; shared ERD work |
| Mohamed Waly | Data and EDA; shared ERD work |
| Nour El Deen | ML and forecasting |
| Omar Diab | Tableau dashboard and project review |
| Sondos Atef | Data preprocessing and feature engineering |

## 8. Risks and limitations

- The source does not identify a currency, so sales values are kept in price units.
- The dataset covers only a few months and may not support reliable annual seasonality claims.
- Ticket transactions are not verified passenger counts or train-service counts.
- Historical associations do not establish causation, and prepared forecasts require chronological evaluation before use.
- Tableau workbook portability depends on exporting it as `.twbx` with its data bundled.
- **Known issues (from audit)**:
  - Jan 2, Mar 2 and Apr 2 are also abnormally low and are flagged together with Jan 1, Mar 1 and Apr 1 (6 flagged days in total)
  - The cause of the low days is UNKNOWN (most likely a dataset-construction artifact)
  - is_bank_holiday overlaps with is_suspicious_day on Jan 1 and Apr 1; May 6 and May 27 have no matching examples in the data
  - Days after a flagged day have distorted lag and rolling features
  - Only 4 months of data, so there is no yearly seasonality

## 9. Project status

EDA and its reported historical KPIs are complete. The transaction preparation, daily modeling dataset, and forecasting feature scripts are implemented with validation reports. Cleaned dashboard/model datasets, preprocessing, a trained refund model, and a Streamlit application are present. The repository does not establish that forecasting models were trained and evaluated, a database was implemented, or the Tableau workbook was validated in a live Tableau session. Final presentation and end-to-end project review remain outstanding.
