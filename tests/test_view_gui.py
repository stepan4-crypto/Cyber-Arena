"""Tests for GUI menu wiring."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src import view_gui


class FakeWidget:
    def __init__(self, *args, **kwargs):
        self.options = kwargs

    def pack(self, **kwargs):
        pass


class MainWindowMenuTests(unittest.TestCase):
    def test_menu_wires_actions_without_controller_ui_methods(self):
        buttons = []

        class FakeButton(FakeWidget):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                buttons.append(self)

        with (
            patch.object(view_gui.tk, "Label", FakeWidget),
            patch.object(view_gui.tk, "Frame", FakeWidget),
            patch.object(view_gui.tk, "Button", FakeButton),
        ):
            window = view_gui.MainWindow.__new__(view_gui.MainWindow)
            window.controller = SimpleNamespace(save_all=lambda: None)

            window._build_menu()

        self.assertEqual(
            [button.options["text"] for button in buttons],
            [
                "Новая сессия",
                "Матрица занятости",
                "Список сессий",
                "Поиск клиента",
                "Сохранить в файл",
            ],
        )
        self.assertTrue(
            all(button.options["command"].__self__ is window for button in buttons[:-1])
        )