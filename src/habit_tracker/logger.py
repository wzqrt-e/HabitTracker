"""Настройка журналирования в консоль и файл."""

from __future__ import annotations

import logging
from pathlib import Path


def setup_logging(
    verbose: bool = False, log_path: str | Path = "data/app.log"
) -> None:
    """Настраивает консольный и файловый обработчики логов."""
    destination = Path(log_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    root.setLevel(logging.DEBUG)
    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()

    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    console = logging.StreamHandler()
    console.setLevel(logging.DEBUG if verbose else logging.INFO)
    console.setFormatter(formatter)

    file_handler = logging.FileHandler(destination, mode="a", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    root.addHandler(console)
    root.addHandler(file_handler)
