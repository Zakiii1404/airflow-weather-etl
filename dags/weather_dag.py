import os
from datetime import datetime, timedelta

import requests
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from airflow.providers.postgres.operators.postgres import PostgresOperator

CITY = "Ho Chi Minh City"
WEATHER_API_URL = "https://api.openweathermap.org/data/2.5/weather"


def extract_weather_data():
    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENWEATHER_API_KEY is not set. Add it to your local .env file "
            "and pass it to the Airflow containers."
        )

    try:
        response = requests.get(
            WEATHER_API_URL,
            params={"q": CITY, "appid": api_key, "units": "metric"},
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        raise RuntimeError("The OpenWeatherMap request failed. Check connectivity and API configuration.") from None

    return {
        "city": CITY,
        "temperature": data["main"]["temp"],
        "description": data["weather"][0]["description"],
    }


def load_weather_data(**kwargs):
    weather = kwargs["ti"].xcom_pull(task_ids="extract_task")
    if not weather:
        raise ValueError("No weather payload was received from extract_task.")

    hook = PostgresHook(postgres_conn_id="postgre_weather")
    hook.run(
        """
        INSERT INTO weather_data (city, temperature, description)
        VALUES (%s, %s, %s)
        """,
        parameters=(weather["city"], weather["temperature"], weather["description"]),
    )


default_args = {
    "owner": "airflow",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    "weather_api_dag",
    default_args=default_args,
    description="ETL weather data from OpenWeatherMap to PostgreSQL",
    schedule=timedelta(hours=1),
    start_date=datetime(2025, 9, 22),
    catchup=False,
    tags=["ETL", "weather"],
) as dag:
    create_table = PostgresOperator(
        task_id="create_table",
        postgres_conn_id="postgre_weather",
        sql="""
        CREATE TABLE IF NOT EXISTS weather_data (
            id SERIAL PRIMARY KEY,
            city VARCHAR(50),
            temperature FLOAT,
            description VARCHAR(100),
            ts TIMESTAMP DEFAULT NOW()
        );
        """,
    )

    extract_task = PythonOperator(
        task_id="extract_task",
        python_callable=extract_weather_data,
    )

    load_task = PythonOperator(
        task_id="load_task",
        python_callable=load_weather_data,
    )

    create_table >> extract_task >> load_task
