<div align="center">

# ⚙ AIRFLOW WEATHER ETL

**A practical data pipeline workshop**

[![Python](https://img.shields.io/badge/Python-242B2D?style=flat-square&logo=python&logoColor=C5A46D)](https://www.python.org/)
[![Apache Airflow](https://img.shields.io/badge/Airflow-242B2D?style=flat-square&logo=apacheairflow&logoColor=C5A46D)](https://airflow.apache.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-242B2D?style=flat-square&logo=postgresql&logoColor=C5A46D)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-242B2D?style=flat-square&logo=docker&logoColor=C5A46D)](https://www.docker.com/)

*Extract · Transform · Load · Orchestrate*

</div>

---

## 01 — Project overview

This project demonstrates an end-to-end ETL workflow that collects current weather data from the OpenWeatherMap API, processes selected fields with Python, and stores the results in PostgreSQL.

**Pipeline flow**

`OpenWeatherMap API → Python extraction → Airflow DAG → PostgreSQL`

The DAG is scheduled to run hourly.

## 02 — Technology stack

| Component | Purpose |
|---|---|
| Python | API requests and data transformation |
| Apache Airflow | Workflow orchestration |
| PostgreSQL | Persistent data storage |
| Docker Compose | Local development environment |
| OpenWeatherMap API | Weather data source |

## 03 — Project structure

```text
airflow-weather-etl/
├── dags/
│   └── weather_dag.py
├── images/
│   ├── airflow_dag.jpg
│   └── query_result.jpg
├── .env.example
├── .gitignore
├── docker-compose.yaml
└── README.md
```

## 04 — Run locally

### Prerequisites

- Docker Desktop with Docker Compose
- An OpenWeatherMap API key

### Step 1 — Clone the repository

```bash
git clone https://github.com/Zakiii1404/airflow-weather-etl.git
cd airflow-weather-etl
```

### Step 2 — Configure environment variables

Create your local environment file:

```bash
cp .env.example .env
```

Edit `.env` and set:
- `POSTGRES_PASSWORD`: a local development password using URL-safe characters.
- `OPENWEATHER_API_KEY`: your own OpenWeatherMap API key.
- `AIRFLOW_FERNET_KEY`: a Fernet key generated for this Airflow instance.

Generate a Fernet key with Python:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Keep the Fernet key stable for this Airflow metadata database. Do not commit `.env`; it is excluded by `.gitignore`.

### Step 3 — Start the services

```bash
docker compose run --rm airflow-webserver airflow db migrate
docker compose up -d
```

### Step 4 — Create an Airflow administrator

After the webserver starts, create a local admin user:

```bash
docker compose exec airflow-webserver airflow users create \
  --username admin \
  --password change-this-local-password \
  --firstname Local \
  --lastname Admin \
  --role Admin \
  --email admin@example.com
```

Open [http://localhost:8080](http://localhost:8080) and sign in with the credentials you just created.

### Step 5 — Configure the PostgreSQL connection

In the Airflow UI, open **Admin → Connections** and add a connection with:

| Field | Value |
|---|---|
| Connection Id | `postgre_weather` |
| Connection Type | `Postgres` |
| Host | `postgres` |
| Database (Schema) | `POSTGRES_DB` from `.env` |
| Username | `POSTGRES_USER` from `.env` |
| Password | `POSTGRES_PASSWORD` from `.env` |
| Port | `5432` |

These credentials are for this local demo only. Do not reuse them in a production environment.

### Step 6 — Trigger the DAG

1. Find `weather_api_dag` in the Airflow DAG list.
2. Enable the DAG.
3. Trigger it manually or wait for its hourly schedule.
4. Check the task logs if a run fails.

## 05 — Inspect the output

The DAG creates a `weather_data` table and inserts:

| Column | Description |
|---|---|
| `id` | Auto-incrementing record identifier |
| `city` | City queried by the DAG |
| `temperature` | Temperature in Celsius |
| `description` | Weather description |
| `ts` | Insert timestamp |

Query the table:

```bash
docker compose exec postgres sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT * FROM weather_data ORDER BY ts DESC;"'
```

## 06 — Screenshots

### Airflow DAG

![Airflow DAG](images/airflow_dag.jpg)

### PostgreSQL query result

![PostgreSQL query result](images/query_result.jpg)

## 07 — What this project demonstrates

- Building an Airflow DAG with task dependencies.
- Calling an external REST API with Python.
- Passing task output through Airflow XCom.
- Loading records into PostgreSQL with `PostgresHook`.
- Running a multi-service local environment with Docker Compose.
- Keeping API credentials outside the source code.

## 08 — Security notes

- Keep real credentials in your local `.env` file only.
- Never commit `.env` or paste API keys into source code.
- The Compose setup is for local development, not production deployment.
- If an API key has ever been committed to a public repository, revoke it and generate a replacement. Removing it from the latest code does not invalidate the old key.

---

<div align="center">

**Built by Phạm Hoàng Gia Bảo**

*Workshop note · Data Engineering practice project*

</div>
