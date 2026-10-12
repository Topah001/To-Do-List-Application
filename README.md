# To-Do List Application

A small Python command-line app for adding, viewing, completing, and deleting
daily tasks. Tasks are saved to `tasks.json` beside `todo.py`, so they remain
available after the program exits. New tasks are due today by default; you can
also enter a due date in `YYYY-MM-DD` format.

## Run

Requires Python 3.10 or newer. To create a project-local environment on
Windows, run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python .\todo.py
```

Choose an option from the menu to manage your tasks. The task list is local to
this computer and is excluded from Git.

## Test

```powershell
python -m unittest -v
```
