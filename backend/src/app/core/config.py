
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    APP_NAME: str = "Knowly AI"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Gemini configuration
    GOOGLE_API_KEY: str
    GEMINI_MODEL: str = "gemini-2.5-flash"
    LLM_TEMPERATURE: float = 0.3

    # Ollama configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"

    # ChromaDB configuration
    CHROMA_PATH: str = "./chroma_db"
    CHROMA_COLLECTION: str = "knowly_documents"

    # Document storage
    UPLOAD_DIR: str = "./uploads"

    # MySQL configuration
    DATABASE_URL: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()