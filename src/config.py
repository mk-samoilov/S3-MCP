"""Server configuration."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Server settings."""

    # S3 settings
    s3_endpoint_url: str = "<endpoint>"
    s3_access_key: str = "<access-key>"
    s3_secret_key: str = "<secret-key>"
    s3_bucket_name: str = "<bucket>"
    s3_verify_ssl: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
