"""Тесты модели трекера и аналитических функций."""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from habit_tracker.analyzers import (
    HabitTracker,
    HabitTrackerError,
    completion_rate,
    current_streak,
    longest_streak,
)


def make_habit(name: str = "Зарядка", category: str = "здоровье") -> dict:
    today = date.today()
    return {
        "name": name,
        "category": category,
        "goal_per_week": 5,
        "dates": [
            (today - timedelta(days=offset)).isoformat()
            for offset in (3, 2, 1, 0)
        ],
    }


def test_tracker_magic_methods_and_category_call():
    tracker = HabitTracker.from_habits_list(
        [make_habit(), make_habit("Чтение", "учёба")]
    )
    assert len(tracker) == 2
    assert "2 записей" in str(tracker)
    assert len(list(tracker)) == 2
    assert [item["name"] for item in tracker("ЗДОРОВЬЕ")] == ["Зарядка"]
    assert len(tracker()) == 2


def test_from_json_and_save_json(tmp_path: Path):
    source = tmp_path / "habits.json"
    target = tmp_path / "nested" / "saved.json"
    source.write_text(
        json.dumps([make_habit()], ensure_ascii=False), encoding="utf-8"
    )
    tracker = HabitTracker.from_json(source)
    tracker.save_json(target)
    saved = json.loads(target.read_text(encoding="utf-8"))
    assert saved[0]["name"] == "Зарядка"


def test_current_streak_until_today_or_yesterday():
    today = date.today()
    dates = [
        (today - timedelta(days=offset)).isoformat()
        for offset in (2, 1)
    ]
    assert current_streak(dates, today) == 2
    assert current_streak(dates, today - timedelta(days=3)) == 0


def test_longest_streak_with_gap_and_empty_values():
    assert longest_streak(
        ["2026-01-01", "2026-01-02", "2026-01-04"]
    ) == 2
    assert longest_streak([]) == 0


def test_completion_rate_for_last_seven_days():
    today = date(2026, 12, 20)
    dates = ["2026-12-14", "2026-12-16", "2026-12-20"]
    assert completion_rate(dates, 5, today) == 60.0
    assert completion_rate([], 5, today) == 0.0


def test_statistics_for_empty_tracker():
    result = HabitTracker([]).statistics()
    assert result == {
        "total_habits": 0,
        "categories": {},
        "average_completion_rate": 0.0,
        "longest_streak": None,
    }


def test_statistics_for_habits():
    tracker = HabitTracker.from_habits_list(
        [make_habit(), make_habit("Чтение", "учёба")]
    )
    result = tracker.statistics()
    assert result["total_habits"] == 2
    assert result["categories"] == {"здоровье": 1, "учёба": 1}
    assert result["longest_streak"]["days"] >= 1


def test_missing_json_file_raises(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        HabitTracker.from_json(tmp_path / "missing.json")


def test_invalid_json_and_invalid_habit_are_rejected(tmp_path: Path):
    source = tmp_path / "invalid.json"
    source.write_text("{broken", encoding="utf-8")
    with pytest.raises(HabitTrackerError):
        HabitTracker.from_json(source)
    with pytest.raises(HabitTrackerError):
        HabitTracker.from_habits_list([{"name": "Без даты"}])
