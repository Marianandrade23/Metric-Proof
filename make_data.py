"""Make the practice data: a small, made-up factory that sells bike parts.

Everything here is invented. The same seed always gives the same files.

    python make_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

DATA = Path(__file__).parent / "data"

# I choose this number on purpose: cancelled orders are worth about 7% of real
# revenue, so forgetting to leave them out makes revenue look about 7% too high.
CANCELLED_SHARE = 0.07

REGIONS = ["North", "South", "East", "West"]
PRODUCTS = [
    # name, category, unit cost, list price, normal scrap rate
    ("Alloy Frame", "Frames", 110.0, 210.0, 0.05),
    ("Carbon Frame", "Frames", 320.0, 610.0, 0.09),
    ("Road Wheel", "Wheels", 45.0, 95.0, 0.03),
    ("Trail Wheel", "Wheels", 58.0, 120.0, 0.04),
    ("Disc Brake", "Brakes", 18.0, 42.0, 0.02),
    ("Rim Brake", "Brakes", 9.0, 22.0, 0.015),
    ("Comfort Saddle", "Saddles", 14.0, 35.0, 0.025),
    ("Race Saddle", "Saddles", 26.0, 70.0, 0.035),
]


def write(name, header, rows):
    with open(DATA / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    rng = random.Random(17)
    DATA.mkdir(exist_ok=True)

    customers = [(i, f"Bike Shop {i:02d}", rng.choice(REGIONS)) for i in range(1, 61)]
    products = [(i, n, cat, cost) for i, (n, cat, cost, _, _) in enumerate(PRODUCTS, 1)]

    orders, items, worth = [], [], {}
    for order_id in range(1001, 1801):
        ordered = date(2024, 7, 1) + timedelta(days=rng.randrange(549))  # to 2025-12-31
        promised = ordered + timedelta(days=rng.randint(5, 14))
        delivered = promised + timedelta(days=rng.choice([-3, -2, -1, 0, 0, 0, 1, 4]))
        orders.append([order_id, rng.randint(1, 46), ordered, promised, delivered, "DELIVERED"])
        worth[order_id] = 0
        for line, product_id in enumerate(rng.sample(range(1, 9), rng.randint(1, 4)), 1):
            quantity = rng.randint(1, 20)
            price = PRODUCTS[product_id - 1][3]
            discount = rng.choice([0, 0, 0, 0.05, 0.10, 0.15])
            items.append((order_id, line, product_id, quantity, price, discount))
            worth[order_id] += quantity * price * (1 - discount)

    # Cancel random orders, year by year, until they reach the share chosen above.
    for year in (2024, 2025):
        group = [o for o in orders if o[2].year == year]
        rng.shuffle(group)
        total = sum(worth[o[0]] for o in group)
        cancelled = 0
        for order in group:
            after = cancelled + worth[order[0]]
            if after / (total - after) <= CANCELLED_SHARE:
                order[4], order[5] = None, "CANCELLED"
                cancelled = after

    # Shops 47 to 50 have only one order each, and it was cancelled, so they are
    # not active customers. Shops 51 to 60 have not ordered anything yet.
    cancelled_2025 = [o for o in orders if o[2].year == 2025 and o[5] == "CANCELLED"]
    for shop, order in zip(range(47, 51), cancelled_2025):
        order[1] = shop

    # Test runs (trying out a new machine setting) throw away much more material.
    runs = []
    for run_id in range(1, 401):
        product_id = rng.randint(1, 8)
        run_type = "TEST" if rng.random() < 0.10 else "PRODUCTION"
        started = rng.randint(20, 60) if run_type == "TEST" else rng.randint(50, 500)
        rate = 0.40 if run_type == "TEST" else PRODUCTS[product_id - 1][4]
        scrapped = sum(rng.random() < rate for _ in range(started))
        day = date(2024, 7, 1) + timedelta(days=rng.randrange(549))
        runs.append((run_id, product_id, day, run_type, started, scrapped))

    write("customers", ["customer_id", "customer_name", "region"], customers)
    write("products", ["product_id", "product_name", "category", "unit_cost"], products)
    write("orders", ["order_id", "customer_id", "order_date", "promised_date",
                     "delivered_date", "status"], orders)
    write("order_items", ["order_id", "line_number", "product_id", "quantity",
                          "unit_price", "discount"], items)
    write("production_runs", ["run_id", "product_id", "run_date", "run_type",
                              "units_started", "units_scrapped"], runs)
    print(f"Wrote {len(orders)} orders and {len(runs)} production runs to {DATA}")


if __name__ == "__main__":
    main()
