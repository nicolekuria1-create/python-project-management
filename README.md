# Python Project Management CLI

A modular Python 3.10+ command-line project tracker for managing users, projects, and tasks with JSON persistence.

## Features

- Manage `User`, `Project`, and `Task` entities through CLI commands.
- Object-oriented design with relationships:
  - One-to-many: User -> Projects
  - One-to-many: Project -> Tasks
  - Many-to-many style collaboration: users can contribute to multiple tasks, and each task can include multiple contributors
- Inheritance: `Person -> User`
- Attribute validation with `@property` setters
- Class-level ID counters for entities
- Persistent JSON storage in `data/tracker_data.json`
- Rich terminal tables for readable output
- Unit tests for model and CLI behavior with `pytest`

## Project Structure

- `main.py`: CLI entry point and command routing
- `models/`: class definitions and tracker service
- `utils/`: JSON storage and output formatting helpers
- `data/`: local persisted JSON file
- `tests/`: unit tests

## Setup

1. Create and activate a virtual environment (recommended).
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run CLI Commands

Use:

```bash
python main.py <command> [options]
```

Examples:

```bash
python main.py add-user --name "Alex" --email "alex@example.com"
python main.py list-users
python main.py add-project --user "Alex" --title "CLI Tool" --description "Team tracker" --due-date "2026-12-31"
python main.py list-projects
python main.py search-projects --query "tracker"
python main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to Alex
python main.py list-tasks --project "CLI Tool"
python main.py edit-project --project "CLI Tool" --title "CLI Tracker"
python main.py edit-task --task "Implement add-task" --title "Implement parser" --assigned-to Alex
python main.py edit-task --task "Implement parser" --clear-assignees
python main.py complete-task --task "1"
```

## Debug Mode

Enable debug logs:

```bash
python main.py --debug list-users
```

## Run Tests

```bash
pytest -q
```

## Live Server View

You can view project data in a browser while developing.

1. Start VS Code Live Server from `index.html` (right click -> Open with Live Server).
2. The page reads `data/tracker_data.json` and refreshes every 5 seconds.

If you do not use the Live Server extension, you can run:

```bash
python -m http.server 5500
```

Then open `http://127.0.0.1:5500/index.html`.

## Known Issues / Notes

- Due dates in the past are rejected by validation.
- `assigned_to` expects contributor names that already exist as users.
- Storage file corruption is handled by starting with an empty dataset and logging an error.

## GitHub Submission Checklist

- Source code committed
- `requirements.txt` included
- `README.md` included
- `data/tracker_data.json` included
- Tests included in `tests/`
