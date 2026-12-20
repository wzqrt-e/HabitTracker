"""Тесты модели, фабрик, декораторов и конвейера."""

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
from habit_tracker.decorators import count_calls, measure_time
from habit_tracker.factories import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
)
from habit_tracker.pipeline import HabitPipeline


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
    dates = [(today - timedelta(days=offset)).isoformat() for offset in (2, 1)]
    assert current_streak(dates, today) == 2
    assert current_streak(dates, today - timedelta(days=3)) == 0


def test_longest_streak_with_gap_and_empty_values():
    assert longest_streak(["2026-01-01", "2026-01-02", "2026-01-04"]) == 2
    assert longest_streak([]) == 0


def test_completion_rate_for_last_seven_days():
    today = date(2026, 12, 20)
    dates = ["2026-12-14", "2026-12-16", "2026-12-20"]
    assert completion_rate(dates, 5, today) == 60.0
    assert completion_rate([], 5, today) == 0.0


def test_streak_filter():
    today = date.today()
    active = make_habit("Активная")
    old = make_habit("Старая")
    old["dates"] = [
        (today - timedelta(days=offset)).isoformat() for offset in (10, 9)
    ]
    result = create_streak_filter(2)([active, old])
    assert [item["name"] for item in result] == ["Активная"]


def test_frequency_filter():
    today = date.today()
    frequent = make_habit("Частая")
    rare = make_habit("Редкая")
    rare["dates"] = [
        (today - timedelta(days=offset)).isoformat() for offset in (6,)
    ]
    result = create_frequency_filter(3)([frequent, rare])
    assert [item["name"] for item in result] == ["Частая"]


def test_category_filter_ignores_case_and_spaces():
    habit = make_habit(category=" Здоровье ")
    assert create_category_filter("здоровье")([habit]) == [habit]


def test_pipeline_factory_applies_filters_in_order():
    habits = [make_habit("Зарядка"), make_habit("Чтение", "учёба")]
    result = create_pipeline([create_category_filter("здоровье")])(habits)
    assert [item["name"] for item in result] == ["Зарядка"]


def test_habit_pipeline_adds_metrics_and_saves(tmp_path: Path):
    tracker = HabitTracker.from_habits_list([make_habit()])
    output = tmp_path / "result.json"
    result = HabitPipeline([create_streak_filter(2)]).process(tracker, output)
    assert result[0]["current_streak"] >= 2
    assert result[0]["longest_streak"] >= 2
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert "completion_rate" in saved[0]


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


def test_count_calls_decorator():
    @count_calls
    def add(left: int, right: int) -> int:
        return left + right

    assert add(2, 3) == 5
    assert add(1, 1) == 2
    assert add.call_count == 2
    assert add.__name__ == "add"


def test_measure_time_decorator_preserves_result_and_metadata():
    @measure_time
    def greet(name: str) -> str:
        return f"Привет, {name}!"

    assert greet("Владислав") == "Привет, Владислав!"
    assert greet.__name__ == "greet"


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


def test_cli_process_mode_writes_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    import main as cli

    source = tmp_path / "habits.json"
    output = tmp_path / "output.json"
    source.write_text(
        json.dumps([make_habit()], ensure_ascii=False), encoding="utf-8"
    )
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setattr(cli, "SRC", tmp_path / "src")
    result = cli.main([
        "--input", str(source), "--output", str(output),
        "--mode", "process", "--min-streak", "2",
    ])
    assert result == 0
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert saved[0]["name"] == "Зарядка"
