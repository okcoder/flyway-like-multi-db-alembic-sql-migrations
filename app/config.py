from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "mysql+mysqlconnector://app_user:app_password@db:3306/app_db?charset=utf8mb4"
    pii_database_url: str = (
        "mysql+mysqlconnector://pii_user:pii_password@db:3306/pii_db?charset=utf8mb4"
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
