from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    service_name: str = "auth_service"

    project_root: Path = Path(__file__).parent / "../"
    database_root: Path = project_root / "./databases/"

    auth_db_path: Path = database_root / "auth.db"
    books_db_path: Path = database_root / "books.db"
    rentals_db_path: Path = database_root / "rentals.db"

    redis_url: str = "redis://localhost:6379/0"

    jwt_secret_key: str = "change_me_in_production"
    jwt_algorithm: str = "HS256"
    jwt_access_expire_minutes: int = 30
    jwt_refresh_expire_days: int = 7

    overdue_fine_per_day: float = 1.0
    suspension_overdue_threshold: int = 3


settings = Settings()
