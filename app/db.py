from __future__ import annotations

import os
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DB_URL = os.environ.get("DATABASE_URL") or os.environ.get("PCCA_DB_URL", "sqlite:////opt/pcca-app/pcca.sqlite3")

# SQLite needs check_same_thread=False for FastAPI + threads
connect_args = {"check_same_thread": False} if DB_URL.startswith("sqlite:") else {}

engine = create_engine(DB_URL, connect_args=connect_args, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
