"""GUI-слой (View) на Tkinter — по мок-апам Figma.

Тёмная тема: фон #0F0F1A, акцент #00E5FF, VIP #FFD700, ошибка #FF4D4D.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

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
            ("Новая сессия", self.open_new_session),
            ("Матрица занятости", self.open_matrix),
            ("Список сессий", self.open_session_list),
            ("Поиск клиента", self.open_search),
            ("Сохранить в файл", self.controller.save_all),
        ]
        for text, command in actions:
            tk.Button(frame, text=text, command=command, width=28, height=2,
                      bg=PANEL, fg=TEXT, activebackground=ACCENT,
                      font=("Segoe UI", 12)).pack(pady=6)

    def open_new_session(self) -> None:
        """Запрашивает данные и создаёт новую игровую сессию."""
        nickname = simpledialog.askstring("Новая сессия", "Ник клиента:", parent=self)
        if nickname is None:
            return
        room = simpledialog.askstring(
            "Новая сессия", "Зал (Стандарт, Комфорт или VIP):", initialvalue="Стандарт",
            parent=self,
        )
        if room is None:
            return
        pc = simpledialog.askinteger(
            "Новая сессия", "Номер ПК:", minvalue=1, parent=self
        )
        if pc is None:
            return
        start_hour = simpledialog.askinteger(
            "Новая сессия", "Час начала (0–23):", minvalue=0, maxvalue=23,
            parent=self,
        )
        if start_hour is None:
            return
        hours = simpledialog.askinteger(
            "Новая сессия", "Длительность (часов):", minvalue=1, parent=self
        )
        if hours is None:
            return

        try:
            session = self.controller.create_session(
                nickname, room, pc, start_hour, hours
            )
        except ValueError as exc:
            messagebox.showerror("Ошибка", str(exc), parent=self)
            return

        messagebox.showinfo(
            "Сессия создана",
            f"Сессия для {session.nickname} создана. Стоимость: "
            f"{session.total_price:.2f} ₽.",
            parent=self,
        )

    def open_matrix(self) -> None:
        """Показывает матрицу занятости по залам и часам."""
        matrix, (peak_room, peak_hour, peak_busy) = self.controller.occupancy()
        lines = ["Час | " + " | ".join(matrix)]
        lines.extend(
            f"{hour:02d}  | " + " | ".join(
                f"{matrix[room][hour]:>8}" for room in matrix
            )
            for hour in range(24)
        )
        lines.append(
            f"\nПиковая занятость: {peak_room}, {peak_hour:02d}:00 — "
            f"{peak_busy} ПК."
        )
        self._show_text_window("Матрица занятости", "\n".join(lines))

    def open_session_list(self) -> None:
        """Показывает сохранённые сессии, отсортированные по стоимости."""
        sessions = self.controller.sessions_sorted()
        if not sessions:
            content = "Сессий пока нет."
        else:
            content = "\n".join(
                f"#{session.id} | {session.nickname} | {session.room} | "
                f"ПК {session.pc_number} | {session.start_hour:02d}:00 | "
                f"{session.hours} ч | {session.total_price:.2f} ₽"
                for session in sessions
            )
        self._show_text_window("Список сессий", content)

    def open_search(self) -> None:
        """Ищет сессии по части ника клиента."""
        query = simpledialog.askstring("Поиск клиента", "Введите ник или его часть:",
                                       parent=self)
        if query is None:
            return
        sessions = self.controller.search(query)
        if not sessions:
            content = "Совпадений не найдено."
        else:
            content = "\n".join(
                f"#{session.id} | {session.nickname} | {session.room} | "
                f"ПК {session.pc_number} | {session.total_price:.2f} ₽"
                for session in sessions
            )
        self._show_text_window("Результаты поиска", content)

    def _show_text_window(self, title: str, content: str) -> None:
        """Показывает текстовый результат в окне с прокруткой."""
        window = tk.Toplevel(self)
        window.title(title)
        window.geometry("760x520")
        text = tk.Text(window, wrap="none", bg=PANEL, fg=TEXT)
        scrollbar = ttk.Scrollbar(window, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        text.insert("1.0", content)
        text.configure(state="disabled")