from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# Загружаем переменные из .env файла
load_dotenv()

class Settings(BaseSettings):
    """Класс для хранения настроек приложения"""

    # Настройки базы данных

    # Берем url базы из .env, если нет используем дефолтный
    DATABASE_URL:str = "postgresql://user:password@localhost:5433/sandbox"


    # Настройки LLM (Ollama)
    OLLAMA_MODEL: str = "qwen2.5:1.5b"
    LLM_TEMPERATURE_MODEL: float = 0.1

    # Настройки поиска
    MIN_SCORE_THRESHOLD: float = 0.8

    # Настройки эмбеддингов
    EMBEDDING_MODEL_NAME: str = "intfloat/multilingual-e5-small"

    BASE_URL:str = "http://localhost:11434"

    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8')

# Создаем глобальный объект настроек

settings = Settings()