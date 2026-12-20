# Habit Tracker CLI

Консольная утилита на Python для учёта привычек, расчёта последовательных серий выполнения и недельной статистики.

**Автор:** Буканев Владислав Дмитриевич  
**Группа:** ИТ-4  
**Версия:** 1.0.0  
**Предметная область:** трекер привычек  
**Формат данных:** JSON (`list[dict]`)  
**Требуемая версия:** Python 3.10 или новее

## Возможности

- фильтрация по текущей серии, частоте выполнения и категории;
- расчёт текущей и самой длинной серии;
- расчёт процента выполнения недельной цели за последние семь дней;
- общий отчёт по привычкам и категориям;
- сохранение результатов в JSON;
- журналирование в консоль и `data/app.log`.

## Структура проекта

```text
habit-tracker-cli/
├── README.md
├── REPORT.md
├── LICENSE
├── requirements.txt
├── pytest.ini
├── .gitignore
├── main.py
├── data/
│   ├── habits.json
│   ├── output.json  # создаётся при обработке, исключён из Git
│   └── app.log      # журнал, исключён из Git
├── examples/
│   ├── demo_usage.sh
│   └── profile_project.py
├── src/
│   └── habit_tracker/
│       ├── __init__.py
│       ├── logger.py
│       ├── factories/
│       │   ├── __init__.py
│       │   └── transformers.py
│       ├── decorators/
│       │   ├── __init__.py
│       │   └── tools.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   └── analyzer.py
│       └── pipeline/
│           ├── __init__.py
│           └── processor.py
└── tests/
    ├── __init__.py
    ├── test_factories.py
    ├── test_analyzers.py
    └── test_pipeline.py
```

## Формат входных данных

Входной файл содержит JSON-массив. Каждая запись включает название, категорию, недельную цель и даты выполнения в формате `ГГГГ-ММ-ДД`.

```json
[
    {
        "name": "Зарядка",
        "category": "здоровье",
        "goal_per_week": 5,
        "dates": ["2026-12-14", "2026-12-15", "2026-12-16"]
    }
]
```

`goal_per_week` принимает целое значение от 1 до 7. Повторяющиеся даты удаляются при загрузке.

## Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|---|---|---|
| `--input` | `-i` | путь | входной JSON-файл |
| `--output` | `-o` | путь | выходной JSON-файл |
| `--mode` | `-m` | выбор | `process`, `analyze` или `stats` |
| `--min-streak` | — | целое | минимальная текущая серия в днях |
| `--min-per-week` | — | целое 0–7 | минимальная частота за семь дней |
| `--category` | — | строка | фильтр по категории |
| `--verbose` | `-v` | флаг | подробные сообщения DEBUG |
| `--help` | `-h` | флаг | справка по командам |

## Примеры запуска

```bash
python main.py -i data/habits.json -o data/output.json --mode process --min-streak 3
python main.py -i data/habits.json -o data/analyze.json --mode analyze --category здоровье
python main.py -i data/habits.json -o data/stats.json --mode stats
python main.py -i data/habits.json -o data/output.json --mode process --min-per-week 4 -v
python main.py --help
```

Для запуска набора примеров в Bash:

```bash
bash examples/demo_usage.sh
```

Режим `process` применяет фильтры, рассчитывает показатели и сохраняет список привычек. Режим `analyze` сохраняет показатели выбранных привычек. Режим `stats` сохраняет сводную статистику.

Текущая серия считается до сегодняшнего дня; если привычка ещё не выполнена сегодня, допускается выполнение накануне. Недельный процент рассчитывается по последним семи календарным дням и ограничивается значением 100%.

## Тестирование

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -v
python -m coverage run --source=habit_tracker -m pytest tests/
python -m coverage report
```

## Профилирование

```bash
python examples/profile_project.py
```

Скрипт измеряет две фабрики через `timeit`, сравнивает три режима и выводит топ-5 функций по накопленному времени через `cProfile`.

## Архитектура

| Модуль | Назначение | Связь с лабораторной работой |
|---|---|---|
| `factories/` | фабрики фильтров и конвейера | ЛР 8 |
| `decorators/` | логирование, подсчёт вызовов, измерение времени | ЛР 8 |
| `analyzers/` | класс `HabitTracker`, метрики и класс-методы | ЛР 7, 9 |
| `pipeline/` | последовательная обработка привычек | ЛР 8 |
| `logger.py` | настройка уровней и обработчиков логов | ЛР 11 |
| `main.py` | CLI на `argparse` | ЛР 10 |
| `tests/` | автоматические тесты | ЛР 12 |

**GitHub:** репозиторий не опубликован на момент подготовки проекта.
