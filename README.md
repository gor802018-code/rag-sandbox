# nlp-embedding-sandbox

RAG-песочница для поиска квартир по текстовому запросу: NLP-эмбеддинги + гибридный (SQL + векторный) поиск + генерация ответа локальной LLM через Ollama.

## Возможности

- **Гибридный поиск**: запрос сначала парсится, из него извлекаются структурированные фильтры (комнаты, цена, район, площадь, этаж и т.д.) и, если они есть, выполняется точный SQL-запрос. Если фильтров нет или SQL ничего не нашёл — выполняется семантический (векторный) поиск по эмбеддингам.
- **Векторный поиск**: модель `intfloat/multilingual-e5-small` превращает текст в 384-мерные векторы, сравнение — косинусное расстояние на движке `pgvector`.
- **Демонстрационные эмбеддинги**: нет необходимости сразу парсить Авито — скрипт `run_generator.py` наполняет базу 200 синтетическими объявлениями.
- **Парсинг Авито**: сбор реальных объявлений через `avito-sdk` с фильтрацией по правилам и извлечением структурированных полей из заголовка.
- **Чат с ответом LLM**: FastAPI-эндпоинт `/chat` берёт результаты поиска, формирует контекст и генерирует ответ локальной моделью Ollama.
- **Streamlit-фронтенд**: веб-интерфейс AI-консультанта по недвижимости.

## Стек

- **Backend / API**: FastAPI, Uvicorn
- **Frontend**: Streamlit
- **БД**: PostgreSQL 16 + pgvector, SQLAlchemy 2.x, Alembic
- **Эмбеддинги**: sentence-transformers, PyTorch, `intfloat/multilingual-e5-small`
- **LLM**: Ollama (по умолчанию `qwen2.5:1.5b`) через langchain-ollama, langchain-gigachat
- **Парсинг**: avito-sdk
- **Качество**: Ruff + pre-commit, pytest, GitHub Actions CI

## Быстрый старт (Docker)

Требуется установленный локально [Ollama](https://ollama.com) (контейнер Ollama в `docker-compose.yaml` закомментирован).

```bash
# Готовим образ нужной модели LLM
ollama pull qwen2.5:1.5b

# Запуск: БД + backend + frontend
docker compose up --build
```

- Frontend (Streamlit): http://localhost:8501
- Backend (FastAPI, Swagger): http://localhost:8000/docs

## Запуск локально

Требования: Python 3.11+ и запущенный Ollama.

```bash
# 1. База данных (Postgres + pgvector)
docker compose up -d db

# 2. Виртуальное окружение и зависимости
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS
pip install -e ".[dev]"

# 3. Конфигурация
cp .env.example .env            # и отредактируйте под себя

# 4. Инициализация схемы
python init_db.py
# либо через Alembic:
# alembic upgrade head

# 5. Заполнение базы тестовыми квартирами (опционально)
python scripts/run_generator.py

# 6. Backend
uvicorn src.api.main:app --reload

# 7. Frontend (в отдельном терминале)
streamlit run frontend.py
```

Запрос к API:

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "хочу светлую студию с ремонтом"}'
```

## Конфигурация (`.env`)

Настройки читаются через Pydantic Settings с префиксами. Полный список — в `.env.example`.

| Переменная | Описание | По умолчанию |
| --- | --- | --- |
| `DB__URL` | Строка подключения к Postgres | `postgresql://user:password@localhost:5433/sandbox` |
| `LLM__MODEL` | Модель Ollama | `qwen2.5:1.5b` |
| `LLM__TEMPERATURE` | Температура генерации | `0.1` |
| `LLM__BASE_URL` | Адрес Ollama | `http://localhost:11434` |
| `SEARCH__MIN_SCORE_THRESHOLD` | Нижний порог сходства для ответа LLM | `0.8` |
| `EMBEDDING__MODEL_NAME` | Модель эмбеддингов | `intfloat/multilingual-e5-small` |
| `PARSER__MIN_PRICE` | Минимальная цена при парсинге | `10000` |
| `PARSER__USE_LLM_FILTER` | Использовать LLM-фильтр при парсинге | `False` |
| `PARSER__REGION` | Регион Авито | `moskva` |
| `PARSER__LIMIT` | Лимит парсинга | `20` |
| `SCHEMA__APARTMENT_DESCRIPTION_MAX_LENGTH` | Макс. длина описания | `1000` |

## Структура проекта

```
├── src/
│   ├── api/                # FastAPI-приложение, роуты, зависимости
│   ├── core/               # Конфигурация, ошибки, тексты промптов и сообщений
│   ├── ingestion/          # Парсер Авито, фильтры (по правилам / LLM), очистка данных
│   ├── models/             # SQLAlchemy-модели (ApartmentVector + pgvector)
│   ├── repositories/       # Слои доступа к данным (SQL и векторный поиск)
│   ├── schemas/            # Pydantic-схемы (API, чат, поиск)
│   ├── services/           # Бизнес-логика: поиск, эмбеддинги, инжест, парсер запросов
│   └── database.py         # Движок и фабрика сессий БД
├── scripts/                # Полезные скрипты (парсинг, генерация, тесты сервисов)
├── alembic/                # Миграции
├── tests/                  # Тесты (API, репозиторий, фильтры, парсер запросов)
├── data/regions.json       # Список регионов Авито
├── frontend.py             # Streamlit-фронтенд
├── docker-compose.yaml     # БД + backend + frontend (+ закомментированный Ollama)
├── init_db.py              # Создание таблиц через SQLAlchemy
└── pyproject.toml          # Зависимости и настройки проекта
```

## Как это работает (поток данных)

**Инжест (наполнение базы):**
парсинг Авито → фильтрация по правилам → извлечение структурированных полей из заголовка (комнаты, площадь, этаж) → генерация вектора (`passage: ...`) → сохранение в `apartment_vector`.

**Поиск и ответ:**
текст запроса → `QueryParser` (LLM-извлечение структурных фильтров через `with_structured_output`) → если фильтры есть — SQL-запрос, иначе — векторный поиск по эмбеддингам (`query: ...`) → фильтрация по порогу сходства → формирование контекста → генерация ответа LLM.

## Скрипты

| Скрипт | Назначение |
| --- | --- |
| `scripts/run_generator.py` | Наполняет базу 200 синтетическими квартирами |
| `scripts/run_parser_save.py` | Полный цикл: парсинг Авито → эмбеддинги → сохранение |
| `scripts/run_parser.py` | Разведочный парсинг Авито без сохранения |
| `scripts/run_query_parser.py` | Проверка извлечения фильтров из запроса |
| `scripts/run_llm.py` | Демо генерации ответа LLM напрямую |

## Тесты и линтинг

```bash
pip install -e ".[dev]"

ruff check .
pytest
```

Тест `test_chat_valid_query` обращается к Ollama и может вернуть 500, если Ollama не запущена (тест допускает оба статуса). CI (GitHub Actions) прогоняет Ruff и pytest на каждой push/PR в `main`.

## Известные замечания

- Пакет `avito-sdk` используется в коде/скриптах, но не объявлен в `pyproject.toml` — установите его отдельно перед запуском парсинга.
- В `docker-compose.yaml` для backend задаётся `OLLAMA_BASE_URL`, тогда как настройки приложения ожидают `LLM__BASE_URL`. При локальном запуске используйте `LLM__BASE_URL`, как в `.env.example`.
- Демо-эмбеддинги и генератор предназначены для песочницы — при необходимости замените на реальные данные.
