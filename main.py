"""CLI entry point for the project management tracker."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from models.tracker import Tracker
from utils.formatting import print_error, print_projects, print_success, print_tasks, print_users
from utils.storage import load_tracker, save_tracker

DEFAULT_STORAGE = Path("data/tracker_data.json")


def build_parser() -> argparse.ArgumentParser:
    """Create and configure CLI parser with subcommands."""
    parser = argparse.ArgumentParser(description="Manage users, projects, and tasks from the command line.")
    parser.add_argument("--storage", default=str(DEFAULT_STORAGE), help="Path to JSON storage file.")
    parser.add_argument("--debug", action="store_true", help="Enable debug logging.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_user = subparsers.add_parser("add-user", help="Create a new user.")
    add_user.add_argument("--name", required=True, help="User name.")
    add_user.add_argument("--email", required=True, help="User email.")

    subparsers.add_parser("list-users", help="List all users.")

    add_project = subparsers.add_parser("add-project", help="Create a project for a user.")
    add_project.add_argument("--user", required=True, help="Owner user ID, name, or email.")
    add_project.add_argument("--title", required=True, help="Project title.")
    add_project.add_argument("--description", required=True, help="Project description.")
    add_project.add_argument("--due-date", required=True, help="Due date (e.g. 2026-12-31).")

    list_projects = subparsers.add_parser("list-projects", help="List projects.")
    list_projects.add_argument("--user", help="Filter projects by owner.")

    search_projects = subparsers.add_parser("search-projects", help="Search projects by keyword.")
    search_projects.add_argument("--query", required=True, help="Search query for title/description.")
    search_projects.add_argument("--user", help="Optional owner filter.")

    add_task = subparsers.add_parser("add-task", help="Create a task in a project.")
    add_task.add_argument("--project", required=True, help="Project ID or title.")
    add_task.add_argument("--title", required=True, help="Task title.")
    add_task.add_argument(
        "--assigned-to",
        nargs="*",
        default=[],
        help="Contributor names assigned to the task.",
    )

    list_tasks = subparsers.add_parser("list-tasks", help="List tasks.")
    list_tasks.add_argument("--project", help="Filter tasks by project.")

    edit_project = subparsers.add_parser("edit-project", help="Edit project fields.")
    edit_project.add_argument("--project", required=True, help="Project ID or title.")
    edit_project.add_argument("--title", help="New project title.")
    edit_project.add_argument("--description", help="New project description.")
    edit_project.add_argument("--due-date", help="New due date (e.g. 2026-12-31).")

    edit_task = subparsers.add_parser("edit-task", help="Edit task fields.")
    edit_task.add_argument("--task", required=True, help="Task ID or title.")
    edit_task.add_argument("--title", help="New task title.")
    edit_task.add_argument(
        "--assigned-to",
        nargs="*",
        help="Contributor names assigned to the task.",
    )
    edit_task.add_argument(
        "--clear-assignees",
        action="store_true",
        help="Remove all assignees from the task.",
    )

    complete_task = subparsers.add_parser("complete-task", help="Mark a task complete.")
    complete_task.add_argument("--task", required=True, help="Task ID or title.")

    return parser


def run_command(args: argparse.Namespace, tracker: Tracker) -> int:
    """Execute command against tracker and print output."""
    if args.command == "add-user":
        user = tracker.create_user(name=args.name, email=args.email)
        print_success(f"Created {user}")
        return 0

    if args.command == "list-users":
        print_users(tracker.list_users())
        return 0

    if args.command == "add-project":
        project = tracker.create_project(
            user_query=args.user,
            title=args.title,
            description=args.description,
            due_date=args.due_date,
        )
        print_success(f"Created {project}")
        return 0

    if args.command == "list-projects":
        print_projects(tracker.list_projects(user_query=args.user))
        return 0

    if args.command == "search-projects":
        print_projects(tracker.search_projects(query=args.query, user_query=args.user))
        return 0

    if args.command == "add-task":
        task = tracker.create_task(project_query=args.project, title=args.title, assigned_to=args.assigned_to)
        print_success(f"Created {task}")
        return 0

    if args.command == "list-tasks":
        print_tasks(tracker.list_tasks(project_query=args.project))
        return 0

    if args.command == "edit-project":
        if args.title is None and args.description is None and args.due_date is None:
            raise ValueError("Provide at least one field to edit: --title, --description, or --due-date.")
        project = tracker.update_project(
            project_query=args.project,
            title=args.title,
            description=args.description,
            due_date=args.due_date,
        )
        print_success(f"Updated {project}")
        return 0

    if args.command == "edit-task":
        assigned_to = [] if args.clear_assignees else args.assigned_to
        if args.title is None and assigned_to is None:
            raise ValueError("Provide at least one field to edit: --title or --assigned-to.")
        task = tracker.update_task(task_query=args.task, title=args.title, assigned_to=assigned_to)
        print_success(f"Updated {task}")
        return 0

    if args.command == "complete-task":
        task = tracker.complete_task(task_query=args.task)
        print_success(f"Completed {task}")
        return 0

    raise ValueError(f"Unknown command: {args.command}")


def main(argv: list[str] | None = None) -> int:
    """Program entry point for CLI execution."""
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO, format="%(levelname)s: %(message)s")

    storage_path = Path(args.storage)
    tracker = load_tracker(storage_path)

    try:
        code = run_command(args, tracker)
    except ValueError as error:
        print_error(str(error))
        return 1

    save_tracker(tracker, storage_path)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
