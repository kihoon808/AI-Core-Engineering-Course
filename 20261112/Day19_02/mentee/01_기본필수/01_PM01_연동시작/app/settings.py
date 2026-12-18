from functools import lru_cache
from sqlalchemy.engine import URL
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    db_user: str = "postgres"
    db_password: str = "CHANGE_ME"
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "day19_crud_b"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def database_url(self) -> URL:
        # [설명 B01]: 비밀번호나 특수문자가 포함된 문자열을 직접 포맷팅하지 않고,
        # SQLAlchemy의 URL.create 팩토리를 사용하여 안전하게 인코딩된 PostgreSQL+psycopg 접속 URL 객체를 생성합니다.
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )

@lru_cache
def get_settings() -> Settings:
    return Settings()
