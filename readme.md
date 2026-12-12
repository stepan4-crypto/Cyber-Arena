# Кибер-Арена

ПО учёта и тарификации игровых сессий компьютерного клуба (ТЗ по ГОСТ 34.602-2020).

## Запуск
```bash
python -m venv .venv && .venv\Scripts\activate
python main.py            # GUI (Tkinter)
python main.py --console  # консольный режим
```

Требования: Python 3.11+, сторонних библиотек для запуска нет.
Данные хранятся в `data/sessions.json` (создаётся автоматически).

## Тесты (для разработчика)
```bash
pip install pytest
pytest -q
```