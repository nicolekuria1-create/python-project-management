"""Unit tests for tracker models and relationships."""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from models.tracker import Tracker


def _future_date(days: int = 30) -> str:
    """Build a valid future ISO date for tests."""
    return (date.today() + timedelta(days=days)).isoformat()


def test_create_user_project_task_relationships() -> None:
    """Users own projects and projects own tasks."""
    tracker = Tracker()
    user = tracker.create_user(name="Alex", email="alex@example.com")
    project = tracker.create_project(
        user_query="Alex",
        title="CLI Tool",
        description="Build command line tool",
        due_date=_future_date(),
    )
    task = tracker.create_task(project_query="CLI Tool", title="Implement add-task", assigned_to=["Alex"])

    assert project.id in user.project_ids
    assert task.id in project.task_ids
    assert tracker.find_task(str(task.id)).status == "pending"


def test_complete_task_changes_status() -> None:
    """Completing a task updates status to complete."""
    tracker = Tracker()
    tracker.create_user(name="Robin", email="robin@example.com")
    tracker.create_project(
        user_query="Robin",
        title="Docs",
        description="Write docs",
        due_date=_future_date(),
    )
    task = tracker.create_task(project_query="Docs", title="README draft", assigned_to=["Robin"])

    updated = tracker.complete_task(str(task.id))
    assert updated.status == "complete"


def test_due_date_validation_rejects_past_dates() -> None:
    """Past due dates should raise a validation error."""
    tracker = Tracker()
    tracker.create_user(name="Sam", email="sam@example.com")
    yesterday = (date.today() - timedelta(days=1)).isoformat()

    with pytest.raises(ValueError):
        tracker.create_project(
            user_query="Sam",
            title="Old Project",
            description="Invalid",
            due_date=yesterday,
        )
