"""
Configuración centralizada cargada desde variables de entorno / .env
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LM Studio
    lm_studio_url: str = "http://localhost:1234/v1"
    model_name: str = "local-model"

    # MongoDB
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "quiz_db"
    mongo_collection: str = "preguntas"

    # Generación
    default_num_questions: int = 5
    max_tokens: int | None = 8192

settings = Settings()
