#!/usr/bin/env python3
"""
Generate UK Train Rides Star Schema ERD diagram.
Uses matplotlib for rendering (no extra install required).
Outputs both PNG and SVG formats.
"""

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.text import Text
import os
from pathlib import Path

# Get script directory and compute output paths
SCRIPT_DIR = Path(__file__).parent.resolve()
OUTPUT_DIR = SCRIPT_DIR
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Star schema table definitions - more compact layout
# fact_tickets in CENTER, dimensions around it
# Coordinates are in data units; each unit ≈ 1 inch at 100 DPI
tables = [
    {
        "name": "fact_tickets",
        "x": 6, "y": 5,
        "width": 12, "height": 11,
        "color": "#4A90E2",  # Blue for fact
        "columns": [
            ("transaction_id", "PK", "INT"),
            ("purchase_date_id", "FK", "INT"),
            ("journey_date_id", "FK", "INT"),
            ("departure_station_id", "FK", "INT"),
            ("arrival_station_id", "FK", "INT"),
            ("ticket_id", "FK", "INT"),
            ("payment_id", "FK", "INT"),
            ("purchase_id", "FK", "INT"),
            ("railcard_id", "FK", "INT"),
            ("status_id", "FK", "INT"),
            ("departure_time", "TIME", None),
            ("arrival_time", "TIME", None),
            ("actual_arrival_time", "TIME", None),
            ("price", "DECIMAL(10,2)", None),
            ("delay_minutes", "DECIMAL(5,2)", None),
            ("refund_requested", "BOOLEAN", None),
        ]
    },
    {
        "name": "dim_date",
        "x": 0.5, "y": 1,
        "width": 4.5, "height": 3.5,
        "color": "#7ED321",
        "columns": [
            ("date_id", "PK", "INT"),
            ("full_date", "DATE", None),
            ("day_name", "VARCHAR(10)", None),
            ("month_num", "INT", None),
            ("month_name", "VARCHAR(10)", None),
            ("is_weekend", "BOOLEAN", None),
        ]
    },
    {
        "name": "dim_station",
        "x": 11.5, "y": 1,
        "width": 4.5, "height": 2.2,
        "color": "#7ED321",
        "columns": [
            ("station_id", "PK", "INT"),
            ("station_name", "VARCHAR(100)", None),
        ]
    },
    {
        "name": "dim_ticket",
        "x": 0.5, "y": 6,
        "width": 4.5, "height": 2.5,
        "color": "#7ED321",
        "columns": [
            ("ticket_id", "PK", "INT"),
            ("ticket_type", "VARCHAR(50)", None),
            ("ticket_class", "VARCHAR(20)", None),
        ]
    },
    {
        "name": "dim_payment",
        "x": 0.5, "y": 10,
        "width": 4.5, "height": 2.2,
        "color": "#7ED321",
        "columns": [
            ("payment_id", "PK", "INT"),
            ("payment_method", "VARCHAR(30)", None),
        ]
    },
    {
        "name": "dim_purchase",
        "x": 6, "y": 10,
        "width": 4.5, "height": 2.2,
        "color": "#7ED321",
        "columns": [
            ("purchase_id", "PK", "INT"),
            ("purchase_type", "VARCHAR(20)", None),
        ]
    },
    {
        "name": "dim_railcard",
        "x": 11.5, "y": 5,
        "width": 4.5, "height": 2.2,
        "color": "#7ED321",
        "columns": [
            ("railcard_id", "PK", "INT"),
            ("railcard_name", "VARCHAR(30)", None),
        ]
    },
    {
        "name": "dim_status",
        "x": 11.5, "y": 8,
        "width": 4.5, "height": 2.8,
        "color": "#7ED321",
        "columns": [
            ("status_id", "PK", "INT"),
            ("journey_status", "VARCHAR(20)", None),
            ("reason_for_delay", "VARCHAR(50)", None),
        ]
    },
]

# Relationship labels
# dim_date connects to fact_tickets twice: purchase and journey
# dim_station connects to fact_tickets twice: departure and arrival

def draw_table(ax, table, is_fact=False):
    """Draw a table box with columns."""
    x, y, w, h = table["x"], table["y"], table["width"], table["height"]
    color = table["color"]

    # Draw the main box (light fill with colored border)
    rect = patches.Rectangle((x, y), w, h, linewidth=2,
                             edgecolor=color, facecolor='#F8F9FA', zorder=3)
    ax.add_patch(rect)

    # Draw title bar at top (colored)
    title_rect = patches.Rectangle((x, y + h - 0.5), w, 0.5,
                                   linewidth=0, facecolor=color, zorder=3)
    ax.add_patch(title_rect)
    ax.text(x + w/2, y + h - 0.25, table["name"],
            ha='center', va='center', fontsize=10, fontweight='bold', color='white', zorder=4)

    # Draw column headers
    col_y = y + h - 0.9
    ax.text(x + 0.1, col_y, "Column", fontsize=7, fontweight='bold',
            color='#333333', zorder=4)
    ax.text(x + 2.0, col_y, "Type", fontsize=7, fontweight='bold',
            color='#333333', zorder=4)
    ax.text(x + 3.8, col_y, "Key", fontsize=7, fontweight='bold',
            color='#333333', zorder=4)

    # Draw columns
    for i, (col_name, col_type, is_key) in enumerate(table["columns"]):
        col_x = x + 0.1
        row_y = col_y - 0.3 - i * 0.28

        # Column name
        ax.text(col_x, row_y, col_name, fontsize=6,
                va='top', ha='left', zorder=4,
                fontfamily='monospace', color='#333333')

        # Type
        type_x = x + 2.0
        ax.text(type_x, row_y, col_type, fontsize=6,
                va='top', ha='left', zorder=4,
                fontfamily='monospace', color='#333333')

        # Key marker
        key_x = x + 3.8
        if is_key == "PK":
            ax.text(key_x, row_y, "PK", fontsize=5.5,
                    ha='center', va='center', zorder=4,
                    color='white', fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.1', facecolor=color, edgecolor='none'))
        elif is_key == "FK":
            ax.text(key_x, row_y, "FK", fontsize=5.5,
                    ha='center', va='center', zorder=4,
                    color='white', fontweight='bold',
                    bbox=dict(boxstyle='round,pad=0.1', facecolor='#FF9800', edgecolor='none'))


def draw_relationship(ax, x1, y1, x2, y2, label):
    """Draw a relationship line with arrow and label."""
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle='<->', color='#666666',
                               linewidth=1.5, shrinkA=5, shrinkB=5),
                zorder=1)
    # Add label at midpoint
    mx = (x1 + x2) / 2
    my = (y1 + y2) / 2
    ax.text(mx, my, label, fontsize=6.5, ha='center', va='center',
            bbox=dict(boxstyle='round,pad=0.15', facecolor='white',
                      edgecolor='#CCCCCC', linewidth=0.5),
            zorder=3)


