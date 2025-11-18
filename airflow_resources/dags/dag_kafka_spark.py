import os

from datetime import timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.docker.operators.docker import DockerOperator
from datetime import datetime

from src.kafka_client.kafka_stream_data import stream


start_date = datetime.today() - timedelta(days=1)


default_args = {
    "owner": "airflow",
    "start_date": start_date,
    "retries": 1,  # number of retries before failing the task
    "retry_delay": timedelta(seconds=5),
}


with DAG(
    dag_id="kafka_spark_dag",
    default_args=default_args,
    schedule_interval=timedelta(days=1),
    catchup=False,
) as dag:

    kafka_stream_task = PythonOperator(
        task_id="kafka_data_stream",
        python_callable=stream,
        dag=dag,
    )

    spark_stream_task = DockerOperator(
        task_id="pyspark_consumer",
        image="rappel-conso/spark:latest",
        mount_tmp_dir=False,
        api_version="auto",
        auto_remove=False,
        user='root',
        command=(
            "/opt/spark/bin/spark-submit "
            "--conf spark.jars.ivy=/tmp "
            "--packages org.postgresql:postgresql:42.7.3,org.apache.spark:spark-sql-kafka-0-10_2.12:3.4.1 "
            "/opt/spark/work-dir/spark_streaming.py"
        ),
        docker_url='tcp://docker-proxy:2375',
        environment={
            'SPARK_LOCAL_HOSTNAME': 'localhost',
            'POSTGRES_PASSWORD': os.environ['POSTGRES_PASSWORD']
        },
        network_mode="airflow-kafka",
        dag=dag,
    )


    kafka_stream_task >> spark_stream_task