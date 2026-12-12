"""GUI-слой (View) на Tkinter — по мок-апам Figma.

Тёмная тема: фон #0F0F1A, акцент #00E5FF, VIP #FFD700, ошибка #FF4D4D.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

BG, PANEL, ACCENT, TEXT, ERROR = "#0F0F1A", "#1A1A2E", "#00E5FF", "#E0E0E0", "#FF4D4D"


class MainWindow(tk.Tk):
    """Главное окно приложения (1024×720, тёмная киберспортивная тема)."""

    def __init__(self, controller) -> None:
        super().__init__()
        self.controller = controller
        self.title("Кибер-Арена — Учёт и тарификация сессий")
        self.geometry("1024x720")
        self.minsize(900, 600)
        self.configure(bg=BG)
        self._build_menu()

    def _build_menu(self) -> None:
        """Строит главное меню (плитки действий, как в мок-апе)."""
        title = tk.Label(self, text="КИБЕР-АРЕНА", fg=ACCENT, bg=BG,
                         font=("Segoe UI", 24, "bold"))
        title.pack(pady=30)
        frame = tk.Frame(self, bg=BG)
        frame.pack()
        actions = [
            ("Новая сессия", self.controller.open_new_session),
            ("Матрица занятости", self.controller.open_matrix),
            ("Список сессий", self.controller.open_session_list),
            ("Поиск клиента", self.controller.open_search),
            ("Сохранить в файл", self.controller.save_all),
        ]
        for text, command in actions:
            tk.Button(frame, text=text, command=command, width=28, height=2,
                      bg=PANEL, fg=TEXT, activebackground=ACCENT,
                      font=("Segoe UI", 12)).pack(pady=6)