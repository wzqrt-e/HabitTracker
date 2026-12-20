"""Точка входа консольной утилиты Habit Tracker."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from habit_tracker import (  # noqa: E402
    HabitPipeline,
    HabitTracker,
    HabitTrackerError,
    create_category_filter,
    create_frequency_filter,
    create_streak_filter,
)
from habit_tracker.logger import setup_logging  # noqa: E402

LOGGER = logging.getLogger("habit_tracker.cli")


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="habit-tracker-cli",
        description="Консольный трекер привычек: серии, частота и статистика.",
    )
    parser.add_argument(
        "--input", "-i", required=True,
        help="Путь к JSON-файлу привычек.",
    )
    parser.add_argument(
        "--output", "-o", required=True,
        help="Путь к выходному JSON-файлу.",
    )
    parser.add_argument(
        "--mode", "-m", required=True,
        choices=("process", "analyze", "stats"),
        help="Режим работы: process, analyze или stats.",
    )
    parser.add_argument(
        "--min-streak", type=int, default=0,
        help="Минимальная текущая серия выполнения в днях.",
    )
    parser.add_argument(
        "--min-per-week", type=int, default=0,
        help="Минимум выполнений за последние семь дней (0–7).",
    )
    parser.add_argument(
        "--category",
        help="Оставить привычки выбранной категории.",
    )
    parser.add_argument(
        "--verbose", "-v", action="store_true",
        help="Включить подробные логи DEBUG.",
    )
    return parser


def _make_filters(args: argparse.Namespace):
    filters = []
    if args.min_streak:
        filters.append(create_streak_filter(args.min_streak))
    if args.min_per_week:
        filters.append(create_frequency_filter(args.min_per_week))
    if args.category:
        filters.append(create_category_filter(args.category))
    return filters


def run(args: argparse.Namespace) -> int:
    """Выполняет выбранный режим и сохраняет результат."""
    setup_logging(args.verbose, ROOT / "data" / "app.log")
    input_path = Path(args.input)
    output_path = Path(args.output)
    if not input_path.is_absolute():
        input_path = ROOT / input_path
    if not output_path.is_absolute():
        output_path = ROOT / output_path

    try:
        tracker = HabitTracker.from_json(input_path)
        filters = _make_filters(args)
        if args.mode == "process":
            result = HabitPipeline(filters).process(tracker, output_path)
            LOGGER.info("Обработано записей: %d", len(result))
        elif args.mode == "analyze":
            from habit_tracker.factories import create_pipeline

            selected = create_pipeline(filters)(tracker.habits)
            result = tracker.analyze_habits(selected)
            if not result:
                LOGGER.warning("По заданным условиям привычки не найдены.")
            tracker.save_json(output_path, result)
            LOGGER.info("Проанализировано привычек: %d", len(result))
            for item in result:
                LOGGER.info(
                    "%s | серия: %d | максимум: %d | выполнение: %.1f%%",
                    item["name"], item["current_streak"],
                    item["longest_streak"], item["completion_rate"],
                )
        else:
            result = tracker.statistics()
            if result["total_habits"] == 0:
                LOGGER.warning("Входной файл не содержит привычек.")
            tracker.save_json(output_path, result)
            LOGGER.info("Всего привычек: %d", result["total_habits"])
            LOGGER.info(
                "Среднее выполнение недельной цели: %.1f%%",
                result["average_completion_rate"],
            )
            LOGGER.info("Категории: %s", result["categories"])
        return 0
    except FileNotFoundError:
        LOGGER.error("Входной файл не найден: %s", input_path)
        return 3
    except (OSError, HabitTrackerError, ValueError) as exc:
        LOGGER.error("Не удалось выполнить обработку: %s", exc)
        return 3
    except Exception:
        LOGGER.exception("Непредвиденная ошибка выполнения.")
        return 1


def main(argv: list[str] | None = None) -> int:
    """Проверяет аргументы и запускает утилиту."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.min_streak < 0:
        parser.error("--min-streak не может быть отрицательным.")
    if not 0 <= args.min_per_week <= 7:
        parser.error("--min-per-week должен быть от 0 до 7.")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
