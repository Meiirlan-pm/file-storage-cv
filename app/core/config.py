from pydantic import BaseModel
import os

class Settings(BaseModel):
    project_name: str = os.getenv("PROJECT_NAME", "FileStorage")
    environment: str = os.getenv("ENVIRONMENT", "dev")

    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))

    jwt_secret: str = os.getenv("JWT_SECRET", "changeme")
    jwt_alg: str = os.getenv("JWT_ALG", "HS256")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

    database_async: str = os.getenv("DATABASE_ASYNC", "postgresql+asyncpg://app:app@db:5432/app")
    database_sync: str = os.getenv("DATABASE_SYNC", "postgresql+psycopg2://app:app@db:5432/app")

    redis_url: str = os.getenv("REDIS_URL", "redis://redis:6379/0")
    celery_broker: str = os.getenv("CELERY_BROKER", "redis://redis:6379/1")
    celery_backend: str = os.getenv("CELERY_BACKEND", "redis://redis:6379/2")

    s3_endpoint: str = os.getenv("S3_ENDPOINT", "http://minio:9000")
    s3_access_key: str = os.getenv("S3_ACCESS_KEY", "minioadmin")
    s3_secret_key: str = os.getenv("S3_SECRET_KEY", "minioadmin")
    s3_region: str = os.getenv("S3_REGION", "us-east-1")
    s3_bucket: str = os.getenv("S3_BUCKET", "files")

    init_admin_email: str = os.getenv("INIT_ADMIN_EMAIL", "admin@example.com")
    init_admin_password: str = os.getenv("INIT_ADMIN_PASSWORD", "admin123")
    init_department: str = os.getenv("INIT_DEPARTMENT", "General")

settings = Settings()
