import os

import psycopg2


DB_CONFIG = {
    "host": os.getenv("ANALYTICS_DB_HOST", "localhost"),
    "port": int(os.getenv("ANALYTICS_DB_PORT", "15434")),
    "dbname": "analytics_db",
    "user": "analytics_user",
    "password": "analytics_pass",
}


def run_check(cursor, check_name: str, query: str) -> None:
    cursor.execute(query)
    result = cursor.fetchone()[0]

    if result:
        raise ValueError(f"Data quality check failed: {check_name}")

    print(f"Passed: {check_name}")


def main() -> None:
    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cursor:
            run_check(
                cursor,
                "daily_sales table is not empty",
                """
                SELECT COUNT(*) = 0
                FROM daily_sales;
                """,
            )

            run_check(
                cursor,
                "sales_by_category table is not empty",
                """
                SELECT COUNT(*) = 0
                FROM sales_by_category;
                """,
            )

            run_check(
                cursor,
                "daily_sales has no NULL sale_date",
                """
                SELECT COUNT(*) > 0
                FROM daily_sales
                WHERE sale_date IS NULL;
                """,
            )

            run_check(
                cursor,
                "daily_sales has no negative revenue",
                """
                SELECT COUNT(*) > 0
                FROM daily_sales
                WHERE total_revenue < 0;
                """,
            )

            run_check(
                cursor,
                "daily_sales has positive orders_count",
                """
                SELECT COUNT(*) > 0
                FROM daily_sales
                WHERE orders_count <= 0;
                """,
            )

            run_check(
                cursor,
                "sales_by_category has no NULL sale_date",
                """
                SELECT COUNT(*) > 0
                FROM sales_by_category
                WHERE sale_date IS NULL;
                """,
            )

            run_check(
                cursor,
                "sales_by_category has no NULL category",
                """
                SELECT COUNT(*) > 0
                FROM sales_by_category
                WHERE category IS NULL;
                """,
            )

            run_check(
                cursor,
                "sales_by_category has no negative revenue",
                """
                SELECT COUNT(*) > 0
                FROM sales_by_category
                WHERE total_revenue < 0;
                """,
            )

        print("All data quality checks passed")

    finally:
        conn.close()


if __name__ == "__main__":
    main()