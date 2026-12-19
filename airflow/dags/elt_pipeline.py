from airflow import DAG
from datetime import datetime, timedelta
from airflow.operators.bash import BashOperator
from airflow.operators.python import PythonOperator
from airflow.providers.http.sensors.http import HttpSensor
from airflow.providers.common.sql.sensors.sql import SqlSensor
import pendulum

local_tz = pendulum.timezone("Asia/Baku")
default_args = {
    "owner": "Ruslan",
    "retries": 2,
    "retry_delay": timedelta(seconds=20),
    "depends_on_past": False
}
with DAG(
    dag_id="my_elt_pipeline_Lending",
    start_date= pendulum.datetime(2026, 12, 18, tz=local_tz),
    schedule_interval='16 11 * * *',
    is_paused_upon_creation=True,
    catchup= False,
    default_args = default_args,
    tags = ["RealTime"]

) as mydag:

    oltp_to_bronze = BashOperator(
        task_id="oltp_to_bronze",
        bash_command="python3 /opt/airflow/spark_app/elt_pipeline/oltp_to_bronze.py --processing_date '{{ data_interval_start.in_timezone('Asia/Baku') }}'"
    )

    oltp_to_bronze