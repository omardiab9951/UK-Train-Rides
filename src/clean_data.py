from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data/raw/railway.csv")
def clean_dataset(df):
    df = df.copy()

    initial_rows = len(df)
    df = df.drop_duplicates()
    if initial_rows - len(df) > 0:
        print(f"[Clean] Removed {initial_rows - len(df)} duplicate rows.")

    df["Purchase Datetime"] = df["Date of Purchase"] + " " + df["Time of Purchase"]
    df["Journey Datetime"] = df["Date of Journey"] + " " + df["Departure Time"]



    column_deleted = df.columns[df.columns.str.endswith("ID")]
    columns_to_drop = list(column_deleted) + ["Date of Purchase", "Time of Purchase", "Date of Journey", "Departure Time"]

    df.drop(columns=columns_to_drop, inplace=True)

    delay_reason_map = {
            "Signal Failure": "Signal Failure",
            "Signal failure": "Signal Failure",
            "Staff Shortage": "Staff Shortage",
            "Staffing": "Staff Shortage",
            "Weather": "Weather Conditions",
            "Technical": "Technical Issues"
        }

    df["Reason for Delay"] = df["Reason for Delay"].fillna("No Delay").str.strip().str.title().replace(delay_reason_map)
    df["Railcard"] = df["Railcard"].fillna("No Railcard")
    return df

df = clean_dataset(df)

journey_dt = pd.to_datetime(df["Journey Datetime"], errors="coerce")
purchase_dt = pd.to_datetime(df["Purchase Datetime"], errors="coerce")
df["Journey Date"] = journey_dt.dt.strftime("%Y-%m-%d")
df["Journey Month"] = journey_dt.dt.strftime("%Y-%m")
df["Day of Week"] = journey_dt.dt.day_name()
df["Departure Hour"] = journey_dt.dt.hour
df["Is Weekend"] = journey_dt.dt.dayofweek.ge(5).map({True: "Yes", False: "No"})
df["Route"] = df["Departure Station"].astype(str) + " to " + df["Arrival Destination"].astype(str)
df["Ride"] = 1
df["Revenue"] = df["Price"]

lead_seconds = (journey_dt - purchase_dt).dt.total_seconds()
df["Booking Lead Hours"] = lead_seconds.map(
    lambda seconds: float(
        (Decimal(int(seconds)) / Decimal(3600)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
    ) if pd.notna(seconds) else float("nan")
)
scheduled_arrival = pd.to_timedelta(df["Arrival Time"], errors="coerce")
actual_arrival = pd.to_timedelta(df["Actual Arrival Time"], errors="coerce")
df["Delay Minutes"] = (actual_arrival - scheduled_arrival).dt.total_seconds() / 60
df["Revenue at Risk"] = df["Price"].where(
    df["Refund Request"].str.casefold().eq("yes"), 0
)
df["Booking Lead Time"] = df["Booking Lead Hours"]

OUTPUT_PATH = ROOT / "data/cleaned/cleaned_railway.csv"
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUTPUT_PATH, index=False)
