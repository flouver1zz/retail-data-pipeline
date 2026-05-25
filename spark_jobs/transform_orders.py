import os

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    avg,
    col,
    countDistinct,
    round as spark_round,
    sum as spark_sum,
    to_date,
)


SOURCE_DB_HOST = os.getenv("SOURCE_DB_HOST", "localhost")
SOURCE_DB_PORT = os.getenv("SOURCE_DB_PORT", "15433")

ANALYTICS_DB_HOST = os.getenv("ANALYTICS_DB_HOST", "localhost")
ANALYTICS_DB_PORT = os.getenv("ANALYTICS_DB_PORT", "15434")

SOURCE_DB_URL = f"jdbc:postgresql://{SOURCE_DB_HOST}:{SOURCE_DB_PORT}/source_db"
ANALYTICS_DB_URL = f"jdbc:postgresql://{ANALYTICS_DB_HOST}:{ANALYTICS_DB_PORT}/analytics_db"


SOURCE_PROPERTIES = {
    "user": "source_user",
    "password": "source_pass",
    "driver": "org.postgresql.Driver",
}

ANALYTICS_PROPERTIES = {
    "user": "analytics_user",
    "password": "analytics_pass",
    "driver": "org.postgresql.Driver",
}


def read_table(spark: SparkSession, table_name: str):
    return spark.read.jdbc(
        url=SOURCE_DB_URL,
        table=table_name,
        properties=SOURCE_PROPERTIES,
    )


def write_table(df, table_name: str) -> None:
    df.write.jdbc(
        url=ANALYTICS_DB_URL,
        table=table_name,
        mode="overwrite",
        properties=ANALYTICS_PROPERTIES,
    )


def main() -> None:
    spark = (
        SparkSession.builder
        .appName("RetailDataPipeline")
        .config("spark.jars.packages", "org.postgresql:postgresql:42.7.3")
        .getOrCreate()
    )

    print(f"Source DB URL: {SOURCE_DB_URL}")
    print(f"Analytics DB URL: {ANALYTICS_DB_URL}")

    orders = read_table(spark, "orders")
    order_items = read_table(spark, "order_items")
    products = read_table(spark, "products")

    paid_orders = orders.filter(col("status") == "paid")

    order_items_with_amount = order_items.withColumn(
        "item_total",
        col("quantity") * col("item_price"),
    )

    full_orders = (
        paid_orders
        .join(order_items_with_amount, on="order_id", how="inner")
        .join(products, on="product_id", how="inner")
        .withColumn("sale_date", to_date(col("order_date")))
    )

    order_totals = (
        full_orders
        .groupBy("sale_date", "order_id")
        .agg(
            spark_sum("item_total").alias("order_total")
        )
    )

    daily_sales = (
        order_totals
        .groupBy("sale_date")
        .agg(
            countDistinct("order_id").alias("orders_count"),
            spark_round(spark_sum("order_total"), 2).alias("total_revenue"),
            spark_round(avg("order_total"), 2).alias("avg_order_value"),
        )
        .orderBy("sale_date")
    )

    sales_by_category = (
        full_orders
        .groupBy("sale_date", "category")
        .agg(
            countDistinct("order_id").alias("orders_count"),
            spark_round(spark_sum("item_total"), 2).alias("total_revenue"),
        )
        .orderBy("sale_date", "category")
    )

    print("Daily sales preview:")
    daily_sales.show(10, truncate=False)

    print("Sales by category preview:")
    sales_by_category.show(10, truncate=False)

    write_table(daily_sales, "daily_sales")
    write_table(sales_by_category, "sales_by_category")

    print("Analytics tables updated successfully")

    spark.stop()


if __name__ == "__main__":
    main()