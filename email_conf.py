# email_conf.py
from pydantic_settings import BaseSettings
from fastapi_mail import ConnectionConfig
from pydantic import EmailStr

class Settings(BaseSettings):
    # JWT
    JWT_SECRET: str
    JWT_ISSUER: str
    JWT_EXP_MINUTES: int

    # Database
    DATABASE_URL: str

    # Mail
    MAIL_USERNAME: EmailStr
    MAIL_PASSWORD: str
    MAIL_FROM: EmailStr
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = Settings()

conf = ConnectionConfig(
    MAIL_USERNAME=str(settings.MAIL_USERNAME),
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=str(settings.MAIL_FROM),
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=settings.USE_CREDENTIALS
)
