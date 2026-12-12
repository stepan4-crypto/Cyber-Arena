"""Слой доступа к данным. По ТЗ (п. 4.3.2) — JSON.

Интерфейс SessionRepository позволяет заменить JSON на SQLAlchemy/MS SQL
без изменения бизнес-логики и UI.
"""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path

from src.models import Session


class SessionRepository(ABC):
    """Абстрактный репозиторий сессий (CRUD)."""

    @abstractmethod
    def get_all(self) -> list[Session]: ...
    @abstractmethod
    def add(self, session: Session) -> None: ...
    @abstractmethod
    def update(self, session: Session) -> None: ...
    @abstractmethod
    def delete(self, session_id: int) -> None: ...
    @abstractmethod
    def save(self) -> None: ...


class JSONRepository(SessionRepository):
    """JSON-реализация репозитория (файл data/sessions.json)."""

    def __init__(self, path: str | Path = "data/sessions.json") -> None:
        self._path = Path(path)
        self._sessions: list[Session] = self._load()

    def _load(self) -> list[Session]:
        """Читает сессии из файла; при отсутствии/битом файле — пустой список."""
        if not self._path.exists():
            return []
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []
        return [Session.from_dict(item) for item in raw]

    def get_all(self) -> list[Session]:
        """Возвращает копию списка сессий."""
        return list(self._sessions)

    def add(self, session: Session) -> None:
        """Создаёт сессию (Create)."""
        self._sessions.append(session)
        self.save()

    def update(self, session: Session) -> None:
        """Обновляет сессию по id (Update)."""
        self._sessions = [s for s in self._sessions if s.id != session.id]
        self._sessions.append(session)
        self.save()

    def delete(self, session_id: int) -> None:
        """Удаляет сессию по id (Delete)."""
        self._sessions = [s for s in self._sessions if s.id != session_id]
        self.save()

    def save(self) -> None:
        """Сохраняет сессии в файл (п. 4.1.10 — сохранность при аварии)."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        data = [s.to_dict() for s in self._sessions]
        self._path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )