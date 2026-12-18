from functools import lru_cache
from contextlib import contextmanager
from collections.abc import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker
from app.settings import get_settings

@lru_cache
def get_engine() -> Engine:
    settings = get_settings()
    if settings.db_password == "CHANGE_ME":
        raise RuntimeError(".env의 DB_PASSWORD를 실제 학습용 비밀번호로 바꾸세요.")
    return create_engine(settings.database_url, pool_pre_ping=True)

@lru_cache
def get_session_factory():
    return sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False)

def get_db() -> Generator[Session, None, None]:
    # [설명 B02]: FastAPI의 Dependency Injection(의존성 주입) 시스템에서 사용할 DB 세션 제너레이터입니다.
    # 각 HTTP 요청마다 Session을 새로 열어 yield하고, 요청 처리가 완료되거나 예외가 발생하면
    # with 컨텍스트 매니저를 통해 세션을 자동으로 안전하게 닫아 커넥션 풀 누수를 방지합니다.
    factory = get_session_factory()
    with factory() as session:
        yield session


@contextmanager
def transaction(db: Session):
    """한 쓰기 요청의 flush와 commit을 같은 경계로 묶습니다."""
    try:
        yield
        db.commit()
    except Exception:
        db.rollback()
        raise

def check_database() -> tuple[str, str]:
    with get_engine().connect() as conn:
        row = conn.execute(text("SELECT current_database(), current_user")).one()
        return str(row[0]), str(row[1])
