"""Prepare validated transaction rows in memory for the forecasting pipeline."""

from __future__ import annotations

import csv
import json
from datetime import date, datetime, time, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "railway.csv"

def parse_datetime(value: str, fmt: str) -> datetime | None:
    return datetime.strptime(value, fmt) if value else None


def combine_rollover(journey_date: date, departure_clock: time, arrival_clock: time) -> datetime:
    """Combine a journey date and clock, rolling arrival into the next day."""
    arrival_date = journey_date + timedelta(days=1) if arrival_clock < departure_clock else journey_date
    return datetime.combine(arrival_date, arrival_clock)


def standardize_railcard(value: str) -> str:
    return "No Railcard" if value.strip() in {"", "None", "No Railcard"} else value.strip()


def standardize_reason(value: str) -> str:
    mapping = {
        "": "No Delay",
        "No delay": "No Delay",
        "Signal failure": "Signal Failure",
        "Staffing": "Staff Shortage",
        "Weather": "Weather Conditions",
        "Technical": "Technical Issue",
        "Technical Issues": "Technical Issue",
    }
    cleaned = value.strip()
    return mapping.get(cleaned, cleaned)


def make_row(source: dict[str, str]) -> dict[str, str]:
    journey_date = date.fromisoformat(source["Date of Journey"])
    departure_clock = time.fromisoformat(source["Departure Time"])
    scheduled_clock = time.fromisoformat(source["Arrival Time"])
    scheduled_departure = datetime.combine(journey_date, departure_clock)
    scheduled_arrival = combine_rollover(journey_date, departure_clock, scheduled_clock)
    actual_arrival = None
    if source["Actual Arrival Time"].strip():
        actual_arrival = combine_rollover(
            journey_date,
            departure_clock,
            time.fromisoformat(source["Actual Arrival Time"]),
        )

    scheduled_duration = (scheduled_arrival - scheduled_departure).total_seconds() / 60
    actual_duration = (
        (actual_arrival - scheduled_departure).total_seconds() / 60
        if actual_arrival
        else None
    )
    delay = (
        (actual_arrival - scheduled_arrival).total_seconds() / 60
        if actual_arrival
        else None
    )

    overnight = scheduled_arrival.date() > journey_date
    cancelled_missing_actual = (
        source["Journey Status"] == "Cancelled" and actual_arrival is None
    )
    status_discrepancy = False
    if actual_arrival is not None and source["Journey Status"] in {"On Time", "Delayed"}:
        status_discrepancy = (
            source["Journey Status"] == "On Time" and delay != 0
        ) or (
            source["Journey Status"] == "Delayed" and delay == 0
        )

    flags = []
    if overnight:
        flags.append("overnight_journey")
    if cancelled_missing_actual:
        flags.append("cancelled_missing_actual_arrival")
    if status_discrepancy:
        flags.append("status_arrival_discrepancy")
    if delay is not None and delay < 0:
        flags.append("negative_delay")

    output = dict(source)
    output.update(
        {
            "Railcard Standardized": standardize_railcard(source["Railcard"]),
            "Reason for Delay Standardized": standardize_reason(source["Reason for Delay"]),
            "Scheduled Departure Datetime": scheduled_departure.isoformat(sep=" "),
            "Scheduled Arrival Datetime": scheduled_arrival.isoformat(sep=" "),
            "Actual Arrival Datetime": actual_arrival.isoformat(sep=" ") if actual_arrival else "",
            "Scheduled Duration Minutes": f"{scheduled_duration:g}",
            "Actual Duration Minutes": f"{actual_duration:g}" if actual_duration is not None else "",
            "Delay Minutes": f"{delay:g}" if delay is not None else "",
            "Flag Overnight Journey": str(overnight),
            "Flag Cancelled Missing Actual Arrival": str(cancelled_missing_actual),
            "Flag Status Arrival Discrepancy": str(status_discrepancy),
            "Flag Negative Delay": str(delay is not None and delay < 0),
            "Data Quality Flags": ";".join(flags),
        }
    )
    return output


def validate(rows: list[dict[str, str]], source_rows: list[dict[str, str]]) -> dict[str, object]:
    source_ids = [row["Transaction ID"] for row in source_rows]
    output_ids = [row["Transaction ID"] for row in rows]
    negative_scheduled = [
        row for row in rows if float(row["Scheduled Duration Minutes"]) < 0
    ]
    negative_actual = [
        row for row in rows
        if row["Actual Duration Minutes"] and float(row["Actual Duration Minutes"]) < 0
    ]
    cancelled = [row for row in rows if row["Journey Status"] == "Cancelled"]
    failures = {
        "row_count_preserved": len(rows) != len(source_rows),
        "transaction_ids_unique": len(output_ids) != len(set(output_ids)),
        "transaction_ids_preserved": source_ids != output_ids,
        "ticket_class_retained": any("Ticket Class" not in row for row in rows),
        "dates_retained": any(
            not row["Date of Purchase"] or not row["Date of Journey"] for row in rows
        ),
        "cancelled_actual_arrival_filled": any(
            row["Actual Arrival Time"] or row["Actual Arrival Datetime"] for row in cancelled
        ),
        "cancelled_delay_filled": any(row["Delay Minutes"] for row in cancelled),
        "cancelled_actual_duration_filled": any(
            row["Actual Duration Minutes"] for row in cancelled
        ),
        "negative_scheduled_duration": bool(negative_scheduled),
        "negative_actual_duration": bool(negative_actual),
    }
    failed_checks = [name for name, failed in failures.items() if failed]
    report = {
        "source_rows": len(source_rows),
        "output_rows": len(rows),
        "source_unique_transaction_ids": len(set(source_ids)),
        "output_unique_transaction_ids": len(set(output_ids)),
        "cancelled_rows": len(cancelled),
        "cancelled_missing_actual_arrival": sum(
            not row["Actual Arrival Time"] for row in cancelled
        ),
        "overnight_rows": sum(row["Flag Overnight Journey"] == "True" for row in rows),
        "status_arrival_discrepancies": sum(
            row["Flag Status Arrival Discrepancy"] == "True" for row in rows
        ),
        "negative_scheduled_duration_rows": len(negative_scheduled),
        "negative_actual_duration_rows": len(negative_actual),
        "checks": {name: not failed for name, failed in failures.items()},
        "failed_checks": failed_checks,
    }
    if failed_checks:
        raise ValueError(json.dumps(report, indent=2))
    return report


def prepare_rows() -> tuple[list[dict[str, str]], dict[str, object]]:
    with RAW_PATH.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        source_rows = list(reader)

    rows = [make_row(row) for row in source_rows]
    report = validate(rows, source_rows)
    return rows, report


def main() -> None:
    from build_forecasting_pipeline import main as run_pipeline

    run_pipeline()


if __name__ == "__main__":
    main()
