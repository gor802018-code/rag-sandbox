from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseSettings):
    """Настройки подключения к базе данных"""

    URL: str = "postgresql://user:password@localhost:5433/sandbox"

    model_config = SettingsConfigDict(env_prefix="DB__")


class LLMSettings(BaseSettings):
    """Настройки LLM (Ollama)"""

    MODEL: str = "qwen2.5:1.5b"
    TEMPERATURE: float = 0.1
    BASE_URL: str = "http://localhost:11434"

    model_config = SettingsConfigDict(env_prefix="LLM__")


class SearchSettings(BaseSettings):
    """Настройки поиска"""

    MIN_SCORE_THRESHOLD: float = 0.8

    model_config = SettingsConfigDict(env_prefix="SEARCH__")


class EmbeddingSettings(BaseSettings):
    """Настройки эмбеддингов"""

    MODEL_NAME: str = "intfloat/multilingual-e5-small"

    model_config = SettingsConfigDict(env_prefix="EMBEDDING__")


class ParserSettings(BaseSettings):
    """Настройки парсера"""

    MIN_PRICE: int = 10000
    USE_LLM_FILTER: bool = False

    model_config = SettingsConfigDict(env_prefix="PARSER__")

    REGION: str = "moskva"

    LIMIT: int = 20


class SchemaSettings(BaseSettings):
    """Настройки схем"""

    APARTMENT_DESCRIPTION_MAX_LENGTH: int = 1000

    model_config = SettingsConfigDict(env_prefix="SCHEMA__")


class Settings(BaseSettings):
    DATABASE: DatabaseSettings = DatabaseSettings()
    LLM: LLMSettings = LLMSettings()
    SEARCH: SearchSettings = SearchSettings()
    EMBEDDING: EmbeddingSettings = EmbeddingSettings()
    PARSER: ParserSettings = ParserSettings()
    SCHEMA: SchemaSettings = SchemaSettings()

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


# Глобальный объект настроек
settings = Settings()
