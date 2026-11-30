"""Run the transaction-to-feature pipeline without saving intermediate CSVs."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import build_forecasting_features
import build_modeling_datasets
import prepare_transactions


ROOT = Path(__file__).resolve().parents[1]
FEATURE_DIR = ROOT / "data" / "model_ready" / "forecasting"
REPORT_DIR = ROOT / "reports"


def write_json(path: Path, report: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    prepared_rows, prepared_report = prepare_transactions.prepare_rows()
    write_json(REPORT_DIR / "railway_transactions_v1_validation.json", prepared_report)

    daily_tables, modeling_report = build_modeling_datasets.build(prepared_rows)
    write_json(REPORT_DIR / "modeling_datasets_validation.json", modeling_report)
    if modeling_report["failed_checks"]:
        raise ValueError(f"Validation failed: {modeling_report['failed_checks']}")

    feature_tables, feature_report = build_forecasting_features.build(
        daily_tables, modeling_report["recorded_sales_value_in_price_units"]
    )
    for key, filename, fields in (
        ("journey", "journey_demand_features_v2.csv", build_forecasting_features.JOURNEY_FIELDS),
        ("class", "class_demand_features_v2.csv", build_forecasting_features.CLASS_FIELDS),
        ("revenue", "journey_revenue_features_v2.csv", build_forecasting_features.REVENUE_FIELDS),
    ):
        path = FEATURE_DIR / filename
        build_forecasting_features.write_csv(path, fields, feature_tables[key])
        print(f"Wrote {path} ({len(feature_tables[key])} rows)")

    # May calendar generation can be re-enabled later when we forecast May 2024.
    # It is deliberately not called from the main pipeline.
    # TODO: re-enable and uncomment the following when needed:
    # import build_modeling_datasets
    # build_modeling_datasets.write_may_2024_calendar(FEATURE_DIR)

    write_json(REPORT_DIR / "forecasting_features_validation.json", feature_report)
    if feature_report["failed_checks"]:
        raise ValueError(f"Validation failed: {feature_report['failed_checks']}")
    print(f"Wrote validation reports to {REPORT_DIR}")


if __name__ == "__main__":
    main()
