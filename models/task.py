"""Task model for project work items."""

from __future__ import annotations

from models.base import BaseEntity


class Task(BaseEntity):
    """Task entity assigned to a project and contributors."""

    VALID_STATUSES = {"pending", "complete"}

    def __init__(
        self,
        title: str,
        assigned_to: list[str] | None = None,
        status: str = "pending",
        task_id: int | None = None,
    ) -> None:
        self.id = task_id if task_id is not None else self.next_id()
        self.title = title
        self.status = status
        self.assigned_to = assigned_to or []
        self.sync_counter(self.id)

    @property
    def title(self) -> str:
        """Return task title."""
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        """Validate and set task title."""
        candidate = value.strip()
        if not candidate:
            raise ValueError("Task title cannot be empty.")
        self._title = candidate

    @property
    def status(self) -> str:
        """Return task status."""
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        """Validate and set task status."""
        normalized = value.strip().lower()
        if normalized not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(sorted(self.VALID_STATUSES))}.")
        self._status = normalized

    def mark_complete(self) -> None:
        """Mark this task as complete."""
        self.status = "complete"

    def to_dict(self) -> dict:
        """Serialize task to dictionary for JSON persistence."""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "Task":
        """Create a task from persisted data."""
        return cls(
            title=payload["title"],
            assigned_to=list(payload.get("assigned_to", [])),
            status=payload.get("status", "pending"),
            task_id=payload["id"],
        )

    def __str__(self) -> str:
        """Human-readable task description for CLI output."""
        owners = ", ".join(self.assigned_to) if self.assigned_to else "unassigned"
        return f"Task #{self.id}: {self.title} (status: {self.status}) ({owners})"
