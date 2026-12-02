# Saved forecasting models

The app uses these original joblib pickle files:

| File | Stored fitted estimator(s) | Stored holdout MAE |
|---|---|---:|
| `rides_best_model.pkl` | `Total`: Ridge (`alpha=10.0`) | 15.7453 |
| `revenue_best_model.pkl` | `Total`: RandomForestRegressor (300 trees, minimum leaf size 3, random state 42) | 586.3128 |
| `class_demand_best_model.pkl` | `First Class`: GradientBoostingRegressor (150 estimators, depth 2, learning rate 0.05, random state 42); `Standard`: Ridge (`alpha=10.0`) | 3.3682; 14.0708 |

Each file is a dictionary of target groups. Each group contains `model`, `name`, and `mae`. Models expect a pandas DataFrame with exactly these columns in this order:

1. `is_weekend`
2. `is_bank_holiday`
3. `dow_0`
4. `dow_1`
5. `dow_2`
6. `dow_3`
7. `dow_4`
8. `dow_5`
9. `dow_6`

The notebook uses bank holidays 6 May and 27 May 2024. Those are the only holidays encoded by the saved forecast inputs. The saved model files were trained with scikit-learn 1.6.1. The interpreter used for inspection has scikit-learn 1.7.2; the `streamlit` executable on PATH runs scikit-learn 1.8.0. Both emit `InconsistentVersionWarning` when loading the models, and predictions matched the existing May forecast CSVs in both environments. No extra estimator library is required.
