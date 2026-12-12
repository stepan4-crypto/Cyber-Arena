"""Модели предметной области ПО «Кибер-Арена»."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class Session:
    """Игровая сессия клиента (структура из ТЗ п. 4.3.2).

    Attributes:
        id: уникальный идентификатор.
        nickname: ник клиента.
        room: зал («Стандарт» / «Комфорт» / «VIP»).
        pc_number: номер ПК.
        start_hour: час начала (0–23).
        hours: длительность, ч.
        total_price: итоговая стоимость, ₽.
    """

    id: int
    nickname: str
    room: str
    pc_number: int
    start_hour: int
    hours: int
    total_price: float

    def to_dict(self) -> dict:
        """Сериализует сессию в словарь для JSON."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        """Создаёт сессию из словаря (десериализация JSON)."""
        return cls(**data)


@dataclass
class Tariff:
    """Тариф (базовая ставка по залу)."""

    room: str
    base_rate: float