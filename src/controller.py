"""Controller: связывает View, services и repository."""

from __future__ import annotations

from src import services
from src.models import Session
from src.repository import SessionRepository


class AppController:
    """Контроллер приложения (MVP-паттерн)."""

    def __init__(self, repository: SessionRepository) -> None:
        self.repository = repository
        self._next_id = 1

    def create_session(self, nickname: str, room: str, pc: int,
                       start_hour: int, hours: int) -> Session:
        """Валидирует вход, считает цену и сохраняет сессию (CRUD: Create)."""
        price = services.calculate_price(350.0, room, start_hour, hours)
        session = Session(self._next_id, nickname, room, pc,
                          start_hour, hours, price)
        self.repository.add(session)
        self._next_id += 1
        return session

    def sessions_sorted(self, ascending: bool = True) -> list[Session]:
        """Список сессий, отсортированный по стоимости (пузырёк)."""
        return services.bubble_sort_by_price(self.repository.get_all(), ascending)

    def search(self, query: str) -> list[Session]:
        """Поиск клиентов по части ника."""
        return services.search_sessions(self.repository.get_all(), query)

    def occupancy(self) -> tuple[dict[str, list[int]], tuple[str, int, int]]:
        """Матрица занятости и «звёздный час»."""
        matrix = services.build_occupancy_matrix(self.repository.get_all())
        return matrix, services.find_peak_hour(matrix)

    def save_all(self) -> None:
        """Явное сохранение состояния в файл."""
        self.repository.save()
