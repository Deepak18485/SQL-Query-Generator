from pydantic_settings import BaseSettings
from functools import lru_cache
from urllib.parse import quote_plus
import os


class Settings(BaseSettings):
    # App Config
    APP_NAME: str = "AI SQL Assistant Backend"
    DEBUG: bool = True

    # Database Config (MySQL)
    # You can either provide MYSQL_URL directly OR provide DB_* variables below.
    # If both are set, MYSQL_URL takes precedence.

    # Option A (recommended): provide full SQLAlchemy URL
    # Example:
    # MYSQL_URL=mysql+pymysql://user:password@localhost:3306/sql_assistant
    MYSQL_URL: str | None = None
    POSTGRES_URL: str | None = None

    # Option B: build MYSQL_URL from env vars
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "college"
    DB_USER: str = "root"
    DB_PASSWORD: str = "Ecommerce@1"

    # Ollama / LLM Config
    OLLAMA_API_URL: str = "http://localhost:11434/api/generate"
    OLLAMA_MODEL: str = "llama3"

    # Security / Rules
    ALLOW_EXECUTION: bool = True
    ALLOWED_SQL_ACTIONS: list[str] = ["SELECT"]  # Add "INSERT", "UPDATE", "DELETE" as needed
    MAX_ROWS_RETURNED: int = 100
    QUERY_TIMEOUT_MS: int = 15000

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings():
    s = Settings()

    # IMPORTANT:
    # Do not rely on the default value to decide whether to rebuild.
    # Only rebuild when MYSQL_URL is NOT explicitly defined in environment variables.
    #
    # Pydantic loads .env into env vars, so this check ensures the .env-defined value
    # (or lack of it) is respected correctly.
    mysql_url_in_env = "MYSQL_URL" in os.environ and os.environ.get("MYSQL_URL") not in (None, "")

    if not mysql_url_in_env:
        user = quote_plus(str(s.DB_USER))
        password = quote_plus(str(s.DB_PASSWORD))
        host = str(s.DB_HOST)
        db = str(s.DB_NAME)

        s.MYSQL_URL = f"mysql+pymysql://{user}:{password}@{host}:{s.DB_PORT}/{db}"

    # TEMP debug logs to verify correct construction (repr for DB_PASSWORD visibility)
    final_mysql_url = s.MYSQL_URL or ""
    print(
        "[DEBUG MYSQL CONFIG]",
        {
            "DB_HOST": s.DB_HOST,
            "DB_PORT": s.DB_PORT,
            "DB_NAME": s.DB_NAME,
            "DB_USER": s.DB_USER,
            "DB_PASSWORD": repr(s.DB_PASSWORD),
            "MYSQL_URL": final_mysql_url,
        },
    )

    # Format verification (best-effort sanity check)
    expected_prefix = "mysql+pymysql://"
    if not final_mysql_url.startswith(expected_prefix):
        raise ValueError(f"MYSQL_URL must start with '{expected_prefix}', got: {final_mysql_url}")

    return s
