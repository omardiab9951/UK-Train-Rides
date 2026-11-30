# UK Train Rides - Star Schema Description

| Table | Type | Primary Key | Foreign Keys | Description |
|-------|------|-------------|--------------|-------------|
| `fact_tickets` | Fact | `transaction_id` | `purchase_date_id` → `dim_date.date_id`<br>`journey_date_id` → `dim_date.date_id`<br>`departure_station_id` → `dim_station.station_id`<br>`arrival_station_id` → `dim_station.station_id`<br>`ticket_id` → `dim_ticket.ticket_id`<br>`payment_id` → `dim_payment.payment_id`<br>`purchase_id` → `dim_purchase.purchase_id`<br>`railcard_id` → `dim_railcard.railcard_id`<br>`status_id` → `dim_status.status_id` | Central fact table recording each ticket transaction. Contains measures (price, delay_minutes) and foreign keys to all dimensions. One row per ticket purchase/journey event. |
| `dim_date` | Dimension | `date_id` | — | Conformed dimension for dates. Serves both purchase date and journey date roles via two foreign keys in the fact table. Includes calendar attributes for time-series analysis. |
| `dim_station` | Dimension | `station_id` | — | Station master data. Referenced twice by the fact table: once for departure station and once for arrival station. |
| `dim_ticket` | Dimension | `ticket_id` | — | Ticket product catalog. Describes ticket type (e.g., Advance, Anytime) and class (Standard, First). |
| `dim_payment` | Dimension | `payment_id` | — | Payment method dimension (e.g., Credit Card, Contactless, Cash). |
| `dim_purchase` | Dimension | `purchase_id` | — | Purchase channel/type dimension (e.g., Online, Ticket Office, Machine). |
| `dim_railcard` | Dimension | `railcard_id` | — | Railcard discount type held by the passenger (e.g., 16-25 Railcard, Senior, None). |
| `dim_status` | Dimension | `status_id` | — | Journey outcome status (e.g., On Time, Delayed, Cancelled) with optional delay reason. |

## Relationship Summary

- **dim_date** → **fact_tickets**: Two relationships (1..N each)
  - `purchase_date_id` — when the ticket was bought
  - `journey_date_id` — when the journey occurred
- **dim_station** → **fact_tickets**: Two relationships (1..N each)
  - `departure_station_id` — origin station
  - `arrival_station_id` — destination station
- **dim_ticket**, **dim_payment**, **dim_purchase**, **dim_railcard**, **dim_status** → **fact_tickets**: Single 1..N relationships each