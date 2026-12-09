from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine=create_engine(
    settings.DATABSE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
)


sessionLocal=sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    pass

def get_db()->Generator[Session,None,None]:
    db=sessionLocal()
    try:
        yield db
    except:
        db.close()