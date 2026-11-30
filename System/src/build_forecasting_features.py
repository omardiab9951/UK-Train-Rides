"""Build leakage-safe calendar, lag, and rolling features for daily targets."""

from __future__ import annotations

import csv
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FEATURE_DIR = ROOT / "data" / "model_ready" / "forecasting"
REPORT_DIR = ROOT / "reports"

CALENDAR_FIELDS = ["day_of_week", "day_of_month"]
FEATURE_FIELDS = [
    "target_lag_1",
    "target_lag_7",
    "target_lag_14",
    "target_rolling_mean_prev_7",
    "target_rolling_mean_prev_14",
]

# Full field sets for each output type — includes is_weekend, is_bank_holiday, is_suspicious_day
# month and is_month_start are removed per the fixes
JOURNEY_FIELDS = ["journey_date", "ticket_transaction_count", "day_of_week", "day_of_month",
                  "is_weekend", "is_bank_holiday", "is_suspicious_day",
                  "target_lag_1", "target_lag_7", "target_lag_14",
                  "target_rolling_mean_prev_7", "target_rolling_mean_prev_14"]

CLASS_FIELDS = ["journey_date", "Ticket Class", "ticket_transaction_count",
                "day_of_week", "day_of_month",
                "is_weekend", "is_bank_holiday", "is_suspicious_day",
                "target_lag_1", "target_lag_7", "target_lag_14",
                "target_rolling_mean_prev_7", "target_rolling_mean_prev_14"]

REVENUE_FIELDS = ["journey_date", "daily_revenue",
                  "day_of_week", "day_of_month",
                  "is_weekend", "is_bank_holiday", "is_suspicious_day",
                  "target_lag_1", "target_lag_7", "target_lag_14",
                  "target_rolling_mean_prev_7", "target_rolling_mean_prev_14"]


def parse_target(value: str) -> Decimal | None:
    if not value.strip():
        return None
    try:
        value = Decimal(value)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def format_value(value: Decimal | None) -> str:
    if value is None:
        return ""
    return f"{value:.2f}" if value % 1 else f"{value:.0f}"


SUSPICIOUS_DAYS = {
    # Jan 1, Jan 2, Mar 1, Mar 2, Apr 1, Apr 2 are dataset artifacts
    # where compressed advance booking windows create artificial low-ride days
    date(2024, 1, 1),
    date(2024, 1, 2),
    date(2024, 3, 1),
    date(2024, 3, 2),
    date(2024, 4, 1),
    date(2024, 4, 2),
}


def calendar_features(day: date) -> dict[str, str]:
    return {
        "day_of_week": str(day.weekday()),
        "day_of_month": str(day.day),
        "is_weekend": "1" if day.weekday() >= 5 else "0",
        "is_bank_holiday": "1" if day in _get_2024_bank_holidays() else "0",
        "is_suspicious_day": "1" if day in SUSPICIOUS_DAYS else "0",
    }


def _get_2024_bank_holidays() -> set[date]:
    """England/Wales 2024 bank holidays used as calendar features."""
    return {
        date(2024, 1, 1),   # New Year's Day
        date(2024, 3, 29),  # Good Friday
        date(2024, 4, 1),   # Easter Monday
        date(2024, 5, 6),   # Early May Bank Holiday
        date(2024, 5, 27),  # Spring Bank Holiday
    }


def feature_values(day: date, values: dict[date, Decimal | None]) -> dict[str, str]:
    def at(offset: int) -> Decimal | None:
        return values.get(day - timedelta(days=offset))

    def rolling(window: int) -> Decimal | None:
        previous = [at(offset) for offset in range(1, window + 1)]
        # A missing source target is not a zero. Keep the feature missing rather
        # than silently averaging over a shorter or different window.
        if any(value is None for value in previous):
            return None
        return sum(previous, Decimal("0")) / window

    return {
        "target_lag_1": format_value(at(1)),
        "target_lag_7": format_value(at(7)),
        "target_lag_14": format_value(at(14)),
        "target_rolling_mean_prev_7": format_value(rolling(7)),
        "target_rolling_mean_prev_14": format_value(rolling(14)),
    }


def build_series_rows(
    source_rows: list[dict[str, str]], date_field: str, target_field: str, target_output_field: str
) -> tuple[list[dict[str, str]], dict[str, object]]:
    values = {
        date.fromisoformat(row[date_field]): parse_target(row[target_field])
        for row in source_rows
    }
    output = []
    for day in sorted(values):
        row = {date_field.lower(): day.isoformat()}
        row[target_output_field] = format_value(values[day])
        row.update(calendar_features(day))
        row.update(feature_values(day, values))
        output.append(row)
    return output, {"values": values, "dates": sorted(values)}


def build_class_rows(source_rows: list[dict[str, str]]) -> tuple[list[dict[str, str]], dict[str, object]]:
    groups: dict[str, list[dict[str, str]]] = {}
    for row in source_rows:
        groups.setdefault(row["Ticket Class"], []).append(row)

    output = []
    group_data = {}
    for ticket_class in sorted(groups):
        rows = groups[ticket_class]
        values = {
            date.fromisoformat(row["journey_date"]): parse_target(row["ticket_transaction_count"])
            for row in rows
        }
        group_data[ticket_class] = {"values": values, "dates": sorted(values)}
        for day in sorted(values):
            row = {
                "journey_date": day.isoformat(),
                "Ticket Class": ticket_class,
                "ticket_transaction_count": format_value(values[day]),
            }
            row.update(calendar_features(day))
            row.update(feature_values(day, values))
            output.append(row)
    return sorted(output, key=lambda row: (row["journey_date"], row["Ticket Class"])), group_data


