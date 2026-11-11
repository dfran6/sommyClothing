#responsible for allowing to reading env
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL : str
    JWT_ALGORITHM:str
    JWT_SECRET:str
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_URL : str = "redis://localhost:6379/0"
    
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_FROM_NAME: str
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True
    SENDINBLUE_API_KEY: str | None = None
    
    DOMAIN :str
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    
Config = Settings()