from pydantic_settings import BaseSettings, SettingsConfigDict


class EnvConfig(BaseSettings):
    # Environment
    ENV: str = "development"

    # Database Configurations
    DB_USERNAME: str
    DB_PASSWORD: str
    DB_HOST: str
    DB_PORT: int = 5432
    DB_NAME: str

    # Redis Configuration
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str

    # Redis certs
    REDIS_TLS_CA_CERT: str = "./certs/redis_ca.pem"
    REDIS_TLS_CLIENT_CERT: str = "./certs/redis_user.crt"
    REDIS_TLS_CLIENT_KEY: str = "./certs/redis_user_private.key"

    # JWT Secret
    JWT_ACCESS_SECRET: str
    JWT_REFRESH_SECRET: str

    # SendGrid specifics
    SENDGRID_API_KEY: str | None = None

    # SMTP specifics
    SMTP_HOST: str | None = None
    SMTP_PORT: int = 587
    SMTP_PASSWORD: str | None = None

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

env_config = EnvConfig()