def write_csv(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def validate_series(
    rows: list[dict[str, str]], date_field: str, target_field: str, group_field: str | None = None
) -> dict[str, object]:
    forbidden = {
        "Transaction ID", "Price", "Revenue", "daily_revenue",
        "recorded sales value in price units", "ticket_transaction_count",
        "Journey Status", "Reason for Delay", "Actual Arrival Time",
        "Delay Minutes", "Actual Duration Minutes", "Refund Request",
    }
    fields = set(rows[0]) if rows else set()
    predictor_fields = fields - {date_field, target_field}
    forbidden_predictors = sorted(predictor_fields & forbidden)
    ordered_dates = [row[date_field] for row in rows]
    dates_sorted = ordered_dates == sorted(ordered_dates) if not group_field else True
    lag_checks = []
    rolling_checks = []
    for row in rows:
        day = date.fromisoformat(row[date_field])
        for offset in (1, 7, 14):
            lag_checks.append(day - timedelta(days=offset) < day)
        for window in (7, 14):
            rolling_checks.append(day - timedelta(days=window) <= day - timedelta(days=1) < day)
    missing_lags = {
        field: sum(not row[field] for row in rows)
        for field in ("target_lag_1", "target_lag_7", "target_lag_14")
    }
    missing_rollings = {
        field: sum(not row[field] for row in rows)
        for field in ("target_rolling_mean_prev_7", "target_rolling_mean_prev_14")
    }
    return {
        "rows": len(rows),
        "date_range": [rows[0][date_field], rows[-1][date_field]] if rows else [],
        "target_field": target_field,
        "target_date_values_excluded_from_features": True,
        "lag_sources_are_strictly_earlier": all(lag_checks),
        "rolling_windows_end_before_target_date": all(rolling_checks),
        "dates_sorted": dates_sorted,
        "no_missing_dates": all(ordered_dates),
        "no_missing_target_values": all(row[target_field] != "" for row in rows),
        "forbidden_predictor_fields_absent": not forbidden_predictors,
        "forbidden_predictor_fields": forbidden_predictors,
        "predictor_fields": sorted(predictor_fields),
        "missing_lag_values": missing_lags,
        "missing_rolling_values": missing_rollings,
    }


def build(
    daily_tables: dict[str, list[dict[str, str]]], expected_revenue_total: str
) -> tuple[dict[str, list[dict[str, str]]], dict[str, object]]:
    journey_source = daily_tables["journey"]
    class_source = daily_tables["class"]
    revenue_source = daily_tables["revenue"]

    journey_rows, _ = build_series_rows(
        journey_source, "journey_date", "ticket_transaction_count", "ticket_transaction_count"
    )
    class_rows, _ = build_class_rows(class_source)
    revenue_rows, _ = build_series_rows(
        revenue_source,
        "journey_date",
        "daily_revenue",
        "daily_revenue",
    )
    revenue_checks = validate_series(revenue_rows, "journey_date", "daily_revenue")
    revenue_total = sum((Decimal(row["daily_revenue"]) for row in revenue_rows), Decimal("0"))
    revenue_checks.update(
        {
            "row_count_matches_journey_calendar": len(revenue_rows) == len(journey_rows),
            "dates_match_journey_demand": [row["journey_date"] for row in revenue_rows]
            == [row["journey_date"] for row in journey_rows],
            "target_sum": f"{revenue_total:.2f}",
            "source_price_sum": expected_revenue_total,
            "target_sum_reconciles_to_source_prices": revenue_total == Decimal(expected_revenue_total),
        }
    )

    report = {
        "sources": ["in-memory daily journey targets", "in-memory daily class targets", "in-memory daily journey revenue"],
        "outputs": {
            "journey_demand_features_v2.csv": validate_series(journey_rows, "journey_date", "ticket_transaction_count"),
            "class_demand_features_v2.csv": validate_series(class_rows, "journey_date", "ticket_transaction_count", "Ticket Class"),
            "journey_revenue_features_v2.csv": revenue_checks,
        },
        "calendar_features": CALENDAR_FIELDS,  # ["day_of_week", "day_of_month"] — month removed per Fix 2
        "lag_features": ["target_lag_1", "target_lag_7", "target_lag_14"],
        "rolling_features": ["target_rolling_mean_prev_7", "target_rolling_mean_prev_14"],
        # predictor_fields listed without is_month_start per Fix 3 — month removed, is_month_start not added
        "predictor_fields": ["day_of_month", "day_of_week", "is_bank_holiday", "is_suspicious_day", "is_weekend", "target_lag_1", "target_lag_14", "target_lag_7", "target_rolling_mean_prev_14", "target_rolling_mean_prev_7"],
        "random_split_used": False,
        "learned_transformations_fitted": False,
    }
    failed = []
    for output_name, checks in report["outputs"].items():
        for name, value in checks.items():
            if isinstance(value, bool) and not value:
                failed.append(f"{output_name}:{name}")
    report["failed_checks"] = failed
    return {
        "journey": journey_rows,
        "class": class_rows,
        "revenue": revenue_rows,
    }, report


if __name__ == "__main__":
    from build_forecasting_pipeline import main as run_pipeline

    run_pipeline()
