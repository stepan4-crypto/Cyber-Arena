"""Точка входа ПО «Кибер-Арена».

Запуск:
    python main.py                 # GUI + SQLite (по умолчанию)
    python main.py --console       # консольный режим
    python main.py --storage json  # JSON вместо БД (по ТЗ)
    python main.py --storage mssql # MS SQL (нужен pyodbc + сервер)
"""

from __future__ import annotations

import argparse
import sys

from src.controller import AppController

# DSN по умолчанию для MS SQL (замените на свои данные)
MSSQL_DSN = (
    "mssql+pyodbc://User33tp:123456@109.233.236.26/CyberArena"
    "?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"
)


def build_repository(storage: str):
    """Фабрика репозитория по выбранному хранилищу."""
    if storage == "json":
        from src.repository import JSONRepository
        return JSONRepository("data/sessions.json")
    if storage == "mssql":
        from src.repository_sql import SQLRepository
        return SQLRepository(MSSQL_DSN)
    from src.repository_sql import SQLRepository
    return SQLRepository("sqlite:///data/cyber_arena.db")


def main() -> int:
    """Запускает приложение."""
    parser = argparse.ArgumentParser(description="Кибер-Арена")
    parser.add_argument("--console", action="store_true")
    parser.add_argument("--storage", choices=["sqlite", "json", "mssql"],
                        default="sqlite")
    args = parser.parse_args()

    controller = AppController(build_repository(args.storage))

    if args.console:
        from src.view_console import run_console
        run_console(controller)
        return 0

    try:
        from src.view_gui import MainWindow
    except ImportError as exc:
        print(f"GUI недоступен ({exc}). Запустите с --console.", file=sys.stderr)
        return 1
    MainWindow(controller).mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())