"""Base and shared model classes."""

from __future__ import annotations


class BaseEntity:
    """Base model that provides a per-class auto-incrementing ID."""

    _id_counter = 1

    @classmethod
    def next_id(cls) -> int:
        """Return the next available ID for the class."""
        next_value = cls._id_counter
        cls._id_counter += 1
        return next_value

    @classmethod
    def sync_counter(cls, seen_id: int) -> None:
        """Keep class counter above all previously loaded IDs."""
        if seen_id >= cls._id_counter:
            cls._id_counter = seen_id + 1
