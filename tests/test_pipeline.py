"""Тесты конвейера, декораторов и интерфейса командной строки."""

from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from habit_tracker.analyzers import HabitTracker
from habit_tracker.decorators import count_calls, measure_time
from habit_tracker.factories import create_streak_filter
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


def test_habit_pipeline_adds_metrics_and_saves(tmp_path: Path):
    tracker = HabitTracker.from_habits_list([make_habit()])
    output = tmp_path / "result.json"
    result = HabitPipeline([create_streak_filter(2)]).process(
        tracker, output
    )
    assert result[0]["current_streak"] >= 2
    assert result[0]["longest_streak"] >= 2
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert "completion_rate" in saved[0]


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
