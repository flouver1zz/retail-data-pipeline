import os
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values


RAW_DIR = Path("data/raw")


DB_CONFIG = {
    "host": os.getenv("SOURCE_DB_HOST", "localhost"),
    "port": int(os.getenv("SOURCE_DB_PORT", "15433")),
    "dbname": "source_db",
    "user": "source_user",
    "password": "source_pass",
}


def clear_tables(conn) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            TRUNCATE TABLE
                order_items,
                orders,
                products,
                customers
            RESTART IDENTITY CASCADE;
            """
        )


def load_dataframe(conn, table_name: str, df: pd.DataFrame) -> None:
    columns = list(df.columns)
    values = [tuple(row) for row in df.to_numpy()]

    query = f"""
        INSERT INTO {table_name} ({", ".join(columns)})
        VALUES %s
    """

    with conn.cursor() as cur:
        execute_values(cur, query, values)


def main() -> None:
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        customers = pd.read_csv(RAW_DIR / "customers.csv")
        products = pd.read_csv(RAW_DIR / "products.csv")
        orders = pd.read_csv(RAW_DIR / "orders.csv")
        order_items = pd.read_csv(RAW_DIR / "order_items.csv")

        clear_tables(conn)

        load_dataframe(conn, "customers", customers)
        load_dataframe(conn, "products", products)
        load_dataframe(conn, "orders", orders)
        load_dataframe(conn, "order_items", order_items)

        conn.commit()

        print("Data loaded to source database successfully")
        print(f"customers: {len(customers)} rows")
        print(f"products: {len(products)} rows")
        print(f"orders: {len(orders)} rows")
        print(f"order_items: {len(order_items)} rows")

    except Exception as error:
        conn.rollback()
        print(f"Loading failed: {error}")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()