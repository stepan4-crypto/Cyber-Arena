"""Тесты бизнес-логики: граничные значения и алгоритмы (ТЗ п. 6.1)."""

import pytest

from src import services
from src.models import Session


def test_negative_hours_raises():
    with pytest.raises(services.TariffError):
        services.calculate_price(350, "Стандарт", 14, -1)


def test_zero_hours_raises():
    with pytest.raises(services.TariffError):
        services.calculate_price(350, "Стандарт", 14, 0)


def test_vip_night_long_session():
    # 350 * 4ч * 1.5 (VIP) * 1.3 (ночь) * 0.9 (скидка от 3 ч)
    assert services.calculate_price(350, "VIP", 23, 4) == 2457.0


def test_bubble_sort_descending():
    data = [Session(1, "A", "Стандарт", 1, 10, 1, 100),
            Session(2, "B", "VIP", 2, 12, 3, 900),
            Session(3, "C", "Комфорт", 3, 9, 2, 300)]
    assert [s.id for s in services.bubble_sort_by_price(data, ascending=False)] == [2, 3, 1]


def test_peak_hour():
    data = [Session(1, "A", "Стандарт", 1, 18, 2, 0),
            Session(2, "B", "Стандарт", 2, 18, 3, 0)]
    _, (room, hour, busy) = services.occupancy_tuple(data) if hasattr(services, "occupancy_tuple") else (None, services.find_peak_hour(services.build_occupancy_matrix(data)))
    assert (room, hour) == ("Стандарт", 18) and busy == 2


def test_search_case_insensitive():
    data = [Session(1, "Neo", "VIP", 1, 20, 1, 0),
            Session(2, "Trinity", "Стандарт", 2, 12, 1, 0)]
    assert [s.id for s in services.search_sessions(data, "nEo")] == [1]