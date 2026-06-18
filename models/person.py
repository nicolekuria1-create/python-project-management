"""Person model used as a base class for users."""

from __future__ import annotations


class Person:
    """Generic person model for inheritance."""

    def __init__(self, name: str, email: str) -> None:
        self.name = name
        self.email = email

    @property
    def name(self) -> str:
        """Return person name."""
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        """Validate and set person name."""
        candidate = value.strip()
        if not candidate:
            raise ValueError("Name cannot be empty.")
        self._name = candidate

    @property
    def email(self) -> str:
        """Return person email."""
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        """Validate and set person email."""
        candidate = value.strip()
        if "@" not in candidate or candidate.startswith("@") or candidate.endswith("@"):
            raise ValueError("Email must be valid.")
        self._email = candidate.lower()

    def __repr__(self) -> str:
        """Developer-friendly representation of a person."""
        return f"Person(name='{self.name}', email='{self.email}')"
