"""Фабрики-замыкания для фильтрации привычек."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Any, Callable, Iterable

from habit_tracker.analyzers.analyzer import current_streak

Habit = dict[str, Any]
HabitFilter = Callable[[Iterable[Habit]], list[Habit]]


def create_streak_filter(min_streak: int) -> HabitFilter:
    """Создаёт фильтр по минимальной текущей серии выполнения."""
    if min_streak < 0:
        raise ValueError("Минимальная серия не может быть отрицательной.")

    def filter_by_streak(habits: Iterable[Habit]) -> list[Habit]:
        today = date.today()
        return [
            habit for habit in habits
            if current_streak(habit["dates"], today) >= min_streak
        ]

    return filter_by_streak


def create_frequency_filter(min_per_week: int) -> HabitFilter:
    """Создаёт фильтр по числу выполнений за последние семь дней."""
    if not 0 <= min_per_week <= 7:
        raise ValueError("Частота должна быть от 0 до 7 выполнений в неделю.")

    def filter_by_frequency(habits: Iterable[Habit]) -> list[Habit]:
        today = date.today()
        start = today - timedelta(days=6)
        result = []
        for habit in habits:
            count = sum(
                1 for value in habit["dates"]
                if start <= date.fromisoformat(value) <= today
            )
            if count >= min_per_week:
                result.append(habit)
        return result

    return filter_by_frequency


def create_category_filter(category: str) -> HabitFilter:
    """Создаёт фильтр по названию категории без учёта регистра."""
    normalized = category.strip().casefold()

    def filter_by_category(habits: Iterable[Habit]) -> list[Habit]:
        return [
            habit for habit in habits
            if habit["category"].strip().casefold() == normalized
        ]

    return filter_by_category


def create_pipeline(filters: Iterable[HabitFilter]) -> HabitFilter:
    """Создаёт замыкание, последовательно применяющее фильтры."""
    steps = tuple(filters)

    def process(habits: Iterable[Habit]) -> list[Habit]:
        result = list(habits)
        for filter_func in steps:
            result = filter_func(result)
        return result

    return process
