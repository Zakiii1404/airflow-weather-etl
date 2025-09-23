from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from datetime import datetime, timedelta
import requests

# Config API
API_KEY = "6ba30c6dfa1da8546a36ee59805914cc"
CITY = "Ho Chi Minh City"
URL = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"

# Hàm gọi API và trả về dữ liệu
def extract_weather_data():
    response = requests.get(URL)
    data = response.json()
    return {
        "city": CITY,
        "temperature": data["main"]["temp"],
        "description": data["weather"][0]["description"],
    }

# Hàm load dữ liệu vào Postgres
def load_weather_data(**kwargs):
    from airflow.providers.postgres.hooks.postgres import PostgresHook
    hook = PostgresHook(postgres_conn_id="postgre_weather")
    conn = hook.get_conn()
    cursor = conn.cursor()

    # Lấy data từ XCom
    weather = kwargs['ti'].xcom_pull(task_ids='extract_task')

    cursor.execute("""
        INSERT INTO weather_data (city, temperature, description)
        VALUES (%s, %s, %s)
    """, (weather["city"], weather["temperature"], weather["description"]))

    conn.commit()
    cursor.close()
    conn.close()

# Default args
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# Định nghĩa DAG
with DAG(
    'weather_api_dag',
    default_args=default_args,
    description='ETL weather data from API to Postgres',
    schedule=timedelta(hours=1),  # chạy mỗi 1 tiếng
    start_date=datetime(2025, 9, 22),
    catchup=False,
    tags=["ETL", "weather"],
) as dag:

    # Task 1: Tạo table nếu chưa có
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

    # Task 2: Lấy dữ liệu từ API
    extract_task = PythonOperator(
        task_id="extract_task",
        python_callable=extract_weather_data,
    )

    # Task 3: Load vào Postgres
    load_task = PythonOperator(
        task_id="load_task",
        python_callable=load_weather_data,
    )

    # Thứ tự chạy
    create_table >> extract_task >> load_task