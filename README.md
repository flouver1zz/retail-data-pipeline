# Retail Data Pipeline

Проект имитирует end-to-end пайплайн обработки данных интернет-магазина.

Система генерирует сырые данные о клиентах, товарах и заказах, загружает их в исходную PostgreSQL-базу, обрабатывает данные через Spark, сохраняет готовые аналитические витрины в отдельную PostgreSQL-базу, проверяет качество результата и показывает итоговые графики в Metabase. Все основные шаги пайплайна запускаются через Airflow DAG.

---

## Архитектура проекта

```text
Python Data Generator
        ↓
Source PostgreSQL
        ↓
Spark ETL
        ↓
Analytics PostgreSQL
        ↓
Metabase Dashboard

Airflow Orchestration:
generate_data → load_source_db → run_spark_etl → check_data_quality
```

---

## Что делает проект

Пайплайн выполняет следующие шаги:

1. Генерирует синтетические данные интернет-магазина.
2. Сохраняет данные в CSV-файлы.
3. Загружает CSV-файлы в исходную базу `source_db`.
4. Читает данные из `source_db` с помощью Spark.
5. Оставляет только оплаченные заказы.
6. Считает сумму товаров внутри заказов.
7. Строит аналитические витрины:
   - выручка по дням;
   - количество заказов по дням;
   - средний чек;
   - выручка по категориям.
8. Загружает результат в аналитическую базу `analytics_db`.
9. Проверяет качество итоговых данных.
10. Показывает результаты в Metabase dashboard.

---

## Технологии

- Python
- PostgreSQL
- PySpark / Apache Spark
- Apache Airflow
- Metabase
- Docker Compose
- SQL

---

## Структура проекта

```text
Retail Data Pipeline/
│
├── dags/
│   └── retail_pipeline_dag.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── docs/
│
├── scripts/
│   ├── generate_data.py
│   ├── load_source_db.py
│   ├── check_data_quality.py
│   └── run_pipeline.py
│
├── spark_jobs/
│   └── transform_orders.py
│
├── sql/
│   ├── source_schema.sql
│   └── analytics_schema.sql
│
├── docker-compose.yml
├── docker-compose.override.yml
├── Dockerfile.airflow
├── requirements.txt
├── README.md
├── .gitignore
└── .dockerignore
```

---

## Базы данных

В проекте используются три PostgreSQL-базы.

### 1. Source PostgreSQL

Исходная база с сырыми операционными данными.

Контейнер:

```text
source_postgres
```

База:

```text
source_db
```

Порт на локальной машине:

```text
localhost:15433
```

Таблицы:

```text
customers
products
orders
order_items
```

---

### 2. Analytics PostgreSQL

Аналитическая база с готовыми витринами.

Контейнер:

```text
analytics_postgres
```

База:

```text
analytics_db
```

Порт на локальной машине:

```text
localhost:15434
```

Таблицы:

```text
daily_sales
sales_by_category
```

---

### 3. Airflow PostgreSQL

Служебная база для Airflow.

Контейнер:

```text
airflow_postgres
```

Используется самим Airflow для хранения DAG runs, task states и другой служебной информации.

---

## Аналитические таблицы

### `daily_sales`

Таблица содержит дневные агрегаты продаж.

Поля:

```text
sale_date
orders_count
total_revenue
avg_order_value
```

Пример запроса:

```sql
SELECT *
FROM daily_sales
ORDER BY sale_date;
```

---

### `sales_by_category`

Таблица содержит выручку по категориям товаров.

Поля:

```text
sale_date
category
orders_count
total_revenue
```

Пример запроса:

```sql
SELECT *
FROM sales_by_category
ORDER BY sale_date, category;
```

---

## Data Quality Checks

Скрипт `scripts/check_data_quality.py` проверяет, что итоговые аналитические таблицы корректны.

Проверяются условия:

- таблица `daily_sales` не пустая;
- таблица `sales_by_category` не пустая;
- `sale_date` не содержит `NULL`;
- `total_revenue` не отрицательная;
- `orders_count` больше нуля;
- `category` не содержит `NULL`.

Если проверка не проходит, пайплайн завершается с ошибкой.

---

## Airflow

Airflow используется для оркестрации пайплайна.

DAG:

```text
retail_data_pipeline
```

Цепочка задач:

```text
generate_data
      ↓
load_source_db
      ↓
run_spark_etl
      ↓
check_data_quality
```

Airflow UI:

```text
http://localhost:8081
```

Логин:

```text
admin
```

Пароль:

```text
admin
```

---

## Metabase

Metabase используется для визуализации аналитических данных из `analytics_db`.

Metabase UI:

