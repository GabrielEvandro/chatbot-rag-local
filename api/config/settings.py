import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DB_URL: str = os.getenv(
        "DB_URL", "postgresql://chatbot_user:chatbot_pass@postgres:5432/chatbot_db"
    )
    OLLAMA_URL: str = os.getenv("OLLAMA_URL", "http://ollama:11434")
    SCRAPE_URL: str = os.getenv(
        "SCRAPE_URL", "https://pt.wikipedia.org/wiki/Inteligência_artificial"
    )
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "tinyllama")

    # Diretórios
    LOGS_DIR: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")

    @classmethod
    def ensure_logs_dir(cls):
        os.makedirs(cls.LOGS_DIR, exist_ok=True)


settings = Settings()
settings.ensure_logs_dir()
