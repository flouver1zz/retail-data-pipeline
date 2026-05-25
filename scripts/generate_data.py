import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)


def generate_customers(count: int = 100) -> pd.DataFrame:
    cities = [
        "Moscow",
        "Saint Petersburg",
        "Kazan",
        "Sochi",
        "Novosibirsk",
        "Yekaterinburg",
    ]

    rows = []

    for customer_id in range(1, count + 1):
        registration_date = datetime(2023, 1, 1) + timedelta(
            days=random.randint(0, 700)
        )

        rows.append(
            {
                "customer_id": customer_id,
                "customer_name": f"Customer {customer_id}",
                "city": random.choice(cities),
                "registration_date": registration_date.date(),
            }
        )

    return pd.DataFrame(rows)


def generate_products(count: int = 30) -> pd.DataFrame:
    categories = [
        "Electronics",
        "Books",
        "Clothes",
        "Sport",
        "Home",
    ]

    rows = []

    for product_id in range(1, count + 1):
        rows.append(
            {
                "product_id": product_id,
                "product_name": f"Product {product_id}",
                "category": random.choice(categories),
                "price": round(random.uniform(300, 20000), 2),
            }
        )

    return pd.DataFrame(rows)


def generate_orders(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    orders_count: int = 1000,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    statuses = ["paid", "cancelled", "pending"]

    orders = []
    order_items = []

    order_item_id = 1
    customer_ids = customers["customer_id"].tolist()
    product_ids = products["product_id"].tolist()

    for order_id in range(1, orders_count + 1):
        order_date = datetime(2025, 1, 1) + timedelta(
            days=random.randint(0, 120),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
        )

        orders.append(
            {
                "order_id": order_id,
                "customer_id": random.choice(customer_ids),
                "order_date": order_date,
                "status": random.choice(statuses),
            }
        )

        items_count = random.randint(1, 5)

        for _ in range(items_count):
            product_id = random.choice(product_ids)
            product_price = products.loc[
                products["product_id"] == product_id,
                "price",
            ].iloc[0]

            quantity = random.randint(1, 4)

            order_items.append(
                {
                    "order_item_id": order_item_id,
                    "order_id": order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "item_price": product_price,
                }
            )

            order_item_id += 1

    return pd.DataFrame(orders), pd.DataFrame(order_items)


def main() -> None:
    customers = generate_customers()
    products = generate_products()
    orders, order_items = generate_orders(customers, products)

    customers.to_csv(RAW_DIR / "customers.csv", index=False)
    products.to_csv(RAW_DIR / "products.csv", index=False)
    orders.to_csv(RAW_DIR / "orders.csv", index=False)
    order_items.to_csv(RAW_DIR / "order_items.csv", index=False)

    print("Raw data generated successfully")
    print(f"customers: {len(customers)} rows")
    print(f"products: {len(products)} rows")
    print(f"orders: {len(orders)} rows")
    print(f"order_items: {len(order_items)} rows")


if __name__ == "__main__":
    main()
