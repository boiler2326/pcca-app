from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Neutral SQLAlchemy declarative base shared by all models."""

