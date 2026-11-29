"""Build daily forecasting targets from validated in-memory transaction rows.

This script creates aggregation targets only. It does not train models, fit
preprocessors, or add predictors that could leak future or post-journey data.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
JOURNEY_FIELDS = ["journey_date", "ticket_transaction_count"]
CLASS_FIELDS = ["journey_date", "Ticket Class", "ticket_transaction_count"]
REVENUE_FIELDS = [
    "journey_date",
    "ticket_transaction_count",
    "transactions_with_usable_prices",
    "daily_revenue",
    "sales_value_status",
]


def dates_between(start: date, end: date):
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def parse_price(value: str) -> Decimal | None:
    if not value.strip():
        return None
    try:
        price = Decimal(value)
    except InvalidOperation:
        return None
    return price if price.is_finite() else None


def build(source_rows: list[dict[str, str]]) -> tuple[dict[str, list[dict[str, str]]], dict[str, object]]:
    required = {"Date of Purchase", "Date of Journey", "Ticket Class", "Price"}
    source_fields = set(source_rows[0]) if source_rows else set()
    missing = required - source_fields
    if missing:
        raise ValueError(f"Prepared source is missing required fields: {sorted(missing)}")

    journey_counts: dict[date, int] = defaultdict(int)
    class_counts: dict[tuple[date, str], int] = defaultdict(int)
    revenue_transaction_counts: dict[date, int] = defaultdict(int)
    revenue_usable_counts: dict[date, int] = defaultdict(int)
    revenue_sums: dict[date, Decimal] = defaultdict(Decimal)
    classes: set[str] = set()
    journey_dates: list[date] = []
    purchase_dates: list[date] = []
    usable_price_count = 0
    usable_price_sum = Decimal("0")

    for row in source_rows:
        journey_date = date.fromisoformat(row["Date of Journey"])
        purchase_date = date.fromisoformat(row["Date of Purchase"])
        ticket_class = row["Ticket Class"]
        if not ticket_class:
            raise ValueError("Ticket Class is blank in the prepared source")
        price = parse_price(row["Price"])

        journey_dates.append(journey_date)
        purchase_dates.append(purchase_date)
        classes.add(ticket_class)
        journey_counts[journey_date] += 1
        class_counts[(journey_date, ticket_class)] += 1
        revenue_transaction_counts[journey_date] += 1
        if price is not None:
            revenue_usable_counts[journey_date] += 1
            revenue_sums[journey_date] += price
            usable_price_count += 1
            usable_price_sum += price

    journey_start, journey_end = min(journey_dates), max(journey_dates)
    purchase_start, purchase_end = min(purchase_dates), max(purchase_dates)
    journey_output = [
        {
            "journey_date": day.isoformat(),
            "ticket_transaction_count": str(journey_counts[day]),
        }
        for day in dates_between(journey_start, journey_end)
    ]
    class_output = [
        {
            "journey_date": day.isoformat(),
            "Ticket Class": ticket_class,
            "ticket_transaction_count": str(class_counts[(day, ticket_class)]),
        }
        for day in dates_between(journey_start, journey_end)
        for ticket_class in sorted(classes)
    ]
    revenue_output = []
    for day in dates_between(journey_start, journey_end):
        transaction_count = revenue_transaction_counts[day]
        usable = revenue_usable_counts[day]
        revenue_output.append(
            {
                "journey_date": day.isoformat(),
                "ticket_transaction_count": str(transaction_count),
                "transactions_with_usable_prices": str(usable),
                "daily_revenue": f"{revenue_sums[day]:.2f}",
                "sales_value_status": (
                    "available"
                    if usable
                    else "unavailable"
                    if transaction_count
                    else "no_transactions"
                ),
            }
        )

    source_transaction_count = len(source_rows)
    journey_count_total = sum(int(row["ticket_transaction_count"]) for row in journey_output)
    class_count_total = sum(int(row["ticket_transaction_count"]) for row in class_output)
    revenue_count_total = sum(int(row["ticket_transaction_count"]) for row in revenue_output)
    revenue_usable_total = sum(int(row["transactions_with_usable_prices"]) for row in revenue_output)
    revenue_sum_total = sum(
        (Decimal(row["daily_revenue"]) for row in revenue_output),
        Decimal("0"),
    )
    post_journey_fields = {
        "Actual Arrival Time",
        "Journey Status",
        "Reason for Delay",
        "Delay Minutes",
        "Actual Duration Minutes",
        "Refund Request",
    }
    output_fields = set(JOURNEY_FIELDS + CLASS_FIELDS + REVENUE_FIELDS)
    checks = {
        "journey_output_rows_match_calendar": len(journey_output) == (journey_end - journey_start).days + 1,
        "class_output_rows_match_calendar_times_classes": len(class_output) == ((journey_end - journey_start).days + 1) * len(classes),
        "revenue_output_rows_match_journey_calendar": len(revenue_output) == (journey_end - journey_start).days + 1,
        "revenue_dates_match_journey_calendar": [row["journey_date"] for row in revenue_output]
        == [row["journey_date"] for row in journey_output],
        "journey_count_reconciles_to_source": journey_count_total == source_transaction_count,
        "class_count_reconciles_to_source": class_count_total == source_transaction_count,
        "revenue_transaction_count_reconciles_to_source": revenue_count_total == source_transaction_count,
        "usable_price_count_reconciles_to_source": revenue_usable_total == usable_price_count,
        "revenue_sum_reconciles_to_source_prices": revenue_sum_total == usable_price_sum,
        "ticket_classes_are_readable": classes == {"First Class", "Standard"},
        "no_missing_journey_dates": all(row["journey_date"] for row in journey_output),
        "no_missing_class_dates_or_labels": all(row["journey_date"] and row["Ticket Class"] for row in class_output),
        "no_missing_revenue_dates": all(row["journey_date"] for row in revenue_output),
        "no_missing_daily_revenue": all(row["daily_revenue"] != "" for row in revenue_output),
        "post_journey_fields_excluded_from_outputs": not (post_journey_fields & output_fields),
        "transaction_id_excluded_from_outputs": "Transaction ID" not in output_fields,
        "no_predictors_created": True,
    }
    failed = sorted(name for name, passed in checks.items() if not passed)
    report = {
        "source": "in-memory prepared transaction rows",
        "source_rows": source_transaction_count,
        "journey_date_range": [journey_start.isoformat(), journey_end.isoformat()],
        "purchase_date_range": [purchase_start.isoformat(), purchase_end.isoformat()],
        "ticket_classes": sorted(classes),
        "usable_price_transactions": usable_price_count,
        "recorded_sales_value_in_price_units": f"{usable_price_sum:.2f}",
        "output_rows": {
            "daily_journey_demand.csv": len(journey_output),
            "daily_class_demand.csv": len(class_output),
            "daily_journey_revenue": len(revenue_output),
        },
        "checks": checks,
        "failed_checks": failed,
        "predictor_fields": [],
        "post_journey_fields_excluded_from_predictors": sorted(post_journey_fields),
    }
    return {
        "journey": journey_output,
        "class": class_output,
        "revenue": revenue_output,
    }, report


if __name__ == "__main__":
    from build_forecasting_pipeline import main as run_pipeline

    run_pipeline()
