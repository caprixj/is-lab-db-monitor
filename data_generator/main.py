import os
import time
import random
import requests
import psycopg2
from prometheus_client import start_http_server, Counter, Gauge

DB_HOST = os.getenv("POSTGRES_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "monitoring_db")
DB_USER = os.getenv("POSTGRES_USER", "admin")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "securepassword")

AUTH_URL = os.getenv("AUTH_URL", "http://auth_service:8000")
AUTH_USER = os.getenv("AUTH_USER", "admin")
AUTH_PASS = os.getenv("AUTH_PASS", "admin123")

# Prometheus Metrics
RECORDS_INSERTED = Counter('records_inserted_total', 'Total number of records inserted into DB')
INSERT_ERRORS = Counter('insert_errors_total', 'Total number of insertion errors')
PROCESS_TIME = Gauge('last_process_time_seconds', 'Time taken to process the last batch')


def get_auth_token():
    """Authenticates with Auth Service and returns JWT token."""
    try:
        response = requests.post(
            f"{AUTH_URL}/login",
            data={"username": AUTH_USER, "password": AUTH_PASS}
        )
        if response.status_code == 200:
            return response.json().get("access_token")
        else:
            print(f"Auth failed: {response.text}")
            return None
    except Exception as e:
        print(f"Connection to Auth Service failed: {e}")
        return None


def init_db():
    """Waits for DB to be ready and creates the table."""
    while True:
        try:
            conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
            cur = conn.cursor()
            cur.execute("""
                        CREATE TABLE IF NOT EXISTS sensor_data (
                            id SERIAL PRIMARY KEY,
                            sensor_id INT,
                            temperature FLOAT,
                            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                        """)
            conn.commit()
            cur.close()
            conn.close()
            print("Database initialized successfully.")
            break
        except psycopg2.OperationalError:
            print("Database not ready yet... waiting 5s")
            time.sleep(5)


def generate_data(token):
    """Inserts random data into Postgres."""
    if not token:
        print("No token available. Skipping insertion.")
        return

    start_time = time.time()
    try:
        conn = psycopg2.connect(host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS)
        cur = conn.cursor()

        # Simulate data
        sensor_id = random.randint(1, 100)
        temp = round(random.uniform(20.0, 35.0), 2)

        cur.execute(
            "INSERT INTO sensor_data (sensor_id, temperature) VALUES (%s, %s)",
            (sensor_id, temp)
        )
        conn.commit()
        cur.close()
        conn.close()

        # Update Metrics
        RECORDS_INSERTED.inc()
        print(f"Inserted: Sensor {sensor_id}, Temp {temp}")

    except Exception as e:
        INSERT_ERRORS.inc()
        print(f"Error inserting data: {e}")
    finally:
        # Record how long this logic took
        PROCESS_TIME.set(time.time() - start_time)


if __name__ == "__main__":
    # 1. Start Metrics Server on port 8001
    print("Starting Prometheus metrics server on port 8001...")
    start_http_server(8001)

    # 2. Initialize Database
    init_db()

    # 3. Main Loop
    print("Starting data generation loop...")
    while True:
        # Re-auth periodically or just once
        token = get_auth_token()
        generate_data(token)

        # Sleep random interval (1-5 seconds)
        time.sleep(random.randint(1, 5))
