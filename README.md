# Resume AI

AI-powered сервис для парсинга, анализа и оценки резюме. Проект построен на микросервисной архитектуре.

## Архитектура

- **API Gateway** – единая точка входа, проксирование запросов и аутентификация.
- **User Service** – регистрация, аутентификация (JWT), профиль пользователя. Владеет собственной БД.
- **Resume Service** – загрузка резюме, хранение файлов, координация анализа, кэширование результатов. Владеет БД резюме и аналитики.
- **ML Inference Service** – извлечение текста из PDF/DOCX, вызов готовой ML-модели, оценка соответствия вакансии. Работает асинхронно через очередь.
- **RabbitMQ** – асинхронная шина событий между Resume и ML сервисами.
- **Redis** – кэш статусов и результатов анализа.
- **PostgreSQL** – раздельные базы для User и Resume сервисов.

Сервисы общаются синхронно через HTTP (REST) и асинхронно через RabbitMQ.

## Структура проекта

```text
resume-ai/
├── .gitignore
├── .env
├── docker-compose.yml
├── README.md
│
├── gateway/
    ├── .python-version
    ├── pyproject.toml
    ├── uv.lock
    ├── Dockerfile
    └── app/
        ├── init.py
        ├── main.py
        ├── config.py
        └── proxy.py
│
└── services/
    ├── user-service/
        ├── .python-version
        ├── pyproject.toml
        ├── uv.lock
        ├── Dockerfile
        ├── alembic.ini
        ├── alembic/
            ├── env.py
            └── versions/
        └── app/
            ├── init.py
            ├── main.py
            ├── config.py
            ├── models.py
            ├── schemas.py
            ├── repository.py
            ├── service.py
            └── router.py
    │
    ├── resume-service/
        ├── .python-version
        ├── pyproject.toml
        ├── uv.lock
        ├── Dockerfile
        ├── alembic.ini
        ├── alembic/
            ├── env.py
            └── versions/
        └── app/
            ├── init.py
            ├── main.py
            ├── config.py
            ├── models.py
            ├── schemas.py
            ├── repository.py
            ├── service.py
            ├── router.py
            ├── rabbitmq.py
            └── cache.py
    │
    └── ml-service/
        ├── .python-version
        ├── pyproject.toml
        ├── uv.lock
        ├── Dockerfile
        └── app/
            ├── init.py
            ├── main.py
            ├── config.py
            ├── consumer.py
            ├── model.py
            └── parser.py
```


## Сервисы и зоны ответственности

### 1. API Gateway
- **Порт:** 8000
- **Стек:** FastAPI, HTTPX
- **Функции:**
  - Приём всех внешних запросов.
  - Проверка JWT через User Service.
  - Проксирование запросов к User Service и Resume Service.
- **Зависимости:** User Service, Resume Service.

### 2. User Service
- **Порт:** 8001
- **Стек:** FastAPI, SQLAlchemy, Alembic, PostgreSQL
- **API:**
  - `POST /register`
  - `POST /login`
  - `GET /profile`
- **Ответственность:**
  - Хранение пользователей (email, хешированный пароль).
  - Выпуск и валидация JWT.
- **База данных:** собственная PostgreSQL `userdb`.

### 3. Resume Service
- **Порт:** 8002
- **Стек:** FastAPI, SQLAlchemy, Alembic, PostgreSQL, Redis, RabbitMQ
- **API:**
  - `POST /resumes` – загрузка резюме и описания вакансии.
  - `GET /resumes/{id}/status`
  - `GET /resumes/{id}/result`
- **Ответственность:**
  - Сохранение файлов в хранилище.
  - Публикация события `resume.uploaded` в RabbitMQ.
  - Потребление события `resume.analyzed`, обновление статуса и результата.
  - Кэширование статусов/результатов в Redis.
- **База данных:** собственная PostgreSQL `resumedb`.

### 4. ML Inference Service
- **Порт:** 8003 (только health-check)
- **Стек:** aio-pika, Transformers/PyTorch, PyPDF2, python-docx
- **Ответственность:**
  - Слушает очередь `resume.uploaded`.
  - Извлекает текст из PDF/DOCX.
  - Вызывает AI-модель для оценки резюме.
  - Публикует событие `resume.analyzed` с результатом.
- **База данных:** нет (статус обновляется через очередь).

### 5. Инфраструктура
- **PostgreSQL** – два экземпляра (user-db, resume-db) или две базы внутри одного контейнера (в учебном проекте – два отдельных контейнера).
- **RabbitMQ** – обменник `resume.events`, топики `resume.uploaded`, `resume.analyzed`.
- **Redis** – кэш для Resume Service.

---

## Быстрый старт

1. Убедитесь, что установлены Docker, Docker Compose и uv.
2. Склонируйте репозиторий:
   ```bash
   git clone git@github.com:KorabliovKirill/Resume-AI.git
   cd resume-ai
   ```
3. Запусти инфраструктуру и сервисы:
    ```bash
    docker compose up --build
    ```
4. Для локальной разработки каждого сервиса:
    ```bash
    cd services/<service>
    uv sync
    uv run main.py
    ```
5. Создай .env файл:
    ```bash
    cp .env.example .env
    ```
  Не забудь заполнить логины и пароли для локальной разработки

6. Заполни публичный и приватный JWT ключи:

  - Генерация пары ключей:
      ```bash
      openssl ecparam -genkey -name prime256v1 -noout -out jwt_private.pem
      openssl ec -in jwt_private.pem -pubout -out jwt_public.pem
      ```
  - Кодирование ключей в base64:
      ```bash
      base64 jwt_private.pem > jwt_private_base64.txt
      base64 jwt_public.pem > jwt_public_base64.txt
      ```

  Их содержимое вставить в .env в одну строку

## Используемые технологии
| Категория | Инструменты |
| ----- | ----- |
| Язык | Python 3.14+ |
| Веб-фреймворк |	FastAPI |
| База данных	| PostgreSQL (asyncpg) |
| ORM |	SQLAlchemy (асинхронный) |
| Миграции	| Alembic |
| Кэш |	Redis |
| Очередь |	RabbitMQ (aio-pika) |
| Валидация |	Pydantic v2 |
| Менеджер зависимостей |	uv |
| Контейнеризация |	Docker, Docker Compose |
| ML |	Hugging Face Transformers, PyTorch |
| Парсинг файлов |	PyPDF2, python-docx |
| Тестирование |	pytest, pytest-asyncio |