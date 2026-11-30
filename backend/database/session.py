"""SQLAlchemy engine and database session config"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database.connection import SQLALCHEMY_DATABASE_URL


engine = create_engine(SQLALCHEMY_DATABASE_URL)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)
