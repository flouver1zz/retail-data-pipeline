CREATE TABLE IF NOT EXISTS daily_sales (
    sale_date DATE PRIMARY KEY,
    orders_count INTEGER,
    total_revenue NUMERIC(12, 2),
    avg_order_value NUMERIC(12, 2)
);

CREATE TABLE IF NOT EXISTS sales_by_category (
    sale_date DATE,
    category TEXT,
    orders_count INTEGER,
    total_revenue NUMERIC(12, 2),
    PRIMARY KEY (sale_date, category)
);
