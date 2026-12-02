from datetime import date
from pathlib import Path

import joblib
import pandas as pd
import sklearn
import streamlit as st


ROOT = Path(__file__).resolve().parent
FORECAST_DIR = ROOT / "data" / "Forecasting data"
MODEL_DIR = ROOT / "models" / "forecasting"
FORECAST_FILES = {
    "Rides": "rides_forecast_next_month.csv",
    "Revenue": "revenue_forecast_next_month.csv",
    "Class demand": "class_demand_forecast_next_month.csv",
}
MODEL_FILES = {
    "Rides": "rides_best_model.pkl",
    "Revenue": "revenue_best_model.pkl",
    "Class demand": "class_demand_best_model.pkl",
}
TRAINING_SKLEARN_VERSION = "1.6.1"
FEATURE_COLUMNS = [
    "is_weekend",
    "is_bank_holiday",
    "dow_0",
    "dow_1",
    "dow_2",
    "dow_3",
    "dow_4",
    "dow_5",
    "dow_6",
]
BANK_HOLIDAYS = {date(2024, 5, 6), date(2024, 5, 27)}
REQUIRED_FORECAST_COLUMNS = {"journey_date", "group", "forecast", "lower", "upper"}


st.set_page_config(page_title="UK Train Rides Forecasts", page_icon="🚆", layout="wide")
st.markdown(
    """
    <style>
    .stSelectbox, .stDateInput, .stButton {
        transition: all 0.2s ease-in-out;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("🚆 UK Train Rides Forecasts", anchor=False)
st.caption("May 2024 forecast viewer and optional saved-model predictions")


def read_forecast(label: str) -> pd.DataFrame | None:
    path = FORECAST_DIR / FORECAST_FILES[label]
    if not path.is_file():
        st.error(f"{label} forecast file is missing: `{path.relative_to(ROOT)}`")
        return None

    try:
        frame = pd.read_csv(path)
    except Exception as exc:
        st.error(f"Could not read the {label.lower()} forecast: {exc}")
        return None

    missing = REQUIRED_FORECAST_COLUMNS - set(frame.columns)
    if missing:
        st.error(f"{label} forecast is missing columns: {', '.join(sorted(missing))}")
        return None

    frame = frame.copy()
    frame["journey_date"] = pd.to_datetime(frame["journey_date"], errors="coerce")
    for column in ("forecast", "lower", "upper"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    if frame[["journey_date", "forecast", "lower", "upper"]].isna().any().any():
        st.error(f"{label} forecast contains invalid dates or numbers.")
        return None
    frame["group"] = frame["group"].astype(str)
    return frame.sort_values(["journey_date", "group"])


def format_value(value: float, price_units: bool = False) -> str:
    suffix = " price units" if price_units else ""
    return f"{value:,.2f}{suffix}"


def daily_totals(frame: pd.DataFrame) -> pd.DataFrame:
    return (
        frame.groupby("journey_date", as_index=False)[["forecast", "lower", "upper"]]
        .sum()
        .sort_values("journey_date")
    )


def show_summary(frame: pd.DataFrame, price_units: bool = False) -> None:
    total = float(frame["forecast"].sum())
    average = float(frame["forecast"].mean())
    best = frame.loc[frame["forecast"].idxmax()]
    worst = frame.loc[frame["forecast"].idxmin()]
    cols = st.columns(4)
    cols[0].metric("May total", format_value(total, price_units))
    cols[1].metric("Daily average", format_value(average, price_units))
    cols[2].metric("Best day", best["journey_date"].strftime("%d %b"), format_value(float(best["forecast"]), price_units))
    cols[3].metric("Worst day", worst["journey_date"].strftime("%d %b"), format_value(float(worst["forecast"]), price_units))


def show_chart(frame: pd.DataFrame) -> None:
    chart = frame.set_index("journey_date")[["lower", "forecast", "upper"]]
    st.line_chart(chart, y=["lower", "forecast", "upper"], height=280)


def show_standard_forecast(label: str, price_units: bool = False) -> None:
    frame = read_forecast(label)
    if frame is None:
        return
    daily = daily_totals(frame)
    st.subheader(label)
    show_summary(daily, price_units)
    show_chart(daily)
    st.dataframe(frame, hide_index=True, width="stretch")


def show_class_forecast() -> None:
    frame = read_forecast("Class demand")
    if frame is None:
        return
    daily = daily_totals(frame)
    st.subheader("Demand by ticket class")
    st.caption("First Class and Standard are shown separately; combined totals summarize each date.")
    show_summary(daily)

    groups = sorted(frame["group"].unique())
    cols = st.columns(len(groups))
    for col, group in zip(cols, groups):
        group_frame = frame.loc[frame["group"] == group]
        with col:
            st.markdown(f"**{group}**")
            st.metric("May total", format_value(float(group_frame["forecast"].sum())))
            st.metric("Daily average", format_value(float(group_frame["forecast"].mean())))
            best = group_frame.loc[group_frame["forecast"].idxmax()]
            worst = group_frame.loc[group_frame["forecast"].idxmin()]
            st.metric("Best day", best["journey_date"].strftime("%d %b"), format_value(float(best["forecast"])))
            st.metric("Worst day", worst["journey_date"].strftime("%d %b"), format_value(float(worst["forecast"])))
            st.line_chart(
                group_frame.set_index("journey_date")[["lower", "forecast", "upper"]],
                y=["lower", "forecast", "upper"],
                height=240,
            )

    st.dataframe(frame, hide_index=True, width="stretch")


def build_features(start: date, end: date) -> pd.DataFrame:
    dates = pd.date_range(start=start, end=end, freq="D")
    weekdays = dates.dayofweek
    features = pd.DataFrame(
        {
            "is_weekend": (weekdays >= 5).astype(int),
            "is_bank_holiday": [int(day.date() in BANK_HOLIDAYS) for day in dates],
        },
        index=dates,
    )
    for weekday in range(7):
        features[f"dow_{weekday}"] = (weekdays == weekday).astype(int)
    features.index.name = "journey_date"
    return features[FEATURE_COLUMNS]


st.header("Part A · Forecast viewer")
st.caption("Saved May forecasts, including the lower and upper forecast ranges.")
show_standard_forecast("Rides")
show_standard_forecast("Revenue", price_units=True)
show_class_forecast()

st.divider()
st.header("Part B \u00b7 Live prediction")
if sklearn.__version__ != TRAINING_SKLEARN_VERSION:
    st.warning(
        f"Models were trained with scikit-learn {TRAINING_SKLEARN_VERSION}; "
        f"this machine uses {sklearn.__version__}. Predictions were checked against the forecast CSVs."
    )
missing_models = [name for name in MODEL_FILES.values() if not (MODEL_DIR / name).is_file()]
if missing_models:
    st.info(
        "Live predictions are unavailable. Missing model file(s): "
        + ", ".join(missing_models)
        + ". The Part A forecast viewer remains available."
    )
else:
    date_cols = st.columns(2)
    with date_cols[0]:
        start_date = st.date_input("First date", value=date(2024, 5, 1))
    with date_cols[1]:
        end_date = st.date_input("Last date", value=date(2024, 5, 31))

    if start_date > end_date:
        st.error("The first date must be on or before the last date.")
    elif st.button("Run live prediction", type="primary"):
        try:
            features = build_features(start_date, end_date)
            loaded = {name: joblib.load(MODEL_DIR / filename) for name, filename in MODEL_FILES.items()}

            def predict(name: str, group: str = "Total") -> pd.Series:
                saved = loaded[name]
                if not isinstance(saved, dict) or group not in saved:
                    raise ValueError(f"{name} model does not contain the {group!r} estimator.")
                model = saved[group].get("model")
                if not callable(getattr(model, "predict", None)):
                    raise ValueError(f"{name} {group} estimator has no predict method.")
                if getattr(model, "n_features_in_", None) != len(FEATURE_COLUMNS):
                    raise ValueError(f"{name} {group} estimator expects an unsupported feature count.")
                values = model.predict(features)
                if len(values) != len(features):
                    raise ValueError(f"{name} {group} estimator returned an unexpected number of predictions.")
                return pd.Series(values, index=features.index).round(1)

            result = pd.DataFrame(index=features.index)
            result.index.name = "journey_date"
            result["Rides"] = predict("Rides")
            result["Revenue"] = predict("Revenue")
            result["First Class"] = predict("Class demand", "First Class")
            result["Standard"] = predict("Class demand", "Standard")
            if start_date < date(2024, 5, 1) or end_date > date(2024, 5, 31):
                st.caption(
                    "Outside May 2024, the model only knows the weekday pattern and the bank holidays it was trained with; "
                    "far-away dates repeat the weekly pattern."
                )
            st.dataframe(result.reset_index(), hide_index=True, width="stretch")
            st.line_chart(result, height=320)
        except Exception as exc:
            st.error(f"Live predictions are unavailable: {exc}. The Part A forecast viewer remains available.")
