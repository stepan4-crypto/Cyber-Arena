"""SQLAlchemy-модели БД ПО «Кибер-Арена» (ORM-слой).

Отображают таблицы rooms и sessions. Бизнес-логика (services.py)
работает с dataclass-моделями, ORM — только на границе репозитория.
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Базовый класс декларативных моделей SQLAlchemy 2.0."""


class RoomRow(Base):
    """Справочник залов (таблица rooms)."""

    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    base_rate: Mapped[float] = mapped_column(Float, nullable=False, default=350.0)
    coefficient: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)

    sessions: Mapped[list["SessionRow"]] = relationship(back_populates="room")


class SessionRow(Base):
    """Игровая сессия клиента (таблица sessions)."""

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nickname: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"), nullable=False)
    pc_number: Mapped[int] = mapped_column(Integer, nullable=False)
    start_hour: Mapped[int] = mapped_column(Integer, nullable=False)
    hours: Mapped[int] = mapped_column(Integer, nullable=False)
    total_price: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )

    room: Mapped[RoomRow] = relationship(back_populates="sessions", lazy="joined")