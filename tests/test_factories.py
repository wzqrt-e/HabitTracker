"""Тесты фабрик-замыканий и фильтров привычек."""

from __future__ import annotations

from datetime import date, timedelta

from habit_tracker.factories import (
    create_category_filter,
    create_frequency_filter,
    create_pipeline,
    create_streak_filter,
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


def test_streak_filter():
    today = date.today()
    active = make_habit("Активная")
    old = make_habit("Старая")
    old["dates"] = [
        (today - timedelta(days=offset)).isoformat()
        for offset in (10, 9)
    ]
    result = create_streak_filter(2)([active, old])
    assert [item["name"] for item in result] == ["Активная"]


def test_frequency_filter():
    today = date.today()
    frequent = make_habit("Частая")
    rare = make_habit("Редкая")
    rare["dates"] = [(today - timedelta(days=6)).isoformat()]
    result = create_frequency_filter(3)([frequent, rare])
    assert [item["name"] for item in result] == ["Частая"]


def test_category_filter_ignores_case_and_spaces():
    habit = make_habit(category=" Здоровье ")
    assert create_category_filter("здоровье")([habit]) == [habit]


def test_pipeline_factory_applies_filters_in_order():
    habits = [make_habit("Зарядка"), make_habit("Чтение", "учёба")]
    result = create_pipeline(
        [create_category_filter("здоровье")]
    )(habits)
    assert [item["name"] for item in result] == ["Зарядка"]
