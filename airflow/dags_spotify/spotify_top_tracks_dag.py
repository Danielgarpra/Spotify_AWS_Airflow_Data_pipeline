from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
from spotify_utils import get_access_token, get_top_tracks, save_tracks_s3

def task_get_token(**kwargs):
    token = get_access_token()
    kwargs["ti"].xcom_push(key="SPOTIFY_TOKEN", value=token)

def task_get_tracks(**kwargs):
    token = kwargs["ti"].xcom_pull(key="SPOTIFY_TOKEN", task_ids="get_token")
    data = get_top_tracks(token)
    kwargs["ti"].xcom_push(key="TRACKS_DATA", value=data)

def task_save_s3(**kwargs):
    data = kwargs["ti"].xcom_pull(key="TRACKS_DATA", task_ids="get_tracks")
    save_tracks_s3(data, bucket="spotify-projet-raw-eu-north-1")


default_args = {
    "owner": "data_engineering_spotify",
    "depends_on_past": False,
    "email": ["airflow@example.com"],
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="spotify_top_tracks",
    start_date=datetime(2025, 10, 1),
    default_args=default_args,
    schedule_interval="@monthly",
    catchup=False
):

    t1 = PythonOperator(task_id="get_token", python_callable=task_get_token)
    t2 = PythonOperator(task_id="get_tracks", python_callable=task_get_tracks)
    t3 = PythonOperator(task_id="save_to_s3", python_callable=task_save_s3)

    t1 >> t2 >> t3
