# 🌤️ Airflow Weather ETL

## 📌 Giới thiệu
Dự án này minh họa cách sử dụng **Apache Airflow** để xây dựng một pipeline **ETL (Extract - Transform - Load)**:  
- **Extract**: Lấy dữ liệu thời tiết từ API OpenWeatherMap.  
- **Transform**: Trích xuất các thông tin cần thiết như thành phố, nhiệt độ, mô tả thời tiết.  
- **Load**: Lưu dữ liệu vào cơ sở dữ liệu **PostgreSQL**.  

Mục tiêu: Demo kỹ năng Data Engineering cơ bản với Airflow, Docker và Postgres.

---

## ⚙️ Công nghệ sử dụng
- [Apache Airflow](https://airflow.apache.org/)  
- [PostgreSQL](https://www.postgresql.org/)  
- [Docker & Docker Compose](https://docs.docker.com/compose/)  
- Python 3.x  
- OpenWeatherMap API  

---

## 🚀 Cách chạy project

### 1️⃣ Clone project
```bash
git clone https://github.com/Zakiii1404/airflow-weather-etl.git
cd airflow-weather-etl
```

### 2️⃣ Cấu hình API Key
- Đăng ký tài khoản tại [OpenWeatherMap](https://openweathermap.org/api) để lấy **API_KEY**.  
- Thay `API_KEY` trong file `dags/weather_dag.py` bằng key của bạn.

### 3️⃣ Khởi chạy Docker
```bash
docker-compose up -d
```

### 4️⃣ Truy cập Airflow
Mở trình duyệt và vào:  
👉 [http://localhost:8080](http://localhost:8080)  
Tài khoản mặc định:  
- Username: `admin`  
- Password: `admin`

### 5️⃣ Trigger DAG
- Vào tab **DAGs** trong Airflow UI.  
- Bật `weather_api_dag`.  
- Bấm **Trigger DAG** để chạy thử.  

### 6️⃣ Kiểm tra dữ liệu trong Postgres
```bash
docker exec -it firstproject-postgres-1 psql -U airflow -d airflow
```

Trong psql:
```sql
SELECT * FROM weather_data;
## 📊 Kết quả
Sau khi chạy pipeline, dữ liệu sẽ được lưu vào bảng `weather_data` với cấu trúc:

| id | city            | temperature | description       | ts                       |
|----|-----------------|-------------|------------------|--------------------------|
| 1  | Ho Chi Minh City| 24.8        | overcast clouds  | 2025-09-22 10:35:02.372 |

---
## 📸 Screenshots

### DAG trong Airflow UI
![Airflow DAG](images/airflow_dag.jpg)

### Kết quả dữ liệu trong PostgreSQL
![Query Result](images/query_result.jpg)

## 📖 Học được gì từ project này?
- Cách tạo DAG trong Airflow.  
- Tích hợp Airflow với PostgreSQL bằng **PostgresHook** và **PostgresOperator**.  
- Kỹ năng viết README, chuẩn bị project đưa lên GitHub portfolio.  

---

## ✨ Tác giả
👨‍💻 Thực hiện bởi Phạm Hoàng Gia Bảo
📅 Năm: 2025
