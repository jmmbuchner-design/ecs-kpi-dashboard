"""Load synthetic orders and calculate dashboard results."""

import csv
from contextlib import nullcontext
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd


SALES_CSV = Path(__file__).resolve().parent / "data" / "sales.csv"
REQUIRED_COLUMNS = ("order_id", "days_ago", "category", "region", "revenue")
ALL_REGIONS = "All regions"
REGIONS = ("Bavaria", "North Rhine-Westphalia", "Hesse", "Berlin")
CATEGORIES = ("Supplements", "Sportswear", "Equipment", "Accessories")
MAX_ORDER_REVENUE = Decimal("350.00")
MAX_TOTAL_CENTS = 2**63 - 1


def berlin_today():
    return datetime.now(ZoneInfo("Europe/Berlin")).date()


def read_sales_csv(csv_source):
    """Check the header and record widths before handing values to Pandas."""
    source = (
        nullcontext(csv_source)
        if hasattr(csv_source, "read")
        else open(csv_source, encoding="utf-8", newline="")
    )
    try:
        with source as csv_file:
            reader = csv.reader(csv_file, strict=True)
            header = next(reader, None)
            if header is None:
                raise ValueError("The sales CSV is empty.")
            if tuple(header) != REQUIRED_COLUMNS:
                raise ValueError(f"The sales CSV header must be: {', '.join(REQUIRED_COLUMNS)}.")
            rows = []
            for row in reader:
                if len(row) != len(REQUIRED_COLUMNS):
                    raise ValueError(
                        f"CSV record ending on line {reader.line_num} must have "
                        f"{len(REQUIRED_COLUMNS)} fields, found {len(row)}."
                    )
                rows.append(row)
    except csv.Error as error:
        raise ValueError(f"Invalid CSV near line {reader.line_num}: {error}.") from error
    if not rows:
        raise ValueError("The sales CSV contains no orders.")
    return pd.DataFrame(rows, columns=REQUIRED_COLUMNS, dtype="string")


def load_sales(reference_date, csv_source=SALES_CSV):
    """Validate the values and convert relative days to dates and EUR to cents."""
    orders = read_sales_csv(csv_source)

    for column in ("order_id", "days_ago"):
        if not orders[column].str.fullmatch(r"[1-9][0-9]*", na=False).all():
            raise ValueError(f"The {column} column must contain positive whole numbers.")
        orders[column] = orders[column].astype("int64")
    if not orders["order_id"].is_unique:
        raise ValueError("The sales CSV contains duplicate order IDs.")
    if not orders["days_ago"].between(1, 90).all():
        raise ValueError("The days_ago column must be between 1 and 90.")
    if not orders["category"].isin(CATEGORIES).all() or not orders["region"].isin(REGIONS).all():
        raise ValueError("The sales CSV contains a missing or unknown category or region.")
    if not orders["revenue"].str.fullmatch(r"[0-9]+\.[0-9]{2}", na=False).all():
        raise ValueError("The revenue column must contain EUR amounts with two decimal places.")

    amounts = orders.pop("revenue").map(Decimal)
    if (amounts <= 0).any():
        raise ValueError("The sales CSV must contain positive revenue amounts.")
    if (amounts > MAX_ORDER_REVENUE).any():
        raise ValueError(f"Revenue per order must not exceed EUR {MAX_ORDER_REVENUE:.2f}.")
    # Python integers cannot overflow. Check the full sum before Pandas groups any positive subset.
    cents = [int(amount * 100) for amount in amounts]
    if sum(cents) > MAX_TOTAL_CENTS:
        raise ValueError("Total sales revenue exceeds the supported range for exact cent totals.")
    orders["revenue_cents"] = cents
    orders["date"] = pd.Timestamp(reference_date) - pd.to_timedelta(orders["days_ago"], unit="D")
    return orders


def filter_region(orders, region):
    if region == ALL_REGIONS:
        return orders
    return orders.loc[orders["region"].eq(region)]


def completed_days(reference_date, day_count):
    yesterday = pd.Timestamp(reference_date) - pd.Timedelta(days=1)
    return pd.date_range(end=yesterday, periods=day_count, freq="D", name="date")


def filter_dates(orders, start_date, end_date):
    return orders.loc[orders["date"].between(start_date, end_date)]


def calculate_kpis(orders):
    revenue = Decimal(int(orders["revenue_cents"].sum())) / 100
    order_count = len(orders)
    average_order_value = revenue / order_count if order_count else Decimal(0)
    return revenue, order_count, average_order_value


def daily_revenue(orders, dates):
    totals = orders.groupby("date")["revenue_cents"].sum().reindex(dates, fill_value=0)
    return totals.div(100).rename("revenue_eur").reset_index()


def category_revenue(orders):
    totals = orders.groupby("category")["revenue_cents"].sum().reindex(CATEGORIES, fill_value=0)
    totals = totals.sort_values(ascending=False, kind="stable")
    return totals.div(100).rename("revenue_eur").reset_index()
