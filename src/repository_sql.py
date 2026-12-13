"""SQL-реализация репозитория сессий (SQLAlchemy ORM).

Реализует полный CRUD (Create/Read/Update/Delete) и удовлетворяет
требованиям безопасности: все операции — через ORM/параметризацию,
конкатенация SQL-строк с пользовательским вводом запрещена.
"""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session as OrmSession
from sqlalchemy.orm import sessionmaker

from src.db_models import Base, RoomRow, SessionRow
from src.models import Session
from src.repository import SessionRepository


class SQLRepository(SessionRepository):
    """Репозиторий сессий на SQLAlchemy (SQLite или MS SQL)."""

    def __init__(self, dsn: str = "sqlite:///data/cyber_arena.db") -> None:
        """
        Args:
            dsn: строка подключения SQLAlchemy.
                 SQLite: "sqlite:///data/cyber_arena.db"
                 MS SQL: "mssql+pyodbc://user:pass@server/db?driver=ODBC+Driver+18+for+SQL+Server"
        """
        url = make_url(dsn)
        database = url.database
        if (
            url.get_backend_name() == "sqlite"
            and database not in (None, "", ":memory:")
            and not database.startswith("file:")
        ):
            Path(database).parent.mkdir(parents=True, exist_ok=True)

        self._engine = create_engine(dsn, echo=False, future=True)
        Base.metadata.create_all(self._engine)  # создание таблиц при первом запуске
        self._session_factory = sessionmaker(bind=self._engine, expire_on_commit=False)
        self._seed_rooms()

    def _seed_rooms(self) -> None:
        """Наполняет справочник залов тестовыми данными (идемпотентно)."""
        defaults = [
            ("Стандарт", 350.0, 1.0),
            ("Комфорт", 350.0, 1.2),
            ("VIP", 350.0, 1.5),
        ]
        with self._session_factory() as db:
            existing = {r.name for r in db.scalars(select(RoomRow))}
            for name, rate, coeff in defaults:
                if name not in existing:
                    db.add(RoomRow(name=name, base_rate=rate, coefficient=coeff))
            db.commit()

    # ---------- READ ----------
    def get_all(self) -> list[Session]:
        """Возвращает все сессии, преобразуя ORM-строки в dataclass."""
        with self._session_factory() as db:
            rows = db.scalars(select(SessionRow).order_by(SessionRow.id)).all()
            return [self._to_domain(row) for row in rows]

    def get_by_id(self, session_id: int) -> Session | None:
        """Возвращает сессию по id или None."""
        with self._session_factory() as db:
            row = db.get(SessionRow, session_id)
            return self._to_domain(row) if row else None

    def search_by_nickname(self, query: str) -> list[Session]:
        """Регистронезависимый поиск по части ника (параметризованно, ORM)."""
        with self._session_factory() as db:
            stmt = select(SessionRow).where(
                SessionRow.nickname.ilike(f"%{query}%")
            )
            return [self._to_domain(r) for r in db.scalars(stmt)]

    # ---------- CREATE ----------
    def add(self, session: Session) -> None:
        """Создаёт сессию (Create)."""
        with self._session_factory() as db:
            room = db.scalar(select(RoomRow).where(RoomRow.name == session.room))
            if room is None:
                raise ValueError(f"Зал '{session.room}' не найден в справочнике.")
            db.add(SessionRow(
                nickname=session.nickname,
                room_id=room.id,
                pc_number=session.pc_number,
                start_hour=session.start_hour,
                hours=session.hours,
                total_price=session.total_price,
            ))
            db.commit()

    # ---------- UPDATE ----------
    def update(self, session: Session) -> None:
        """Обновляет сессию по id (Update)."""
        with self._session_factory() as db:
            row = db.get(SessionRow, session.id)
            if row is None:
                raise ValueError(f"Сессия id={session.id} не найдена.")
            room = db.scalar(select(RoomRow).where(RoomRow.name == session.room))
            row.nickname = session.nickname
            row.room_id = room.id if room else row.room_id
            row.pc_number = session.pc_number
            row.start_hour = session.start_hour
            row.hours = session.hours
            row.total_price = session.total_price
            db.commit()

    # ---------- DELETE ----------
    def delete(self, session_id: int) -> None:
        """Удаляет сессию по id (Delete)."""
        with self._session_factory() as db:
            row = db.get(SessionRow, session_id)
            if row:
                db.delete(row)
                db.commit()

    def save(self) -> None:
        """Для SQL-репозитория сохранение происходит в commit() — no-op."""

    # ---------- helpers ----------
    @staticmethod
    def _to_domain(row: SessionRow) -> Session:
        """Преобразует ORM-строку в доменный dataclass Session."""
        return Session(
            id=row.id,
            nickname=row.nickname,
            room=row.room.name,
            pc_number=row.pc_number,
            start_hour=row.start_hour,
            hours=row.hours,
            total_price=row.total_price,
        )