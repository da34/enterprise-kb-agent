from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from kb_agent.config import get_settings
from kb_agent.db.models import Base

_engine = None
_factory = None


def get_session() -> Session:
    global _engine, _factory
    if _factory is None:
        _engine = create_engine(get_settings().database_url, pool_pre_ping=True)
        _factory = sessionmaker(_engine, expire_on_commit=False)
    return _factory()


def init_db() -> None:
    """开发期建表；表结构稳定后换成 Alembic 迁移。"""
    get_session()
    Base.metadata.create_all(_engine)
