"""Класс-конвейер обработки и сохранения привычек."""

from __future__ import annotations

import logging
from datetime import date
from pathlib import Path
from typing import Any, Iterable

from habit_tracker.analyzers import HabitTracker
from habit_tracker.decorators import log_calls, measure_time
from habit_tracker.factories import HabitFilter, create_pipeline

LOGGER = logging.getLogger(__name__)


class HabitPipeline:
    """Применяет фильтры, рассчитывает показатели и сохраняет результат."""

    def __init__(self, filters: Iterable[HabitFilter] = ()) -> None:
        self._filters = tuple(filters)

    @log_calls
    @measure_time
    def process(
        self,
        tracker: HabitTracker,
        output_path: str | Path | None = None,
        as_of: date | None = None,
    ) -> list[dict[str, Any]]:
        """Обрабатывает привычки и при необходимости сохраняет их в JSON."""
        selected = create_pipeline(self._filters)(tracker.habits)
        result = tracker.analyze_habits(selected, as_of)
        if not result:
            LOGGER.warning("После применения фильтров привычки не найдены.")
        if output_path is not None:
            tracker.save_json(output_path, result)
        LOGGER.info("Конвейер обработал привычек: %s", len(result))
        return result
