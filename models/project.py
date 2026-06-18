"""Project model and task relationships."""

from __future__ import annotations

from datetime import date

from dateutil import parser

from models.base import BaseEntity


class Project(BaseEntity):
    """Project entity owned by one user and containing many tasks."""

    def __init__(
        self,
        title: str,
        description: str,
        due_date: str,
        owner_id: int,
        project_id: int | None = None,
    ) -> None:
        self.id = project_id if project_id is not None else self.next_id()
        self.title = title
        self.description = description
        self.due_date = due_date
        self.owner_id = owner_id
        self.task_ids: list[int] = []
        self.sync_counter(self.id)

    @property
    def title(self) -> str:
        """Return project title."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Validate and set project title."""
        candidate = value.strip()
        if not candidate:
            raise ValueError("Project title cannot be empty.")
        self._title = candidate

    @property
    def due_date(self) -> str:
        """Return ISO formatted due date string."""
        return self._due_date

    @due_date.setter
    def due_date(self, value: str) -> None:
        """Parse and normalize due date into ISO format."""
        try:
            parsed = parser.parse(value).date()
        except (ValueError, TypeError) as error:
            raise ValueError("Due date must be a valid date string.") from error
        if parsed < date.today():
            raise ValueError("Due date cannot be in the past.")
        self._due_date = parsed.isoformat()

    def add_task(self, task_id: int) -> None:
        """Associate a task ID with this project."""
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def to_dict(self) -> dict:
        """Serialize project to dictionary for JSON persistence."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "owner_id": self.owner_id,
            "task_ids": self.task_ids,
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "Project":
        """Create a project from persisted data."""
        project = cls(
            title=payload["title"],
            description=payload["description"],
            due_date=payload["due_date"],
            owner_id=payload["owner_id"],
            project_id=payload["id"],
        )
        project.task_ids = list(payload.get("task_ids", []))
        return project

    def __str__(self) -> str:
        """Human-readable project description for CLI output."""
        return f"Project #{self.id}: {self.title} (due {self.due_date})"
