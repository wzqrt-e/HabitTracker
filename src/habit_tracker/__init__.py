"""Консольный трекер привычек."""

from .analyzers import HabitTracker, HabitTrackerError
from .factories import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
)
from .pipeline import HabitPipeline

__version__ = "1.0.0"

__all__ = [
    "HabitTracker",
    "HabitTrackerError",
    "HabitPipeline",
    "create_category_filter",
    "create_frequency_filter",
    "create_pipeline",
    "create_streak_filter",
]
