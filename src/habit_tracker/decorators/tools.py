"""Декораторы для журналирования, подсчёта вызовов и измерения времени."""

from __future__ import annotations

import functools
import logging
from time import perf_counter
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])
LOGGER = logging.getLogger(__name__)


def log_calls(func: F) -> F:
    """Записывает имя вызываемой функции и её аргументы на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        LOGGER.debug("Вызов %s", func.__qualname__)
        return func(*args, **kwargs)

    return wrapper  # type: ignore[return-value]


def count_calls(func: F) -> F:
    """Сохраняет количество вызовов функции в атрибуте call_count."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1  # type: ignore[attr-defined]
        return func(*args, **kwargs)

    wrapper.call_count = 0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def measure_time(func: F) -> F:
    """Записывает продолжительность выполнения функции на уровне DEBUG."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        started = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = perf_counter() - started
            LOGGER.debug("%s выполнена за %.6f с", func.__qualname__, elapsed)

    return wrapper  # type: ignore[return-value]
