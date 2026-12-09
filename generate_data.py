"""Generate the synthetic order data for the E-Commerce KPI Dashboard."""

import csv
import random
from pathlib import Path


RANDOM_SEED = 42
ORDER_COUNT = 900
FIRST_ORDER_ID = 1001
DAY_COUNT = 90
CSV_COLUMNS = ("order_id", "days_ago", "category", "region", "revenue")
OUTPUT_PATH = Path(__file__).resolve().parent / "data" / "sales.csv"

CATEGORY_WEIGHTS = {
    "Supplements": 40,
    "Sportswear": 25,
    "Equipment": 20,
    "Accessories": 15,
}
CATEGORY_PRICE_RANGES_CENTS = {
    "Supplements": (1500, 15000),
    "Sportswear": (2500, 18000),
    "Equipment": (2000, 35000),
    "Accessories": (500, 8000),
}
REGION_WEIGHTS = {
    "Bavaria": 35,
    "North Rhine-Westphalia": 30,
    "Hesse": 20,
    "Berlin": 15,
}


def main():
    random_source = random.Random(RANDOM_SEED)

    # Reserve one order per day and one per region for yesterday.
    yesterday_regions = list(REGION_WEIGHTS)
    remaining_days = list(range(2, DAY_COUNT + 1))
    remaining_count = ORDER_COUNT - len(yesterday_regions) - len(remaining_days)
    remaining_days.extend(
        random_source.choices(range(1, DAY_COUNT + 1), k=remaining_count)
    )
    remaining_regions = random_source.choices(
        list(REGION_WEIGHTS), weights=list(REGION_WEIGHTS.values()), k=len(remaining_days)
    )
    orders = [(1, region) for region in yesterday_regions]
    orders.extend(zip(remaining_days, remaining_regions, strict=True))
    orders.sort(key=lambda order: order[0], reverse=True)

    categories = random_source.choices(
        list(CATEGORY_WEIGHTS), weights=list(CATEGORY_WEIGHTS.values()), k=ORDER_COUNT
    )

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file, lineterminator="\n")
        writer.writerow(CSV_COLUMNS)
        for order_id, ((days_ago, region), category) in enumerate(
            zip(orders, categories, strict=True), start=FIRST_ORDER_ID
        ):
            revenue_cents = random_source.randint(*CATEGORY_PRICE_RANGES_CENTS[category])
            euros, cents = divmod(revenue_cents, 100)
            writer.writerow((order_id, days_ago, category, region, f"{euros}.{cents:02d}"))


if __name__ == "__main__":
    main()