```text
http://localhost:3000
```

Подключение к аналитической базе внутри Docker:

```text
Host: analytics-postgres
Port: 5432
Database: analytics_db
Username: analytics_user
Password: analytics_pass
```

Важно: внутри Docker нужно использовать хост `analytics-postgres`, а не `localhost`.

---

## Dashboard

В Metabase создан dashboard:

```text
Retail Sales Dashboard
```

Он содержит графики:

```text
Daily Revenue
Daily Orders Count
Revenue by Category
Average Order Value
```

---

## Как запустить проект

### 1. Запустить Docker-контейнеры

```bash
docker compose up -d
```

После запуска должны работать контейнеры:

```text
source_postgres
analytics_postgres
airflow_postgres
airflow_webserver
airflow_scheduler
retail_metabase
```

Проверить:

```bash
docker ps
```

---

### 2. Открыть Airflow

Перейти в браузере:

```text
http://localhost:8081
```

Логин:

```text
admin
```

Пароль:

```text
admin
```

Запустить DAG:

```text
retail_data_pipeline
```

---

### 3. Проверить данные в аналитической базе

```bash
docker exec -it analytics_postgres psql -U analytics_user -d analytics_db -c "SELECT COUNT(*) FROM daily_sales;"
```

```bash
docker exec -it analytics_postgres psql -U analytics_user -d analytics_db -c "SELECT COUNT(*) FROM sales_by_category;"
```

Если количество строк больше нуля, пайплайн успешно записал данные.

---

### 4. Открыть Metabase

Перейти в браузере:

```text
http://localhost:3000
```

Открыть dashboard:

```text
Retail Sales Dashboard
```

---

## Ручной запуск пайплайна

Пайплайн можно запустить без Airflow, вручную.

Сначала установить зависимости:

```bash
python -m pip install pandas psycopg2-binary pyspark
```

Потом запустить весь пайплайн одной командой:

```bash
python scripts/run_pipeline.py
```

Или по шагам:

```bash
python scripts/generate_data.py
python scripts/load_source_db.py
python spark_jobs/transform_orders.py
python scripts/check_data_quality.py
```

---

## Примеры SQL-запросов

### Дневная выручка

```sql
SELECT
    sale_date,
    total_revenue
FROM daily_sales
ORDER BY sale_date;
```

---

### Количество заказов по дням

```sql
SELECT
    sale_date,
    orders_count
FROM daily_sales
ORDER BY sale_date;
```

---

### Средний чек по дням

```sql
SELECT
    sale_date,
    avg_order_value
FROM daily_sales
ORDER BY sale_date;
```

---

### Выручка по категориям

```sql
SELECT
    category,
    SUM(total_revenue) AS revenue
FROM sales_by_category
GROUP BY category
ORDER BY revenue DESC;
```

---

## Порты

```text
Source PostgreSQL:    localhost:15433
Analytics PostgreSQL: localhost:15434
Airflow:              localhost:8081
Metabase:             localhost:3000
```

---

## Переменные подключения

### Source DB

```text
host: localhost
port: 15433
database: source_db
user: source_user
password: source_pass
```

Внутри Docker:

```text
host: source-postgres
port: 5432
```

---

### Analytics DB

```text
host: localhost
port: 15434
database: analytics_db
user: analytics_user
password: analytics_pass
```

Внутри Docker:

```text
host: analytics-postgres
port: 5432
```

---

## Как остановить проект

```bash
docker compose down
```

Если нужно удалить также volumes с данными:

```bash
docker compose down -v
```

Осторожно: команда с `-v` удалит данные PostgreSQL, Airflow и Metabase.

---

## Текущий статус

Реализовано:

- генерация синтетических данных;
- исходная PostgreSQL-база;
- аналитическая PostgreSQL-база;
- Spark ETL;
- data quality checks;
- Airflow DAG;
- Metabase dashboard;
- запуск через Docker Compose.

---

## Возможные улучшения

В дальнейшем можно добавить:

- Kafka для имитации потоковой передачи заказов;
- HDFS как raw storage layer;
- отдельный слой bronze/silver/gold;
- сохранение Spark-результатов в Parquet;
- больше проверок качества данных;
- автоматический экспорт dashboard-скриншотов;
- CI-проверки на GitHub Actions.

---

## Краткое описание проекта для резюме

Разработал end-to-end data engineering pipeline для обработки заказов интернет-магазина. Реализовал генерацию данных, загрузку в source PostgreSQL, Spark ETL-обработку, построение аналитических витрин в отдельной PostgreSQL-базе, проверки качества данных, оркестрацию через Airflow и визуализацию результатов в Metabase.