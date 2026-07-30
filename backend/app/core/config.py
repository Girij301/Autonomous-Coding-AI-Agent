from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """
    Global application configuration.
    """

    # =========================
    # AI
    # =========================
    GEMINI_API_KEY: str
    MODEL_NAME: str = "gemini-3.1-flash-lite"

    # =========================
    # Clerk
    # =========================
    CLERK_SECRET_KEY: str
    CLERK_PUBLISHABLE_KEY: str | None = None
    CLERK_AUTHORIZED_PARTIES: str

    # =========================
    # Database
    # =========================
    DATABASE_URL: str
    DATABASE_URL_MIGRATIONS: str | None = None

    # =========================
    # Storage (Backblaze B2 — S3-compatible)
    # =========================
    STORAGE_ENDPOINT_URL: str
    STORAGE_ACCESS_KEY: str
    STORAGE_SECRET_KEY: str
    STORAGE_BUCKET_NAME: str
    STORAGE_REGION: str = "us-east-005"

    # =========================
    # Workspace
    # =========================
    WORKSPACE_DIR: Path

    # =========================
    # Application
    # =========================
    APP_ENV: str = "development"

    # =========================
    # Docker
    # =========================
    DOCKER_ENABLED: bool = True
    DOCKER_IMAGE: str = "python:3.12-slim"
    DOCKER_CONTAINER_PREFIX: str = "acb-agent"
    DOCKER_WORKDIR: str = "/workspace"
    DOCKER_NETWORK_DISABLED: bool = False
    DOCKER_AUTO_REMOVE: bool = False
    DOCKER_MEMORY_LIMIT: str = "1g"
    DOCKER_NANO_CPUS: int = 1_000_000_000
    DOCKER_WORKSPACE_HOST_DIR: str
    # =========================
    # Memory
    # =========================
    MEMORY_LIMIT: int = 20

    # =========================
    # Retry
    # =========================
    MAX_RETRIES: int = 3
    MAX_AI_FIX_ATTEMPTS: int = 3

    # =========================
    # Validation
    # =========================
    ENABLE_VALIDATION: bool = True
    DEFAULT_VALIDATORS: tuple[tuple[str, str | None], ...] = (
        ("python -m compileall .", "*.py"),
        ("ruff check .", "*.py"),
        ("npm run build --if-present", "package.json"),
    )

    # =========================
    # Server
    # =========================
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # =========================
    # Logging
    # =========================
    DEBUG: bool = False

    LOG_LEVEL: str = "INFO"

    LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"

    LOG_FORMAT: str = (
        "%(asctime)s | "
        "%(levelname)-8s | "
        "%(name)s | "
        "%(module)s.%(funcName)s:%(lineno)d | "
        "%(message)s"
    )

    # =========================
    # CORS
    # =========================
    ALLOWED_ORIGINS: str

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
    )


settings = Settings()

# Ensure workspace directory exists
settings.WORKSPACE_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------
# Backward compatibility exports
# ---------------------------------------------------------------------
WORKSPACE_DIR = settings.WORKSPACE_DIR
DATABASE_URL = settings.DATABASE_URL
