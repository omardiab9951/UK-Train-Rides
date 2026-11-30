import joblib
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder, OneHotEncoder
from pathlib import Path

try:
    from .columns import DASHBOARD_ONLY_COLUMNS
except ImportError:
    from columns import DASHBOARD_ONLY_COLUMNS


class RailwayFullPreprocessor(BaseEstimator, TransformerMixin):
    def __init__(self, midnight_rollover_threshold_hours: float = -12.0):
        self.midnight_rollover_threshold_hours = midnight_rollover_threshold_hours
        # IQR bounds for delay outlier flagging (from 03_Preprocessing.ipynb)
        self.delay_upper_bound = 104.0

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        df = X.copy()

        # Normalize Edinburgh Waverley -> Edinburgh
        if "Arrival Destination" in df.columns:
            df.loc[df["Arrival Destination"] == "Edinburgh Waverley", "Arrival Destination"] = "Edinburgh"

        if {"Journey Status", "Actual Arrival Time", "Arrival Time"}.issubset(df.columns):
            same_arrival = df["Arrival Time"] == df["Actual Arrival Time"]
            df.loc[same_arrival & df["Journey Status"].isin(["Delayed", "Cancelled"]), "Journey Status"] = "On Time"
            df.loc[(~same_arrival) & (df["Journey Status"] == "On Time"), "Journey Status"] = "Delayed"

        if "Journey Datetime" in df.columns:
            df["Journey Datetime"] = pd.to_datetime(df["Journey Datetime"], errors="coerce", format="mixed")
            df["Is Weekend"] = (df["Journey Datetime"].dt.dayofweek >= 5).astype(int)
            # Night departure: 00:00-04:59 (notebook uses < 5, i.e., 0-4)
            df["Is Night Departure"] = (df["Journey Datetime"].dt.hour < 5).astype(int)
            # Additional datetime features from notebook
            df["Day of Week"] = df["Journey Datetime"].dt.day_name()
            df["Month"] = df["Journey Datetime"].dt.month
            df["Hour"] = df["Journey Datetime"].dt.hour

        if "Purchase Datetime" in df.columns:
            df["Purchase Datetime"] = pd.to_datetime(df["Purchase Datetime"], errors="coerce", format="mixed")

        if {"Journey Datetime", "Purchase Datetime"}.issubset(df.columns):
            lead_hours = (df["Journey Datetime"] - df["Purchase Datetime"]).dt.total_seconds() / 3600.0
            df["Lead Hours"] = np.log1p(np.clip(lead_hours, a_min=0.0, a_max=None))
            # Flag: Advance tickets purchased < 12 hours before departure
            df["Flag Advance LT12h"] = ((df["Ticket Type"] == "Advance") & (lead_hours < 12)).astype(int)

        raw_delay_minutes = None
        if {"Arrival Time", "Actual Arrival Time"}.issubset(df.columns):
            sched_dt = pd.to_datetime(df["Arrival Time"], errors="coerce", format="mixed")
            actual_dt = pd.to_datetime(df["Actual Arrival Time"], errors="coerce", format="mixed")

            delay_hours = (actual_dt - sched_dt).dt.total_seconds() / 3600.0
            crossed_midnight = delay_hours < self.midnight_rollover_threshold_hours
            delay_hours = delay_hours.where(~crossed_midnight, delay_hours + 24.0)

            raw_delay_minutes = delay_hours * 60.0
            df["Delay Minutes"] = np.sqrt(np.clip(raw_delay_minutes, a_min=0.0, a_max=None))
            # Flag: Extreme delay (above IQR upper bound of 104 min)
            df["Flag Extreme Delay"] = (raw_delay_minutes > self.delay_upper_bound).astype(int)
            # Flag: Delayed status but 0 delay minutes
            df["Flag Delayed Zero Min"] = (
                (df["Journey Status"] == "Delayed") & (raw_delay_minutes == 0)
            ).astype(int)

        if {"Journey Datetime", "Arrival Time"}.issubset(df.columns) and raw_delay_minutes is not None:
            journey_dt_for_dur = pd.to_datetime(df["Journey Datetime"], errors="coerce", format="mixed")
            sched_dt_for_dur = pd.to_datetime(df["Arrival Time"], errors="coerce", format="mixed")
            arrival_str = journey_dt_for_dur.dt.date.astype(str) + " " + sched_dt_for_dur.dt.strftime("%H:%M:%S")
            arrival_datetime = pd.to_datetime(arrival_str, errors="coerce", format="mixed")
            df["Duration Minutes"] = (
                (arrival_datetime + pd.to_timedelta(raw_delay_minutes, unit="m")) - journey_dt_for_dur
            ).dt.total_seconds() / 60.0

        # Revenue features from notebook
        if {"Departure Station", "Arrival Destination", "Journey Datetime", "Price"}.issubset(df.columns):
            df["Route"] = df["Departure Station"] + " -> " + df["Arrival Destination"]
            # Revenue per ride (sum of prices for same route + journey datetime)
            df["Revenue Per Ride"] = df.groupby(["Route", "Journey Datetime"])["Price"].transform("sum")
            # Tickets on ride (count of tickets for same route + journey datetime)
            df["Tickets On Ride"] = df.groupby(["Route", "Journey Datetime"])["Price"].transform("size")
            # Log transforms for skewed revenue features
            df["Revenue Per Ride Log"] = np.log1p(df["Revenue Per Ride"])
            df["Tickets On Ride Log"] = np.log1p(df["Tickets On Ride"])

        if "Price" in df.columns:
            price = pd.to_numeric(df["Price"], errors="coerce")
            df["Price"] = np.log1p(np.clip(price, a_min=0.0, a_max=None))

        # Flag: London to London (Paddington -> Waterloo)
        if "Route" in df.columns:
            df["Flag London To London"] = (df["Route"] == "London Paddington -> London Waterloo").astype(int)

        raw_cols_to_drop = [
            "Arrival Time",
            "Actual Arrival Time",
            "Purchase Datetime",
            "Journey Datetime",
            "Route",
        ]
        existing_drop_cols = [c for c in raw_cols_to_drop if c in df.columns]
        if existing_drop_cols:
            df = df.drop(columns=existing_drop_cols)

        return df


