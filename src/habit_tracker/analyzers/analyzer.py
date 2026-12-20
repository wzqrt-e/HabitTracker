"""Модель трекера привычек и расчёт статистики."""

from __future__ import annotations

import json
import logging
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Iterable

from habit_tracker.decorators import count_calls, log_calls

LOGGER = logging.getLogger(__name__)
_REQUIRED_FIELDS = {"name", "category", "goal_per_week", "dates"}


class HabitTrackerError(ValueError):
    """Ошибка структуры или содержимого данных о привычках."""


def _parse_dates(values: Iterable[str]) -> list[date]:
    parsed: set[date] = set()
    for value in values:
        if not isinstance(value, str):
            raise HabitTrackerError(
                "Каждая дата должна быть строкой формата ГГГГ-ММ-ДД."
            )
        try:
            parsed.add(date.fromisoformat(value))
        except ValueError as exc:
            raise HabitTrackerError(f"Некорректная дата: {value!r}.") from exc
    return sorted(parsed)


def _validate_habit(habit: Any, index: int) -> dict[str, Any]:
    if not isinstance(habit, dict):
        raise HabitTrackerError(f"Запись №{index} должна быть объектом JSON.")
    missing = _REQUIRED_FIELDS.difference(habit)
    if missing:
        names = ", ".join(sorted(missing))
        raise HabitTrackerError(
            f"В записи №{index} отсутствуют поля: {names}."
        )
    if not isinstance(habit["name"], str) or not habit["name"].strip():
        raise HabitTrackerError(
            f"В записи №{index} поле name должно быть непустой строкой."
        )
    if not isinstance(habit["category"], str) or not habit["category"].strip():
        raise HabitTrackerError(
            f"В записи №{index} поле category должно быть непустой строкой."
        )
    goal = habit["goal_per_week"]
    valid_goal = isinstance(goal, int) and not isinstance(goal, bool)
    if not valid_goal or not 1 <= goal <= 7:
        raise HabitTrackerError(
            f"В записи №{index} goal_per_week должно быть целым числом "
            "от 1 до 7."
        )
    if not isinstance(habit["dates"], list):
        raise HabitTrackerError(
            f"В записи №{index} поле dates должно быть списком."
        )
    _parse_dates(habit["dates"])
    normalized = deepcopy(habit)
    normalized["name"] = normalized["name"].strip()
    normalized["category"] = normalized["category"].strip()
    normalized["dates"] = sorted(set(normalized["dates"]))
    return normalized


def longest_streak(dates: Iterable[str]) -> int:
    """Возвращает длину самой длинной последовательности дней."""
    parsed = _parse_dates(dates)
    if not parsed:
        return 0
    best = current = 1
    for previous, current_date in zip(parsed, parsed[1:]):
        if current_date - previous == timedelta(days=1):
            current += 1
        else:
            current = 1
        best = max(best, current)
    return best


def current_streak(dates: Iterable[str], as_of: date | None = None) -> int:
    """Считает серию до сегодня или вчера, если сегодня ещё нет отметки."""
    parsed = _parse_dates(dates)
    if not parsed:
        return 0
    today = as_of or date.today()
    completed = set(parsed)
    cursor = today if today in completed else today - timedelta(days=1)
    if cursor not in completed:
        return 0
    streak = 0
    while cursor in completed:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def completion_rate(
    dates: Iterable[str], goal_per_week: int, as_of: date | None = None
) -> float:
    """Возвращает процент выполнения недельной цели за последние 7 дней."""
    today = as_of or date.today()
    start = today - timedelta(days=6)
    recent = [day for day in _parse_dates(dates) if start <= day <= today]
    return round(min(100.0, len(recent) / goal_per_week * 100), 1)


class HabitTracker:
    """Хранит привычки и предоставляет методы их анализа."""

    def __init__(self, habits: Iterable[dict[str, Any]]) -> None:
        self._habits = [
            _validate_habit(item, index)
            for index, item in enumerate(habits, 1)
        ]

    @classmethod
    def from_json(cls, path: str | Path) -> "HabitTracker":
        """Создаёт трекер из JSON-файла."""
        source = Path(path)
        try:
            with source.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            raise
        except json.JSONDecodeError as exc:
            raise HabitTrackerError(
                f"Файл {source} содержит некорректный JSON."
            ) from exc
        if not isinstance(data, list):
            raise HabitTrackerError(
                "Корневое значение JSON должно быть списком привычек."
            )
        return cls(data)

    @classmethod
    def from_habits_list(cls, habits: list[dict[str, Any]]) -> "HabitTracker":
        """Создаёт трекер из готового списка привычек."""
        return cls(habits)

    @property
    def habits(self) -> list[dict[str, Any]]:
        """Возвращает копию списка привычек."""
        return deepcopy(self._habits)

    def __len__(self) -> int:
        return len(self._habits)

    def __str__(self) -> str:
        return f"Трекер привычек: {len(self)} записей"

    def __iter__(self):
        return iter(self.habits)

    def __call__(self, category: str | None = None) -> list[dict[str, Any]]:
        """Возвращает все привычки или привычки выбранной категории."""
        if category is None:
            return self.habits
        normalized = category.strip().casefold()
        return [
            item for item in self.habits
            if item["category"].casefold() == normalized
        ]

    @log_calls
    @count_calls
    def analyze_habits(
        self,
        habits: Iterable[dict[str, Any]] | None = None,
        as_of: date | None = None,
    ) -> list[dict[str, Any]]:
        """Добавляет к привычкам показатели серий и выполнения."""
        selected = self.habits if habits is None else deepcopy(list(habits))
        result: list[dict[str, Any]] = []
        for item in selected:
            enriched = deepcopy(item)
            enriched["current_streak"] = current_streak(item["dates"], as_of)
            enriched["longest_streak"] = longest_streak(item["dates"])
            enriched["completion_rate"] = completion_rate(
                item["dates"], item["goal_per_week"], as_of
            )
            result.append(enriched)
        return result

    def statistics(self, as_of: date | None = None) -> dict[str, Any]:
        """Формирует общую статистику трекера."""
        analyzed = self.analyze_habits(as_of=as_of)
        categories = Counter(item["category"] for item in self._habits)
        if analyzed:
            best_habit = max(analyzed, key=lambda item: item["longest_streak"])
            average_rate = round(
                sum(item["completion_rate"] for item in analyzed)
                / len(analyzed),
                1,
            )
            best = {
                "name": best_habit["name"],
                "days": best_habit["longest_streak"],
            }
        else:
            average_rate = 0.0
            best = None
        return {
            "total_habits": len(self),
            "categories": dict(sorted(categories.items())),
            "average_completion_rate": average_rate,
            "longest_streak": best,
        }

    def save_json(self, path: str | Path, payload: Any | None = None) -> None:
        """Сохраняет привычки или переданный результат в JSON."""
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        data = self.habits if payload is None else payload
        with destination.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=4)
            file.write("\n")
        LOGGER.info("Результат сохранён: %s", destination)
