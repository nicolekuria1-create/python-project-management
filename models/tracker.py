"""Service layer that manages users, projects, and tasks."""

from __future__ import annotations

from dataclasses import dataclass

from models.project import Project
from models.task import Task
from models.user import User


@dataclass
class SearchResult:
    """Container used for project search output."""

    project: Project
    owner: User


class Tracker:
    """In-memory graph of users, projects, and tasks."""

    def __init__(self) -> None:
        self.users: dict[int, User] = {}
        self.projects: dict[int, Project] = {}
        self.tasks: dict[int, Task] = {}

    @classmethod
    def from_dict(cls, payload: dict) -> "Tracker":
        """Build tracker from persisted dictionary payload."""
        tracker = cls()

        for user_payload in payload.get("users", []):
            user = User.from_dict(user_payload)
            tracker.users[user.id] = user

        for project_payload in payload.get("projects", []):
            project = Project.from_dict(project_payload)
            tracker.projects[project.id] = project

        for task_payload in payload.get("tasks", []):
            task = Task.from_dict(task_payload)
            tracker.tasks[task.id] = task

        return tracker

    def to_dict(self) -> dict:
        """Serialize tracker into a JSON-safe dictionary."""
        return {
            "users": [user.to_dict() for user in self.users.values()],
            "projects": [project.to_dict() for project in self.projects.values()],
            "tasks": [task.to_dict() for task in self.tasks.values()],
        }

    def create_user(self, name: str, email: str) -> User:
        """Create and store a user."""
        if any(existing.email == email.lower() for existing in self.users.values()):
            raise ValueError("A user with that email already exists.")

        user = User(name=name, email=email)
        self.users[user.id] = user
        return user

    def list_users(self) -> list[User]:
        """Return all users sorted by ID."""
        return sorted(self.users.values(), key=lambda user: user.id)

    def find_user(self, query: str) -> User:
        """Find user by ID, name, or email."""
        normalized = query.strip().lower()

        if normalized.isdigit() and int(normalized) in self.users:
            return self.users[int(normalized)]

        for user in self.users.values():
            if user.name.lower() == normalized or user.email.lower() == normalized:
                return user

        raise ValueError(f"User '{query}' was not found.")

    def create_project(self, user_query: str, title: str, description: str, due_date: str) -> Project:
        """Create a project owned by a user."""
        owner = self.find_user(user_query)

        if any(existing.title.lower() == title.strip().lower() for existing in self.projects.values()):
            raise ValueError("A project with that title already exists.")

        project = Project(title=title, description=description, due_date=due_date, owner_id=owner.id)
        self.projects[project.id] = project
        owner.add_project(project.id)
        return project

    def list_projects(self, user_query: str | None = None) -> list[SearchResult]:
        """Return project-owner pairs, optionally filtered by user."""
        if user_query:
            owner = self.find_user(user_query)
            projects = [self.projects[project_id] for project_id in owner.project_ids if project_id in self.projects]
            return [SearchResult(project=project, owner=owner) for project in sorted(projects, key=lambda item: item.id)]

        pairs = []
        for project in sorted(self.projects.values(), key=lambda item: item.id):
            owner = self.users[project.owner_id]
            pairs.append(SearchResult(project=project, owner=owner))
        return pairs

    def search_projects(self, query: str, user_query: str | None = None) -> list[SearchResult]:
        """Search projects by title or description."""
        normalized = query.strip().lower()
        scoped = self.list_projects(user_query=user_query)
        return [
            pair
            for pair in scoped
            if normalized in pair.project.title.lower() or normalized in pair.project.description.lower()
        ]

    def find_project(self, query: str) -> Project:
        """Find project by ID or title."""
        normalized = query.strip().lower()

        if normalized.isdigit() and int(normalized) in self.projects:
            return self.projects[int(normalized)]

        for project in self.projects.values():
            if project.title.lower() == normalized:
                return project

        raise ValueError(f"Project '{query}' was not found.")

    def create_task(self, project_query: str, title: str, assigned_to: list[str] | None = None) -> Task:
        """Create a task in a project and validate contributors exist."""
        project = self.find_project(project_query)
        assignees = [name.strip() for name in (assigned_to or []) if name.strip()]

        known_user_names = {user.name.lower() for user in self.users.values()}
        for contributor in assignees:
            if contributor.lower() not in known_user_names:
                raise ValueError(f"Assignee '{contributor}' is not a known user.")

        task = Task(title=title, assigned_to=assignees)
        self.tasks[task.id] = task
        project.add_task(task.id)
        return task

    def update_project(
        self,
        project_query: str,
        title: str | None = None,
        description: str | None = None,
        due_date: str | None = None,
    ) -> Project:
        """Edit mutable project fields while keeping title uniqueness."""
        project = self.find_project(project_query)

        if title is not None:
            candidate = title.strip()
            if not candidate:
                raise ValueError("Project title cannot be empty.")
            if any(
                existing.id != project.id and existing.title.lower() == candidate.lower()
                for existing in self.projects.values()
            ):
                raise ValueError("A project with that title already exists.")
            project.title = candidate

        if description is not None:
            candidate = description.strip()
            if not candidate:
                raise ValueError("Project description cannot be empty.")
            project.description = candidate

        if due_date is not None:
            project.due_date = due_date

        return project

    def update_task(
        self,
        task_query: str,
        title: str | None = None,
        assigned_to: list[str] | None = None,
    ) -> Task:
        """Edit task fields and revalidate assignees against known users."""
        task = self.find_task(task_query)

        if title is not None:
            task.title = title

        if assigned_to is not None:
            assignees = [name.strip() for name in assigned_to if name.strip()]
            known_user_names = {user.name.lower() for user in self.users.values()}

            for contributor in assignees:
                if contributor.lower() not in known_user_names:
                    raise ValueError(f"Assignee '{contributor}' is not a known user.")

            task.assigned_to = assignees

        return task

    def list_tasks(self, project_query: str | None = None) -> list[tuple[Task, Project | None]]:
        """Return task rows, optionally narrowed to one project."""
        rows: list[tuple[Task, Project | None]] = []

        if project_query:
            project = self.find_project(project_query)
            for task_id in project.task_ids:
                if task_id in self.tasks:
                    rows.append((self.tasks[task_id], project))
            return sorted(rows, key=lambda row: row[0].id)

        project_map: dict[int, Project] = {}
        for project in self.projects.values():
            for task_id in project.task_ids:
                project_map[task_id] = project

        for task in self.tasks.values():
            rows.append((task, project_map.get(task.id)))

        return sorted(rows, key=lambda row: row[0].id)

    def complete_task(self, task_query: str) -> Task:
        """Mark task as complete by ID or title."""
        task = self.find_task(task_query)
        task.mark_complete()
        return task

    def find_task(self, query: str) -> Task:
        """Find task by ID or title."""
        normalized = query.strip().lower()

        if normalized.isdigit() and int(normalized) in self.tasks:
            return self.tasks[int(normalized)]

        for task in self.tasks.values():
            if task.title.lower() == normalized:
                return task

        raise ValueError(f"Task '{query}' was not found.")