def main():
    fig, ax = plt.subplots(figsize=(18, 12))
    ax.set_xlim(-0.5, 17)
    ax.set_ylim(0, 13)
    ax.axis('off')

    # Title
    ax.text(8, 12.5, 'UK Train Rides - Star Schema',
            ha='center', fontsize=18, fontweight='bold', color='#333333')

    # Legend elements (bottom left, in axes coords)
    ax.text(0.02, 0.02, 'Legend:', fontsize=10, fontweight='bold', color='#333333', transform=ax.transAxes)
    ax.text(0.10, 0.02, '■ Fact Table', fontsize=9, color='#4A90E2', transform=ax.transAxes)
    ax.text(0.25, 0.02, '■ Dimension', fontsize=9, color='#7ED321', transform=ax.transAxes)
    ax.text(0.40, 0.02, 'PK = Primary Key', fontsize=8, color='#666666', transform=ax.transAxes)
    ax.text(0.55, 0.02, 'FK = Foreign Key', fontsize=8, color='#FF9800', transform=ax.transAxes)

    # Draw fact table in center
    draw_table(ax, tables[0], is_fact=True)

    # Draw dimension tables
    for t in tables[1:]:
        draw_table(ax, t)

    # Draw relationships
    fd = tables[0]  # fact_tickets
    dd = tables[1]  # dim_date
    sd = tables[2]  # dim_station
    td = tables[3]  # dim_ticket
    pd = tables[4]  # dim_payment
    pchd = tables[5]  # dim_purchase
    rid = tables[6]  # dim_railcard
    sd2 = tables[7]  # dim_status

    # dim_date (top-left) -> fact_tickets: purchase_date_id (left side) & journey_date_id (right side)
    draw_relationship(ax,
                      dd["x"] + dd["width"]/2, dd["y"] + dd["height"],
                      fd["x"], fd["y"] + fd["height"] * 0.8,
                      "1..N (purchase)")

    draw_relationship(ax,
                      dd["x"] + dd["width"]/2, dd["y"] + dd["height"],
                      fd["x"] + fd["width"], fd["y"] + fd["height"] * 0.8,
                      "1..N (journey)")

    # dim_station (top-right) -> fact_tickets: departure (left) & arrival (right)
    draw_relationship(ax,
                      sd["x"] + sd["width"]/2, sd["y"] + sd["height"],
                      fd["x"], fd["y"] + fd["height"] * 0.55,
                      "1..N (departure)")

    draw_relationship(ax,
                      sd["x"] + sd["width"]/2, sd["y"] + sd["height"],
                      fd["x"] + fd["width"], fd["y"] + fd["height"] * 0.55,
                      "1..N (arrival)")

    # dim_ticket (left) -> fact_tickets
    draw_relationship(ax,
                      td["x"] + td["width"]/2, td["y"] + td["height"],
                      fd["x"], fd["y"] + fd["height"] * 0.3,
                      "1..N")

    # dim_payment (bottom-left) -> fact_tickets
    draw_relationship(ax,
                      pd["x"] + pd["width"]/2, pd["y"] + pd["height"],
                      fd["x"] + fd["width"] * 0.2, fd["y"],
                      "1..N")

    # dim_purchase (bottom-center) -> fact_tickets
    draw_relationship(ax,
                      pchd["x"] + pchd["width"]/2, pchd["y"] + pchd["height"],
                      fd["x"] + fd["width"] * 0.5, fd["y"],
                      "1..N")

    # dim_railcard (right) -> fact_tickets
    draw_relationship(ax,
                      rid["x"] + rid["width"]/2, rid["y"] + rid["height"],
                      fd["x"] + fd["width"], fd["y"] + fd["height"] * 0.3,
                      "1..N")

    # dim_status (right) -> fact_tickets
    draw_relationship(ax,
                      sd2["x"] + sd2["width"]/2, sd2["y"] + sd2["height"],
                      fd["x"] + fd["width"], fd["y"] + fd["height"] * 0.7,
                      "1..N")

    # Save figures (no tight_layout - it breaks with manual positioning)
    png_path = OUTPUT_DIR / 'star_schema.png'
    svg_path = OUTPUT_DIR / 'star_schema.svg'
    plt.savefig(png_path, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.savefig(svg_path, dpi=300, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()

    print(f"Generated {png_path} (300 dpi)")
    print(f"Generated {svg_path} (300 dpi)")


if __name__ == "__main__":
    main()