def build_preprocessor_pipeline():
    label_features = ["Departure Station", "Arrival Destination", "Refund Request", "Day of Week"]
    ohe_features = [
        "Purchase Type",
        "Payment Method",
        "Railcard",
        "Ticket Type",
        "Reason for Delay",
        "Journey Status",
    ]
    # Month and Hour are ordinal-ish; pass through as numeric (already int)

    column_transformer = ColumnTransformer(
        transformers=[
            ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ohe_features),
            ("label", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1), label_features),
        ],
        remainder="passthrough",
    )

    return Pipeline(
        steps=[
            ("feature_engineer", RailwayFullPreprocessor()),
            ("preprocessor", column_transformer),
        ]
    )


def preprocess_data(df):
    pipeline = build_preprocessor_pipeline()
    processed_array = pipeline.fit_transform(df)
    return processed_array, pipeline


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    raw_df = pd.read_csv(root / "data/cleaned/cleaned_railway.csv")
    raw_df = raw_df.drop(columns=["Ticket Class", *DASHBOARD_ONLY_COLUMNS], errors="ignore")
    processed_array, pipeline = preprocess_data(raw_df)
    model_path = root / "models/preprocessor.joblib"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, model_path)

    all_column_names = pipeline.named_steps["preprocessor"].get_feature_names_out()
    processed_df = pd.DataFrame(processed_array, columns=all_column_names)
    processed_path = root / "data/model_ready/refund/processed_railway.csv"
    processed_path.parent.mkdir(parents=True, exist_ok=True)
    processed_df.to_csv(processed_path, index=False)
