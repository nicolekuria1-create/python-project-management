"""Rich output helpers for CLI rendering."""

from __future__ import annotations

from rich.console import Console
from rich.table import Table

from models.tracker import SearchResult

CONSOLE = Console()


def print_users(rows: list) -> None:
    """Print user rows in a formatted table."""
    if not rows:
        CONSOLE.print("[yellow]No users found.[/yellow]")
        return

    table = Table(title="Users")
    table.add_column("ID", justify="right")
    table.add_column("Name")
    table.add_column("Email")
    table.add_column("Projects", justify="right")

    for user in rows:
        table.add_row(str(user.id), user.name, user.email, str(len(user.project_ids)))

    CONSOLE.print(table)


def print_projects(rows: list[SearchResult]) -> None:
    """Print project rows in a formatted table."""
    if not rows:
        CONSOLE.print("[yellow]No projects found.[/yellow]")
        return

    table = Table(title="Projects")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Owner")
    table.add_column("Due Date")
    table.add_column("Tasks", justify="right")

    for pair in rows:
        table.add_row(
            str(pair.project.id),
            pair.project.title,
            pair.owner.name,
            pair.project.due_date,
            str(len(pair.project.task_ids)),
        )

    CONSOLE.print(table)


def print_tasks(rows: list[tuple]) -> None:
    """Print task rows in a formatted table."""
    if not rows:
        CONSOLE.print("[yellow]No tasks found.[/yellow]")
        return

    table = Table(title="Tasks")
    table.add_column("ID", justify="right")
    table.add_column("Title")
    table.add_column("Status")
    table.add_column("Assigned To")
    table.add_column("Project")

    for task, project in rows:
        contributors = ", ".join(task.assigned_to) if task.assigned_to else "-"
        project_title = project.title if project else "-"
        table.add_row(str(task.id), task.title, task.status, contributors, project_title)

    CONSOLE.print(table)


def print_success(message: str) -> None:
    """Print success message with color."""
    CONSOLE.print(f"[green]{message}[/green]")


def print_error(message: str) -> None:
    """Print error message with color."""
    CONSOLE.print(f"[red]{message}[/red]")
