"""Бизнес-логика ПО «Кибер-Арена».

Реализует требования ТЗ п. 4.1.14 (алгоритмы группы «А»):
расчёт стоимости с коэффициентами, сортировку пузырьком,
поиск «звёздной ячейки» матрицы и поиск по подстроке.
"""

from __future__ import annotations

from datetime import datetime
from typing import Iterable

from src.models import Session, Tariff

#: Ночные часы (включительно с 22:00 до 06:00) — п. 4.1.14.1
NIGHT_START = 22
NIGHT_END = 6

#: Коэффициенты залов и времени — правила тарификации (п. 4.3.1)
ROOM_COEFFICIENTS: dict[str, float] = {
    "Стандарт": 1.0,
    "Комфорт": 1.2,
    "VIP": 1.5,
}
NIGHT_COEFFICIENT = 1.3
LONG_SESSION_HOURS = 3
LONG_SESSION_DISCOUNT = 0.10  # 10% при аренде от 3 часов


class TariffError(ValueError):
    """Ошибка тарификации (некорректные входные данные)."""


def calculate_price(
    base_rate: float,
    room: str,
    start_hour: int,
    hours: int,
) -> float:
    """Рассчитывает стоимость игровой сессии.

    Args:
        base_rate: базовая ставка, ₽/час.
        room: тип зала («Стандарт» / «Комфорт» / «VIP»).
        start_hour: час начала сессии (0–23).
        hours: длительность сессии в часах (целое > 0).

    Returns:
        Итоговая стоимость с учётом коэффициентов зала и времени,
        скидки за длительность и наценки VIP, округлённая до копеек.

    Raises:
        TariffError: если hours ≤ 0, start_hour вне 0–23 или зал неизвестен.
    """
    if hours <= 0:
        raise TariffError("Количество часов должно быть целым числом больше 0.")
    if not 0 <= start_hour <= 23:
        raise TariffError("Час начала должен быть в диапазоне 0–23.")
    if room not in ROOM_COEFFICIENTS:
        raise TariffError(f"Неизвестный зал: {room}.")

    price = base_rate * hours
    price *= ROOM_COEFFICIENTS[room]
    if _is_night(start_hour):
        price *= NIGHT_COEFFICIENT
    if hours >= LONG_SESSION_HOURS:
        price *= 1 - LONG_SESSION_DISCOUNT
    return round(price, 2)


def _is_night(hour: int) -> bool:
    """Проверяет, попадает ли час в ночной тариф (22:00–06:00)."""
    return hour >= NIGHT_START or hour < NIGHT_END


def bubble_sort_by_price(
    sessions: Iterable[Session],
    ascending: bool = True,
) -> list[Session]:
    """Сортирует сессии по итоговой стоимости методом «пузырька» (п. 4.1.14.2).

    Args:
        sessions: итерируемая коллекция сессий.
        ascending: True — по возрастанию, False — по убыванию.

    Returns:
        Новый отсортированный список сессий (исходный не мутируется).
    """
    result = list(sessions)
    n = len(result)
    for i in range(n - 1):
        for j in range(n - 1 - i):
            left, right = result[j].total_price, result[j + 1].total_price
            swap = left > right if ascending else left < right
            if swap:
                result[j], result[j + 1] = result[j + 1], result[j]
    return result


def build_occupancy_matrix(sessions: Iterable[Session]) -> dict[str, list[int]]:
    """Строит матрицу занятости «зал × час» (п. 4.2.2).

    Args:
        sessions: коллекция сессий.

    Returns:
        Словарь {зал: [24 значения — число занятых ПК в каждый час]}.
    """
    matrix = {room: [0] * 24 for room in ROOM_COEFFICIENTS}
    for session in sessions:
        for offset in range(session.hours):
            hour = (session.start_hour + offset) % 24
            matrix[session.room][hour] += 1
    return matrix


def find_peak_hour(matrix: dict[str, list[int]]) -> tuple[str, int, int]:
    """Находит «звёздную» ячейку матрицы — зал и час с максимумом занятых ПК.

    Args:
        matrix: матрица занятости из :func:`build_occupancy_matrix`.

    Returns:
        Кортеж (зал, час, число занятых ПК). При равенстве выбирается
        первая найденная ячейка (порядок строк и часов стабилен).

    Raises:
        ValueError: если матрица пуста.
    """
    best: tuple[str, int, int] | None = None
    for room, hours in matrix.items():
        for hour, busy in enumerate(hours):
            if best is None or busy > best[2]:
                best = (room, hour, busy)
    if best is None:
        raise ValueError("Матрица занятости пуста.")
    return best


def search_sessions(sessions: Iterable[Session], query: str) -> list[Session]:
    """Регистронезависимый поиск сессий по части ника (п. 4.1.14.4).

    Args:
        sessions: коллекция сессий.
        query: подстрока для поиска; пустая строка возвращает всё.

    Returns:
        Список сессий, в нике которых встречается подстрока.
    """
    needle = query.strip().lower()
    if not needle:
        return list(sessions)
    return [s for s in sessions if needle in s.nickname.lower()]