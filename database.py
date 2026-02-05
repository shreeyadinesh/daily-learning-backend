import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()

DB_FILE = os.getenv("SQLITE_PATH", "/tmp/tasks.db")
DATABASE_URL = f"sqlite:///{DB_FILE}"  # absolute file path

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
