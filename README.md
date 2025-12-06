# Прикладна інформаційна система "Інформаційна Система моніторингу роботи СУБД"

### Запуск системи
```bash
docker-compose down -v && docker-compose up -d --build
```

### Доступ до сервісів

  - **Grafana Dashboard**: http://localhost:3000 (admin/admin)
  - **Prometheus**: http://localhost:9090
  - **Auth Service (Docs)**: http://localhost:8000/docs
  - **PostgreSQL**: localhost:5432 (admin/securepassword)

### Компоненти

1.  **Auth Service** - FastAPI додаток для авторизації (SQLite).
2.  **PostgreSQL** - Основна база даних для зберігання згенерованих даних.
3.  **Data Generator** - Python-скрипт, що імітує роботу користувача/сенсора, пише дані в БД та експортує метрики.
4.  **Prometheus** - Збір та зберігання метрик (Time Series DB).
5.  **Grafana** - Візуалізація метрик.

### Аутентифікація (API Endpoints)

  - `POST /login` - Вхід в систему (отримання JWT токену).
  - `GET /verify` - Перевірка валідності токену.

### Логіка роботи

1.  **Data Generator** звертається до **Auth Service** для отримання токену.
2.  Після успішної авторизації генератор починає записувати випадкові дані ("температура сенсорів") у **PostgreSQL**.
3.  **Prometheus** кожні 5 секунд опитує генератор (порт 8001) та збирає метрику `records_inserted_total`.
4.  **Grafana** відображає графіки на основі даних Prometheus.

## Команди

### Повне очищення системи

```bash
# Зупинити та видалити все разом із даними
docker-compose down -v

# Запустити заново з перезборкою контейнерів
docker-compose up -d --build
```

### Перегляд логів

```bash
# Логи всіх сервісів
docker-compose logs -f

# Логи генератора даних
docker-compose logs -f data_generator
```

### Перевірка метрик вручну

```bash
# Метрики від генератора
curl http://localhost:8001/metrics

# Статус Prometheus
curl http://localhost:9090/-/healthy
```

## Налаштування Grafana

1.  Відкрийте http://localhost:3000.
2.  Логін/пароль: `admin` / `admin`.
3.  Перейдіть у **Dashboards** -\> **New Dashboard**.
4.  Додайте новий Dashboard і використайте запит Prometheus: наприклад, `records_inserted_total`.

<!-- end list -->