"""User model for project ownership."""

from __future__ import annotations

from models.base import BaseEntity
from models.person import Person


class User(Person, BaseEntity):
    """User entity that can own many projects."""

    def __init__(self, name: str, email: str, user_id: int | None = None) -> None:
        super().__init__(name=name, email=email)
        self.id = user_id if user_id is not None else self.next_id()
        self.project_ids: list[int] = []
        self.sync_counter(self.id)

    def add_project(self, project_id: int) -> None:
        """Associate a project ID with this user."""
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def to_dict(self) -> dict:
        """Serialize user to dictionary for JSON persistence."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, payload: dict) -> "User":
        """Create a user instance from persisted data."""
        user = cls(name=payload["name"], email=payload["email"], user_id=payload["id"])
        user.project_ids = list(payload.get("project_ids", []))
        return user

    def __str__(self) -> str:
        """Human-readable user description for CLI output."""
        return f"User #{self.id}: {self.name} <{self.email}>"
