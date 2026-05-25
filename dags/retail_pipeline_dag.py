from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow/project"


with DAG(
    dag_id="retail_data_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=["retail", "etl", "spark"],
) as dag:

    generate_data = BashOperator(
        task_id="generate_data",
        bash_command=f"cd {PROJECT_DIR} && python scripts/generate_data.py",
    )

    load_source_db = BashOperator(
        task_id="load_source_db",
        bash_command=f"cd {PROJECT_DIR} && python scripts/load_source_db.py",
    )

    run_spark_etl = BashOperator(
        task_id="run_spark_etl",
        bash_command=f"cd {PROJECT_DIR} && python spark_jobs/transform_orders.py",
    )

    check_data_quality = BashOperator(
        task_id="check_data_quality",
        bash_command=f"cd {PROJECT_DIR} && python scripts/check_data_quality.py",
    )

    generate_data >> load_source_db >> run_spark_etl >> check_data_quality
