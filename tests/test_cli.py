"""Tests for CLI command behavior."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from main import main


def _future_date(days: int = 45) -> str:
    """Build a future ISO date for CLI tests."""
    return (date.today() + timedelta(days=days)).isoformat()


def test_cli_happy_path(tmp_path: Path) -> None:
    """CLI should create and complete entities with shared storage file."""
    storage = tmp_path / "tracker.json"

    assert main(["--storage", str(storage), "add-user", "--name", "Alex", "--email", "alex@example.com"]) == 0
    assert (
        main(
            [
                "--storage",
                str(storage),
                "add-project",
                "--user",
                "Alex",
                "--title",
                "CLI Tool",
                "--description",
                "Build tracker",
                "--due-date",
                _future_date(),
            ]
        )
        == 0
    )
    assert (
        main(
            [
                "--storage",
                str(storage),
                "add-task",
                "--project",
                "CLI Tool",
                "--title",
                "Implement add-task",
                "--assigned-to",
                "Alex",
            ]
        )
        == 0
    )
    assert main(["--storage", str(storage), "complete-task", "--task", "1"]) == 0


def test_cli_unknown_user_fails(tmp_path: Path) -> None:
    """Adding project for unknown user should return non-zero code."""
    storage = tmp_path / "tracker.json"

    code = main(
        [
            "--storage",
            str(storage),
            "add-project",
            "--user",
            "Unknown",
            "--title",
            "X",
            "--description",
            "Y",
            "--due-date",
            _future_date(),
        ]
    )

    assert code == 1
