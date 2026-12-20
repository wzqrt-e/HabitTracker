"""Профилирование функций и режимов Habit Tracker."""

from __future__ import annotations

import cProfile
import pstats
import sys
import timeit
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

from habit_tracker import (  # noqa: E402
    HabitPipeline,
    HabitTracker,
    create_category_filter,
    create_streak_filter,
)


def main() -> None:
    tracker = HabitTracker.from_json(ROOT / "data" / "habits.json")
    category_filter = create_category_filter("здоровье")
    streak_filter = create_streak_filter(3)

    def filter_category():
        return category_filter(tracker.habits)

    def filter_streak():
        return streak_filter(tracker.habits)

    def mode_process():
        return HabitPipeline().process(tracker)

    def mode_analyze():
        return tracker.analyze_habits()

    def mode_stats():
        return tracker.statistics()

    print("Профилирование timeit (1000 вызовов):")
    for name, function in (
        ("category_filter", filter_category),
        ("streak_filter", filter_streak),
    ):
        elapsed = timeit.timeit(function, number=1000)
        per_call_ms = elapsed / 1000 * 1000
        print(f"{name}: {elapsed:.6f} с; один вызов: {per_call_ms:.6f} мс")

    print("\nСравнение режимов (100 запусков):")
    for name, function in (
        ("process", mode_process),
        ("analyze", mode_analyze),
        ("stats", mode_stats),
    ):
        elapsed = timeit.timeit(function, number=100)
        print(f"{name}: {elapsed / 100:.6f} с в среднем за запуск")

    print("\nПрофилирование cProfile, топ-5 функций:")
    def profile_batch():
        for _ in range(1000):
            mode_process()

    profiler = cProfile.Profile()
    profiler.runcall(profile_batch)
    pstats.Stats(profiler).strip_dirs().sort_stats("cumulative").print_stats(5)


if __name__ == "__main__":
    main()
